# container-session Specification

## Purpose

Provide concurrent-safe session reservation and finite, ownership-safe termination without losing application input or exit status.

## Requirements

### Requirement: Atomic bounded name reservation

The wrapper SHALL sanitize a physical workspace-derived prefix into a valid nonempty container name, list running and stopped containers, and start above the highest matching bounded decimal suffix. It SHALL reserve through create, retry confirmed collisions at most 20 create attempts, propagate listing/lookup errors, and never replace an existing container. Session CONTAINER_NAME SHALL match the reserved name.

#### Scenario: Existing names and leading zeroes

- **WHEN** matching names include suffixes `0`, `3`, and `08`, plus malformed or overlong suffixes
- **THEN** the initial candidate is suffix 9, unrelated/malformed suffixes are ignored, and stopped containers participate.

#### Scenario: Concurrent reservation or engine failure

- **WHEN** another caller reserves the candidate, or listing/collision lookup fails
- **THEN** only confirmed collisions advance to another candidate, attempts stop after 20, and operational errors fail without replacing or deleting another session.

### Requirement: Private owned container identity

The wrapper SHALL track its container through a private creation record containing one full 64-character lowercase hexadecimal ID with at most one terminating LF. Malformed or additional records SHALL not authorize cleanup. Destructive lifecycle operations SHALL target only this invocation's verified owned full ID, never a reusable name or prefix.

#### Scenario: Failed create with an owned ID

- **WHEN** creation returns nonzero but its private record contains a valid full ID
- **THEN** the wrapper attempts bounded removal of that ID, does not retry the name, and preserves the primary failure status.

#### Scenario: Invalid ownership evidence

- **WHEN** the private record is missing or contains a short ID, NUL, CR, additional LF/records, or other malformed data
- **THEN** the wrapper does not start or remove an unverified container and reports any unresolved creation outcome for manual inspection.

### Requirement: Input and exit-code transparency

The wrapper SHALL retain redirected stdin and EOF when attaching, allocate TTY only if both stdin and stdout are terminals, and return the application/attach exit status, including 125, unless interrupted. Cleanup failures SHALL not replace the primary status.

#### Scenario: Nonterminal streams

- **WHEN** input is piped or redirected, or stdout is redirected while stdin is a terminal
- **THEN** attachment receives the original input/EOF and does not allocate a TTY.

#### Scenario: Application error and cleanup error

- **WHEN** the application exits 125 and removal subsequently fails
- **THEN** the wrapper returns 125 and reports the failed owned cleanup separately.

### Requirement: First-signal bounded attached shutdown
In Pi and shell modes, a handled TERM, INT or HUP SHALL start shutdown at once and SHALL select status 143, 130 or 129 respectively. The wrapper SHALL forward the first signal once to the owned attached session, allow up to five seconds for graceful exit, and then attempt forced owned-container removal. Shutdown SHALL complete within one 20-second deadline; each shutdown engine call SHALL be bounded by the time left, and local clients SHALL be terminated and reaped within it. Later signals SHALL neither replace the status nor restart shutdown or extend its deadline.

#### Scenario: Stubborn application and repeated signals
- **WHEN** an attached application ignores TERM and the wrapper receives TERM followed by INT/HUP
- **THEN** it returns 143 within the 20-second deadline, forces owned removal, bounds client reaping, and leaves a concurrent unrelated session running

#### Scenario: Engine control failure
- **WHEN** forwarding or removal fails or stalls
- **THEN** the relevant control call ends within the time left, the wrapper preserves the first interruption status, and diagnostics identify the owned resource requiring inspection

### Requirement: Interrupted creation has finite reconciliation
A handled signal during creation SHALL start shutdown at once. The wrapper SHALL terminate the pending create client within the 20-second shutdown deadline, then recover the container through the validated private CID record, the create output and the session ownership label, and attempt removal only of a verified owned container. It SHALL neither start nor retry an interrupted session, wait indefinitely on a live client, or claim that local cancellation stopped the server request.

#### Scenario: Creation never completes
- **WHEN** creation stalls before or after CID publication and the wrapper receives TERM, INT, or HUP
- **THEN** it exits with the first signal status within the deadline, removes only a verified ID, reports unresolved ownership otherwise, and releases private bookkeeping

#### Scenario: CID published during cancellation
- **WHEN** the create client publishes a valid CID while handling TERM during cancellation
- **THEN** the final reconciliation discovers and removes that ID without starting the session or losing the original interruption status

