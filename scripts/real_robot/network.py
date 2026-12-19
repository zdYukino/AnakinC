"""Wired G1 preflight and reversible NetworkManager runtime address changes."""
import fcntl
import ipaddress
import json
import os
from pathlib import Path
import re
import subprocess
import time


def _run(*args):
    result = subprocess.run(args, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            env=dict(os.environ, LC_ALL="C"))
    if result.returncode:
        raise ValueError(f"{' '.join(args)} failed: {result.stderr.strip() or result.stdout.strip()}")
    return result.stdout.strip()


def _ip(*args):
    return json.loads(_run("ip", "-j", "-4", *args))


def _validate_interface(interface):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,14}", interface) or interface == "lo":
        raise ValueError("Expected a wired interface name")
    if (Path("/sys/class/net") / interface / "wireless").exists():
        raise ValueError(f"Expected Ethernet, found Wi-Fi on {interface}")


def _validate(interface, host, robot):
    _validate_interface(interface)
    network = ipaddress.IPv4Network(f"{host}/24", strict=False)
    for value in (host, robot):
        address = ipaddress.IPv4Address(value)
        if (address not in network or address in (network.network_address, network.broadcast_address)
                or address.is_multicast or address.is_loopback or address.is_unspecified):
            raise ValueError("Host and robot must be unicast IPv4 addresses on the same /24")
    if host == robot:
        raise ValueError("Host and robot addresses must differ")


def _addresses(interface):
    devices = _ip("address", "show", "dev", interface)
    if not devices or "LOWER_UP" not in devices[0]["flags"] or "MULTICAST" not in devices[0]["flags"]:
        raise ValueError(f"{interface}: check Ethernet carrier, multicast and IPv4 configuration")
    return [f"{a['local']}/{a['prefixlen']}" for a in devices[0]["addr_info"] if a["scope"] == "global"]


def check(interface, host, robot):
    """Check the actual kernel route, including source selection, before pinging."""
    _validate(interface, host, robot)
    if _addresses(interface)[:1] != [f"{host}/24"]:
        raise ValueError(f"{interface}: expected {host}/24 first for DDS. Run --setup-network")
    routes = _ip("route", "get", robot)
    if (not routes or routes[0].get("dev") != interface or routes[0].get("prefsrc") != host
            or routes[0].get("gateway")):
        raise ValueError(f"Expected a direct route to {robot} via {interface} from {host}")
    print(_run("ping", "-4", "-n", "-I", interface, "-c", "3", "-W", "1", "-w", "5", robot))
    print(f"[PASS] Network: {interface} {host}/24 -> {robot}")


def _profile(interface):
    kind = _run("nmcli", "-g", "GENERAL.TYPE", "device", "show", interface)
    uuid = _run("nmcli", "-g", "GENERAL.CON-UUID", "device", "show", interface)
    if kind != "ethernet" or not uuid:
        raise ValueError(f"Expected an active NetworkManager Ethernet connection on {interface}")
    if _run("nmcli", "-g", "ipv4.method", "connection", "show", "uuid", uuid) != "manual":
        raise ValueError(f"{interface}: use a manual IPv4 Ethernet profile to avoid overwriting DHCP leases")
    dad = _run("nmcli", "-g", "ipv4.dad-timeout", "connection", "show", "uuid", uuid)
    return uuid, dad


def _modify(interface, addresses, dad):
    # Use the active device only. Never edit the saved connection.
    checked = [str(ipaddress.IPv4Interface(value)) for value in addresses]
    prefix = [] if os.geteuid() == 0 else ["sudo"]
    _run(*prefix, "nmcli", "device", "modify", interface, "ipv4.addresses", ",".join(checked),
         "ipv4.dad-timeout", str(int(dad)))


def _wait(interface, expected):
    for _ in range(40):
        time.sleep(0.15)
        if _addresses(interface) == expected:
            return
    raise ValueError(f"{interface}: NetworkManager did not apply {expected} in order")


def _apply(interface, addresses, dad):
    # Reordering an existing NM list alone does not reorder kernel addresses.
    # Establish the new first IP before temporarily dropping the previous ones.
    first = addresses[:1]
    if len(addresses) > 1 and _addresses(interface)[:1] != first:
        _modify(interface, first, dad)
        _wait(interface, first)
    _modify(interface, addresses, dad)
    _wait(interface, addresses)


def _change(interface, host=None, robot=None):
    root = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "anakin/network"
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = root / f"{interface}.json"
    with (root / f"{interface}.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        current = _addresses(interface)
        uuid, dad = _profile(interface)
        defaults = _ip("route", "show", "default")
        if any(route.get("dev") == interface for route in defaults):
            raise ValueError(f"Refusing to reconfigure default-route interface {interface}")
        if path.exists():
            saved = json.loads(path.read_text())
            if (not isinstance(saved, dict) or not all(
                    isinstance(saved.get(key), list) and saved[key] and
                    all(isinstance(item, str) for item in saved[key]) for key in ("before", "after"))
                    or not isinstance(saved.get("dad"), str)):
                raise ValueError(f"Invalid network snapshot: {path}")
            if saved.get("uuid") != uuid:
                raise ValueError(f"Connection changed. Inspect {path} before restoring")
            if current == saved["before"]:
                path.unlink()  # NM already reverted this transient change.
                if host is None:
                    return
            elif host is None:
                allowed = saved["after"] + saved["before"]
                if any(item not in allowed for item in current):
                    raise ValueError(f"Unexpected addresses on {interface}. Inspect {path}")
                _apply(interface, saved["before"], saved["dad"])
                if _ip("route", "show", "default") != defaults:
                    raise ValueError(f"Default routes changed during restore. Inspect {path}")
                path.unlink()
                print(f"[PASS] Restored {interface} {saved['before']}")
                return
            elif current == saved["after"] and current[0] == f"{host}/24":
                return check(interface, host, robot)
            else:
                raise ValueError(f"Existing snapshot {path}. Run --restore-network first")
        if host is None:
            raise ValueError(f"No network snapshot for {interface}")
        target = f"{host}/24"
        if current[:1] == [target]:
            return check(interface, host, robot)
        for device in _ip("address", "show"):
            for addr in device["addr_info"]:
                if addr["local"] == host and (device["ifname"] != interface or addr["prefixlen"] != 24):
                    raise ValueError(f"Host IP {host} already assigned with a different interface or prefix")
        if not current:
            raise ValueError("Expected an existing static IPv4 address to restore")
        desired = [target] + [item for item in current if item != target]
        with path.open("x") as snapshot:
            json.dump(dict(uuid=uuid, before=current, after=desired, dad=dad), snapshot)
        modified = False
        try:
            if target not in current:
                _modify(interface, current + [target], "1500")
                modified = True
                _wait(interface, current + [target])
            _apply(interface, desired, "1500")
            if _ip("route", "show", "default") != defaults:
                raise ValueError("Unexpected default route change")
            check(interface, host, robot)
        except (Exception, KeyboardInterrupt):
            print(f"Setup failed. Restoring {interface} from {path}")
            if modified or _addresses(interface) != current:
                _apply(interface, current, dad)
            path.unlink()
            raise
        print(f"[PASS] Temporary configuration. Snapshot: {path}")


def setup(interface, host, robot):
    _validate(interface, host, robot)
    _change(interface, host, robot)


def restore(interface):
    _validate_interface(interface)
    _change(interface)
