# container-setup Spec Delta

## MODIFIED Requirements

### Requirement: Basic setup questions and defaults
Basic setup SHALL select provider networking with the single `pi` profile (without prompting to choose among multiple providers) and require a verified launch service. It SHALL set the compatible `HULL_QUARTZ_YOLO` value, which has no effect on Pi tool approvals, prompt for memory, CPU and process budgets, offer interactive sign-in inside Pi via `login_args: []`, and use the CA trust choice captured by the desktop entry when available.

#### Scenario: Basic setup with no saved settings
- **WHEN** a first-time user runs basic setup and accepts the basic budget defaults on an eligible engine
- **THEN** the managed installation selects the `pi` profile, shared state, and the 6 GiB, 4 CPU, and 1024 task defaults without asking a provider-selection question
- **AND** it offers optional interactive Pi sign-in (`/login`) or directs the user to authenticate interactively or via `HULL_QUARTZ_ENV_VARS` / `HULL_QUARTZ_PROVIDER`

#### Scenario: Basic setup after an advanced run
- **WHEN** basic setup reruns with a saved non-provider mode
- **THEN** setup selects provider networking with the `pi` profile and applies compatible saved choices for settings omitted by the basic workflow

#### Scenario: No verified launch service
- **WHEN** basic setup cannot verify a same-host rootless service
- **THEN** it stops with guidance to resolve the service or choose unrestricted mode through advanced setup, before image preparation

## REMOVED Requirements

### Requirement: Provider selection in basic setup
**Reason**: `hull-quartz` now declares a single `pi` authentication method with `prompt_for_provider: false`, replacing the four separate per-vendor methods, and `setup/common.py` (`hull-ref-3`) migrates removed saved authentication choices cleanly rather than aborting setup.
**Migration**: Basic setup selects `pi` directly without prompting, and rerunning `./hull-quartz.sh --hull-setup` migrates any legacy saved choice (`anthropic`, `openai`, `openrouter`, `opencode-zen`, `gemini`) to `pi`.

## ADDED Requirements

### Requirement: Single-profile provider resolution in basic setup
Because `hull-quartz` declares a single `pi` authentication method with `prompt_for_provider: false`, basic setup SHALL select `pi` directly without displaying a provider-selection prompt. When setup reads saved installation or desktop preferences referencing a removed legacy method (`anthropic`, `openai`, `openrouter`, `opencode-zen`, or `gemini`), it SHALL warn and migrate the saved choice to `pi`.

#### Scenario: The profile does not request a choice
- **WHEN** `hull-quartz` runs basic setup with `prompt_for_provider: false` and the single `pi` method
- **THEN** basic setup selects `pi` directly without displaying a provider-selection prompt

#### Scenario: Legacy saved provider choice migrates on setup rerun
- **WHEN** setup finds saved installation or desktop preferences referencing one of the removed legacy methods (`anthropic`, `openai`, `openrouter`, `opencode-zen`, or `gemini`)
- **THEN** setup warns on stderr that the saved authentication choice is no longer available and migrates to `pi` cleanly without failing before setup prompts
