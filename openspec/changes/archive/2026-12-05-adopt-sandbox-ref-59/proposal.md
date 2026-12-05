# Proposal

## Why

Pi already has the `sandbox-ref-57` shared files on its active adoption branch. Moving to the next reference release brings the new sandbox and engine limits and lets operators choose among Pi's four providers during basic setup. The provider question must offer the same list as OpenCode, so Pi's provider methods change with it.

## What Changes

- Close and merge the completed `adopt-sandbox-ref-57` prerequisite, then adopt `sandbox-ref-59` from the reference code at `26137fb`.
- Enable `prompt_for_provider` in Pi's protected profile. Basic setup requires a first choice among Anthropic, OpenAI, OpenRouter and OpenCode Zen, the list OpenCode offers, in the same order. Reruns and desktop recovery offer a compatible saved choice.
- Align Pi's provider methods with OpenCode. Add the `opencode-zen` method, its protected policy profile and the `OPENCODE_API_KEY` credential. Remove the `gemini` method, its `gemini-api` profile and the forwarding of `GEMINI_API_KEY`.
- Set the default sandbox limits to 4 CPUs, 6 GiB and 1024 tasks. The private engine applies its derived limits to the engine and its nested containers.
- **BREAKING** An existing macOS machine with different requested CPU or memory needs manual replacement. Both setup modes ask for sizing on macOS and report the active guest capacity on Windows.
- **BREAKING** Gemini is no longer a Pi provider. Setup rejects saved preferences that chose `gemini` and stops without changes, so the operator removes them and sets up again. Provider sessions can no longer reach `generativelanguage.googleapis.com`.

## Capabilities

### New Capabilities

### Modified Capabilities

- `container-isolation` updates the sandbox resource defaults and default process fallback.
- `container-session` keeps the qualification scenarios tied to a budget override distinct from the new defaults.
- `container-setup` enables explicit Pi provider selection among OpenCode's four methods, compatible defaults, the matching credential guidance and updated sandbox budget answers.
- `macos-launcher` updates the capability introduced by the prerequisite adoption with both sizing prompts and manual replacement guidance.
- `network-egress` replaces the `gemini-api` base profile with `opencode-zen` and updates the hosts named in the residual exfiltration disclosure.
- `session-container-engine` derives and verifies engine-specific budgets.
- `shared-launcher` updates Pi's credential entries.
- `windows-launcher` reports WSL 2 machine capacity in either setup mode.

## Impact

The preview found ten changed shared files and five generated document updates once Pi reaches the `sandbox-ref-57` baseline on `main`. Pi's profile, setup tests, runtime budget tests and operator setup guidance also change. Pi's provider change touches its protected profile and default policy (a new revision), `agent/launcher.sh`, the provider cases of the wrapper, setup and network tests, the generated README and Windows guide, `docs/setup.md`, `docs/network-contract.md`, `AGENTS.md` and `CHANGELOG.md`. No shared file changes. The OpenCode Zen host must be confirmed on the pinned Pi version.
