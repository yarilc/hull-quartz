# shared-launcher Spec Delta

## MODIFIED Requirements

### Requirement: Pi agent launcher part
`agent/launcher.sh` SHALL hold Pi's profile data for the core, consistent with `agent/profile.json` and `agent/policies/default.json`, declaring the single `pi` policy profile. Pi's hooks SHALL be `agent_validate`, `agent_mounts`, `agent_environment`, `agent_build_args`, `agent_approval_bypass`, and `agent_help`. Every other hook SHALL use the core default.

#### Scenario: Profile and launcher part disagree
- **WHEN** `agent/launcher.sh` and `agent/profile.json` or the default policy declare different values for the same property
- **THEN** the shared alignment test fails naming the property

#### Scenario: Credential entries
- **WHEN** the alignment test reads `AGENT_CREDENTIALS`
- **THEN** it lists `pi=` (no single fixed credential variable, so no provider API key is reserved by another profile)

#### Scenario: Help documents the agent variables
- **WHEN** `--hull-help` runs without Podman or `.version`
- **THEN** after the common variables it lists `HULL_QUARTZ_YOLO`, `HULL_QUARTZ_PROVIDER` with its accepted values, `HULL_QUARTZ_GITCONFIG`, `HULL_QUARTZ_NPM_CACHE_SIZE`, authentication via `/login` or `HULL_QUARTZ_ENV_VARS`, a pointer to `docs/providers.md`, and Pi's restricted optional-traffic variables, and states that the container is the only boundary around Pi's tools
