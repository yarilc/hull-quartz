# Spec Delta

## MODIFIED Requirements

### Requirement: Private writable persistent state

Before image operations the wrapper SHALL validate the physical `.pi` and `.agents` sources, from native host defaults, the verified desktop sandbox root, or the isolated state directory, as directories owned by the caller, readable/writable/traversable, with no group/other permissions except inside the verified Windows NTFS sandbox root on confirmed `drvfs` or `9p`, where host ACL validation applies. Missing writable state SHALL be created with a scoped umask 077. Invalid existing state SHALL cause failure without chmod, chown, replacement, or credential import.

#### Scenario: Missing or acceptable writable state

- **WHEN** state directories are missing or already satisfy ownership, privacy, and access checks
- **THEN** missing directories are created privately and the validated physical paths are mounted at `/hull-home/.pi` and `/hull-home/.agents`.

#### Scenario: Existing insecure or unusable state

- **WHEN** either source is a file, dangling symlink, wrong-owner directory, inaccessible directory, or fails the applicable POSIX privacy or verified Windows host-path checks
- **THEN** startup fails before image operations with repair guidance and leaves existing content and permissions untouched.

#### Scenario: Configuration directory override
- **WHEN** `HULL_QUARTZ_CONFIG_DIR` names a private absolute directory
- **THEN** it replaces `~/.pi` and is mounted at `/hull-home/.pi`; a relative value fails before engine queries
- **AND** every session has `HULL_QUARTZ_CONFIG_DIR=/hull-home/.pi`, and the host value is never forwarded

#### Scenario: Desktop shared state
- **WHEN** a managed desktop session uses shared state without a config override
- **THEN** the launcher mounts the verified host sandbox root's `hull-quartz/config` and `shared/.agents` at `/hull-home/.pi` and `/hull-home/.agents` respectively
- **AND** the paths are validated before the launch

### Requirement: Read-only persistent state remains available
With `HULL_QUARTZ_READONLY_STATE` enabled (a boolean: `1`, `true` or `yes`, any case), the configuration directory and `.agents`, from shared state or from the isolated home, SHALL be mounted read-only below the ephemeral home after physical-path, directory, read, and traverse checks. This mode SHALL neither create missing state nor require write permission or silently copy credentials. The isolated home itself SHALL NOT be mounted, and the read-only directories SHALL NOT be writable inputs of restricted preparation.

#### Scenario: Readable state without write access
- **WHEN** read-only state is enabled and both state sources are readable and traversable
- **THEN** startup accepts them without writable-state ownership/privacy requirements and session writes to either mount fail

#### Scenario: Missing read-only state
- **WHEN** read-only state is enabled but either source is absent or unreadable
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

Read-only sessions SHALL explicitly provide `/tmp`, `/var/tmp`, `/run`, the container home and a separate npm cache with finite capacities, `noexec`, nosuid/nodev, and mapped-user access. Automatic read-only tmpfs provisioning SHALL add no writable path beyond these explicit temporary and device mounts. Temporary contents SHALL disappear after the session.

#### Scenario: Declared temporary mount policy
- **WHEN** a default session starts
- **THEN** `/tmp` and `/var/tmp` each provide 512 MiB with rw,noexec,nosuid,nodev,mode=1777, and `/run` provides 32 MiB noexec,nosuid,nodev and is not writable by the session user
- **AND** `/hull-home` provides a 512 MiB noexec,nosuid,nodev home, and `/hull-home/.npm` provides rw,noexec,nosuid,nodev with caller access and a default 256 MiB capacity configurable by `HULL_QUARTZ_NPM_CACHE_SIZE`

#### Scenario: Writable scope and lifetime
- **WHEN** the mapped user writes in every writable temporary location, attempts a root-filesystem write, and starts a second session
- **THEN** temporary writes succeed within capacity, the root write fails, and previous temporary data is absent while writable persistent state remains

### Requirement: Host Git configuration requires exact opt-in
The wrapper SHALL mount the caller's `~/.gitconfig` read-only at `/hull-home/.gitconfig` only when `HULL_QUARTZ_GITCONFIG` is exactly `1`, using the physical file as source. Any other value SHALL leave it unmounted without a notice. An opt-in without a regular `~/.gitconfig` file, or with a physical path containing a colon, CR or LF, SHALL stop with status 1 naming the variable and the path, before any engine query or state creation. No other host Git configuration file SHALL be mounted.

#### Scenario: Default launch with an existing gitconfig
- **WHEN** `~/.gitconfig` exists and `HULL_QUARTZ_GITCONFIG` is not set
- **THEN** the generated engine arguments contain no mount of `~/.gitconfig` and stderr names no gitconfig

