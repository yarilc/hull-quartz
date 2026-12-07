# network-egress Spec Delta

## REMOVED Requirements

### Requirement: Separate Pi provider profiles
**Reason**: Replaced by the unified `pi` provider profile covering all 35 fixed-host HTTPS:443 destinations (38 built-in Pi providers, including Google Gemini) so Pi users are not locked into a single vendor profile at setup time.
**Migration**: Re-run `./hull-quartz.sh --hull-setup` to migrate saved preferences to the `pi` profile; authenticate via Pi's interactive `/login`, `HULL_QUARTZ_ENV_VARS`, or `HULL_QUARTZ_PROVIDER`.

## ADDED Requirements

### Requirement: Unified Pi provider profile
Provider mode SHALL provide a single base protected profile named `pi` covering the 35 fixed-host HTTPS:443 destinations (38 built-in Pi providers) compatible with `hull-quartz` as confirmed against the pinned Pi release. Wildcards SHALL NOT be used. The complete list of supported providers and enabled hosts SHALL be documented in `docs/providers.md`.

#### Scenario: API profile
- **WHEN** the `pi` provider profile is selected
- **THEN** only the 35 approved fixed HTTPS:443 provider hosts recorded in `agent/policies/default.json` are reachable
- **AND** unapproved domains, update/telemetry hosts, and private or loopback addresses remain denied

#### Scenario: Gateway profile inventory
- **WHEN** `agent/policies/default.json` is validated
- **THEN** its `pi` profile lists the exact confirmed HTTPS:443 host inventory, records the pinned Pi version and source date, and matches `agent/profile.json` and `docs/providers.md`

#### Scenario: Profile inventory is dated
- **WHEN** the `pi` profile is shipped
- **THEN** the policy records the pinned Pi version, the source documentation date, and the confirmed hosts

#### Scenario: Credential follows the profile
- **WHEN** a provider session runs with the `pi` profile
- **THEN** credentials stored by Pi's interactive `/login` in `~/.pi/agent/auth.json`, operator-listed variables in `HULL_QUARTZ_ENV_VARS`, and the variable set selected by `HULL_QUARTZ_PROVIDER` (when set) reach the container by name without exposing values in engine arguments
- **AND** offline and mirror sessions receive no provider credential from the wrapper
