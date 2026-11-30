# Spec Delta

## MODIFIED Requirements

### Requirement: Side-effect-free wrapper help and native arguments

The launcher SHALL consume `--container-build`, `--container-shell`, `--container-git-worktree`, `--container-qualify`, internal `--container-qualify-probe`, `--container-mirror` and `--container-help`. Native `--help` and all other arguments SHALL reach Pi with values and order intact. Wrapper help SHALL work without Podman, valid state or `.version` and cause no builds or state creation. It SHALL show the shared launcher help followed by Pi's options.

#### Scenario: Help without runtime prerequisites

- **WHEN** `--container-help` is requested with no Podman and a missing version file
- **THEN** help exits successfully, documents modes, variables and boundaries, and does not inspect engines, create state, or build images
- **AND** it lists every common `PI_CONTAINER_*` variable with its default, and then Pi's own variables

#### Scenario: Native Pi invocation

- **WHEN** Pi `--help`, prompts containing spaces, or other native arguments accompany wrapper options
- **THEN** a Pi session receives only the original native argument vector in its original order

#### Scenario: Help describes the network contract

- **WHEN** wrapper help is requested
- **THEN** it names `PI_CONTAINER_NETWORK` with its four values and the provider default, `PI_CONTAINER_MAINTENANCE`, the CA variables, `--container-qualify` and the `--container-mirror` operations
- **AND** it states the residual exfiltration limit of provider mode with each base profile's hosts

### Requirement: Single image variant with coherent freshness

The runtime image SHALL have a single variant without optional image inputs. Image freshness SHALL account for `Containerfile`, `.containerignore`, `.version`, `network/relay.py`, `network/mux.py` and `network/revisions.py`, and for no environment selection. `.version` SHALL remain Pi's version source. The Podman client SHALL be part of every image so sessions can talk to their private session container engine. The image SHALL NOT contain Bun.

#### Scenario: Recipe input changes

- **WHEN** an image exists and `Containerfile`, `.version` or any of the three shipped egress modules changes
- **THEN** the wrapper reports a stale image and names `--container-build`

#### Scenario: Former Bun variables have no effect

- **WHEN** a current image exists and `PI_ENABLE_BUN=1` and `PI_BUN_VERSION=bun-v1.2.0` are set
- **THEN** the launch starts without a stale-image stop, a build or a warning about either variable
- **AND** `bun` is not found in the session

#### Scenario: Podman client without delegation

- **WHEN** a session starts with no library images
- **THEN** the `podman` client is present in the image and no host socket is mounted

### Requirement: Retained runtime and secret controls

The wrapper SHALL retain resource-limit overrides, read-only state, the opt-in read-only gitconfig, the bounded npm cache, and extra variable forwarding by name through `PI_CONTAINER_ENV_VARS`. `EDITOR` and `VISUAL` SHALL be `nano` in every session. Secret values SHALL NOT appear in wrapper-generated argv or diagnostics. Restricted modes SHALL forward no inherited host proxy or CA variable. Provider mode SHALL forward only the selected profile's credential, offline none, and unrestricted mode only credentials listed in `PI_CONTAINER_ENV_VARS`. Mirror mode SHALL automatically forward no provider credential.

#### Scenario: Existing options and secret values

- **WHEN** a caller selects custom limits and cache settings in unrestricted mode and forwards a dummy secret using `PI_CONTAINER_ENV_VARS`
- **THEN** the session receives the intended settings and the secret by name, while recorded argv and diagnostics contain the variable name without its secret value and cannot override the selected session connection

#### Scenario: Removed network selection

- **WHEN** the earlier `PI_NETWORK` is set to `none`, `host` or any other value, in any mode
- **THEN** it has no effect and produces no notice; the mode comes from `PI_CONTAINER_NETWORK` or the provider default

#### Scenario: Host editors are not kept

- **WHEN** the host sets `EDITOR=vim` and `VISUAL=code`
- **THEN** the session has `EDITOR=nano` and `VISUAL=nano`

#### Scenario: Restricted forwarding

- **WHEN** offline or provider mode runs with `HTTPS_PROXY`, `no_proxy`, `SSL_CERT_FILE` and the four provider keys set on the host, and the same names listed in `PI_CONTAINER_ENV_VARS`
- **THEN** none of the host proxy or CA values reaches the session, offline forwards no provider key, and provider forwards only the selected profile's key

#### Scenario: Mirror forwarding

- **WHEN** a mirror session starts with host proxy and CA variables and all four Pi keys set
- **THEN** the session receives no inherited host proxy or CA value and no provider key by default
- **AND** an operator can explicitly forward a variable by name through `PI_CONTAINER_ENV_VARS`, with reserved names still refused

#### Scenario: Unrestricted credentials need the forwarding list

- **WHEN** an unrestricted session starts with `ANTHROPIC_API_KEY` and `OPENAI_API_KEY` set and only `ANTHROPIC_API_KEY` listed in `PI_CONTAINER_ENV_VARS`
- **THEN** the session receives `ANTHROPIC_API_KEY` by name and no `OPENAI_API_KEY`

### Requirement: Leftover delegation opt-in is refused

Exact `PI_CONTAINER_PODMAN=1` SHALL stop every session launch and build-only operation before engine queries or image operations, stating that host Podman delegation was removed and pointing to image toolchains (`--container-toolchain add`). Any other value of `PI_CONTAINER_PODMAN`, and any value of `PI_CONTAINER_PODMAN_SOCKET`, SHALL be ignored.

#### Scenario: Leftover delegation opt-in in any mode

- **WHEN** an operator invokes `pi-container.sh` with `PI_CONTAINER_PODMAN=1` in offline, mirror, provider or unrestricted mode, or with `--container-build`
- **THEN** the launch exits nonzero before any engine call and states that host Podman delegation was removed in favor of image toolchains

#### Scenario: Non-enabling delegation values ignored

- **WHEN** `PI_CONTAINER_PODMAN` is unset, empty, `0`, `false`, or `true`, or `PI_CONTAINER_PODMAN_SOCKET` is set
- **THEN** the launcher ignores those variables and mounts no host Podman socket
