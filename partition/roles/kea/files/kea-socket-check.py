#!/usr/bin/env python3
"""Restarts kea if it does not serve requests on all of its listening interfaces.

Kea keeps running on a stale socket when a listening interface gets recreated (e.g. swss restart or config reload).
So it is restarted unless it has a packet socket bound to the current ifindex of every listening interface.
Interfaces that are not running or have no address are ignored, because kea retries to open these sockets on its own.
If the interface reappears while systemd still stops kea, systemd does not start it again, so this is done here, too.
"""
import argparse
import os
import subprocess
import sys
import time

SERVICE = "kea.service"
IFF_UP = 0x1
# has to be longer than service-sockets-retry-wait-time of kea, so that kea can open its sockets on its own
RECHECK_SECONDS = 10


def run(*command):
    return subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, universal_newlines=True)


def read_ifindex(interface):
    """Returns None if the interface does not exist."""
    try:
        with open(f"/sys/class/net/{interface}/ifindex", encoding="ascii") as f:
            return int(f.read())
    except OSError:
        return None


def is_usable(interface):
    """Returns whether kea is able to open a socket on the interface, it has to be running and to have an address."""
    try:
        with open(f"/sys/class/net/{interface}/flags", encoding="ascii") as f:
            flags = int(f.read(), 16)
        with open(f"/sys/class/net/{interface}/operstate", encoding="ascii") as f:
            operstate = f.read().strip()
    except OSError:
        return False
    # same condition as for the RUNNING flag, which is not part of the flags in sysfs
    if not flags & IFF_UP or operstate not in ("up", "unknown"):
        return False
    return bool(run("ip", "-4", "-o", "address", "show", "dev", interface).stdout.strip())


def socket_inodes(pids):
    inodes = set()
    for pid in pids:
        try:
            fds = os.listdir(f"/proc/{pid}/fd")
        except OSError:
            continue
        for fd in fds:
            try:
                target = os.readlink(f"/proc/{pid}/fd/{fd}")
            except OSError:
                continue
            if target.startswith("socket:["):
                inodes.add(target[len("socket:["):-1])
    return inodes


def bound_ifindexes(packet_sockets, inodes):
    """Returns the interface indexes the given sockets are bound to, expects the content of /proc/net/packet."""
    # sk RefCnt Type Proto Iface R Rmem User Inode
    rows = [line.split() for line in packet_sockets.splitlines()[1:]]
    return {int(row[4]) for row in rows if row[8] in inodes}


def find_problem(interfaces):
    """Returns the reason why kea has to be restarted, None if there is none."""
    state = run("systemctl", "is-active", SERVICE).stdout.strip()
    ifindexes = {interface: read_ifindex(interface) for interface in interfaces}

    if state == "active":
        top = run("docker", "top", SERVICE, "-eo", "pid")
        if top.returncode != 0:
            return None
        inodes = socket_inodes(top.stdout.split()[1:])
        with open("/proc/net/packet", encoding="ascii") as f:
            bound = bound_ifindexes(f.read(), inodes)
        for interface, ifindex in ifindexes.items():
            if ifindex is not None and ifindex not in bound and is_usable(interface):
                return f"kea has no socket on {interface} (ifindex {ifindex})"

    elif state in ("inactive", "failed"):
        enabled = run("systemctl", "--quiet", "is-enabled", SERVICE).returncode == 0
        if enabled and None not in ifindexes.values():
            return "kea is stopped although all listening interfaces exist"

    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("interfaces", nargs="*", metavar="interface")
    interfaces = parser.parse_args().interfaces

    if find_problem(interfaces) is None:
        return 0

    # kea might just be starting, stopping or waiting for its next retry, so look again before restarting it
    time.sleep(RECHECK_SECONDS)
    problem = find_problem(interfaces)
    if problem is None:
        return 0

    print(f"{problem}, restarting {SERVICE}", flush=True)
    return subprocess.run(["systemctl", "restart", SERVICE]).returncode


if __name__ == "__main__":
    sys.exit(main())
