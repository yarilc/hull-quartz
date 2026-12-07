# Proposal

## Why

`hull-quartz` currently pins Pi Coding Agent (`@earendil-works/pi-coding-agent`) to `1.5.2` in `.version`. Upstream `earendil-works/pi` has published `1.8.0` on GitHub and npm (`@earendil-works/pi-coding-agent@1.8.0`, requiring `node >=22.19.0`, compatible with our `Node.js 22.23.5` base). Because the unified `pi` provider profile (35 fixed HTTPS:443 hosts and 37 forwarded env entries, including `QWEN_TOKEN_PLAN_`) was already verified against `earendil-works/pi` `v1.8.0` (`main`), upgrading `.version` to `1.8.0` is a clean, low-risk maintenance bump.

## What Changes

- Update `.version` in `hull-quartz` from `1.5.2` to `1.8.0` (passed to `Containerfile` as `PI_VERSION` by `agent/launcher.sh`).
- Update `agent/policies/default.json` metadata (`revision` to `pi-2026-12-07-v3`, `sources` tag to `v1.8.0`, and `tested.cli` to start with `1.8.0`), keeping all 35 fixed HTTPS:443 destinations unchanged.
- Update `tests/test_image_pins.py` and `tests/test_network_runtime.py` to read the expected Pi version dynamically from `.version` instead of hardcoding `'1.5.2'`.
- Update `docs/network-contract.md`, `docs/providers.md`, `docs/setup.md`, `CHANGELOG.md`, and `docs/validation.md` to reference Pi `1.8.0`.
- Keep `Containerfile` (`node:22-bookworm-slim@sha256:be979e55…`, `OPENSPEC_VERSION=2.3.0`), `agent/profile.json`, `agent/launcher.sh`, `README.md`, and all shared `hull-core` files unchanged.

## Capabilities

### New Capabilities

<!-- None. -->

### Modified Capabilities

<!-- None. No spec-level behavior changes: `hull-quartz` specs are already version-agnostic and the unified `pi` provider profile already covers Pi `1.8.0`. This change sets `skip_specs: true` in `.openspec.yaml`. -->

## Impact

- **Affected repository:** `hull-quartz` only (`.version`, `agent/policies/default.json`, `tests/test_image_pins.py`, `tests/test_network_runtime.py`, `docs/network-contract.md`, `docs/providers.md`, `docs/setup.md`, `CHANGELOG.md`, `docs/validation.md`). Zero changes to `hull-core` or other wrappers.
- **Operational impact:** Because `.version` is a hashed build input and `agent/policies/default.json` changes revision (`pi-2026-12-07-v3`), existing local installations require an explicit maintenance rebuild (`HULL_QUARTZ_MAINTENANCE=1 ./hull-quartz.sh --hull-build`) and setup/requalification (`./hull-quartz.sh --hull-setup`).
- **Out of scope:** Changing the 35-host `pi` egress profile, `agent/profile.json`, `OPENSPEC_VERSION`, or any shared `hull-core` files.
