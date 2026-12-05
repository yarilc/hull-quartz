# Spec Delta

## MODIFIED Requirements

### Requirement: Dedicated interactive setup invocation
`--hull-setup` SHALL run basic setup and `--hull-advanced-setup` SHALL run advanced setup before ordinary runtime preflight. Each command SHALL require an interactive terminal and SHALL be used alone. Setup SHALL never implicitly start an ordinary Pi session. Help SHALL take precedence, describe both commands and remain side effect free.

#### Scenario: Setup before runtime configuration exists
- **WHEN** a terminal user requests either setup command with no protected installation or prepared image
- **THEN** setup runs its prerequisite checks and questionnaire without requiring either
- **AND** the option is not passed to Pi

#### Scenario: Unattended or ambiguous invocation
- **WHEN** a setup command is combined with another argument or has no interactive terminal
- **THEN** it fails with usage guidance before mutations or image operations

#### Scenario: Help takes precedence
- **WHEN** help is requested together with either setup command and invalid configuration
- **THEN** help succeeds without loading managed preferences, prompting or requiring Podman

### Requirement: Protected complete installation
Setup SHALL prepare all required files (including `launcher/core.sh` and `agent/launcher.sh`) in a native installation outside writable workspace, worktree-parent and state trees, validating ownership, ancestors and overlaps without repairing permissions or importing credentials. With `<host_root>` active, state mounts SHALL stay inside the allowed Pi and shared directories and away from sandbox control and sibling-wrapper paths, while workspaces stay outside `<host_root>`. Setup and smoke SHALL ignore `HULL_QUARTZ_ENV_VARS` and `HULL_QUARTZ_READONLY_STATE`.

#### Scenario: Checkout on a Windows mount
- **WHEN** setup runs from a checkout on a permission-emulating Windows filesystem and the user selects a valid native installation
- **THEN** it copies the required installation inputs to native storage and validates them there
- **AND** it does not require executing a compiled guard on the source mount

#### Scenario: Unsafe installation or state path
- **WHEN** a chosen path has unsafe ancestors, cannot enforce private permissions (and is not under a Windows host-NTFS-ACL-verified sandbox root on `drvfs`), or overlaps an application-writable mount
- **THEN** setup identifies the path and fails without modifying existing permissions or claiming completion

