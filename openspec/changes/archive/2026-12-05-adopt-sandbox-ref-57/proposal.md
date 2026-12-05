# Proposal

## Why

Pi pins `sandbox-ref-38` and is missing the reference's managed desktop launchers, host-backed desktop state, automatic managed qualification, and SELinux compatibility fixes. Adopt `sandbox-ref-57` in one jump so Pi uses the same shared baseline as the other updated wrappers.

## What Changes

- Adopt the tagged shared launcher, setup, network and test files and regenerate the user guides from the reference templates. Add the reference Darwin dispatch to the Pi Bash entry.
- **BREAKING** Use the dedicated `sandboxes` Podman Machine by default on Apple Silicon and Windows. Persist desktop Pi configuration, state, shared directories and preferences on the host. Existing guest-local credentials require an operator-managed transfer or fresh authentication.
- **BREAKING** Make `--container-setup` the basic guided path and provide `--container-advanced-setup` for explicit mode, identity and other advanced choices. Remove bundled toolchain and mirror catalogs and use explicit recipe/profile files.
- Qualify eligible managed restricted launches automatically, including SELinux-safe CA staging. Preserve Pi's separate Anthropic, OpenAI, Gemini and OpenRouter API-key profiles.
- Align Pi's own runtime fixtures with the reference adoption checklist and record wrapper-specific evidence and desktop follow-up.

## Capabilities

### New Capabilities

- `macos-launcher` covers the managed Apple Silicon entry, machine lifecycle, path forwarding and installed command.

### Modified Capabilities

- `shared-launcher` adds the thin Darwin dispatch.
- `container-isolation` covers desktop state sources and enforcing SELinux inputs.
- `container-session` covers automatic managed qualification and one retry after a confirmed released-name collision.
- `container-setup` covers the basic and advanced workflows, desktop recovery and SELinux setup.
- `dependency-mirror` uses operator-provided profiles and desktop host storage.
- `host-ca-trust` covers private read-only CA copies during builds, sessions and confined qualification.
- `network-egress` covers supported architectures, enforcing SELinux and evidence for managed qualification.
- `session-container-engine` covers SELinux labeling and managed engine qualification.
- `toolchain-library` covers explicit recipe files, host-backed recipe recovery and SELinux-aware operations.
- `windows-installation` covers machine prerequisites and setup from the installed copy.
- `windows-launcher` covers dedicated machine management, desktop host-state admission and managed qualification.

## Impact

The adoption updates shared code under `launcher/`, `network/`, `setup/` and `tests/`, Pi's thin entries and provider fixtures where required, the manifest, and user documentation. Pi CLI and image inputs remain pinned. Native and desktop runtime evidence is tracked per environment.
