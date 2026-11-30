# Proposal

## Why

Pi ships the shared sandbox from `sandbox-ref-36`. Adopting `sandbox-ref-37` lets restricted Pi sessions and their private session container engine fetch approved dependencies through a read-only mirror while retaining the existing network boundary.

## What Changes

- Adopt the shared launcher, egress, setup and test files from `sandbox-ref-37` and update Pi's reference manifest. A propagation dry run on a clean copy of Pi identified 33 updates, 10 additions and zero removals.
- Add explicit `mirror` mode and `--container-mirror` management on Linux and Windows. Support read-only dependency requests alongside provider CONNECT traffic, with reviewed Rocky Linux 9 and Amazon Linux 2023 profiles and operator-defined approved routes for RPM, Maven, PyPI, npm, Cargo and Go, including multiple approved prefixes. Upstream authentication remains a roadmap item.
- Keep `provider` as Pi's default and retain its four API-key profiles, protected environment settings, private state and opt-in gitconfig mount. Mirror setup requires acknowledgement of upstream visibility and skips provider authentication.
- Update Pi's image inputs, setup and runtime fixtures, and operator documentation. Validate the adoption in the current Windows Podman Machine working session and record host checks as follow-up after closure.
- **BREAKING** for prepared restricted installations. Rerun setup and refresh the prepared images and qualification evidence together to pick up the tagged guard and transport revisions.

## Capabilities

### New Capabilities

- `dependency-mirror` defines protected mirror profiles, route and prefix approval, verified HTTPS upstreams, the read-only loopback service and package client behavior.

### Modified Capabilities

- `container-launcher` describes the four modes, mirror management and credential forwarding, and the runtime image freshness inputs.
- `container-session` covers mirror admission, restricted qualification, session environment handling and first-run guidance.
- `container-setup` describes mirror preparation, disclosure, protected assets, saved preferences and management dispatch, and self-contained image build contexts.
- `network-egress` covers the mirror boundary, shared transport, provider coexistence, qualification and request visibility.
- `runtime-image` binds mirror runtime and proxy use to immutable image identities and includes the relay's local imports in the runtime image.
- `session-container-engine` extends the session network boundary to dependency reads from nested containers and builds.
- `shared-launcher` applies Pi's protected optional-traffic settings in mirror sessions.
- `toolchain-library` allows schema 2 recipes, including image-only recipes, to name installed mirror profiles.
- `windows-launcher` supports mirror mode and management through the Windows entry and Podman Machine.

## Impact

The shared delta touches `launcher/`, `network/`, `setup/` and shared tests. Pi owns its image recipe, agent help, test runner and wrapper-specific fixtures. The adoption uses the existing Pi 1.5.2 and OpenSpec 2.0.0 pins. Host-specific verification uses the validators maintained in `sandbox-container`.
