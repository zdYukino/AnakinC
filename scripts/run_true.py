"""Hardware-only launcher. The browser can request one fixed MC process."""
import argparse
from contextlib import ExitStack
from datetime import datetime
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen
from urllib.error import URLError

from mc_supervisor import McSupervisor
from run import ROOT, read_yaml, stop
from real_robot import network

DOMAIN = 87
TOOLS = ROOT / "scripts/real_robot"
UI = ROOT / "anakin_env/ui"
SDK = Path(os.environ.get("ANAKIN_SDK_PREFIX") or ROOT / "anakin_sdk/install/anakin_sdk").resolve()
PREFIX = {name: Path(os.environ.get(f"ANAKIN_{name}_PREFIX") or
                     ROOT / package / "install" / package).resolve()
          for name, package in (("ENV", "anakin_env"), ("MC", "anakin_mc"))}
ENTRY = {"ENV": ROOT / "anakin_env/em_run.sh", "MC": ROOT / "anakin_mc/em_run.sh",
         "UI": UI / "em_run.sh"}


def options():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    for name, help_text in (
        ("check", "check installed components, network and DDS without launching nodes"),
        ("check-network", "check IPv4, link and ping"),
        ("setup-network", "temporarily configure Ethernet using NetworkManager"),
        ("restore-network", "restore the saved runtime addresses"),
        ("check-dds", "run a subscriber-only SDK probe"),
        ("status", "show local processes and gateway health"),
        ("env-only", "start only Disarmed Env"),
        ("ui-only", "start standalone read-only UI"),
        ("mc-only", "start only MC"),
        ("full", "start MC automatically after passive Env feedback")):
        modes.add_argument("--" + name, dest="mode", action="store_const", const=name, help=help_text)
    parser.set_defaults(mode="monitor")
    parser.add_argument("--interface", default="enp2s0")
    parser.add_argument("--host-ip", default="192.168.123.99")
    parser.add_argument("--robot-ip", default="192.168.123.161")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--rebuild-ui", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("invalid port")
    return args


def processes():
    found = {}
    for path in Path("/proc").glob("[0-9]*/exe"):
        try:
            exe = path.readlink().name.removesuffix(" (deleted)")
        except OSError:
            continue
        if exe in ("anakin_env_native_node", "anakin_env_node", "anakin_mc_node"):
            found.setdefault("MC" if exe == "anakin_mc_node" else "ENV", []).append(path.parent.name)
    return found


def config(interface):
    data = read_yaml(PREFIX["ENV"] / "share/anakin_env/config/real.yaml")
    if (data.get("mode") != "real" or data.get("initial_state") != "disarmed"
            or data["states"]["disarmed"]["outputs"]["lowcmd"] is not False):
        raise ValueError("Expected real.yaml with passive Disarmed startup")
    data["transport"].update(interface=interface, sdk_domain=0, ros_domain=DOMAIN)
    return data


def health(port):
    try:
        with urlopen(f"http://127.0.0.1:{port}/api/health", timeout=.5) as response:
            return json.load(response)
    except (URLError, OSError, ValueError):
        return {}


def environment(name):
    env = dict(os.environ, ROS_DOMAIN_ID=str(DOMAIN), ROS_LOCALHOST_ONLY="1",
               TELEMETRY_ROS_LOCALHOST_ONLY="1", ANAKIN_SDK_PREFIX=str(SDK),
               RMW_IMPLEMENTATION="rmw_fastrtps_cpp")
    for key in ("ANAKIN_PREFIX", "ANAKIN_LAUNCH_CHECK_ONLY", "ANAKIN_MC_SOCKET", "ANAKIN_MC_LOG"):
        env.pop(key, None)
    if name in PREFIX:
        env["ANAKIN_PREFIX"] = str(PREFIX[name])
    return env


def ui_args(args):
    return [ENTRY["UI"], "--read-only", "--host", "127.0.0.1", "--port", str(args.port),
            "--domain", str(DOMAIN), "--ros-setup", SDK / "local_setup.bash"]


def preflight(args, roles):
    if "UI" in roles:
        with socket.socket() as test:
            test.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            test.bind(("127.0.0.1", args.port))
    for name in ("ENV", "MC"):
        if name in roles:
            if name in processes():
                raise ValueError(f"{name} already running. Use --status")
            subprocess.run([ENTRY[name]], env=dict(environment(name), ANAKIN_LAUNCH_CHECK_ONLY="1"),
                           check=True)
    if "ENV" in roles:
        config(args.interface)
    if "UI" in roles:
        flags = ["--no-install"] if args.mode == "check" else []
        if args.rebuild_ui:
            flags.append("--rebuild")
        subprocess.run([*ui_args(args), "--prepare", *flags], env=environment("UI"), check=True)


