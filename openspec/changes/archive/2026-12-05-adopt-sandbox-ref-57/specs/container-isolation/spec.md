# Spec Delta

## ADDED Requirements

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
- **WHEN** SELinux is enforcing and `--container-build`, an on-demand build, or setup's guard-toolchain build runs with host CA trust enabled
- **THEN** the build creates a private temporary stage directory, gives the empty directory the shared container label before writing the `0400` bundle copy, passes the staged copy as `id=build-ca`, and removes the stage directory afterwards
- **AND** a failure to label the stage directory stops the build before invoking `podman build` and removes the stage directory

#### Scenario: Engine without SELinux
- **WHEN** the verified engine reports SELinux disabled
- **THEN** no label check or labeling takes place, and launches still mount staged release copies and staged host CA copies

#### Scenario: Operator workspace
- **WHEN** the operator's workspace has a label that confined containers cannot use
- **THEN** the launch neither labels nor checks it, and the engine reports any denial

## MODIFIED Requirements

### Requirement: Private writable persistent state

Before image operations the wrapper SHALL validate the physical `.pi` and `.agents` sources, from native host defaults, the verified desktop sandbox root, or the isolated state directory, as directories owned by the caller, readable/writable/traversable, with no group/other permissions except inside the verified Windows NTFS sandbox root on confirmed `drvfs` or `9p`, where host ACL validation applies. Missing writable state SHALL be created with a scoped umask 077. Invalid existing state SHALL cause failure without chmod, chown, replacement, or credential import.

#### Scenario: Missing or acceptable writable state

- **WHEN** state directories are missing or already satisfy ownership, privacy, and access checks
- **THEN** missing directories are created privately and the validated physical paths are mounted at `/pi-home/.pi` and `/pi-home/.agents`.

#### Scenario: Existing insecure or unusable state

- **WHEN** either source is a file, dangling symlink, wrong-owner directory, inaccessible directory, or fails the applicable POSIX privacy or verified Windows host-path checks
- **THEN** startup fails before image operations with repair guidance and leaves existing content and permissions untouched.

#### Scenario: Configuration directory override
- **WHEN** `PI_CONTAINER_CONFIG_DIR` names a private absolute directory
- **THEN** it replaces `~/.pi` and is mounted at `/pi-home/.pi`; a relative value fails before engine queries
- **AND** every session has `PI_CONTAINER_CONFIG_DIR=/pi-home/.pi`, and the host value is never forwarded

#### Scenario: Desktop shared state
- **WHEN** a managed desktop session uses shared state without a config override
- **THEN** the launcher mounts the verified host sandbox root's `pi-container/config` and `shared/.agents` at `/pi-home/.pi` and `/pi-home/.agents` respectively
- **AND** the paths are validated before the launch

### Requirement: Isolated persistent state option
`PI_CONTAINER_STATE_DIR` SHALL select a private host directory whose `.pi` and `.agents` replace `~/.pi` and `~/.agents`: mounted as the persistent `/pi-home` in writable mode, or read-only below an ephemeral home with `PI_CONTAINER_READONLY_STATE`. It SHALL be checked lexically (absolute, no colon, CR or LF) before engine queries, then created privately and validated before image operations. Every child the launcher uses below it, and the CA mount parent, SHALL be resolved before creation, stay inside it and meet the applicable POSIX privacy or verified Windows NTFS sandbox root checks. It SHALL NOT overlap the workspace or be combined with a nonempty `PI_CONTAINER_CONFIG_DIR`. An empty value selects shared state.

#### Scenario: Isolated writable state
- **WHEN** `PI_CONTAINER_STATE_DIR` names a missing absolute directory
- **THEN** it is created with its `.pi` and `.agents` private, mounted at `/pi-home`, and `~/.pi` and `~/.agents` are not mounted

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
- **THEN** it uses the host sandbox root's `pi-container/state` and keeps the Pi and agent subdirectories within that home