### Requirement: Explicit network mode admission

Ordinary Pi and shell launches SHALL use the effective `HULL_QUARTZ_NETWORK`, explicit or from the managed launcher. An unset or empty mode SHALL select `provider`. A provider launch without its protected installation or provider settings SHALL exit with status 1 and a `setup required:` message. The message SHALL name `--hull-setup` and the explicit-mode alternative. The refusal SHALL come before engine queries, state creation or image operations. It SHALL NOT prompt, run setup or start an application. A mirror launch SHALL require a protected installation, a private egress runtime directory and an immutable proxy image setting. Help, setup, `--hull-toolchain`, `--hull-mirror` and `--hull-qualify` keep their own checks.

#### Scenario: Existing invocation without a mode

- **WHEN** a user runs `hull-quartz.sh` with no `HULL_QUARTZ_NETWORK` and no provider settings, interactively or with redirected input
- **THEN** it exits with status 1 and the setup-required message before any engine call, without application output, state or runtime resources
- **AND** the message names `bash <wrapper> --hull-setup` and states that an operator can set `HULL_QUARTZ_NETWORK` explicitly

#### Scenario: Empty mode with provider settings

- **WHEN** `HULL_QUARTZ_NETWORK` is empty and the provider settings select a protected installation
- **THEN** the launch runs in provider mode

#### Scenario: Help without a mode

- **WHEN** `--hull-help` runs with no mode
- **THEN** help succeeds without engine calls or state side effects

#### Scenario: Options and other settings do not imply setup

- **WHEN** an unconfigured launch uses shell, build, worktree or YOLO, `HULL_QUARTZ_MAINTENANCE=1`, or state, image, endpoint or policy settings
- **THEN** it receives the same setup-required refusal
- **AND** files in the current directory never admit the launch

#### Scenario: Mirror selected without prepared settings

- **WHEN** an ordinary Pi or shell launch selects `HULL_QUARTZ_NETWORK=mirror` without its protected installation or egress settings
- **THEN** the wrapper exits with setup guidance before engine queries or state creation

### Requirement: Name collisions are confirmed by ownership
When container creation fails without returning an ID and a container with the candidate name exists, the wrapper SHALL treat it as another session's container only when its session ownership label differs from this session's token. A container carrying this session's label SHALL be reconciled and removed as this session's own, never skipped.

#### Scenario: Another session holds the name
- **WHEN** creation fails, no ID was returned, and the existing container with that name carries another session's label
- **THEN** the wrapper retries the next numeric name without touching that container

#### Scenario: The engine created this session's container
- **WHEN** creation fails without returning an ID, and the container with that name carries this session's label
- **THEN** the wrapper reports the original creation failure, does not retry, and removes that container during bounded cleanup

### Requirement: Interrupted creation is recovered by ownership label
When creation is interrupted or fails and no valid ID was published, cleanup SHALL look up containers carrying this session's ownership label, within the shutdown budget, and remove the one it confirms as owned. It SHALL report unresolved creation only when that lookup fails or finds no confirmed owned container.

#### Scenario: Engine created the container before the client was cancelled
- **WHEN** a handled signal interrupts creation, the client publishes no ID, and the engine has created this session's container
- **THEN** cleanup finds it by the session label, confirms the label, removes it, and the wrapper returns the interruption status

#### Scenario: Nothing was created
- **WHEN** creation is interrupted and no container carries this session's label
- **THEN** the wrapper removes nothing and returns the interruption status

#### Scenario: Lookup unavailable
- **WHEN** the label lookup fails or times out
- **THEN** the wrapper reports that creation is unresolved and that engine inspection is required, without removing any container

### Requirement: Session environment is fixed by the launcher

Every Pi and shell session SHALL receive `TERM`, `COLORTERM`, `LANG` and `LC_ALL` when the host sets them, and SHALL set `USER` to the caller's name and `EDITOR` and `VISUAL` to `nano`. Unrestricted sessions SHALL also forward the host proxy variables in both cases, `ALL_PROXY` included. Restricted sessions SHALL NOT forward host proxy variables. No session SHALL receive a credential except as the credential rules allow.

#### Scenario: Unrestricted environment

- **WHEN** an unrestricted session starts with `TERM`, `LANG` and `ALL_PROXY` set on the host
- **THEN** the session receives `TERM`, `LANG` and `ALL_PROXY`, `USER` with the caller's name, and `EDITOR=nano`

