# container-isolation Specification

## Purpose

Define the identity and filesystem boundary used by Pi and shell sessions while preserving extension and tooling workflows.

## Requirements

### Requirement: Caller identity without additional capabilities

Sessions SHALL use keep-id user namespaces and the caller's numeric UID/GID, drop all capabilities without additions, and retain no-new-privileges and configured resource limits, with or without a session container engine. Pi, npm extension installation and Git SHALL operate without namespace-root privileges using the declared writable locations.

#### Scenario: Non-root workflow

- **WHEN** a caller starts a session and writes workspace/state files, installs an npm extension, or commits a disposable Git change
- **THEN** the process and resulting files use the caller's identity and no DAC_OVERRIDE, CHOWN, SETGID, or SETUID capability is added.

### Requirement: Private writable persistent state

Before image operations the wrapper SHALL validate the physical `.pi` source, from native host defaults, the verified desktop sandbox root, or the isolated state directory, as directories owned by the caller, readable/writable/traversable, with no group/other permissions except inside the verified Windows NTFS sandbox root on confirmed `drvfs` or `9p`, where host ACL validation applies. Missing writable state SHALL be created with a scoped umask 077. Invalid existing state SHALL cause failure without chmod, chown, replacement, or credential import.

#### Scenario: Missing or acceptable writable state

- **WHEN** state directories are missing or already satisfy ownership, privacy, and access checks
- **THEN** a missing directory is created privately and the validated physical path is mounted at `/hull-home/.pi`.

#### Scenario: Existing insecure or unusable state

- **WHEN** the source is a file, dangling symlink, wrong-owner directory, inaccessible directory, or fails the applicable POSIX privacy or verified Windows host-path checks
- **THEN** startup fails before image operations with repair guidance and leaves existing content and permissions untouched.

#### Scenario: Configuration directory override

- **WHEN** `HULL_QUARTZ_CONFIG_DIR` names a private absolute directory
- **THEN** it replaces `~/.pi` and is mounted at `/hull-home/.pi`; a relative value fails before engine queries
- **AND** every session has `HULL_QUARTZ_CONFIG_DIR=/hull-home/.pi`, and the host value is never forwarded

#### Scenario: Desktop shared state

- **WHEN** a managed desktop session uses shared state without a config override
- **THEN** the launcher mounts the verified host sandbox root's `hull-quartz/config` at `/hull-home/.pi`, and the shared core mounts `shared/.agents` read-only at `/hull-home/.agents` only with exact `HULL_QUARTZ_AGENTS_DIR=1`
- **AND** the paths are validated before the launch

#### Scenario: Global skills are not writable state

- **WHEN** a session starts without exact `HULL_QUARTZ_AGENTS_DIR=1`
- **THEN** no `.agents` directory is validated, created or mounted, and an existing `~/.agents` stays unchanged

### Requirement: Read-only persistent state remains available

With `HULL_QUARTZ_READONLY_STATE` enabled (a boolean: `1`, `true` or `yes`, any case), the configuration directory, from shared state or from the isolated home, SHALL be mounted read-only below the ephemeral home after physical-path, directory, read, and traverse checks. This mode SHALL neither create missing state nor require write permission or silently copy credentials. The isolated home itself SHALL NOT be mounted, and the read-only directories SHALL NOT be writable inputs of restricted preparation.

#### Scenario: Readable state without write access

- **WHEN** read-only state is enabled and the configuration source is readable and traversable
- **THEN** startup accepts it without writable-state ownership/privacy requirements and session writes to the mount fail

#### Scenario: Missing read-only state

- **WHEN** read-only state is enabled but the configuration source is absent or unreadable
- **THEN** startup fails before image operations and does not create or modify the source

#### Scenario: Invalid switch value

- **WHEN** `HULL_QUARTZ_READONLY_STATE` is set to a value such as `2`
- **THEN** the wrapper exits with status 1 naming the variable before engine queries

### Requirement: Physical workspace binds without host relabeling

