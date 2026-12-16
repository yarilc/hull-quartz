# shared-launcher Specification

## Purpose

Defines how Pi's launcher is built from the shared Bash core of the `hull-core` reference and Pi's own agent part, so launcher behavior is specified, fixed and tested once for all wrappers.

## Requirements

### Requirement: Launcher runs on the shared core
`hull-quartz.sh` SHALL be the thin entry script of the reference. It SHALL be identical to the reference's `hull-core.sh` after the wrapper name is replaced, and SHALL only source `launcher/core.sh` with `agent/launcher.sh` and its arguments. `launcher/core.sh` SHALL be a byte-identical copy from the adopted reference tag, recorded in the reference-copy manifest. Pi SHALL NOT keep launcher logic outside the core and its agent part.

#### Scenario: Core edited in this wrapper
- **WHEN** `launcher/core.sh` differs from the adopted reference tag
- **THEN** the reference-copy test fails naming the file

#### Scenario: Entry script compared with the reference
- **WHEN** `hull-quartz.sh` is compared with the reference entry script after replacing the wrapper name
- **THEN** they are identical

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

### Requirement: Pi session settings from the agent part

The agent part SHALL make every build receive `PI_VERSION` from the first line of the installed `.version`; a launch SHALL stop before any image operation when `.version` is missing or empty. Offline, mirror and provider sessions SHALL receive `PI_OFFLINE=1`, `PI_SKIP_VERSION_CHECK=1` and `PI_TELEMETRY=0` after toolchain and forwarded variables.

#### Scenario: Version from the installation

- **WHEN** a launch builds the image and `.version` holds `0.80.8`
- **THEN** the build receives `--build-arg PI_VERSION=0.80.8`, and `.version` is one of the hashed build inputs

#### Scenario: Restricted settings win

- **WHEN** a toolchain sets `PI_TELEMETRY=1` or `HULL_QUARTZ_ENV_VARS` lists `PI_OFFLINE` in an offline, mirror or provider session
- **THEN** the session has `PI_TELEMETRY=0`, `PI_OFFLINE=1` and `PI_SKIP_VERSION_CHECK=1`
- **AND** the forwarding list skips `PI_OFFLINE` with a notice

### Requirement: Pi launcher tests cover only Pi's part

Pi's launcher behavior (including leftover delegation refusal, session container engine wiring, and budgets) SHALL be tested by the shared `tests/test_launcher.py` and `tests/fake_podman.py`, copied unchanged from `hull-ref-37`. `tests/test_wrapper.py` SHALL test only Pi's hooks, agent data, credential rules per policy profile, and shipped policy inventories. A Pi launcher case that the shared tests do not cover SHALL be added to the reference first, not kept as a wrapper copy.

#### Scenario: Wrapper runtime tests

- **WHEN** `bash tests/run-runtime.sh --wrapper` runs
- **THEN** it runs both `tests/test_launcher.py` and `tests/test_wrapper.py` against this checkout

#### Scenario: Disposable acceptance image

- **WHEN** `test.sh` prepares its disposable image
- **THEN** it builds it through `hull-quartz.sh --hull-build`, so the image carries the core's `build-inputs-hash`

### Requirement: Launcher files pass ShellCheck

`launcher/core.sh`, `launcher/windows/bootstrap.sh`, the launcher fixtures and every `agent/launcher.sh` SHALL each pass ShellCheck alone, at warning level. Each SHALL declare its shell with a `shell=bash` directive. A suppressed finding SHALL concern only data and state the core shares with the agent part, or an indirectly assigned variable, and SHALL carry a comment naming the reason. The reference SHALL provide a check with a pinned ShellCheck version that runs on any checkout.

#### Scenario: Shared files checked alone

- **WHEN** the reference check runs on a reference or wrapper checkout at warning level
- **THEN** it reports no finding for `launcher/core.sh`, `launcher/windows/bootstrap.sh`, `tests/fixtures/agent/launcher.sh`, `tests/fixtures/shell-agent/launcher.sh` or `agent/launcher.sh`

#### Scenario: New finding in the core

- **WHEN** a change to `launcher/core.sh` introduces a ShellCheck warning
- **THEN** the reference check fails naming the file and line

