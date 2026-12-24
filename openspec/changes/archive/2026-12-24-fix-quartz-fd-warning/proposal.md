# Proposal

## Why

The pinned Pi CLI looks for `fd` at startup, but the Quartz runtime image does not provide it. Restricted sessions correctly set `PI_OFFLINE=1`, so Pi cannot download the missing helper and instead prints `fd not found. Offline mode enabled` at startup in offline, mirror and provider sessions. `docs/validation.md` records the warning on Linux and on the macOS Podman Machine.

## What Changes

- Install Debian's `fd-find` package in the runtime image and expose its executable as `fd` on `PATH` during the image build.
- Add credential-free recipe checks and real-runtime coverage for command availability, basic `fd` operation and warning-free offline Pi startup.
- Document `fd` in the README's Pi session notes (`agent/readme-notes.md`, then the rendered `README.md`), the changelog and the validation record, while preserving the existing offline controls, network policy and pinned Pi release.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `container-session`: add "Pi finds fd in the image", the Pi-specific rule that the image provides `fd` without a runtime download.

The product capability `runtime-image` does not change. Its requirement "The runtime image provides the common toolset" keeps the reference's text and still holds, because the Quartz image installs a superset of that list.

## Impact

- `Containerfile`: Adds one Debian package and the command-name mapping to the existing image-build step.
- `tests/test_image_pins.py`, `tests/test_runtime.py` and `tests/test_network_runtime.py`: Cover the recipe, executable and affected startup behavior.
- `agent/readme-notes.md`, the rendered `README.md`, `CHANGELOG.md` and `docs/validation.md`: Record the tool, the user-visible fix and the verification evidence. `docs/security.md` is generated from the `hull-core` template and stays unchanged.
- No product spec, `openspec/reference-exceptions.json` entry, shared file or launcher hook changes. The `hull-ref-23` adoption therefore needs no spec or exception work for this change; merging first keeps that adoption's edit of `tests/test_runtime.py` on top of this one.
- Existing installations need an authorized image rebuild and the usual setup or qualification refresh; no state migration, launcher change or network-policy change is required.