The default workspace source, destination, and workdir SHALL be the exact physical absolute current directory. Workspace and state binds SHALL omit automatic SELinux relabeling. The sensitive-workspace refusal of the `workspace-mounts` capability SHALL apply to the exposed workspace, including the parent selected by worktree mode. Access failures SHALL not trigger relabeling or confinement bypasses.

#### Scenario: Symlinked launch directory

- **WHEN** a session starts through a symlink to a project, including a path with spaces
- **THEN** the bind source/destination and workdir retain the physical absolute path and no `:z` or `:Z` mount option is used.

#### Scenario: Sensitive parent or SELinux denial

- **WHEN** worktree mode exposes a refused parent without `HULL_QUARTZ_ALLOW_UNSAFE_WORKSPACE=1`, or host policy denies mount access
- **THEN** startup fails with an actionable diagnostic and does not change host labels or disable security enforcement.

### Requirement: Explicit bounded ephemeral storage

Read-only sessions SHALL explicitly provide `/tmp`, `/var/tmp` and `/run` as finite `tmpfs` mounts and the container home on per-session native guest scratch storage, all `noexec`, nosuid/nodev, with mapped-user access. Automatic read-only tmpfs provisioning SHALL add no writable path beyond these explicit temporary and device mounts. Temporary contents SHALL disappear after the session.

#### Scenario: Declared temporary mount policy

- **WHEN** a default session starts
- **THEN** `/tmp` provides 128 MiB and `/var/tmp` 64 MiB with rw,noexec,nosuid,nodev,mode=1777, and `/run` provides 32 MiB noexec,nosuid,nodev and is not writable by the session user
- **AND** `/hull-home` is a fresh per-session guest scratch directory mounted noexec,nosuid,nodev, not a `tmpfs`, and holds the npm cache `/hull-home/.npm` without a mount of its own

#### Scenario: Writable scope and lifetime

- **WHEN** the mapped user writes in every writable temporary location, attempts a root-filesystem write, and starts a second session
- **THEN** temporary writes succeed within capacity, the root write fails, and previous temporary data is absent while writable persistent state remains

#### Scenario: Dedicated executable scratch and noexec cache

- **WHEN** a session writes and runs a compiled binary under `/hull-scratch` and attempts to execute a binary under `/hull-cache`
- **THEN** execution succeeds in `/hull-scratch` (on an executable native guest filesystem) and is denied in `/hull-cache`

### Requirement: Sessions have explicit resource budgets

Every Pi and shell container SHALL be created with a memory limit, a CPU limit and a process limit for each budget whose cgroup v2 controller (`memory`, `cpu`, `pids`) the verified rootless engine delegates. The defaults SHALL be 6 GiB memory, 4 CPUs and 1024 processes. `HULL_QUARTZ_MEMORY_LIMIT`, `HULL_QUARTZ_CPU_LIMIT` and `HULL_QUARTZ_PIDS_LIMIT` SHALL override them. Only an unset variable SHALL select its default; no value SHALL disable a budget, and only a missing controller SHALL leave it unenforced.

#### Scenario: Accepted formats

- **WHEN** the operator sets a budget variable
- **THEN** memory accepts a positive integer with unit `k`, `m` or `g`, CPU accepts a positive decimal with at most three fractional digits up to 1024, and the process limit accepts an integer from 1 to 4194304

#### Scenario: Default budgets

- **WHEN** a session starts with none of the budget variables set on an engine delegating the `cpu`, `memory` and `pids` controllers
- **THEN** the container is created with 6 GiB memory, 4 CPUs and 1024 processes

#### Scenario: Operator overrides budgets

- **WHEN** the operator sets `HULL_QUARTZ_MEMORY_LIMIT=8g`, `HULL_QUARTZ_CPU_LIMIT=1.5` and `HULL_QUARTZ_PIDS_LIMIT=1024` on an engine delegating all three controllers
- **THEN** the container is created with exactly those limits

#### Scenario: Invalid or unbounded budget value

