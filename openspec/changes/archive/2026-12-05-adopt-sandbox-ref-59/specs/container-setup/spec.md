# Spec Delta

## ADDED Requirements

### Requirement: Provider selection in basic setup

Basic setup SHALL ask for a provider method when the protected wrapper profile opts in and declares multiple methods. The choices SHALL come from that profile. Setup SHALL persist the chosen method on successful activation and use its protected policy profile. Setup SHALL request no credentials.

#### Scenario: Explicit first selection
- **WHEN** basic setup has a verified launch service, no compatible saved method, and an opted-in profile with multiple methods
- **THEN** it lists the available methods and requires a valid explicit choice before preparing images
- **AND** a blank or invalid answer does not select a method

#### Scenario: Compatible preference on rerun or desktop recovery
- **WHEN** a valid saved installation or recovered portable preference declares a compatible method
- **THEN** the question offers that method as the default and lets the operator select another supported method

#### Scenario: The selected method determines the protected provider profile
- **WHEN** basic setup activates a release after the operator chooses a provider method
- **THEN** setup records the method in the existing preferences, uses its protected policy for qualification and managed launches, and gives credential guidance for that method when applicable

#### Scenario: Cancellation at the provider question
- **WHEN** the operator cancels while choosing a method
- **THEN** setup stops before preparing images or changing the active release or saved provider preference

#### Scenario: The profile does not request a choice
- **WHEN** the profile has not opted in or declares fewer than two methods
- **THEN** basic setup uses its existing method resolution without a provider question

#### Scenario: Choices for this wrapper
- **WHEN** basic setup displays the enabled provider question
- **THEN** it lists `anthropic`, `openai`, `openrouter` and `opencode-zen` in profile order, the same choices OpenCode offers
- **AND** it does not offer `gemini`

#### Scenario: A saved Gemini choice is rejected

- **WHEN** setup finds installation or desktop preferences that saved the `gemini` method
- **THEN** it stops with an invalid authentication choice error before any question or image preparation
- **AND** the active release and the saved preferences stay unchanged, so the operator removes them to set up again

## MODIFIED Requirements

### Requirement: Basic setup questions and defaults
Basic setup SHALL select provider networking, offer its enabled provider choice and require a verified launch service. It SHALL set the compatible `PI_CONTAINER_YOLO` value, which has no effect on Pi tool approvals, prompt for memory, CPU and process budgets, and use the CA trust choice captured by the desktop entry when available.

#### Scenario: Basic setup with no saved settings
- **WHEN** a first-time user explicitly chooses `anthropic` and accepts the basic budget defaults on an eligible engine
- **THEN** the managed installation selects `anthropic-api`, shared state and the 6 GiB, 4 CPU and 1024 task defaults
- **AND** it preserves the credential-pending status when the selected provider's API key is absent

#### Scenario: Basic setup after an advanced run
- **WHEN** basic setup reruns with a saved non-provider mode and a valid Pi authentication method
- **THEN** setup selects provider networking, proposes that method as the default and applies compatible saved choices for settings omitted by the basic workflow

#### Scenario: No verified launch service
- **WHEN** basic setup cannot verify a same-host rootless service
- **THEN** it stops with guidance to resolve the service or choose unrestricted mode through advanced setup, before image preparation

### Requirement: Setup collects agent resource budgets and session lifetime
Both workflows SHALL validate the budget answers using the launcher's rules and reprompt after an invalid answer. Advanced setup SHALL also ask for session lifetime and offer any saved budget and lifetime values. Basic setup SHALL use the normal lifetime default for the installation without asking. The plan SHALL show all four effective settings.

#### Scenario: First setup accepts defaults
- **WHEN** a fresh installation uses the defaults in either workflow
- **THEN** it records memory `6g`, CPU `4`, processes `1024` and lifetime `0`
- **AND** it lists them in the plan

#### Scenario: Invalid answer is asked again
- **WHEN** a budget answer is invalid, such as a unitless memory value
- **THEN** setup explains the accepted format and repeats that question without saving the invalid value

#### Scenario: Rerun proposes saved values
- **WHEN** an installation has saved memory `8g` and lifetime `3600`
- **THEN** advanced setup offers both saved values
- **AND** basic setup offers memory `6g` and carries forward lifetime `3600` without a question

### Requirement: Credential-preserving authentication assistance

For workflows that use provider authentication, setup SHALL offer the profile's API-key methods and SHALL NOT copy credentials, collect or persist API keys or tokens in setup preferences, or call a model. Authentication SHALL use the chosen installed sandbox and preserve its selected network and CA policies. When a profile has no interactive login method, setup SHALL report authentication as pending with the variable to supply.

#### Scenario: API key unavailable

- **WHEN** an API-key method is selected but its variable is not set
- **THEN** sandbox preparation can complete with authentication explicitly pending and instructions for supplying the key through the existing runtime mechanism
- **AND** no paid model request is made automatically

#### Scenario: Method names the forwarded key

- **WHEN** the operator selects `anthropic`, `openai`, `openrouter` or `opencode-zen`
- **THEN** setup saves the matching protected profile and names `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `OPENROUTER_API_KEY` or `OPENCODE_API_KEY` as the next authentication action
- **AND** it publishes no port and adds no host-network exception for a browser callback

#### Scenario: Mirror setup skips authentication assistance

- **WHEN** setup prepares a mirror workflow
- **THEN** setup offers no provider login or API-key prompt and reports authentication as not applicable
