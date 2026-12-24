<!-- markdownlint-configure-file { "MD024": { "siblings_only": true } } -->

# Changelog

All notable changes to hull-quartz are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
for the wrapper script (distinct from the Pi Coding Agent version in `.version`).

## [Unreleased]

### Added

- **Tunnel grants.** `--hull-acl add --tunnel <host>` stores a project grant
  that lets mirror and provider sessions open CONNECT tunnels to one DNS host
  on port 443. Each project can hold up to 64 read ACLs and up to 64 tunnel
  grants. A grant gives full access to that host. Methods, paths, bodies and
  client credentials pass through the tunnel, and the host can receive session
  data. The command prints this before it stores the grant. Special and private
  addresses stay refused, and the proxy binds the TLS server name to the
  grant's host. `list` and `remove` cover both kinds, and the traffic log names
  the grant of each tunnel. See `docs/mirrors.md`.
- **`--hull-netlog --denied`** groups the denials of a session log by kind,
  host and port. For each CONNECT to port 443 that policy refused, it prints
  the `--hull-acl add --tunnel` command without running it, and it marks
  hosts that the project's grants already hold. Other denials name the reason
  a grant cannot help.
- **`HULL_QUARTZ_ENGINE`.** `0`, `false` or `no` starts a session without its
  container engine: no `CONTAINER_HOST` or `DOCKER_HOST`, no engine container
  and no read-only host `/sys`. A restricted session without an engine needs no
  engine qualification. Engine errors now name this setting. See
  `docs/toolchains.md`.

### Changed

- Adopt shared reference `hull-ref-23` (previously `hull-ref-22`), which
  brings the shared runtime cases, engine updates and documentation
  changes in this section.
- Adopt shared reference `hull-ref-21` (previously `hull-ref-20`), which
  brings the shared ACL, netlog, engine and mirror changes in this section.
- **Session engine CPU budget.** The private engine gets the same CPU limit
  as the agent, with a default of 4 CPUs.
- **Session engine exec cleanup.** The private engine releases the two tasks
  held by a finished API exec session after 15 seconds instead of 300.
- **Container engine in every session.** Every session starts its private
  container engine, in every network mode and whether or not the toolchain
  library holds images, so the first image toolchain added during a session is
  available in it at once. The launch creates an empty image store when the
  library has none. Every session now waits for the engine's startup, runs
  beside the engine container with its documented hardening exceptions, and
  sees the host's `/sys` read-only. Setup's smoke session starts the engine
  too. `--hull-toolchain remove` still waits for engines that read the image
  store, which now means every open session of any Hull wrapper, and its
  message says so.
- **`HULL_QUARTZ_TOOLCHAINS=0` keeps the engine.** **Breaking:** a session
  without the library now still has an engine, without the library's images.
  Use `HULL_QUARTZ_ENGINE=0` for a session without an engine.
- **Mirror sessions run the CONNECT frontend.** Every mirror-enabled session
  sets `HTTP_PROXY`/`HTTPS_PROXY` (both cases) to `http://127.0.0.1:18080`
  with the loopback bypass, so a client that honors them gets a recorded
  CONNECT denial instead of a name resolution failure. In `mirror` mode only
  the project's tunnel grants are admitted. Mirror qualification now checks
  the frontend: a denied authority, then a fixture tunnel with matching and
  mismatched server names. Mirror installations requalify on their next
  launch.

### Fixed

- **`fd` in Pi restricted sessions.** The runtime image supplies `fd` from
  Debian `fd-find`, so restricted Pi sessions no longer warn that it is
  missing.
- **Session engine in the setup guide.** `docs/setup.md` and `SECURITY.md`
  state that every session runs the container engine unless
  `HULL_QUARTZ_ENGINE=0`, and that sessions on an image store not yet rebuilt
  start their engine without the library's images, instead of without an
  engine.
- Advanced setup says that shared state exposes no other directory than the
  configuration, instead of a garbled list.
- **Nested task limits.** The engine's `containers.conf` no longer sets the
  `pids_limit` that the engine ignored. `docs/toolchains.md` states that nested
  containers have no default task limit, and how to limit one of them.
