# Proposal

## Why

Pi users expect to configure and switch across the many model providers Pi supports rather than being locked into one of four single-host profiles (`anthropic-api`, `openai-api`, `openrouter-api`, `opencode-zen`) chosen at setup time. Unifying `hull-quartz`'s shipped provider profile into a single `pi` profile that covers all 38 fixed-host HTTPS:443 providers (35 unique hosts) compatible with `hull-quartz`'s egress architecture — mirroring `hull-slate`'s unified `opencode` strategy — removes setup friction and enables multi-provider workflows inside provider mode while keeping `hull-core` untouched.

## What Changes

- **BREAKING** Replace the four separate authentication/policy profiles (`anthropic`/`anthropic-api`, `openai`/`openai-api`, `openrouter`/`openrouter-api`, `opencode-zen`/`opencode-zen`) in `agent/profile.json`, `agent/policies/default.json`, and `agent/launcher.sh` with a single `pi` profile (`policy_profile: "pi"`, `login_args: []` for interactive `/login` inside Pi, no fixed `credential_env`, `prompt_for_provider: false`).
- Populate the `pi` profile with **35 verified fixed-host HTTPS:443 destinations** covering all 38 fixed-host built-in Pi providers from `earendil-works/pi` (`packages/coding-agent/docs/providers.md`, `packages/ai/src/env-api-keys.ts`, and `packages/ai/catalog/providers/`): Anthropic, Ant Ling, OpenAI, DeepSeek, NVIDIA NIM, Google Gemini, Mistral, Groq, Cerebras, xAI, OpenRouter, Vercel AI Gateway, ZAI Coding Plan (Global & China), OpenCode Zen & Go, Radius, TypeSafe, Hugging Face, Fireworks, Together AI, Baseten, Kimi For Coding, Meta, MiniMax (Global & China), Moonshot AI (Global & China), Qwen Token Plan (Team & Individual, Global & China), Xiaomi MiMo (Standard & Token Plans CN/AMS/SGP), Cloudflare Workers AI, and Cloudflare AI Gateway.
- Expand `native.protected_env` (33 entries) and declare `native.forwarded_env` (37 entries, honoring the `hull-ref-4` macOS/Windows forwarding contract) in `agent/profile.json` so toolchains cannot overwrite provider credentials and desktop launchers forward native Pi and provider API-key variables cleanly.
- Because the single `pi` profile declares no fixed `credential_env`, `launcher/core.sh` no longer reserves other profiles' API-key environment variables; users authenticate any of the supported providers via Pi's interactive `/login` (stored in `~/.pi/agent/auth.json`), `HULL_QUARTZ_ENV_VARS`, or the new `HULL_QUARTZ_PROVIDER` shorthand (mirroring `HULL_SLATE_PROVIDER` across `provider` and `unrestricted` modes, with `OPENAI_BASE_URL` and `AZURE_OPENAI_BASE_URL` restricted to `unrestricted` mode and no provider variables forwarded in `offline`/`mirror` modes).
- Add a dedicated documentation page `docs/providers.md` listing all 38 supported fixed-host providers (35 unique HTTPS:443 hosts), their Pi provider IDs, their credential environment variables, authentication methods, and excluded providers (dynamic-host cloud providers Amazon Bedrock, Azure OpenAI, Google Vertex AI; OAuth/subscription providers GitHub Copilot and OpenAI Codex; and local inference servers) with custom-policy (`HULL_QUARTZ_NETWORK_POLICY`) guidance; link it from `README.md`, `agent/readme-notes.md`, and `docs/network-contract.md`.
- Update `hull-quartz`-specific wrapper, setup, and network-runtime tests to reflect the unified `pi` profile, keeping `.version` pinned at `1.5.2` and all shared `hull-core` files unchanged.
- Local inference servers (Ollama, LM Studio, llama.cpp, LiteLLM) remain out of scope for this change.

## Capabilities

### New Capabilities

### Modified Capabilities
- `network-egress`: Replace the four separate base Pi provider profiles with the single `pi` profile covering the 35 fixed-host HTTPS:443 destinations (38 built-in Pi providers), and document the supported provider inventory in `docs/providers.md`.
- `shared-launcher`: Update `agent/launcher.sh` profile data (`AGENT_CREDENTIALS=(pi=)`, `AGENT_POLICY_HOSTS`), add `agent_environment`, update `agent_validate` and `agent_help` for `HULL_QUARTZ_PROVIDER` and the unified `pi` profile.
- `container-isolation`: Add `HULL_QUARTZ_PROVIDER` forwarding rules and provider-catalog documentation requirements matching `hull-slate`.
- `container-setup`: Update `Basic setup questions and defaults` and `Provider selection in basic setup` so basic setup selects the single `pi` profile without a multi-provider selection prompt and offers interactive sign-in via `login_args: []`.

## Impact

- Per-agent files in `hull-quartz` only: `agent/profile.json`, `agent/policies/default.json`, `agent/launcher.sh`, `agent/readme-notes.md`, `README.md`, `docs/providers.md` (new), `docs/network-contract.md`, `docs/validation.md`, `AGENTS.md`, and `hull-quartz`-specific tests (`tests/test_wrapper.py`, `tests/test_setup_wrapper.py`, `tests/test_network_runtime.py`, `tests/test_setup_runtime.py`).
- Zero changes to shared `hull-core` files (`launcher/`, `network/`, `setup/`, `tests/test_reference_copy.py`, `tests/test_alignment.py`) and zero changes to `.version` (`1.5.2`) or `Containerfile`.
- Existing local `hull-quartz` setups referencing `anthropic`, `openai`, `openrouter`, or `opencode-zen` are gracefully migrated on `./hull-quartz.sh --hull-setup` (using the `hull-ref-3` obsolete-auth migration in `setup/common.py`) to adopt the single `pi` profile.
