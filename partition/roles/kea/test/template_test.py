import json
import os
import unittest

import yaml
from ansible.template import Templar

from test import read_template_file


class KeaConfig(unittest.TestCase):
    def render(self, **kwargs):
        result = Templar(loader=None, variables={**dict(
            kea_listening_interfaces=["vlan4000"],
            kea_default_lease_time=600,
            kea_max_lease_time=1200,
            kea_subnets=[{"id": 1, "subnet": "10.0.1.0/24", "pools": [{"pool": "10.0.1.10 - 10.0.1.20"}]}],
            kea_global_options=[{"name": "ntp-servers", "data": "10.0.1.1"}],
            kea_option_definitions=[{"name": "foo", "code": 239, "type": "string"}],
            kea_config_overrides={},
        ), **kwargs}).template(read_template_file("kea-dhcp4.conf.j2"))
        # depending on the ansible version the json is already converted
        return (json.loads(result) if isinstance(result, str) else result)["Dhcp4"]

    def test_variables_are_passed_to_kea(self):
        config = self.render()

        self.assertEqual(["vlan4000"], config["interfaces-config"]["interfaces"])
        self.assertEqual((600, 1200), (config["valid-lifetime"], config["max-valid-lifetime"]))
        self.assertEqual([{"id": 1, "subnet": "10.0.1.0/24", "pools": [{"pool": "10.0.1.10 - 10.0.1.20"}]}], config["subnet4"])
        self.assertEqual([{"name": "ntp-servers", "data": "10.0.1.1"}], config["option-data"])
        self.assertEqual([{"name": "foo", "code": 239, "type": "string"}], config["option-def"])

    def test_overrides_are_merged(self):
        config = self.render(kea_config_overrides={"interfaces-config": {"dhcp-socket-type": "udp"}, "valid-lifetime": 5})

        self.assertEqual("udp", config["interfaces-config"]["dhcp-socket-type"])
        self.assertEqual(["vlan4000"], config["interfaces-config"]["interfaces"])
        self.assertEqual(5, config["valid-lifetime"])


class SocketCheck(unittest.TestCase):
    def render(self, interfaces):
        with open(os.path.join(os.path.dirname(__file__), "..", "vars", "main.yaml"), 'r') as f:
            variables = yaml.safe_load(f)
        variables["kea_listening_interfaces"] = interfaces
        return Templar(loader=None, variables=variables).template(read_template_file("kea-socket-check.service.j2"))

    def test_all_interfaces_are_checked(self):
        self.assertIn("ExecStart=/usr/bin/kea-socket-check.py Vlan1001 br-mgmt\n", self.render(["Vlan1001", "br-mgmt/10.0.1.1", "*"]))
