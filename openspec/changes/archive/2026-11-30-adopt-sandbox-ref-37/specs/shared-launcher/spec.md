# Spec Delta

## MODIFIED Requirements

### Requirement: Pi session settings from the agent part

The agent part SHALL make every build receive `PI_VERSION` from the first line of the installed `.version`; a launch SHALL stop before any image operation when `.version` is missing or empty. Offline, mirror and provider sessions SHALL receive `PI_OFFLINE=1`, `PI_SKIP_VERSION_CHECK=1` and `PI_TELEMETRY=0` after toolchain and forwarded variables.

#### Scenario: Version from the installation

- **WHEN** a launch builds the image and `.version` holds `0.80.8`
- **THEN** the build receives `--build-arg PI_VERSION=0.80.8`, and `.version` is one of the hashed build inputs

#### Scenario: Restricted settings win

- **WHEN** a toolchain sets `PI_TELEMETRY=1` or `PI_CONTAINER_ENV_VARS` lists `PI_OFFLINE` in an offline, mirror or provider session
- **THEN** the session has `PI_TELEMETRY=0`, `PI_OFFLINE=1` and `PI_SKIP_VERSION_CHECK=1`
- **AND** the forwarding list skips `PI_OFFLINE` with a notice

### Requirement: Pi launcher tests cover only Pi's part

Pi's launcher behavior (including leftover delegation refusal, session container engine wiring, and budgets) SHALL be tested by the shared `tests/test_launcher.py` and `tests/fake_podman.py`, copied unchanged from `sandbox-ref-37`. `tests/test_wrapper.py` SHALL test only Pi's hooks, agent data, credential rules per policy profile, and shipped policy inventories. A Pi launcher case that the shared tests do not cover SHALL be added to the reference first, not kept as a wrapper copy.

#### Scenario: Wrapper runtime tests

- **WHEN** `bash tests/run-runtime.sh --wrapper` runs
- **THEN** it runs both `tests/test_launcher.py` and `tests/test_wrapper.py` against this checkout

#### Scenario: Disposable acceptance image

- **WHEN** `test.sh` prepares its disposable image
- **THEN** it builds it through `pi-container.sh --container-build`, so the image carries the core's `build-inputs-hash`
