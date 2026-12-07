# container-isolation Spec Delta

## ADDED Requirements

### Requirement: Provider credentials follow the selected provider
`HULL_QUARTZ_PROVIDER` SHALL optionally select one provider whose API-key variables a `provider` or `unrestricted` session forwards by name; accepted values SHALL include the 38 supported fixed-host Pi providers, `amazon-bedrock`, `azure`, `google-vertex`, and `none` (the default when unset). Unselected provider variables, `GH_TOKEN`, and `GITHUB_TOKEN` SHALL NOT be forwarded unless listed in `HULL_QUARTZ_ENV_VARS`. Offline and mirror modes SHALL forward no provider variable.

#### Scenario: Profile variable sets
- **WHEN** a supported `HULL_QUARTZ_PROVIDER` value is selected in `provider` or `unrestricted` mode
- **THEN** the nonempty variables of that provider's documented set (as listed in `docs/providers.md`) are forwarded by name, with `OPENAI_BASE_URL` and `AZURE_OPENAI_BASE_URL` forwarded only in `unrestricted` mode and `none` forwarding no variable

#### Scenario: Selected provider
- **WHEN** `HULL_QUARTZ_PROVIDER=anthropic` is set in `provider` or `unrestricted` mode and `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, and `GH_TOKEN` are set on the host
- **THEN** only `ANTHROPIC_API_KEY` among them reaches the session, by name

#### Scenario: Profile with several variables
- **WHEN** `HULL_QUARTZ_PROVIDER=amazon-bedrock` is set in `unrestricted` mode and some of its variables are set on the host
- **THEN** each nonempty variable of that profile reaches the session by name and unset ones are omitted

#### Scenario: No provider selected
- **WHEN** `HULL_QUARTZ_PROVIDER` is unset or `none`
- **THEN** no provider variable, `GH_TOKEN`, or `GITHUB_TOKEN` reaches the session, and no notice is printed
- **AND** credentials stored by Pi's `/login` in `~/.pi/agent/auth.json` remain usable

#### Scenario: Unsupported provider value
- **WHEN** `HULL_QUARTZ_PROVIDER` is empty, differs in case, or names an unsupported provider
- **THEN** the wrapper exits with status 1 naming the variable and listing the accepted values, before any engine query or state creation

#### Scenario: Restricted modes omit base-URL overrides and offline/mirror forward nothing
- **WHEN** `offline` or `mirror` mode runs with `HULL_QUARTZ_PROVIDER=openai` and `OPENAI_API_KEY` set on the host, or `provider` mode runs with `HULL_QUARTZ_PROVIDER=openai` and both `OPENAI_API_KEY` and `OPENAI_BASE_URL` set on the host
- **THEN** `offline` and `mirror` modes forward no provider variable, and `provider` mode forwards `OPENAI_API_KEY` by name while omitting `OPENAI_BASE_URL`

### Requirement: Exposure controls are documented
Wrapper help, the README, and `docs/providers.md` SHALL document `HULL_QUARTZ_PROVIDER`, `HULL_QUARTZ_ENV_VARS`, `HULL_QUARTZ_GITCONFIG`, `HULL_QUARTZ_NPM_CACHE_SIZE`, and all 38 supported fixed-host Pi providers (35 enabled hosts). The documentation SHALL state how desktop launchers forward provider variables via `native.forwarded_env` and `HULL_QUARTZ_ENV_VARS`. Help SHALL remain free of engine queries and state creation.

#### Scenario: Operator reads wrapper help
- **WHEN** the operator runs `--hull-help`
- **THEN** the output names `HULL_QUARTZ_PROVIDER` with its accepted values, `HULL_QUARTZ_ENV_VARS`, `HULL_QUARTZ_GITCONFIG`, `HULL_QUARTZ_NPM_CACHE_SIZE`, and `docs/providers.md`
- **AND** no engine query or state creation occurs

#### Scenario: Operator reads the provider catalog
- **WHEN** the operator opens `docs/providers.md`
- **THEN** it lists every provider included in the `pi` profile with its enabled HTTPS:443 host and credential variable(s), and documents why excluded providers (dynamic-host cloud, OAuth/subscription, local servers) are outside the base profile
