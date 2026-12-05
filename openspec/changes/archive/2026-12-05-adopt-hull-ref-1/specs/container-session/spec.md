# Spec Delta

## MODIFIED Requirements

### Requirement: Optional session lifetime limit

`HULL_QUARTZ_RUN_TIMEOUT` SHALL set the native engine lifetime of the session container in whole seconds. When it is unset, empty or `0`, no lifetime limit SHALL apply. Any other value that is not a positive decimal integer of at most ten digits SHALL fail with status 1 before engine queries. The limit SHALL be independent of the wrapper's interruption and cleanup deadlines.

#### Scenario: Lifetime disabled by default

- **WHEN** `HULL_QUARTZ_RUN_TIMEOUT` is unset
- **THEN** the session container is created without a lifetime limit

#### Scenario: Lifetime expires

- **WHEN** `HULL_QUARTZ_RUN_TIMEOUT=60` is set and the application is still running after 60 seconds
- **THEN** the engine stops the session container
- **AND** the wrapper prints a stderr notice that the session lifetime limit was reached
- **AND** the wrapper exits with the engine client's status and removes only its owned container

#### Scenario: Session ends before the limit

- **WHEN** the application exits before the limit
- **THEN** the wrapper propagates the application exit status unchanged and prints no lifetime notice

#### Scenario: Invalid lifetime value

- **WHEN** `HULL_QUARTZ_RUN_TIMEOUT` is negative, fractional or non-numeric
- **THEN** the wrapper exits with status 1 and names the variable before any engine query or state creation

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

### Requirement: Restricted launches require current local qualification
Before ordinary offline, mirror or provider execution, the wrapper SHALL validate a protected successful qualification report matching the effective launch inputs and current Linux boot, using the resolved mode including Pi's provider default. A protected managed launch SHALL run the fixed gate if matching evidence is absent. Direct manual launches without evidence SHALL stop with qualification guidance. Per-launch enforcement checks remain mandatory, and unrestricted launches and help skip it.

#### Scenario: Changed environment or artifacts
- **WHEN** a managed restricted launch has a different eligible boot, engine, code, launcher core or agent part, image, mode, profile, policy or hardening identity
- **THEN** the bootstrap runs the credential-free gate using the effective identity and starts Pi only after it succeeds
- **AND** the current report identifies what actually passed

#### Scenario: No matching report for a direct manual launch
- **WHEN** an operator starts a manually prepared restricted installation with no current report outside the managed bootstrap
- **THEN** ordinary restricted startup fails before application execution and requests `--hull-qualify`
- **AND** changing environment variables never suppresses that failure

#### Scenario: Missing prerequisites or unsafe evidence
- **WHEN** required prepared assets are missing or ineligible, the qualification report path is unsafe, or an existing report for the current identity is invalid
- **THEN** startup fails before application execution with a diagnostic and no unrestricted fallback
- **AND** bootstrap does not repair permissions or replace unsafe evidence

#### Scenario: Gate fails during bootstrap
- **WHEN** a managed restricted launch cannot complete all mandatory gate checks for its effective identity
- **THEN** startup reports the failed qualification, cleans up owned gate resources, and never starts Pi

#### Scenario: Concurrent launches require the same evidence
- **WHEN** two managed launches need new reusable evidence for the same identity in the same release
- **THEN** one runs the gate at a time and the other checks for its successful report before running a gate of its own

#### Scenario: Default mode is qualified as provider
- **WHEN** `HULL_QUARTZ_NETWORK` is unset and the provider settings are present
- **THEN** the launcher and every Python helper check or qualify the provider report for the active Pi provider profile

#### Scenario: Matching evidence
- **WHEN** a trusted complete report matches the effective restricted workflow and all per-launch checks pass
- **THEN** Pi starts with its existing argument, stdin, terminal and exit-status semantics
- **AND** a locally qualified combination without release acceptance is visibly identified as not release-measured

#### Scenario: Explicit qualification operation
- **WHEN** the operator runs `--hull-qualify` without a current report
- **THEN** only the protected gate fixtures run through normal confinement and resource preparation
- **AND** no supplied application command or writable fixture can execute through the report-check exception

