import os
import unittest

import yaml
from ansible.template import Templar

from test import read_template_file


def read_defaults():
    with open(os.path.join(os.path.dirname(__file__), "..", "defaults", "main.yaml"), 'r') as f:
        return yaml.safe_load(f)


class MetalBMCVolumes(unittest.TestCase):
    def render(self, **kwargs):
        defaults = read_defaults()
        names = ["metal_bmc_lease_file", "metal_bmc_additional_volume_mounts", "metal_bmc_etc_dir"]
        variables = {name: defaults[name] for name in names}
        variables.update(kwargs)

        result = Templar(loader=None, variables=variables).template(read_template_file("metal-bmc-volumes.j2"))
        return yaml.safe_load(result) if isinstance(result, str) else result

    def test_isc_is_the_default(self):
        self.assertEqual([
            "/var/lib/dhcp:/var/lib/dhcp:ro",
            "/etc/metal-bmc:/etc/metal-bmc",
        ], self.render())

    def test_kea_with_additional_volumes(self):
        self.assertEqual([
            "/var/lib/kea:/var/lib/kea:ro",
            "/a:/b:ro",
            "/etc/metal-bmc:/etc/metal-bmc",
        ], self.render(metal_bmc_lease_file="/var/lib/kea/kea-leases4.csv", metal_bmc_additional_volume_mounts=["/a:/b:ro"]))

    def test_lease_directory_is_not_mounted_twice(self):
        for volume in ["/data/leases:/leases:ro", "/data/leases:/leases"]:
            with self.subTest(volume):
                self.assertEqual([
                    volume,
                    "/etc/metal-bmc:/etc/metal-bmc",
                ], self.render(metal_bmc_lease_file="/leases/dhcpd.leases", metal_bmc_additional_volume_mounts=[volume]))
