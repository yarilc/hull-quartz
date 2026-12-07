# Design

## Context

See `proposal.md` for motivation and scope.

`hull-quartz` reads the pinned Pi version from the first line of `.version` and passes `--build-arg PI_VERSION=<version>` to `Containerfile`, which installs `@earendil-works/pi-coding-agent@${PI_VERSION}` via npm and verifies `test "$(pi --version)" = "${PI_VERSION}"`.

Verification performed on 2026-12-07 against npm (`https://registry.npmjs.org/@earendil-works/pi-coding-agent/1.8.0`) and `earendil-works/pi`:
- **Package:** `@earendil-works/pi-coding-agent@1.8.0` (`bin: {'pi': 'dist/bundle/cli.js'}`, `engines: {'node': '>=22.19.0'}` — compatible with the pinned `Node.js 22.23.5` base).
- **Provider catalog parity:** `earendil-works/pi` `v1.5.2` and `v1.8.0` (`main`) expose the exact same 43 `KnownProvider`s, 38 fixed-host providers, and 35 unique HTTPS:443 destinations already pinned in `agent/policies/default.json` and `agent/profile.json`. The 4 additional Qwen Token Plan env vars added in `v1.8.0` are already covered by `QWEN_TOKEN_PLAN_` in `agent/profile.json`.
- **Policy metadata constraint:** `network/policy.py` enforces `len(v) <= 120` on every value in `tested` (`cli`, `node`, `authentication`), and `tests/test_image_pins.py` verifies `policy_divergence` between `.version` and `agent/policies/default.json` `tested.cli`.

## Goals / Non-Goals

**Goals:**
- Bump `.version` to `1.8.0` and align `agent/policies/default.json` (`revision: "pi-2026-12-07-v3"`, `tested.cli` starting with `1.8.0`, `sources` pointing to `v1.8.0`).
- Remove hardcoded `'1.5.2'` literals from `tests/test_image_pins.py` and `tests/test_network_runtime.py` by reading `.version` dynamically.
- Keep `docs/network-contract.md`, `docs/providers.md`, `docs/setup.md`, `CHANGELOG.md`, and `docs/validation.md` aligned with Pi `1.8.0`.

**Non-Goals:**
- Changing `Containerfile` (it already consumes `PI_VERSION` from `.version`).
- Changing `agent/profile.json`, `agent/launcher.sh`, `README.md`, or any shared `hull-core` files.

## Decisions

### 1. Keep `Containerfile` untouched and drive the upgrade from `.version`
`hull-quartz` intentionally decouples the pinned Pi version into `.version`, which is hashed into `build-inputs-hash` and passed as `PI_VERSION`. Updating `.version` alone triggers stale-image detection and rebuilds cleanly without editing `Containerfile`.

### 2. Keep all 35 destinations in `agent/policies/default.json` unchanged
The unified `pi` profile was already verified against `earendil-works/pi` `v1.8.0` (`main`), so only the policy metadata (`revision`, `sources` tag, `tested.cli`) needs to advance to `pi-2026-12-07-v3` / `1.8.0`.

### 3. Read `.version` dynamically in tests
Replacing hardcoded `'1.5.2'` in `tests/test_image_pins.py:154` and `tests/test_network_runtime.py:368` with the value read from `.version` eliminates brittle version literals on future Pi bumps.

## Risks / Trade-offs

- **[Stale image and policy revision on existing installations]** Changing `.version` and `agent/policies/default.json` invalidates existing local `hull-quartz` images and protected policy copies. -> **Mitigation:** Expected maintenance behavior; rebuild with `HULL_QUARTZ_MAINTENANCE=1 ./hull-quartz.sh --hull-build` and re-run `./hull-quartz.sh --hull-setup` on the host.
- **[Live `pi --version` output format or startup behavior]** The `Containerfile` checks `test "$(pi --version)" = "${PI_VERSION}"` during the host build. -> **Mitigation:** Confirmed `1.8.0` on npm; host rebuild + live Pi smoke test will verify it directly before archiving.

## Migration Plan

1. Update `.version` from `1.5.2` to `1.8.0`.
2. Update `agent/policies/default.json` (`revision`, `sources` tag `v1.8.0`, `tested.cli` <= 120 chars).
3. Update `tests/test_image_pins.py` and `tests/test_network_runtime.py` to derive expected version from `.version`.
4. Update `docs/network-contract.md`, `docs/providers.md`, `docs/setup.md`, `CHANGELOG.md`, and `docs/validation.md`.
5. Run credential-free test suites (`tests.test_image_pins`, `tests.test_network_policy`, `tests.test_agent_profile`, `tests.test_alignment`, `tests.test_reference_copy`, `render_docs.py --check`, `openspec validate upgrade-pi-1-8-0 --strict`).
6. On the host, rebuild `localhost/hull-quartz:latest` under `HULL_QUARTZ_MAINTENANCE=1`, re-run `./hull-quartz.sh --hull-setup`, and verify `pi --version` = `1.8.0`.
7. **Rollback:** Revert `.version` and `agent/policies/default.json` back to `1.5.2` and rebuild under `HULL_QUARTZ_MAINTENANCE=1`.
