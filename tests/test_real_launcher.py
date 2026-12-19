"""No robot or installed binaries needed."""
import json
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_true as real


class LauncherTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.session = real.Session(self.work, self.work)
        self.session.launch = Mock()

    def sample(self, **updates):
        data = dict(ready=True, mc=False, seen=time.monotonic())
        data.update(updates)
        (self.work / "feedback.json").write_text(json.dumps(data))

    def test_mc_requires_recent_disarmed_feedback(self):
        for flags in (dict(ready=False), dict(seen=time.monotonic() - 2), dict(mc=True)):
            self.sample(**flags)
            self.assertEqual(self.session.mc("start")["state"], "error")
        self.session.launch.assert_not_called()

    @patch.object(real, "processes", return_value={})
    def test_single_start(self, _):
        self.sample()
        self.assertEqual(self.session.mc("status")["state"], "stopped")
        self.assertEqual(self.session.mc("start")["state"], "starting")
        child = Mock()
        child.poll.return_value = None
        self.session.children["MC"] = child
        self.assertEqual(self.session.mc("start")["state"], "starting")
        self.sample(mc=True)
        self.assertEqual(self.session.mc("start")["state"], "running")
        self.session.launch.assert_called_once_with("MC", [real.ENTRY["MC"]])

    @patch.object(real, "stop")
    def test_mc_timeout_allows_retry(self, stop):
        self.sample()
        child = Mock()
        child.poll.return_value = None
        self.session.children["MC"] = child
        self.session.mc_since = time.monotonic() - 61
        self.assertEqual(self.session.mc("status")["state"], "error")
        stop.assert_called_once_with([child])
        self.assertNotIn("MC", self.session.children)
        self.assertIn("timed out", (self.work / "MC.log").read_text())
        with patch.object(real, "processes", return_value={}):
            self.sample()
            self.assertEqual(self.session.mc("start")["state"], "starting")

    def test_bad_network_stops_before_dds(self):
        with patch.object(sys, "argv", ["em_run_true.sh"]), patch.object(
                real.network, "check", side_effect=ValueError("link down")), patch.object(
                real.subprocess, "run") as command, self.assertRaisesRegex(ValueError, "link down"):
            real.main(real.options())
        command.assert_not_called()

    def test_default_and_full(self):
        for cli, expected in (([], {"ENV", "UI"}), (["--full"], {"ENV", "MC", "UI"})):
            with patch.object(sys, "argv", ["em_run_true.sh", *cli]), patch.object(
                    real.network, "check") as network, patch.object(real.subprocess, "run") as command, patch.object(
                    real, "preflight") as checks, patch.object(real, "ROOT", self.work), patch.object(
                    real.Session, "run") as session:
                args = real.options()
                real.main(args)
                network.assert_called_once()
                command.assert_called_once_with([real.TOOLS / "check_dds.sh", "enp2s0"], check=True)
                checks.assert_called_once_with(args, expected)
                self.assertEqual(session.call_args.args[1], expected)
                self.assertIn("--read-only", real.ui_args(args))

    def test_reject_active_config(self):
        with patch.object(real, "read_yaml", return_value={"mode": "real", "initial_state": "hold"}):
            with self.assertRaises(ValueError):
                real.config("enp2s0")


if __name__ == "__main__":
    unittest.main()
