# Spec Delta

## ADDED Requirements

### Requirement: Guest storage in the shared core

The core SHALL keep project cache keying (including linked Git worktrees, without running `git`), guest scratch setup, mount depth sorting and crash reconciliation in Bash and GNU coreutils. Every session SHALL export `HULL_CACHE_DIR=/hull-cache` and `HULL_SCRATCH_DIR=/hull-scratch`, and `--hull-help` SHALL list `HULL_QUARTZ_AGENTS_DIR` among the common variables.

#### Scenario: Project cache and scratch without host Python

- **WHEN** an unrestricted session with `HULL_QUARTZ_TOOLCHAINS=0` launches in a linked Git worktree on a host without Python 3
- **THEN** `launcher/core.sh` resolves the verified main repository path, computes the SHA-256 project cache key, reconciles orphaned scratch directories, and mounts `/hull-cache` and `/hull-scratch` using only Bash and GNU coreutils

#### Scenario: Common storage variables and global skills opt-in

- **WHEN** a Pi session starts or `--hull-help` runs
- **THEN** the session exports `HULL_CACHE_DIR=/hull-cache` and `HULL_SCRATCH_DIR=/hull-scratch`
- **AND** `--hull-help` lists `HULL_QUARTZ_AGENTS_DIR` in the common variables section

## MODIFIED Requirements

### Requirement: Bounded agent hooks

The core SHALL call agent code only through the documented hooks `agent_validate`, `agent_approval_bypass`, `agent_command_args`, `agent_environment`, `agent_mounts` and `agent_build_args`, each at its documented point. A missing hook SHALL fall back to the core default. The core SHALL refuse a hook output outside its contract and SHALL stop with the hook's name when a hook fails. No hook SHALL run during shutdown or help.

#### Scenario: Agent part without hooks

- **WHEN** `agent/launcher.sh` defines none of the hooks
- **THEN** the session runs with the core's default behavior

#### Scenario: Hooks never see session identity

- **WHEN** the fixture agent part records the variables visible to each hook
- **THEN** none contains the session token or the container ID

#### Scenario: Hook output outside its contract

- **WHEN** a hook returns a writable bind, a mount over `/tmp`, `/run`, `/var/tmp`, `/hull-cache`, `/hull-scratch`, `/hull-home/.agents`, a profile `cache_dirs` or `scratch_dirs` destination, the workspace, the home or another mount, a malformed tmpfs size, or a variable name the core sets (including `HULL_CACHE_DIR` and `HULL_SCRATCH_DIR`)
- **THEN** the core refuses to start the session and names the hook

#### Scenario: Leftover help hook

- **WHEN** a wrapper's `agent/launcher.sh` still defines `agent_help`
- **THEN** the alignment check fails and names `agent/help.txt` as the place for its text
- **AND** the core never calls the function

### Requirement: Pi agent launcher part

`agent/launcher.sh` SHALL hold Pi's profile data for the core, consistent with `agent/profile.json` and `agent/policies/default.json`, declaring the single `pi` policy profile. Pi's hooks SHALL be `agent_validate` (the provider name), `agent_environment`, `agent_build_args` and `agent_approval_bypass`. Pi SHALL define no `agent_mounts` and declare no shared, guest cache or guest scratch directory. Every other hook SHALL use the core default.

#### Scenario: Profile and launcher part disagree

- **WHEN** `agent/launcher.sh` and `agent/profile.json` or the default policy declare different values for the same property
- **THEN** the shared alignment test fails naming the property

#### Scenario: Credential entries

- **WHEN** the alignment test reads `AGENT_CREDENTIALS`
- **THEN** it lists `pi=` (no single fixed credential variable, so no provider API key is reserved by another profile)

#### Scenario: Help documents the agent variables

- **WHEN** `--hull-help` runs without Podman or `.version`
- **THEN** after the common variables it lists `HULL_QUARTZ_YOLO`, `HULL_QUARTZ_PROVIDER` with its accepted values, authentication via `/login` or `HULL_QUARTZ_ENV_VARS`, a pointer to `docs/providers.md`, and Pi's restricted optional-traffic variables, and states that the container is the only boundary around Pi's tools
- **AND** `HULL_QUARTZ_AGENTS_DIR` appears once, among the common variables, and neither `HULL_QUARTZ_GITCONFIG` nor `HULL_QUARTZ_NPM_CACHE_SIZE` appears

#### Scenario: Storage directories match the profile

- **WHEN** the alignment test reads `AGENT_SHARED_DIRS`, `AGENT_CACHE_DIRS` and `AGENT_SCRATCH_DIRS`
- **THEN** all three are empty, matching a profile with empty `native.shared_dirs` and without `native.cache_dirs` or `native.scratch_dirs`

## REMOVED Requirements

### Requirement: Pi npm cache from the agent part

**Reason**: The bounded npm cache `tmpfs` from `agent_mounts` kept RAM-backed data and collided with the core's isolated-mode `/hull-home/.npm` guest cache overlay.

**Migration**: The npm cache lives in the guest-scratch home, or on the project's guest cache with `HULL_QUARTZ_STATE_DIR`; `HULL_QUARTZ_NPM_CACHE_SIZE` has no effect.