- **WHEN** a budget variable is set but empty or whitespace, zero, negative, `-1`, `max`, non-numeric, out of range, or has an unsupported unit
- **THEN** the wrapper exits with status 1 and names the variable before any engine query, state creation or image operation

#### Scenario: Controller not delegated

- **WHEN** the verified engine does not delegate the `cpu` controller
- **THEN** the container is created without a CPU limit, while the memory and process limits are still applied when their controllers are delegated
- **AND** the session continues and prints a notice naming the unenforced CPU budget and why it is unenforced

#### Scenario: Process controller not delegated

- **WHEN** the verified engine does not delegate the `pids` controller
- **THEN** the container is created with an explicitly unlimited cgroup process setting, so no engine default requests the missing controller
- **AND** the process budget follows the process rlimit fallback

### Requirement: Resource budgets are verified, not assumed

Before starting the application, each launch SHALL inspect the created container and require each cgroup-enforced budget to equal its selected value and each budget whose controller is not delegated to have no cgroup limit. A mismatch or missing enforced limit SHALL stop startup with an actionable diagnostic, without a retry using weaker limits. Runtime verification SHALL measure the effective cgroup v2 limits inside the session in the same way.

#### Scenario: Engine ignores a budget

- **WHEN** the created container reports no limit or a different limit for a budget whose controller the engine delegates
- **THEN** the wrapper removes only its own container and exits non-zero before the application starts
- **AND** the diagnostic names rootless cgroup v2 controller delegation and the controllers the engine reported

#### Scenario: Unenforced budget unexpectedly present

- **WHEN** the created container reports a cgroup limit for a budget whose controller the engine does not delegate
- **THEN** the wrapper removes only its own container and exits non-zero before the application starts

#### Scenario: Effective limits are measured

- **WHEN** the real-engine runtime checks run a session with default and overridden budgets
- **THEN** the container's cgroup v2 `memory.max`, `pids.max` and `cpu.max` match the selected budgets for every delegated controller, and are absent or unlimited for the others
- **AND** on the process rlimit fallback, the session's soft and hard process rlimit equal the selected process budget
- **AND** a process count beyond the process limit fails inside the session, unless the process budget is unenforced

### Requirement: Hardening controls are documented

Wrapper help and the README SHALL document the budget variables with defaults and accepted formats, the lifetime variable, the unsafe-workspace override with the refused directories, and that capabilities are dropped in every mode. They SHALL document the process rlimit fallback, its per-session scope, the condition under which it applies, and that memory and CPU have no fallback. They SHALL state that budgets and tmpfs sizes do not bound workspace or state storage growth. Help SHALL remain free of engine queries and state creation.

#### Scenario: Operator reads wrapper help

- **WHEN** the operator runs `--hull-help`
- **THEN** the output lists `HULL_QUARTZ_MEMORY_LIMIT`, `HULL_QUARTZ_CPU_LIMIT`, `HULL_QUARTZ_PIDS_LIMIT`, `HULL_QUARTZ_RUN_TIMEOUT` and `HULL_QUARTZ_ALLOW_UNSAFE_WORKSPACE` with their defaults
- **AND** it states that capabilities are dropped and budgets do not limit persistent storage
- **AND** no engine query or state creation occurs

#### Scenario: Operator reads about the process rlimit fallback

- **WHEN** the operator reads the README or wrapper help
- **THEN** it states that, without the `pids` controller, the process budget is enforced through the process rlimit per session when the host counts it per container
- **AND** it states that the usable process count is slightly below the budget because of container startup tasks

### Requirement: Dedicated container home

Sessions SHALL use `HOME=/hull-home`: a fresh per-session `noexec` guest scratch directory in shared-state and read-only-state modes, or the isolated home with writable isolated state, whose `.npm` and `.cache` come from the project's guest cache. Pi state and the opted-in read-only global skills SHALL be mounted at fixed paths beneath it. The workspace SHALL keep its host absolute path. In shared-state mode, other files below `/hull-home` SHALL NOT survive the session.

