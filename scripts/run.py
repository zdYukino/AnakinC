"""Supervise the simulator, UI, and installed ENV and MC."""
import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
from http.client import HTTPConnection, HTTPException
import json
import os
from pathlib import Path
import re
import shlex
import signal
import socket
import subprocess
import sys
import tempfile
import time

from mc_supervisor import McSupervisor

ROOT = Path(__file__).resolve().parents[1]


def read_yaml(path):
    try:
        import yaml
    except ImportError as error:
        raise ValueError("Install python3-yaml; see README.md") from error

    class UniqueLoader(yaml.SafeLoader):
        pass

    def mapping(loader, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if not isinstance(key, str):
                raise ValueError(f"YAML mapping keys must be strings: {path}")
            if key in result:
                raise ValueError(f"Duplicate YAML key {key!r} in {path}")
            result[key] = loader.construct_object(value_node, deep=deep)
        return result

    UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)
    try:
        result = yaml.load(path.read_text(), Loader=UniqueLoader)
    except yaml.YAMLError as error:
        raise ValueError(f"Invalid YAML {path}: {error}") from error
    if not isinstance(result, dict):
        raise ValueError(f"YAML must be a mapping: {path}")
    return result


def parse_arguments():
    parser = argparse.ArgumentParser(allow_abbrev=False, description="Start G1 simulation, ENV, MC and UI. For hardware use ./em_run_true.sh.")
    parser.add_argument("--full", action="store_true", help="start MC after fresh Disarmed feedback")
    parser.add_argument("--web-control", action="store_true", help="allow local simulation web control and virtual remote")
    parser.add_argument("--port", type=int, default=os.environ.get("TELEMETRY_PORT", "8877"))
    parser.add_argument("--sim-socket-dir", type=Path, help="existing external simulator sockets for --no-simulator")
    parser.add_argument("--sim", action="store_true", help="simulation mode (default)")
    parser.add_argument("--real-checks", action="store_true",
                        help="in simulation, use real state/guard rules with simulated authority")
    parser.add_argument("--real-config", type=Path, help="real-mode rules for --real-checks")
    parser.add_argument("--config", type=Path, help="ENV mode YAML")
    parser.add_argument("--input-config", type=Path, help="ENV input YAML")
    parser.add_argument("--input", choices=("auto", "web", "gamepad", "remote"))
    parser.add_argument("--no-simulator", action="store_true", help="use an already running simulator")
    parser.add_argument("--no-ui", action="store_true", help="do not start the telemetry UI")
    parser.add_argument("--env-ros-arg", action="append", default=[], metavar="TOKEN",
                        help="repeat for each ENV ROS token; use --env-ros-arg=-p for flags")
    parser.add_argument("--mc-ros-arg", action="append", default=[], metavar="TOKEN",
                        help="repeat for each MC ROS token; MC already supplies --ros-args")
    parser.add_argument("--dry-run", action="store_true", help="check installations and print commands without starting nodes")
    return parser.parse_args()


