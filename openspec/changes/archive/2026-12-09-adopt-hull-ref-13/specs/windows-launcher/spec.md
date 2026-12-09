# Spec Delta

## MODIFIED Requirements

### Requirement: Windows entry help

`--hull-help` SHALL take precedence over every other argument and print `HULL_QUARTZ_WINDOWS_MACHINE`, `HULL_QUARTZ_WSL_DISTRO`, `HULL_QUARTZ_WSL_USER` and `HULL_QUARTZ_WSL_INSTALLATION`, the modes, setup and install/uninstall options, then the common help from its checkout or installed copy. Help SHALL create no state, query no engine or machine, run no `wsl.exe`, or start a machine, and SHALL exit 0 when Podman, WSL or the machine are unavailable.

#### Scenario: Help with a machine

- **WHEN** the user runs `hull-quartz.ps1 --hull-help` while the machine is already running
- **THEN** the output contains the Windows variables (including `HULL_QUARTZ_WINDOWS_MACHINE`), `--hull-install` and `--hull-uninstall`, followed by the common wrapper help, and the status is 0

#### Scenario: Help without a machine

- **WHEN** the dedicated machine is not initialized or stopped, or `podman.exe` or `wsl.exe` is unavailable
- **THEN** the Windows part, both setup options and the common wrapper help are printed, no machine is queried, initialized or started, and the status is 0

#### Scenario: Help from the installed copy

- **WHEN** the user runs `hull-quartz --hull-help` from the copy that `--hull-install` created
- **THEN** the common wrapper help comes from that copy

## ADDED Requirements

### Requirement: Windows management command help

The Windows entry SHALL print the detailed help of `--hull-toolchain`, `--hull-mirror`, `--hull-acl` and `--hull-netlog` from its checkout or installed copy when the only argument after the command is `help` or `--help`. It SHALL do so with status 0, without running `wsl.exe`, querying or starting a machine, or creating state.

#### Scenario: Toolchain help with the machine stopped

- **WHEN** the user runs `hull-quartz.ps1 --hull-toolchain help` while the dedicated machine is stopped
- **THEN** the toolchain help is printed, the machine stays stopped and the status is 0

#### Scenario: Help form with extra arguments

- **WHEN** the user runs `hull-quartz.ps1 --hull-mirror help npm`
- **THEN** the entry does not print local help and handles the arguments as an ordinary management command invocation
