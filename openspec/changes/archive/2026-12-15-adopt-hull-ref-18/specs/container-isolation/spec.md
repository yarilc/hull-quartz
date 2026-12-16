# Spec Delta

## ADDED Requirements

### Requirement: Host Git configuration is never mounted

The wrapper SHALL NOT mount the caller's `~/.gitconfig` or any other host Git configuration file. `HULL_QUARTZ_GITCONFIG` SHALL have no effect and produce no notice, whatever its value and whether or not `~/.gitconfig` exists. A repository's Git identity SHALL come from its own `.git/config` in the workspace.

#### Scenario: Former opt-in with an existing gitconfig

- **WHEN** `~/.gitconfig` exists and `HULL_QUARTZ_GITCONFIG=1` is set
- **THEN** the generated engine arguments contain no mount of `~/.gitconfig`, stderr names no gitconfig, and `/hull-home/.gitconfig` does not exist in the session

#### Scenario: Former opt-in without a file

- **WHEN** `HULL_QUARTZ_GITCONFIG=1` is set and `~/.gitconfig` is missing or not a regular file
- **THEN** the launch proceeds as without the variable

## MODIFIED Requirements

### Requirement: Ephemeral home disables image copy-up

When a session mounts an ephemeral `/hull-home` in shared-state or read-only-state mode, the mount SHALL bind a freshly created empty per-session guest scratch directory so the ephemeral home starts completely empty, inherits no image-layer files, caches, or root-owned directories, and never triggers image copy-up below nested state mounts.

#### Scenario: Ephemeral home does not copy image-layer files

- **WHEN** a session starts in shared-state or read-only-state mode with a guest-scratch ephemeral `/hull-home` and a nested mount below `$AGENT_HOME` (such as `$AGENT_HOME/.config/<dir>`)
- **THEN** `/hull-home` starts completely empty with no image-layer files or root-owned caches
- **AND** intermediate mount-point directories created inside that scratch directory are owned by the mapped caller and removed when the session ends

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

### Requirement: Exposure controls are documented

Wrapper help, the README, and `docs/providers.md` SHALL document `HULL_QUARTZ_PROVIDER`, `HULL_QUARTZ_ENV_VARS`, and all 38 supported fixed-host Pi providers (35 enabled hosts). The documentation SHALL state how desktop launchers forward provider variables via `native.forwarded_env` and `HULL_QUARTZ_ENV_VARS`. Wrapper help and the README SHALL document the read-only global skills opt-in `HULL_QUARTZ_AGENTS_DIR`. Help SHALL remain free of engine queries and state creation.

#### Scenario: Operator reads wrapper help

- **WHEN** the operator runs `--hull-help`
- **THEN** the output names `HULL_QUARTZ_PROVIDER` with its accepted values, `HULL_QUARTZ_ENV_VARS`, `HULL_QUARTZ_AGENTS_DIR`, and `docs/providers.md`, and names neither `HULL_QUARTZ_GITCONFIG` nor `HULL_QUARTZ_NPM_CACHE_SIZE`
- **AND** no engine query or state creation occurs

#### Scenario: Operator reads the provider catalog

- **WHEN** the operator opens `docs/providers.md`
- **THEN** it lists every provider included in the `pi` profile with its enabled HTTPS:443 host and credential variable(s), and documents why excluded providers (dynamic-host cloud, OAuth/subscription, local servers) are outside the base profile

## REMOVED Requirements

### Requirement: Host Git configuration requires exact opt-in

**Reason**: Mounting the host `~/.gitconfig` exposed credential helpers, tokens and include paths to the agent; the four-class storage migration removes the opt-in.

**Migration**: Replaced by "Host Git configuration is never mounted". Keep a repository's Git identity in its `.git/config`; `HULL_QUARTZ_GITCONFIG` has no effect.