#### Scenario: Lint-only edits keep behavior

- **WHEN** the directives and quoting are added
- **THEN** the shared launcher tests pass unchanged

### Requirement: Shared Windows shim and bootstrap

The shared launcher SHALL include the Windows shim `launcher/windows/core.ps1`, the installer scripts under `launcher/windows/` and the bootstrap `launcher/windows/bootstrap.sh`, copied byte for byte from the reference tag like the other shared files. None SHALL contain agent identifiers: the shim and the installer SHALL read the wrapper name, file name and variable prefix from `agent/profile.json`. Setup SHALL install the bootstrap in every release.

#### Scenario: Shim edited in a wrapper

- **WHEN** a wrapper's `launcher/windows/core.ps1` differs from the reference tag
- **THEN** the reference-copy test fails naming the file

#### Scenario: Agent-neutral shim

- **WHEN** the alignment test scans the shim and the bootstrap
- **THEN** neither contains the reference's name, prefix or other profile identifiers

#### Scenario: Agent-neutral installer

- **WHEN** the alignment test scans the installer scripts
- **THEN** none contains the reference's name, prefix or other profile identifiers, and each is ASCII

### Requirement: Thin PowerShell entry script

Each wrapper SHALL provide `<wrapper>-container.ps1` next to its Bash entry. It SHALL only set strict error handling and run the shared shim with its own directory, its arguments and whether it received pipeline input. The PowerShell entries of all wrappers SHALL be identical. Because propagation copies only shared directories, the adoption steps SHALL name the entry and the repository's `.gitattributes`.

#### Scenario: Comparing two wrappers

- **WHEN** the PowerShell entries of two wrappers are compared
- **THEN** they are byte-identical and contain no agent identifier

#### Scenario: Adopting the Windows entry

- **WHEN** a wrapper adopts the reference tag that introduces the shim
- **THEN** the propagation guide tells the operator to copy `<wrapper>-container.ps1` and `.gitattributes` from the reference

### Requirement: Scripts keep LF line endings in every repository

The reference and every wrapper SHALL carry a `.gitattributes` that checks out text files with LF line endings regardless of the user's `core.autocrlf` setting. A shared test SHALL fail when a tracked text file contains a carriage return.

#### Scenario: Clone with Git for Windows defaults

- **WHEN** a repository is cloned on Windows with `core.autocrlf=true`
- **THEN** the checked-out `.sh`, `.py` and `.ps1` files contain no carriage return

#### Scenario: Carriage return committed

- **WHEN** a tracked text file contains a carriage return
- **THEN** the shared test fails naming the file

### Requirement: PowerShell files pass PSScriptAnalyzer and logic tests

The shim and the PowerShell entry SHALL pass PSScriptAnalyzer at warning level with a pinned analyzer version, and the shim logic tests SHALL pass on PowerShell 7. The check SHALL run both without network on any wrapper checkout, using `HULL_POWERSHELL_IMAGE`, then a registered `powershell` toolchain image with `--pull=never`, then the reference fallback. Windows PowerShell 5.1 SHALL be validated on Windows and logged.

#### Scenario: New analyzer finding

- **WHEN** a change to the shim introduces a PSScriptAnalyzer warning
- **THEN** the check fails naming the file and line

#### Scenario: Shim logic regression

- **WHEN** a change breaks argument encoding, environment selection or a refusal rule
- **THEN** the shim logic tests fail without a Windows host

#### Scenario: Offline session with registered powershell toolchain

- **WHEN** the check runs in an offline session whose `/toolchains/index.json` registers a `powershell` image present in the session container engine
- **THEN** the check uses that image with `--pull=never --network=none`, verifies the exact pinned `PSScriptAnalyzer` version, and runs without network access or building the fallback image

#### Scenario: Toolchain image carries wrong PSScriptAnalyzer version

- **WHEN** the selected PowerShell image does not contain the exact pinned `PSScriptAnalyzer` version
- **THEN** `Import-Module PSScriptAnalyzer -RequiredVersion <pinned>` fails closed and the check exits non-zero

#### Scenario: Windows PowerShell 5.1 validation

