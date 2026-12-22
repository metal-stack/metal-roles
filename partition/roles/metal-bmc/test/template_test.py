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
        names = ["metal_bmc_lease_format", "metal_bmc_lease_file", "metal_bmc_additional_volume_mounts", "metal_bmc_etc_dir"]
        variables = {name: defaults[name] for name in names}
        variables.update(kwargs)

        # the default of the lease file is a template itself
        variables["metal_bmc_lease_file"] = Templar(loader=None, variables=variables).template(variables["metal_bmc_lease_file"])

        result = Templar(loader=None, variables=variables).template(read_template_file("metal-bmc-volumes.j2"))
        if isinstance(result, str):
            result = yaml.safe_load(result)
        return variables["metal_bmc_lease_file"], result

    def test_isc_is_the_default(self):
        lease_file, volumes = self.render()

        self.assertEqual("/var/lib/dhcp/dhcpd.leases", lease_file)
        self.assertEqual([
            "/var/lib/dhcp:/var/lib/dhcp:ro",
            "/etc/metal-bmc:/etc/metal-bmc",
        ], volumes)

    def test_kea(self):
        lease_file, volumes = self.render(metal_bmc_lease_format="kea")

        self.assertEqual("/var/lib/kea/kea-leases4.csv", lease_file)
        self.assertEqual([
            "/var/lib/kea:/var/lib/kea:ro",
            "/etc/metal-bmc:/etc/metal-bmc",
        ], volumes)

    def test_kea_with_custom_lease_file_and_additional_volumes(self):
        lease_file, volumes = self.render(
            metal_bmc_lease_format="kea",
            metal_bmc_lease_file="/data/kea/leases.csv",
            metal_bmc_additional_volume_mounts=["/a:/b:ro"],
        )

        self.assertEqual("/data/kea/leases.csv", lease_file)
        self.assertEqual([
            "/data/kea:/data/kea:ro",
            "/a:/b:ro",
            "/etc/metal-bmc:/etc/metal-bmc",
        ], volumes)