def prepare(args):
    mode = "sim"
    if args.real_config and not args.real_checks:
        raise ValueError("--real-config requires --real-checks")
    if not 1 <= args.port <= 65535:
        raise ValueError("invalid UI port")
    if args.sim_socket_dir:
        args.sim_socket_dir = args.sim_socket_dir.resolve(strict=True)
    if args.sim_socket_dir and not args.no_simulator:
        raise ValueError("--sim-socket-dir requires --no-simulator")
    if args.web_control and args.no_ui:
        raise ValueError("--web-control requires UI")
    if args.input == "web" and not args.web_control:
        raise ValueError("--input web requires --web-control")
    sdk_prefix = Path(os.environ.get("ANAKIN_SDK_PREFIX") or ROOT / "anakin_sdk/install/anakin_sdk").resolve()
    env_prefix = Path(os.environ.get("ANAKIN_ENV_PREFIX") or ROOT / "anakin_env/install/anakin_env").resolve()
    mc_prefix = Path(os.environ.get("ANAKIN_MC_PREFIX") or ROOT / "anakin_mc/install/anakin_mc").resolve()
    resources = env_prefix / "share/anakin_env/config"
    config = (args.config or resources / f"{mode}.yaml").resolve()
    data = read_yaml(config)
    if data.get("mode") != mode:
        raise ValueError(f"Selected {mode} mode differs from YAML mode: {config}")
    real_config = (args.real_config or resources / "real.yaml").resolve()
    if read_yaml(real_config).get("mode") != "real":
        raise ValueError(f"Real checks require mode: real in {real_config}")
    transport = data.get("transport")
    if (not isinstance(transport, dict) or transport.get("interface", "lo") != "lo" or
            type(transport.get("sdk_domain", 41)) is not int or
            not 1 <= transport.get("sdk_domain", 41) <= 232):
        raise ValueError("Simulation requires interface lo and a nonzero SDK domain")
    domain = transport.get("ros_domain") if isinstance(transport, dict) else None
    if isinstance(domain, str) and re.fullmatch(r"[+-]?[0-9]+", domain):
        domain = int(domain, 10)
    if type(domain) is not int or not 0 <= domain <= 232:
        raise ValueError(f"transport.ros_domain must be an integer in 0..232: {config}")
    if domain == 87:
        raise ValueError("ROS domain 87 is reserved for the real launcher")
    input_path = (args.input_config or resources / "inputs.yaml").resolve()
    inputs = read_yaml(input_path)
    primary = args.input or inputs.get("primary")
    if primary not in ("auto", "web", "gamepad", "remote"):
        raise ValueError(f"Invalid primary input in {input_path}")
    if args.web_control and (primary not in ("web", "auto") or "web" not in inputs.get("enabled_sources", [])):
        raise ValueError("--web-control requires an enabled web source and auto or web primary")
    env_command = [str(ROOT / "anakin_env/em_run.sh"), f"--{mode}", "--config", str(config), "--real-checks"]
    if args.real_config:
        env_command += ["--real-config", str(real_config)]
    if args.input_config:
        env_command += ["--input-config", str(input_path)]
    if args.input:
        env_command += ["--input", args.input]
    if args.env_ros_arg:
        env_command += ["--ros-args", *args.env_ros_arg]
    mc_command = [str(ROOT / "anakin_mc/em_run.sh"), *args.mc_ros_arg]
    base = os.environ.copy()
    base.pop("ANAKIN_LAUNCH_CHECK_ONLY", None)
    for key in ("ANAKIN_MC_SOCKET", "ANAKIN_MC_LOG", "ANAKIN_SIM_AUTH_SOCKET",
                "ANAKIN_SIM_REMOTE_SOCKET", "TELEMETRY_READ_ONLY", "ANAKIN_PREFIX"):
        base.pop(key, None)
    base.update(ROS_LOCALHOST_ONLY="1", TELEMETRY_ROS_LOCALHOST_ONLY="1",
                RMW_IMPLEMENTATION="rmw_fastrtps_cpp")
    base.update(ANAKIN_SDK_PREFIX=str(sdk_prefix), ROS_DOMAIN_ID=str(domain))
    environments = {
        "ENV": dict(base, ANAKIN_PREFIX=str(env_prefix)),
        "MC": dict(base, ANAKIN_PREFIX=str(mc_prefix)),
    }
    commands = {"ENV": env_command, "MC": mc_command}
    for name, command in (commands.items() if args.dry_run else ()):
        checked = subprocess.run(command, env=dict(environments[name], ANAKIN_LAUNCH_CHECK_ONLY="1"),
                                 stdin=subprocess.DEVNULL, check=False)
        if checked.returncode:
            raise ValueError(f"{name} installation preflight failed; build the locked version first")
    if args.full or not args.no_ui:
        commands["observer"] = ["bash", "-ec",
            'source /opt/ros/humble/setup.bash; source "$1"; exec /usr/bin/python3 "$2" "$3"',
            "observer", str(sdk_prefix / "local_setup.bash"),
            str(ROOT / "scripts/real_robot/observe.py")]
        environments["observer"] = base.copy()
    if not args.no_simulator:
        simulator = ROOT / "unitree_mujoco/simulate/build/unitree_mujoco"
        scene = ROOT / "unitree_mujoco/unitree_robots/g1/scene_29dof.xml"
        if args.dry_run and (not os.access(simulator, os.X_OK) or not scene.is_file()):
            raise ValueError("Simulator not built or missing; see README.md for Unitree MuJoCo build instructions")
        sdk_domain = transport.get("sdk_domain", 41)
        interface = transport.get("interface", "lo")
        commands["SIM"] = [str(simulator), "-r", "g1", "-i", str(sdk_domain), "-n", interface, "-t", "1", "-s", str(scene)]
        environments["SIM"] = dict(base, ANAKIN_SIM_ODOMETRY_TOPIC=transport.get("odometry_topic", "rt/odommodestate"))
        mappings = inputs.get("gamepad", {}).get("mappings", [])
        if mappings:
            environments["SIM"].setdefault("SDL_GAMECONTROLLERCONFIG", "\n".join(mappings))
        unitree = Path(base.get("UNITREE_SDK2_PREFIX") or "/usr/local")
        libraries = [str(unitree / "lib"), str(unitree / "lib64")]
        if base.get("LD_LIBRARY_PATH"):
            libraries.append(base["LD_LIBRARY_PATH"])
        environments["SIM"]["LD_LIBRARY_PATH"] = os.pathsep.join(libraries)
    if not args.no_ui:
        ui = ROOT / "anakin_env/ui/em_run.sh"
        setup = sdk_prefix / "share/anakin_sdk/local_setup.bash"
        if args.dry_run and (not os.access(ui, os.X_OK) or not setup.is_file()):
            raise ValueError("UI launcher or SDK ROS setup missing; initialize and build first")
        commands["UI"] = [str(ui), "--domain", str(domain), "--ros-setup", str(setup)]
        commands["UI"] += ["--host", "127.0.0.1", "--port", str(args.port)]
        if not args.web_control:
            commands["UI"].append("--read-only")
        environments["UI"] = base.copy()
        if (args.web_control and primary == "auto" and "remote" in inputs.get("enabled_sources", [])
                and inputs.get("remote", {}).get("channel") == "lowstate"
                and (not args.no_simulator or args.sim_socket_dir)):
            environments["UI"]["ANAKIN_SIM_REMOTE_SOCKET"] = ""  # filled with the private path on launch
    return commands, environments, mode, domain, transport.get("sdk_domain", 41)


