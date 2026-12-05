# Spec Delta

## MODIFIED Requirements

### Requirement: Qualification binds agent hardening settings
The qualification identity of a restricted installation SHALL include agent capability and no-new-privileges settings, selected memory/CPU/process budgets, enforced agent and proxy budgets determined by delegated engine controllers, each process budget enforcement mechanism (cgroup controller, process rlimit, or none), and session lifetime. Different effective settings SHALL require new qualification evidence before Pi executes.

#### Scenario: Budget changed after qualification
- **WHEN** an installation was qualified with default budgets and the operator launches through the managed command with `PI_CONTAINER_PIDS_LIMIT=2048`
- **THEN** the managed bootstrap qualifies the effective 2048-process budget and starts Pi only after qualification succeeds

#### Scenario: Direct manual launch with changed budget
- **WHEN** an operator starts a direct manual restricted launch outside managed bootstrap with `PI_CONTAINER_PIDS_LIMIT=2048`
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
