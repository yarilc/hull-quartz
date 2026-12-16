# Proposal

## Why

`hull-core` released `hull-ref-18` (merge commit `93259e4`). Since `hull-ref-17`, it completed the four-class storage program:

- `storage-classes-foundation` separates session storage into `persistent` (host), `cache` (native Linux guest, isolated per canonical project and state scope at `/hull-cache`, `HULL_CACHE_DIR`), `scratch` (native Linux guest, per session and crash-reconciled, at `/hull-scratch`, `HULL_SCRATCH_DIR`, and the ephemeral `/hull-home`), and bounded `memory` `tmpfs` (`/tmp` 128 MiB, `/var/tmp` 64 MiB, `/run` 32 MiB). It adds the profile fields `native.cache_dirs` and `native.scratch_dirs`, isolated-mode `.cache` and `.npm` guest overlays, and the centralized read-only `<P>_AGENTS_DIR=1` opt-in.
- `trusted-mirror-cache` backs the egress proxy cache on native Linux guest storage, mounted only in the proxy container.
- `guest-storage-hygiene` adds `--hull-cache list|prune` (`setup/cache.py`) and launcher-only cache metadata outside container mounts.

The tag's family path table lists `hull-quartz` with no shared, guest cache or guest scratch directory and no `agent_mounts` destination. Pi's writable `.agents` share, its read-only host `~/.gitconfig` opt-in and its `/hull-home/.npm` `tmpfs` are what `tools/propagate.py` reports as migrations: the core now owns `/hull-home/.agents` (read-only, opt-in), the host Git configuration can carry credentials, and an `agent_mounts` npm `tmpfs` would collide with the core's isolated-mode `/hull-home/.npm` guest cache overlay.

## What Changes

- Adopt `hull-ref-18` from `hull-ref-17` with `tools/propagate.py`. It copies the shared files, adds `setup/cache.py`, `tests/test_cache.py` and the fixture `help/cache.txt` files, updates `tests/test_reference_copy.py`, and re-renders `README.md`, `docs/{linux,macos,windows,mirrors,security,toolchains}.md` and `help/{main,cache}.txt`.
- **BREAKING:** Remove `.agents` from `native.shared_dirs` and drop `private_shared_dirs` in `agent/profile.json`; mirror it in `agent/launcher.sh` as `AGENT_SHARED_DIRS=()`, `AGENT_PRIVATE_SHARED_DIRS=0`, `AGENT_CACHE_DIRS=()` and `AGENT_SCRATCH_DIRS=()`. Global skills are mounted only read-only, by the core, with exact `HULL_QUARTZ_AGENTS_DIR=1`.
- **BREAKING:** Remove `pi_gitconfig`, `HULL_QUARTZ_GITCONFIG`, `HULL_QUARTZ_NPM_CACHE_SIZE` and `agent_mounts()` from `agent/launcher.sh`, and their lines from `agent/help.txt`. The host `~/.gitconfig` is never mounted; the npm cache lives in the guest-scratch home, or on the project's guest cache in isolated mode. `agent_validate` keeps only the `HULL_QUARTZ_PROVIDER` check.
- Update `agent/readme-notes.md`, `docs/setup.md` (the reference's SELinux labeling paragraph, the optional read-only `shared/.agents`, no `HULL_QUARTZ_NPM_CACHE_SIZE` forwarding note), `SECURITY.md`, `AGENTS.md` and `docs/network-contract.md`.
- Update `tests/test_wrapper.py` (no host gitconfig even with `HULL_QUARTZ_GITCONFIG=1`, no npm `tmpfs`, isolated `/hull-home/.npm` on the guest cache, the core's `ro,nosuid,nodev` `.agents` mount, guest storage kept off host shares as the reference's test does) and `tests/test_runtime.py` (`tmpfs` 128/64/32 MiB, the non-`tmpfs` guest-scratch home, absent `.gitconfig`, read-only `.agents` opt-in).
- Sync the wrapper specifications with the reference, update `container-isolation`, `container-launcher`, `network-egress` and `shared-launcher` for Pi's storage, and add the `storage-classes` and `guest-cache-management` capabilities.

## Capabilities

### New Capabilities

- `storage-classes`: the four storage classes, project- and state-scoped guest cache, per-session guest scratch with crash reconciliation, profile guest cache and scratch directories, the read-only global skills opt-in, the trusted mirror cache and launcher-only cache metadata.
- `guest-cache-management`: the `--hull-cache list|prune` host command.

### Modified Capabilities

- `container-isolation`: `Ephemeral home disables image copy-up` and `Launch inputs on SELinux hosts` follow the reference; `Private writable persistent state`, `Read-only persistent state remains available`, `Explicit bounded ephemeral storage`, `Dedicated container home`, `Isolated persistent state option`, `Engine-provided device mounts allow pseudo-terminals` and `Exposure controls are documented` follow Pi's storage; `Host Git configuration requires exact opt-in` is replaced by `Host Git configuration is never mounted`.
- `container-launcher`: `Retained runtime and secret controls` and `Common variable names` drop the gitconfig and npm cache settings and name `HULL_QUARTZ_AGENTS_DIR`.
- `container-setup`: `Protected complete installation`, `Setup labels wrapper-owned directories on SELinux hosts` and `Persistent non-secret managed launch preferences` follow the reference.
- `dependency-mirror`: `Bounded mirror cache` follows the reference; `Bounded metadata rewrite concurrency and strict route/header parsing` is added.
- `macos-launcher`: `Protected managed installation in the guest`, `Workspace mapping and entry protection`, `Host data directory handoff on macOS` and `Local machine selection` follow the reference.
- `network-egress`: `Single protected agent profile` lists the new profile fields; `External Unix endpoints are denied` names the opted-in global skills directory; `Qualification preflight resolves host-backed state and guest storage` is added.
- `shared-launcher`: `Pi agent launcher part` drops `agent_mounts` and the removed variables; `Bounded agent hooks` follows the reference; `Pi npm cache from the agent part` is removed; `Guest storage in the shared core` is added.
- `windows-launcher`: `Host-verified Windows NTFS sandbox data directory` and `Windows management command help` follow the reference.

## Impact

- **Changed by tag:** the shared `launcher/`, `network/`, `setup/` and test files listed by the propagation plan, `tests/test_reference_copy.py`, the rendered guides and help, and the new `setup/cache.py`, `tests/test_cache.py` and fixture `help/cache.txt` files.
- **Changed locally:** `agent/profile.json`, `agent/launcher.sh`, `agent/help.txt`, `agent/readme-notes.md`, `AGENTS.md`, `SECURITY.md`, `docs/setup.md`, `docs/network-contract.md`, `docs/validation.md`, `tests/test_wrapper.py`, `tests/test_runtime.py` and `openspec/specs/`.
- Existing users who relied on global skills set `HULL_QUARTZ_AGENTS_DIR=1`; the skills are then read-only, so Pi can no longer write into `~/.agents`. Users who relied on `HULL_QUARTZ_GITCONFIG=1` keep a repository's Git identity in its `.git/config`. `HULL_QUARTZ_NPM_CACHE_SIZE` has no effect. Existing host `~/.agents` and `~/.gitconfig` stay untouched.
- Sessions keep the ephemeral home on per-session guest scratch instead of RAM, and the temporary `tmpfs` mounts shrink to 128, 64 and 32 MiB.