#### Scenario: Host sandbox control and sibling paths stay isolated from state mounts
- **WHEN** setup or a managed launch with `<host_root>` active selects a state directory that equals `<host_root>`, `<host_root>/hull-quartz`, or `<host_root>/shared`, or overlaps `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, or another wrapper's subtree
- **THEN** validation fails before image preparation or container launch naming the conflicting path

#### Scenario: Installed launcher core
- **WHEN** setup completes an installation
- **THEN** the release contains `launcher/core.sh` and `agent/launcher.sh` as protected files, and a managed launch refuses a release where either is writable by others

### Requirement: Mode-specific image and guard preparation

Setup SHALL inspect or prepare the runtime image and the additional components required by the selected mode. Every mode SHALL also receive the session engine image (`localhost/hull-quartz-engine:latest`), built from its digest-pinned base, and the engine seccomp profile derived from the engine host's default profile. Restricted modes SHALL receive a validated static guard and digest manifest. Mirror and provider modes SHALL also receive a private egress runtime directory and an immutable proxy image identity. Provider mode SHALL receive a valid selected provider policy. Existing suitable artifacts SHALL be reused unless refresh is approved.

#### Scenario: Fresh provider setup

- **WHEN** provider setup is approved with no prepared artifacts
- **THEN** setup prepares the pinned build inputs, toolchain, runtime, engine and proxy images, compiles the guard and validates its manifest and policy
- **AND** launch preferences refer to an inspected immutable proxy image rather than an unresolved local tag

#### Scenario: Offline or unrestricted setup

- **WHEN** setup prepares offline mode
- **THEN** it prepares the runtime, the guard and the engine image without requiring a provider proxy image or authentication
- **AND** unrestricted setup requires neither the restricted guard nor provider proxy components

#### Scenario: Preparation fails

- **WHEN** an image build, image inspection, guard compilation or validation fails
- **THEN** setup reports the failed stage and leaves the last working installation selected
- **AND** it does not substitute a different policy, toolchain or network mode

#### Scenario: Engine image and profile recorded

- **WHEN** setup prepares any mode
- **THEN** the installation records the engine image identity and the engine seccomp profile, and a later setup reuses them unless their inputs or the engine host's default profile changed

#### Scenario: Fresh mirror setup

- **WHEN** mirror setup is approved with no prepared artifacts
- **THEN** setup prepares the runtime and engine images, the guard, a private egress runtime and an immutable proxy image with the protected mirror inputs
- **AND** it qualifies the candidate through the selected runtime path

### Requirement: Persistent non-secret managed launch preferences

Setup SHALL save versioned non-secret preferences (schema 3) and a managed launcher usable from any workspace without exports. Preferences and launcher code SHALL stay outside application-writable mounts and be validated before use. The launcher SHALL preserve arguments, stdin, terminal handling and the current directory. Direct invocation SHALL accept explicit runtime modes. An unset or empty effective mode SHALL select Pi's provider default, which needs the provider settings or gets setup guidance. The saved workspace scope SHALL apply only to session launches: host management commands such as `--hull-toolchain` and `--hull-mirror` SHALL reach the wrapper with their arguments unchanged.

#### Scenario: New terminal and workspace

- **WHEN** the user invokes the managed launcher in a new terminal from a separate workspace
- **THEN** the saved network, profile, state, service, CA, workspace-scope and approval choices apply without modifying shell startup files
- **AND** the current directory determines the mounted workspace and container working directory

#### Scenario: Explicit environment overrides

- **WHEN** a supported runtime variable is explicitly present in the launch environment
- **THEN** its value, including an empty value, takes precedence over the saved default
- **AND** the effective configuration still passes existing conflict, privacy and enforcement checks

#### Scenario: Unsafe or malformed preferences

- **WHEN** managed preferences are untrusted, invalid or use an unsupported schema
- **THEN** the launcher fails before image operations or container creation without evaluating their contents as shell code

#### Scenario: Invoked dispatcher or alias is writable

- **WHEN** an invocation uses a dispatcher copy or a symlink chain with any entry inside a writable workspace or state mount
- **THEN** launch fails before application execution even if the configured command and final symlink target are protected
- **AND** relative paths and dot-dot components are interpreted with filesystem symlink semantics

#### Scenario: Legacy managed dispatcher needs migration

- **WHEN** an old managed dispatcher cannot identify its actual invocation path to the installed helper
- **THEN** normal launch fails with setup guidance while help and setup remain available
- **AND** setup atomically upgrades the recognized dispatcher without overwriting unrelated command files

#### Scenario: Saved mode supplies launch configuration

- **WHEN** a validated managed launcher supplies saved offline, mirror, provider or unrestricted mode and there is no network environment override
- **THEN** the wrapper uses that mode instead of its default
- **AND** existing mode-specific readiness and qualification checks still determine whether an application can start

#### Scenario: Empty network override is not replaced

- **WHEN** an operator explicitly sets `HULL_QUARTZ_NETWORK` to an empty value for a managed launch whose saved mode is offline, mirror or unrestricted
- **THEN** the empty value overrides the saved mode and the wrapper applies its provider default, with setup guidance when the provider settings are missing
- **AND** it does not silently restore the saved mode

#### Scenario: Explicit direct operator workflow

- **WHEN** an operator invokes the wrapper directly with a valid nonempty network mode and its required configuration
- **THEN** it proceeds through existing runtime checks without requiring managed preferences
- **AND** mode selection alone does not authorize maintenance or restricted qualification

#### Scenario: Toolchain command with the saved worktree scope

- **WHEN** setup saved the worktree scope and the operator runs the managed launcher with `--hull-toolchain list`, on Linux or through the Windows entry
- **THEN** the toolchain command lists the library and no session starts
- **AND** a session started by the same launcher still mounts the parent of the current directory

#### Scenario: Mirror command with the saved worktree scope

- **WHEN** setup saved worktree scope and the operator invokes `--hull-mirror add` through the managed launcher
- **THEN** the host management command checks that the import is outside the widened workspace and the session's writable state mounts

### Requirement: Runtime image built through the Pi wrapper
Setup SHALL build a new runtime image by running the installed release's `hull-quartz.sh --hull-build` without Pi arguments, under maintenance authorization and with the candidate image tag, then inspect the candidate's immutable identity. The profile SHALL declare no `install.runtime_build` field: every wrapper's setup builds this way. The build SHALL use the same build arguments and `build-inputs-hash` label as a launch and start no session. A reused runtime image SHALL keep its labels. When host CA trust is enabled, setup SHALL pass the trust selection and the selected bundle to that build, and the wrapper SHALL give the bundle to its runtime build only as the non-persisted `build-ca` secret.

#### Scenario: Fresh runtime build
- **WHEN** approved setup has no reusable runtime image
- **THEN** the wrapper builds the candidate tag with Pi from `.version` and a `build-inputs-hash` label that matches the installed inputs
- **AND** the managed launcher and the smoke check accept the image without a staleness stop

#### Scenario: Build failure
- **WHEN** the wrapper build fails or the candidate tag cannot be inspected afterwards
- **THEN** setup reports the runtime build stage and leaves the last working installation selected

#### Scenario: Stale reusable image
- **WHEN** the reusable runtime image carries a staleness label that does not match the installed inputs
- **THEN** the smoke check stops with the stale-image message instead of declaring the sandbox ready, and a rerun with refresh rebuilds it through the wrapper

#### Scenario: Bun is not selected by setup
- **WHEN** setup runs, or a managed launch starts, with `PI_ENABLE_BUN` set in the operator's environment
- **THEN** the setup-built image matches the launch's inputs, so neither setup nor the launch stops as stale
- **AND** the image contains no Bun

#### Scenario: Wrapper-built runtime with host CA trust
- **WHEN** setup prepares the runtime image with host CA trust enabled
- **THEN** the wrapper's build receives the selected bundle as the `build-ca` secret, and the built image contains neither the bundle nor its temporary copy

#### Scenario: Wrapper-built runtime without host CA trust
- **WHEN** setup prepares the runtime image with host CA trust disabled
- **THEN** the wrapper's build receives no build secret and no host CA bundle

### Requirement: Saved budgets govern managed launches and verification
The managed launcher SHALL supply saved budgets and lifetime through `HULL_QUARTZ_MEMORY_LIMIT`, `HULL_QUARTZ_CPU_LIMIT`, `HULL_QUARTZ_PIDS_LIMIT` and `HULL_QUARTZ_RUN_TIMEOUT` when absent from the launch environment, while explicit variables take precedence. Setup smoke and qualification SHALL use saved values for every enforceable budget through cgroup controllers or the process rlimit fallback.

#### Scenario: Managed launch uses saved budgets
- **WHEN** the user launches through the managed command with no budget variables exported
- **THEN** the Pi container receives the saved budgets and lifetime
- **AND** a restricted launch reuses the setup report when it matches the current identity and is reusable, or qualifies the same settings for the current host

#### Scenario: Explicit override differs from qualified values
- **WHEN** the user exports `HULL_QUARTZ_MEMORY_LIMIT=16g` for a restricted managed launch qualified with `4g`
- **THEN** the managed bootstrap qualifies the effective 16g limit and starts Pi only after qualification succeeds

#### Scenario: Smoke verifies saved values
- **WHEN** setup runs its installed smoke check
- **THEN** the smoke compares the effective cgroup limits of every cgroup-enforced budget with the saved budgets, not with ambient environment values
- **AND** when the process budget uses the rlimit fallback, it compares the effective soft and hard process rlimit with the saved process budget
- **AND** it requires every budget whose controller is missing to have no cgroup limit

#### Scenario: Setup plan names unenforced budgets
- **WHEN** setup runs on an engine that does not delegate the `cpu` controller
- **THEN** the setup plan lists the CPU budget as not enforced, with the missing controller, and setup continues without an extra question

#### Scenario: Setup plan names the process rlimit fallback
- **WHEN** setup runs on an engine that does not delegate the `pids` controller, on a host that counts the process rlimit per container
- **THEN** the setup plan lists the process budget as enforced through the process rlimit, with the missing controller, and setup continues without an extra question

#### Scenario: Setup plan names a cgroup manager without limits
- **WHEN** setup runs on a rootless engine with the `cgroupfs` cgroup manager that reports every controller
- **THEN** the setup plan lists no enforced cgroup budget, names the `cgroupfs` manager as the reason for the memory and CPU budgets, and lists the process budget mechanism
- **AND** setup continues without an extra question

### Requirement: Setup started by the Windows entry

When the Windows entry starts setup, setup SHALL omit the shell `PATH` guidance and the managed-command lines for launching and reviewing setup from its plan and summary, and SHALL state that the Windows entry starts sessions. Its pending authentication steps SHALL name `<name>.ps1` and PowerShell's `$env:`, not the managed command. Setup started from a Linux shell SHALL keep that guidance.

#### Scenario: Setup from the Windows entry

- **WHEN** the user runs `<name>.ps1 --hull-setup`, or `--hull-install` runs setup from the installed copy
- **THEN** the setup output contains no `export PATH=` line, no shell startup file and no distribution path of the managed command, and the entry then prints how to start sessions

#### Scenario: Login postponed from the Windows entry

- **WHEN** setup started by the Windows entry selects a method with login arguments and the user declines the login
- **THEN** the next authentication action is `<name>.ps1` followed by the login arguments, with no distribution path

#### Scenario: API key method from the Windows entry

- **WHEN** setup started by the Windows entry selects a method with a credential variable `<KEY>`
- **THEN** it says to set `$env:<KEY>` in PowerShell before running `<name>.ps1`

#### Scenario: Setup from a Linux shell

- **WHEN** setup runs from a Linux shell whose `PATH` lacks the managed command directory
- **THEN** it prints the `export PATH=` guidance and the managed-command lines as before

### Requirement: Self-contained image build contexts

Every image build context shipped by a release SHALL admit through its `.containerignore` allowlist every source file copied by its `Containerfile`, and every Python module copied into the proxy or runtime image SHALL have its local module imports present in that image. Setup SHALL include `network/.containerignore` in the proxy image reuse inputs so build-context filter changes trigger a rebuild.

#### Scenario: Proxy image build context admits all mirror modules

- **WHEN** setup builds the egress proxy image from `network/Containerfile`
- **THEN** `network/.containerignore` admits `Containerfile`, `.containerignore`, and every module named in `COPY` (including `mirror.py`, `mirror_policy.py`, `mirror_cache.py`, and `mirror_metadata.py`)
- **AND** every local module imported by those proxy files is copied into `/opt/hull-egress/`

#### Scenario: Runtime image includes modules imported by copied egress code

- **WHEN** the runtime image is built from `Containerfile`
- **THEN** `.containerignore` admits every file copied by `Containerfile`
- **AND** `Containerfile` copies `network/revisions.py` alongside `network/relay.py` and `network/mux.py` so `/opt/hull-egress/mux.py` resolves its local imports inside the built image

#### Scenario: Proxy image reuse invalidates when the build-context allowlist changes

- **WHEN** `network/.containerignore` differs between the previous release and the candidate release during setup
- **THEN** setup does not reuse the previous proxy image identity and builds a fresh proxy image

### Requirement: Portable host wrapper preferences for machine recovery
When a host sandbox data directory is active, setup SHALL save versioned non-secret portable preferences (`schema_version: 1`: `wrapper`, `network`, `auth`, `state_mode`, `yolo`, `worktree`, budgets, `run_timeout`, `trust_ca`) atomically to `<host_root>/hull-quartz/preferences.json` upon activation. On a fresh machine with no guest `setup.json`, setup SHALL validate and load `preferences.json` to seed defaults without auto-migrating guest credentials.

#### Scenario: Portable preferences saved on activation
- **WHEN** setup activates a release with a host sandbox data directory active
- **THEN** setup writes `<host_root>/hull-quartz/preferences.json` atomically with `schema_version: 1`, `wrapper: "hull-quartz"`, and only non-secret portable settings (omitting guest-local paths, image IDs, and credentials)

#### Scenario: Fresh Podman Machine seeds defaults from host preferences
- **WHEN** the Podman Machine was recreated so no guest `setup.json` exists, `<host_root>/hull-quartz/preferences.json` exists, and the operator runs `--hull-setup` or `--hull-advanced-setup`
- **THEN** setup validates `preferences.json`, seeds the questionnaire defaults (including `state_mode` mapping to `<host_root>/hull-quartz/config` or `<host_root>/hull-quartz/state`, `worktree`, `auth`, and saved budgets/lifetime in advanced setup), and neither copies nor imports guest-local credentials

#### Scenario: Malformed or untrusted host preferences refused
- **WHEN** `<host_root>/hull-quartz/preferences.json` is a symlink, has an unsupported schema version, contains unknown fields, mismatches `hull-quartz`, or fails privacy validation
- **THEN** setup fails naming `preferences.json` before mutating installation state or preparing images

### Requirement: Post-setup saved toolchain restore prompt
After setup activates a release and finishes re-verification while a host sandbox data directory is active, if `<host_root>/shared/toolchains/` holds saved recipes not installed in the guest library, setup SHALL list them and offer interactively to restore them. Declining or encountering a restore failure SHALL NOT fail or roll back the activated release.

#### Scenario: Operator accepts post-setup toolchain restore
- **WHEN** setup activates a release on a fresh machine while `<host_root>/shared/toolchains/` contains saved recipes absent from the guest library and the operator answers yes
- **THEN** setup invokes `--hull-toolchain restore` using the activated release so missing toolchains are installed in dependency order and verified against the new runtime image

#### Scenario: Operator declines post-setup toolchain restore
- **WHEN** saved host toolchain recipes are missing from the guest library and the operator declines the post-setup restore prompt
- **THEN** setup completes normally, keeps the activated release ready, and prints `hull-quartz --hull-toolchain restore` for later use

#### Scenario: Restore failure does not roll back the activated sandbox
- **WHEN** the operator accepts the post-setup restore prompt and one or more saved recipes fail to restore
- **THEN** setup reports the restore failure and retry command, keeps the activated release ready, and does not roll back the sandbox installation

#### Scenario: No prompt when all saved toolchains are already installed
- **WHEN** no host recipe directory exists or every saved recipe under `<host_root>/shared/toolchains/` is already present in the guest library
- **THEN** setup displays no toolchain restore prompt

### Requirement: Basic setup questions and defaults
Basic setup SHALL select provider networking, offer its enabled provider choice and require a verified launch service. It SHALL set the compatible `HULL_QUARTZ_YOLO` value, which has no effect on Pi tool approvals, prompt for memory, CPU and process budgets, and use the CA trust choice captured by the desktop entry when available.

#### Scenario: Basic setup with no saved settings
- **WHEN** a first-time user explicitly chooses `anthropic` and accepts the basic budget defaults on an eligible engine
- **THEN** the managed installation selects `anthropic-api`, shared state and the 6 GiB, 4 CPU and 1024 task defaults
- **AND** it preserves the credential-pending status when the selected provider's API key is absent

#### Scenario: Basic setup after an advanced run
- **WHEN** basic setup reruns with a saved non-provider mode and a valid Pi authentication method
- **THEN** setup selects provider networking, proposes that method as the default and applies compatible saved choices for settings omitted by the basic workflow

#### Scenario: No verified launch service
- **WHEN** basic setup cannot verify a same-host rootless service
- **THEN** it stops with guidance to resolve the service or choose unrestricted mode through advanced setup, before image preparation
