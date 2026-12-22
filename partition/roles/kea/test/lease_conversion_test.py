import importlib.util
import os
import unittest

spec = importlib.util.spec_from_file_location("isc_to_kea", os.path.join(os.path.dirname(__file__), "..", "files", "isc-to-kea-leases.py"))
isc_to_kea = importlib.util.module_from_spec(spec)
spec.loader.exec_module(isc_to_kea)

HEADER = "address,hwaddr,client_id,valid_lifetime,expire,subnet_id,fqdn_fwd,fqdn_rev,hostname,state,user_context\n"
# 2026/12/22 08:00:00 UTC
NOW = 1797926400


def lease(ip, *statements, starts="2 2026/12/22 06:00:00", ends="4 2026/12/24 06:00:00", state="active"):
    lines = [f"starts {starts};", f"ends {ends};", f"binding state {state};", "next binding state free;", *statements]
    return f"lease {ip} {{\n" + "".join(f"  {line}\n" for line in lines) + "}\n"


def convert(text):
    return isc_to_kea.convert(text, NOW)


class LeaseConversion(unittest.TestCase):
    def test_active_lease(self):
        content, summary = convert("authoring-byte-order little-endian;\n\n" + lease(
            "10.0.0.1", "hardware ethernet ac:1f:6b:35:ac:62;", r'uid "\001\254\037k5\254b";', 'client-hostname "bmc, one";',
            'set vendor-class-identifier = "udhcp 1.23.1";'))

        self.assertEqual(HEADER + "10.0.0.1,ac:1f:6b:35:ac:62,01:ac:1f:6b:35:ac:62,172800,1798092000,1,0,0,,0,\n", content)
        self.assertEqual(["10.0.0.1"], summary["converted"])

    def test_client_ids_with_special_characters(self):
        for uid, expected in {
            r'"\001\254\037;5\254b"': "01:ac:1f:3b:35:ac:62",
            r'"\001\254\037 5\254b"': "01:ac:1f:20:35:ac:62",
            r'"\001\254\037{}\254b"': "01:ac:1f:7b:7d:ac:62",
            r'"\001\"\\\$1,b"': "01:22:5c:24:31:2c:62",
            "1:ac:1f:6b:35:ac:62": "01:ac:1f:6b:35:ac:62",
        }.items():
            with self.subTest(uid):
                content, _ = convert(lease("10.0.0.1", "hardware ethernet ac:1f:6b:35:ac:62;", f"uid {uid};"))
                self.assertEqual(expected, content.splitlines()[1].split(",")[2])

    def test_last_entry_of_an_address_wins(self):
        content, _ = convert(
            lease("10.0.0.1", "hardware ethernet ac:1f:6b:00:00:01;", r'uid "\001\254\037k\000\000\001";')
            + lease("10.0.0.1", "hardware ethernet ac:1f:6b:00:00:02;")
            + lease("10.0.0.2", "hardware ethernet ac:1f:6b:00:00:03;")
            + lease("10.0.0.2", "hardware ethernet ac:1f:6b:00:00:03;", state="free"))

        self.assertEqual(HEADER + "10.0.0.1,ac:1f:6b:00:00:02,,172800,1798092000,1,0,0,,0,\n", content)

    def test_leases_that_are_not_in_use_are_skipped(self):
        mac = "hardware ethernet ac:1f:6b:35:ac:62;"
        content, summary = convert(
            lease("10.0.0.1", state="abandoned")
            + lease("10.0.0.2", mac, ends="2 2026/12/22 07:00:00")
            + lease("10.0.0.3")
            + lease("10.0.0.4", mac, state="free", ends="never"))

        self.assertEqual(HEADER, content)
        self.assertEqual({"inactive": ["10.0.0.1", "10.0.0.4"], "expired": ["10.0.0.2"], "without mac": ["10.0.0.3"]}, summary["skipped"])

    def test_empty_file(self):
        self.assertEqual(HEADER, convert("")[0])

    def test_unsupported_content_fails(self):
        mac = "hardware ethernet ac:1f:6b:35:ac:62;"
        for name, text in {
            "infinite lease": lease("10.0.0.1", mac, ends="never"),
            "local time format": lease("10.0.0.1", mac, ends="epoch 1798092000"),
            "uid": lease("10.0.0.1", mac, "uid foo;"),
            "truncated file": lease("10.0.0.1", mac)[:-2],
        }.items():
            with self.subTest(name), self.assertRaises(ValueError):
                convert(text)
