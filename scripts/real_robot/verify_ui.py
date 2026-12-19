"""Check the actual UI protocol using its own installed websocket dependency."""
import asyncio
import json
import sys

import websockets


async def verify(port):
    async with websockets.connect(f"ws://127.0.0.1:{port}/ws") as ws:
        topic = "/anakin/state"
        await ws.send(json.dumps(dict(v=1, kind="subscribe", subscriptions=[
            dict(topic=topic, fields=["state_seq"], qos="auto")])))
        previous = None
        while True:
            packet = json.loads(await ws.recv())
            if packet["kind"] == "error":
                raise ValueError(packet)
            for snap in packet.get("snapshots", []):
                if snap["topic"] != topic:
                    continue
                state = snap["data"]
                if state["execution_authorized"] or state["sdk_publish_count"] or state["execution_mode"]:
                    raise ValueError("Env is not disarmed")
                if previous is not None and state["state_seq"] > previous:
                    print("[PASS] WebSocket /anakin/state advancing, Disarmed, SDK writes=0")
                    return
                previous = state["state_seq"]


if __name__ == "__main__":
    asyncio.run(asyncio.wait_for(verify(int(sys.argv[1])), 10))
