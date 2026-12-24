# container-session Specification

## Purpose

Provide concurrent-safe session reservation and finite, ownership-safe termination without losing application input or exit status.

## Requirements

### Requirement: Provider credentials follow the selected provider
`HULL_QUARTZ_PROVIDER` SHALL optionally select one provider whose API-key variables a `provider` or `unrestricted` session forwards by name; accepted values SHALL include the 38 supported fixed-host Pi providers, `amazon-bedrock`, `azure`, `google-vertex`, and `none` (the default when unset). Unselected provider variables, `GH_TOKEN`, and `GITHUB_TOKEN` SHALL NOT be forwarded unless listed in `HULL_QUARTZ_ENV_VARS`. Offline and mirror modes SHALL forward no provider variable.

#### Scenario: Profile variable sets
- **WHEN** a supported `HULL_QUARTZ_PROVIDER` value is selected in `provider` or `unrestricted` mode
- **THEN** the nonempty variables of that provider's documented set (as listed in `docs/providers.md`) are forwarded by name, with `OPENAI_BASE_URL` and `AZURE_OPENAI_BASE_URL` forwarded only in `unrestricted` mode and `none` forwarding no variable

#### Scenario: Selected provider
- **WHEN** `HULL_QUARTZ_PROVIDER=anthropic` is set in `provider` or `unrestricted` mode and `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, and `GH_TOKEN` are set on the host
- **THEN** only `ANTHROPIC_API_KEY` among them reaches the session, by name

#### Scenario: Profile with several variables
- **WHEN** `HULL_QUARTZ_PROVIDER=amazon-bedrock` is set in `unrestricted` mode and some of its variables are set on the host
- **THEN** each nonempty variable of that profile reaches the session by name and unset ones are omitted

#### Scenario: No provider selected
- **WHEN** `HULL_QUARTZ_PROVIDER` is unset or `none`
- **THEN** no provider variable, `GH_TOKEN`, or `GITHUB_TOKEN` reaches the session, and no notice is printed
- **AND** credentials stored by Pi's `/login` in `~/.pi/agent/auth.json` remain usable

#### Scenario: Unsupported provider value
- **WHEN** `HULL_QUARTZ_PROVIDER` is empty, differs in case, or names an unsupported provider
- **THEN** the wrapper exits with status 1 naming the variable and listing the accepted values, before any engine query or state creation

#### Scenario: Restricted modes omit base-URL overrides and offline/mirror forward nothing
- **WHEN** `offline` or `mirror` mode runs with `HULL_QUARTZ_PROVIDER=openai` and `OPENAI_API_KEY` set on the host, or `provider` mode runs with `HULL_QUARTZ_PROVIDER=openai` and both `OPENAI_API_KEY` and `OPENAI_BASE_URL` set on the host
- **THEN** `offline` and `mirror` modes forward no provider variable, and `provider` mode forwards `OPENAI_API_KEY` by name while omitting `OPENAI_BASE_URL`

### Requirement: Exposure controls are documented
Wrapper help, the README and `docs/providers.md` SHALL document `HULL_QUARTZ_PROVIDER`, `HULL_QUARTZ_ENV_VARS`, and all 38 supported fixed-host Pi providers (35 enabled hosts). The documentation SHALL state how desktop launchers forward provider variables via `native.forwarded_env` and `HULL_QUARTZ_ENV_VARS`. Wrapper help and the README SHALL document the read-only global skills opt-in `HULL_QUARTZ_AGENTS_DIR`.

#### Scenario: Operator reads wrapper help
- **WHEN** the operator runs `--hull-help`
- **THEN** the output names `HULL_QUARTZ_PROVIDER` with its accepted values, `HULL_QUARTZ_ENV_VARS`, `HULL_QUARTZ_AGENTS_DIR`, and `docs/providers.md`, and names neither `HULL_QUARTZ_GITCONFIG` nor `HULL_QUARTZ_NPM_CACHE_SIZE`

#### Scenario: Operator reads the provider catalog
- **WHEN** the operator opens `docs/providers.md`
- **THEN** it lists every provider included in the `pi` profile with its enabled HTTPS:443 host and credential variable(s), and documents why excluded providers (dynamic-host cloud, OAuth/subscription, local servers) are outside the base profile

### Requirement: Pi has no approval layer to bypass
Pi runs its tools without approval prompts, so an enabled `HULL_QUARTZ_YOLO` SHALL print one stderr notice that it has no effect and SHALL NOT change engine arguments; a disabled value SHALL be silent. Help, README and `AGENTS.md` SHALL state that the container is the only boundary around Pi's tools.

#### Scenario: YOLO variable set
- **WHEN** `HULL_QUARTZ_YOLO` is enabled for a Pi session
- **THEN** one notice states that Pi has no tool-approval layer and the setting has no effect, and the engine arguments equal those of the same launch without the variable

#### Scenario: YOLO disabled
- **WHEN** `HULL_QUARTZ_YOLO` is disabled for a Pi session
- **THEN** no YOLO notice is printed and the engine arguments are unchanged

#### Scenario: Project-file trust is separate
- **WHEN** a reader looks up Pi's `--approve` option in the help or README
- **THEN** it is described as trust in project-local files, not as tool approval or YOLO

### Requirement: Pi tools and extensions under the outer boundary

Pi's interactive TUI, its tools, extensions and skills SHALL run under the guard. Their communication SHALL be limited to own-loopback TCP, pipes and connected socket pairs. A component needing a named Unix socket, a host service or an unapproved endpoint SHALL fail with documented guidance; the guard SHALL NOT be weakened for it. Pi has no tool-approval layer, so guard and proxy are the only enforcement.

#### Scenario: Interactive session in a restricted mode

- **WHEN** the Pi TUI starts in a PTY in offline, mirror or provider mode and quits
- **THEN** the interface renders and exits cleanly

#### Scenario: Component needs an unavailable transport

- **WHEN** an extension, a runtime package install, or a tool requires a named Unix socket, a host service or an unapproved remote host
- **THEN** that component fails while the session and its outer restrictions stay unchanged
- **AND** the README and the validation record name the affected workflows

### Requirement: Unified Pi provider profile
Provider mode SHALL provide a single base protected profile named `pi` covering the 35 fixed-host HTTPS:443 destinations (38 built-in Pi providers) compatible with `hull-quartz` as confirmed against the pinned Pi release. Wildcards SHALL NOT be used. The complete list of supported providers and enabled hosts SHALL be documented in `docs/providers.md`.

#### Scenario: API profile
- **WHEN** the `pi` provider profile is selected
- **THEN** only the 35 approved fixed HTTPS:443 provider hosts recorded in `agent/policies/default.json` are reachable
- **AND** unapproved domains, update/telemetry hosts, and private or loopback addresses remain denied

#### Scenario: Gateway profile inventory
- **WHEN** `agent/policies/default.json` is validated
- **THEN** its `pi` profile lists the exact confirmed HTTPS:443 host inventory, records the pinned Pi version and source date, and matches `agent/profile.json` and `docs/providers.md`

#### Scenario: Profile inventory is dated
- **WHEN** the `pi` profile is shipped
- **THEN** the policy records the pinned Pi version, the source documentation date, and the confirmed hosts

#### Scenario: Credential follows the profile
- **WHEN** a provider session runs with the `pi` profile
- **THEN** credentials stored by Pi's interactive `/login` in `~/.pi/agent/auth.json`, operator-listed variables in `HULL_QUARTZ_ENV_VARS`, and the variable set selected by `HULL_QUARTZ_PROVIDER` (when set) reach the container by name without exposing values in engine arguments
- **AND** offline and mirror sessions receive no provider credential from the wrapper

### Requirement: Image with the common toolset

The image SHALL be built on `docker.io/library/node:24-bookworm-slim` referenced by digest and SHALL provide Pi, the Podman client and the common toolset shared with the other wrappers, without a caller identity. OpenSpec SHALL NOT be installed in the image; it comes from the operator toolchain library. Its entrypoint SHALL run Pi.

#### Scenario: Common toolset

- **WHEN** the recipe is inspected
- **THEN** it installs `bash`, `bubblewrap`, `bzip2`, `ca-certificates`, `coreutils`, `curl`, `diffutils`, `file`, `findutils`, `gawk`, `git`, `grep`, `jq`, `less`, `nano`, `patch`, `podman`, `procps`, `python3`, `ripgrep`, `sed`, `tar`, `unzip`, `util-linux`, `xz-utils` and `zip`

#### Scenario: Tool inventory in a session

- **WHEN** a session runs as the mapped non-root user
- **THEN** each listed tool, `pi` and `podman` are available, with or without a session container engine
- **AND** `openspec` is absent unless an operator toolchain supplies it

### Requirement: Pi session settings from the agent part
The agent part SHALL make every build receive `PI_VERSION` from the first line of the installed `.version`; a launch SHALL stop before any image operation when `.version` is missing or empty. Offline, mirror and provider sessions SHALL receive `PI_OFFLINE=1`, `PI_SKIP_VERSION_CHECK=1` and `PI_TELEMETRY=0`.

#### Scenario: Version from the installation
- **WHEN** a launch builds the image and `.version` holds `0.80.8`
- **THEN** the build receives `--build-arg PI_VERSION=0.80.8`, and `.version` is one of the hashed build inputs

#### Scenario: Restricted settings
- **WHEN** an offline, mirror or provider Pi session starts
- **THEN** it has `PI_OFFLINE=1`, `PI_SKIP_VERSION_CHECK=1` and `PI_TELEMETRY=0`

### Requirement: Runtime image entrypoint and home
The runtime image SHALL use `pi` as its entrypoint with `HOME=/hull-home` and `HULL_QUARTZ_CONFIG_DIR=/hull-home/.pi`, and `/workspace` as the working directory. Its home SHALL be created in a layer and contain no baked-in credentials.

#### Scenario: Image entrypoint and home
- **WHEN** a container starts from the runtime image
- **THEN** its entrypoint is `pi`, `HOME` is `/hull-home`, and `HULL_QUARTZ_CONFIG_DIR` is `/hull-home/.pi`