#### Scenario: Default layout

- **WHEN** a default session starts
- **THEN** `HOME` is `/hull-home`, `~/.pi` is at `/hull-home/.pi`, the npm cache is the guest-scratch `/hull-home/.npm`, and neither `/hull-home/.agents` nor `/hull-home/.gitconfig` exists
- **AND** Pi, npm extension installation and Git work as before, and host state is unchanged apart from Pi's own writes

#### Scenario: Opted-in global skills

- **WHEN** `HULL_QUARTZ_AGENTS_DIR=1` is set and `~/.agents` exists
- **THEN** the shared core mounts its physical path at `/hull-home/.agents` with `ro,nosuid,nodev`, and session writes there fail

### Requirement: Isolated persistent state option

`HULL_QUARTZ_STATE_DIR` SHALL select a private host directory whose `.pi` replaces `~/.pi`: mounted as the persistent `/hull-home` in writable mode, or read-only below an ephemeral home with `HULL_QUARTZ_READONLY_STATE`. It SHALL be checked lexically (absolute, no colon, CR or LF) before engine queries, then created privately and validated before image operations. Every child the launcher uses below it, and the CA mount parent, SHALL be resolved before creation, stay inside it and meet the applicable POSIX privacy or verified Windows NTFS sandbox root checks. It SHALL NOT overlap the workspace or be combined with a nonempty `HULL_QUARTZ_CONFIG_DIR`. An empty value selects shared state.

#### Scenario: Isolated writable state

- **WHEN** `HULL_QUARTZ_STATE_DIR` names a missing absolute directory
- **THEN** it is created with its `.pi` private and mounted at `/hull-home`, and `~/.pi` is not mounted
- **AND** `/hull-home/.npm` and `/hull-home/.cache` are mounted from the project's guest cache for that state scope, never from the state directory

#### Scenario: Invalid isolated state

- **WHEN** the value is relative, the directory is foreign-owned or fails its applicable privacy checks, or it overlaps the workspace
- **THEN** the wrapper exits with status 1 before any image operation and changes nothing, naming the variable for a relative or overlapping value and the directory for an ownership or permission refusal
- **AND** a relative or overlapping value fails before any engine query

#### Scenario: Escaping or shared child

- **WHEN** `.pi` in the isolated home is a symlink leaving it, or fails its applicable privacy checks
- **THEN** the wrapper exits with status 1 naming the path before any image operation

#### Scenario: Engine query fails

- **WHEN** a missing isolated state directory is selected and the engine query fails
- **THEN** the wrapper exits without creating the directory

#### Scenario: Desktop setup selects isolated state

- **WHEN** desktop guided setup selects its default isolated home
- **THEN** it uses the host sandbox root's `hull-quartz/state` and keeps the Pi subdirectory within that home

### Requirement: Engine default secrets mount is masked

Every Pi and shell container SHALL be created with an empty read-only tmpfs at `/run/secrets`, in every network mode and with or without a session container engine. An engine default mount there, such as RHEL subscription secrets from `mounts.conf`, SHALL then be neither visible nor writable. No host configuration change SHALL be required.

#### Scenario: Host with a default secrets mount

- **WHEN** the engine's `mounts.conf` maps `/usr/share/rhel/secrets` to `/run/secrets`
- **THEN** the session has exactly one mount at `/run/secrets`, an empty tmpfs mounted read-only
- **AND** no host subscription file is readable inside the session

#### Scenario: Host without a default secrets mount

- **WHEN** the engine adds no mount at `/run/secrets`
- **THEN** the session still has the empty read-only tmpfs there and behaves as before

### Requirement: Engine-provided device mounts allow pseudo-terminals

Every Pi and shell container SHALL keep automatic read-only tmpfs provisioning enabled and SHALL NOT mount its own `/dev` or `devpts`, so that the engine provides `/dev` and a `devpts` that allows pseudo-terminals. It SHALL mask `/dev/shm` with an empty read-only tmpfs. Automatic provisioning SHALL add no writable path beyond the explicit temporary mounts and the engine's `/dev`. When a session joins its container engine's network namespace, Podman's read-only bind-mount of host `/sys` SHALL be documented without weakening the network namespace boundary.