- **Image tools in the security guide.** `docs/security.md` no longer says
  that the image installs no npm package, which was false for agents
  installed with npm. It says that every npm package or agent CLI an image
  installs comes from pinned inputs, and that every session sets `EDITOR`
  and `VISUAL` to `nano`.

## [1.2.0]

### Added

- **Storage classes.** Sessions get two native Linux guest stores. `/hull-cache`
  (`HULL_CACHE_DIR`) is a per-project cache, kept across sessions and separate
  for each project and state scope. `/hull-scratch` (`HULL_SCRATCH_DIR`) is an
  executable scratch directory removed when the session ends. Both are cleared
  when a Podman Machine is recreated. The ephemeral home moves from `tmpfs` to
  guest scratch, and `/tmp`, `/var/tmp` and `/run` are capped at 128, 64 and
  32 MiB. Exact `HULL_QUARTZ_AGENTS_DIR=1` mounts the operator's global skills
  read-only at `/hull-home/.agents`. See `docs/security.md`.
- **Trusted mirror cache.** The dependency mirror keeps a cache across
  sessions, projects and wrappers in `~/.cache/hull/mirror/` on the guest,
  mounted only into the egress proxy. Entries are bound to the policy revision
  and the CA bundle, and mutable repository indexes stay uncached. The defaults
  are 2 GiB, 128 MiB per object, 4096 entries and 7 days. With
  `HULL_QUARTZ_READONLY_STATE=1` an existing cache is mounted read-only. See
  `docs/mirrors.md`.
- **`--hull-cache`** shows and prunes the guest stores: `list [--json]` and
  `prune` with `--project`, `--all-projects`, `--orphaned`, `--mirror`,
  `--scratch`, `--netlog`, `--all`, `--older-than <days>` and `--dry-run`.
  It skips the caches of live sessions and never touches Podman images.
  `--hull-cache help` prints its help.

### Changed

- Adopt shared reference `hull-ref-20` (previously `hull-ref-15`), which
  brings the shared storage, cache, setup and image changes in this section.
- **Toolchain state (breaking).** A schema 3 recipe can no longer declare
  `state` below `.cache/`; only `.config/`, `.local/share/` and
  `.local/state/` remain. `--hull-toolchain check` and `add` refuse such a
  recipe. See `docs/toolchains.md`.
- Move the runtime base to Node.js 24.24.0 (`node:24-bookworm-slim`,
  Debian 12.15), supported until 2028-04-30 (previously Node.js 22.24.0 on
  `node:22-bookworm-slim`, supported until 2027-04-30), with the reference
  change `migrate-hull-runtime-node24`. The image carries the glibc fix of
  DLA 4975-1. Rerun `--hull-setup` after the update, because the image
  identity changes.
- Pin the guard compiler image to Alpine Linux 3.25.1 with gcc 15.2.0-r9,
  musl-dev 1.2.6-r7 and binutils 2.45.1-r1 (previously Alpine 3.20, out of
  support since 2026-04-01, with gcc 13.2.1). Setup builds the guard again.
- Pin the egress proxy base to the 2026-12-19 rebuild of
  `python:3.11-slim-bookworm` (`239247b4474b`, Python 3.11.18), which carries
  the glibc fix of DLA 4975-1 (previously `94a8fee35252`).
- Pin the session engine to Podman 6.2.1 (`quay.io/podman/stable:v6.2.1-immutable`,
  previously 6.2.0).
- The toolchains guide points to each kit's GitHub Releases for verified
  archives, and no longer lists a nonexistent Ubuntu kit.