def stop(children):
    # Only Popen-owned children are signaled. Poll/reap before signaling prevents PID reuse.
    for signum, timeout in ((signal.SIGINT, 2.0), (signal.SIGTERM, 2.0), (signal.SIGKILL, 1.0)):
        active = [child for child in children if child.poll() is None]
        if not active:
            break
        for child in active:
            try:
                if getattr(child, "anakin_group", False):
                    os.killpg(child.pid, signum)
                else:
                    child.send_signal(signum)
            except ProcessLookupError:
                pass
        deadline = time.monotonic() + timeout
        while any(child.poll() is None for child in active) and time.monotonic() < deadline:
            time.sleep(0.05)
    for child in children:
        child.wait()


class Simulation(McSupervisor):
    def __init__(self, work, commands, environments, logs, stack):
        self.work = work
        self.commands = commands
        self.environments = environments
        self.logs = logs
        self.stack = stack
        self.children = {}
        self.mc_log_path = logs["MC"] / "console.log"
        self.mc_error = ""
        self.mc_since = None

    def other_mc(self):
        # The observer checks for publishers in this simulation domain only.
        return False

    def start_mc(self):
        self.launch("MC")

    def stop_mc(self, child):
        stop([child])

    def launch(self, name):
        command = self.commands[name]
        paths = {"MC": self.mc_log_path, "UI": self.logs["ENV"] / "ui.log",
                 "SIM": self.logs["ENV"] / "simulator.log", "observer": self.logs["ENV"] / "observer.log"}
        with ExitStack() as files:
            output = files.enter_context(paths[name].open("a")) if name in paths else None
            child = subprocess.Popen(command, env=self.environments[name], stdin=subprocess.DEVNULL,
                                     stdout=output, stderr=subprocess.STDOUT if output else None,
                                     cwd=Path(command[0]).parent if name == "SIM" else ROOT,
                                     start_new_session=True)
        child.anakin_group = True
        self.children[name] = child
        print(f"[START] {name} pid={child.pid}", flush=True)

    def ui_ready(self, args):
        connection = HTTPConnection("127.0.0.1", args.port, timeout=.3)
        try:
            connection.request("GET", "/api/health")
            result = json.load(connection.getresponse())
        except (OSError, HTTPException, ValueError):
            return False
        finally:
            connection.close()
        if (not isinstance(result, dict) or result.get("domain_id") != self.environments["UI"]["ROS_DOMAIN_ID"]
                or result.get("read_only") is not (not args.web_control)):
            raise ValueError("UI domain or control permissions differ from this launch")
        return result.get("ready")

    def supervise(self, args, interrupted):
        sockets = args.sim_socket_dir or self.work
        if not args.no_simulator or args.sim_socket_dir:
            for name in ("SIM", "ENV"):
                if name in self.environments:
                    self.environments[name]["ANAKIN_SIM_AUTH_SOCKET"] = str(sockets / "auth.sock")
            if "ANAKIN_SIM_REMOTE_SOCKET" in self.environments.get("UI", {}):
                for name in ("SIM", "UI"):
                    if name in self.environments:
                        self.environments[name]["ANAKIN_SIM_REMOTE_SOCKET"] = str(sockets / "remote.sock")
        if "observer" in self.commands:
            self.commands["observer"].append(str(self.work / "feedback.json"))
        server = None
        if "UI" in self.commands:
            with socket.socket() as probe:
                probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                probe.bind(("127.0.0.1", args.port))
            server = self.stack.enter_context(socket.socket(socket.AF_UNIX))
            server.bind(str(self.work / "mc.sock"))
            server.listen(8)
            server.settimeout(.05)
            self.environments["UI"].update(ANAKIN_MC_SOCKET=str(self.work / "mc.sock"),
                                           ANAKIN_MC_LOG=str(self.mc_log_path))
        for name in ("SIM", "observer", "ENV", "UI"):
            if name in self.commands:
                self.launch(name)
        announce = bool(server)
        next_check = 0.
        pending = args.full
        deadline = time.monotonic() + 45
        while not interrupted():
            if not args.full:
                self.monitor_mc()
            for name, child in self.children.items():
                code = child.poll()
                if code is not None:
                    print(f"{name} exited ({code}); stopping this launch.", file=sys.stderr)
                    return code if code >= 0 else 128 - code
            if announce and time.monotonic() >= next_check:
                next_check = time.monotonic() + .5
                if self.ui_ready(args):
                    print(f"UI http://127.0.0.1:{args.port}/  Data Source ws://127.0.0.1:{args.port}/ws", flush=True)
                    announce = False
            if pending:
                if time.monotonic() >= deadline:
                    raise ValueError("Timeout waiting for fresh Disarmed Env feedback")
                if self.passive():
                    reply = self.mc("start")
                    if reply["state"] == "error":
                        raise ValueError(reply["message"])
                    pending = False
            elif args.full:
                self.monitor_mc()
                if self.mc_error:
                    raise ValueError(self.mc_error)
            if server and not pending:
                self.serve(server)
            else:
                time.sleep(.03)
        return 128 + interrupted()


