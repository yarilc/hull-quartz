# Spec Delta

## MODIFIED Requirements

### Requirement: Retained runtime and secret controls

The wrapper SHALL retain resource-limit overrides, read-only state, the read-only global skills opt-in `HULL_QUARTZ_AGENTS_DIR`, and extra variable forwarding by name through `HULL_QUARTZ_ENV_VARS`. `EDITOR` and `VISUAL` SHALL be `nano` in every session. Secret values SHALL NOT appear in wrapper-generated argv or diagnostics. Restricted modes SHALL forward no inherited host proxy or CA variable. Provider mode SHALL forward only the selected profile's credential, offline none, and unrestricted mode only credentials listed in `HULL_QUARTZ_ENV_VARS`. Mirror mode SHALL automatically forward no provider credential.

#### Scenario: Existing options and secret values

- **WHEN** a caller selects custom limits and the global skills opt-in in unrestricted mode and forwards a dummy secret using `HULL_QUARTZ_ENV_VARS`
- **THEN** the session receives the intended settings and the secret by name, while recorded argv and diagnostics contain the variable name without its secret value and cannot override the selected session connection

#### Scenario: Removed gitconfig and npm cache settings

- **WHEN** `HULL_QUARTZ_GITCONFIG=1` or any `HULL_QUARTZ_NPM_CACHE_SIZE` value is set, with or without `~/.gitconfig`
- **THEN** the launch mounts no host gitconfig and no npm cache `tmpfs`, and produces no notice

#### Scenario: Removed network selection

- **WHEN** the earlier `PI_NETWORK` is set to `none`, `host` or any other value, in any mode
- **THEN** it has no effect and produces no notice; the mode comes from `HULL_QUARTZ_NETWORK` or the provider default

#### Scenario: Host editors are not kept

- **WHEN** the host sets `EDITOR=vim` and `VISUAL=code`
- **THEN** the session has `EDITOR=nano` and `VISUAL=nano`

#### Scenario: Restricted forwarding

- **WHEN** offline or provider mode runs with `HTTPS_PROXY`, `no_proxy`, `SSL_CERT_FILE` and the four provider keys set on the host, and the same names listed in `HULL_QUARTZ_ENV_VARS`
- **THEN** none of the host proxy or CA values reaches the session, offline forwards no provider key, and provider forwards only the selected profile's key

#### Scenario: Mirror forwarding

- **WHEN** a mirror session starts with host proxy and CA variables and all four Pi keys set
- **THEN** the session receives no inherited host proxy or CA value and no provider key by default
- **AND** an operator can explicitly forward a variable by name through `HULL_QUARTZ_ENV_VARS`, with reserved names still refused

#### Scenario: Unrestricted credentials need the forwarding list

- **WHEN** an unrestricted session starts with `ANTHROPIC_API_KEY` and `OPENAI_API_KEY` set and only `ANTHROPIC_API_KEY` listed in `HULL_QUARTZ_ENV_VARS`
- **THEN** the session receives `ANTHROPIC_API_KEY` by name and no `OPENAI_API_KEY`

### Requirement: Common variable names

Wrapper settings SHALL use the `HULL_QUARTZ_` prefix, including `HULL_QUARTZ_IMAGE`, `HULL_QUARTZ_MEMORY_LIMIT`, `HULL_QUARTZ_CPU_LIMIT`, `HULL_QUARTZ_PIDS_LIMIT`, `HULL_QUARTZ_RUN_TIMEOUT`, `HULL_QUARTZ_ALLOW_UNSAFE_WORKSPACE`, `HULL_QUARTZ_ENV_VARS`, `HULL_QUARTZ_READONLY_STATE` and `HULL_QUARTZ_AGENTS_DIR`. Exact `HULL_QUARTZ_PODMAN=1` SHALL fail with migration guidance; other values of `HULL_QUARTZ_PODMAN`, `HULL_QUARTZ_PODMAN_SOCKET`, the removed `HULL_QUARTZ_GITCONFIG` and `HULL_QUARTZ_NPM_CACHE_SIZE`, and earlier names SHALL have no effect and SHALL produce no notice.

#### Scenario: Earlier name alone

- **WHEN** only `PI_MEMORY_LIMIT=2g`, `PI_ENABLE_PODMAN=1`, `PI_NETWORK=host` or `PI_PULL_ALWAYS=1` is set
- **THEN** the launch behaves as if the variable were unset, with no deprecation or migration notice

#### Scenario: Earlier forwarding name

- **WHEN** `PI_ENV_VARS="CUSTOM"` is set and `HULL_QUARTZ_ENV_VARS` is not
- **THEN** `CUSTOM` is not forwarded
