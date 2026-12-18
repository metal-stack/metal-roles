# metal

This role basically deploys the `metal-control-plane` [helm chart](https://github.com/metal-stack/helm-charts/tree/master/charts/metal-control-plane). It uses [hooks](https://github.com/helm/helm/blob/master/docs/charts_hooks.md) to deploy the control plane. There is a post-install hook to initialize the rethinkdb tables (there would be race conditions if there are multiple metal-api replicas initializing the database at the same time). Then, there are post-install and post-upgrade hooks to initialize and update the "masterdata" of the control plane (e.g. images, partitions, networks in this control plane).

## Variables

This role uses variables from [control-plane-defaults](/control-plane). So, make sure you define them adequately as well.

You can look up all the default values of this role [here](defaults/main.yaml).

### General

| Name                            | Mandatory | Description                                                                                              |
| ------------------------------- | --------- | -------------------------------------------------------------------------------------------------------- |
| metal_stack_release_version     |           | Is the release version of metal-stack. This is shown in the version endpoint of the API.                 |
| metal_check_api_available       |           | Checks whether the metal-api is reachable from the outside after deployment                              |
| metal_check_api_health_endpoint |           | The endpoint to call if the metal-api is reachable from the outside after deployment                     |
| metal_set_resource_limits       |           | Deploys metal components with or without resource limits (possibly disable for development environments) |
| metal_log_level                 |           | The log level of the control plane components                                                            |
| metal_helm_chart                |           | The repository URL of the metal control plane oci helm chart                                             |
| metal_helm_chart_tag            |           | The tag of the metal control plane oci helm chart                                                        |
| metal_helm_chart_version        |           | The version of the metal control plane helm chart                                                        |
| metal_helm_chart_local_path     |           | Local path to the metal control plane helm chart, which can be useful for development purposes           |
| metal_helm_chart_timeout        |           | Timeout for deploying the control plane helm chart (can help when internet connection is slow)           |

### Images

| Name                                     | Mandatory | Description                               |
|------------------------------------------|-----------|-------------------------------------------|
| metal_api_image_name                     | yes       | Image version of the metal-api            |
| metal_api_image_tag                      | yes       | Image tag of the metal-api                |
| metal_api_image_pull_policy              |           | Image pull policy of the metal-api        |
| metal_apiserver_image_tag                | yes       | Image version of the metal-apiserver      |
| metal_apiserver_url                      | yes       | Image tag of the metal-apiserver          |
| metal_apiserver_image_pull_policy        |           | Image pull policy of the metal-apiserver  |
| metal_metalctl_image_name                | yes       | Image version of metalctl                 |
| metal_metalctl_image_tag                 | yes       | Image tag of metalctl                     |
| metal_metalctl_image_pull_policy         |           | Image pull policy of metalctl             |
| metal_metalctlv2_image_name              | yes       | Image version of metalctlv2               |
| metal_metalctlv2_image_tag               | yes       | Image tag of metalctlv2                   |
| metal_metalctlv2_image_pull_policy       |           | Image pull policy of metalctlv2           |
| metal_console_image_name                 | yes       | Image version of the metal-console        |
| metal_console_image_tag                  | yes       | Image tag of the metal-console            |
| metal_console_image_pull_policy          |           | Image pull policy of the metal-console    |
| metal_masterdata_api_image_name          | yes       | Image version of the masterdata-api       |
| metal_masterdata_api_image_tag           | yes       | Image tag of the masterdata-api           |
| metal_masterdata_api_image_pull_policy   |           | Image pull policy of the masterdata-api   |
| metal_tenant_apiserver_image_name        | yes       | Image version of the tenant-apiserver     |
| metal_tenant_apiserver_image_tag         | yes       | Image tag of the tenant-apiserver         |
| metal_tenant_apiserver_image_pull_policy |           | Image pull policy of the tenant-apiserver |
| metal_ipam_image_name                    | yes       | Image version of the ipam                 |
| metal_ipam_image_tag                     | yes       | Image tag of the ipam                     |

### Service Ports

| Name                              | Mandatory | Description                                       |
|-----------------------------------|-----------|---------------------------------------------------|
| metal_api_port                    |           | Service port of the metal-api                     |
| metal_api_metrics_port            |           | Service port of the metal-api metrics server      |
| metal_masterdata_api_port         |           | Service port of the masterdata-api                |
| metal_masterdata_api_metrics_port |           | Service port of the masterdata-api metrics server |
| metal_console_port                |           | Service port of the metal-console                 |

### metal-api

| Name                                | Mandatory | Description                                                                                    |
|-------------------------------------|-----------|------------------------------------------------------------------------------------------------|
| metal_api_replicas                  |           | The number of deployed replicas of the metal-api                                               |
| metal_api_hpa_enabled               |           | Enables horizontal pod autoscaling for the metal-api                                           |
| metal_api_hpa_max                   |           | Max amount of replicas for the HPA of the metal-api                                            |
| metal_api_hpa_min                   |           | Min amount of replicas for the HPA of the metal-api                                            |
| metal_api_hpa_cpu_percentage        |           | Target CPU utilization percentage for the HPA of the metal-api                                 |
| metal_api_base_path                 |           | The base path of the HTTP server                                                               |
| metal_api_dex_address               |           | The URL to the dex server                                                                      |
| metal_api_dex_clientid              |           | The trusted dex clientid                                                                       |
| metal_api_db_address                |           | The URL of the metal-db                                                                        |
| metal_api_db_password               |           | The password of the metal-db                                                                   |
| metal_api_ipam_grpc_server_endpoint |           | The grpc endpoint address of the ipam grpc service (requires scheme)                           |
| metal_api_nsq_lookupd_address       |           | The http address of nsqlookupd (only used for in-cluster traffic)                              |
| metal_api_nsq_tcp_address           |           | The tcp address of nsqd                                                                        |
| metal_api_nsq_http_address          |           | The http address of nsqd (only used for in-cluster traffic)                                    |
| metal_api_nsq_tls_enabled           |           | Enables TLS for nsq                                                                            |
| metal_api_nsq_tls_secret_name       |           | The name of the secret where nsq certificates are stored                                       |
| metal_api_nsq_tls_checksum          |           | The checksum of the nsq certificate data to imply a rolling update                             |
| metal_api_grpc_tls_enabled          |           | Enables TLS for gRPC                                                                           |
| metal_api_grpc_certs_ca_cert        |           | The gRPC ca certificate as a string                                                            |
| metal_api_grpc_certs_server_key     |           | The gRPC client key as a string                                                                |
| metal_api_grpc_certs_server_cert    |           | The gRPC client certificate as a string                                                        |
| metal_api_view_key                  |           | The HMAC view key of the metal-api used for API technical access                               |
| metal_api_edit_key                  |           | The HMAC edit key of the metal-api used for API technical access                               |
| metal_api_admin_key                 |           | The HMAC admin key of the metal-api used for API technical access                              |
| metal_api_sizes                     |           | Creates sizes (as masterdata) to the metal-api after deployment                                |
| metal_api_images                    |           | Creates images (as masterdata) to the metal-api after deployment                               |
| metal_api_partitions                |           | Creates partitions (as masterdata) to the metal-api after deployment                           |
| metal_api_networks                  |           | Creates networks (as masterdata) to the metal-api after deployment                             |
| metal_api_ips                       |           | Creates ips (as masterdata) to the metal-api after deployment                                  |
| metal_api_filesystemlayouts         |           | Creates filesystemlayouts to the metal-api after deployment                                    |
| metal_api_sizeimageconstraints      |           | Creates sizeimageconstraints to the metal-api after deployment                                 |
| metal_api_size_reservations         |           | Creates size reservations to the metal-api after deployment                                    |
| metal_api_resources                 |           | Sets the given container resources                                                             |
| metal_api_bmc_superuser_enabled     |           | Enables creating the BMC superuser and disabling the default one                               |
| metal_api_bmc_superuser_pwd         |           | If enabled use this password for the new BMC superuser                                         |
| metal_api_s3_enabled                |           | Whether the S3 server that serves firmware is enabled                                          |
| metal_api_s3_address                |           | The address of the S3 server that serves firmwares                                             |
| metal_api_s3_key                    |           | The key of the S3 server that serves firmwares                                                 |
| metal_api_s3_secret                 |           | The secret of the S3 server that serves firmwares                                              |
| metal_api_s3_firmware_bucket        |           | The S3 bucket name that contains the firmwares                                                 |
| metal_api_password_reason_minlength |           | If machine console password is requested this defines if and how long the given reason must be |
| metal_api_release_version           |           | The release version of metal-stack                                                             |
| minimum_client_version              |           | minimum metalctl version which is required to talk to this metal-api instance                  |
| metal_api_pdb_enabled               |           | Enables the Pod Disruption Budget for the metal-api                                            |
| metal_api_pdb_min_available         |           | The minimum number of available pods for the metal-api Pod Disruption Budget                   |
| metal_api_httproute_enabled         |           | Deploys a Gateway API HTTPRoute exposing the metal-api HTTP endpoint                           |
| metal_api_httproute_hostnames       |           | List of hostnames for the metal-api HTTPRoute                                                  |
| metal_api_httproute_parent_refs     |           | List of `parentRefs` (Gateways) the metal-api HTTPRoute attaches to                            |
| metal_api_httproute_https_redirect  |           | Optional config to deploy an extra HTTPRoute that redirects HTTP to HTTPS                      |
| metal_api_tcproute_enabled          |           | Deploys a Gateway API TCPRoute exposing the metal-api gRPC endpoint                            |
| metal_api_tcproute_parent_refs      |           | List of `parentRefs` (Gateways) the metal-api TCPRoute attaches to                             |

### metal-apiserver

| Name                                                                  | Mandatory | Description                                                                                                                                   |
| --------------------------------------------------------------------- | --------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| metal_apiserver_enabled                                               |           | Enables the deployment of the metal-apiserver                                                                                                 |
| metal_apiserver_housekeeping_cronjobs_enabled                         |           | Enables housekeeping cronjobs of the metal-apiserver. If enabled, it automatically disables the ones of the metal-api.                        |
| metal_apiserver_replicas                                              |           | The number of deployed replicas of the metal-apiserver                                                                                        |
| metal_apiserver_db_addresses                                          |           | The addresses of the metal-db instances                                                                                                       |
| metal_apiserver_db_password                                           |           | The password of the metal-db                                                                                                                  |
| metal_apiserver_provider_tenant                                       |           | The provider tenant created at startup                                                                                                        |
| metal_apiserver_redis_addr                                            |           | The address to a redis API                                                                                                                    |
| metal_apiserver_bmc_superuser_enabled                                 |           | Enables creating the BMC superuser and disabling the default one                                                                              |
| metal_apiserver_bmc_superuser_password                                |           | If enabled use this password for the new BMC superuser                                                                                        |
| metal_apiserver_oidc_discovery_url                                    |           | The URL for OIDC discovery                                                                                                                    |
| metal_apiserver_oidc_end_session_url                                  |           | The URL for OIDC end session                                                                                                                  |
| metal_apiserver_oidc_client_id                                        |           | The OIDC provider's app client id                                                                                                             |
| metal_apiserver_oidc_client_secret                                    |           | The OIDC provider's app client secret                                                                                                         |
| metal_apiserver_oidc_additional_scopes                                |           | Allows to extend the list of scopes of the JWT token that are to be recognized against the IdP. Defaults are: `openid`, `email` and `profile` |
| metal_apiserver_unique_user_key                                       |           | The OIDC provider's app unique identifier                                                                                                     |
| metal_apiserver_tls_skip_verify                                       |           | Skip TLS verification for talking to the OIDC provider                                                                                        |
| metal_apiserver_session_secret                                        | yes       | The secret used to hash the sessions of a user during auth, must be at least 10 characters long                                               |
| metal_apiserver_secure_cookie                                         |           | If set to true, auth cookie will only be set on https                                                                                         |
| metal_apiserver_hpa_enabled:                                          |           | Enables horizontal pod autoscaling for the metal-apiserver                                                                                    |
| metal_apiserver_hpa_max                                               |           | Max amount of replicas for the HPA of the metal-apiserver                                                                                     |
| metal_apiserver_hpa_min                                               |           | Min amount of replicas for the HPA of the metal-apiserver                                                                                     |
| metal_apiserver_hpa_cpu_percentage:                                   |           | Target CPU utilization percentage for the HPA of the metal-apiserver                                                                          |
| metal_apiserver_resources                                             |           | Sets the given container resources                                                                                                            |
| metal_apiserver_rate_limiting_max_requests_per_minute                 |           | The amount of requests allowed per minute for users with valid API tokens                                                                     |
| metal_apiserver_rate_limiting_max_unauthenticated_requests_per_minute |           | The amount of requests allowed per minute for unauthenticated users                                                                           |
| metal_apiserver_pdb_enabled                                           |           | Enables the Pod Disruption Budget for the metal-apiserver                                                                                     |
| metal_apiserver_pdb_min_available                                     |           | The minimum number of available pods for the metal-apiserver Pod Disruption Budget                                                            |
| metal_apiserver_httproute_enabled                                     |           | Deploys a Gateway API HTTPRoute exposing the metal-apiserver                                                                                  |
| metal_apiserver_httproute_hostnames                                   |           | List of hostnames for the metal-apiserver HTTPRoute                                                                                           |
| metal_apiserver_httproute_parent_refs                                 |           | List of `parentRefs` (Gateways) the metal-apiserver HTTPRoute attaches to                                                                     |
| metal_apiserver_envoy_gateway_client_traffic_policy_enabled           |           | Deploys a `ClientTrafficPolicy` for envoy gateway on every HTTPRoute `parentRefs` Gateway, defaults to true if the CRD is installed           |
| metal_apiserver_envoy_gateway_tcp_keepalive                           |           | TCP keepalive of the `ClientTrafficPolicy`, required to detect dead clients on long-running streams                                           |
| metal_apiserver_tokens                                                |           | Optional yaml containing a map of tokenCreateRequests in order to create admin-tokens and store them in a secret                              |
| metal_apiserver_token_create_schedule                                 |           | Optional cronjob schedule at which admin-tokens should be created                                                                             |
| metal_apiserver_headscale_enabled                                     |           | Optional enable headscale support                                                                                                             |
| metal_apiserver_headscale_tls                                         |           | Defaults to true, disable if headscale is exposed with http only                                                                              |
| metal_apiserver_headscale_api_key                                     |           | Headscale API key                                                                                                                             |
| metal_apiserver_headscale_control_plane_address                       |           | Headscale control plane address                                                                                                               |
| metal_apiserver_headscale_internal_api_address                        |           | Headscale internal apiserver address                                                                                                          |
| metal_apiserver_static_data_partitions                                |           | Static partitions applied during deployment                                                                                                   |
| metal_apiserver_static_data_sizes                                     |           | Static sizes applied during deployment                                                                                                        |
| metal_apiserver_static_data_images                                    |           | Static images applied during deployment                                                                                                       |
| metal_apiserver_static_data_tenants                                   |           | Static tenants applied during deployment                                                                                                      |
| metal_apiserver_static_data_tenant_members                            |           | Static tenant members applied during deployment                                                                                               |
| metal_apiserver_static_data_projects                                  |           | Static projects applied during deployment                                                                                                     |
| metal_apiserver_static_data_project_members                           |           | Static project members applied during deployment                                                                                              |
| metal_apiserver_static_data_networks                                  |           | Static networks applied during deployment                                                                                                     |
| metal_apiserver_static_data_ips                                       |           | Static ips applied during deployment                                                                                                          |
| metal_apiserver_static_data_filesystemlayouts                         |           | Static filesystem layouts applied during deployment                                                                                           |
| metal_apiserver_static_data_environment                               |           | Static environment applied during deployment                                                                                                  |

### masterdata-api

| Name                                   | Mandatory | Description                                                                       |
|----------------------------------------|-----------|-----------------------------------------------------------------------------------|
| metal_masterdata_api_db_address        |           | The URL to the masterdata database                                                |
| metal_masterdata_api_db_port           |           | The port of the masterdata database                                               |
| metal_masterdata_api_db_name           |           | The database name of the masterdata database                                      |
| metal_masterdata_api_db_user           |           | The user of the masterdata database                                               |
| metal_masterdata_api_db_password       |           | The password of the masterdata database                                           |
| metal_masterdata_api_provider_tenant   |           | The name of the provider tenant                                                   |
| metal_masterdata_api_tls_ca            | yes       | CA certificate key for the GRPC server                                            |
| metal_masterdata_api_tls_cert          | yes       | Server certificate for the GRPC server                                            |
| metal_masterdata_api_tls_cert_key      | yes       | Server certificate key for the GRPC server                                        |
| metal_masterdata_api_tls_client_cert   | yes       | Client certificate for the GRPC clients                                           |
| metal_masterdata_api_tls_client_key    | yes       | Client certificate key for the GRPC clients                                       |
| metal_masterdata_api_hmac              |           | The HMAC key of the masterdata-api used for API technical access                  |
| metal_masterdata_api_tenants           |           | Starts up the masterdata-api with given list of tenants                           |
| metal_masterdata_api_projects          |           | Starts up the masterdata-api with the given list of projects                      |
| metal_masterdata_api_resources         |           | Sets the given container resources                                                |
| metal_masterdata_api_pdb_enabled       |           | Enables the Pod Disruption Budget for the masterdata-api                          |
| metal_masterdata_api_pdb_min_available |           | The minimum number of available pods for the masterdata-api Pod Disruption Budget |

### tenant-apiserver

| Name                                     | Mandatory | Description                                                                         |
|------------------------------------------|-----------|-------------------------------------------------------------------------------------|
| metal_tenant_apiserver_db_address        |           | The URL to the masterdata database                                                  |
| metal_tenant_apiserver_db_port           |           | The port of the masterdata database                                                 |
| metal_tenant_apiserver_db_name           |           | The database name of the masterdata database                                        |
| metal_tenant_apiserver_db_user           |           | The user of the masterdata database                                                 |
| metal_tenant_apiserver_db_password       |           | The password of the masterdata database                                             |
| metal_tenant_apiserver_resources         |           | Sets the given container resources                                                  |
| metal_tenant_apiserver_pdb_enabled       |           | Enables the Pod Disruption Budget for the tenant-apiserver                          |
| metal_tenant_apiserver_pdb_min_available |           | The minimum number of available pods for the tenant-apiserver Pod Disruption Budget |
| metal_tenant_apiserver_replicas          |           | The number of deployed replicas for the tenant-apiserver                            |

### metal-console

| Name                                      | Mandatory | Description                                                                                     |
|-------------------------------------------|-----------|-------------------------------------------------------------------------------------------------|
| metal_console_enabled                     |           | Whether to deploy or not to deploy the metal-console                                            |
| metal_console_replicas                    |           | The number of deployed replicas of the metal-console                                            |
| metal_console_resources                   |           | Sets the given container resources                                                              |
| metal_console_bmc_proxy_certs_ca_cert     |           | The bmc-proxy ca certificate as a string (required if enabled)                                  |
| metal_console_bmc_proxy_certs_server_key  |           | The bmc-proxy server key as a string (required if enabled)                                      |
| metal_console_bmc_proxy_certs_server_pub  |           | The bmc-proxy server public key as a string (required if enabled)                               |
| metal_console_bmc_proxy_certs_client_cert |           | The bmc-proxy client certificate as a string (required if enabled)                              |
| metal_console_bmc_proxy_certs_client_key  |           | The bmc-proxy client key as a string (required if enabled)                                      |
| metal_console_pdb_enabled                 |           | Enables the Pod Disruption Budget for the metal-console                                         |
| metal_console_pdb_min_available           |           | The minimum number of available pods for the metal-console Pod Disruption Budget                |
| metal_console_tcproute_enabled            |           | Deploys a Gateway API TCPRoute exposing the metal-console                                       |
| metal_console_tcproute_parent_refs        |           | List of `parentRefs` (Gateways) the metal-console TCPRoute attaches to                          |
| metal_console_legacy_fallback             |           | Connect to metal-bmc directly for partitions without a metal-bmc console stream                 |
| metal_console_httproute_enabled           |           | Deploys a Gateway API HTTPRoute for the console streams opened by metal-bmc                     |
| metal_console_httproute_hostnames         |           | Hostnames of the HTTPRoute, defaults to the metal-apiserver hostnames                           |
| metal_console_httproute_parent_refs       |           | List of `parentRefs` (Gateways) the HTTPRoute attaches to, defaults to the metal-apiserver ones |

### ipam

| Name                         | Mandatory | Description                                                                       |
|------------------------------|-----------|-----------------------------------------------------------------------------------|
| metal_ipam_db_address        |           | The hostname of the ipam service                                                  |
| metal_ipam_db_port           |           | The port of the ipam service                                                      |
| metal_ipam_db_name           |           | The database name of the ipam service                                             |
| metal_ipam_db_user           |           | The user of the ipam service                                                      |
| metal_ipam_db_password       |           | The password of the ipam service                                                  |
| metal_ipam_log_level         |           | The log level for the ipam service (metal_log_level is not used for this service) |
| metal_ipam_resources         |           | Sets the given container resources                                                |
| metal_ipam_pdb_enabled       |           | Enables the Pod Disruption Budget for the ipam                                    |
| metal_ipam_pdb_min_available |           | The minimum number of available pods for the ipam Pod Disruption Budget           |

### Ingress

| Name                              | Mandatory | Description                                                                                                             |
|-----------------------------------|-----------|-------------------------------------------------------------------------------------------------------------------------|
| metal_deploy_ingress              |           | Whether to deploy or not to deploy the ingress resource                                                                 |
| metal_ingress                     |           | Alternative configuration of the ingress (can be used for configuring TLS)                                              |
| metal_ingress_dns                 |           | The virtual host to reach the metal-api on                                                                              |
| metal_ingress_v2_dns              |           | The virtual host to reach the metal-apiserver on                                                                        |
| metal_deploy_ingress_api_v1_rules |           | Deploys ingress rules for the metal-stack v1 api, allows fine-grained control for the switchover from ingress to gw API |
| metal_deploy_ingress_api_v2_rules |           | Deploys ingress rules for the metal-stack v1 api, allows fine-grained control for the switchover from ingress to gw API |

### Auditing

Configuration for metal-api:

| Name                                 | Mandatory | Description                                                          |
|--------------------------------------|-----------|----------------------------------------------------------------------|
| metal_auditing_timescaledb_enabled   |           | Whether or not to configure timescaledb auditing. Default false.     |
| metal_auditing_timescaledb_host      |           | The timescaledb host                                                 |
| metal_auditing_timescaledb_port      |           | The timescaledb port                                                 |
| metal_auditing_timescaledb_db        |           | The timescaledb database name                                        |
| metal_auditing_timescaledb_user      |           | The timescaledb user                                                 |
| metal_auditing_timescaledb_password  |           | The timescaledb password                                             |
| metal_auditing_timescaledb_retention |           | The timescaledb retention period, only configurable at first startup |
| metal_auditing_search_backend        |           | Explicitly sets a configured audit backend to be used for search     |

| Name                              | Mandatory | Description                                                 |
|-----------------------------------|-----------|-------------------------------------------------------------|
| metal_auditing_splunk_enabled     |           | Whether or not to configure splunk auditing. Default false. |
| metal_auditing_splunk_endpoint    |           | The splunk endpoint.                                        |
| metal_auditing_splunk_hec_token   |           | The splunk hec token.                                       |
| metal_auditing_splunk_source      |           | The splunk source.                                          |
| metal_auditing_splunk_source_type |           | The splunk source type.                                     |
| metal_auditing_splunk_index       |           | The splunk index.                                           |
| metal_auditing_splunk_host        |           | The splunk host.                                            |
| metal_auditing_splunk_ca          |           | The splunk CA (not encoded).                                |

Configuration for metal-apiserver:

| Name                                           | Mandatory | Description                                                          |
|------------------------------------------------|-----------|----------------------------------------------------------------------|
| metal_apiserver_auditing_timescaledb_enabled   |           | Whether or not to configure timescaledb auditing. Default true.      |
| metal_apiserver_auditing_timescaledb_host      |           | The timescaledb host                                                 |
| metal_apiserver_auditing_timescaledb_port      |           | The timescaledb port                                                 |
| metal_apiserver_auditing_timescaledb_db        |           | The timescaledb database name                                        |
| metal_apiserver_auditing_timescaledb_user      |           | The timescaledb user                                                 |
| metal_apiserver_auditing_timescaledb_password  |           | The timescaledb password                                             |
| metal_apiserver_auditing_timescaledb_retention |           | The timescaledb retention period, only configurable at first startup |
| metal_apiserver_auditing_splunk_enabled        |           | Whether or not to configure splunk auditing. Default false.          |
| metal_apiserver_auditing_splunk_endpoint       |           | The splunk endpoint.                                                 |
| metal_apiserver_auditing_splunk_hec_token      |           | The splunk hec token.                                                |
| metal_apiserver_auditing_splunk_source         |           | The splunk source.                                                   |
| metal_apiserver_auditing_splunk_source_type    |           | The splunk source type.                                              |
| metal_apiserver_auditing_splunk_index          |           | The splunk index.                                                    |
| metal_apiserver_auditing_splunk_host           |           | The splunk host.                                                     |
| metal_apiserver_auditing_splunk_ca             |           | The splunk CA (not encoded).                                         |
