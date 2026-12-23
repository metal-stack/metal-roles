# kea

Configures and starts the [kea](https://www.isc.org/kea/) DHCPv4 server in a systemd-managed Docker container.

This role replaces the `dhcp` role, which deploys the isc-dhcp-server that is not maintained by ISC anymore. See [Migration from the `dhcp` role](#migration-from-the-dhcp-role) for how to replace it including the active leases.

It can run on management servers and on switches running SONiC. Cumulus Linux is not supported. It depends on the `switch_facts` module from `ansible-common`, so make sure modules from `ansible-common` are included before executing this role. At least version v0.10.0 of `ansible-common` is required.

On SONiC, make sure that no other service serves DHCP on the listening interfaces, e.g. the DHCP relay of SONiC, and that `kea_lease_host_dir` is kept when the SONiC image is upgraded.

## Listening interfaces

Kea does not notice when a listening interface gets deleted or recreated, for example when SONiC restarts `swss`. It keeps running without receiving any requests. For this reason:

- The service is bound to the systemd device units of the listening interfaces. It starts when all of them exist and stops when one of them disappears.
- A timer restarts the service if kea has no packet socket bound to the current ifindex of a listening interface. Interfaces that are not running or have no IPv4 address are ignored, because kea retries to open these sockets on its own. It also starts the service if it is stopped although all listening interfaces exist, because systemd does not start it again if an interface is recreated while the service is still stopping. Restarts are logged to the `kea-socket-check` journal. The timer is disabled if `dhcp-socket-type` is set to `udp`.

To stop kea for maintenance, stop `kea-socket-check.timer` as well.

## Variables

You can look up all the default values of this role [here](defaults/main.yaml).

| Name                      | Mandatory | Description                                                                                                                          |
| ------------------------- | --------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| kea_image_name            |           | Image name of kea                                                                                                                    |
| kea_image_tag             |           | Image tag of kea                                                                                                                     |
| kea_docker_log_driver     |           | Indicates where to write the docker logs to                                                                                          |
| kea_config_host_dir       |           | The location of the kea config                                                                                                       |
| kea_lease_host_dir        |           | The location of the kea leases                                                                                                       |
| kea_listening_interfaces  |           | The interfaces to serve DHCP on                                                                                                      |
| kea_default_lease_time    |           | The lease time in seconds if the client does not ask for a specific one                                                              |
| kea_max_lease_time        |           | The maximum lease time in seconds, must not be lower than the default lease time                                                     |
| kea_subnets               | yes       | The subnets to lease addresses from, see [subnet4](https://kea.readthedocs.io/en/kea-3.0.5/arm/dhcp4-srv.html). The `id` is required |
| kea_global_options        |           | The options for all subnets in the format of `option-data`                                                                           |
| kea_option_definitions    |           | The definitions of custom options in the format of `option-def`                                                                      |
| kea_config_overrides      |           | Merged into the `Dhcp4` section of the generated kea config. Lists are replaced                                                      |
| kea_socket_check_interval |           | How often the sockets of kea are checked against the listening interfaces                                                            |
| kea_migrate_isc_leases    |           | Migrates the active leases of the isc-dhcp-server once and replaces it by kea                                                        |
| kea_isc_lease_file        |           | The lease file of the isc-dhcp-server                                                                                                |
| kea_isc_service_name      |           | The name of the isc-dhcp-server service                                                                                              |

`kea_subnets`, `kea_global_options` and `kea_option_definitions` are passed to kea unchanged. Kea validates the config before it is deployed.

## Migration from the `dhcp` role

The active leases are taken over, so clients keep their addresses and no address is assigned twice.

1. Rewrite the variables of the `dhcp` role as described in [Variables of the `dhcp` role](#variables-of-the-dhcp-role).
2. Replace the `dhcp` role by the `kea` role in your playbook and configure the `metal-bmc` to read the leases of kea. This requires a `metal-bmc` version that supports the lease file format of kea. If both run on the same host:

   ```yaml
   - hosts: mgmt_servers
     vars:
       kea_migrate_isc_leases: true
       metal_bmc_lease_file: /var/lib/kea/kea-leases4.csv
     roles:
       - metal-roles/partition/roles/kea
       - metal-roles/partition/roles/metal-bmc
     post_tasks:
       - name: Move the leases of the isc-dhcp-server to a backup file
         ansible.builtin.include_role:
           name: metal-roles/partition/roles/kea
           tasks_from: finalize
   ```

3. Run the playbook, ideally for one partition at a time.
4. Remove `kea_migrate_isc_leases` and the `finalize` task from the playbook after all hosts were migrated.

The role does the following on a host that has leases of the isc-dhcp-server but none of kea:

- It validates the kea config and tries to convert the leases while the isc-dhcp-server is still running.
- It stops and masks the isc-dhcp-server (or disables it if its unit is located in `/etc/systemd/system`), converts the leases and starts kea. No addresses are leased in the meantime, clients keep on using the ones they have.
- If any of these steps fail, kea is removed again and the isc-dhcp-server is started.

Inactive and expired leases as well as leases without a mac address are not converted, they are printed at the end of the migration. The `finalize` tasks rename `/var/lib/dhcp/dhcpd.leases` to `/var/lib/dhcp/dhcpd.leases.bak` after checking that the `metal-bmc` on this host does not need it anymore.

In contrast to the isc-dhcp-server, kea also writes leases for reservations. The `metal-bmc` would try to log in to these hosts with the credentials of the BMCs, so add the mac addresses of reservations that do not belong to BMCs to `metal_bmc_ignore_macs`.

If the service of the isc-dhcp-server has another name, e.g. because it runs in a container, set `kea_isc_service_name`.

### Variables of the `dhcp` role

| `dhcp` role                                | `kea` role                                                                            |
| ------------------------------------------ | ------------------------------------------------------------------------------------- |
| `dhcp_listening_interfaces`                | `kea_listening_interfaces`                                                            |
| `dhcp_default_lease_time`                  | `kea_default_lease_time`                                                              |
| `dhcp_max_lease_time`                      | `kea_max_lease_time`                                                                  |
| `dhcp_subnets`                             | `kea_subnets`                                                                         |
| `dhcp_subnets.network` and `.netmask`      | `subnet` in CIDR notation, an `id` has to be added                                    |
| `dhcp_subnets.range`                       | `pools`                                                                               |
| `dhcp_subnets.options`                     | `option-data`                                                                         |
| `dhcp_subnets.deny_list: unknown-clients`  | `client-class: KNOWN` in every pool of the subnet                                     |
| `dhcp_global_deny_list: unknown-clients`   | `client-class: KNOWN` in every pool                                                   |
| `dhcp_global_options`                      | `kea_global_options`, definitions of custom options go to `kea_option_definitions`    |
| `dhcp_static_hosts`                        | `reservations` in the subnet of the host                                              |
| `dhcp_use_host_decl_names`                 | `hostname` in the reservation                                                         |

For example:

```yaml
# dhcp role
dhcp_subnets:
  - network: 10.0.1.0
    netmask: 255.255.255.0
    range:
      begin: 10.0.1.10
      end: 10.0.1.250
    options:
      - routers 10.0.1.1
      - domain-name-servers 1.1.1.1, 8.8.8.8
    deny_list:
      - unknown-clients
dhcp_global_options:
  - default-url = "http://10.0.1.1/onie-installer"
  - ztp_provisioning_script_url code 239 = text
  - ztp_provisioning_script_url "http://10.0.1.1/user.sh"
dhcp_static_hosts:
  - name: r01mgmtleaf01
    mac: aa:bb:cc:dd:ee:ff
    ip: 10.0.1.5

# kea role
kea_subnets:
  - id: 1
    subnet: 10.0.1.0/24
    pools:
      - pool: 10.0.1.10 - 10.0.1.250
        client-class: KNOWN
    option-data:
      - name: routers
        data: 10.0.1.1
      - name: domain-name-servers
        data: 1.1.1.1, 8.8.8.8
    reservations:
      - hw-address: aa:bb:cc:dd:ee:ff
        ip-address: 10.0.1.5
kea_option_definitions:
  - name: ztp_provisioning_script_url
    code: 239
    type: string
kea_global_options:
  # default-url, the name of this option differs between kea versions
  - code: 114
    data: http://10.0.1.1/onie-installer
  - name: ztp_provisioning_script_url
    data: http://10.0.1.1/user.sh
```

### Going back

Leases that kea assigned or renewed in the meantime are unknown to the isc-dhcp-server, so only do this shortly after the migration.

```bash
systemctl disable --now kea-socket-check.timer kea
mv /var/lib/kea /var/lib/kea.bak
mv /var/lib/dhcp/dhcpd.leases.bak /var/lib/dhcp/dhcpd.leases
systemctl unmask isc-dhcp-server
```

Afterwards deploy the `dhcp` role and the `metal-bmc` role with the default `metal_bmc_lease_file` again.