#### Scenario: Terminal attaches on an engine that mounts /dev read-only

- **WHEN** an interactive session starts with a terminal on Podman 5 with crun 1.27
- **THEN** the terminal attaches and Pi starts without any host configuration change
- **AND** `/dev/pts` is present and `/dev/shm` is read-only and empty

#### Scenario: Pseudo-terminals are available to tools

- **WHEN** a process inside the session opens a pseudo-terminal, as an interactive tool run by Pi or in the shell does
- **THEN** the allocation succeeds through `/dev/ptmx` and returns a terminal under `/dev/pts`

#### Scenario: Device masks stay empty and read-only

- **WHEN** a process inside the session lists or writes `/dev/shm` or `/run/secrets`
- **THEN** both are empty and the write fails

#### Scenario: Temporary mounts keep their Pi policy

- **WHEN** a session starts
- **THEN** `/tmp`, `/var/tmp` and `/run` keep their `noexec` 128, 64 and 32 MiB policy, and the guest-scratch home keeps its `noexec` policy
- **AND** no writable `/var/log` tmpfs or writable `/dev/shm` is introduced by automatic provisioning

### Requirement: Only the systemd cgroup manager delegates controllers

A reported cgroup v2 controller SHALL count as delegated only when the verified rootless engine also reports the `systemd` cgroup manager. With `cgroupfs` or any other manager, no controller SHALL count as delegated, whatever the engine reports. An unverifiable cgroup manager response SHALL stop startup before image operations.

#### Scenario: cgroupfs engine reporting every controller

- **WHEN** a session starts on a rootless engine with the `cgroupfs` manager that reports `cpu`, `memory` and `pids`
- **THEN** the container is created without memory, CPU or cgroup process limits
- **AND** the session prints notices that the memory and CPU budgets are not enforced, naming the `cgroupfs` cgroup manager
- **AND** the process budget follows the process rlimit fallback

#### Scenario: systemd engine

- **WHEN** a session starts on a rootless engine with the `systemd` manager that reports `cpu`, `memory` and `pids`
- **THEN** the memory, CPU and cgroup process limits are applied as before

#### Scenario: Unverifiable cgroup manager

- **WHEN** the engine's cgroup manager response is empty, malformed or has more than one record
- **THEN** the wrapper exits non-zero before image operations or container creation

### Requirement: Process budget falls back to the process rlimit

When the verified engine does not delegate the `pids` controller and the engine host counts the process rlimit per container, the agent container's first process SHALL set its soft and hard process rlimit to the selected process budget before the container's program runs. The engine SHALL apply no process rlimit for the budget: one applied at creation counts every container of the user. Otherwise the process budget SHALL stay unenforced. Memory and CPU SHALL have no fallback.

#### Scenario: Process controller missing on a per-container host

- **WHEN** a session starts with the default budgets on an engine delegating `cpu` and `memory` but not `pids`, on a host that counts the process rlimit per container
- **THEN** the container's first process sets a soft and hard process rlimit of 1024 before the application, or the guard in restricted modes, runs
- **AND** the container is created without a cgroup process limit and without a process rlimit requested from the engine
- **AND** the memory and CPU limits are applied as before

#### Scenario: Process controller delegated

- **WHEN** the engine delegates the `pids` controller
- **THEN** the process budget is enforced only by the cgroup process limit
- **AND** the wrapper sets no process rlimit

#### Scenario: Per-container counting not established

- **WHEN** the engine does not delegate `pids` and the host is not known to count the process rlimit per container
- **THEN** the wrapper requests neither a cgroup process limit nor a process rlimit for the container
- **AND** the session continues with a notice that names the unenforced process budget and why the fallback was not applied

#### Scenario: Memory controller missing

