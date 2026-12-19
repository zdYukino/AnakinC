"""Integration: isolated local ROS domain, fake Env, installed MC + real read-only UI."""
from argparse import Namespace
from contextlib import ExitStack
import json
from pathlib import Path
import socket
import sys
import tempfile
import threading
import time
from urllib.request import Request, urlopen
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_true as real

FAKE_ENV = """#!/bin/bash
set -e
source /opt/ros/humble/setup.bash
source "$ANAKIN_SDK_PREFIX/local_setup.bash"
exec /usr/bin/python3 - <<'END'
import rclpy
from rclpy.qos import qos_profile_sensor_data
from anakin_sdk.msg import RobotStateFrame
rclpy.init()
node = rclpy.create_node("fixture_env")
pub = node.create_publisher(RobotStateFrame, "/anakin/state", qos_profile_sensor_data)
frame = RobotStateFrame()
frame.joints.position = [0.] * 29
frame.validity = 3
while rclpy.ok():
    frame.state_seq += 1
    frame.sdk_tick += 1
    pub.publish(frame)
    rclpy.spin_once(node, timeout_sec=.01)
END
"""


class Done(Exception):
    pass


def smoke():
    if real.processes():
        raise RuntimeError("Stop active Env and MC before this isolated test")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    args = Namespace(mode="monitor", interface="fixture", port=port)
    base = f"http://127.0.0.1:{port}"
    results = []

    def requests():
        for method in ("GET", "POST", "POST"):
            req = Request(base + "/api/mc", method=method,
                          headers={"Origin": base, "X-Anakin-MC": "start"})
            with urlopen(req, timeout=6) as response:
                results.append(json.load(response)["state"])
        for _ in range(80):
            with urlopen(base + "/api/mc", timeout=6) as response:
                if json.load(response)["state"] == "running":
                    with urlopen(base + "/api/mc/logs", timeout=6) as logs:
                        lines = json.load(logs)["lines"]
                        assert any("Starting local MC" in line for line in lines)
                        assert any("Native MC instance" in line for line in lines)
                        print("MC log API verified", len(lines), "lines")
                    results.append("running")
                    return
            time.sleep(.25)

    with ExitStack() as stack:
        work = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        fake = work / "env.sh"
        fake.write_text(FAKE_ENV)
        fake.chmod(0o755)
        stack.enter_context(patch.dict(real.ENTRY, ENV=fake))
        stack.enter_context(patch.object(real, "DOMAIN", 176))
        session = real.Session(work, work)
        serve = session.serve
        thread = threading.Thread(target=requests, daemon=True)
        def test_api(server):
            if thread.ident is None:
                thread.start()
            serve(server)
            if not thread.is_alive():
                raise Done
        session.serve = test_api
        try:
            session.run(args, {"ENV", "UI"}, stack)
        except Done:
            print(results)
            assert results[:2] == ["stopped", "starting"] and results[2] in ("starting", "running")
            assert len(results) == 4 and results[3] == "running"
            assert session.passive()
        finally:
            real.stop(list(session.children.values()))
            for log in work.glob("*.log"):
                print(log.name, log.read_text()[-450:])


if __name__ == "__main__":
    smoke()