#### Scenario: Restricted environment

- **WHEN** an offline, mirror or provider session starts with `HTTPS_PROXY` set on the host
- **THEN** the session receives `TERM` when set, `USER` and `EDITOR=nano`, but not the host `HTTPS_PROXY`

### Requirement: Session name and init process
Each create attempt SHALL set `CONTAINER_NAME` to the reserved container name and run with stdin from `/dev/null`. Unrestricted sessions SHALL run with `--init`. A failed create whose name holds this session's own container SHALL never count as a collision: that container SHALL be removed, or reported as unresolved.

#### Scenario: Session name inside the container
- **WHEN** an unrestricted session starts as `<prefix>-3`
- **THEN** it runs with `--init` and `CONTAINER_NAME=<prefix>-3`

#### Scenario: Own container behind a failed create
- **WHEN** create fails without publishing an ID and the engine reports this session's ownership label for the name
- **THEN** the wrapper returns the create status without retrying and removes that container

### Requirement: Read-only engine queries are bounded

Every read-only engine query (`info`, `version`, `ps`, image and container existence and inspection) SHALL be bounded by a timeout. A response with a carriage return or extra records SHALL be refused. `create`, `start`, `build` and `pull` SHALL NOT be bounded.

#### Scenario: Stalled engine query

- **WHEN** a read-only engine query does not answer
- **THEN** the wrapper stops after the query timeout with the query's diagnostic and creates no container

### Requirement: First-user setup guidance

README, wrapper help and setup guidance SHALL name `--hull-setup` as the first step for new users, `--hull-install` as the Windows installation entry, and `--hull-advanced-setup` for explicit mode and identity choices. They SHALL explain the managed launcher and the explicit operator alternative. They SHALL state that provider is the default mode, and that offline and mirror sessions cannot reach any model provider.

#### Scenario: User follows first-run guidance

- **WHEN** a new user reads the help or the README
- **THEN** they find how to run setup and then use its managed launcher
- **AND** they learn that offline has no external access, mirror mode serves approved dependency reads, and neither falls back to unrestricted

#### Scenario: Operator chooses a mode explicitly

- **WHEN** an operator reads the guidance
- **THEN** it explains that `HULL_QUARTZ_NETWORK` selects offline, mirror, provider or unrestricted, that builds need `HULL_QUARTZ_MAINTENANCE=1`, and that selecting a mode does not prove restricted readiness

### Requirement: Dedicated container home

Sessions SHALL use `HOME=/hull-home`: a fresh per-session `noexec` guest scratch directory in shared-state and read-only-state modes, or the isolated home with writable isolated state, whose `.npm` and `.cache` come from the project's guest cache. Pi state and the opted-in read-only global skills SHALL be mounted at fixed paths beneath it. The workspace SHALL keep its host absolute path. In shared-state mode, other files below `/hull-home` SHALL NOT survive the session.

#### Scenario: Default layout

- **WHEN** a default session starts
- **THEN** `HOME` is `/hull-home`, `~/.pi` is at `/hull-home/.pi`, the npm cache is the guest-scratch `/hull-home/.npm`, and neither `/hull-home/.agents` nor `/hull-home/.gitconfig` exists
- **AND** Pi, npm extension installation and Git work as before, and host state is unchanged apart from Pi's own writes

#### Scenario: Opted-in global skills

- **WHEN** `HULL_QUARTZ_AGENTS_DIR=1` is set and `~/.agents` exists
- **THEN** the shared core mounts its physical path at `/hull-home/.agents` with `ro,nosuid,nodev`, and session writes there fail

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

Wrapper help, the README, and `docs/providers.md` SHALL document `HULL_QUARTZ_PROVIDER`, `HULL_QUARTZ_ENV_VARS`, and all 38 supported fixed-host Pi providers (35 enabled hosts). The documentation SHALL state how desktop launchers forward provider variables via `native.forwarded_env` and `HULL_QUARTZ_ENV_VARS`. Wrapper help and the README SHALL document the read-only global skills opt-in `HULL_QUARTZ_AGENTS_DIR`. Help SHALL remain free of engine queries and state creation.

#### Scenario: Operator reads wrapper help