- **WHEN** the engine does not delegate the `memory` controller
- **THEN** the memory budget stays unenforced and no substitute memory limit is set

#### Scenario: The session cannot raise its process rlimit

- **WHEN** a process in a session on the fallback tries to raise its soft or hard process rlimit above the selected budget
- **THEN** the attempt fails, because the session has no capabilities and no-new-privileges is set

#### Scenario: Concurrent sessions have independent limits

- **WHEN** two sessions on the fallback run at the same time and the first holds processes up to its limit
- **THEN** the second session can still create processes up to its own limit

#### Scenario: Other containers do not consume the session's budget

- **WHEN** other containers of the same user, such as proxies, engines or their nested containers, together hold more processes than the session's budget
- **THEN** the session starts, and can create processes up to its own budget

#### Scenario: The limit cannot be set

- **WHEN** the container's first process cannot set the process rlimit to the selected budget
- **THEN** the container stops before the application or the guard runs, and the launch exits non-zero

### Requirement: Process rlimit fallback is verified

When the process budget uses the rlimit fallback, each launch SHALL require the created agent container to start with the step that sets the selected budget, and to carry no process rlimit requested by the wrapper. Setup smoke and restricted qualification SHALL measure the effective limit inside the agent container. A mismatch SHALL stop startup or setup with an actionable diagnostic, without a retry using weaker limits.

#### Scenario: Engine drops the process rlimit

- **WHEN** the created container does not start with the step that sets the selected budget, for example because the engine dropped or replaced its entry command, or the step sets another value, or the container carries a process rlimit requested by the wrapper
- **THEN** the wrapper removes only its own container and exits non-zero before the application starts
- **AND** the diagnostic names the process rlimit fallback

#### Scenario: Effective rlimit is measured

- **WHEN** setup smoke or the restricted qualification probe runs inside an agent container on the fallback
- **THEN** it reads the effective soft and hard process rlimit and requires both to equal the selected budget
- **AND** it requires the cgroup process interface to be absent or unlimited

### Requirement: Sessions receive no Podman socket

No Pi or shell session container SHALL receive a host Podman socket mount or private `/var/lib/containers` / `/run/containers` delegation mounts in any network mode. When no session container engine is started, both `CONTAINER_HOST` and `DOCKER_HOST` SHALL be absent from the session environment.

#### Scenario: Unrestricted session without library images

- **WHEN** an unrestricted session starts with no image toolchains in the library
- **THEN** `/run/podman/podman.sock` is absent and neither `CONTAINER_HOST` nor `DOCKER_HOST` is set

### Requirement: Launch inputs on SELinux hosts

On an enforcing SELinux engine the wrapper SHALL check the labels of mounted wrapper-owned directories before creating a session and fail closed without relabeling when one lacks a container label. It SHALL preserve operator workspace labels, use verified private read-only copies of release files, apply `:Z` to agent-exclusive guest scratch binds (`/hull-home`, `/hull-scratch`, `scratch_dirs`), and give new session, project cache and trusted mirror cache directories `container_file_t:s0`.

#### Scenario: Guard from a release that containers cannot map

- **WHEN** SELinux is enforcing and the release lives where confined containers cannot map or read its files
- **THEN** the session runs a staged copy of the guard whose digest matches the verified guard, with staged copies of the resolver configuration and, in mirror and provider modes, of the relay modules
- **AND** the release files keep their labels and the copies are removed with the session

#### Scenario: Existing directory without a container label

- **WHEN** SELinux is enabled and an existing state directory, toolchain library, toolchain state directory, project cache directory, or trusted mirror cache directory (`~/.cache/hull/mirror`) that the launch mounts has neither the shared container label nor a fixed filesystem context
- **THEN** the launch stops before creating the container, names the directory and directs the operator to rerun setup or to label that directory
- **AND** the launch does not relabel the directory

#### Scenario: Directory created by the launch

