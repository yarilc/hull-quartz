# Spec Delta

## MODIFIED Requirements

### Requirement: Explicit network mode admission

Ordinary Pi and shell launches SHALL use the effective `PI_CONTAINER_NETWORK`, explicit or from the managed launcher. An unset or empty mode SHALL select `provider`. A provider launch without its protected installation or provider settings SHALL exit with status 1 and a `setup required:` message. The message SHALL name `--container-setup` and the explicit-mode alternative. The refusal SHALL come before engine queries, state creation or image operations. It SHALL NOT prompt, run setup or start an application. A mirror launch SHALL require a protected installation, a private egress runtime directory and an immutable proxy image setting. Help, setup, `--container-toolchain`, `--container-mirror` and `--container-qualify` keep their own checks.

#### Scenario: Existing invocation without a mode

- **WHEN** a user runs `pi-container.sh` with no `PI_CONTAINER_NETWORK` and no provider settings, interactively or with redirected input
- **THEN** it exits with status 1 and the setup-required message before any engine call, without application output, state or runtime resources
- **AND** the message names `bash <wrapper> --container-setup` and states that an operator can set `PI_CONTAINER_NETWORK` explicitly

#### Scenario: Empty mode with provider settings

- **WHEN** `PI_CONTAINER_NETWORK` is empty and the provider settings select a protected installation
- **THEN** the launch runs in provider mode

#### Scenario: Help without a mode

- **WHEN** `--container-help` runs with no mode
- **THEN** help succeeds without engine calls or state side effects

#### Scenario: Options and other settings do not imply setup

- **WHEN** an unconfigured launch uses shell, build, worktree or YOLO, `PI_CONTAINER_MAINTENANCE=1`, or state, image, endpoint or policy settings
- **THEN** it receives the same setup-required refusal
- **AND** files in the current directory never admit the launch

#### Scenario: Mirror selected without prepared settings

- **WHEN** an ordinary Pi or shell launch selects `PI_CONTAINER_NETWORK=mirror` without its protected installation or egress settings
- **THEN** the wrapper exits with setup guidance before engine queries or state creation

### Requirement: Restricted launches require current local qualification

Before ordinary offline, mirror or provider execution, the wrapper SHALL validate a protected successful qualification report matching the current host, engine and enforcement inputs. The check SHALL use the mode the launcher resolved, including the provider default. Missing or mismatched evidence SHALL stop startup with requalification guidance. A report SHALL NOT replace per-launch engine, protected-path, guard, policy or readiness checks. Unrestricted launches and help SHALL NOT require it.

#### Scenario: Changed environment or artifacts

- **WHEN** boot, engine version, backend or endpoint, effective security policy, guard or code, launcher core or agent part, runtime or proxy image identity, hardening, gate revision or selected mode, profile or policy differs from the report
- **THEN** ordinary restricted startup fails before application execution and requests `--container-qualify`
- **AND** changing environment variables never suppresses that failure

#### Scenario: Default mode is qualified as provider

- **WHEN** `PI_CONTAINER_NETWORK` is unset and the provider settings are present
- **THEN** the launcher and every Python helper check the provider report

#### Scenario: Matching evidence

- **WHEN** a trusted complete report matches the effective restricted workflow and all per-launch checks pass
- **THEN** Pi starts with its existing argument, stdin, terminal and exit-status semantics
- **AND** a locally qualified combination without release acceptance is visibly identified as not release-measured

#### Scenario: Explicit qualification operation

- **WHEN** the operator runs `--container-qualify` without a current report
- **THEN** only the protected gate fixtures run through normal confinement and resource preparation
- **AND** no supplied application command or writable fixture can execute through the report-check exception

#### Scenario: Missing or stale mirror qualification

- **WHEN** the operator selects mirror mode with no successful qualification matching the current restricted inputs
- **THEN** ordinary startup stops before application execution and requests qualification for the effective mode

### Requirement: Session environment is fixed by the launcher

Every Pi and shell session SHALL receive `TERM`, `COLORTERM`, `LANG` and `LC_ALL` when the host sets them, and SHALL set `USER` to the caller's name and `EDITOR` and `VISUAL` to `nano`. Unrestricted sessions SHALL also forward the host proxy variables in both cases, `ALL_PROXY` included. Restricted sessions SHALL NOT forward host proxy variables. No session SHALL receive a credential except as the credential rules allow.

#### Scenario: Unrestricted environment

- **WHEN** an unrestricted session starts with `TERM`, `LANG` and `ALL_PROXY` set on the host
- **THEN** the session receives `TERM`, `LANG` and `ALL_PROXY`, `USER` with the caller's name, and `EDITOR=nano`

#### Scenario: Restricted environment

- **WHEN** an offline, mirror or provider session starts with `HTTPS_PROXY` set on the host
- **THEN** the session receives `TERM` when set, `USER` and `EDITOR=nano`, but not the host `HTTPS_PROXY`

### Requirement: First-user setup guidance

README, wrapper help and setup guidance SHALL name `--container-setup` as the first step for new users. They SHALL explain the managed launcher and the explicit operator alternative. They SHALL state that provider is the default mode, and that offline and mirror sessions cannot reach any model provider.

#### Scenario: User follows first-run guidance

- **WHEN** a new user reads the help or the README
- **THEN** they find how to run setup and then use its managed launcher
- **AND** they learn that offline has no external access, mirror mode serves approved dependency reads, and neither falls back to unrestricted

#### Scenario: Operator chooses a mode explicitly

- **WHEN** an operator reads the guidance
- **THEN** it explains that `PI_CONTAINER_NETWORK` selects offline, mirror, provider or unrestricted, that builds need `PI_CONTAINER_MAINTENANCE=1`, and that selecting a mode does not prove restricted readiness