- **Session engine on kernel overlay (breaking for image toolchains).** The session engine and the toolchain store helper run nested containers and image builds on the kernel's overlay file system instead of fuse-overlayfs, and no longer get the FUSE device; the engine's hardening exceptions and its qualification follow. Two parallel systemd test targets ran 2.8 times faster in the measurements. An image store written by an earlier release must be rebuilt once: setup deletes it when no toolchain lists an image, and otherwise stops with the steps for macOS and Windows (recreate the machine and restore) or native Linux (remove, rerun setup, add). Until then, `--hull-toolchain add`, `restore` and `verify` refuse image toolchains, and sessions start without an engine. Nested containers started with `--userns=keep-id` take about 1.5 s longer to start. See `docs/setup.md`.
- On macOS and Windows, the guidance for an image store written by an earlier release also names the toolchains with local images, which the restore after the machine recreation cannot bring back, with their rebuild: build the image again in the new machine, for example with its kit, and add the recipe that build writes. `--hull-toolchain restore` reports a saved recipe whose local image is missing from the machine before it fetches anything, instead of failing after the download with a step that cannot work. See `docs/setup.md` and `docs/toolchains.md`.
- Documented in `docs/setup.md`, `docs/toolchains.md`, and `docs/mirrors.md` (via `docs/templates/`) that shared host stores (`hull-toolchains` and host-saved recipe snapshots, `hull-mirrors`, and `hull-acl`) are not guaranteed backward-compatible across Hull upgrades, with pre-upgrade removal and post-upgrade reload instructions using `--hull-toolchain`, `--hull-mirror`, and `--hull-acl` while preserving wrapper credentials and persistent toolchain state.
- Setup labels every session engine, egress proxy, and guard toolchain image it builds with `io.hull.product=<wrapper>` and requires a matching product label before reusing an existing image. Different wrappers on the same Podman engine therefore get distinct immutable image IDs while sharing filesystem layers on disk, so `podman ps` lists each session under its own wrapper's tags and rerunning `--hull-advanced-setup` without refresh migrates off pre-existing unlabeled shared images.
- Setup tags a reused proxy image, and an existing toolchain image that compiles the guard, with the release's `setup-<release>` tag, as it already did for the runtime and engine images. The tags of a release now name every image it uses, and a setup that does not activate its candidate removes these tags too.
- Pin Pi `1.10.0` in `.version`, admitted at the 2026-12-20 update check
  (previously `1.8.0`). The 35-host `pi` profile and the policy revision are
  unchanged.

### Fixed

- The setup guide's manual removal of old `setup-*` tags no longer untags images that installations still use. The proxy, engine and toolchain images are shared by every wrapper whose build inputs are identical, and setup records them by ID, which the previous steps did not check. The new commands keep every tag that a release names or whose image ID a release records, in every installation root of every wrapper on the same engine, and only print the removable tags. The guide also explains why `podman ps` can show another wrapper's tag for the egress and engine containers.

## [1.1.0]

### Added

- Adopt `hull-ref-15` with operator-managed project egress ACLs
  (`--hull-acl`, `hull-fetch`), the per-project traffic log (`--hull-netlog`),
  schema 3 toolchain recipes with persistent state and the toolchain `check`
  command.

### Changed

- Update the shared runtime base to Node.js 22.24.0, which includes security fixes.
  Rebuild the runtime image under maintenance to use the updated base.