#### Scenario: Exact opt-in
- **WHEN** `HULL_QUARTZ_GITCONFIG=1` is set and `~/.gitconfig` is a regular file or a symlink to one
- **THEN** its physical file is mounted read-only at `/hull-home/.gitconfig`, `git config --global` reads it, and a write attempt inside the session fails

#### Scenario: Non-exact opt-in
- **WHEN** `HULL_QUARTZ_GITCONFIG` is `true`, `yes`, empty or any value other than `1`
- **THEN** `~/.gitconfig` is not mounted

#### Scenario: Opt-in without a file
- **WHEN** `HULL_QUARTZ_GITCONFIG=1` is set and `~/.gitconfig` is missing or not a regular file
- **THEN** the wrapper exits with status 1 naming the variable and path, with no engine query or state creation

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
Sessions SHALL use `HOME=/hull-home`. In shared-state mode and with read-only state it SHALL be an ephemeral 512 MiB `noexec` tmpfs; with writable isolated state it SHALL be the isolated home. The persistent state, npm cache and opted-in gitconfig SHALL be mounted at fixed paths beneath it. The workspace SHALL keep its host absolute path. In shared-state mode, files written elsewhere below `/hull-home` SHALL NOT survive the session.

#### Scenario: Default layout
- **WHEN** a default session starts
- **THEN** `HOME` is `/hull-home`, and `~/.pi`, `~/.agents` and the npm cache tmpfs are at `/hull-home/.pi`, `/hull-home/.agents` and `/hull-home/.npm`
- **AND** Pi, npm extension installation and Git work as before, and host state is unchanged apart from Pi's own writes

### Requirement: Isolated persistent state option
`HULL_QUARTZ_STATE_DIR` SHALL select a private host directory whose `.pi` and `.agents` replace `~/.pi` and `~/.agents`: mounted as the persistent `/hull-home` in writable mode, or read-only below an ephemeral home with `HULL_QUARTZ_READONLY_STATE`. It SHALL be checked lexically (absolute, no colon, CR or LF) before engine queries, then created privately and validated before image operations. Every child the launcher uses below it, and the CA mount parent, SHALL be resolved before creation, stay inside it and meet the applicable POSIX privacy or verified Windows NTFS sandbox root checks. It SHALL NOT overlap the workspace or be combined with a nonempty `HULL_QUARTZ_CONFIG_DIR`. An empty value selects shared state.

#### Scenario: Isolated writable state
- **WHEN** `HULL_QUARTZ_STATE_DIR` names a missing absolute directory
- **THEN** it is created with its `.pi` and `.agents` private, mounted at `/hull-home`, and `~/.pi` and `~/.agents` are not mounted

#### Scenario: Invalid isolated state
- **WHEN** the value is relative, the directory is foreign-owned or fails its applicable privacy checks, or it overlaps the workspace
- **THEN** the wrapper exits with status 1 before any image operation and changes nothing, naming the variable for a relative or overlapping value and the directory for an ownership or permission refusal
- **AND** a relative or overlapping value fails before any engine query

#### Scenario: Escaping or shared child
- **WHEN** `.pi` or `.agents` in the isolated home is a symlink leaving it, or fails its applicable privacy checks
- **THEN** the wrapper exits with status 1 naming the path before any image operation

#### Scenario: Engine query fails
- **WHEN** a missing isolated state directory is selected and the engine query fails
- **THEN** the wrapper exits without creating the directory

#### Scenario: Desktop setup selects isolated state
- **WHEN** desktop guided setup selects its default isolated home
- **THEN** it uses the host sandbox root's `hull-quartz/state` and keeps the Pi and agent subdirectories within that home

### Requirement: Launch inputs on SELinux hosts
On an enforcing SELinux engine the wrapper SHALL verify labels on workspace and writable state inputs before creating a session. It SHALL preserve operator workspace labels and use verified private read-only mounts or wrapper-owned labeled paths as appropriate.

#### Scenario: Guard from a release that containers cannot map
- **WHEN** SELinux is enforcing and the release lives where confined containers cannot map or read its files
- **THEN** the session runs a staged copy of the guard whose digest matches the verified guard, with staged copies of the resolver configuration and, in mirror and provider modes, of the relay modules
- **AND** the release files keep their labels and the copies are removed with the session

#### Scenario: Existing directory without a container label
- **WHEN** SELinux is enabled and an existing state directory or toolchain library that the launch mounts has neither the shared container label nor a fixed filesystem context
- **THEN** the launch stops before creating the container, names the directory and directs the operator to rerun setup or to label that directory
- **AND** the launch does not relabel the directory

#### Scenario: Directory created by the launch
- **WHEN** SELinux is enabled and the launch creates a new state directory or toolchain library
- **THEN** it gives that new empty directory the shared container label before mounting it

#### Scenario: Session directory on an SELinux engine
- **WHEN** SELinux is enforcing and a launch creates its private session directory, in the egress runtime directory or the temporary directory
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