class Session(McSupervisor):
    def __init__(self, directory, work):
        self.mc_log_path = directory / "MC.log"
        self.logs = directory
        self.work = work
        self.children = {}
        self.mc_error = ""
        self.mc_since = None
        self.locks = {}

    def launch(self, name, command, **extra):
        if name in PREFIX:
            # Prevent concurrent real launchers racing between preflight and exec.
            if name not in self.locks:
                lock = socket.socket(socket.AF_UNIX)
                try:
                    lock.bind(f"\0anakin-{os.getuid()}-{DOMAIN}-{name}")
                except OSError:
                    lock.close()
                    raise
                self.locks[name] = lock
            if name in processes():
                raise OSError(f"{name} already running")
        env = dict(environment(name), ROS_LOG_DIR=str(self.logs / name / "ros"), **extra)
        with (self.logs / (name + ".log")).open("a") as log:
            child = subprocess.Popen(command, env=env, stdin=subprocess.DEVNULL, stdout=log,
                                     stderr=subprocess.STDOUT, start_new_session=True)
        child.anakin_group = True
        self.children[name] = child
        print(f"[START] {name} pid={child.pid}")

    def other_mc(self):
        return "MC" in processes()

    def start_mc(self):
        self.launch("MC", [ENTRY["MC"]])

    def stop_mc(self, child):
        stop([child])

    def alive(self, optional_mc=False):
        for name, child in self.children.items():
            if optional_mc and name == "MC":
                continue
            if child.poll() is not None:
                raise ValueError(f"{name} exited ({child.returncode}). See {self.logs}/{name}.log")

    def wait(self, condition, message, timeout=20):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            self.alive()
            if condition():
                print("[PASS]", message)
                return
            time.sleep(.15)
        raise ValueError(f"Timeout waiting for {message}. Logs: {self.logs}")

    def run(self, args, roles, stack):
        supervised = "ENV" in roles and "UI" in roles
        server = None
        if supervised:
            server = stack.enter_context(socket.socket(socket.AF_UNIX))
            server.bind(str(self.work / "mc.sock"))
            server.listen(8)
            server.settimeout(.15)
        if "ENV" in roles or "MC" in roles:
            self.launch("observer", ["bash", "-ec",
                'source /opt/ros/humble/setup.bash; source "$1"; exec /usr/bin/python3 "$2" "$3"',
                "observer", SDK / "local_setup.bash", TOOLS / "observe.py", self.work / "feedback.json"])
        if "ENV" in roles:
            import yaml
            path = self.logs / "real.yaml"
            path.write_text(yaml.safe_dump(config(args.interface), sort_keys=False))
            self.launch("ENV", [ENTRY["ENV"], "--real", "--config", path, "--input", "web"])
            self.wait(self.passive, "Disarmed Env, 29 joints, fresh feedback, zero writes")
        if "MC" in roles:
            if supervised:
                reply = self.mc("start")
                if reply["state"] == "error":
                    raise ValueError(reply["message"])
            else:
                self.launch("MC", [ENTRY["MC"]])
            self.wait(lambda: self.feedback().get("mc"), "MC inference status publisher", 60)
        if "UI" in roles:
            extra = {}
            if supervised:
                extra.update(ANAKIN_MC_SOCKET=str(self.work / "mc.sock"),
                             ANAKIN_MC_LOG=str(self.logs / "MC.log"))
            self.launch("UI", [*ui_args(args), "--no-install"], **extra)
            def ready():
                result = health(args.port)
                return result.get("ready") and result.get("read_only") and str(result.get("domain_id")) == str(DOMAIN)
            self.wait(ready, "read-only UI gateway", 45)
            if supervised:
                subprocess.run([UI / ".venv/bin/python", TOOLS / "verify_ui.py", str(args.port)],
                               check=True, timeout=15)
            print(f"UI http://127.0.0.1:{args.port}/\nData Source ws://127.0.0.1:{args.port}/ws")
        print("[READY]", args.mode, "Ctrl+C to stop")
        while True:
            self.alive(optional_mc=args.mode == "monitor")
            if server:
                if args.mode == "monitor":
                    self.monitor_mc()
                self.serve(server)
            else:
                time.sleep(.2)


def main(args):
    addresses = (args.interface, args.host_ip, args.robot_ip)
    if args.mode == "status":
        print("Processes:", processes(), "UI:", health(args.port))
        return
    if args.mode == "restore-network":
        return network.restore(args.interface)
    if args.mode == "setup-network":
        return network.setup(*addresses)
    if args.mode != "ui-only":
        network.check(*addresses)
        if args.mode == "check-network":
            return
        subprocess.run([TOOLS / "check_dds.sh", args.interface], check=True)
        if args.mode == "check-dds":
            return
    roles = {"env-only": {"ENV"}, "ui-only": {"UI"}, "mc-only": {"MC"},
             "monitor": {"ENV", "UI"}}.get(args.mode, {"ENV", "MC", "UI"})
    preflight(args, roles)
    if args.mode == "check":
        return
    logs = ROOT / "log" / datetime.now().strftime("real-%Y%m%d-%H%M%S-%f")
    logs.mkdir(parents=True)
    print("Logs:", logs)
    with ExitStack() as stack:
        work = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="anakin-")))
        session = Session(logs, work)
        try:
            session.run(args, roles, stack)
        finally:
            stop(list(reversed(session.children.values())))
            for lock in session.locks.values():
                lock.close()


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    try:
        main(options())
    except KeyboardInterrupt:
        sys.exit(130)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        sys.exit(f"[FAIL] {exc}")