def run(args):
    commands, environments, mode, domain, sdk_domain = prepare(args)
    print(f"AnakinC: mode={mode}, real_checks=enabled (simulated authority), ROS_DOMAIN_ID={domain}", flush=True)
    if args.dry_run:
        for name, command in commands.items():
            if name == "MC" and not args.full:
                name = "MC (on demand)"
            print(f"{name}: {shlex.join(command)}")
        return 0
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ") + f"-{os.getpid()}"
    logs = {}
    for name, package in (("ENV", "anakin_env"), ("MC", "anakin_mc")):
        directory = ROOT / package / "log" / f"run-{stamp}"
        directory.mkdir(parents=True)
        environments[name]["ROS_LOG_DIR"] = str(directory / "ros")
        logs[name] = directory
    print(f"ENV ROS logs: {logs['ENV'] / 'ros'}\nMC output: {logs['MC'] / 'console.log'}", flush=True)
    received_signal = 0

    def requested(signum, _frame):
        nonlocal received_signal
        received_signal = signum

    previous = {signum: signal.signal(signum, requested) for signum in (signal.SIGINT, signal.SIGTERM)}
    try:
        with ExitStack() as stack:
            for key in (f"ros-{domain}", f"sdk-{sdk_domain}"):
                lock = stack.enter_context(socket.socket(socket.AF_UNIX))
                lock.bind(f"\0anakin-sim-{os.getuid()}-{key}")
            work = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="anakin-sim-")))
            session = Simulation(work, commands, environments, logs, stack)
            try:
                return session.supervise(args, lambda: received_signal)
            finally:
                stop(list(reversed(session.children.values())))
    finally:
        for signum, handler in previous.items():
            signal.signal(signum, handler)


def main():
    args = parse_arguments()
    try:
        return run(args)
    except (OSError, ValueError) as error:
        print(f"AnakinC: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
