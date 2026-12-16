# Design

## Decisions

1. **Shared code stays byte-identical to `hull-ref-18`:**
   - `python3 -I tools/propagate.py --apply ../hull-quartz hull-ref-17 hull-ref-18` creates `adopt-hull-ref-18`, copies the shared files, adds `setup/cache.py`, `tests/test_cache.py` and the fixture `help/cache.txt` files, updates the manifest at commit `93259e4`, and re-renders the guides and help.
   - The tag already carries the corrected shared `tests/test_alignment.py` (see the reference record), so the triad runs against the final tag.
2. **Pi declares no shared, guest cache or guest scratch directory:**
   - `.agents` leaves `native.shared_dirs`, so the profile has an empty list and drops `private_shared_dirs`; `.pi` stays the private configuration home. The values match the `hull-quartz` entry of the tag's `setup/family-paths.json`.
   - Global skills come only from the core's opt-in: for the exact `HULL_QUARTZ_AGENTS_DIR=1`, the core resolves `~/.agents` (or `<host_root>/shared/.agents` on Podman Machine hosts), refuses a missing or inaccessible directory before any engine query, and mounts it `ro,nosuid,nodev`. Pi's extensions in `~/.pi` stay writable, so `SECURITY.md` keeps that persistence note for `.pi` alone.
   - `.npm` needs no profile entry: in shared and read-only state modes it is part of the guest-scratch `/hull-home`, and with `HULL_QUARTZ_STATE_DIR` the core overlays `/hull-home/.npm` and `/hull-home/.cache` from the project's guest cache.
3. **The agent part loses its mounts and two settings:**
   - `pi_gitconfig`, `agent_mounts`, and the gitconfig and npm size checks of `agent_validate` go; `agent_validate` keeps the `HULL_QUARTZ_PROVIDER` check. `HULL_QUARTZ_GITCONFIG` and `HULL_QUARTZ_NPM_CACHE_SIZE` have no effect and produce no notice, like the wrapper's earlier names.
   - `agent/help.txt` drops their lines; the rendered `help/main.txt` lists `HULL_QUARTZ_AGENTS_DIR` once, among the common variables.
   - `migration_notes()` of `tools/propagate.py` returns `[]` after the change.
4. **Wrapper-owned guides and tests follow the migration:**
   - `agent/readme-notes.md`, `docs/setup.md`, `SECURITY.md`, `AGENTS.md` and `docs/network-contract.md` describe the read-only skills opt-in, the absent host gitconfig, the npm cache in guest storage and the new `tmpfs` sizes. `docs/setup.md` takes the reference's SELinux labeling paragraph and drops the Windows forwarding note for the removed size variable.
   - `tests/test_wrapper.py` replaces the gitconfig and npm `tmpfs` cases: no gitconfig argument for any `HULL_QUARTZ_GITCONFIG` value (with or without a file), no npm `tmpfs` or bind in shared mode, a single isolated `/hull-home/.npm` from the guest project cache (`home-npm`, `noexec`), the exact `.agents` opt-in mounted `ro,nosuid,nodev` in shared and isolated state, and a refusal before the engine for a missing skills directory. Like the reference's tests, it points `XDG_CACHE_HOME` and `XDG_STATE_HOME` at a native temporary directory when its base lies on a host share, ignores per-session scratch paths when comparing engine arguments, and clears both variables for the qualification probe so its guest storage stays below the fixture home.
   - `tests/test_runtime.py` checks the 128/64/32 MiB `tmpfs` mounts, a non-`tmpfs` `noexec` home without a separate npm mount, an isolated npm cache that does not land in the state directory, an absent `.gitconfig` even with the former opt-in, and the read-only `.agents` opt-in.
5. **Delta specs merge the reference changes into the wrapper's requirements:**
   - Each requirement that `storage-classes-foundation`, `trusted-mirror-cache` or `guest-storage-hygiene` touched is merged three ways: base is the reference at `hull-ref-17`, ours is this wrapper, theirs is the reference at `hull-ref-18`. This wrapper rewrote several shared requirements in its own words, so most merges conflict; each conflict keeps the wrapper's wording and adds the reference's storage change, or takes the reference text where the wrapper only differed in blank lines.
   - The Pi-specific requirements of `container-isolation`, `container-launcher`, `network-egress` and `shared-launcher` are edited by hand. `Host Git configuration requires exact opt-in` and `Pi npm cache from the agent part` are removed with a reason and migration; `Host Git configuration is never mounted` and `Guest storage in the shared core` are added.
   - The new `storage-classes` and `guest-cache-management` specs copy the reference's requirements, and `storage-classes` keeps the reference's `<P>` placeholder for the variable prefix, explained in its Purpose. `windows-launcher` already defines the placeholder; elsewhere `<P>_` becomes `HULL_QUARTZ_`.
   - Delta specs start with `# Spec Delta` and keep blank lines around headings and lists, as this repository's guide requires.
6. **Session-limited checks and packaging dry-run:**
   - `localhost/hull-quartz:latest` is absent in this session, so the runner modes are probed and recorded as unavailable. The reference's `hull-ref-18` record holds the shared fixture evidence.
   - `tests/test_wrapper.py` also runs in `localhost/docgen:1.0.0` with `HULL_TEST_TMPDIR` on the container's native root filesystem, where the provider cases are not blocked by the session's `AF_UNIX` denial and the qualification probe's guest storage is native. The wrapper's `main` at `hull-ref-17` runs the same way as the baseline.
   - Because shipped guides and help change, the CI-equivalent release packaging dry-run (`--verify-archives`) runs on the adoption commit.
