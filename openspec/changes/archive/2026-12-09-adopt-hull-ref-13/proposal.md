# Proposal

## Why

`hull-core` tagged `hull-ref-13` (`48971b7`). The wrapper's shared launcher,
network and setup files must move to that tag together with the reference
manifest, rendered guides and parity cells. The release adds per-project egress
ACLs (`--hull-acl`, `hull-fetch`), a session traffic log (`--hull-netlog`),
schema 3 toolchain recipes with persistent state, and a new common help layout.
It also removes `agent_help` from the agent part: each wrapper keeps its own
help as static text instead.

Two migrations are wrapper-owned and must land in the same change. OpenSpec is
no longer a pinned input of the runtime image; it comes from the operator
toolchain library. The agent-specific help text must move verbatim from the
`agent_help` hook into `agent/help.txt` before the help files are re-rendered.

## What Changes

- Adopt `hull-ref-13` from `hull-ref-12` with `tools/propagate.py`: copy the
  changed and added shared files, move `tests/test_reference_copy.py` to the
  tag, update the tag and commit references, and re-render the guides and help.
- Move the `HULL_QUARTZ_*` help text from the `agent_help` hook in
  `agent/launcher.sh` to the static `agent/help.txt`, remove the hook and render
  `help/` again with `tools/render_docs.py --target . --tag hull-ref-13`.
- Remove the bundled OpenSpec package from `Containerfile` (`ARG
  OPENSPEC_VERSION`, its npm install and its build-time version check). Keep the
  digest-pinned base, the Debian HTTPS bootstrap, the package list and the Pi
  npm install. Update `tests/test_image_pins.py` and `tests/test_runtime.py` to
  assert that `openspec` is absent; this checkout has no `tests/image-smoke.sh`.
- Refresh hand-written lists made stale by the adoption: the hook count and
  image description in `AGENTS.md`, the help location in `CONTRIBUTING.md` and
  `docs/network-contract.md`, and an Unreleased `CHANGELOG.md` entry.
- Run the propagation checklist in the working session and record every result,
  unavailable check and follow-up in `docs/validation.md`.

## Capabilities

### New Capabilities

None. The reference-only capabilities (`project-egress-acl`,
`egress-traffic-log`, `wrapper-help`, `toolchain-state`, `reference-propagation`)
are not part of this wrapper's spec set; the adopted shared code and the
rendered guides carry their behavior here.

### Modified Capabilities

- `container-isolation`: the ephemeral home disables image copy-up.
- `dependency-mirror`: approved read-only routes include active project ACL
  `web` routes.
- `macos-launcher`: help without a machine and help for every management command.
- `runtime-image`: OpenSpec is not an image input; only Pi is installed with npm.
- `shared-launcher`: bounded hooks, static agent help text and the toolchain
  check for PowerShell analysis.
- `toolchain-library`: schema 3 recipes, `check` before `add` and state in saved
  recipes.
- `windows-launcher`: help without a machine and management-command help.

## Impact

Shared launcher/network/setup files and fixtures, the wrapper's `Containerfile`,
`agent/help.txt`, `agent/launcher.sh`, wrapper-owned tests, rendered docs,
`CHANGELOG.md`, `docs/validation.md` and the main specs after the archive.

**BREAKING:** images rebuilt from this checkout no longer contain the OpenSpec
CLI and sessions no longer share the host's `~/.config/openspec`. Operators who
use OpenSpec add the `openspec-toolchain` toolchain and copy a configuration by
hand when wanted.
