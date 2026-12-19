"""Run against a freshly launched local Anakin simulation only (default profile)."""
import argparse
import asyncio
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import json
import time
from urllib.request import Request, urlopen

import websockets

URL = "http://127.0.0.1:8877"
BUTTONS = "R1 L1 Start Select R2 L2 F1 F3 A B X Y Up Right Down Left".split()


def api(path, start=False):
    request = Request(URL + "/api/" + path, data=b"" if start else None,
                      headers={"Origin": URL, "X-Anakin-MC": "start"})
    with urlopen(request, timeout=4) as response:
        return json.load(response)


async def verify(endpoint=None, full=False, web=False, negative=None):
    health = api("health")
    if not health["ready"] or health["domain_id"] != "177" or not __debug__:
        raise RuntimeError("Refusing non-default simulation or disabled assertions")
    readonly = health["read_only"]
    if endpoint:
        assert readonly == (not web)
    async with websockets.connect(URL.replace("http:", "ws:") + "/ws", origin=URL) as ws:
        state, frames, remote, transitions, errors = {}, [], {}, [], []

        async def receive():
            async for message in ws:
                packet = json.loads(message)
                kind = packet["kind"]
                if kind == "hello":
                    assert packet["domain_id"] == "177"
                if kind == "error":
                    errors.append(packet)
                if kind == "control_state" and packet.get("available"):
                    assert packet["runtime_mode"] == packet["mode"] == "sim", packet
                    state.update(packet)
                    if not transitions or transitions[-1] != state["state"]:
                        transitions.append(state["state"])
                        print(state["state"], state["active_source"], state["sdk_publish_count"], flush=True)
                if kind == "batch":
                    for snap in packet["snapshots"]:
                        data = snap["data"]
                        if snap["topic"] == "/anakin/state":
                            frames.append(data)
                        else:
                            for item in data["status"]:
                                if item["name"] == "anakin_env/input/remote":
                                    remote.update({e["key"]: e["value"] for e in item["values"]})

        task = asyncio.create_task(receive())
        await ws.send(json.dumps(dict(v=1, kind="subscribe", subscriptions=[
            dict(topic=topic, fields=[], qos="auto") for topic in ("/anakin/state", "/anakin/input_state")])))

        async def wait_until(predicate, timeout=5):
            end = time.monotonic() + timeout
            while not predicate():
                if task.done():
                    await task
                    raise RuntimeError("Disconnected")
                assert time.monotonic() < end, (state, remote, errors)
                await asyncio.sleep(.03)

        await wait_until(lambda: len(frames) >= 10 and remote and state.get("factory_mode_valid"))
        original = state["environment"]

        async def control(operation, **data):
            assert state["environment"] == original and not task.done()
            await ws.send(json.dumps(dict(v=1, kind="control", operation=operation, **data)))

        assert state["factory_mode"] == "ai" and state["factory_fsm_id"] == 0, state
        assert state["state"] == "disarmed" and not state["authority_owned"]
        assert all(f["sdk_publish_count"] == 0 and len(f["joints"]["position"]) == 29 for f in frames)
        assert frames[-1]["sdk_tick"] > frames[0]["sdk_tick"] and frames[-1]["validity"] & 55 == 55
        assert frames[-1]["torso_imu_receive_seq"] > frames[0]["torso_imu_receive_seq"]
        def factory(command):
            with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as client:
                client.bind("")
                client.settimeout(1)
                client.connect(str(endpoint))
                client.send(command.encode())
                assert client.recv(64) == b"ok"

        if endpoint and not web:
            for fsm in (1, 500, 0):
                factory(f"SET {fsm}")
                await wait_until(lambda: state["factory_fsm_id"] == fsm)
            print("PASS FSM 1, 500, 0")
        if full:
            await wait_until(lambda: api("mc")["state"] == "running", 60)
        initial_mc = api("mc")["state"]
        if endpoint and not full:
            assert initial_mc == "stopped", initial_mc
        if initial_mc == "stopped":
            for _ in range(2):
                assert api("mc", True)["state"] in ("starting", "running")
        await wait_until(lambda: api("mc")["state"] == "running", 60)
        assert api("mc/logs")["lines"]
        print("MC", initial_mc, "→ running, logs available", flush=True)
        await control("activate")
        if readonly:
            await wait_until(lambda: errors)
            assert errors[-1]["code"] == "CONTROL_REJECTED" and not state["owned"]
            assert not state["sdk_publish_count"]
            print("PASS read-only, zero writes")
            task.cancel()
            return
        await wait_until(lambda: state["owned"])
        assert state["sim_remote"] and not state["actions"]["hold"] and not state["actions"]["foundationloco"]

        async def sample(keys=0, seconds=.22, axes=(0, 0, 0, 0)):
            end = time.monotonic() + seconds
            while time.monotonic() < end:
                assert not errors and state["owned"], (errors, state)
                await control("remote", keys=keys, axes=axes)
                await asyncio.sleep(.035)

        await sample()
        await sample(0xf0, .4, (.25, -.5, .75, -1))
        assert remote["online"] == "true" and frames[-1]["validity"] & 8, remote
        assert [float(remote["axis." + a]) for a in ("left_x", "left_y", "right_x", "right_y")] == [.25, -.5, .75, -1]
        assert {k for k in BUTTONS if remote["button." + k] == "true"} == {"L2", "R2", "F1", "F3"}
        await sample()
        assert all(remote["button." + k] == "false" for k in BUTTONS)
        if negative in ("denied", "timeout"):
            factory("DENY 1" if negative == "denied" else "SILENT 1")
        await sample(0x403)
        if negative:
            if negative == "lost":
                await sample(0, .5)
                assert state["authority_owned"] and state["sdk_publish_count"] > 0, state
                factory("SET 1")
            await sample(0, 1.8)
            assert state["state"] == "fault" and not state["authority_owned"], state
            count = state["sdk_publish_count"]
            assert negative == "lost" or count == 0
            await sample(0, .4)
            assert state["sdk_publish_count"] == count
            await control("release")
            print("PASS", negative, "fault, final writes", count)
            task.cancel()
            return
        await sample(0, 2.4)
        assert state["state"] == "hold" and state["authority_owned"], state
        await sample(0x4001)
        await sample(0, 2)
        assert state["state"] == "foundationloco" and any(f["execution_authorized"] for f in frames), state
        await sample(0x4003)
        await sample(0, .6)
        await control("release")
        await wait_until(lambda: not state["owned"] and not state["authority_owned"] and remote["online"] == "false")
        count = state["sdk_publish_count"]
        await asyncio.sleep(.5)
        assert count > 0 and state["sdk_publish_count"] == count
        assert state["factory_mode_valid"] and not state["factory_mode"] and not errors
        assert transitions == ["disarmed", "align", "hold", "preparing", "foundationloco", "damping", "disarmed"]
        print("PASS virtual remote, authority, policy, release", count, "writes", len(frames), "snapshots")
        task.cancel()