- **WHEN** SELinux is enabled and the launch creates a new state directory, toolchain library, project cache directory, or trusted mirror cache directory
- **THEN** it gives that new empty directory the shared container label (`container_file_t:s0`) before mounting it

#### Scenario: Per-session scratch directories receive private container isolation on SELinux

- **WHEN** SELinux is enforcing and a session starts with guest scratch `/hull-home` and `/hull-scratch`
- **THEN** those agent-exclusive scratch bind mounts receive private per-container SELinux MCS labels (`:Z`) while the shared proxy/agent egress session directory and trusted mirror cache keep the shared `container_file_t:s0` label

#### Scenario: Session directory on an SELinux engine

- **WHEN** SELinux is enforcing and a launch creates its private session directory, in the egress runtime directory or the scratch directory
- **THEN** the new empty directory gets the shared container label before any session file is created in it
- **AND** the egress proxy can read its configuration and write its transport and logs, and the agent and the session container engine can read the session files mounted into them
- **AND** a failure to label it stops the launch before any container is created

#### Scenario: Host CA bundle on an SELinux engine

- **WHEN** SELinux is enforcing and a launch runs with host CA trust enabled for a custom bundle file in the operator's home directory
- **THEN** the launch writes a private `0400` copy of the bundle into the labeled session directory and mounts that copy read-only into the agent container (and into the session container engine when active)
- **AND** confined containers read the staged bundle without relabeling the operator's original file, and the staged copy is removed at shutdown

#### Scenario: Image build with host CA bundle on an SELinux engine

- **WHEN** SELinux is enforcing and `--hull-build`, an on-demand build, or setup's guard-toolchain build runs with host CA trust enabled
- **THEN** the build creates a private temporary stage directory, gives the empty directory the shared container label before writing the `0400` bundle copy, passes the staged copy as `id=build-ca`, and removes the stage directory afterwards
- **AND** a failure to label the stage directory stops the build before invoking `podman build` and removes the stage directory

#### Scenario: Engine without SELinux

- **WHEN** the verified engine reports SELinux disabled
- **THEN** no label check or labeling takes place, and launches still mount staged release copies and staged host CA copies

#### Scenario: Operator workspace

- **WHEN** the operator's workspace has a label that confined containers cannot use
- **THEN** the launch neither labels nor checks it, and the engine reports any denial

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

### Requirement: Ephemeral home disables image copy-up

When a session mounts an ephemeral `/hull-home` in shared-state or read-only-state mode, the mount SHALL bind a freshly created empty per-session guest scratch directory so the ephemeral home starts completely empty, inherits no image-layer files, caches, or root-owned directories, and never triggers image copy-up below nested state mounts.

#### Scenario: Ephemeral home does not copy image-layer files

- **WHEN** a session starts in shared-state or read-only-state mode with a guest-scratch ephemeral `/hull-home` and a nested mount below `$AGENT_HOME` (such as `$AGENT_HOME/.config/<dir>`)
- **THEN** `/hull-home` starts completely empty with no image-layer files or root-owned caches
- **AND** intermediate mount-point directories created inside that scratch directory are owned by the mapped caller and removed when the session ends

### Requirement: Host Git configuration is never mounted

The wrapper SHALL NOT mount the caller's `~/.gitconfig` or any other host Git configuration file. `HULL_QUARTZ_GITCONFIG` SHALL have no effect and produce no notice, whatever its value and whether or not `~/.gitconfig` exists. A repository's Git identity SHALL come from its own `.git/config` in the workspace.

#### Scenario: Former opt-in with an existing gitconfig

- **WHEN** `~/.gitconfig` exists and `HULL_QUARTZ_GITCONFIG=1` is set
- **THEN** the generated engine arguments contain no mount of `~/.gitconfig`, stderr names no gitconfig, and `/hull-home/.gitconfig` does not exist in the session

#### Scenario: Former opt-in without a file

- **WHEN** `HULL_QUARTZ_GITCONFIG=1` is set and `~/.gitconfig` is missing or not a regular file
- **THEN** the launch proceeds as without the variable