- **WHEN** the operator runs `--hull-help`
- **THEN** the output names `HULL_QUARTZ_PROVIDER` with its accepted values, `HULL_QUARTZ_ENV_VARS`, `HULL_QUARTZ_AGENTS_DIR`, and `docs/providers.md`, and names neither `HULL_QUARTZ_GITCONFIG` nor `HULL_QUARTZ_NPM_CACHE_SIZE`
- **AND** no engine query or state creation occurs

#### Scenario: Operator reads the provider catalog

- **WHEN** the operator opens `docs/providers.md`
- **THEN** it lists every provider included in the `pi` profile with its enabled HTTPS:443 host and credential variable(s), and documents why excluded providers (dynamic-host cloud, OAuth/subscription, local servers) are outside the base profile

### Requirement: Pi has no approval layer to bypass
`HULL_QUARTZ_YOLO` SHALL be a validated boolean (`0`, `1`, `true`, `false`, `yes`, `no`, any case, or empty), checked before engine queries as in the other wrappers. Pi runs its tools without approval prompts, so an enabled value SHALL print one stderr notice in a Pi session that it has no effect, a disabled value SHALL be silent, and neither SHALL change the engine arguments. Shell mode and the qualification probe SHALL ignore the variable. Help, README and `AGENTS.md` SHALL state that the container is the only boundary around Pi's tools.

#### Scenario: YOLO variable set
- **WHEN** `HULL_QUARTZ_YOLO=1` (or `true` or `YES`) is set for a Pi session
- **THEN** one notice states that Pi has no tool-approval layer and the setting has no effect, and the engine arguments equal those of the same launch without the variable

#### Scenario: YOLO disabled by the managed launcher
- **WHEN** a managed launch exports `HULL_QUARTZ_YOLO=0`
- **THEN** no YOLO notice is printed and the engine arguments are unchanged

#### Scenario: Invalid YOLO value
- **WHEN** `HULL_QUARTZ_YOLO` is set to another value, such as `2` or `on`
- **THEN** the wrapper exits with status 1 naming the variable and its accepted values, before engine queries or state creation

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

### Requirement: Other upstreams need named profiles
Subscription and OAuth logins (Claude Pro/Max, ChatGPT, GitHub Copilot and similar), cloud providers, custom base URLs, other gateways and local model servers SHALL need separately named, operator-approved profiles. Writable `~/.pi` settings, models and auth files, available keys and extensions SHALL NOT add hosts.

#### Scenario: Configuration names another upstream
- **WHEN** `~/.pi` models or settings, or an extension, configure a provider or base URL outside the selected profile
- **THEN** requests to it are denied and no host is added to the session policy

#### Scenario: Browser-callback login remains unsupported
- **WHEN** a user starts a Pi login that needs a host browser to reach a callback port in the container
- **THEN** no port is published and no host-network exception is added
- **AND** documentation names API keys as the supported method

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

The agent part SHALL make every build receive `PI_VERSION` from the first line of the installed `.version`; a launch SHALL stop before any image operation when `.version` is missing or empty. Offline, mirror and provider sessions SHALL receive `PI_OFFLINE=1`, `PI_SKIP_VERSION_CHECK=1` and `PI_TELEMETRY=0` after toolchain and forwarded variables.

#### Scenario: Version from the installation

- **WHEN** a launch builds the image and `.version` holds `0.80.8`
- **THEN** the build receives `--build-arg PI_VERSION=0.80.8`, and `.version` is one of the hashed build inputs

#### Scenario: Restricted settings win

- **WHEN** a toolchain sets `PI_TELEMETRY=1` or `HULL_QUARTZ_ENV_VARS` lists `PI_OFFLINE` in an offline, mirror or provider session
- **THEN** the session has `PI_TELEMETRY=0`, `PI_OFFLINE=1` and `PI_SKIP_VERSION_CHECK=1`
- **AND** the forwarding list skips `PI_OFFLINE` with a notice

### Requirement: Pi session settings win over toolchain variables

The Pi launcher SHALL pass the default toolchain environment before its own session variables, so that the variables it sets itself keep their values even when a toolchain names them outside the protected set. In restricted sessions these include `PI_OFFLINE`, `PI_SKIP_VERSION_CHECK` and `PI_TELEMETRY`.

#### Scenario: Toolchain sets a Pi setting

- **WHEN** a default toolchain's index entry sets `PI_TELEMETRY=1` and a restricted session starts
- **THEN** the session still has `PI_TELEMETRY=0`, `PI_OFFLINE=1` and `PI_SKIP_VERSION_CHECK=1`