- **WHEN** a reference tag changes the shim, the bootstrap or the Windows entry
- **THEN** the validation log records the Windows host check of that tag on Windows PowerShell 5.1

### Requirement: Shared bootstrap tests

The bootstrap SHALL be tested by shared Linux tests that run it with a fake `wslpath` and a fake managed command. They SHALL cover argument decoding, working-directory translation and refusals, the missing installation and the entry-directory overlap.

#### Scenario: Bootstrap regression

- **WHEN** a change to the bootstrap drops empty arguments
- **THEN** the shared bootstrap tests fail on Linux without Windows

### Requirement: Agent-neutral macOS launcher
The shared launcher SHALL include a macOS entry path and guest bootstrap sourced from the reference. Wrapper identity and forwarding rules SHALL come from the agent profile and shared contracts. Setup SHALL package every guest-side file required by the bootstrap in the protected release.

#### Scenario: Comparing reference and wrapper launchers
- **WHEN** a sibling adopts the macOS launcher from a reference tag
- **THEN** the shared files match the tag byte for byte and contain no agent identifiers
- **AND** the adoption checklist names the thin entry update and the macOS validation steps

#### Scenario: Subsequent launch from another project
- **WHEN** a managed macOS session launches from a different project after setup
- **THEN** the guest bootstrap and Linux launcher are loaded from the protected release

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

### Requirement: Static agent help text

Each wrapper SHALL keep the help of its agent-specific variables as static text in `agent/help.txt`. That text SHALL appear in `--hull-help` after the common variables on the Linux, macOS and Windows entries, without running agent code.

#### Scenario: Agent help on every platform

- **WHEN** `agent/help.txt` documents the `HULL_QUARTZ_*` variables
- **THEN** the Linux, macOS and Windows entries print that text after the common variables in `--hull-help`

#### Scenario: Wrapper without agent help

- **WHEN** a wrapper's `agent/help.txt` is empty
- **THEN** `--hull-help` prints the common help without an agent part

### Requirement: Analyzer pin follows the powershell toolchain kit
The wrapper's shared CI workflow SHALL pin the PSScriptAnalyzer version and package hash of the reference check in `hull-core`, and that version SHALL equal the analyzer version that the `powershell` toolchain kit ships. The workflow SHALL be copied unchanged from the adopted reference tag; the reference's host unit test enforces both rules, so a new pin reaches this wrapper only through a new reference tag.

#### Scenario: Pins agree with the kit
- **WHEN** the wrapper adopts a reference tag
- **THEN** its `.github/workflows/ci.yml` names the same PSScriptAnalyzer version and package hash as the reference check at that tag
- **AND** the reference check, run on this checkout in a session with the kit's image registered, imports the pinned analyzer and checks the files

#### Scenario: Kit ships a different analyzer
- **WHEN** the `powershell` toolchain kit ships a PSScriptAnalyzer version other than the pin
- **THEN** the reference's host unit test fails naming both versions, and this wrapper keeps the adopted pin until it adopts a reference tag that changes it

### Requirement: Guest storage in the shared core

The core SHALL keep project cache keying (including linked Git worktrees, without running `git`), guest scratch setup, mount depth sorting and crash reconciliation in Bash and GNU coreutils. Every session SHALL export `HULL_CACHE_DIR=/hull-cache` and `HULL_SCRATCH_DIR=/hull-scratch`, and `--hull-help` SHALL list `HULL_QUARTZ_AGENTS_DIR` among the common variables.

#### Scenario: Project cache and scratch without host Python

- **WHEN** an unrestricted session with `HULL_QUARTZ_TOOLCHAINS=0` launches in a linked Git worktree on a host without Python 3
- **THEN** `launcher/core.sh` resolves the verified main repository path, computes the SHA-256 project cache key, reconciles orphaned scratch directories, and mounts `/hull-cache` and `/hull-scratch` using only Bash and GNU coreutils

#### Scenario: Common storage variables and global skills opt-in

- **WHEN** a Pi session starts or `--hull-help` runs
- **THEN** the session exports `HULL_CACHE_DIR=/hull-cache` and `HULL_SCRATCH_DIR=/hull-scratch`
- **AND** `--hull-help` lists `HULL_QUARTZ_AGENTS_DIR` in the common variables section