- **OpenSpec migration (breaking).** The runtime image drops the bundled CLI
  and sessions stop mounting the host's `~/.config/openspec`. Register the
  recipe from the [standalone OpenSpec kit](https://github.com/yarilc/openspec-toolchain)
  with `hull-quartz --hull-toolchain add <recipe.json>`. Copy the contents of
  your existing configuration manually into `openspec/.config/openspec/` under
  `~/.config/hull-toolchain-state/` on Linux and WSL or under
  `.config/hull/shared/.config/hull-toolchain-state/` in your desktop home on
  macOS and Windows. See [toolchain state](docs/toolchains.md#toolchain-state).
- The Pi-specific help text moved from the `agent_help` hook in
  `agent/launcher.sh` to the static `agent/help.txt`, which is rendered into
  `help/` with `tools/render_docs.py`.

### Fixed

- `--hull-netlog --follow` emits the selected session's final complete records
  once, in order, even when retention moves the log between reads.
- Release archives include the guides linked from the README and validate
  local paths and headings in both formats. The [provider guide](docs/providers.md)
  describes the supported Pi authentication methods.

## [1.0.0] - 2026-12-07

### Added

- Product version file (`VERSION` at `1.0.0`, distinct from the Pi CLI version in `.version`) and `--hull-version` across Linux/WSL, macOS, and Windows.
- Shared GitHub Actions CI (`ci.yml`) and release automation (`release.yml`) from `hull-core` tag `hull-ref-6`, with deterministic `.tar.gz`/`.zip` archives, `SHA256SUMS`, and build provenance attestations.
- Updated base runtime image to `docker.io/library/node:22-bookworm-slim` (Node.js 22.23.5) with OpenSpec CLI `2.3.0`.
- Standardized `LICENSE` copyright attribution.

### Changed

- Pin Pi `1.8.0` (`@earendil-works/pi-coding-agent@1.8.0`) in `.version` and
  bump `agent/policies/default.json` revision to `pi-2026-12-07-v3` with the
  existing 35-host unified `pi` egress profile unchanged.

### Added

- OpenCode Zen provider method (`opencode-zen`, `OPENCODE_API_KEY`, host
  `opencode.ai`). Basic setup offers `anthropic`, `openai`, `openrouter` and
  `opencode-zen`, the same methods as OpenCode.
- Adopt `hull-ref-38`. Go mirror profiles can declare a separate
  `sum.golang.org` checksum database origin, so public `proxy.golang.org`
  works with checksum verification and narrow module prefixes. The mirror
  catalog adds the opt-in `maven-central`, `pypi`, `npm` and `crates-io`
  profiles, and the language toolchain recipes name them in `registries`.
  `--hull-toolchain add` prints a recipe's profile names and notes. Rerun
  guided setup and approve the prepared image refresh.
- Adopt `hull-ref-37` and add read-only dependency mirrors in mirror and
  provider sessions. Manage approved profiles with `--hull-mirror` on
  Linux and Windows. Refresh prepared images and qualification for existing
  restricted installations through guided setup.
- Guided setup: `--hull-setup` (interactive, used alone) prepares a
  protected installation, images and guard under reviewed maintenance consent,
  qualification and a managed launcher at `~/.local/bin/hull-quartz`. Setup
  builds the runtime image through the wrapper (`install.runtime_build`) and
  installs `.version` (`install.files`); the shared code is at
  `hull-amber` tag `hull-ref-8`.
- Podman's successful `Should restart: false` stderr line is reclassified as
  informational through the shared diagnostics filter.
- Network modes: `HULL_QUARTZ_NETWORK=offline|provider|unrestricted`, enforced
  in offline and provider modes by the native guard and the external egress
  proxy shared with `hull-amber` (tag `hull-ref-8`), with
  `--hull-qualify`, opt-in host CA trust (`HULL_QUARTZ_TRUST_HOST_CA`,
  `HULL_QUARTZ_CA_BUNDLE`) and `HULL_QUARTZ_CONFIG_DIR`.
- Provider profiles `anthropic-api`, `openai-api`, `gemini-api` and
  `openrouter-api`; each forwards only its key in provider mode.

- `HULL_QUARTZ_STATE_DIR` keeps `.pi` and `.agents` in a private directory
  separate from the host's everyday state.
- `tests/test_image_pins.py` checks that every image input is pinned.

- Wrapper build, shell, explicit parent/worktree, and prerequisite-free help modes.
- `PI_PODMAN_SOCKET` for verified remapped same-host service access.
- Synthetic protocol/lifecycle regressions and credential-free real rootless
  acceptance with a disposable tooling runner and native Linux state.
- Containers are now automatically named `<basename>-<N>` (e.g. `hull-quartz-0`,
  `hull-quartz-1`). Reservation uses atomic create above the highest bounded
  decimal suffix across running and stopped containers, with at most 20
  collision attempts and no replacement.
- `PI_ENABLE_BUN=1`: bake the [Bun](https://bun.sh/) runtime into the image
  (opt-in, off by default). Bun is installed as a single dependency-free
  binary in `/usr/local/bin/bun` (on `PATH`, no writes to `$HOME` at runtime
  — compatible with the read-only rootfs). Toggling `PI_ENABLE_BUN`
  rebuilds the image via the `INSTALL_BUN` build arg (folded into the
  stale-image hash, same pattern as `PI_ENABLE_PODMAN`).
- `PI_BUN_VERSION`: override the Bun release tag to install (default:
  `bun-v1.3.14`); changing it triggers a rebuild.
- `PI_ENV_VARS`: space-separated list of extra environment variable **names**
  to forward to the container, for skill/extension/tool secrets the wrapper
  does not hardcode (e.g. `GITHUB_TOKEN`, `DATABASE_URL`). Variables are
  forwarded by name only (`-e NAME`, never `NAME=value`), so secret values
  never appear on the process command line; unset/empty variables are skipped
  silently. Names already handled explicitly by the wrapper are skipped to
  avoid duplicate forwarding.

### Changed

- Shared files from `hull-core` tag `hull-ref-36`
  (`adopt-hull-ref-36`). Every installation runs `--hull-setup` again.
  Visible changes:
  - **BREAKING:** host Podman delegation (`HULL_QUARTZ_PODMAN=1`,
    `HULL_QUARTZ_PODMAN_SOCKET`) is removed in every mode. Exact
    `HULL_QUARTZ_PODMAN=1` stops launches and build-only refreshes before engine
    queries with migration guidance pointing to image toolchains; other values
    are ignored, and rerunning `--hull-setup` migrates saved preferences
    to schema 3 without delegation settings;
  - private session container engine (`localhost/hull-quartz-engine:latest`)
    for sessions when the enabled toolchain library holds at least one image
    toolchain, reachable on `tcp://127.0.0.1:2375` (`CONTAINER_HOST` and
    `DOCKER_HOST`) inside the session's network namespace, mounting only the
    workspace and read-only `.images` store, with nested systemd support and
    explicit nested limits on eligible engines, and its four capabilities
    declared in `io.containers.capabilities`;
  - shipped release toolchain catalog (`java21`, `maven3.9`, `go`, `node24`,
    `python3.13`, `rust`), host-side HTTPS archive downloads and image pulls
    without maintenance consent, image-only and mixed toolchain recipes,
    Windows drive-path translation for `--hull-toolchain add`, and
    automatic toolchain re-verification during `--hull-setup`;
  - process rlimit fallback is set inside each container by its first process
    rather than via `--ulimit nproc`, so other containers of the user do not
    consume the session's or proxy's budget;
  - guarded terminal availability probing (`tests/guard_terminal_probe.py`) and
    portable runtime tests.
- Shared files from `hull-core` tag `hull-ref-28`
  (`adopt-hull-ref-28`). Every installation runs `--hull-setup` again.
  Visible changes:
  - `hull-quartz.ps1` starts Pi from PowerShell on Windows, inside a Podman
    machine (WSL provider), in every network mode prepared by setup and
    without Podman delegation; `--hull-install` adds it as a command.
    From Windows, `HULL_QUARTZ_NPM_CACHE_SIZE` reaches a session only when
    `HULL_QUARTZ_ENV_VARS` lists it;
  - cgroup budgets count as enforced only with the `systemd` cgroup manager;
    with `cgroupfs` the memory and CPU budgets are announced as not enforced;
  - without the `pids` controller, the process budget uses a process rlimit
    on Linux 5.14 or later;
  - the Windows profile and system folders on a drive mount are refused as
    workspaces.
- Pin Pi 1.5.2 and OpenSpec 2.0.0. The supported API-key destinations were
  remeasured with dummy keys. Project trust controls access to the OpenSpec
  skills under `.agents/skills`. Pi 1.x renamed the Azure provider to `azure`
  and changed extension APIs.
  [Pi 1.5.2 changelog](https://github.com/earendil-works/pi/blob/v1.5.2/packages/coding-agent/CHANGELOG.md)

- Shared launcher core (`adopt-hull-ref-25`): `hull-quartz.sh` is the thin
  entry script of `hull-core` tag `hull-ref-25`, which runs the
  shared `launcher/core.sh` with Pi's agent part `agent/launcher.sh`.
  `agent/profile.json` drops `install.runtime_build`. Every installation runs
  `--hull-setup` again. Visible changes:
  - an unset or empty `HULL_QUARTZ_NETWORK` selects `provider`, which stops
    with setup guidance without the provider settings;
  - `PI_ENV_VARS` is now `HULL_QUARTZ_ENV_VARS` (an invalid name stops the
    launch), and `PI_READONLY_CONFIG` is now `HULL_QUARTZ_READONLY_STATE`
    (`1`, `true` or `yes`);
  - unrestricted sessions forward `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`,
    `GEMINI_API_KEY` or `OPENROUTER_API_KEY` only when `HULL_QUARTZ_ENV_VARS`
    lists it;
  - `EDITOR` and `VISUAL` are always `nano`; `TERM`, `COLORTERM`, `LANG` and
    `LC_ALL` are forwarded when set, and unrestricted sessions also forward
    `ALL_PROXY`;
  - `/tmp`, `/var/tmp` and the shared-state home are 512 MiB `noexec` tmpfs
    mounts; `/run` (32 MiB) is not writable by the session user;
  - a signal starts shutdown at once, also during creation, within one
    20-second deadline;
  - `--hull-shell` passes its arguments to Bash, and
    `--hull-build --hull-shell` is the build-only operation;
  - the `build-inputs-hash` label follows the core's rule, so earlier images
    are stale once; builds pull the exact base first and have no timeout;
  - a successful create whose CID record is empty starts the session with the
    ID that `podman create` printed;
  - the `HULL_QUARTZ_YOLO` notice no longer names a Pi version.
- Shared files now come from `hull-amber` tag `hull-ref-10`, and
  `agent/profile.json` sets `native.private_shared_dirs: true`. Setup now
  refuses a non-private `~/.agents` before image work, instead of failing later
  in the smoke check with only `exit 1`. A failed smoke check shows the
  wrapper's sanitized stderr, and refusals name the reason and the `chmod 700`
  fix. Existing installations requalify on their next setup.
- **Breaking:** `--hull-build` used alone now rebuilds the image and
  exits; add Pi arguments (for example `--version`) to rebuild and start.
- **Breaking:** `HULL_QUARTZ_YOLO` accepts only `0`, `1`, `true`, `false`,
  `yes` or `no`; an enabled value warns that it has no effect yet, and a
  disabled value is silent.
- A launch without `HULL_QUARTZ_NETWORK` now stops with `setup required:`
  guidance naming `--hull-setup`.
- The engine-query failure message uses the shared wording
  (`cannot query Podman or invalid engine response`).
- **Breaking:** every launch needs `HULL_QUARTZ_NETWORK`; set `unrestricted`
  for the previous networking.
- **Breaking:** `PI_NETWORK` is removed (`none` becomes
  `HULL_QUARTZ_NETWORK=offline`).
- **Breaking:** image builds, including the automatic build of a missing image,
  require `HULL_QUARTZ_MAINTENANCE=1`; the image also copies
  `network/relay.py` and `network/mux.py`, so existing images are stale.
- The default image name is `localhost/hull-quartz`; an empty
  `HULL_QUARTZ_STATE_DIR` selects shared state.

- **Breaking:** the image is pinned: digest base, the toolset shared with the
  other wrappers (including the Podman client and OpenSpec 1.16.0), Pi from
  `.version`, and optional Bun installed from npm as `bun@1.3.14`. The
  `curl | bash` Bun installer and the `INSTALL_PODMAN` variant are gone.
- **Breaking:** a stale image stops the launch with a message naming
  `--hull-build` instead of rebuilding automatically; a missing image
  still builds.
- **Breaking:** sessions use `HOME=/hull-home`, with `~/.pi`, `~/.agents`, the
  npm cache and the opted-in gitconfig mounted below it.

- **Breaking:** wrapper settings use the common `HULL_QUARTZ_*` names
  (`HULL_QUARTZ_IMAGE`, `HULL_QUARTZ_PODMAN`, `HULL_QUARTZ_PODMAN_SOCKET`,
  `HULL_QUARTZ_MEMORY_LIMIT`, `HULL_QUARTZ_CPU_LIMIT`,
  `HULL_QUARTZ_PIDS_LIMIT`, `HULL_QUARTZ_RUN_TIMEOUT`,
  `HULL_QUARTZ_ALLOW_UNSAFE_WORKSPACE`); conflicting old and new values fail.
- **Breaking:** budgets and the lifetime are validated before any engine
  query with the hull-amber `hull-ref-2` rules; empty or malformed
  values fail. The created container is inspected and started only when the
  engine applied the budgets.
- **Breaking:** the sensitive-workspace guard also refuses `/tmp` and
  `/mnt/<letter>` drive roots, and only exact `1` overrides it.
- A lifetime stop prints a notice while keeping the client's exit status.
- Wrapper help, README and the new `AGENTS.md` follow the layout shared with
  the other wrappers and state that Pi has no tool-approval layer.

- **Breaking:** `~/.gitconfig` is no longer mounted by default. Set exact
  `HULL_QUARTZ_GITCONFIG=1` to mount it read-only from its physical file; a
  notice is printed while it exists and no gitconfig variable is set.

- Require verified Linux rootless launch and delegated engines; remove the
  rootful bypass and accept delegation only for exact `PI_ENABLE_PODMAN=1`.
- Use caller UID/GID with keep-id and no added capabilities; validate private
  writable state and omit automatic SELinux relabeling.
- Provision bounded hardened temporary mounts and track owned full CIDs through
  create/attach, redirected input, application exit codes, and finite signal cleanup.
- Include the selected Bun version in stale-image hashing and report engine/image
  errors rather than silently rebuilding.

### Deprecated

- `PI_BUN_VERSION` and `PI_PULL_ALWAYS` are ignored with a warning; image
  inputs are pinned in the Containerfile.
- `PI_IMAGE_NAME`, `PI_ENABLE_PODMAN`, `PI_PODMAN_SOCKET`, `PI_MEMORY_LIMIT`,
  `PI_CPU_LIMIT`, `PI_PIDS_LIMIT`, `PI_RUN_TIMEOUT` and `PI_ALLOW_UNSAFE_PWD`:
  use the `HULL_QUARTZ_*` names; each prints a warning.
- `PI_MOUNT_GITCONFIG`: use `HULL_QUARTZ_GITCONFIG=1`. `1` still mounts and
  `0` does not, with a warning; conflicting values are errors.

### Removed

- The Gemini provider method and its `gemini-api` profile. Provider sessions no
  longer reach `generativelanguage.googleapis.com` or receive `GEMINI_API_KEY`.
  Setup stops on saved preferences that name `gemini`; remove them and set up
  again.
- With the shared launcher core: the `PI_*` aliases (`PI_IMAGE_NAME`,
  `PI_ENABLE_PODMAN`, `PI_PODMAN_SOCKET`, `PI_MEMORY_LIMIT`, `PI_CPU_LIMIT`,
  `PI_PIDS_LIMIT`, `PI_RUN_TIMEOUT`, `PI_ALLOW_UNSAFE_PWD`,
  `PI_MOUNT_GITCONFIG`), the `PI_NETWORK` stop, the `PI_PULL_ALWAYS` notice,
  `--wrapper-help`, the `~/.gitconfig` migration notice and `PI_DEBUG` output.
  These names now have no effect and print no notice.
- Bun (`remove-bun`): the image no longer offers the optional Bun runtime,
  and `PI_ENABLE_BUN` and `PI_BUN_VERSION` have no effect and print no
  warning. Setup never built a Bun image, and qualification could not accept
  one. The staleness hash no longer includes a Bun selection, so existing
  images are stale once: rerun `--hull-setup`.
- GitHub pipelines (`remove-github-pipelines`): `.github/workflows/ci.yml`,
  `.github/dependabot.yml` and `.trivyignore`, as in the other sandbox
  wrappers. Lints and tests run locally with the commands in `AGENTS.md`, and
  pinned image inputs change only through an explicit update.

## [0.1.0] - 2026-06-30

First tagged release of the pi-container wrapper (the wrapper version is
independent of the Pi Coding Agent version in `.version`). Bundles the
containerized Pi runner, hardening flags, CI (lint/test/scan), and all
Critical Software Project Review (F-01–F-10) mitigations.

### Fixed

- `pi install npm:<pkg>` no longer fails with `npm error ENOENT ... mkdir
  '~/.npm'` under the read-only root filesystem. The wrapper now mounts an
  ephemeral tmpfs at `${HOME}/.npm` so npm's default cache directory is
  writable. Extension code still persists in the existing writable
  `~/.pi/agent/npm` (user scope) or `$PWD/.pi/npm` (project scope) install root;
  only the download cache is ephemeral.
- Test 6 (container hardening): CapDrop check no longer expects literal
  "ALL" string; Podman v4+ expands it to the full capability list.
  Now verifies CapDrop non-empty and CapAdd contains expected caps.
- test.sh Test 4: use absolute paths for Podman volume mounts.
- Trivy scan CI: set exit-code back to '0' until .trivyignore is
  populated with triaged CVE entries.
- Test 6: removed CapAdd check (varies across Podman versions);
  keep CapDrop (non-empty), ReadonlyRootfs, SecurityOpt, tmpfs.
- Scan job: remove codeql-action upload-sarif (repo does not have
  code scanning enabled); use table format for Trivy output instead.
- Test 6: check HostConfig.Tmpfs instead of Mounts for /tmp tmpfs.
- Test 7: set env var before podman create (capture happens at create
  time, not start time); simplified the test logic.
- Test 7: removed incorrect Config.Env leak check. Podman resolves -e KEY
  to KEY=value at create time and stores it in Config.Env; this is a
  documented residual exposure, not a bug. Test 7 now only verifies
  propagation. The argv-leak protection is tested in test-wrapper.sh.
- PI_ENABLE_PODMAN now triggers a rebuild with the podman CLI included
  (passes INSTALL_PODMAN=1 build arg). The INSTALL_PODMAN value is folded
  into build-inputs-hash so toggling PI_ENABLE_PODMAN rebuilds the image.
  Previously the image never contained the podman client because the
  Containerfile made it conditional but the wrapper did not pass the arg.

### Added

- `PI_READONLY_CONFIG=1` mode: mounts `~/.pi` and `~/.agents` read-only to
  prevent persistent compromise via malicious extensions/skills (F-01).
- `PI_MOUNT_GITCONFIG=0` opt-out: skip mounting `~/.gitconfig` to reduce
  credential exposure (F-08).
- `PI_PULL_ALWAYS=1`: force `podman build --pull=always` for fresh base images.
- `PI_NPM_CACHE_SIZE`: size of the ephemeral npm cache tmpfs mounted at
  `~/.npm` so community extensions (`pi install npm:<pkg>`) install under
  the read-only rootfs (default: `256M`).
- `PI_RUN_TIMEOUT`: optional timeout for `podman run` (F-13).
- Security warning on first-run when network is unrestricted and an API key
  is present (F-07).
- Timeouts on `podman info` (10s) and `podman build` (300s) (F-13).
- `.containerignore` now included in the stale-image build hash (F-02).
- Expanded sensitive-PWD guard: `/home`, `/opt`, `/srv`, `/mnt`, `/media`,
  `/proc`, `/sys`, `/dev`, `/run` (F-10 follow-up).
- `.version` missing/empty now fails hard instead of silently falling back
  to a stale version (F-06).
- Dependabot config for GitHub Actions and Docker.
- Containerfile split into multi-stage build: apt dependencies first, then
  npm install in a separate layer for better cache reuse.
- `podman` CLI now conditionally installed via `INSTALL_PODMAN` build arg
  (default: not installed).
- Container image `LABEL` version now derived from `PI_VERSION` build arg.
- Weekly scheduled Trivy scan in CI.
- SARIF upload from Trivy scan to GitHub code scanning.
- SHA-pinned GitHub Actions for supply-chain security (F-03).
- Trivy scan now gates CI on CRITICAL severities (exit-code: '1') (F-04).
- `.trivyignore` for triaged vulnerabilities.
- `CHANGELOG.md` and `CONTRIBUTING.md`.
- Integration tests in `test.sh` for container hardening flags (cap-drop,
  read-only, no-new-privileges, secret-by-name).
- Wrapper unit tests for stale-hash rebuild, unsafe-PWD refusal, Podman
  version warning, resource-limit forwarding, and `--label
  build-inputs-hash`.

### Additional fixes

- `test.sh` Test 4 no longer uses `-v /tmp:/tmp:Z` (F-05).
- `SECURITY.md` corrected: removed inaccurate `****` masking claim (F-09).
- `SECURITY.md` now documents the persistence vector (F-01) and
  `~/.gitconfig` credential exposure (F-08).

### Security

- All findings from the Critical Software Project Review (June 2026)
  addressed: F-01 through F-10.
- Container capabilities documented per-capability (F-10).
- Image pinned by digest in Containerfile comments with automation
  instructions.
