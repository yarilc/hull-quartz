# Spec Delta

## MODIFIED Requirements

### Requirement: Pi agent launcher part

`agent/launcher.sh` SHALL hold Pi's profile data for the core, consistent with `agent/profile.json` and `agent/policies/default.json`, including a credential entry for each policy profile of the default policy. Pi's hooks SHALL be `agent_validate`, `agent_mounts`, `agent_build_args`, `agent_approval_bypass` and `agent_help`. Every other hook SHALL use the core default.

#### Scenario: Profile and launcher part disagree

- **WHEN** `agent/launcher.sh` and `agent/profile.json` or the default policy declare different values for the same property
- **THEN** the shared alignment test fails naming the property

#### Scenario: Credential entries

- **WHEN** the alignment test reads `AGENT_CREDENTIALS`
- **THEN** it lists `anthropic-api=ANTHROPIC_API_KEY`, `openai-api=OPENAI_API_KEY`, `openrouter-api=OPENROUTER_API_KEY` and `opencode-zen=OPENCODE_API_KEY`

#### Scenario: Help documents the agent variables

- **WHEN** `--container-help` runs without Podman or `.version`
- **THEN** after the common variables it lists `PI_CONTAINER_YOLO`, `PI_CONTAINER_GITCONFIG`, `PI_NPM_CACHE_SIZE` and each profile's credential with its forwarding rule, and states that the container is the only boundary around Pi's tools
- **AND** it does not list `GEMINI_API_KEY`
