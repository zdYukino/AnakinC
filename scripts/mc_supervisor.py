"""Manage a single launcher-owned MC over a private Unix socket."""
from datetime import datetime
import json
import socket
import time


class McSupervisor:
    """Subclasses supply process ownership, launch and stop operations."""

    def feedback(self):
        try:
            return json.loads((self.work / "feedback.json").read_text())
        except FileNotFoundError:
            return {}

    def mc_log(self, message):
        with self.mc_log_path.open("a") as output:
            print(datetime.now().isoformat(timespec="seconds"), "[launcher]", message, file=output)

    def passive(self):
        info = self.feedback()
        return info.get("ready") and 0 <= time.monotonic() - info["seen"] < .04

    def monitor_mc(self):
        child = self.children.get("MC")
        if not child:
            return
        if child.poll() is not None:
            self.mc_error = f"MC exited ({child.returncode}). Check MC.log"
        elif self.mc_since is None:
            return
        elif self.feedback().get("mc"):
            self.mc_since = None
            self.mc_log("MC ROS publisher online")
            return
        elif time.monotonic() - self.mc_since > 60:
            self.mc_error = "MC startup timed out. Check MC.log"
            self.stop_mc(child)
        else:
            return
        self.mc_log(self.mc_error)
        del self.children["MC"]

    def mc(self, command):
        self.monitor_mc()
        if "MC" in self.children:
            if self.mc_since is None:
                return dict(state="running", message="MC process running")
            return dict(state="starting", message="Waiting for MC ROS publisher")
        if command == "start":
            if not self.passive():
                self.mc_error = "No fresh Disarmed Env feedback"
            elif self.feedback().get("mc") or self.other_mc():
                self.mc_error = "Another MC is already running"
            else:
                try:
                    self.mc_log("Starting local MC")
                    self.start_mc()
                except OSError as error:
                    self.mc_error = str(error)
                else:
                    self.mc_since = time.monotonic()
                    self.mc_error = ""
                    return dict(state="starting", message="Starting MC")
            self.mc_log(self.mc_error)
        return dict(state="error" if self.mc_error else "stopped", message=self.mc_error)

    def serve(self, server):
        try:
            conn, _ = server.accept()
        except socket.timeout:
            return
        with conn:
            conn.settimeout(.5)
            try:
                with conn.makefile("rb") as reader:
                    request = reader.readline(16)
                if request in (b"start\n", b"status\n"):
                    conn.sendall(json.dumps(self.mc(request.decode().strip())).encode() + b"\n")
            except OSError:
                pass
