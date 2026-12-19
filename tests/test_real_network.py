"""Offline tests for G1 Ethernet preflight. Never call the host network tools."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.real_robot import network

IFACE, HOST, ROBOT = "enp2s0", "192.168.123.99", "192.168.123.161"
TARGET = HOST + "/24"
ORIGINAL = "192.168.1.50/24"


class NetworkTests(unittest.TestCase):
    def setUp(self):
        state = tempfile.TemporaryDirectory()
        self.addCleanup(state.cleanup)
        self.addresses = [ORIGINAL]
        self.route = dict(dev=IFACE, prefsrc=HOST)
        self.default = "wlp4s0"
        self.writes = []
        self.fail_ping = False
        for mock in (patch.dict(os.environ, XDG_STATE_HOME=state.name),
                     patch.object(network, "_run", self.command), patch("time.sleep")):
            mock.start()
            self.addCleanup(mock.stop)

    def command(self, *args):
        if args[0] == "sudo":
            args = args[1:]
        if args[:4] == ("ip", "-j", "-4", "address"):
            info = [dict(scope="global", local=item.split("/")[0], prefixlen=24)
                    for item in self.addresses]
            return json.dumps([dict(flags=["LOWER_UP", "MULTICAST"], addr_info=info, ifname=IFACE)])
        if args[:4] == ("ip", "-j", "-4", "route"):
            return json.dumps([self.route if "get" in args else dict(dev=self.default)])
        if args[:2] == ("nmcli", "-g"):
            return {"GENERAL.TYPE": "ethernet", "GENERAL.CON-UUID": "uuid",
                    "ipv4.method": "manual", "ipv4.dad-timeout": "-1"}[args[2]]
        if args[:4] == ("nmcli", "device", "modify", IFACE):
            self.writes.append(args)
            self.addresses = args[5].split(",")
            return ""
        if args[0] == "ping":
            self.assertEqual(args[-1], ROBOT)
            self.assertEqual(args[args.index("-I") + 1], IFACE)
            if self.fail_ping:
                raise ValueError("No answer")
            return "3/3"
        self.fail(args)

    def test_setup_idempotent_and_restore(self):
        network.setup(IFACE, HOST, ROBOT)
        self.assertEqual([item[5] for item in self.writes],
                         [ORIGINAL + "," + TARGET, TARGET, TARGET + "," + ORIGINAL])
        network.setup(IFACE, HOST, ROBOT)
        self.assertEqual(len(self.writes), 3)
        network.restore(IFACE)
        self.assertEqual(self.addresses, [ORIGINAL])
        self.assertEqual(self.writes[-1][-1], "-1")
        with self.assertRaisesRegex(ValueError, "No network snapshot"):
            network.restore(IFACE)

    def test_failed_ping_rolls_back_existing_secondary(self):
        self.fail_ping = True
        self.addresses.append(TARGET)
        with self.assertRaisesRegex(ValueError, "No answer"):
            network.setup(IFACE, HOST, ROBOT)
        self.assertEqual(self.addresses, [ORIGINAL, TARGET])

    def test_wrong_interface_or_gateway(self):
        self.addresses.insert(0, TARGET)
        for route in (dict(dev="wlp4s0", prefsrc=HOST), dict(dev=IFACE, prefsrc=HOST, gateway="gw"),
                      dict(dev=IFACE, prefsrc="192.168.1.50")):
            self.route = route
            with self.assertRaisesRegex(ValueError, "direct route"):
                network.check(IFACE, HOST, ROBOT)
        self.assertFalse(self.writes)

    def test_refuse_default_and_invalid_parameters(self):
        self.default = IFACE
        for args in ((IFACE, HOST, ROBOT), ("../bad", HOST, ROBOT), (IFACE, HOST, HOST),
                     (IFACE, HOST, "192.168.1.2")):
            with self.assertRaises(ValueError):
                network.setup(*args)
        self.assertFalse(self.writes)


if __name__ == "__main__":
    unittest.main()