#### Scenario: No restricted session is requested
- **WHEN** the operator invokes help, a host management command that starts no session, or an unrestricted session
- **THEN** startup does not run restricted qualification

#### Scenario: Missing or stale mirror qualification
- **WHEN** a restricted mirror launch has no current qualified report
- **THEN** managed bootstrap runs the fixed mirror gate before Pi starts, or a direct manual launch stops and requests explicit qualification
- **AND** failure leaves the mirror launch blocked

### Requirement: Qualification binds agent hardening settings
The qualification identity of a restricted installation SHALL include agent capability and no-new-privileges settings, selected memory/CPU/process budgets, enforced agent and proxy budgets determined by delegated engine controllers, each process budget enforcement mechanism (cgroup controller, process rlimit, or none), and session lifetime. Different effective settings SHALL require new qualification evidence before Pi executes.

#### Scenario: Budget changed after qualification
- **WHEN** an installation was qualified with default budgets and the operator launches through the managed command with `HULL_QUARTZ_PIDS_LIMIT=2048`
- **THEN** the managed bootstrap qualifies the effective 2048-process budget and starts Pi only after qualification succeeds

#### Scenario: Direct manual launch with changed budget
- **WHEN** an operator starts a direct manual restricted launch outside managed bootstrap with `HULL_QUARTZ_PIDS_LIMIT=2048`
- **THEN** the qualification check reports mismatched evidence and Pi does not start

#### Scenario: Matching settings
- **WHEN** the operator qualifies and launches with the same budgets and lifetime
- **THEN** the qualification check accepts the report

#### Scenario: Controller delegation changed after qualification
- **WHEN** an installation was qualified while `cpu` was not delegated and the engine later delegates `cpu`
- **THEN** the previous report does not qualify the new enforcement configuration and startup requires a new successful gate

#### Scenario: Process budget mechanism changed after qualification
- **WHEN** an installation was qualified with the agent process budget on the process rlimit fallback and the engine later delegates `pids`
- **THEN** the previous report does not qualify the new enforcement configuration and startup requires a new successful gate

### Requirement: Extra variables forwarded by name
`HULL_QUARTZ_ENV_VARS` SHALL list host variable names, separated by whitespace, to forward into the session by name, never by value. An invalid name SHALL stop the launch before any engine or state operation. Unset or empty variables SHALL NOT be forwarded. Reserved names SHALL be skipped with one notice each.

#### Scenario: Listed variable reaches the session
- **WHEN** `HULL_QUARTZ_ENV_VARS="GH_TOKEN"` is set and `GH_TOKEN` has a value
- **THEN** the session receives `GH_TOKEN` by name and the value is absent from engine arguments

#### Scenario: Names reserved by mode
- **WHEN** the list names a variable the launcher sets, a proxy, CA or Pi optional-traffic setting in a restricted mode, or `OPENAI_API_KEY` in a provider session using the `anthropic-api` profile
- **THEN** that name is skipped with a notice and the session starts

#### Scenario: Invalid name
- **WHEN** the list contains a name such as `1BAD`
- **THEN** the launch stops before any engine query

### Requirement: First-user setup guidance

README, wrapper help and setup guidance SHALL name `--hull-setup` as the first step for new users, `--hull-install` as the Windows installation entry, and `--hull-advanced-setup` for explicit mode and identity choices. They SHALL explain the managed launcher and the explicit operator alternative. They SHALL state that provider is the default mode, and that offline and mirror sessions cannot reach any model provider.

#### Scenario: User follows first-run guidance

- **WHEN** a new user reads the help or the README
- **THEN** they find how to run setup and then use its managed launcher
- **AND** they learn that offline has no external access, mirror mode serves approved dependency reads, and neither falls back to unrestricted

#### Scenario: Operator chooses a mode explicitly

- **WHEN** an operator reads the guidance
- **THEN** it explains that `HULL_QUARTZ_NETWORK` selects offline, mirror, provider or unrestricted, that builds need `HULL_QUARTZ_MAINTENANCE=1`, and that selecting a mode does not prove restricted readiness
