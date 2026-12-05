# Spec Delta

## MODIFIED Requirements

### Requirement: Separate Pi provider profiles

Provider mode SHALL require a named protected profile that describes the upstream service rather than the model brand. The base profiles SHALL be:

- `anthropic-api`, allowing `api.anthropic.com:443`;
- `openai-api`, allowing `api.openai.com:443`;
- `openrouter-api`, allowing `openrouter.ai:443`;
- `opencode-zen`, allowing the OpenCode Zen hosts measured on the pinned Pi version.

Hosts SHALL be confirmed on the pinned Pi version. Wildcards SHALL NOT be used. The default policy SHALL NOT declare a Gemini profile.

#### Scenario: API profile

- **WHEN** `anthropic-api` is selected
- **THEN** only `api.anthropic.com:443` is reachable, and other providers, update checks and unrelated feature hosts are denied

#### Scenario: Gateway profile inventory

- **WHEN** `opencode-zen` is selected
- **THEN** exactly its measured, dated host list is reachable on 443
- **AND** `generativelanguage.googleapis.com` and the other providers are denied

#### Scenario: Profile inventory is dated

- **WHEN** a profile is shipped
- **THEN** the policy records the Pi version, the source documentation date and the measured hosts

#### Scenario: Credential follows the profile

- **WHEN** a provider session uses `openrouter-api` and the host sets `OPENROUTER_API_KEY`, `ANTHROPIC_API_KEY` and `GOOGLE_API_KEY`
- **THEN** only `OPENROUTER_API_KEY` among them is passed to the container, by name
- **AND** offline sessions receive no provider credential from the wrapper

#### Scenario: Gemini keys are not forwarded

- **WHEN** a provider session uses `opencode-zen` and the host sets `OPENCODE_API_KEY`, `GEMINI_API_KEY` and `GOOGLE_API_KEY`
- **THEN** only `OPENCODE_API_KEY` among them is passed to the container, by name

### Requirement: Residual exfiltration disclosure

Provider help, README and the network contract SHALL state that destination and SNI binding cannot distinguish the operator's credentials from attacker-supplied ones, so each allowed host can receive workspace data sent with a foreign API key or account. Help SHALL print the hosts of each base profile from the default policy; the README and the network contract SHALL name them too. They SHALL state that only offline mode removes the channel, and SHALL NOT present host reduction as preventing it.

#### Scenario: Operator reads the provider limits

- **WHEN** an operator reads the provider help, README or network contract
- **THEN** the foreign-credential channel is described for every allowed host of the selected profile, including `api.anthropic.com`, `api.openai.com`, `openrouter.ai` and the OpenCode Zen hosts
