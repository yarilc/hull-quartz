# Tasks

## 1. Bump `.version` and align policy metadata

- [x] 1.1 Update `.version` in `hull-quartz` from `1.5.2` to `1.8.0` and update `agent/policies/default.json` (`revision` to `pi-2026-12-07-v3`, `sources` `env-api-keys.ts` tag to `v1.8.0`, and `tested.cli` starting with `1.8.0` within the 120-character limit), keeping all 35 fixed HTTPS:443 destinations unchanged. Verify with `git diff -- .version agent/policies/default.json`.
- [x] 1.2 Update `tests/test_image_pins.py` and `tests/test_network_runtime.py` to read the expected Pi version dynamically from `.version` instead of hardcoding `'1.5.2'`. Verify with `python3 -B -m unittest tests.test_image_pins tests.test_network_policy tests.test_agent_profile tests.test_alignment tests.test_reference_copy`, `python3 -B -m py_compile tests/test_network_runtime.py`, and `git grep "1\.5\.2" tests/`.

## 2. Update documentation and validation record

- [x] 2.1 Update `docs/network-contract.md`, `docs/providers.md`, `docs/setup.md`, and `CHANGELOG.md` to reference Pi `1.8.0` and policy revision `pi-2026-12-07-v3`. Verify `python3 -B ../hull-core/tools/render_docs.py --target . --tag hull-ref-5 --check` passes.
- [x] 2.2 Add a dated (`2026-12-07`) entry in `docs/validation.md` recording the Pi `1.8.0` bump, npm package verification, credential-free test results, and host-side maintenance build / live smoke-test follow-up. Verify `git diff --check` and `openspec validate upgrade-pi-1-8-0 --strict`.
