import importlib.util
import io
import os
import unittest
from types import SimpleNamespace
from unittest import mock

spec = importlib.util.spec_from_file_location("kea_socket_check", os.path.join(os.path.dirname(__file__), "..", "files", "kea-socket-check.py"))
socket_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(socket_check)

PACKET_SOCKETS = """\
sk               RefCnt Type Proto  Iface R Rmem   User   Inode
0000000000000000 3      3    0003   4     1 0      0      100
0000000000000000 3      3    0003   -1    1 0      0      101
0000000000000000 3      3    0003   6     1 0      0      999
"""


class SocketCheck(unittest.TestCase):
    def find_problem(self, state, ifindexes, inodes=("100", "101"), enabled=True, top=0, usable=True):
        def run(*command):
            if "is-active" in command:
                return SimpleNamespace(stdout=state + "\n", returncode=0)
            if "is-enabled" in command:
                return SimpleNamespace(stdout="", returncode=0 if enabled else 1)
            return SimpleNamespace(stdout="PID\n1\n", returncode=top)

        with mock.patch.object(socket_check, "run", run), \
                mock.patch.object(socket_check, "read_ifindex", ifindexes.get), \
                mock.patch.object(socket_check, "is_usable", lambda _: usable), \
                mock.patch.object(socket_check, "socket_inodes", lambda _: set(inodes)), \
                mock.patch.object(socket_check, "open", mock.mock_open(read_data=PACKET_SOCKETS), create=True):
            return socket_check.find_problem(list(ifindexes))

    def test_sockets_of_other_processes_are_ignored(self):
        self.assertEqual({4, -1}, socket_check.bound_ifindexes(PACKET_SOCKETS, {"100", "101"}))

    def test_running(self):
        self.assertIsNone(self.find_problem("active", {"Vlan1": 4}))
        self.assertIsNone(self.find_problem("active", {"Vlan1": 4, "Vlan2": None}))
        self.assertIsNone(self.find_problem("active", {"Vlan1": 6}, top=1))
        self.assertEqual("kea has no socket on Vlan2 (ifindex 6)", self.find_problem("active", {"Vlan1": 4, "Vlan2": 6}))

    def test_unusable_interfaces_are_left_to_kea(self):
        self.assertIsNone(self.find_problem("active", {"Vlan1": 6}, usable=False))

    def test_usable(self):
        def is_usable(flags, operstate, address="1: Vlan1 inet 10.0.0.1/24"):
            files = {"flags": flags, "operstate": operstate}
            with mock.patch.object(socket_check, "open", lambda path, **_: io.StringIO(files[os.path.basename(path)]), create=True), \
                    mock.patch.object(socket_check, "run", lambda *_: SimpleNamespace(stdout=address)):
                return socket_check.is_usable("Vlan1")

        self.assertTrue(is_usable("0x1003\n", "up\n"))
        self.assertTrue(is_usable("0x1003\n", "unknown\n"))
        self.assertFalse(is_usable("0x1003\n", "down\n"))
        self.assertFalse(is_usable("0x1003\n", "lowerlayerdown\n"))
        self.assertFalse(is_usable("0x1002\n", "unknown\n"))
        self.assertFalse(is_usable("0x1003\n", "up\n", address=""))
        self.assertFalse(socket_check.is_usable("does-not-exist"))

    def test_stopped(self):
        for state in ("inactive", "failed"):
            with self.subTest(state):
                self.assertIn("kea is stopped", self.find_problem(state, {"Vlan1": 4}))
                self.assertIsNone(self.find_problem(state, {"Vlan1": 4, "Vlan2": None}))
                self.assertIsNone(self.find_problem(state, {"Vlan1": 4}, enabled=False))

    def test_starting_or_stopping(self):
        for state in ("activating", "deactivating"):
            self.assertIsNone(self.find_problem(state, {"Vlan1": 6}))
