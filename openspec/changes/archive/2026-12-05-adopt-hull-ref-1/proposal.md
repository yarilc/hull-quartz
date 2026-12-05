# Proposal

## Why

The workspace change `rename-to-hull` renames the launcher family to hull, and `hull-core` released the renamed shared components as `hull-ref-1`. This wrapper, which runs Pi Coding Agent, becomes `hull-quartz`. It adopts that release and renames its own identity in the same change.

## What Changes

- Adopt `hull-ref-1` from `sandbox-ref-59` through `tools/propagate.py`: the shared files, the manifest (`hull-ref-1`, sibling `hull-core`), the rendered README and guides, and the parity cells.
- **BREAKING** Rename the wrapper's own identity:
  - entry scripts `hull-quartz.sh` and `hull-quartz.ps1`, command `hull-quartz`;
  - prefix `HULL_QUARTZ`, labels `io.hull-quartz`;
  - images `localhost/hull-quartz`, `-egress`, `-guard-toolchain` and `-engine`, and state `hull-quartz-egress`;
  - session home `/hull-home`;
  - the `HULL_QUARTZ_*` settings, which replace `PI_CONTAINER_*`, and `HULL_QUARTZ_NPM_CACHE_SIZE`, which replaces `PI_NPM_CACHE_SIZE`;
  - `identifiers` lead with `hull-quartz` and `hull_quartz`.
- Declare the harness (`Pi Coding Agent`, vendor `Earendil Works`) in the profile. The README renders the product title and the non-affiliation notice from it.
- Keep the Pi Coding Agent names that working with the harness requires: the `pi` command, `.pi`, `.agents`, Pi's own `PI_*` variables such as `PI_OFFLINE`, and the provider key variables, and the policy profiles and hosts.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

The renamed names in 107 requirements of these capabilities: `container-isolation`, `container-launcher`, `container-session`, `container-setup`, `dependency-mirror`, `host-ca-trust`, `macos-launcher`, `network-egress`, `runtime-image`, `session-container-engine`, `shared-launcher`, `toolchain-library`, `windows-installation`, `windows-launcher`, `workspace-mounts`.

## Impact

Profile, agent launcher part, entry scripts, `Containerfile`, docs, `AGENTS.md`, per-wrapper tests and specs. Existing installations, images and state under the old name stay untouched; the operator sets up `hull-quartz` afresh.
