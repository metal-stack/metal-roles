# Zitadel

Role that deploys and manages and configures [Zitadel](https://zitadel.com/), an open-source identity and access management system.

> [!IMPORTANT]
> This role was introduced as part of the implementation of [MEP-4](https://metal-stack.io/docs/MEP-4-multi-tenancy-for-the-metal-api) and is currently considered as alpha stage. Please do not use this role for production use-cases at the time being.

## UI

Because `ExternalSecure: true` is set by default, Zitadel is only available over HTTPS. Using Zitadel with HTTP does currently not work due to <https://github.com/zitadel/zitadel/issues/11019>.

## Other

- Login image not loading because of csp (<https://github.com/zitadel/zitadel/pull/11088>)
- For deploying data automatically through CI, we use <https://github.com/metal-stack/zitadel-init>

## Variables

You can look up all the default values of this role [here](defaults/main.yaml).

| Name                          | Mandatory | Description                                                                                                            |
| ----------------------------- | --------- | ---------------------------------------------------------------------------------------------------------------------- |
| zitadel_chart_version         |           | The chart version for deploying zitadel                                                                                |
| zitadel_namespace             |           | The namespace into which zitadel is deployed                                                                           |
| zitadel_init_image_name       | yes       | The zitadel-init image tag                                                                                             |
| zitadel_init_image_tag        | yes       | The zitadel-init image name                                                                                            |
| zitadel_image_tag             |           | Image tag of the zitadel release. Resolved from the metal-stack release vector via setup_yaml when not set explicitly. |
| zitadel_tools_kubectl_tag     |           | The zitadel tools kubectl image tag (of alpine/k8s)                                                                    |
| zitadel_external_domain       | yes       | The external domain used by zitadel                                                                                    |
| zitadel_image_pull_policy     |           | The image pull policy to use for zitadel-init                                                                          |
| zitadel_ingress_dns           |           | The DNS ingress domain used for the ingress-controller                                                                 |
| zitadel_ingress_annotations   |           | Annotations for the zitadel ingress resource(s)                                                                        |
| zitadel_initial_instance      |           | The name of the initial instance                                                                                       |
| zitadel_initial_org           |           | The name of the initial organization                                                                                   |
| zitadel_admin_password        |           | The admin password for the login of the administrator in the UI                                                        |
| zitadel_master_key            |           | The master key (must be 32 bytes!)                                                                                     |
| zitadel_db_address            |           | The address for the zitadel-db                                                                                         |
| zitadel_db_password           |           | The password for accessing the zitadel-db                                                                              |
| zitadel_enabled_ingress       |           | Whether to enable ingress exposal or not                                                                               |
| zitadel_init_config           |           | Configuration for zitadel-init                                                                                         |
| zitadel_port                  |           | The port used by zitadel                                                                                               |
| zitadel_skip_verify_tls       |           | Whether to skip TLS verification for zitadel                                                                           |
| zitadel_insecure              |           | Whether to allow insecure connections to zitadel                                                                       |
| zitadel_httproute_enabled     |           | Deploys a Gateway API HTTPRoute exposing zitadel via the configured Gateway                                            |
| zitadel_httproute_parent_refs |           | List of `parentRefs` (Gateways) the HTTPRoute attaches to                                                              |
