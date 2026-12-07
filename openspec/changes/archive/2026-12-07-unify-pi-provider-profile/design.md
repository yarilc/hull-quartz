# Design

## Context

See `proposal.md` for motivation. `hull-quartz` shares `launcher/core.sh`, `launcher/macos/entry.py`, `launcher/windows/core.ps1`, `network/agent_profile.py`, `network/policy.py`, `setup/setup.py`, `setup/common.py`, and `tests/test_alignment.py` unchanged from `hull-core` (`hull-ref-5`). Four existing `hull-core` capabilities govern this design:

1. `network/agent_profile.py` (since `hull-ref-4`) allows up to **128** fixed hosts per auth method (`1 <= len(hosts) <= 128`), up to **64** entries in `native.protected_env`, and up to **64** entries in `native.forwarded_env` (for macOS/Windows launchers).
2. `launcher/core.sh` maps each policy profile in `AGENT_CREDENTIALS` to at most one optional `credential_env` and reserves other profiles' `credential_env` names in `provider` mode.
3. `setup/setup.py` supports `"login_args": []` on an auth method to indicate interactive sign-in inside the agent session (Pi's `/login` slash command), offering interactive sign-in during setup and printing the interactive sign-in hint when skipped.
4. `setup/common.py` (since `hull-ref-3`) gracefully migrates saved obsolete authentication choices during setup reruns, letting existing `hull-quartz` installations migrate from the four old profiles to `pi`.

## Goals / Non-Goals

**Goals:**
- Provide a single `pi` authentication/policy profile in `hull-quartz` covering all **35 verified fixed-host HTTPS:443 destinations** (38 built-in Pi providers from `earendil-works/pi`, identical between pinned `v1.5.2` and `main`).
- Maintain full structural symmetry with `hull-slate`'s unified `opencode` profile (`agent/profile.json`, `agent/policies/default.json`, `agent/launcher.sh`, `docs/providers.md`, `agent/readme-notes.md`, `docs/network-contract.md`, and wrapper tests).
- Keep zero changes to shared `hull-core` files (`tests/test_reference_copy.py` and `tests/test_alignment.py` stay green) and keep `.version` pinned at `1.5.2`.
- Support all three authentication paths cleanly: interactive `/login` inside Pi (`~/.pi/agent/auth.json`, via `login_args: []`), explicit `HULL_QUARTZ_ENV_VARS`, and single-provider shorthand `HULL_QUARTZ_PROVIDER` across `provider` and `unrestricted` modes, plus desktop forwarding via `native.forwarded_env`.
- Ship a dedicated, maintainable `docs/providers.md` catalog of all 38 supported fixed-host providers (35 unique hosts), their credential variables, and excluded provider categories.

**Non-Goals:**
- Modifying `hull-core` or bumping Pi's pinned version in `.version` (`1.5.2` already declares all 43 `KnownProvider` entries).
- Supporting dynamic-host cloud providers (Amazon Bedrock, Azure OpenAI, Google Vertex AI), OAuth/subscription providers with browser callbacks or multi-host token exchanges (GitHub Copilot, OpenAI Codex), or local inference servers (Ollama, LM Studio, llama.cpp, LiteLLM) inside the base `pi` profile.

## Decisions

### 1. Single `pi` profile with 35 fixed HTTPS:443 hosts (38 built-in Pi providers)
Replace the four `auth` entries (`anthropic`, `openai`, `openrouter`, `opencode-zen`) in `agent/profile.json` and `agent/policies/default.json` with one entry `pi` (`policy_profile: "pi"`, `login_args: []`, `prompt_for_provider: false`, no `credential_env`).

- **Verified 35 unique fixed HTTPS:443 hosts** (extracted directly from `earendil-works/pi` `packages/ai/catalog/providers/*.ts`, `packages/ai/src/api/cloudflare.ts`, and `packages/ai/src/providers/radius-config.ts`):
  - **Big Labs & Core (8):** `api.anthropic.com`, `api.openai.com`, `generativelanguage.googleapis.com`, `api.x.ai`, `api.deepseek.com`, `api.mistral.ai`, `api.meta.ai`, `opencode.ai` (`opencode`, `opencode-go`)
  - **Gateways & Routers (6):** `openrouter.ai`, `ai-gateway.vercel.sh`, `router.huggingface.co`, `radius.pi.dev`, `api.cloudflare.com` (`cloudflare-workers-ai`), `gateway.ai.cloudflare.com` (`cloudflare-ai-gateway`)
  - **Inference Cloud & Classifiers (6):** `api.groq.com`, `api.cerebras.ai`, `api.fireworks.ai`, `api.together.ai`, `integrate.api.nvidia.com`, `inference.baseten.co`, `api.typesafe.ai` (7 hosts)
  - **Asia & Regional Token Plans (14):** `api.ant-ling.com`, `api.kimi.com`, `api.minimax.io`, `api.minimaxi.com`, `api.moonshot.ai`, `api.moonshot.cn`, `api.z.ai`, `open.bigmodel.cn`, `token-plan.maas.qwencloudapi.com` (`qwen-token-plan`, `qwen-token-plan-individual`), `token-plan.maas.qianwenaiapi.com` (`qwen-token-plan-cn`, `qwen-token-plan-individual-cn`), `api.xiaomimimo.com`, `token-plan-cn.xiaomimimo.com`, `token-plan-ams.xiaomimimo.com`, `token-plan-sgp.xiaomimimo.com`
- **Notably included:** Cloudflare Workers AI (`api.cloudflare.com`) and Cloudflare AI Gateway (`gateway.ai.cloudflare.com`) use fixed hostnames in Pi with account/gateway IDs in the URL path, so they fit the exact-host HTTPS:443 policy contract without wildcards. Also note Pi uses `api.together.ai` (not `api.together.xyz`).
- **Notably excluded (5 of 43 `KnownProvider`s + local servers):**
  - Dynamic-host cloud providers: `amazon-bedrock`, `azure`, `google-vertex`.
  - OAuth/subscription providers: `github-copilot`, `openai-codex`.
  - Local/on-prem inference servers: Ollama, LM Studio, llama.cpp, LiteLLM.
- **Alternatives considered:**
  - *Keep 4 separate profiles plus `pi`*: rejected for the same reason as `hull-slate` — keeping single-host `credential_env` entries would cause `core.sh`'s `reserved_name()` to block those API keys when `pi` is active, and forces a vendor choice during basic setup.
  - *Omit `login_args` on `auth.pi`*: rejected because without `login_args` and without `credential_env`, `setup/setup.py` prints no authentication prompt or next-step guidance; `"login_args": []` is the explicit `hull-core` convention for interactive in-agent sign-in (`/login` inside Pi).

### 2. Credential forwarding, `HULL_QUARTZ_PROVIDER`, and `native.protected_env` / `native.forwarded_env`
Because `auth.pi` omits `credential_env`, `AGENT_CREDENTIALS=(pi=)` preserves `${#AGENT_CREDENTIALS[@]} == 1` (keeping `provider` as the default network mode in `launcher/core.sh`), while `reserved_name()` reserves zero provider API keys.
- **Interactive login**: Pi's `/login` stores credentials in `~/.pi/agent/auth.json` inside the private mounted `.pi` state directory.
- **Explicit forwarding**: `HULL_QUARTZ_ENV_VARS` can forward any provider API key(s) by name on Linux, macOS, and Windows.
- **Single-provider shorthand (`HULL_QUARTZ_PROVIDER`)**: Mirror `hull-slate`'s `opencode_provider_names()` with `pi_provider_names()` in `agent/launcher.sh`, validated in `agent_validate()` and applied in `agent_environment()` for `provider` and `unrestricted` modes only (`offline` and `mirror` forward no provider variable).
  - Covers all 38 fixed-host Pi provider IDs plus `amazon-bedrock`, `azure`, `google-vertex`, and `none` (default).
  - `OPENAI_BASE_URL` and `AZURE_OPENAI_BASE_URL` are forwarded **only** in `unrestricted` mode so restricted sessions cannot redirect traffic away from default hostnames.
  - Qwen Token Plan entries forward both the `v1.5.2` shared variable (`QWEN_TOKEN_PLAN_API_KEY` / `QWEN_TOKEN_PLAN_CN_API_KEY`) and the per-plan `main` variables (`QWEN_TOKEN_PLAN_{TEAM,INDIVIDUAL}{,_CN}_API_KEY`).
- **Protected & desktop-forwarded environment entries (`agent/profile.json`)**:
  - `native.protected_env` (33 entries, within the 64 cap) protects `PI_` and every provider variable/prefix (including `COPILOT_GITHUB_TOKEN`, `AWS_`, `AZURE_`, `GOOGLE_`, `GCLOUD_PROJECT`, `CLOUDFLARE_`, `QWEN_TOKEN_PLAN_`, `XIAOMI_`, `ZAI_`, `MINIMAX_`) from toolchain overrides.
  - `native.forwarded_env` (37 entries, within the 64 cap) enables macOS/Windows entry forwarding of `PI_` and the fixed-host provider API keys (while `AGENT_RESTRICTED_ENV` continues to enforce `PI_OFFLINE=1`, `PI_SKIP_VERSION_CHECK=1`, `PI_TELEMETRY=0` in restricted modes).
  - `identifiers` remains unchanged (`["hull-quartz", "hull_quartz", "anthropic", "openai", "openrouter", "opencode"]`) — intentionally omitting two-letter `"pi"` to avoid false positives in alignment checks.

### 3. Dedicated `docs/providers.md` and rendered `README.md`
Create `docs/providers.md` following the exact structure of `hull-slate/docs/providers.md`: summary of the unified `pi` profile (`pi-2026-12-07-v2`), security trade-off note, complete table of all 38 supported fixed-host providers (35 unique HTTPS:443 hosts, Pi provider ID, credential variable(s), `HULL_QUARTZ_PROVIDER` value), authentication methods (`/login`, `HULL_QUARTZ_ENV_VARS`, `HULL_QUARTZ_PROVIDER`), and excluded providers with custom-policy (`HULL_QUARTZ_NETWORK_POLICY`) guidance. Re-render `README.md` via `../hull-core/tools/render_docs.py` and link `docs/providers.md` from `agent/readme-notes.md`, `docs/network-contract.md`, and `agent_help()`.

## Risks / Trade-offs

- **[Broader provider-mode egress surface]** Allowing 35 inference hosts instead of 1 increases the set of reachable endpoints if a session is compromised → Document this trade-off clearly in `docs/network-contract.md` and `docs/providers.md`; operators requiring single-host isolation can supply a narrower `HULL_QUARTZ_NETWORK_POLICY`.
- **[Upstream host drift across 35 endpoints]** Any provider could change its API hostname in future Pi releases → Pin policy revision `pi-2026-12-07-v2` with source date and `earendil-works/pi` source URLs, and update `docs/providers.md` alongside `default.json` when bumping `.version`.
- **[Existing local setups referencing old profiles]** Installations previously configured with `anthropic`, `openai`, `openrouter`, or `opencode-zen` will encounter an obsolete auth choice → Rerun `./hull-quartz.sh --hull-setup`, which uses `setup/common.py`'s obsolete-auth migration (`hull-ref-3`) to adopt `pi` cleanly.
- **[Offline test environment for live image/runtime checks]** Live container runtime tests require `localhost/hull-quartz:latest` → Run all non-containerized unit, wrapper, setup-wrapper, alignment, policy, and static checks in parallel and record any unavailable live-container checks transparently in `docs/validation.md`.
