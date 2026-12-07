# Tasks

## 1. Unified `pi` profile, default policy, and launcher part

- [x] 1.1 Update `agent/profile.json` to replace the four `auth` methods (`anthropic`, `openai`, `openrouter`, `opencode-zen`) with the single `pi` method (`policy_profile: "pi"`, `login_args: []`, no `credential_env`, `prompt_for_provider: false`), populate its 35 verified fixed HTTPS:443 hosts, expand `native.protected_env` to cover all Pi provider variables/prefixes (33 entries), and declare `native.forwarded_env` (37 entries) for macOS/Windows launchers. Verify schema validity with `python3 -I -c "import network.agent_profile as ap; p = ap.load(); assert list(p.auth) == ['pi'] and len(p.auth['pi']['hosts']) == 35 and p.auth['pi']['login_args'] == [] and not p.prompt_for_provider"`.
- [x] 1.2 Update `agent/policies/default.json` to replace the four base profiles with the single `pi` profile containing all 35 HTTPS:443 destinations, bump `revision` to `pi-2026-12-07-v2`, set `source_date` to `2026-12-07`, and update `sources` to the canonical `earendil-works/pi` documentation and catalog URLs. Verify with `python3 -I -c "import network.agent_profile as ap, network.policy as pol; p = ap.load(); pol.load('agent/policies/default.json', p.policy_rules())"`.
- [x] 1.3 Update `agent/launcher.sh` to align `AGENT_CREDENTIALS=(pi=)` and `AGENT_POLICY_HOSTS=("pi=...")`, add `pi_provider_names()`, `HULL_QUARTZ_PROVIDER` validation in `agent_validate()`, and `agent_environment()` forwarding the selected provider's variable set in `provider` and `unrestricted` modes (forwarding `OPENAI_BASE_URL` and `AZURE_OPENAI_BASE_URL` only in `unrestricted` mode, and nothing in `offline`/`mirror`), and update `agent_help()` to document `HULL_QUARTZ_PROVIDER`, `/login`, `HULL_QUARTZ_ENV_VARS`, and `docs/providers.md`. Verify with `bash -n hull-quartz.sh agent/launcher.sh` and `python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile`.

## 2. Provider catalog and documentation

- [x] 2.1 Create `docs/providers.md` (mirroring `hull-slate/docs/providers.md`) listing all 38 supported fixed-host Pi providers across the 35 enabled HTTPS:443 hosts (provider name, Pi provider ID, enabled host, credential variable(s), `HULL_QUARTZ_PROVIDER` value), authentication methods (`/login` in Pi, `HULL_QUARTZ_ENV_VARS`, `HULL_QUARTZ_PROVIDER`, and desktop `native.forwarded_env`), and excluded providers (dynamic-host cloud providers Amazon Bedrock, Azure OpenAI, Google Vertex AI; OAuth/subscription providers GitHub Copilot, OpenAI Codex; and local inference servers) with custom-policy (`HULL_QUARTZ_NETWORK_POLICY`) guidance. Verify every host in `agent/policies/default.json` appears in `docs/providers.md`.
- [x] 2.2 Update `agent/readme-notes.md`, `docs/network-contract.md`, and `AGENTS.md` to reference the unified `pi` profile, `HULL_QUARTZ_PROVIDER`, and `docs/providers.md`, and re-render `README.md` with `python3 -I ../hull-core/tools/render_docs.py --target . --tag hull-ref-5`. Verify with `python3 -I ../hull-core/tools/render_docs.py --target . --tag hull-ref-5 --check` and `git diff --check`.

## 3. Agent test adaptation

- [x] 3.1 Update `tests/test_wrapper.py` and `tests/test_setup_wrapper.py` for the single `pi` profile (`AGENT_CREDENTIALS=(pi=)`, `login_args: []`, no multi-provider prompt in basic setup, legacy auth choice migration on setup rerun, `HULL_QUARTZ_PROVIDER` in `provider` and `unrestricted` modes, `OPENAI_BASE_URL`/`AZURE_OPENAI_BASE_URL` omitted in `provider` mode, no reserved per-profile API keys in `provider` mode, and `offline`/`mirror` forwarding nothing). Verify with `python3 -B -m unittest tests.test_setup_wrapper tests.test_wrapper tests.test_image_pins`.
- [x] 3.2 Update `tests/test_network_runtime.py` and `tests/test_setup_runtime.py` to select the `pi` profile (replacing `anthropic-api`, `openai-api`, `openrouter-api`, `opencode-zen`) and check the updated policy revision `pi-2026-12-07-v2`, single-profile basic setup flow, and interactive sign-in guidance. Verify syntax with `python3 -m py_compile tests/test_network_runtime.py tests/test_setup_runtime.py`.

## 4. End-to-end verification and validation record

- [x] 4.1 Run parallel Gemini Hydrogen verification suites (`tests.test_reference_copy`, `tests.test_alignment`, `tests.test_agent_profile`, `tests.test_image_pins`, `tests.test_setup_wrapper`, `tests.test_wrapper`, `tests.test_network_policy`, `../hull-core/tools/legacy-names.py .`, `../hull-core/tools/render_docs.py --target . --tag hull-ref-5 --check`, `bash -n`, `git diff --check`, and `openspec validate unify-pi-provider-profile --strict`), plus ShellCheck/PowerShell or container runtime checks where available in the host environment.
- [x] 4.2 Record the unified `pi` profile inventory (35 hosts / 38 providers), executed test outcomes, and any environment-unavailable follow-up checks in `docs/validation.md`, and confirm zero leftover containers or volumes.

## Workflow follow-up

- Re-run `./hull-quartz.sh --hull-setup` on existing developer machines to migrate saved setups from the old per-provider profiles to `pi`.
- Sync delta specs and archive `unify-pi-provider-profile` after review requirements are satisfied.
- Rebuild `localhost/hull-quartz:latest` and run live containerized runtime/network checks on a host with full container-build access.