def matrix():
    root = Path(__file__).resolve().parents[1]
    cases = [(False, False, None), (True, False, None), (False, True, None), (True, True, None)]
    cases += [(False, True, failure) for failure in ("denied", "timeout", "lost")]
    for full, web, negative in cases:
        with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
            args = ["./em_run.sh", "--port", "8877"]
            if full:
                args.append("--full")
            if web:
                args.append("--web-control")
            print("TEST", *args, negative or "", flush=True)
            with socket.socket() as probe:
                probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                probe.bind(("127.0.0.1", 8877))
            env = dict(os.environ, TMPDIR=tmp)
            child = subprocess.Popen(args, cwd=root, env=env)
            try:
                deadline = time.monotonic() + 90
                while time.monotonic() < deadline:
                    assert child.poll() is None, "launcher exited"
                    try:
                        if api("health")["ready"]:
                            break
                    except OSError:
                        pass
                    time.sleep(.25)
                else:
                    raise TimeoutError("gateway")
                endpoint, = Path(tmp).glob("anakin-sim-*/auth.sock")
                assert endpoint.is_socket()
                asyncio.run(verify(endpoint, full, web, negative))
            finally:
                child.terminate()
                child.wait(timeout=15)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix", action="store_true", help="launch fresh simulations for all cases")
    if parser.parse_args().matrix:
        matrix()
    else:
        asyncio.run(verify())
