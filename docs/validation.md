# Validation evidence

## Adoption of `hull-ref-23`: 2026-12-24

**Adopted.** `hull-core` tag `hull-ref-23`, commit `b9ec8a27b70bf455a633b19f6da928484fff8e1b`, from `hull-ref-22`. The [reference validation](https://github.com/yarilc/hull-core/blob/b9ec8a27b70bf455a633b19f6da928484fff8e1b/docs/validation.md#tag-hull-ref-23-2026-12-24) holds the reference's checks. The adoption checklist used map SHA-256 `cb047a9eefdcef2cdc775d60e9a3c0f0b225b730ad78e720bc8b85a438baa66b`.

`tools/propagate.py --apply` modified seven shared files — `launcher/engine/containers.conf`, `tests/fake_podman.py`, `tests/test_alignment.py`, `tests/test_engine.py`, `tests/test_guard.py`, `tests/test_launcher.py`, `tests/windows/shim_tests.ps1` — and added `tests/common_runtime_cases.py`, `tests/engine_runtime_cases.py`, `tests/spec_alignment.py` and `tests/systemd-sample.{aarch64,x86_64}.Containerfile`. It re-rendered `README.md`, `docs/security.md` and `docs/toolchains.md`, moved the `tests/test_reference_copy.py` manifest and the tag and commit references in `AGENTS.md`, `CONTRIBUTING.md`, `README.md`, `docs/setup.md` and `docs/network-contract.md`, and wrote `openspec/reference-requirements.json` for `hull-ref-23`.

**Review audit.** All 13 `review:` lines were checked and are references in prose or fixture code, not hand-written lists of `tests/` files: `AGENTS.md:54`; `CONTRIBUTING.md:58,59`; `agent/launcher.sh:2`; `docs/network-contract.md:35,36,37,38,186`; `tests/test_network_runtime.py:271`; `tests/test_setup_wrapper.py:7`; `tests/test_wrapper.py:4,23`. No review line needed an edit.

**Wrapper edits.**

- `tests/test_runtime.py`: removed the wrapper's own `SessionEngineTests`, the helpers/Alpine sample pins/systemd sample helpers used only by it, and every `RuntimeTests` case marked `dropped` for `hull-quartz` in `docs/launcher-test-map.md#runtime-cases` (16 cases: `test_nonterminal_input_exit_status_and_pty`, `test_pseudo_terminals_and_device_masks`, `test_concurrent_reservation_with_stopped_container`, `test_signal_delivery_owned_cleanup_and_stubborn_process`, `test_identity_storage_hardening_and_ephemeral_lifetime`, `test_gitconfig_is_never_mounted_and_skills_are_an_opt_in`, `test_private_state_and_readonly_mode`, `test_native_lifetime_timeout`, `test_effective_hardening_and_budgets`, `test_process_limit_enforced`, `test_process_rlimit_counts_per_container`, `test_sensitive_home_refused`, `test_containerized_caller_and_leftover_delegation_refusal`, `test_declared_runtime_limits_and_owned_id`, `test_toolchain_library_sources_environment_and_read_only_mount`, `test_toolchain_library_can_be_omitted`). Kept the two `kept` cases `test_native_pi_help_version_npm_git_and_no_bun` and `test_build_context_excludes_sensitive_and_unknown_inputs`, and the image part of the split case `test_home_layout_tools_and_isolated_state`: the full tool list (`pi podman bash bwrap bzip2 curl diff fd file find gawk git grep jq less nano patch ps python3 rg sed tar unzip xz zip`), `fd --version`, `fd --type f '^fd-workspace-fixture\.txt$' .`, and `openspec` absence; the shared `/hull-home` tmpfs/ephemeral/isolated-state/`.npm` assertions were dropped as covered by `CommonRuntimeTests`. Added the two shared imports on their own lines:
  `from engine_runtime_cases import SessionEngineTests` and
  `from common_runtime_cases import CommonRuntimeTests`.
- `tests/run-runtime.sh`: already forwarded both `HULL_TEST_ENGINE_SAMPLE` and `HULL_TEST_SYSTEMD_SAMPLE`; no edit needed (`migration_notes()` returned `[]`).
- `CHANGELOG.md`: added the `hull-ref-23` adoption bullet under `### Changed`, keeping the existing `hull-ref-21` note and all existing entries including **`fd` in Pi restricted sessions**, and the two `hull-ref-23` Fixed entries: **Nested task limits** and **Image tools in the security guide**.

**Specs.** By rule D4 of `define-two-cycle-process`, `align-nested-task-limit` was transcribed into `openspec/specs/session-container-engine/spec.md` with no wrapper OpenSpec change: added the two verbatim requirements `Nested engine defaults and PID-namespace-safe reconciliation` (2 scenarios) and `Nested containers have no default task limit` (3 scenarios). `tests.test_alignment` reports no spec departures and no stale exceptions against `openspec/reference-requirements.json`.

**Session.** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, host Python 3.11.2, workspace on `virtiofs`, rootless Podman server 6.2.1 with client 4.3.1 over TCP (`CONTAINER_HOST=tcp://127.0.0.1:2375`), without registry access. Subagents on a cheaper, faster model ran prepared scripts with short private `TMPDIR` and `HULL_TEST_TMPDIR` directories under the scratch directory; reports were checked against the logs.

| Check | Result |
| --- | --- |
| Post-edit migration and requirement check | `migration_notes()` returned `[]`; `tests.test_alignment` passed with the spec alignment check green (included in the checklist run below). |
| `HULL_TEST_TMPDIR=<private directory> python3 -B -m unittest -v tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_image_pins` | Passed: 96 tests, OK. |
| Beyond the checklist: `python3 -B -m unittest -v tests.test_setup_wrapper tests.test_release_packaging` | Passed: 46 tests, OK. |
| Isolated runtime discovery: `python3 -I -m unittest discover -s tests -p test_runtime.py` | Passed: 38 tests skipped (25 `CommonRuntimeTests`, 10 `SessionEngineTests`, 3 `RuntimeTests`). |
| `openspec validate --specs` | Passed: 23 specs, 0 failed. |
| Reference renderer: `python3 -I ../hull-core/tools/render_docs.py --check --target . --tag hull-ref-23` | Passed. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash -n tests/run-runtime.sh` | Passed. |
| Compilation, host and Python 3.9 | `COMPILE_OK` on host `python3 -I` and in cached Rocky Linux 9 image `459155a169a0` with `--interactive --network=none --read-only` for `tests/test_runtime.py`. |
| Runtime and engine modes | Unavailable: `localhost/hull-quartz:latest`, `localhost/hull-quartz-engine:latest`, `localhost/hull-quartz-guard-toolchain:development` and `quay.io/podman/stable` are absent from the session engine (`podman image exists` exit 1), which has no registry access, and the session cannot start a nested engine (`newuidmap`). `--qualification`, `--wrapper`, the default mode and `--network` are pending host runs. |
| CI-equivalent packaging dry-run at Commit 1 `2652561e57836634ed2c5d9ee69c1baac626ec1e` | Passed with `--source-repository yarilc/hull-quartz`, `--source-revision 2652561e57836634ed2c5d9ee69c1baac626ec1e`, `SOURCE_DATE_EPOCH=1798146391`. `sha256sum -c SHA256SUMS`: both archives OK. `--verify-archives`: `Verified hull-quartz-v1.2.0.tar.gz and hull-quartz-v1.2.0.zip (91 files): identical trees, manifest complete, --hull-version and --hull-help passed`. Temporary archives were removed. |
| `git diff --check main HEAD` | Passed. |
| `python3 -I .github/scripts/privacy.py check --ref refs/heads/adopt-hull-ref-23` | Passed. |

Follow-up after closure:

- On WSL or the macOS Podman Machine, from `hull-core`, at the next product release: `bash tools/adoption-run.sh ../hull-quartz hull-ref-15 <new reference>` (pending). It runs the runner modes in full, including the modes unavailable here.
- On a Windows host, from `hull-core`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1 (pending).
- Check hosted CI after the operator pushes the merge.

## Change: `fix-wrapper-netlog-runtime-cleanup` (2026-12-24)

**Cause.** Since `hull-ref-13`, a provider session keeps its traffic log under
`<runtime>/netlog/<project key>/` after shutdown. The stale cleanup assertion in
this wrapper listed `self.runtime.iterdir()` directly, so it failed even when
session cleanup was correct (design D1, D2). This change adds `hull-core`'s
unchanged `NetworkRuntime.sessions()` helper right after `assert_success()` and
uses `list(self.sessions())` at the affected site.

**Edited sites.** `NetworkRuntime.sessions()` was added. `list(self.runtime.iterdir())`
became `list(self.sessions())` in
`NetworkRuntime.test_cli_credentials_and_optional_controls_both_state_modes`
(line 380 at base). The assertion method and message are unchanged. Fix commit:
`c9c283b` on `fix-wrapper-netlog-runtime-cleanup`.

**Session.** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, host Python
3.11.2, workspace on `virtiofs`, rootless Podman server 6.2.1 with client 4.3.1
(`cgroupfs`) over TCP (`CONTAINER_HOST=tcp://127.0.0.1:2375`).

| Check | Result |
| --- | --- |
| Source check, base control (`3979ef8`) | Passed: 1 `self.runtime.iterdir()` call outside `sessions()` in `test_cli_credentials_and_optional_controls_both_state_modes`; 0 inside, 0 `self.sessions()` calls. |
| Source check, branch | Passed: 0 calls outside `sessions()`, 1 inside; 1 `self.sessions()` call in the same method; `ast.dump()` parity with `hull-core` `9c7fb93` is `True`; `git grep -nF "runtime.iterdir()"` prints one line, inside `sessions()`. |
| Synthetic `sessions()` check (D4) | Passed: 6 cases (empty runtime; only `netlog/<64 hex>/`; `netlog` plus `session.abcdef123456`; only `netlog-old`; two fresh calls equal; control sees `netlog`). Before the edit it failed naming the missing `sessions` attribute. |
| Compilation, host | Passed: five edited files compiled in memory with `compile(source, path, 'exec')`; `COMPILE_OK 5`. |
| Compilation, Python 3.9 | Passed: `COMPILE_OK 5` in cached Rocky Linux 9 image `459155a169a0` (Python 3.9.25), `--network=none --read-only`, files mounted read-only. |
| Host unit modules | Passed: `tests.test_reference_copy`, `tests.test_alignment`, `tests.test_agent_profile` ran 62 tests, OK. |
| `tests.test_network_runtime` on host | Passed: 7 tests, OK (skipped=6); `test_checkout_installation_holds_every_qualified_file` passed and every `NetworkRuntime` case was skipped with `requires real rootless engine`. |
| Hygiene | Passed: `python3 -I ../hull-core/tools/legacy-names.py .`, `git diff --check 3979ef8 HEAD`, and `python3 -I .github/scripts/privacy.py check --ref refs/heads/fix-wrapper-netlog-runtime-cleanup`. |

**Unavailable in the session.** `test_cli_credentials_and_optional_controls_both_state_modes`
was not run: it needs three containers at once (runner, proxy and agent) and the
wrapper's runtime, proxy and guard toolchain images, which the session engine
lacks (design D6). Its full `bash tests/run-runtime.sh --network` run stays
pending through `tools/adoption-run.sh` on WSL or the macOS Podman Machine at
the next product release.

## Change: `fix-quartz-fd-warning` (2026-12-24)

**Recipe and image.** `Containerfile` adds `fd-find` to the alphabetized apt
package list in the existing verified-HTTPS step and creates
`/usr/local/bin/fd` as a non-forced symbolic link to `/usr/bin/fdfind`.
`localhost/hull-quartz:latest` was built with `podman build --format docker`,
`PI_VERSION=1.10.0` from `.version`, the `build-ca` secret and the launcher's
`build-inputs-hash` label `a906e5c5b66cca00f95e81e2704acb498530330471406123b5bc878c2959d295`:
image `bc4b4a4175a2e6e4bed73044898c78788b6a5e1ca999f2bfc40d04836d3007f4`,
`linux/arm64`; the image label equals the launcher's hash.
`localhost/hull-quartz-guard-toolchain:development` was built from
`network/guard-build.Containerfile` on the pinned Alpine base:
image `7aa170a769c43c9308087b3799b3323daef655e81cb43d726932ebc6e6e7463b`.

**Session.** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, Python 3.11.2,
workspace on `virtiofs`, rootless Podman 6.2.1 server with client 4.3.1
(`cgroupfs`) over TCP. The session network was unrestricted: HTTPS probes
reached `registry-1.docker.io`, `example.com`, `deb.debian.org`,
`registry.npmjs.org` and `quay.io`; the scratch session log records this. The
session engine lacks `newuidmap` and `newgidmap`, so a nested session engine
cannot start. Runner modes used a scratch copy of `tests/run-runtime.sh` with
`--user 1000:1000`, the engine's `/run/user/1000/podman/podman.sock` and the
checkout's absolute root, because the session UID 501 cannot write the
engine-owned test volume and reaches the engine over TCP. The runner image
was built from `tests/Containerfile.runner` on each run.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest -v tests.test_image_pins` | Passed: 9 tests. |
| `python3 -B -m py_compile tests/test_runtime.py tests/test_network_runtime.py` | Passed. |
| `python3 -B -m unittest tests.test_image_pins tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 71 tests. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| hadolint over `Containerfile` with `.hadolint.yaml` | Passed. |
| `bash tests/run-runtime.sh -k test_home_layout_tools_and_isolated_state` | Passed: 1 test (5.018 s). `fd`, `fd --version` and workspace lookup ran as the mapped non-root user under the read-only root filesystem. |
| Remaining default-mode selections that fit two containers (14 cases) | Passed: 14 tests (25.479 s), none skipped. |
| `bash tests/run-runtime.sh --network -k test_pi_tui_starts_and_quits_under_the_guard` | Passed: 1 test (36.070 s); both state modes, no missing-`fd` diagnostic in stderr or ANSI-stripped terminal output, existing assertions kept. |
| `bash tests/run-runtime.sh --network -k test_cli_credentials_and_optional_controls_both_state_modes` | Failed, not caused by this change: all credential-forwarding, `PI_OFFLINE=1` and protected-setting subchecks passed in both state modes, then the test's final `self.assertFalse(list(self.runtime.iterdir()))` failed because the launcher retains provider traffic logs in `<runtime>/netlog/` (pre-existing wrapper test expectation). Provider sessions use three concurrent containers (runner, proxy and agent), above the session's two-container limit; not counted as a pass. |
| `bash tests/run-runtime.sh --wrapper` | Passed: 16 tests (34.455 s), none skipped. |
| Reference renderer (`hull-ref-22` clone, `python3 -I tools/render_docs.py --target ../hull-quartz --tag hull-ref-22 --check`) | Passed. The render changed only the new `fd` sentence in `README.md`; `docs/security.md` and the other rendered guides stayed unchanged. |
| `openspec validate fix-quartz-fd-warning --strict` | Passed. |
| `git diff --check` | Passed. |
| markdownlint container over `README.md`, `CHANGELOG.md`, `docs/validation.md`, `agent/readme-notes.md` and the change Markdown | Failed with the same 24 pre-existing findings in 3 files as `main`; the change's Markdown and the change artifacts add none. |

**Unavailable in the session.**

- `SessionEngineTests` (6 cases): unavailable because the session lacks
  `newuidmap` and `newgidmap`, so its container engine cannot start.
- Four `RuntimeTests` cases that need a third container at once:
  `test_concurrent_reservation_with_stopped_container`,
  `test_process_rlimit_counts_per_container`,
  `test_containerized_caller_and_leftover_delegation_refusal` and
  `test_toolchain_library_sources_environment_and_read_only_mount`.
- Other `NetworkRuntime` provider cases need a proxy container beside the
  agent and runner (three containers); only the two selected `--network`
  cases above were attempted.

**Maintenance.** Existing installations must rebuild with
`HULL_QUARTZ_MAINTENANCE=1 ./hull-quartz.sh --hull-build` and rerun
`./hull-quartz.sh --hull-setup` (or the normal qualification flow) so that
the protected installation and the new immutable image are qualified
together. No persistent-state migration is needed.

**Pending follow-up.**

- The user pushes `hull-quartz` `main`; then check hosted CI on the exact
  commit.
- Run the applicable WSL and macOS Podman Machine runtime and network modes
  during the next product release's host runs, including `SessionEngineTests`
  and the full `--network` mode; refresh a managed Windows installation to
  confirm warning-free provider startup; record the outcomes in the relevant
  validation record.
- Update the pre-existing wrapper test cleanup assertion for retained
  `netlog` and rerun `test_cli_credentials_and_optional_controls_both_state_modes`
  on a host that permits the full mode. `fix-wrapper-netlog-runtime-cleanup`
  updated the assertion; the rerun stays pending.

### Hosted CI after the push (2026-12-24)

The user pushed `main` at the archive commit `076c413`
(`076c4135883ec0fccc69046c4047f31fd7916467`) of this change. On 2026-12-24,
`git ls-remote` over HTTPS showed the published `main` equal to the local one,
and `main` as the only published branch on the remote. Through the public
GitHub API, `actions/workflows/ci.yml/runs?head_sha=<commit>` and
`actions/runs/<id>/jobs` show the `CI` run
[`51604936486`](https://github.com/yarilc/hull-quartz/actions/runs/51604936486)
(`push` event). It passed on attempt 1: its `verify` job completed with success
at 2026-12-24T14:36:53Z, with all 12 steps passed and none skipped, including
the privacy check, static checks, ShellCheck, PSScriptAnalyzer and PowerShell
shim tests, `Host unit tests` and `Release packaging dry-run`.

This resolves the push and hosted CI follow-up above. At the user's request,
the merged local branch `fix-quartz-fd-warning` was deleted after the run
passed.

## Spec alignment with the reference (2026-12-23)

**Change:** `align-wrapper-specs` in `hull-core`.

**Plan counts.** Before: 243 `before` items (108 different, 80 missing, 49 extra, 6 missing capabilities) and 2 `range` items. After: no `before` items and only the two `range` items of `align-nested-task-limit` (`session-container-engine` "Nested containers have no default task limit" and "Nested engine defaults and PID-namespace-safe reconciliation").

**Capabilities created:** egress-traffic-log, persistent-state, project-egress-acl, provider-mode-guidance, toolchain-state and wrapper-help.

**Exceptions (`openspec/reference-exceptions.json`):**
- `container-launcher` "Offline is the default runtime mode" - `omitted`: Pi declares authentication methods, so the shared rule defaults to provider mode and `Runtime modes with an offline default` states it.
- `network-egress` "Destination-binding acceptance evidence" - `omitted`: The requirement states the reference repository's acceptance evidence; wrapper adoptions carry their own validation records.
- `persistent-state` "Explicit isolated application home" - `variant`: The wrapper's native configuration directory is `.pi`; its requirement text names that directory.
- `persistent-state` "Private credential directories" - `variant`: The wrapper's native configuration directory is `.pi`; its requirement text names that directory.
- `persistent-state` "Resolved state paths and isolation scope" - `variant`: The wrapper's native configuration directory is `.pi`; its requirement text names that directory.
- `persistent-state` "Shared state by default" - `variant`: The wrapper's native configuration directory is `.pi`; its requirement text names that directory.
- `runtime-image` "The runtime image starts Bash" - `omitted`: The Pi runtime image starts the agent CLI.

**Extras moved:** `container-isolation` "Dedicated container home" to `container-session`; `container-isolation` "Exposure controls are documented" to `container-session`; `container-isolation` "Provider credentials follow the selected provider" to `container-session`; `container-launcher` "Pi has no approval layer to bypass" to `container-session`; `network-egress` "Pi tools and extensions under the outer boundary" to `container-session`; `network-egress` "Other upstreams need named profiles" to `container-session`; `network-egress` "Unified Pi provider profile" to `container-session`; `runtime-image` "Image with the common toolset" to `container-session`; `shared-launcher` "Pi session settings from the agent part" to `container-session`; `toolchain-library` "Pi session settings win over toolchain variables" to `container-session`.

**Extras deleted or replaced by the reference text:** `container-isolation` "Caller identity without additional capabilities"; `container-isolation` "Explicit bounded ephemeral storage"; `container-isolation` "Hardening controls are documented"; `container-isolation` "Host Git configuration is never mounted"; `container-isolation` "Isolated persistent state option"; `container-isolation` "Physical workspace binds without host relabeling"; `container-isolation` "Private writable persistent state"; `container-isolation` "Read-only persistent state remains available"; `container-isolation` "Sessions have explicit resource budgets"; `container-isolation` "Sessions receive no Podman socket"; `container-launcher` "Build and shell session modes"; `container-launcher` "Build-only image refresh"; `container-launcher` "Common variable names"; `container-launcher` "Complete launch verification responses"; `container-launcher` "Explicit worktree exposure"; `container-launcher` "Image absence differs from operational failure"; `container-launcher` "Retained runtime and secret controls"; `container-launcher` "Side-effect-free wrapper help and native arguments"; `container-launcher` "Single image variant with coherent freshness"; `container-launcher` "Verifiable operational documentation"; `container-launcher` "Verified launch engine before image operations"; `container-setup` "Runtime image built through the Pi wrapper"; `container-setup` "Single-profile provider resolution in basic setup"; `network-egress` "Guard runtime test uses the wrapper's native home"; `network-egress` "Launcher files are protected restricted inputs"; `network-egress` "Mandatory TLS server-name binding"; `network-egress` "Operator-selected runtime modes"; `runtime-image` "Default-deny build context"; `runtime-image` "Image working directory needs no engine creation"; `runtime-image` "OpenSpec comes from the operator toolchain"; `runtime-image` "Pinned CLI matches the tested policy version"; `runtime-image` "Proxy image acquisition requires maintenance and a digest"; `runtime-image` "Restricted sessions use an immutable runtime image identity"; `runtime-image` "Separate runtime and session engine images"; `runtime-image` "Version updates follow explicit maintenance"; `shared-launcher` "Pi agent launcher part"; `shared-launcher` "Pi launcher tests cover only Pi's part"; `shared-launcher` "Guest storage in the shared core"; `shared-launcher` "Launcher runs on the shared core".

**Copies removed from own capabilities:** `container-session` "Optional session lifetime limit"; `container-session` "Restricted launches require current local qualification"; `container-session` "Consistent restricted prerequisite decisions"; `container-session` "Qualification binds agent hardening settings"; `container-session` "Unenforced budgets are announced"; `container-session` "Extra variables forwarded by name"; `container-session` "A released name is created once more".

**Defects found:** None.

**Checks:**
- `python3 -I tools/propagate.py ../hull-quartz hull-ref-22 HEAD` from `hull-core`: 2 requirement work items, both `range`; exit 0.
- `openspec validate --specs` in `hull-quartz`: 23 passed, 0 failed.
- `git diff --check`, `python3 -I ../hull-core/tools/legacy-names.py .` and a title search for the renamed titles outside `openspec/changes/archive/`: passed. The shared `tests/windows/shim_tests.ps1` keeps the pre-`hull-ref-23` test labels until the adoption.
- `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-wrapper-specs`: passed.

No runner mode covers these specification and document changes.

### Fixes after verification (2026-12-24)

**Housekeeping.** Branch `align-wrapper-specs-fixes` from `main`. Product specs take the reference texts of group 10: "Transparent invocation and terminal handling", the renamed "Runtime modes with a profile default", and the seven requirements added to `container-launcher`, `network-egress` and `shared-launcher` ("Approval bypass preference validation", "Launch verification boundaries are documented", "Workspace-index container names", "Owned container identity evidence", "Interrupted creation reconciliation", "Agent session settings win over toolchain variables" and "Other provider upstreams need named profiles").

**Own-capability decisions.**
- **Removed restatements:** `container-session` "Atomic bounded name reservation" (`container-launcher/Owned container lifecycle`, `A released name is created once more`, `Workspace-index container names`); "Input and exit-code transparency" (`Transparent invocation and terminal handling`, `Owned container lifecycle`, `Bounded session shutdown`); "First-signal bounded attached shutdown" (`Bounded session shutdown`, `Signals reach the session once`); "Explicit network mode admission" (`network-egress/Runtime modes with a profile default`, `container-launcher/Missing offline installation directs to setup`); "Name collisions are confirmed by ownership" (`Owned container lifecycle`); "Session environment is fixed by the launcher" (`Transparent invocation and terminal handling`, `Extra variables forwarded by name`); "Session name and init process" (`Owned container lifecycle`); "Read-only engine queries are bounded" (`Verified launch engine`); "First-user setup guidance" (`First-user setup and migration guidance`); "Dedicated container home" (`persistent-state/Shared state by default`, `Explicit isolated application home`, `Read-only state`, `storage-classes/Project- and state-scoped agent-writable guest cache`, `Centralized read-only global skills opt-in`, `container-isolation/Ephemeral constrained temporary storage`).
- **Removed shared-behavior copies now in the reference:** "Private owned container identity" (`Owned container identity evidence`); "Interrupted creation has finite reconciliation" and "Interrupted creation is recovered by ownership label" (`Interrupted creation reconciliation`); "Other upstreams need named profiles" (`Other provider upstreams need named profiles`); "Pi session settings win over toolchain variables" (`Agent session settings win over toolchain variables`).
- **Split:** "Exposure controls are documented" keeps Pi's provider, extra-variable, opt-in and catalog documentation and desktop forwarding; side-effect-free help and provider-host documentation are in `container-launcher/Side effect free wrapper help` and `network-egress/Provider access for remote inference`. "Pi has no approval layer to bypass" keeps Pi's no-approval-layer notice, unchanged engine arguments and documentation rule; boolean validation, shell/probe exclusion and the boundary are in `container-launcher/Approval bypass preference validation` and `container-isolation/Shell options do not weaken the network boundary`. "Pi session settings from the agent part" keeps `.version`/`PI_VERSION` and `PI_OFFLINE`/`PI_SKIP_VERSION_CHECK`/`PI_TELEMETRY`; precedence and forwarded-variable protection are in `shared-launcher/Agent session settings win over toolchain variables` and `container-launcher/Extra variables forwarded by name`.
- **Agent rules kept:** "Provider credentials follow the selected provider", "Pi tools and extensions under the outer boundary", "Unified Pi provider profile" and "Image with the common toolset".
- **Entrypoint requirement added:** "Runtime image entrypoint and home" states the `pi` entrypoint, `/hull-home` and `HULL_QUARTZ_CONFIG_DIR=/hull-home/.pi` from `Containerfile` and the profile.

**Exception reasons edited.** `container-launcher` "Offline is the default runtime mode" names "Runtime modes with a profile default". `runtime-image` "The runtime image starts Bash" names `container-session` "Runtime image entrypoint and home".

**Checks.**
- `python3 -I tools/propagate.py ../hull-quartz hull-ref-22 HEAD` from `hull-core`: `requirement work: 2`, both `range` (`session-container-engine` "Nested containers have no default task limit" and "Nested engine defaults and PID-namespace-safe reconciliation", both missing).
- `openspec validate --specs`: 23 passed, 0 failed.
- `git diff --check`, `python3 -I ../hull-core/tools/legacy-names.py .` and the title search outside archive and validation record: passed.
- `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-wrapper-specs-fixes`: passed.
- Own-capability check: no restatement remains; each split states only the agent's part; an own requirement states the `pi` entrypoint of `Containerfile`.

No runner mode covers these specification and document changes.

### Warning fixes after verification (2026-12-24)

**Housekeeping.** Branch `align-wrapper-specs-warnings` from `main`. Product specs take the reference texts of group 13: `runtime-image` "The runtime image home and working directory" and "The runtime image provides the common toolset" added, "The runtime image sets the default editor" removed, and `container-launcher` "Session containers carry one ownership label" added with `io.hull-quartz` names.

**Revised own-capability decisions.**
- `container-session` "Image with the common toolset" supersedes the 10.2 decision `agent rule` with `split`: the pinned base and absence of OpenSpec are `runtime-image` "Runtime image inputs are pinned"; the common package list is `runtime-image` "The runtime image provides the common toolset"; Python 3, Bubblewrap and `nano` have product requirements of their own; the entrypoint is stated by `container-session` "Runtime image entrypoint"; the requirement keeps `pi` CLI availability and the absence of a caller identity.
- `container-session` "Runtime image entrypoint and home" becomes "Runtime image entrypoint" (supersedes the entrypoint requirement added after the 10.2 list): it states only the `pi` entrypoint; `Containerfile` sets no configuration variable (the shared launcher sets `HULL_QUARTZ_CONFIG_DIR`), and `runtime-image` "The runtime image home and working directory" states the home and working directory.

**Exceptions edited.** `runtime-image` "The runtime image starts Bash" carries the new digest `f35bfa64762ef87e6b6ba51e443bcbd08c8c2741ce2171fbb33c13501cc1c855` and names `container-session` "Runtime image entrypoint".

**Checks.**
- `python3 -I tools/propagate.py ../hull-quartz hull-ref-22 HEAD` from `hull-core`: `requirement work: 2`, both `range` (`session-container-engine` "Nested containers have no default task limit" and "Nested engine defaults and PID-namespace-safe reconciliation", both missing); no stale, unknown or unneeded exception.
- `openspec validate --specs`: 23 passed, 0 failed.
- `git diff --check`, `python3 -I ../hull-core/tools/legacy-names.py .` and the title and sentence search outside archive and validation record: passed.
- Image check: each `runtime-image` product requirement that names an image fact and the own entrypoint requirement match `Containerfile`; "The runtime image starts Bash" is declared `omitted`.
- `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-wrapper-specs-warnings`: passed.

No runner mode covers these specification and document changes.

## Real-account checks (2026-12-23)

The operator reported that they tested every version of `hull-quartz` pushed
to GitHub with a real account, in provider mode, on the Mac and on Windows.
That covers `v1.2.0` and `main` as pushed on 2026-12-23, both with Pi
1.10.0. The account was the operator's OpenCode Go subscription, through
the `pi` profile, the only one the policy declares.

This resolves the real-account follow-up of
[Agent CLI update (2026-12-20)](#agent-cli-update-2026-12-20).
Authenticated checks that older records list as not yet covered stay as
they are.

## Stale engine wording (2026-12-23)

The [`hull-ref-21` adoption](#adoption-of-hull-ref-21-2026-12-22) of the reference found text that still tied the session engine to the images of the toolchain library. A search of the family's current documents and specs by this update found the rest. Since `always-start-session-engine`, every session starts the engine unless `HULL_QUARTZ_ENGINE=0`. This maintenance update corrects:

- `AGENTS.md`: the Windows entry, toolchain library and host Podman delegation bullets.
- `SECURITY.md`: the session engine paragraphs said that sessions without image toolchains have no `CONTAINER_HOST` and that the engine starts when the library holds an image toolchain.
- `docs/setup.md`: the engine image paragraph said that sessions run the engine when the toolchain library holds image toolchains.
- `docs/setup.md`: the sentence on sessions before the one-time image store rebuild. They start their engine without the library's image store and warn, as the scenario "Store written for fuse-overlayfs" of `session-container-engine` states, instead of starting without an engine.

`CHANGELOG.md` gains a `Fixed` entry under `[Unreleased]` for the setup guide and `SECURITY.md`.

The adoption applied the `always-start-session-engine` deltas to `session-container-engine`, but scenarios of this wrapper's own specs still tied the engine, or the absence of `CONTAINER_HOST`, to library images. They now follow the adopted requirement "Engine in every session". The edits are made in place in the main specs, as rule D4 of `define-two-cycle-process` applies adoption deltas. Changed lines:

- `openspec/specs/network-egress/spec.md` line 44, scenario "Unrestricted keeps current behavior": starts a private session engine unless `HULL_QUARTZ_ENGINE=0`, instead of "only when the library holds images".
- `openspec/specs/container-isolation/spec.md` lines 353 and 355: the scenario "Unrestricted session without library images" becomes "Unrestricted session without an engine", for a session started with `HULL_QUARTZ_ENGINE=0`. Its outcome is unchanged.

No code or test changes. The behavior is the one `hull-ref-21` brought.

A subagent on a cheaper, faster model ran the unit command from a prepared script, with its own scratch directory and one log per wrapper. Its report was checked against the logs. The other checks ran in the working session. None used the container engine.

| Check | Result |
| --- | --- |
| Reference `tools/legacy-names.py` on the wrapper, and `git diff --check main HEAD` | Passed. |
| `render_docs.py --check --target ../hull-quartz --tag hull-ref-22`, with the renderer of `hull-ref-22` | Passed. The renderer of `hull-core` `main` reports `docs/toolchains.md` as out of date, because `align-nested-task-limit` changed its template after the tag; the next adoption brings it. |
| `openspec validate --specs` | Passed: 17 items. With `--strict`, 10 items fail on 30 warnings, "Requirement text is very long (>500 characters)", the same as on `main`; the changed scenarios add or remove none. |
| `HULL_TEST_TMPDIR=<scratch directory> python3 -B -m unittest -v tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_release_packaging`: the host unit modules of the adoption checklist, and the changelog tests | Passed: 92 tests, none skipped. |
| `privacy.py staged` before each commit, and `privacy.py check --ref refs/heads/fix-stale-engine-wording` | Passed. |

No runner mode or other check covers these files, so none is unavailable.

### Follow-up after closure

- Check hosted CI after the operator pushes `main`.

## Adoption of `hull-ref-22`: 2026-12-23

**Adopted.** `hull-core` tag `hull-ref-22`, commit `439f7409ac242912037f36332bb44010534fdf12`, from `hull-ref-21`. `tools/propagate.py` copied three changed shared files, with none added or removed: `tests/guard_runtime_fixture.py`, `tests/test_session.py` and `tests/test_setup.py`. The `tests/test_reference_copy.py` manifest moved to the tag, and the tag and commit moved in `AGENTS.md`, `CONTRIBUTING.md`, `README.md`, `docs/setup.md` and `docs/network-contract.md`. The plan printed no `review:` or `migration:` line.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/a0bd1ece3745ae9e3ceeb2b08eb60c03f32c9821/docs/validation.md#tag-hull-ref-22-2026-12-22) holds the reference's checks of the shared files. Its one reference change, `host-runs-on-wsl-and-macos`, has no spec in this wrapper, and its changelog entry concerns only the reference's setup guide. The adoption checklist used map SHA-256 `d520288993127d23a4577539550c30a9d13c40e711ac65e60a59bc68d6653e56`.

**Wrapper edit.** `tests/test_setup_wrapper.py` no longer replaces the fake engine's `amd64` architecture: the shared fake engine now reports the host's architecture. Its other setup cases passed on `aarch64` without the substitution.

**Session.** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, Python 3.11.2, with the workspace on `virtiofs` and `/tmp` `noexec`, and a rootless Podman 6.2.1 engine over TCP without registry access. A subagent on a cheaper, faster model ran a prepared script with private workspace `HULL_TEST_TMPDIR` and `TMPDIR` directories and one log per command. Its report was checked against the logs. None of these checks used the container engine.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 62 tests. |
| Beyond the checklist: `python3 -m unittest tests.test_setup_wrapper`, which imports the copied `tests/test_setup.py` | 16 tests, 1 error: `test_mirror_questionnaire_requires_acknowledgement_and_skips_authentication` stops at its first `AF_UNIX` socket (`EPERM`), before setup runs, so the architecture path it covers is not reached in this session. The other cases passed. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| Reference renderer, `--check --target ../hull-quartz --tag hull-ref-22` | Passed. |
| `git diff --check` | Passed, on the working tree before the commit. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable: `localhost/hull-quartz:latest` is absent, and the session engine cannot resolve the image registry to build it. |
| CI-equivalent packaging dry-run at adoption commit `08198e8edb595d35f200935ea88deb742aad4bf6` | Passed (`--source-repository yarilc/hull-quartz`, `--source-revision 08198e8edb595d35f200935ea88deb742aad4bf6`, `SOURCE_DATE_EPOCH=1797984826`, `sha256sum -c SHA256SUMS` OK). `Verified hull-quartz-v1.2.0.tar.gz and hull-quartz-v1.2.0.zip (91 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The temporary archives were removed. |
| `python3 -I .github/scripts/privacy.py staged` and `check --ref refs/heads/adopt-hull-ref-22` | Passed. |

**Unix socket case (2026-12-23).** The session host denies `AF_UNIX` sockets, so the pending case ran in the container `localhost/docgen:1.1.0` (`arm64`, image `4ce4647d9189`, Python 3.12.3), where they work. The engine was the session's rootless Podman 6.2.1 on the same Linux `aarch64` host, kernel `7.2.11-300.fc45.aarch64`. The container ran as user 1000 with `--network none`, the checkout mounted read-only and `PYTHONDONTWRITEBYTECODE=1`. `HOME` and `HULL_TEST_TMPDIR` pointed to a private `0700` tmpfs owned by that user, because setup refuses an installation path under the world-writable `/tmp` ("Unsafe protected path"). The run wrote its own log, read in the working session.

| Check | Result |
| --- | --- |
| `python3 -m unittest -v tests.test_setup_wrapper.SetupWrapperTests.test_mirror_questionnaire_requires_acknowledgement_and_skips_authentication` at `main` `575724ab7e75f6e73149f10226e240e98370bb84` | Passed: 1 test. Setup accepted the fake engine's `arm64` platform, and the later mirror run reached the installation plan. |

The shared fake engine of `hull-ref-22` therefore replaces the architecture substitution this wrapper dropped on `aarch64` too. No file changed.

Follow-up after closure:

- On WSL or the macOS Podman Machine, from `hull-core`, at the next product release: `bash tools/adoption-run.sh ../hull-quartz hull-ref-15 <new reference>` (pending). It runs `--setup-runtime` and the other runner modes in full.
- Where Unix sockets are available: `test_mirror_questionnaire_requires_acknowledgement_and_skips_authentication`: passed, see "Unix socket case (2026-12-23)" above. It confirms the shared fake engine's architecture on `aarch64`.
- Check hosted CI after the operator pushes the merge.

## Runtime runner comment placement (2026-12-22)

The lines added by [host-runs-on-wsl-and-macos](#change-host-runs-on-wsl-and-macos-2026-12-22)
separated the temporary storage comment in `tests/run-runtime.sh` from the
`podman run` it explains. The comment now sits directly above that command.
No command line changed, so no test or changelog entry changes.

| Check | Result |
| --- | --- |
| Non-comment lines of `tests/run-runtime.sh` compared with `main` | Identical. |
| `bash -n tests/run-runtime.sh`, `git diff --check` and the reference legacy-name check | Passed. |
| `privacy.py staged` and `privacy.py check --ref refs/heads/polish-host-run-procedure` | Passed. |
| ShellCheck | Unavailable. The pinned ShellCheck image was absent, and the session engine could not resolve the image registry. |

### Follow-up after closure

- Check hosted CI after the operator pushes the merge.

## Change: host-runs-on-wsl-and-macos (2026-12-22)

On SELinux engines, the runtime runner disables labels for the container
that mounts the engine socket. The containers it starts retain their labels.
It continues to forward both sample overrides when set. Setup acceptance compares the stable
fields and permissions of reports that require requalification. Reusable reports still
require identical bytes.

`tests/test_runtime.py` selects the admitted Alpine 3.25.1 children `sha256:4982316723c1242097cdb63f1362899011d8f95168da8a619a774453b7d9e1c1` (`amd64`) and `sha256:b5ac4df5e99669dffdfe70f57cf3002dc86c84de66424814811c8c035428ed4a` (`arm64`). [Alpine pin admission](https://github.com/yarilc/hull-core/blob/ac7cbfe45377ed8ba2e18351204abb052e6a5100/docs/validation.md#change-migrate-guard-compiler-alpine-2026-12-19)

The working session used Linux `aarch64`, Python 3.11 and a rootless session
Podman engine. The unit runs used separate private workspace directories.

| Check | Result |
| --- | --- |
| Adoption unit command (`test_reference_copy`, `test_alignment`, `test_agent_profile`, `test_image_pins`, `test_setup_wrapper`) | 86 passed, 1 error on both this branch and `main`. `test_mirror_questionnaire_requires_acknowledgement_and_skips_authentication` could not create an `AF_UNIX` socket in this session (`EPERM`). |
| `bash -n tests/run-runtime.sh`, Python compile, legacy-name and diff checks | Passed. The old Alpine pin is absent from `tests/`. |
| Stubbed Podman and synthetic qualification reports | Passed. The six combinations verified SELinux on and off with populated, unset and empty sample overrides. The report checks accepted refreshed measurement fields and rejected changes to the identity, permissions and reusable bytes. |
| CI-equivalent packaging of `b18d565e0ca51d5ca950f163f7606f4fabdd402f` | Passed with `--source-repository yarilc/hull-quartz`, `--source-revision b18d565e0ca51d5ca950f163f7606f4fabdd402f` and `SOURCE_DATE_EPOCH=1797981469`. `sha256sum -c SHA256SUMS` passed. `Verified hull-quartz-v1.2.0.tar.gz and hull-quartz-v1.2.0.zip (91 files): identical trees, manifest complete, --hull-version and --hull-help passed`. |
| `privacy.py staged` and `privacy.py check --ref refs/heads/host-runs-on-wsl-and-macos` | Passed. |
| ShellCheck, `--setup-runtime` and the default runtime mode | Unavailable. The pinned ShellCheck and wrapper runtime images were absent. The session engine could not resolve the image registry. |

### Follow-up after closure

- Run this wrapper's adoption checklist on WSL or the macOS Podman Machine
  at the next product release. Include the runtime checks listed as unavailable.
- Check hosted CI after the operator pushes the merge.
- Keep the wrapper test's fake engine architecture substitution until the next reference adoption supplies it.

## Adoption of `hull-ref-21`: 2026-12-22

**Adopted.** `hull-core` tag `hull-ref-21`, commit `ac7cbfe45377ed8ba2e18351204abb052e6a5100`, from `hull-ref-20`. `tools/propagate.py` copied 46 changed shared files, with none added or removed: `.github/scripts/package_release.py`, `.github/scripts/privacy.py`, `launcher/core.sh`, `launcher/engine/containers.conf`, `network/README.md`, `network/agent_profile.py`, `network/control.py`, `network/hull-fetch`, `network/mirror_policy.py`, `network/proxy.py`, `network/qualification_probe.py`, `network/qualification_proxy.py`, `network/qualification_records.py`, `network/qualify.py`, `network/relay.py`, `network/session.py`, `setup/acl.py`, `setup/common.py`, `setup/engine.py`, `setup/netlog.py`, `setup/setup.py`, `setup/toolchains.py`, `tests/fake_podman.py`, the eight fixture help files `tests/fixtures/{agent,shell-agent}/help/{acl,main,netlog,toolchain}.txt`, `tests/test_acl.py`, `tests/test_alignment.py`, `tests/test_engine.py`, `tests/test_guard.py`, `tests/test_launcher.py`, `tests/test_macos_launcher.py`, `tests/test_netlog.py`, `tests/test_network_policy.py`, `tests/test_qualification.py`, `tests/test_release_packaging.py`, `tests/test_session.py`, `tests/test_setup.py`, `tests/test_tls_proxy.py`, `tests/test_toolchains.py` and `tests/windows/shim_tests.ps1`. The `tests/test_reference_copy.py` manifest moved to the tag. `README.md`, `docs/{mirrors,security,toolchains,windows}.md` and `help/{acl,main,netlog,toolchain}.txt` were re-rendered from `hull-core`'s templates, and the tag references in `AGENTS.md`, `CONTRIBUTING.md`, `docs/setup.md` and `docs/network-contract.md` moved to `hull-ref-21`. The 13 commit-pinned record links of `docs/network-contract.md` were kept unchanged. The plan listed no `review:` or `migration:` line.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/ac7cbfe45377ed8ba2e18351204abb052e6a5100/docs/validation.md#release-hull-ref-21-2026-12-22) lists the 13 reference changes the tag carries and holds the reference's checks of the shared files, with its runner modes. The adoption checklist used map SHA-256 `8219f96c605262d19e594a56823e48a248eb02e950c80f8467145236d72efea9`.

**Wrapper edits:**

- The `[Unreleased]` section of `CHANGELOG.md` carries the reference's entries since `hull-ref-20`, worded for this wrapper: tunnel grants, `--hull-netlog --denied`, `HULL_QUARTZ_ENGINE`, the engine's CPU budget and exec cleanup, the engine in every session, `HULL_QUARTZ_TOOLCHAINS=0` keeping the engine (breaking) and the mirror sessions' CONNECT frontend, and the advanced setup fix for a profile without shared directories.
- `tests/test_wrapper.py`, `RuntimeTests` in `tests/test_runtime.py` and `tests/test_network_runtime.py` set `HULL_QUARTZ_ENGINE=0` by default, as the reference's harnesses do (design D8 of `always-start-session-engine`). `SessionEngineTests` keeps the engine.
- In `SessionEngineTests`, `test_no_engine_without_library_images` became `test_engine_without_library_images`, as in the reference: without library images a session now has an engine on `tcp://127.0.0.1:2375` with an empty image store.
- Mirror sessions now run the CONNECT frontend (`add-acl-tunnel-grants`): in `tests/test_wrapper.py`, `test_mirror_keeps_pi_settings_and_native_arguments` expects the relay switch `--mirror-with-provider`, and checks that the session's only `HTTPS_PROXY` is `http://127.0.0.1:18080`, never the host proxy. The host run of the unchanged test failed on the old switch.

**Specs.** By rule D4 of `define-two-cycle-process`, the reference deltas were applied directly to this wrapper's main specs, with no wrapper OpenSpec change. Each requirement is a three-way merge of this wrapper's text, the reference's `hull-ref-20` text and its `hull-ref-21` text, with this wrapper's names:

- `network-egress`, from `add-acl-tunnel-grants`: "Restricted sessions have no direct external path" merged word by word without conflict; "Client compatibility does not establish enforcement" merged by hand: the reference's edit applied to this wrapper's wording; "Credential-free local enforcement qualification" merged word by word without conflict.
- `session-container-engine`, from `always-start-session-engine` and `tune-session-engine-capacity`: "Engine for sessions with library images" was renamed "Engine in every session". "Engine in every session" merged word by word without conflict; "Engine mounts only the workspace and the image store" merged word by word without conflict; "Engine documentation" merged word by word without conflict. "Engine storage on kernel overlay" and "Engine budgets" were replaced, because this wrapper held the old reference text. "Empty image store at launch", "Engine errors name the opt-out", "Engine setting in wrapper help" and "Prompt cleanup of finished exec sessions" were added.
- `toolchain-library`, from `always-start-session-engine`: "Self-describing library for the agent" merged word by word without conflict; "Image removal waits for idle engines" merged word by word without conflict.
- `container-setup`, from `fix-hull-ref-20-adoption-defects`: "State mode explanation names the shared directories" was added.

The other reference changes carry no delta for a capability of this wrapper.

**Session.** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, Python 3.11.2, with the workspace on `virtiofs` and `/tmp` `noexec`. The session reached a shared rootless Podman 6.2.1 engine over TCP (client 4.3.1, `crun`, `cgroupfs`), and could not start a session container engine there (`newuidmap`), as the reference's record states.

- Claude Haiku subagents ran a prepared script with its own log: the checklist's unit command with a private workspace `HULL_TEST_TMPDIR`, then `tests/test_wrapper.py` with a native `TMPDIR`. A first run used a longer fixture path. Each report was checked against its log, and none of these checks used the container engine.
- `--hull-build` refuses a TCP engine, so `localhost/hull-quartz:latest` was built with `podman build --format docker`, the `build-ca` secret and the launcher's `build-inputs-hash` label `bb273bc01dce80b954c70d9982534a108f120242b28902024539ecfb97d5aad3` and the build argument `PI_VERSION=1.10.0`: image `9aaf2b2ee1b1b262117a9c955eafdd773e237f4c737eac1dadc4537cdeb5bbdc`, `arm64`. `localhost/hull-quartz-engine:latest` (`podman build --pull=never launcher/engine`) is image `7721eb39db932ce7a4326272579d8abdae8225607414264e20beb960d53cf177`, and `localhost/hull-quartz-guard-toolchain:development` is image `0af81efbad8d0c3dd46ca63c960248424aa313e32712e5d94db861ae7fbaa05d`, both the reference's images.
- The runner modes ran serially in the main session, on the working tree that became the adoption commit. A scratch copy of `tests/run-runtime.sh` ran from the checkout's absolute path and as the engine user (`--user 1000:1000`), because the session UID 501 cannot write the engine-owned test volume. It also bound the engine's own Unix socket, `/run/user/1000/podman/podman.sock`, in place of the lines that ask a Unix `CONTAINER_HOST` or the session user's socket for its path, because the session reaches the engine over TCP. The first queue run of this wrapper stopped at that lookup (exit 125) before any test. No other line changed.
- A sampler counted the running containers every second. No run had more than two.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_image_pins tests.test_setup_wrapper` | Passed: 87 tests, none skipped. The first run hit `AF_UNIX path too long` in `test_mirror_questionnaire_requires_acknowledgement_and_skips_authentication`, from the longer fixture path. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| Beyond the checklist: `python3 -m unittest tests.test_wrapper` on the host | 16 tests, 1 failure: `test_restricted_shell_and_probe_receive_no_yolo_notice`, because its isolated qualification home lies under the workspace fixture, and the launcher refuses a guest cache on `virtiofs`. It passed in `--wrapper` mode on native storage. |
| `bash tests/run-runtime.sh --setup-runtime`, `test_unrestricted_fresh_setup_and_shell` and `test_wrapper_built_runtime_passes_the_staleness_check` | Failed for the session's reason: setup's smoke session now starts the container engine (`always-start-session-engine`), and the engine did not start in this session: it did not answer as a rootless engine, or it was gone before its budget inspection (`no such container`). The reference's `--setup-runtime` failed the same way. |
| `bash tests/run-runtime.sh --qualification`, 56 of 62 cases | Passed, none skipped: the 54 `QualificationContracts` cases, `test_ordinary_report_check_interruption_preserves_shutdown_budget` and `test_record_publication_is_atomic_and_refuses_unsafe_paths`. |
| `bash tests/run-runtime.sh --wrapper` | Passed: 16 tests, none skipped. |
| `bash tests/run-runtime.sh`, 15 of 19 `RuntimeTests` cases | All passed, none skipped. `test_build_context_excludes_sensitive_and_unknown_inputs`, which failed at `hull-ref-20`, passed. Not run, because each needs a third container at once: `test_concurrent_reservation_with_stopped_container`, `test_process_rlimit_counts_per_container`, `test_containerized_caller_and_leftover_delegation_refusal` and `test_toolchain_library_sources_environment_and_read_only_mount`. |
| `bash tests/run-runtime.sh --network` | `NetworkRuntimeInstallation`: `test_checkout_installation_holds_every_qualified_file` passed. |
| Unavailable in the session | `bash tests/run-runtime.sh -k SessionEngineTests` (6 cases), the other `--setup-runtime` cases (`test_fresh_provider_new_terminal_rerun_offline_and_failed_update`, `test_mirror_setup_and_new_terminal_launch` and `test_provider_pi_transcript`), the other six `QualificationRuntime` cases of `--qualification` and the 6 `NetworkRuntime` cases of `--network`. They need at least three containers at once, and the session runs at most two; the session engine also cannot start here. |
| Reference renderer, `--check --target ../hull-quartz --tag hull-ref-21` | Passed. |
| `git diff --check` | Passed, on the working tree before the commit. |
| `openspec validate --specs --strict` (OpenSpec 2.4.1) | No errors. 30 warnings in 10 of 17 specs, the same requirements and messages as on `main`: all for requirement text that already exceeded 500 characters. |
| CI-equivalent packaging dry-run at adoption commit `381e044d8dbde775432e4c31059ee11436feff65` | Passed (`--source-repository yarilc/hull-quartz`, `--source-revision 381e044d8dbde775432e4c31059ee11436feff65`, `SOURCE_DATE_EPOCH=1797973546`, `sha256sum -c SHA256SUMS` OK). `Verified hull-quartz-v1.2.0.tar.gz and hull-quartz-v1.2.0.zip (91 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The temporary archives were removed. |
| `python3 -I .github/scripts/privacy.py check --ref refs/heads/adopt-hull-ref-21` | Passed. |

Follow-up after closure:

- On WSL or the native Linux host, from `hull-core`, at the next product release: `bash tools/adoption-run.sh ../hull-quartz hull-ref-20 hull-ref-21` (pending). It runs the runner modes in full, including those unavailable here.
- On a Windows host, from `hull-core`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1 (pending).
- On each host where this wrapper is installed (pending): rerun `--hull-setup`, because the engine image and the shared setup change, then open a session and confirm that its container engine starts.

## Change: fix-hull-ref-20-adoption-defects (2026-12-22)

The setup runtime tests answer `no` to the Pi sign-in prompt. The context
build test checks the relay's exit status and exact message in the existing
`&&` chain, so it works with the image's `pipefail` shell.

The baseline at `f3adae1` and the fix at `ef1a6fe` used the same `linux/arm64`
image, `e62e1d372073ed348c144cbbe62819994457ada971109fcf5cea6512e0493d5b`.
It was built as `localhost/hull-quartz:latest` in Docker format with
`build-inputs-hash` `ac49cc006b4277eeafeb62ed5f8f72274c1870b5509e2e41fbc4de38a07aaed3`
and `PI_VERSION=1.10.0` from `.version`. The scratch runner bound the
session engine's Unix socket and ran as engine UID and GID 1000. The
session ran Linux `aarch64`, Python 3.11.2 and rootless Podman 6.2.1
(client 4.3.1, cgroupfs). The runner images for baseline and fix were
`48cb3d3fb8e1` and `de379cb2a24e` for setup, and `4831c89f6aa1` and
`808db93cbc4c` for the build-context test. The tests used disposable state
and no Pi credentials.

| Runtime case | Baseline | Fix |
| --- | --- | --- |
| `test_unrestricted_fresh_setup_and_shell` | Reached `Sandbox: ready`, then `Choose one of: yes, no` and the 180-second PTY timeout | Passed |
| `test_wrapper_built_runtime_passes_the_staleness_check` | Built the runtime and reached `Sandbox: ready`, then the same prompt and timeout | Passed |
| `test_build_context_excludes_sensitive_and_unknown_inputs` | The relay printed the expected line, then the pipeline's exit 1 failed the build | Passed |

The mutation run (`5191ffc5c343`) dropped the `!network/relay.py` rule
temporarily. The context test failed in the build's `RUN` step when the
relay was absent. The original `.containerignore` was restored and checked
against `HEAD`.

Two Codex Luna subagents ran independent checks with private scratch
directories. The unit triad passed 63 cases. `legacy-names.py`,
`git diff --check` and the branch privacy check passed. The CI-equivalent
packaging dry-run at `ef1a6feeb30893375a62016c62c178d485a53f8f` passed
with `--source-repository yarilc/hull-quartz` and
`SOURCE_DATE_EPOCH=1797900019`. `sha256sum -c SHA256SUMS` passed for both
v1.2.0 archives. `--verify-archives` found identical trees, 91 manifest files
and passing `--hull-version` and `--hull-help` smoke checks.

**Follow-up after closure.** Pushed on 2026-12-22 at `3e094c3`
(`3e094c3ff4c73e6b7e026a9eb0315fb81183cfb2`). [Hosted CI passed](https://github.com/yarilc/hull-quartz/actions/runs/50938937982)
(`verify`, attempt 1, completed 2026-12-22T00:56:11Z). The full adoption
modes include restricted setup and nested engine cases that exceed the
session's two-container limit; those modes remain pending on WSL or native
Linux.

## Node.js 24 runtime base (2026-12-20)

This wrapper's part of the `hull-core` planned change
`migrate-hull-runtime-node24`, shipped in product release `v1.2.0`. The
admission, the Node.js 22 to 24 notes and the CLI engine constraints are in
`hull-core` `docs/validation.md`, "Change `migrate-hull-runtime-node24`".
The `hull-core` recheck at 2026-12-20T23:19Z admitted the Node.js 24 index
below: Docker Hub still served it, with no push after 2026-12-19T08:40:29Z,
and nodejs.org listed no Node.js 24.x newer than v24.24.0. The wrapper keeps
`hull-ref-20`.

- **Change:** the root `Containerfile` `FROM` line moves from
  `node:22-bookworm-slim@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070`
  to
  `node:24-bookworm-slim@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202`,
  the digest `hull-core` pins. Also edited: `Containerfile`, "Supply Chain" in `SECURITY.md`, `agent/policies/default.json` `tested.node` (`24 (image base)`), and the requirement "Image with the common toolset" of `openspec/specs/runtime-image/spec.md`, whose text names `docker.io/library/node:24-bookworm-slim`. `CHANGELOG.md`
  names the previous and new lines. No other pin changes.
- **Image:** `podman build --pull=never` on the session's aarch64 engine
  passed, with the Debian packages fetched over verified HTTPS. A first build without `--build-arg PI_VERSION` stopped, as the recipe requires, with "PI_VERSION build arg is required"; the build that passed takes the version from `.version`, as `agent_build_args` does. In the
  image (`a12f50b69c5a`): Node.js v24.24.0, npm 11.21.3, Debian 12.15,
  `libc6` 2.36-9+deb12u15, no `openspec`; `pi --version` printed `1.10.0`.
- **Unit tests on the session host** (`HULL_TEST_TMPDIR` on the workspace
  mount): `test_image_pins`, `test_agent_profile`, `test_network_policy`,
  `test_alignment` and `test_reference_copy` ran 89 tests, OK.
  `legacy-names.py` of `hull-core` and `git diff --check` passed.
- **`test_wrapper`** in `localhost/docgen:1.0.0`, because the session host
  denies Unix sockets: 16 tests, OK.
- **Unavailable in the session:** the runner modes of the adoption checklist
  (`--setup-runtime`, `--qualification`, `--wrapper`,
  `-k SessionEngineTests` and `--network`), the session engine and guard
  toolchain images they use, and a maintenance rebuild through the wrapper,
  because the session's Podman service is reached over TCP and the launcher
  accepts only a same-host Unix launch service; the amd64 image. They move to
  the host runs of product release `v1.2.0`.

## Reference changelog entries for v1.2.0 (2026-12-20)

A maintenance update before step 3 of the product release (`hull-core`
`docs/release-cycles.md`). This wrapper shipped `hull-ref-15` in `v1.1.0` and
adopted `hull-ref-16` to `hull-ref-20` without changelog entries. The
`## [Unreleased]` section now carries the reference's unreleased entries, as
completed in `hull-core` ("Changelog completion for v1.2.0"), with the
reference's variable prefix replaced by this wrapper's. An adoption line names
the reference range, and this wrapper's own entries stay in place.
`git diff --check` passed.

## Agent CLI update (2026-12-20)

One update check at 2026-12-20T01:29Z covered the six agent CLIs of the family,
under the admission policy in `hull-core` `docs/propagation.md` ("Updating pinned
upstream inputs"). This record holds this wrapper's input. OpenCode
(`hull-slate`) and Antigravity (`hull-cobalt`) were held: each has a younger
release under 36 hours whose fixes may touch the candidate.

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| Pi (`@earendil-works/pi-coding-agent`) | `1.8.0` | `1.9.0` (12-09T21:11Z GitHub), `1.9.1` (12-10T21:52Z), `1.10.0` (12-11T22:25Z npm, 12-11T22:48Z GitHub release) | none. The release notes of `1.9.0` to `1.10.0` were read: no hotfix | admit `1.10.0` | none |

- **Runtime:** `engines.node` stays `>=22.19.0`; the image base runs Node.js
  `v22.24.0`.
- **Static inventory:** the provider key variables of `env-api-keys` are
  identical, and no provider host is new. The provider library adds the Google
  sign-in hosts of `/login google-ai-ultra` (`1.9.0`). The `pi` profile does not
  allow them, so that sign-in is unavailable in provider mode. The Radius host
  `radius.earendil.com` was already present in `1.8.0`.
- **Behavior notes from the release notes:** extensions that register tools late
  from a `tool_call` handler must declare a pending namespace (`1.10.0`,
  breaking). `codemode.inlineBudget` now defaults to 0 (`1.9.0`).

- **Session checks** (Linux `aarch64`, Python 3.11.2, session engine Podman
  6.2.0): The modules `test_image_pins`, `test_agent_profile`,
  `test_network_policy`, `test_alignment`, `test_reference_copy`,
  `test_release_packaging`, `test_wrapper` and `test_setup_wrapper` ran 149
  tests on the branch and on `main`. 147 passed on both. Two failed on both for
  the session's reasons:
  `test_mirror_questionnaire_requires_acknowledgement_and_skips_authentication`
  (Unix socket path too long) and
  `test_restricted_shell_and_probe_receive_no_yolo_notice` (guest cache on
  virtiofs). The runtime test modules compile. `git diff --check`, the
  legacy-name check and the branch privacy check passed.
- **Image build:** `podman build --pull=never` from the pinned base built image
  `91bee627d374`. In a container with no network, a read-only root, all
  capabilities dropped and user 1000, the CLI reported `1.10.0`.
- **Packaging:** the release packaging dry-run and `--verify-archives` passed
  at the record commit.
- **Unavailable in the session:** the runner modes, which need a protected
  installation, the guard and more than two containers.

Follow-up after closure:

- On each host, rebuild with `HULL_QUARTZ_MAINTENANCE=1 --hull-build` and rerun
  `--hull-setup`, because the runtime image identity changes.
- A provider session with a real account, separately authorized by the
  operator: passed, see "Real-account checks (2026-12-23)" above.

## Adoption of `hull-ref-20`: 2026-12-19

**Adopted.** `hull-core` tag `hull-ref-20`, commit `1c2859840711160633d319274258df359e025ba0`, from `hull-ref-19`. `tools/propagate.py` copied 15 shared files: `.github/scripts/package_release.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `launcher/engine/Containerfile`, `network/Containerfile`, `network/README.md`, `network/control.py`, `network/guard-build.Containerfile`, `tests/test_alignment.py`, `tests/test_guard.py`, `tests/test_launcher.py`, `tests/test_platform.py`, `tests/test_release_packaging.py`, `tests/test_setup.py` and `.github/scripts/privacy.py`. The privacy gate `.github/scripts/privacy.py` is new in this wrapper. The `tests/test_reference_copy.py` manifest moved to the tag, `README.md` was re-rendered from `hull-core`'s templates, and the tag references in `AGENTS.md`, `CONTRIBUTING.md`, `docs/setup.md` and `docs/network-contract.md` moved to `hull-ref-20`. The 39 commit-pinned record links of `docs/network-contract.md` were kept unchanged.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/1c2859840711160633d319274258df359e025ba0/docs/validation.md#release-hull-ref-20-2026-12-19) lists the changes the tag carries and holds the reference's checks of the shared files, with its runner modes. The adoption checklist used map SHA-256 `8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608`.

**Wrapper edits.** None. The two `AGENTS.md` lines that name `.github/scripts/privacy.py` belong to the family block, and they are correct now that the file exists. `migration_notes()` returns `[]`.

**Specs.** The archived change `2026-12-19-adopt-hull-ref-20` synced `network-egress` with `fix-non-dumpable-guard-tests`. In "Restricted sessions run the application under a confined init", the waiting guard is non-dumpable, and the "Confined supervisor" scenario adds that the application cannot list the waiting guard's descriptors or open its memory. The block starts from this wrapper's text, which already carried the reference's wording, and keeps every scenario.

**Session.** Linux `aarch64`, Python 3.11.2, private `0700` workspace-mounted `HULL_TEST_TMPDIR` (`/tmp` is `noexec`). One Claude Haiku subagent ran a prepared script with its own log: the unit triad, `legacy-names.py`, `git diff --check`, the tagged render check, `openspec validate --specs --strict` against `main`'s warnings, the packaging dry-run at the adoption commit and the privacy check of the branch. Its report was checked against its log, and none of these checks used the container engine.

The runner modes ran serially in the main session, on the session's TCP-connected Podman 6.2.0 engine, by the method of the reference's "Release `hull-ref-20`" record:

- `--hull-build` refuses a TCP engine, so `localhost/hull-quartz:latest` was built with `podman build --format docker` and the launcher's `build-inputs-hash` label `d8e2ebc22591e0a8c585cacbed3cf6b18c51045bdd4a5da1210b496371ed8bd4`: image `16f042213607e7b2db5048dd69071f06314ef23bf1243c61dd0ea857c041ed21`, `arm64`. The guard toolchain `localhost/hull-quartz-guard-toolchain:development` was built from `network/guard-build.Containerfile` on Alpine 3.25.1: image `4dcdcb7b36995d7e7bf69f8de738ec627599fac002081496fe102d461f7c0964`.
- A scratch copy of `tests/run-runtime.sh` ran from the checkout's absolute path and as the engine user (`--user 1000:1000`), because the session UID 501 cannot write the engine-owned test volume. It also bound the engine's own Unix socket, `/run/user/1000/podman/podman.sock`, in place of the lines that ask a Unix `CONTAINER_HOST` or the session user's socket for its path and rootless state: the session reaches its rootless engine over TCP. The runner image is built from `tests/Containerfile.runner` on each run. No other line changed.
- A sampler counted the running containers every second. No run had more than two: the runner and one test container.

**Failures not caused by the adoption.** The runner modes found two defects in this wrapper's runtime tests. `test_unrestricted_fresh_setup_and_shell` and `test_build_context_excludes_sensitive_and_unknown_inputs` fail the same way on a worktree of `main` (`72b3cb4`, before the adoption) with the same runtime image: the adoption changes no image input and no wrapper test. `test_wrapper_built_runtime_passes_the_staleness_check` gives setup the same answers.

- `test_setup_runtime.py` answers `n` to "Run Pi pi sign-in now?". Setup accepts only `yes` or `no` ("Choose one of: yes, no") and asks again, so the PTY waits until its 180-second timeout.
- The runtime image declares `SHELL ["/bin/bash", "-o", "pipefail", "-c"]`, which the docker-format build keeps, as `--hull-build` builds it. In `test_build_context_excludes_sensitive_and_unknown_inputs`, the pipeline `python3 /context/network/relay.py 2>&1 | grep -Fx ...` therefore fails on the relay's expected non-zero exit, although `grep` printed the expected line.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 63 tests, none skipped. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash tests/run-runtime.sh --setup-runtime`, the two unrestricted cases | Failed, not caused by the adoption. `test_unrestricted_fresh_setup_and_shell` and `test_wrapper_built_runtime_passes_the_staleness_check` reached "Sandbox: ready", then stopped at the sign-in prompt (`PTY completion timeout` after 180 seconds). |
| `bash tests/run-runtime.sh --qualification`, 50 of 56 cases | Passed, none skipped: the 48 `QualificationContracts` cases, and `test_ordinary_report_check_interruption_preserves_shutdown_budget` and `test_record_publication_is_atomic_and_refuses_unsafe_paths`, the two `QualificationRuntime` cases the reference ran. |
| `bash tests/run-runtime.sh --wrapper` | Passed: 16 tests, none skipped. |
| `bash tests/run-runtime.sh --network`, `NetworkRuntimeInstallation` | `test_checkout_installation_holds_every_qualified_file` passed. |
| Unavailable in the session | `bash tests/run-runtime.sh -k SessionEngineTests` (6 cases), the other `--setup-runtime` cases (`test_fresh_provider_new_terminal_rerun_offline_and_failed_update`, `test_mirror_setup_and_new_terminal_launch` and `test_provider_pi_transcript`), the other six `QualificationRuntime` cases of `--qualification` and the 6 `NetworkRuntime` cases of `--network`. They need at least three containers at once, and the session runs at most two: the runner beside a session and its engine, the restricted setup's qualification, the qualification peer and probe, and the guarded proxy and agent. The session engine also never reached readiness in this session (`newuidmap`), as the reference's record states. |
| Beyond the checklist: `bash tests/run-runtime.sh`, 15 of 19 `RuntimeTests` cases | 14 passed and none skipped. `test_build_context_excludes_sensitive_and_unknown_inputs` failed, not caused by the adoption (see above). Not run, because each needs a third container at once: `test_concurrent_reservation_with_stopped_container`, `test_process_rlimit_counts_per_container`, `test_containerized_caller_and_leftover_delegation_refusal` and `test_toolchain_library_sources_environment_and_read_only_mount`. |
| Reference renderer, `--check --target ../hull-quartz --tag hull-ref-20` | Passed. |
| `git diff --check` | Passed, between `main` and the adoption commit, and on the working tree. |
| Strict validation of `adopt-hull-ref-20` | Valid, with no warnings. The archive's proposal check warned that the Why section exceeded 1000 characters, and it was shortened to 745 characters before the commit. |
| `openspec validate --specs --strict` after the archive | No errors. 30 warnings in 10 of 17 specs, the same requirements and messages as on `main`: all for requirement text that already exceeded 500 characters. |
| CI-equivalent packaging dry-run at adoption commit `9e5672e11a636f76fae06eed261cb102427316e0` | Passed (`--source-repository yarilc/hull-quartz`, `--source-revision 9e5672e11a636f76fae06eed261cb102427316e0`, `SOURCE_DATE_EPOCH=1797715842`, `sha256sum -c SHA256SUMS` OK). `Verified hull-quartz-v1.1.0.tar.gz and hull-quartz-v1.1.0.zip (91 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The temporary archives were removed. |
| `python3 -I .github/scripts/privacy.py check --ref refs/heads/adopt-hull-ref-20` | Passed. |

Follow-up after closure:

- Pushed on 2026-12-19 at `9597412`. [Hosted CI failed at Host unit tests](https://github.com/yarilc/hull-quartz/actions/runs/50550963428). The fix-wrapper-image-pin-tests change corrects the guard recipe's unpinned package test.
- The two test defects were addressed and the three affected runner cases passed. [Change validation](#change-fix-hull-ref-20-adoption-defects-2026-12-22).
- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-quartz hull-ref-19 hull-ref-20` (pending). It runs the runner modes in full, including those unavailable here.
- On each host where this wrapper is installed (pending): rerun `--hull-setup`, because the proxy, engine and guard images change, then confirm restricted qualification.

## Adoption of `hull-ref-19`: 2026-12-17

**Adopted.** `hull-core` tag `hull-ref-19`, commit `7d06d4ec04ba8ab26c66ad04331ae48375f28502`, from `hull-ref-18`. `tools/propagate.py` copied 10 shared files: `launcher/engine/Containerfile`, `launcher/engine/storage.conf`, `network/qualify.py`, `setup/engine.py`, `setup/setup.py`, `setup/toolchains.py`, `tests/test_engine.py`, `tests/test_qualification.py`, `tests/test_setup.py` and `tests/test_toolchains.py`. The `tests/test_reference_copy.py` manifest moved to the tag, `README.md` and `docs/toolchains.md` were re-rendered from `hull-core`'s templates, and the tag references in `AGENTS.md`, `CONTRIBUTING.md`, `docs/setup.md` and `docs/network-contract.md` moved to `hull-ref-19`. The 13 commit-pinned record links of `docs/network-contract.md` were kept unchanged.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/7d06d4ec04ba8ab26c66ad04331ae48375f28502/docs/validation.md#release-hull-ref-19-2026-12-17) holds the shared fixture unit results, Python 3.9 compilation and the packaging dry-run, and cites the macOS runtime evidence for the kernel-overlay engine. The adoption checklist used map SHA-256 `0b396a568f311178a932e50a7136dc31ba3e71730b98e8c822292a438e3e7bb4`.

**Wrapper edits:**

- `docs/setup.md` carries the reference's one-time image store rebuild, after its shared-store paragraph and before "The previous release is retained.": setup checks `.images/storage/overlay/.has-mount-program`, deletes an old-format store without image toolchains after consent, and otherwise stops with the steps for macOS and Windows (recreate the machine, restore, and rebuild the local images with their kits) and for native Linux (remove, rerun setup, add again).
- `SECURITY.md` names `/dev/net/tun` and no FUSE device among the engine's hardening exceptions; its paragraph was reflowed.

The plan's `migration:` lines are gone (`migration_notes()` returns `[]`).

**Specs.** The archived change `2026-12-17-adopt-hull-ref-19` synced `session-container-engine`, `toolchain-library` and `container-setup` with `use-native-overlay-in-session-engine` and `rebuild-local-images-after-machine-recreation`. It added `Engine storage on kernel overlay`, `Old-format image store is refused`, `Restore reports local images lost with the machine`, `Setup deletes an empty old-format image store` and `Setup stops on an old-format store with image toolchains`; it added `Local images on machine hosts are documented` in the reference's final text: this wrapper never synced it from `document-machine-lease-contract`. The modified requirements start from this wrapper's own text and carry only the reference's edits.

**Session.** Linux `aarch64`, Python 3.11.2, private `0700` workspace-mounted `HULL_TEST_TMPDIR` (on `fuseblk`; `/tmp` is `noexec`). One Claude Haiku sub-agent per wrapper ran the unit triad, `legacy-names.py`, `git diff --check`, the tagged render check and strict OpenSpec validation on the uncommitted adoption, each report checked against its log; none of them used the container engine. The serial runner probes and the packaging dry-run ran in the main session, on the session's TCP-connected Podman 6.2.0 engine.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 63 tests, none skipped. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash tests/run-runtime.sh` modes `--setup-runtime`, `--qualification`, `--wrapper`, `-k SessionEngineTests`, `--network` | Unavailable (exit `1`) because `localhost/hull-quartz:latest` is not built in this session (`Build the Pi image first`). |
| Reference renderer, `--check --target ../hull-quartz --tag hull-ref-19` | Passed. |
| `git diff --check` | Passed, against `main`, on the uncommitted adoption (untracked files included) and again on the adoption commit. |
| Strict validation of `adopt-hull-ref-19` | Valid, with no warnings. |
| `openspec validate --specs --strict` after the archive | No errors. 30 warnings in 10 of 17 specs, the same requirements and messages as on `main`: all for requirement text that already exceeded 500 characters. No added or modified requirement crosses the limit. |
| CI-equivalent packaging dry-run at adoption commit `bf3b3d1161acfea9098a97bc89080f46c182bbd5` | Passed (`--source-repository yarilc/hull-quartz`, `--source-revision bf3b3d1161acfea9098a97bc89080f46c182bbd5`, `sha256sum -c SHA256SUMS` OK). `Verified hull-quartz-v1.1.0.tar.gz and hull-quartz-v1.1.0.zip (91 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The temporary archives were removed. |

Follow-up after closure:

- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-quartz hull-ref-18 hull-ref-19` (pending). It covers the runner modes that need the wrapper's image.
- On each host where this wrapper is installed (pending): rerun `--hull-setup`, rebuild an old-format image store once as `docs/setup.md` describes, then open a Pi session with a library image and confirm that its engine runs on kernel overlay.

## Adoption of `hull-ref-18`: 2026-12-15

**Adopted.** `hull-core` tag `hull-ref-18`, commit `93259e4095c57536d51be6c6b385d43907f9dd48`, from `hull-ref-17`. `tools/propagate.py` copied 34 shared files and added `setup/cache.py`, `tests/test_cache.py`, `tests/fixtures/agent/help/cache.txt` and `tests/fixtures/shell-agent/help/cache.txt`. The `tests/test_reference_copy.py` manifest moved to the tag, and `README.md`, `docs/{linux,macos,windows,mirrors,security,toolchains}.md` and `help/{main,cache}.txt` were re-rendered from `hull-core`'s templates.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/93259e4095c57536d51be6c6b385d43907f9dd48/docs/validation.md#release-hull-ref-18-2026-12-15) holds the shared fixture unit results, Python 3.9 compilation, PowerShell checks and the packaging dry-run. The adoption checklist used map SHA-256 `df93ba54c90bc8562e50f4a050d9ea60c9992c1de0c859f469f8743b954051a3`.

**Wrapper edits:**

- `agent/profile.json` empties `native.shared_dirs` (it held `.agents`) and drops `private_shared_dirs`; `.pi` stays the private configuration home, and the profile declares no `native.cache_dirs`, `native.scratch_dirs` or `native.exec_tmp`. `agent/launcher.sh` mirrors it with `AGENT_SHARED_DIRS=()`, `AGENT_PRIVATE_SHARED_DIRS=0`, `AGENT_CACHE_DIRS=()` and `AGENT_SCRATCH_DIRS=()`. The values match the tag's `setup/family-paths.json`.
- `agent/launcher.sh` drops `pi_gitconfig`, `agent_mounts` and the `HULL_QUARTZ_GITCONFIG` and `HULL_QUARTZ_NPM_CACHE_SIZE` checks of `agent_validate`, which keeps the `HULL_QUARTZ_PROVIDER` check; `agent/help.txt` drops both variables. The host `~/.gitconfig` is never mounted, the npm cache lives in the guest-scratch home or, with `HULL_QUARTZ_STATE_DIR`, in the core's `/hull-home/.npm` guest cache overlay, and the core mounts global skills `ro,nosuid,nodev` only for the exact `HULL_QUARTZ_AGENTS_DIR=1`. `README.md` and `help/main.txt` were re-rendered after these edits.
- `agent/readme-notes.md`, `SECURITY.md`, `AGENTS.md` and `docs/network-contract.md` describe the read-only skills opt-in, the absent host gitconfig, the npm cache in guest storage and the 128, 64 and 32 MiB `tmpfs` sizes. `docs/setup.md` carries the reference's SELinux labeling paragraph, names `shared/.agents` as the optional read-only skills directory and drops the Windows forwarding note for `HULL_QUARTZ_NPM_CACHE_SIZE`.
- `tests/test_wrapper.py` replaces the gitconfig and npm `tmpfs` cases: no gitconfig argument for any `HULL_QUARTZ_GITCONFIG` value, with or without the file; no npm `tmpfs` or bind in shared mode; one isolated `/hull-home/.npm` from the guest project cache (`home-npm`, `noexec`); the exact `.agents` opt-in mounted `ro,nosuid,nodev` in shared and isolated state; and a refusal before the engine for a missing skills directory. Like the reference's tests, it points `XDG_CACHE_HOME` and `XDG_STATE_HOME` at a native temporary directory when its base lies on a host share, ignores per-session scratch paths when it compares engine arguments, and clears both variables for the qualification probe. `tests/test_runtime.py` checks the `tmpfs` sizes, a `noexec` guest-scratch home without its own npm mount, an isolated npm cache outside the state directory, an absent `.gitconfig` even with the former opt-in, and the read-only `.agents` opt-in.

The plan's `migration:` lines are gone (`migration_notes()` returns `[]`), and `bash -n agent/launcher.sh` passes.

**Specs.** The archived change `2026-12-15-adopt-hull-ref-18` synced `container-setup`, `dependency-mirror`, `macos-launcher` and `windows-launcher` with the reference's storage changes, updated `container-isolation`, `container-launcher`, `network-egress` and `shared-launcher` for Pi's storage (replacing `Host Git configuration requires exact opt-in` with `Host Git configuration is never mounted`, removing `Pi npm cache from the agent part` and adding `Guest storage in the shared core`), and added the `storage-classes` and `guest-cache-management` specs.

**Session.** Linux `aarch64`, Python 3.11.2, private `0700` workspace-mounted `HULL_TEST_TMPDIR` (on `virtiofs`; `/tmp` is `noexec`). Parallel Claude Haiku sub-agents ran the unit modules, each report checked against its log. `tests.test_wrapper` also ran in `localhost/docgen:1.0.0` (Python 3.12.3, as root, `--network=none`, `HULL_TEST_TMPDIR` on the container's native root filesystem). The Docgen candidate and baseline runs shared the session's TCP-connected Podman 6.2.0 engine with each other and with the host runs; no failure came from that sharing. The first `tests.test_wrapper` run found two defects in the new test code (per-session scratch paths in the compared engine arguments, and inherited native `XDG_*` roots for the qualification probe); after the fix the module ran again on the host and in Docgen. The baseline is the wrapper's `main` at `hull-ref-17`, extracted with `git archive`. Static checks, the tagged render check, the serial runner probes and the packaging dry-run ran in the main session.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 63 tests, 1 skipped (`test_protected_path_and_writable_overlap`, needs `HULL_TEST_STATE_ROOT`). The sibling checks passed. |
| `python3 -m unittest tests.test_wrapper`, session host | 16 tests; 5 failing `RestrictedTests` methods in provider and mirror mode, where the synthetic installation's `network/control.py` cannot bind its `AF_UNIX` socket in this session (`Operation not permitted`), and the qualification probe part of `test_restricted_shell_and_probe_receive_no_yolo_notice`, which the core stops because the fixture home, and with it the probe's guest cache, lies on `virtiofs` (`guest cache directory must reside on native Linux guest storage`). On the `hull-ref-17` baseline 15 tests and the same 5 `AF_UNIX` methods fail. Only the probe part fails on the candidate alone, because `hull-ref-18` keeps guest storage off host shares; it passes in Docgen. |
| `python3 -m unittest tests.test_wrapper`, Docgen | Passed: 16 tests. The baseline passed its 15 tests there too. |
| `python3 -m unittest tests.test_setup_wrapper` | 16 tests; 1 error, `test_mirror_questionnaire_requires_acknowledgement_and_skips_authentication`, which cannot create its `AF_UNIX` socket in this session (`Operation not permitted`). The `hull-ref-17` baseline has the same 16 tests and the same error. Docgen cannot run this module: setup refuses to run as root there. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash tests/run-runtime.sh` modes `--setup-runtime`, `--qualification`, `--wrapper`, `default`, `--network` | Unavailable (exit `1`) because `localhost/hull-quartz:latest` is not built in this session (`Build the Pi image first`). |
| Reference renderer, `--check --target ../hull-quartz --tag hull-ref-18` | Passed. |
| `git diff --check`, `bash -n` on the entry, the core and the agent part | Passed. |
| Strict validation of `adopt-hull-ref-18` | No errors. 5 warnings, all for requirements whose text already exceeded 500 characters on `main`; no added or modified requirement crosses the limit. |
| markdownlint | Unavailable: no markdownlint binary or image, and nothing was pulled. A blank-line check for MD022 and MD032 found no new findings in the edited documentation and the change Markdown. |
| `openspec validate --specs --strict` after the archive | No errors. 30 warnings in 10 of 17 specs, for the same requirements as on `main` (30 warnings in 10 of 15 specs), whose text already exceeded 500 characters there; the new `storage-classes` and `guest-cache-management` specs pass. |
| CI-equivalent packaging dry-run at adoption commit `2329f49181eb9bf98213b4b7c134a3861e930172` | Passed (`--source-repository yarilc/hull-quartz`, `--source-revision 2329f49181eb9bf98213b4b7c134a3861e930172`, `sha256sum -c SHA256SUMS` OK). `Verified hull-quartz-v1.1.0.tar.gz and hull-quartz-v1.1.0.zip (91 files): identical trees, manifest complete, --hull-version and --hull-help passed`. The temporary archives were removed. |

Follow-up after closure:

- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-quartz hull-ref-17 hull-ref-18` (pending). It covers the runner modes that need the wrapper's image.
- On a real host (pending): open a shared-state and an isolated-state Pi session, confirming the npm cache in the guest-scratch home and on the isolated guest cache overlay, `HULL_QUARTZ_AGENTS_DIR=1` read-only and no `~/.gitconfig`, and confirm `/hull-cache`, `/hull-scratch`, the guest-scratch `/hull-home` and `--hull-cache list`.

## Adoption of `hull-ref-17`: 2026-12-14

**Adopted.** `hull-core` tag `hull-ref-17`, commit `6d60f4a00e3019c4aaf42402f7404573306268f3`, from `hull-ref-16`. The copied files are `setup/setup.py` and `tests/test_setup.py`. The `tests/test_reference_copy.py` manifest moved to the tag, and `README.md`, `docs/mirrors.md`, and `docs/toolchains.md` were re-rendered from `hull-core`'s templates.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/6d60f4a00e3019c4aaf42402f7404573306268f3/docs/validation.md#release-hull-ref-17-2026-12-14) holds the shared fixture unit results, Python 3.9 compilation, and real-Podman 6.2.0 verification. The adoption checklist used map SHA-256 `0ef556f5255e45fa60e794d8efad6eff0e90dae73c8b413eccfaff527ed5096e`.

**Guide edits** in `docs/setup.md`:

- Replaced the `"Wrappers share images."` section through the untag warning with the reference's `"Each wrapper owns its setup image IDs."` section (`isolate-wrapper-setup-images`).
- Added the consolidated shared-store upgrade reset checklist under `## Managed installation and launch` with `hull-quartz` commands (`document-upgrade-shared-store-reset`).

The plan's `migration:` line for `docs/setup.md` is gone (`migration_notes()` returns `[]`).

**Specs.** The archived change `2026-12-14-adopt-hull-ref-17` synced `openspec/specs/container-setup/spec.md` with the updated `Manual tag removal keeps in-use images` requirement and the added `Per-wrapper setup image identity` and `Upgrade documentation covers shared-store reset` requirements.

**Session.** Linux `aarch64`, Python 3.11.2, private `0700` workspace-mounted `HULL_TEST_TMPDIR`. Parallel Gemini Hydrogen (`flash`) sub-agents ran the unit triad; static checks, tagged render check, serial runner probes, and the CI-equivalent packaging dry-run ran in the main session.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 61 tests, 1 skipped (`test_protected_path_and_writable_overlap`, needs `HULL_TEST_STATE_ROOT`). The sibling check at `hull-ref-17` passed. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable (exit `1`) because `localhost/hull-quartz:latest` is not built in this session (`Build the Pi image first`). |
| `bash tests/run-runtime.sh --wrapper` | Unavailable (exit `1`) because `localhost/hull-quartz:latest` is not built in this session (`Build the Pi image first`). |
| Reference renderer, `--check --target ../hull-quartz --tag hull-ref-17` | Passed. |
| `git diff --check` | Passed. |
| Strict spec validation of `container-setup` | Valid with no errors; keeps only the 5 pre-existing long-requirement warnings already on `main`. |
| `openspec validate --specs` | Passed, 16 items. |
| CI-equivalent packaging dry-run at adoption commit `d331e0a30575a5f7adad8d024fcc425ca517fb05` | Passed (`--source-repository yarilc/hull-quartz`, `--source-revision d331e0a30575a5f7adad8d024fcc425ca517fb05`, `sha256sum -c SHA256SUMS` OK). `Verified hull-quartz-v1.1.0.tar.gz and hull-quartz-v1.1.0.zip (89 files): identical trees, manifest complete, --hull-version and --hull-help passed`. |

Follow-up after closure:

- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-quartz hull-ref-16 hull-ref-17` (pending).
- After rerunning `--hull-advanced-setup` on a real host alongside another adopted wrapper (pending): confirm distinct `io.hull.product=hull-quartz` image IDs and matching wrapper tags in `podman ps`.

## Adoption of `hull-ref-16`: 2026-12-14

**Adopted.** `hull-core` tag `hull-ref-16`, commit `86ad198e8a977bd05f23b7e760fb37a5a2cbcad1`, from `hull-ref-15`. The copied files are `.github/scripts/package_release.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `setup/setup.py`, `tests/test_release_packaging.py`, `tests/test_setup.py`. The `tests/test_reference_copy.py` manifest moved to the tag.

**Evidence.** The [reference validation](https://github.com/yarilc/hull-core/blob/86ad198e8a977bd05f23b7e760fb37a5a2cbcad1/docs/validation.md#release-hull-ref-16-2026-12-14) holds the results of the shared tests that use the fixture profiles. The adoption checklist used map SHA-256 `0ef556f5255e45fa60e794d8efad6eff0e90dae73c8b413eccfaff527ed5096e`.

**Guide edits** in `docs/setup.md`:

- The "Tags of earlier runs" paragraph and its code block are replaced with the reference text, from "Wrappers share images." through the untag warning.
- The abandoned-candidate sentence now lists the runtime, engine, proxy and toolchain tags, including those added to reused images.
- "proxy references are immutable IDs" now reads "proxy, engine and toolchain references are immutable IDs", as in the reference, so that it agrees with the copied text.

The plan's `migration:` line for `docs/setup.md` is gone.

**Specs.** The archived change `2026-12-14-adopt-hull-ref-16` synced into the main specs the two `container-setup` requirements of `protect-shared-setup-images` and the `shared-launcher` analyzer-pin requirement of `align-toolchain-docs-and-pssa-pin`.

**Session.** Linux `aarch64`, Python 3.11.2, workspace-mounted test storage. Two Haiku sub-agents ran prepared scripts, and each report was checked against its log:

- one ran the unit triad, `legacy-names.py`, the render check and `git diff --check`;
- the other ran the runner modes and the PowerShell check serially, on the shared session engine.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 61 tests, one skipped. The skipped test is `test_protected_path_and_writable_overlap`, which needs `HULL_TEST_STATE_ROOT`. The sibling check at `hull-ref-16` passed. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable (exit `1`) because the preflight requires the missing `localhost/hull-quartz:latest` image. |
| `bash tests/run-runtime.sh --wrapper` | Unavailable (exit `1`) because the preflight requires the missing `localhost/hull-quartz:latest` image. |
| Reference renderer, `--check --target ../hull-quartz --tag hull-ref-16` | Passed. |
| `git diff --check` | Passed. |
| `bash ../hull-core/tools/powershell.sh .` | Passed. PSScriptAnalyzer 1.25.0, from the registered `powershell` toolchain image, reported nothing, and the 78 shim cases passed. |
| Strict spec validation of `container-setup` and `shared-launcher` | Valid, with no errors. `container-setup` keeps the 5 long-requirement warnings that were already on `main`; `shared-launcher` has no warning. |
| `openspec validate --specs` | Passed, 15 items. |
| CI-equivalent packaging dry-run at the adoption commit `5264fcaca952e397a6259e375458f4789b403e65` | Passed. Both archives were built with `--source-repository yarilc/hull-quartz` and `--source-revision` set to the adoption commit, and `sha256sum -c SHA256SUMS` passed. `--verify-archives` found 89 files in identical trees with a complete manifest, and `--hull-version` and `--hull-help` passed. |

Follow-up after closure:

- On WSL or the native Linux host, from hull-core: `bash tools/adoption-run.sh ../hull-quartz hull-ref-15 hull-ref-16` (pending).
- After setup runs again from this checkout (pending):
  - check that the recorded proxy and toolchain images carry the new release's `setup-<release>` tag;
  - check that the guide's listing prints no tag that a `setup.json` names or records.

## Node.js 22.24.0 runtime base (2026-12-10)

The root `Containerfile` pins the multi-platform index `sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070`. The Docker Registry configs for `linux/amd64` and `linux/arm64` both report Node.js 22.24.0.

The credential-free `python3 -B -m unittest tests.test_image_pins tests.test_alignment tests.test_reference_copy` run passed **44 tests**. The shared base digest was the only change in the root recipe.

The synthetic stale-image case `test_image_freshness_and_build_arguments` passed with a private executable fixture directory on the workspace mount. It verifies stale-image rejection and the maintenance build arguments.

The Linux arm64 session exposes its rootless Podman service over TCP. `HULL_QUARTZ_NETWORK=unrestricted HULL_QUARTZ_MAINTENANCE=1 ./hull-quartz.sh --hull-build` exited before the pull because the launcher requires local Podman or a same-host Unix socket. The local engine probe also lacked subordinate UID/GID mappings and writable CNI configuration. On a supported host, repeat the maintenance rebuild and verify `node --version` reports `v22.24.0`, then run `bash tests/run-runtime.sh` (including image smoke) and `bash tests/run-runtime.sh --qualification` for the supported restricted modes.

## Adoption of `hull-ref-15` (2026-12-10)

Adopted `hull-core` commit `c16ab0d4b013739314ed63e83b72dedc8f7f7211` from `hull-ref-14`.
The copied files are `.github/scripts/package_release.py`, `setup/netlog.py`,
`tests/test_netlog.py` and `tests/test_release_packaging.py`. The manifest checks
all shared files against the reference. The
[reference validation](https://github.com/yarilc/hull-core/blob/c16ab0d4b013739314ed63e83b72dedc8f7f7211/docs/validation.md#release-hull-ref-15-2026-12-10)
holds the results for shared tests and both fixes. The adoption checklist used
map SHA-256 `1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`.

The working session used Python 3.11.2 and executable workspace-mounted test
storage. The runtime modes ran serially through the session's Podman setup.
The rendered guides and Pi profile agree with the shared reference.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed, 61 cases with one skip. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed. |
| Reference renderer with `--check --target ../hull-quartz --tag hull-ref-15` | Passed. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable (exit `1`) because the preflight requires the missing `localhost/hull-quartz:latest` image. |
| `bash tests/run-runtime.sh --qualification` | Unavailable (exit `1`) because the preflight requires the missing `localhost/hull-quartz:latest` image. |
| `bash tests/run-runtime.sh --wrapper` | Unavailable (exit `1`) because the preflight requires the missing `localhost/hull-quartz:latest` image. |
| `bash tests/run-runtime.sh --network` | Unavailable (exit `1`) because the preflight requires the missing `localhost/hull-quartz:latest` image. |

Follow-up after closure:

- Run `bash tools/adoption-run.sh ../hull-quartz hull-ref-14 hull-ref-15` from the reference checkout on native Linux or WSL with the prepared images and supported rootless Podman service.

## Adoption of `hull-ref-14`: 2026-12-10

Copied from `hull-core` tag `hull-ref-14` (commit `c088844`): `.github/workflows/ci.yml`.
The `tests/test_reference_copy.py` manifest moved to the tag (`checklist map: tools/test-areas.json sha256 1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`).

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 61 tests (60 passed, 1 skipped, 0 failed). The reference-copy suite passed 5/5, including `test_sibling_checkout_at_the_reference_tag_matches`, which reads the tagged tree from `hull-core`. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed (0 findings). |

Follow-up after closure:

- on WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-quartz hull-ref-13 hull-ref-14`: pending

## Adoption of hull-ref-13 (2026-12-09)

Copied from `hull-core` tag `hull-ref-13` (commit `48971b7`): `launcher/core.sh`, `launcher/macos/entry.py`, `launcher/windows/core.ps1`, `network/control.py`, `network/mirror.py`, `network/mirror_policy.py`, `network/proxy.py`, `network/qualification_records.py`, `network/session.py`, `setup/common.py`, `setup/launch.py`, `setup/mirrors.py`, `setup/toolchains.py`, `tests/fake_podman.py`, `tests/fixtures/agent/launcher.sh`, `tests/fixtures/agent/profile.json`, `tests/fixtures/shell-agent/launcher.sh`, `tests/fixtures/shell-agent/profile.json`, `tests/sandbox_profile.py`, `tests/test_alignment.py`, `tests/test_dependency_mirror.py`, `tests/test_launcher.py`, `tests/test_macos_launcher.py`, `tests/test_mirror_profiles.py`, `tests/test_network_policy.py`, `tests/test_release_packaging.py`, `tests/test_session.py`, `tests/test_setup.py`, `tests/test_tls_proxy.py`, `tests/test_toolchains.py`, `tests/windows/shim_tests.ps1`, `network/hull-fetch`, `setup/acl.py`, `setup/family-paths.json`, `setup/netlog.py`, `tests/fixtures/agent/help.txt`, `tests/fixtures/agent/help/acl.txt`, `tests/fixtures/agent/help/main.txt`, `tests/fixtures/agent/help/mirror.txt`, `tests/fixtures/agent/help/netlog.txt`, `tests/fixtures/agent/help/toolchain.txt`, `tests/fixtures/shell-agent/help.txt`, `tests/fixtures/shell-agent/help/acl.txt`, `tests/fixtures/shell-agent/help/main.txt`, `tests/fixtures/shell-agent/help/mirror.txt`, `tests/fixtures/shell-agent/help/netlog.txt`, `tests/fixtures/shell-agent/help/toolchain.txt`, `tests/test_acl.py`, `tests/test_netlog.py`.
The `tests/test_reference_copy.py` manifest moved to the tag. The OpenSpec change was archived as `openspec/changes/archive/2026-12-09-adopt-hull-ref-13` (7 added, 12 modified requirements across seven capabilities).
Checklist map: `tools/test-areas.json` sha256 `1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`.

The `hull-core` record at tag `hull-ref-13` (commit `48971b7`) is the evidence for the shared fixture suites that use only the fixture profiles. The wrapper runs below cover the wrapper's own image, profile, help and tests; no shared fixture failure was attributed to this change.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed after a change-caused fix: 61 tests (60 passed, 1 skipped, 0 failed). The first run had 2 failures because the wrapper-owned identifier scan did not skip the new shared `setup/family-paths.json`; the exemption was added to `tests/test_reference_copy.py` and the rerun passed. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed (0 findings), run before the archive synchronized the deltas. |
| `python3 -I ../hull-core/tools/render_docs.py --target . --tag hull-ref-13 --check` | Passed after `agent/help.txt` was migrated and help/ was re-rendered. |
| `git diff --check` | Passed. |
| `bash -n hull-quartz.sh test-wrapper.sh test.sh tests/run-runtime.sh agent/launcher.sh network/hull-fetch` | Passed. |
| `openspec validate adopt-hull-ref-13 --strict` | Passed (0 findings). |
| `openspec archive adopt-hull-ref-13 --yes` | Passed: archived as `openspec/changes/archive/2026-12-09-adopt-hull-ref-13`. |
| `openspec validate --specs --strict` | Pre-existing long-requirement warnings in 10 of 15 specs (strict exit 1, warnings only); no parse errors from this adoption's deltas. |
| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_image_pins tests.test_wrapper tests.test_setup_wrapper tests.test_agent_profile` | 66 tests: 59 passed, 5 failures, 1 error, 1 skipped. Exported `main` baseline: the same 66 tests, 59 passed, 5 failures, 1 error, 1 skipped. All six failures/errors are `PermissionError: [Errno 1] Operation not permitted` opening `AF_UNIX` sockets in this session, not change-caused. Two change-caused failures were fixed: the synthetic help install now copies `help/main.txt`, and `tests/test_setup_wrapper.py` expects the rendered `Session options:` heading. |
| Broad shared-module run (`test_acl`, `test_netlog`, `test_dependency_mirror`, `test_mirror_profiles`, `test_toolchains`, `test_launcher`, `test_session`, `test_setup`, `test_network_policy`, `test_tls_proxy`, `test_macos_launcher`) | Stopped at the operator's request after `tests.test_toolchains` hung in this session; no count is recorded. The four new shared modules also need `PYTHONPATH=tests` when loaded directly with `python3 -m unittest`. |
| `bash tests/run-runtime.sh --setup-runtime`, `--qualification`, `--wrapper`, default, `--network` | Unavailable in the session (exit 1): each stopped with `Build the Pi image first: HULL_QUARTZ_NETWORK=unrestricted HULL_QUARTZ_MAINTENANCE=1 HULL_QUARTZ_IMAGE=localhost/hull-quartz:latest ./hull-quartz.sh --hull-build`. The wrapper images `localhost/hull-quartz:latest` and `localhost/hull-quartz-guard-toolchain:development` are absent from the sandbox engine and `podman` cannot pull from `localhost`; this is not a change-caused failure. |

Follow-up after closure:

- on WSL or the native Linux host, from hull-core: bash tools/adoption-run.sh ../hull-quartz hull-ref-12 hull-ref-13: pending
- copy the Darwin dispatch from the reference Bash entry into the wrapper Bash entry, then verify setup and launch on Apple Silicon with rootless libkrun using the docs/macos.md checklist: pending
- on a Windows host, from hull-core: .\tools\windows-validate.ps1 -Checkout <the Windows checkout>, on Windows PowerShell 5.1: pending

## Adoption of `hull-ref-12`: 2026-12-08

Copied from `hull-core` tag `hull-ref-12` (commit `48fa126`): `network/qualify.py`, `tests/test_guard.py`, `tests/test_launcher.py`, `tests/test_qualification.py`, `tests/test_session.py`, `tests/test_setup.py`.
The `tests/test_reference_copy.py` manifest moved to the tag (`checklist map: tools/test-areas.json sha256 98170a496ecc4c568f3e1e2a5c36f96191a4026201c12871f3e9c4d0c5cad569`).

| Check | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 52 tests (51 passed, 1 skipped, 0 failed). |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed (0 findings). |
| `git diff --check` | Passed. |
| Targeted Podman unit tests (`localhost/al2023-systemd:1.0.0`, deep `HULL_TEST_TMPDIR`: `test_qualification`, `test_session`, `test_launcher`, `test_setup`) | Passed (9/9). |
| `bash tests/run-runtime.sh` (`--setup-runtime`, `--qualification`, `--wrapper`) | Unavailable in the session: `localhost/hull-quartz:latest` and `localhost/hull-quartz-guard-toolchain:development` are absent in the sandbox engine. |

Follow-up after closure:

- on WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-quartz hull-ref-11 hull-ref-12`: pending

## Adoption of `hull-ref-5`: 2026-12-07

Copied from `hull-core` tag `hull-ref-5` (commit `30dc1a2`): `launcher/core.sh`, `launcher/engine/containers.conf`, `network/mirror.py`, `network/platform_check.py`, `network/proxy.py`, `network/qualify.py`, `tests/test_dependency_mirror.py`, `tests/test_platform.py`.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 52 tests (51 passed, 1 skipped, 0 failed). |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed (0 findings). |
| `git diff --check` | Passed. |
| `bash tests/run-runtime.sh` (`--setup-runtime`, `--qualification`, `--wrapper`, default, `--network`) | Unavailable in the session: `localhost/hull-quartz:latest` and `localhost/hull-quartz-guard-toolchain:development` are absent in the sandbox engine. |

Follow-up after closure:

- on WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-quartz hull-ref-4 hull-ref-5`: pending
- verify setup and launch on Apple Silicon with rootless `libkrun` using the `docs/macos.md` checklist: pending
- on a Windows host, from `hull-core`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1: pending

## Adoption of `hull-ref-4`: 2026-12-07

Copied from `hull-core` tag `hull-ref-4` (commit `cffd940`): `launcher/macos/entry.py`, `launcher/windows/core.ps1`, `network/agent_profile.py`, `tests/test_agent_profile.py`, `tests/test_macos_launcher.py`.
Wrapper-specific Wave 2 alignment: Aligned `OPENSPEC_VERSION=2.3.0`, added `build-ca` secret + `NODE_EXTRA_CA_CERTS` + `--ignore-scripts` for `@fission-ai/openspec`, and created `/workspace` + `WORKDIR /workspace` in `Containerfile`.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 52 tests (51 passed, 1 skipped, 0 failed). |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed (0 findings). |
| `git diff --check` | Passed. |
| `bash tests/run-runtime.sh` (`--setup-runtime`, `--qualification`, `--wrapper`, default, `--network`) | Unavailable in the session: `localhost/hull-quartz:latest` and `localhost/hull-quartz-guard-toolchain:development` are absent in the sandbox engine. |

Follow-up after closure:

- on WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-quartz hull-ref-3 hull-ref-4`: pending
- verify setup and launch on Apple Silicon with rootless `libkrun` using the `docs/macos.md` checklist: pending
- on a Windows host, from `hull-core`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1: pending

## Adoption of `hull-ref-3`: 2026-12-07

Copied from `hull-core` tag `hull-ref-3` (commit `d86e0c6`): `launcher/core.sh`, `launcher/macos/entry.py`, `launcher/macos/guest.py`, `launcher/windows/core.ps1`, `network/agent_profile.py`, `network/guard.c`, `network/policy.py`, `network/relay.py`, `setup/common.py`, `setup/setup.py`, `setup/toolchains.py`, `tests/test_agent_profile.py`, `tests/test_alignment.py`, `tests/test_launcher.py`, `tests/test_macos_launcher.py`, `tests/test_network_policy.py`, `tests/test_setup.py`, `tests/test_toolchains.py`, `tests/windows/shim_tests.ps1`.
The `tests/test_reference_copy.py` manifest moved to the tag (checklist map `tools/test-areas.json` SHA-256 `85139f0882425b96bd06d0f75f257ac9a3650d982489aaa0488e06d7f8a61857`).

| Check | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed: 51 tests (50 passed, 1 skipped, 0 failed). |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed (0 findings after renaming `PI_RUNTIME_TESTS` to `HULL_RUNTIME_TESTS`). |
| `git diff --check` | Passed. |
| `bash tests/run-runtime.sh` (`--setup-runtime`, `--qualification`, `--wrapper`, default, `--network`) | Unavailable in the session: `localhost/hull-quartz:latest` and `localhost/hull-quartz-guard-toolchain:development` are absent in the sandbox engine. |

Follow-up after closure:

- on WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-quartz hull-ref-2 hull-ref-3`: pending
- verify setup and launch on Apple Silicon with rootless `libkrun` using the `docs/macos.md` checklist: pending
- on a Windows host, from `hull-core`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1: pending

## Provider setup guidance (hull-ref-2)

The wrapper adopts reference commit `ec1c785eb454e9fe041475868368a9ccf3d6ccc6`. The reference copy, alignment and agent profile modules ran 50 tests with one skip and zero failures. The generated documentation, legacy-name scan and diff checks passed. The Rocky Linux PTY setup run against the updated shared inputs recorded 16 passed.

The adoption checklist selected setup runtime, qualification, wrapper, default runtime and network. All five stopped before discovery because the required runtime image was unavailable. Runtime verification on a prepared host remains pending.

## Adoption of `hull-ref-1` (2026-12-05)

Adopted `sandbox-ref-59` through `hull-ref-1`, commit `e4a84058fdcea5df4059d3fb49b1bbb5c6efb9dd`, and renamed the wrapper to `hull-quartz` (workspace change `rename-to-hull`). The propagation tool updated the changed shared files and moved the manifest to `hull-ref-1` with the `hull-core` sibling. `PI_NPM_CACHE_SIZE` became `HULL_QUARTZ_NPM_CACHE_SIZE`, which now crosses the Windows entry with the wrapper prefix. The README and six guides match the tag's rendered output with the new profile, which declares the Pi Coding Agent harness.

The checks ran in a Claude Code session on Linux aarch64 with independent Haiku subagents and private workspace scratch storage. Every report was checked against its log. The Rocky Linux 9 container and the runner attempts shared the session's Podman engine; the runner attempts stopped at their image preflight. The adoption checklist used map SHA-256 `85139f0882425b96bd06d0f75f257ac9a3650d982489aaa0488e06d7f8a61857`.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_wrapper tests.test_setup_wrapper tests.test_image_pins` on the host (npm absent from `PATH`) | 90 tests: 8 failures and 1 error, all `PermissionError` at `socket(AF_UNIX)` in the session. |
| Same modules on `main` (`e398e34`, exported, `SANDBOX_` test variables) | 88 tests, the same 8 failures and 1 error, and 2 skips (no siblings beside the export). The adoption adds no failure. |
| `tests.test_wrapper` and `tests.test_setup_wrapper` on Rocky Linux 9.8 (offline, named non-root user, private `/work`) | Passed: 31 tests, including every restricted wrapper case and the four provider profiles. |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Before archiving, it reported only main specs, which this change's deltas rename. After the sync it passed (exit 0). |
| `python3 -I ../hull-core/tools/render_docs.py --target . --tag hull-ref-1 --check`, `bash -n`, `git diff --check`, `openspec validate adopt-hull-ref-1 --strict`, `openspec validate --specs` | Passed. |
| `bash tests/run-runtime.sh` modes `--setup-runtime`, `--qualification`, `--wrapper`, default and `--network` | Unavailable (1): each stopped at its preflight (`Build the Pi image first`) because `localhost/hull-quartz:latest` is absent. The Rocky Linux container shared the engine with the cobalt and slate checks. |

### Follow-up after closure

- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-quartz sandbox-ref-59 hull-ref-1`: pending.
- On Apple Silicon, the Darwin dispatch checklist of `docs/macos.md` and a first `--hull-setup`: pending.
- On Windows PowerShell 5.1, `tools/windows-validate.ps1` from `hull-core` and a first `--hull-install`: pending.
## Adoption of `sandbox-ref-59` (2026-12-05)

Adopted `sandbox-ref-57` through `sandbox-ref-59`, commit `413bca58abcb01c87d5c9d28a5608884f1cbec02`.
The propagation tool applied ten updates to shared files. Both thin entries match the
reference. The README and six platform and operator guides match the tag's
rendered output.

The adoption checklist used map SHA-256
`f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`. The [reference release evidence](../../sandbox-container/docs/validation.md#release-sandbox-ref-59-2026-12-05)
records the shared fixture suites and tag-tier runner attempts. The
wrapper used independent `gpt-6-luna` host checks on the session's Linux
aarch64 environment with private workspace scratch. The real runner attempts
below shared the rootless Podman engine and ran sequentially.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | Passed. 48 tests, including the tagged sibling comparison. |
| Host synthetic wrapper, setup, profile, image pin and fixture checks | 88 cases with eight restricted socket subcase failures and one mirror setup socket error. Pi main reproduced all nine outcomes. The protected path case skipped on the first run and passed on a focused rerun using a private workspace state root. Restricted fixture failures occur when the fake control process tries to open an `AF_UNIX` socket in the session. |
| Wrapper and setup cases on Rocky Linux 9 | Six restricted wrapper cases and all 15 setup wrapper tests passed in offline, disposable containers using Python 3.9.25. The setup rerun used a non-root user and a fake engine reporting the native architecture. The mirror questionnaire passed. |
| Provider and desktop preferences (before the provider change below) | Basic setup required an explicit initial choice, preserved the saved Gemini choice on recovery and left the selected release and preferences intact after a failed candidate smoke check. The four authentication names selected their existing protected profiles and printed the corresponding key guidance with synthetic state. |
| `podman build --pull=never --tag localhost/pi-container-engine:latest launcher/engine` | Unavailable (125). The pinned Podman 6.2.0 base was absent. Image identity and capability label remain unverified. |
| `podman build --pull=never --tag localhost/pi-container:latest .` | Unavailable (125). The pinned Node base was absent and the Docker Hub registry was unreachable in this session. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable (1). The runtime image was absent, and the runner stopped at its image preflight. |
| `bash tests/run-runtime.sh --qualification` | Unavailable (1). The runtime image was absent, and the runner stopped at its image preflight. |
| `bash tests/run-runtime.sh --wrapper` | Unavailable (1). The runtime image was absent, and the runner stopped at its image preflight. |
| `bash tests/run-runtime.sh` | Unavailable (1). The runtime image was absent, and the runner stopped at its image preflight. |
| `bash tests/run-runtime.sh --network` | Unavailable (1). The runtime image was absent, and the runner stopped at its image preflight. |
| Static checks | Bash syntax, tagged render check, `git diff --check` and strict OpenSpec change validation passed. |

### Provider methods aligned with OpenCode

The provider question now offers OpenCode's methods: `anthropic`, `openai`,
`openrouter` and `opencode-zen`. The `gemini` method and its `gemini-api`
profile are removed, and the default policy moves to revision
`pi-2026-12-05-v1`. The operator confirmed that Pi 1.5.2 supports OpenCode Zen
with `OPENCODE_API_KEY`. These checks ran on 2026-12-05 in a later Claude Code
session on the same Linux aarch64 environment, with independent Haiku
subagents and private workspace scratch storage. They supersede the provider
row above, which recorded the Gemini configuration.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_agent_profile tests.test_alignment tests.test_reference_copy tests.test_image_pins` | 57 tests: 56 passed and 1 skipped (`test_protected_path_and_writable_overlap` needs `SANDBOX_TEST_STATE_ROOT`). The new profile, policy and launcher part agree, and the shared files still match `sandbox-ref-59`. |
| `python3 -B -m unittest tests.test_setup_wrapper tests.test_wrapper` on the host | 31 tests: 8 failures and 1 error, all `PermissionError` at `socket(AF_UNIX)`, the same nine session outcomes recorded above. The provider cases passed: the four choices in profile order, a saved `opencode-zen` default on rerun and desktop recovery, `OPENCODE_API_KEY` guidance, saved `gemini` preferences stopping setup with `Invalid network/authentication choice.` without changes, and help listing the four credentials without Gemini. |
| `--container-help` without Podman or `.version` | Lists `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `OPENROUTER_API_KEY` and `OPENCODE_API_KEY`, and `opencode-zen: opencode.ai`. No Gemini variable or host. |
| `tools/render_docs.py --target ../pi-container --tag sandbox-ref-59` | Regenerated the README and `docs/windows.md` from the new profile. The `--check` run passed. |
| OpenCode Zen traffic through the logging proxy (task 5.4) | Unavailable. `localhost/pi-container` was absent and could not be built: the pinned Node base was absent and the proxy refused the npm registry (502). The `opencode.ai:443` host comes from the OpenCode Zen documentation and OpenCode's measured profile. The policy's `tested.cli` records that `opencode-zen` is not yet measured on Pi. |
| markdownlint | Unavailable: no markdownlint binary or image, and the registry was unreachable. A blank-line check for MD022 and MD032 found no new findings in the edited documentation. |
| Host synthetic suites: `test_reference_copy`, `test_alignment`, `test_agent_profile`, `test_image_pins`, `test_wrapper`, `test_setup_wrapper` and `test_qualification`, with private workspace `SANDBOX_TEST_TMPDIR` and `SANDBOX_TEST_STATE_ROOT` | 142 tests: 8 failures, 15 errors and 8 skips. All 23 failures and errors are `PermissionError` at `socket(AF_UNIX)`: the nine wrapper and setup outcomes above and 14 Unix-fixture contracts of `test_qualification`. The 8 skips need a disposable native rootless harness. The protected path case passed with the private state root. |
| Pi `main` baseline (`9775615`, exported with `git archive`): `test_wrapper` and `test_setup_wrapper` | 29 tests with the same nine `AF_UNIX` outcomes, with a `gemini-api` subcase where the change has `opencode-zen`. The change adds no host failure. |
| Wrapper and setup cases on Rocky Linux 9.8 (Python 3.9.25) | Offline, disposable containers with a named non-root user (uid 1000) and a private `/work` scratch directory. All 16 setup wrapper tests passed, including the four choices, the saved `opencode-zen` default and the rejected `gemini` preferences. All six restricted wrapper cases passed: each of the four profiles forwards only its own key, and `GEMINI_API_KEY` and `GOOGLE_API_KEY` set on the host reach no session. Two earlier attempts failed because of the harness, not the change: `/tmp` scratch was refused as an unsafe protected path, and then uid 1000 had no passwd entry (`id: cannot find name for user ID 1000`). |
| `bash tests/run-runtime.sh` modes `--setup-runtime`, `--qualification`, `--wrapper`, default and `--network` | Unavailable (1). Each stopped at its image preflight (`Build the Pi image first`) because `localhost/pi-container:latest` was absent. These attempts shared the session's Podman engine (Podman 6.2.0 on `tcp://127.0.0.1:2375`) with the first Rocky Linux attempt. The Rocky Linux reruns that passed ran alone. |
| Static checks | `bash -n` on the entry, `agent/launcher.sh` and the runner scripts, `git diff --check` and `openspec validate adopt-sandbox-ref-59 --strict` passed. |

### Follow-up after closure

- Run `bash tools/adoption-run.sh ../pi-container sandbox-ref-57 sandbox-ref-59`
  from the reference checkout on native Linux or WSL with the prepared images.
- Measure Pi 1.5.2's OpenCode Zen traffic with a dummy `OPENCODE_API_KEY`
  through the logging proxy, with and without the restricted controls, and
  confirm `opencode.ai:443` as the only provider destination.
- With a real OpenCode Zen key, open a Pi provider session through
  `opencode-zen` and record the authenticated result.
- Verify both setup modes and CPU and memory replacement guidance on Apple
  Silicon. With a registered image toolchain and delegated controllers,
  measure the default engine's 2 CPUs, 4 GiB and 921 tasks.
- On Windows PowerShell 5.1, verify the live WSL CPU and memory display,
  portable Pi preferences and `tools/windows-validate.ps1`.

## Adoption of `sandbox-ref-57` (2026-12-04)

Propagated `sandbox-ref-38 -> sandbox-ref-57` directly. The old manifest commit
`8f5495a6a12b4698e106ebdf0103dafed30811a4` was present, and the historical tag
was missing. A disposable clone used a lightweight old-tag alias at that exact
commit to run the tagged tool. The primary reference refs were left unchanged.
The new manifest pins `f09d90b3e4d3a397a811429db69a77bbf476b805`; the shared
copy has 43 modified files, five added files and 12 removed catalog files.
The thin Bash entry gained Darwin dispatch. Both thin entries match the tag,
and the README and six platform and operator guides were regenerated.

The tag's propagation checklist and `tools/test-areas.json` map SHA-256
`f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`
selected the host checks, engine image preparation, and five runner modes.
See the [reference release evidence](../../sandbox-container/docs/validation.md#release-sandbox-ref-57-2026-12-04)
for the shared CA regressions and the operator smoke test on the enforcing
Apple Silicon guest.

The session used Linux aarch64 `7.2.11-300.fc45.aarch64`, Python 3.11.2,
and Podman 4.3.1. Independent host checks used private workspace scratch
storage outside the Pi checkout when exercising the launcher with a synthetic
home. Engine-dependent commands were attempted sequentially.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest -q tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_image_pins tests.test_network_runtime.NetworkRuntimeInstallation` | 57 passed, including tagged file identity and the qualified installation inventory. |
| `python3 -B -m unittest -q tests.test_setup_wrapper` | 13 passed, including basic defaults, saved method selection, desktop CA handoff, portable preference recovery and preservation after a candidate smoke failure. One mirror questionnaire fixture hit `EPERM` at `socket(AF_UNIX)` before setup. |
| Pi wrapper fixtures using `tests.test_wrapper` | Offline and unrestricted cases ran. Eight mirror or provider subcases reached the fixture's Unix transport setup and hit `EPERM` at `socket(AF_UNIX)`. A standalone socket creation failed the same way. The argument fixture now reports the test host architecture and builds the offline qualification scratch layout. |
| `python3 -B -` with a disposable fingerprint harness | 20 passed. Real managed configuration selected `anthropic-api`, `openai-api`, `gemini-api` and `openrouter-api` without credential values. Simulated engine replies covered 12 identity and CA mount cases and eight cleanup failures. The tests verified the private read-only stage and probe digest on SELinux, omitted the mount with trust disabled, and verified the original bundle was preserved. |
| `podman build --pull=never --tag localhost/pi-container-engine:latest launcher/engine` | Unavailable. Podman exited 125 with `operation not permitted`. |
| `bash tests/run-runtime.sh` with `--setup-runtime`, `--qualification`, `--wrapper`, no option and `--network` | All unavailable. The initial local `podman info` exited 125 with `operation not permitted` before image checks or test discovery. |
| Static and fixture checks | The generated setup runtime Podman shim and Python test modules compiled. Bash syntax, tagged render check, `git diff --check` and strict OpenSpec change validation passed. |
| Reference ShellCheck and PowerShell wrappers | Unavailable. Podman exited 125. The PowerShell host fallback could not fetch PSScriptAnalyzer 1.24.0 because the gallery returned HTTP 502. |

### Follow-up after closure

- Run the Pi adoption checklist on WSL or native Linux using
  `bash tools/adoption-run.sh ../pi-container sandbox-ref-38 sandbox-ref-57`
  with verified reference refs and prepared images.
- Verify imported host CA, first cold managed launch, overlapping sessions,
  host-backed Pi state and last-session shutdown on Apple Silicon. Verify
  setup, installation and the reference Windows validation on Windows
  PowerShell 5.1 and 7.

## Adoption of `sandbox-ref-38`: 2026-11-30

Copied from `sandbox-container` tag `sandbox-ref-38` (commit `8f5495a`):
`network/mirror.py`, `network/mirror_policy.py`, `setup/common.py`,
`setup/mirrors.py`, `setup/toolchain-catalog/go.json`,
`setup/toolchain-catalog/maven3.9.json`, `setup/toolchain-catalog/node24.json`,
`setup/toolchain-catalog/python3.13.json`, `setup/toolchain-catalog/rust.json`,
`setup/toolchains.py`, `tests/test_dependency_mirror.py`,
`tests/test_mirror_profiles.py`, `tests/test_toolchains.py`,
`setup/mirror-catalog/crates-io.json`, `setup/mirror-catalog/maven-central.json`,
`setup/mirror-catalog/npm.json` and `setup/mirror-catalog/pypi.json`.
The `tests/test_reference_copy.py` manifest moved to the tag
(`8f5495a6a12b4698e106ebdf0103dafed30811a4`). All 17 files match the tag byte
for byte.

The propagation tool reported 13 modified and 4 added files, with no
removals and nothing left unadopted. It also moved the tag references in
`README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `docs/setup.md` and
`docs/network-contract.md`. In `docs/network-contract.md` only the reference
line and Pi's adoption cell moved. Each rewritten statement still holds:

- `network/revisions.py`, `network/mux.py`, `network/relay.py`, the guard and
  `network/Containerfile` are unchanged in the range, so mux protocol 2 and
  guard revision `abi3-seccomp-mux-v2` stay;
- the proxy image and the qualification digests include the changed mirror
  modules, so the setup note still requires the prepared image refresh;
- the shared-file lists in `AGENTS.md` and `CONTRIBUTING.md` still match the
  manifest.

No Pi code, build context, runner or wrapper test changed. The runtime
image's `build-inputs-hash` inputs (`Containerfile`, `.containerignore`,
`.version`, `network/relay.py`, `network/mux.py` and `network/revisions.py`)
are unchanged, so the runtime image stays fresh. The documents now cover:

- `docs/setup.md`: the Go `sumdb` origin with a sample public Go profile, the
  four opt-in language catalog profiles, the `registries` warning rule and
  refreshing installed catalog toolchains;
- `README.md`: the new catalog profiles, a `sandbox-ref-38` upgrade note, and
  the language recipes' `registries` and printed guidance;
- `docs/network-contract.md`: the Go checksum database origin among the
  profile-declared origins;
- `CHANGELOG.md`: an `[Unreleased]` entry.

The working session used WSL2 kernel `6.6.87.2-microsoft-standard-WSL2`, host
Python 3.11.2 and Podman client 4.3.1, against a rootless Podman 6.2.0 server
with Netavark and `cgroupfs` at the session's TCP endpoint. The session
itself runs in provider mode with the dependency mirror, so its relay holds
`127.0.0.1:18081`. Containerized runs used UID 1000 on a private `0700` tmpfs,
with `HOME` under it and `--network=none`.

| Check | Working-session result |
| --- | --- |
| Reference copy, alignment and image pins on host Python 3.11.2 | 35 passed, including the tagged sibling comparison. |
| Dependency mirror on host Python 3.11.2 | 27 passed in a private network namespace (`unshare -rn` with loopback up). The run included the Go `sumdb` and parent-probe transport case, the local strict-ancestor `404`, dual-origin verification, and an `npm install` with the real npm 10.9.9 client from an empty cache. In the session's own network namespace the npm case cannot bind `127.0.0.1:18081`, which the session relay holds. This failure is environmental. |
| Pi host mirror command | Ran in `localhost/docgen:1.0.0` from a protected temporary release on a private tmpfs, because the session's home and `/tmp` fail the protected-path check. `list` showed `al2023`, `crates-io`, `maven-central`, `npm`, `pypi` and `rocky9` as available. `add pypi` installed revision 1 with `default=no`, and `remove pypi` restored its catalog-only listing. `--container-help` lists `--container-mirror` and `--container-toolchain`. |
| Sample Go profile in `docs/setup.md` | The tagged `network/mirror_policy.py` accepted it. The same `sumdb` on an npm upstream is rejected with `sumdb requires a Go upstream`. The catalog profile names and the five language recipes' `registries` match the prose. |
| Unit discovery in `localhost/docgen:1.0.0` on Python 3.12.3, in four shards | 645 ran: 552 passed, 91 skipped and 2 errors. Both errors are `test_alignment.LineEndings` cases that need `git`, which the image lacks; they passed on the host above. The modules' own skip conditions account for the skips: real rootless engine and runtime opt-ins, the prepared guard toolchain, the native rootless harness and WSL engine, the absent `npm` client and the sibling checkouts that the container does not mount. |
| Rocky Linux 9 `c7307cfbcff9` host-side suites on Python 3.9.25, in two shards | 366 ran: 358 passed, 8 skipped and 0 failed. The run covered `test_mirror_profiles`, `test_toolchains`, `test_setup`, `test_setup_wrapper`, `test_session`, `test_agent_profile`, `test_platform`, `test_qualification`, `test_windows_bootstrap`, `test_windows_enter`, `test_wrapper`, `test_engine`, `test_tls_client_hello` and `test_image_pins`. `test_dependency_mirror` was limited to `RequestTests`, `UpstreamTests`, `VerifiedUpstreamTests` and `CacheTests`, because `ConfinedTransportTests` uses Python 3.11 `asyncio` APIs that only the runtime image provides. The eight skips need the disposable native rootless harness. |
| `bash tests/run-runtime.sh --shared` | Unavailable: stopped at preflight with exit 1 because `localhost/pi-container:latest` is absent from the session's image store, and the session has no network to build it. The shared modules ran in the host and container sweeps above. |
| `bash tests/run-runtime.sh --setup` | Unavailable: stopped at preflight with exit 1 because the runtime image is missing. `test_setup` and `test_setup_wrapper` passed on Python 3.12.3 and 3.9.25. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable: stopped at preflight with exit 1 because the runtime image is missing. The opt-in real installation cases were skipped in the Python 3.12.3 sweep. |
| `bash tests/run-runtime.sh --qualification` | Unavailable: stopped at preflight with exit 1 because the runtime image is missing; `localhost/pi-guard-toolchain:development` is also absent. `test_qualification` passed on Python 3.12.3 and 3.9.25. |
| Pinned ShellCheck and PSScriptAnalyzer | Unavailable: the analyzer images are absent from the session's image store. `bash -n` passed for all 14 tracked Bash scripts. This adoption changes no shell or PowerShell file. |
| OpenSpec, Markdown and whitespace | `openspec validate adopt-sandbox-ref-38 --strict`, `git diff --check` and the Markdown spacing check on the changed lines passed. A sync projection with `openspec archive --yes` in a scratch copy modified three `dependency-mirror` and three `toolchain-library` requirements. It kept every scenario, Purpose, Pi's heading spacing and the `pi-container` command, and validated all 14 specs. The strict canonical findings fell from 27 to 26. |

The reference's validation record for `sandbox-ref-38` reports a live
Windows 11 Podman Machine run at `c140b41`:

- `--container-install` rebuilt the proxy image with the updated mirror
  modules;
- `--container-mirror verify go-public` probed both `proxy.golang.org` and
  `sum.golang.org`;
- in a `mirror` session, `go get github.com/google/uuid` downloaded the
  module and verified its checksum;
- `go get github.com/pkg/errors` failed closed with HTTP `403`.

These runs cover the reference release, not Pi.

### Follow-up after closure

- Refresh Pi's prepared images on WSL or native Linux. Then run these from
  `sandbox-container`, all pending:
  - `bash tools/adoption-run.sh ../pi-container sandbox-ref-37 sandbox-ref-38`;
  - `bash tools/mirror-validate.sh ../pi-container`, including the live
    `go get` with `GOSUMDB=sum.golang.org` and provider plus `/mirror/`
    coexistence;
  - `bash tools/shellcheck.sh ../pi-container`;
  - `bash tools/powershell.sh ../pi-container`.
- On Windows, run `.\pi-container.ps1 --container-install` and
  `--container-setup` with the image refresh, then
  `.\tools\mirror-validate.ps1 -Checkout <Windows checkout>` on Windows
  PowerShell 5.1 and PowerShell 7: pending.
- After merge, copy Pi's parity row to the reference and the sibling
  wrappers. The `sandbox-ref-37` host follow-ups below remain pending. Track
  any defect found in a separate change.

## Adoption of `sandbox-ref-37`: 2026-11-30

Pi's shared manifest pins `sandbox-container` commit
`be3756828e78aef03770ad8ad9d273051bfe2311`. Propagation updated 33 shared
files and added 10, with zero removals. The PowerShell entry and
`.gitattributes` match the tag byte for byte. Pi 1.5.2 and OpenSpec 2.0.0 are
the pinned runtime inputs.

The working session used host Python 3.11.2 and Podman client 4.3.1 with the
Windows Podman Machine's rootless Podman 6.2.0 engine on WSL2 kernel
`6.6.87.2-microsoft-standard-WSL2`. The session reached the engine over TCP.
It reported Netavark and `cgroupfs`. Suites requiring private executable
storage ran on native `0700` tmpfs in Docgen or Rocky Linux 9 because the
Windows workspace reports mode `0777` and the session's `/tmp` is noexec.

| Check | Working-session result |
| --- | --- |
| Reference copy and wrapper alignment | 26 passed on host Python 3.11.2, including the tagged sibling comparison. |
| Static image pins and build contexts | Nine passed. The wrapper staleness probe passed after modifying only the fixture's revision module. |
| Runtime and proxy build contexts | Podman builds using Docgen as the fixture base passed. The runtime context admitted exactly six files and loaded the relay. The proxy context admitted its tagged sources, loaded the mirror imports and reported mux protocol 2. |
| Readiness fixtures | All four mutations changed the tagged readiness record. Source inspection confirmed the current TLS marker and guard revision. The real rollback and readiness cases require the prepared Pi runtime. |
| Pi wrapper and mirror-profile suites | 29 passed in Docgen on Python 3.12.3. The corrected Pi fixture strips the relay mode flag before comparing the application's arguments. The mirror case checks that flag, the original arguments and Pi's protected environment. |
| Guided setup wrapper | 10 passed in Docgen. Includes acknowledgement and refusal, the four saved modes, the empty Bash override, offline and mirror authentication behavior and legacy delegation refusal. |
| Shared launcher and guided setup | 209 passed in Docgen. Synthetic checks covered offline isolation, mirror-only arguments, provider and mirror coexistence, ownership and cleanup, and mode-specific setup. |
| Other shared suites and opt-in discovery | 342 ran in Docgen, with 254 passes and 88 skips. Covers image pins, egress policy, transport, guard, qualification, toolchain selection, Windows bootstrap and engine unit checks. Skips include cases requiring the prepared runtime, guard, installed engine, or Windows drive. |
| Dependency mirror | 22 passed on host Python 3.11.2, including an actual npm install through the controlled test mirror, read-only route enforcement, the approved-prefix cases and verified upstream tests. |
| Rocky Linux 9 host-side profile compatibility | 14 passed with Python 3.9.25 against protected temporary storage, covering profile imports, routing and host verification behavior. |
| Pi host mirror command | In a protected disposable release, listed the catalog, installed `rocky9` and `al2023`, showed their revisions, refused a file under the writable workspace and removed `rocky9`. |
| Runner preflight | All ten selected modes stopped because `localhost/pi-container:latest` was absent. The Pi guard-toolchain and private engine images and the pinned recipe bases were also absent. Full Pi runtime, setup activation and rollback, live coexistence and nested signed DNF await a prepared installation. |
| Syntax and lint | Bash syntax passed for 14 tracked scripts. All 41 changed Python files compiled. Tracked PowerShell files passed the ASCII check. Pinned ShellCheck and PSScriptAnalyzer images and local executables were unavailable. |
| OpenSpec and whitespace | Strict change validation, `git diff --check` and OpenSpec Markdown spacing checks passed. The sync preview passed all 14 specs, applied 15 additions and 34 modifications and retained Pi's existing scenarios and the engine capability label. The same 27 canonical requirement-length warnings appear before and after the preview. |

The reference's separate mirror validation for this revision records 22
passes on Rocky Linux 9, 21 passes and one skip on WSL, and 23 passes and one
skip on Windows PowerShell 7. See the tagged reference's validation record
for the environments and individual results.

### Follow-up after closure

- Refresh the prepared Pi images and qualification on WSL or native Linux.
  Run `bash tools/adoption-run.sh ../pi-container sandbox-ref-36 sandbox-ref-37`
  and `bash tools/mirror-validate.sh ../pi-container` from `sandbox-container`.
  Include mirror/provider coexistence and signed nested DNF with registered
  systemd toolchains. Pinned lint checks remain pending.
- Refresh the Windows installation through setup. Run
  `.\tools\windows-validate.ps1 -Checkout <Windows checkout>` on Windows
  PowerShell 5.1 and
  `.\tools\mirror-validate.ps1 -Checkout <Windows checkout>` on Windows
  PowerShell 5.1 and PowerShell 7. Windows-drive profile import, live mirror
  and nested validation remain pending.
- Record the host results and propagate Pi's parity row after merge.
  Track any defects from those runs in separate changes.

## Wrapper alignment baseline: 2026-11-03

Change: `align-container-execution-and-sandboxing`, 2026-11-03.

## Environment and boundaries

- Linux rootless Podman through an explicit same-host Unix service.
- Podman client 4.3.1 and service 4.9.3.
- Caller UID/GID 1000:1000; state/workspaces in a disposable native Linux volume.
- Pi version comes from the pre-existing `.version` value, 0.80.8; it was not changed by this implementation.
- Production image remains Node-based. A separate disposable Python/Podman runner provides test tooling.
- No provider credentials or authenticated model requests are used.

## Synthetic evidence

Final `bash test-wrapper.sh` passed all **47 tests in 269.733s**. An earlier
complete run passed 42 tests in 282.204s; the final suite also includes prefix
fallback/full CID records, forced-build input preservation, missing successful
CID diagnostics, runtime-runner prerequisite/image guards, and retained
editor/gitconfig/secret controls. Coverage includes complete engine records,
failure-before-image ordering, exact opt-in/socket remapping, native Linux
permission checks, TTY/input/EOF, image errors/hashes, naming, exit 125, all
handled signals, permanent creation stalls, CID-on-TERM, repeated mixed signals,
failed/stalled controls, client reaping, owned cleanup, and private bookkeeping
release. No synthetic tests were skipped in the final run.

Wrong-owner/non-enforcing metadata and unkillable-client branches use controlled
fixtures; they do not claim actual filesystem emulation or uninterruptible kernel
processes. Creation stalls are injected synthetic clients, not real engine hangs.

## Real rootless acceptance

The initial disposable-image `bash test.sh --image localhost/pi-acceptance-20261103`
run passed build-context exclusion, concurrent reservation with a stopped `08`
container, private/read-only state, native container lifetime timeout, and real
signal forwarding/owned cleanup. Pi help/version, local-tarball npm extension
installation in user/project scopes, Git commits, and worktree creation completed
before the combined optional-Bun check failed.

That run was not an acceptance pass: two interactive build checks hit the test
harness deadline, the mount-check JavaScript fixture contained an incorrectly
escaped newline, and one subsequent preflight timed out. Corrective changes:
private tmpfs ownership uses Podman's `U` option (raw uid/gid options are rejected
by the tested engine); builds receive `/dev/null` so they cannot consume session
input; tests allow the existing 300s build budget when optional variants change;
the JavaScript escape was fixed. The production shutdown budgets were unchanged.

The corrected run `bash test.sh --image localhost/pi-acceptance-20261103-r2`
passed all 9 runtime tests in 60.228s. A final run with direct runtime-limit
inspection and delegated-storage lifetime checks,
`bash test.sh --image localhost/pi-acceptance-20261103-final`, passed all 10
runtime tests in 62.916s, including optional Bun 1.3.14. The runner and selected
image tags were removed by their owned cleanup paths.

Real checks verified UID/GID and resulting file ownership; no-new-privileges,
zero effective capabilities, read-only rootfs; 4 GiB memory, 2 CPUs, and 512 PIDs;
explicit tmpfs flags, access, capacity/exhaustion, noexec, private npm/delegated
storage, and ephemeral lifetime; extension persistence in both scopes; physical
workspace/parent boundaries and Git worktrees; delegated children and a nested
caller with a remapped Unix socket; TTY and redirected stdin/EOF; application
exit 125; concurrent name reservation; signals and owned cleanup while an
unrelated stopped container survives. Native one-second container lifetime
returned 255 on this service. This is observed behavior, not a portable exit-code
guarantee, and is separate from shutdown budgets.

## Static checks

- `bash -n pi-container.sh test-wrapper.sh test.sh tests/run-runtime.sh` passed.
- ShellCheck (containerized `docker.io/koalaman/shellcheck:stable`) passed for all four scripts.
- Hadolint (`docker.io/hadolint/hadolint:latest-alpine`) passed for production and runner Containerfiles.
- Markdownlint (`docker.io/davidanson/markdownlint-cli2:latest`) passed README, SECURITY, CONTRIBUTING, CHANGELOG, validation evidence, and all change Markdown.
- `openspec validate align-container-execution-and-sandboxing --strict` passed.
- `git diff --check` passed.

Tool containers used same-path read-only workspace binds with keep-id; missing
host lint binaries were not treated as unavailable checks. GitHub-hosted CI was
updated to start its own rootless service for the same smoke/runtime entrypoint;
this session did not execute a remote CI job.

No missing or skipped check is counted as a pass. No guarantee is claimed for
SIGKILL, lost engine ownership, delayed server outcomes, or authenticated Pi
operations. Actual SELinux denial injection and an actual unresponsive engine
were not performed; synthetic contracts verify no relabel/security override and
bounded failure handling.

## Common specification names: 2026-11-09

The OpenSpec capabilities were renamed to the scheme shared by the five wrappers (Wave 1, `sandbox-ref-2`). Requirements and scenarios are unchanged; only directory names and spec titles changed. Earlier sections and archived changes keep the names that were current at the time.

| Previous name | Current name |
| --- | --- |
| `container-wrapper` | `container-launcher` |
| `container-engine` | `container-podman-access` |
| `container-filesystem` | `container-isolation` |

`openspec validate --specs` passed: 4 specs, 0 failures.

## Narrowed exposed state (A07, A09): 2026-11-09

Change `narrow-exposed-state` (Wave 2). Host: rootless Podman 4.9.3 server.
Image `pi-container` (`d2c47c167ea5`), unchanged by this change. No credentials,
Pi login or model requests were used.

Behavior changes:

- `~/.gitconfig` is no longer mounted by default. Exact
  `PI_CONTAINER_GITCONFIG=1` mounts it read-only at `$HOME/.gitconfig` from its
  physical file. The opt-in fails before any engine query when the path is not
  a regular file.
- `PI_MOUNT_GITCONFIG` is a deprecated alias that prints a warning: `1` mounts
  and `0` does not. Other values, and conflicts with `PI_CONTAINER_GITCONFIG`,
  are errors.
- While `~/.gitconfig` exists and neither variable is set, one notice explains
  the change; `PI_CONTAINER_GITCONFIG=0` silences it.
- The three `.wrapper-test-*` directories from 2026-07-02 were removed. They
  held only a fake `podman` and empty `home` and `project` directories from the
  shell suite replaced in `651c9bc`. `.test-state/` is now ignored.

| Check | Result |
| --- | --- |
| Unit discovery in a runner container (wrapper tests; runtime tests skipped without opt-in) | 62 tests, OK (11 skipped) |
| New wrapper cases | default without mount and with notice; exact opt-in from a symlink's physical target; non-exact values; missing and directory paths; alias in both directions; conflicts; invalid alias values; help; no scratch directories |
| `bash tests/run-runtime.sh` (real rootless engine) | 11 tests, OK |
| New real-engine case | `~/.gitconfig` absent by default; with the opt-in, readable through `git config --global` and not writable; host file unchanged |
| `bash -n`, ShellCheck (`pi-container.sh`, `test.sh`, `test-wrapper.sh`, `tests/run-runtime.sh`), `git diff --check` | Passed |
| Markdownlint (README, SECURITY, CHANGELOG, validation evidence, change Markdown) | 0 errors |

Initial failures and reruns: the change Markdown first failed markdownlint
(missing blank lines and no top-level heading in the delta specs). It was
reformatted to the repository's `# Spec Delta` convention and rerun. The two
pre-existing `project-with-spaces-0/1` containers from 2026-11-03 were present
before and after the runs and were left untouched.

## Common wrapper baseline (A01, A02, A08, A11): 2026-11-09

Change `align-wrapper-baseline` (Wave 2). Host: rootless Podman 4.9.3 server.
Image `pi-container` (`d2c47c167ea5`, Pi 0.80.8), unchanged by this change. No
credentials, Pi login or model requests were used.

Pi approval facts, from `pi --help` on that image: Pi exposes no tool-approval
option and runs its tools without prompts. `--approve`/`-a` means "Trust
project-local files for this run". The wrapper therefore has no YOLO switch;
`PI_CONTAINER_YOLO` only prints a warning that it has no effect.

Behavior changes:

- **Common names.** Wrapper settings use `PI_CONTAINER_IMAGE`,
  `PI_CONTAINER_PODMAN`, `PI_CONTAINER_PODMAN_SOCKET`,
  `PI_CONTAINER_MEMORY_LIMIT`, `PI_CONTAINER_CPU_LIMIT`,
  `PI_CONTAINER_PIDS_LIMIT`, `PI_CONTAINER_RUN_TIMEOUT` and
  `PI_CONTAINER_ALLOW_UNSAFE_WORKSPACE`. The earlier names warn, and
  conflicting old and new values fail before engine queries.
- **Budgets and lifetime.** They are validated with the `sandbox-ref-2` rules;
  only an unset variable selects a default. The created container is inspected
  and started only when the configured budgets match. A lifetime stop prints a
  notice and keeps the client status.
- **Sensitive workspaces.** The guard uses the reference refused set on
  physical paths, which adds `/tmp` and `/mnt/<letter>`, and only exact `1`
  overrides it.

| Check | Result |
| --- | --- |
| Unit discovery in a runner container (wrapper tests; runtime tests skipped without opt-in) | 71 tests, OK (14 skipped) |
| New wrapper cases | alias table (old alone, new alone, equal, conflicting, switch meaning); every rejected budget and lifetime form with no engine call or state; inspection mismatch and failure removing only the owned container without start; lifetime notice and early exit; refused roots including `/tmp`, `/mnt/d` and a symlink to `/etc`, worktree parent, exact and non-exact override and the old alias; YOLO warning with unchanged arguments; help |
| `bash tests/run-runtime.sh` (real rootless engine) | 14 tests, OK |
| Effective hardening | Zero capability sets, `NoNewPrivs: 1`; `memory.max=4294967296`, `pids.max=512`, `cpu.max=200000 100000` by default and `1610612736`/`256`/`150000 100000` overridden, with and without delegation |
| Process limit 32 | Process creation refused inside the session |
| Lifetime (`PI_CONTAINER_RUN_TIMEOUT=3`, `sleep 30`) | Stopped; client status 255; notice printed. Early exit kept status 4 without notice |
| Refused home workspace | Exit 1 before engine use |
| `bash -n`, ShellCheck, hadolint with `.hadolint.yaml` (production and runner Containerfiles), `git diff --check` | Passed |
| Markdownlint (README, SECURITY, CONTRIBUTING, CHANGELOG, AGENTS, validation evidence, change Markdown) | 0 errors |

The README was reordered into the common section order: requirements, quick
start, optional Podman API access, usage, environment, mounts and security,
included tools, troubleshooting, verification, migration, security and
license. A sentence-level comparison with the previous file found only renamed
variables and the intentionally rewritten guard, budget and table rows.

Initial failures and reruns:

- **Wrapper tests, first run.** Two existing assertions expected the old help
  text and unconverted budget flags. After that, the new rejection cases
  failed because a state directory created earlier in the same test was
  checked. The rejected cases now use a fresh home.
- **README reorder.** The first attempt missed four trailing sections and
  demoted the Podman subsections one level too far, which markdownlint caught.
- **hadolint.** Run from stdin, it ignored `.hadolint.yaml` and reported DL3008.
  The documented command now passes the configuration, as CI does.

Containers present on the host before and after the runs (`project-with-spaces-0/1`
from 2026-11-03, `project-0`, `strange_allen` and the agent's own session) were
not created by these tests and were left untouched.

## Runtime image and container home (A03, A04, A05, A06): 2026-11-09

Change `align-runtime-image` (Wave 2). Host: rootless Podman 4.9.3 server. No
credentials, Pi login or model requests were used.

Pinned inputs:

- base `docker.io/library/node:22-bookworm-slim@sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da`;
- `@earendil-works/pi-coding-agent@0.80.8` (from `.version`);
- `@fission-ai/openspec@1.16.0`;
- optional `bun@1.3.14`.

npm channel facts: `npm view` reports a registry SHA-512 integrity for Pi
0.80.8 and `bun@1.3.14`. Bun's platform binaries (`@oven/bun-linux-x64` and
others) are exact-version optional dependencies selected by its postinstall.
The build fails unless `pi --version`, `openspec --version` and, with Bun,
`bun --version` report the recorded versions. A build with a nonexistent
`PI_VERSION` failed as expected.

Baseline before the change: the previous `pi-container` image (`d2c47c167ea5`,
floating base) had `HOME=/home/node` in the image. It lacked `openspec`,
`podman` (without the delegation variant), `bwrap`, `bzip2`, `curl`, `file`,
`gawk`, `jq`, `less`, `patch`, `ps`, `python3`, `unzip`, `xz` and `zip`.

After the change, in real sessions:

- every toolset command, `pi`, `openspec` and `podman` are present;
- `HOME=/pi-home` is a tmpfs, and the host `~/.pi` and `~/.agents` are seen at
  `/pi-home/.pi` and `/pi-home/.agents`;
- a scratch file in the home disappears after the session, while state writes
  persist;
- `PI_CONTAINER_STATE_DIR` persists its whole home across sessions with mode
  700 and leaves `~/.pi` untouched;
- the explicit Bun build reports `bun --version` 1.3.14 and runs a script;
- the same image launched without `PI_ENABLE_BUN` stops as stale and names
  `--container-build`.

| Check | Result |
| --- | --- |
| Unit discovery in a runner container (wrapper and pin tests; runtime tests skipped without opt-in) | 76 tests, OK (15 skipped) |
| New wrapper cases | stale image stops without build or create; missing image builds; explicit build passes only `PI_VERSION` and `INSTALL_BUN`; Bun selection changes the hash; one warning each for `PI_BUN_VERSION` and `PI_PULL_ALWAYS`; dedicated home destinations; isolated state in writable and read-only modes with invalid, foreign and overlapping values; help |
| `tests/test_image_pins.py` | Passes; mutated recipes (tag-only base, `@latest`, unversioned package, version range, missing package, `curl \| bash` installer, missing toolset package) fail |
| `./test.sh` (disposable image build plus `tests/run-runtime.sh` with Bun) | 15 tests, OK, run twice (before and after the last wrapper edit) |
| Build context | Only `Containerfile`, `.containerignore` and `.version` reach the build |
| Lifetime | Status 255 with the notice, unchanged |
| `bash -n`, ShellCheck, hadolint with `.hadolint.yaml`, `git diff --check` | Passed |
| Markdownlint (README, SECURITY, CONTRIBUTING, CHANGELOG, AGENTS, validation evidence, change Markdown) | 0 errors |

Initial failures and reruns:

- **Wrapper suite.** After the code change, seven existing assertions failed
  as expected because they named host-path destinations, the old build
  arguments or the automatic stale rebuild. They now expect the new layout and
  policy.
- **Pin test parser.** The parser copied from Codex read the `if` clause
  around the Bun install as package names. It now reads only the text after
  `npm install`.
- **Runtime Bun check.** It relied on the automatic stale rebuild. It now builds
  a disposable Bun image explicitly with `--container-build`, checks that the
  stale stop happens, and removes the image.
- **ShellCheck.** It reported SC2015 on the new private-mode check. The line is
  annotated, because `die` must also run when the second test fails.

The agent sandbox has a read-only home, so the image was built through
`./test.sh` and the wrapper's `--container-build` inside the runtime suite. The
operator's existing `pi-container` image (`d2c47c167ea5`) was not rebuilt, so
its next launch reports it as stale and asks for `--container-build`. The
`localhost/pi-align-test:bun` image built during the investigation was
removed. Containers present before the runs were left untouched.

## Network egress port (`add-network-egress`): 2026-11-10

Target: WSL2 kernel 6.6.87.2, Podman client 4.3.1 and server 4.9.3, Netavark.
The runtime image `localhost/pi-container:latest` was rebuilt from the current
recipe: ID `39082eebb4b7…`, Pi 0.80.8, Python 3.11.2, OpenSSL 3.0.22. The
previous tag predated Wave 2 and had no `python3`.

### Measured Pi endpoints and controls

Method: a static scan of the installed `@earendil-works/pi-coding-agent` 0.80.8
package, plus credential-free `pi -p` runs in `--network=none` containers.
`HTTPS_PROXY` pointed at a loopback proxy that logged every request and
answered 403. Every run used dummy keys.

| Use | Host | Key variable read by Pi |
| --- | --- | --- |
| Anthropic | `api.anthropic.com` | `ANTHROPIC_API_KEY` |
| OpenAI | `api.openai.com` | `OPENAI_API_KEY` |
| Gemini (`--provider google`) | `generativelanguage.googleapis.com` | `GEMINI_API_KEY`. `GOOGLE_API_KEY`, which the wrapper used to forward, is not read: with only that variable Pi reports a missing key |
| OpenRouter | `openrouter.ai` | `OPENROUTER_API_KEY` |
| Version check and install telemetry | `pi.dev` (`/api/latest-version`; share viewer `pi.dev/session/`) | — |

Optional-traffic controls:

- **Version check and telemetry flags alone.** With `PI_SKIP_VERSION_CHECK=1`
  and `PI_TELEMETRY=0`, a startup request to `pi.dev` remains.
- **`PI_OFFLINE=1`** ("disable startup network operations") removes it and
  still lets the model request through.
- **Writable settings.** With `PI_OFFLINE=1`, a writable
  `~/.pi/agent/settings.json` that enables install telemetry and update checks
  causes no `pi.dev` request.
- **Protected values.** Restricted sessions set `PI_OFFLINE=1`,
  `PI_SKIP_VERSION_CHECK=1` and `PI_TELEMETRY=0`.

Subscription and OAuth logins (`/login`) were not measured. They have no
profile and remain unsupported in restricted modes.

### Node client behavior

Pi on Node 22 sends its HTTPS requests as CONNECT through `HTTPS_PROXY`.
A fixture CA was tested with a `CA:FALSE`, `serverAuth` leaf certificate for
`api.anthropic.com`, behind a CONNECT proxy:

| CA setting | Result |
| --- | --- |
| No CA variable | Refused: the TLS handshake was closed by the client |
| `NODE_EXTRA_CA_CERTS` | `POST /v1/messages` reached the fixture |
| `SSL_CERT_FILE` alone | Refused; Node does not read it |

The host CA contract sets all four variables, so `NODE_EXTRA_CA_CERTS` covers Pi.

### Pi under the guard (offline)

The guard was packaged from toolchain `localhost/pi-guard-toolchain:development`
(`0b69ba43c894…`, the reference toolchain). Its SHA-256 is
`0c647dfea75667a46a8cd4cc4dfea4ee3d10363752ea7ce5957162bacd6d7ec9`, identical
to Claude, Codex and OpenCode. The proxy image `localhost/pi-egress:local` is
`13adbfafd7bd…`, the same agent-neutral image. The runs used Pi's layout:

- `--network=none`, private PID and IPC namespaces, a read-only root, no
  capabilities and no-new-privileges;
- noexec tmpfs mounts for `/tmp`, `/var/tmp`, `/run` and `/pi-home`;
- the npm cache tmpfs, and `.pi` and `.agents` bind-mounted below the home.

| Check | Result |
| --- | --- |
| Layout | The guard reported `enforced revision=abi3-seccomp-mux-v1 abi=3` with the noexec home, the npm cache tmpfs and the state binds |
| `pi -p` against a loopback OpenAI-compatible stub (a `models.json` provider with `openai-completions` and base URL `http://127.0.0.1:18080/v1`) | The stub returned a `bash` tool call. The tool wrote the sentinel to the workspace, owned by the caller UID 1000, and the second turn returned `fixture-done` |
| Pi TUI in a PTY | Rendered, then exited with status 0 after `/quit` or two Ctrl+C (about 13 seconds including startup). A first attempt hung only because the test harness sent no Enter and had no timeout |
| `pi --version` | `0.80.8` |
| `npm install` at runtime | Fails (exit status 1): no registry is reachable. Extensions must be preinstalled during maintenance |
| Named Unix socket | Denied (`PermissionError`); `pi -p`, its tools and the TUI need none |
| Bun 1.3.14 (image built with `INSTALL_BUN=1`) | `bun -e` ran under the guard and wrote a workspace file; listening on a Unix socket failed |
| `bwrap` | Only the example extension `examples/extensions/sandbox` references it; Pi itself does not use it |

Runtime images rebuilt from the updated recipe, which copies
`network/relay.py` and `network/mux.py` to `/opt/sandbox-egress/` (both match
by SHA-256):

| Image | ID | Contents |
| --- | --- | --- |
| `localhost/pi-container:latest`, without Bun | `099873e2a000…` | Pi 0.80.8 |
| Disposable Bun variant, removed after the check | `9ec891bf59a4…` | Pi 0.80.8, Bun 1.3.14 |

### Final verification: 2026-11-10

Target as above (WSL2 kernel 6.6.87.2, Landlock ABI 3, Podman client 4.3.1 and
server 4.9.3, Netavark). Shared files at `claude-container` `sandbox-ref-6`
(commit `3150bfe`). Images: `localhost/pi-container:latest` `099873e2a000…`,
`localhost/pi-egress:local` `13adbfafd7bd…`, toolchain `0b69ba43c894…`; guard
SHA-256 `0c647dfe…6d7ec9`.

`sandbox-ref-6` was found during this apply. The wrapper reads `.version`, which
the shared installation manifest of `sandbox-ref-5` did not include, so five
shared qualification tests failed. The reference added the optional profile
field `install.files`; Pi declares `.version`.

| Check | Result |
| --- | --- |
| `bash -n`, ShellCheck | Passed, no findings |
| `--wrapper` | Passed: 71 tests. One run had a `test_lifetime_notice` failure (the known whole-second timing granularity); two reruns of that test passed |
| `--shared` (includes `test_reference_copy.py`) | Passed: 134 tests, 27 skipped (run by the modes) |
| `--qualification` | Passed: 18 tests (before `sandbox-ref-6`: five failures from the missing `.version`) |
| `--network-feasibility`, `--network-policy`, `--mux` | Passed: 1, 14 and 26 tests |
| `--guard`, `--guard-idle` | Passed: 19 tests (1 skipped) and 1 test |
| `--network` (offline, provider, TLS fixture, concurrency, cleanup, `pi -p` with a streamed tool call, TUI) | Passed: 21 tests |
| default (unrestricted runtime suite) | Passed: 15 tests. One run had a `test_native_lifetime_timeout` failure (same timing granularity); two reruns passed |
| `test.sh` | Passed: 15 tests |
| `test-wrapper.sh` | Not runnable on this host: `/tmp` is noexec and `/mnt/d` cannot hold Unix sockets. It runs the same `test_wrapper.py` that `--wrapper` runs in the runner |
| `openspec validate add-network-egress --strict`, `git diff --check` | Valid, clean |

No container, volume or network labeled for `io.pi-container` remained after
the runs; the pre-existing containers were untouched.

Operator-run authenticated checks (real keys for `anthropic-api`,
`openai-api`, `gemini-api` and `openrouter-api`) are unavailable here and
remain pending.

## Guided setup (`add-container-setup`): 2026-11-10

Target as in the network egress port (WSL2 kernel 6.6.87.2, Landlock ABI 3,
Podman client 4.3.1 and server 4.9.3, Netavark). Shared files at
`claude-container` `sandbox-ref-8` (commit `12cffab`). Images:
`localhost/pi-container:latest` `099873e2a000…`, `localhost/pi-egress:local`
`13adbfafd7bd…`, toolchain `0b69ba43c894…`.

Two reference tags were created during this change:

- `sandbox-ref-7` adds the optional profile field `install.runtime_build`. Pi
  declares `wrapper`, so setup builds the runtime image through
  `pi-container.sh --container-build` with the `PI_VERSION` and `INSTALL_BUN`
  build arguments and the `build-inputs-hash` label. A plain `podman build`
  would produce an image the staleness check refuses.
- `sandbox-ref-8` fixes the shared `tests/test_setup.py`: one test patched
  `build_image`, which `prepare_artifacts` reaches only on the default `recipe`
  path. It now patches `build_runtime`. No setup code changed.

Codex and OpenCode adopted both tags before this copy, with `--shared`,
`--setup` and `--qualification` passing.

### Guided setup in provider mode with the `gemini` method

Recorded by `tests/test_setup_runtime.py`
(`test_provider_gemini_transcript`) under a pseudo-terminal, with a disposable
`HOME`, no API key set and no systemd changes:

- The residual exfiltration notice listed `api.anthropic.com`,
  `api.openai.com`, `generativelanguage.googleapis.com` and `openrouter.ai`,
  and required an explicit acknowledgement.
- The method `gemini` saved the protected profile `gemini-api`.
- The maintenance review asked for authorization before any image or guard
  preparation.
- The guard reported `abi3-seccomp-mux-v1`, followed by
  `Sandbox qualification: locally-qualified` and `Sandbox: ready`.
- Setup ended with `Authentication pending. Supply GEMINI_API_KEY`.
- The managed `--version` launch printed `0.80.8` with no
  `PI_CONTAINER_YOLO` warning (the saved value was `0`).

### Final verification

| Check | Result |
| --- | --- |
| `bash -n`, ShellCheck | Passed, no findings |
| `--wrapper` | Passed: 74 tests |
| `--shared` (includes `test_reference_copy.py` and `test_alignment.py`) | Passed: 144 tests, 27 skipped (run by the modes) |
| `--setup` (shared `test_setup.py`, unchanged) | Passed: 64 tests |
| `--setup-runtime` (offline, provider, unrestricted, wrapper-built runtime image, Gemini transcript) | Passed: 4 tests |
| `--qualification` | Passed: 18 tests |
| `--network` | Passed: 21 tests |
| default (unrestricted runtime suite) | Passed: 15 tests |
| `test.sh` | Passed: 15 tests |
| `test-wrapper.sh` | Not runnable on this host, as before; `--wrapper` runs the same `test_wrapper.py` |
| `openspec validate add-container-setup --strict`, `git diff --check` | Valid, clean |

No container, volume or network for `io.pi-container` remained after the runs.
Pre-existing containers and images were untouched.

Operator-run authenticated checks for the four profiles remain pending.

## Adoption of `sandbox-ref-9`: 2026-11-10

`claude-container` tag `sandbox-ref-9` (commit `8b191e5`) lets an account method
declare empty `login_args`, so setup can offer sign-in inside the interactive
agent (needed by Antigravity, whose CLI has no login command). The changed
shared files `network/agent_profile.py`, `setup/setup.py`,
`tests/test_agent_profile.py` and `tests/test_setup.py` were copied unchanged;
the `tests/test_reference_copy.py` manifest moved to the tag. Pi's API-key
methods keep their current setup behavior.

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh --shared` | Passed: 145 tests, 27 skipped (run by the modes) |
| `bash tests/run-runtime.sh --setup` | Passed: 65 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 4 tests |

## Adoption of `sandbox-ref-10`: 2026-11-11

Copied from `claude-container` tag `sandbox-ref-10` (commit `0f6585f`):

- `network/agent_profile.py`, `setup/common.py`, `setup/setup.py`;
- `tests/test_agent_profile.py`, `tests/test_setup.py`.

The `tests/test_reference_copy.py` manifest moved to the tag.
`agent/profile.json` sets `native.private_shared_dirs: true`. The cause was an
operator setup that failed with only `Setup command failed (exit 1)`: the
wrapper refused a non-private `~/.agents` in the smoke launch, while setup had
checked only `~/.pi`. Setup now refuses that directory before image work and
shows the smoke stderr on failure.

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh --shared` | Passed: 146 tests, 27 skipped (run by the modes) |
| `bash tests/run-runtime.sh --setup` | Passed: 68 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 4 tests, after a rerun (see below) |
| `bash tests/run-runtime.sh --wrapper` | 74 tests; 72 passed. `test_permanently_stalled_creation_signal_matrix` failed in 2 subtests on `elapsed > 3` (2.6 to 2.9 s), also when run alone. The same timing failure occurs on `main` in `codex-container`, and this adoption changes neither the wrapper nor `test_wrapper.py`. It is recorded as an environment timing issue after the host crash, not a regression |

A first run of all wrappers' suites was interrupted by a host crash. The crash
left a test-runner image (`pi-runtime-runner-1000-124363`) whose cached package
layer had an empty `libsubid.so.4.0.0`, so the next `--setup-runtime` run failed
with `podman: error while loading shared libraries`. After that image was
removed, the rerun built a fresh layer and passed.

## Operator authenticated session: 2026-11-11

The operator ran an authenticated Pi session in provider mode with the
setup-default profile `anthropic-api`. In the TUI, they asked the model to confirm
that it could use the harness tools and to report the sandbox's access limits.
The model did both, and the operator found the result correct.

Setup succeeded after `PI_ENABLE_BUN` was unset and `~/.agents` was made
private. `sandbox-ref-10` now refuses a non-private `~/.agents` before image
work. A Bun image still fails qualification, which is an open decision.

This covers an authenticated model request with tool use through the sandbox.
The `openai-api`, `gemini-api` and `openrouter-api` profiles remain pending. Full profile verification under the readiness checklist is not
claimed. The checklist also covers streaming and long-lived requests,
WebSockets, sign-in, token reuse and refresh, CA behavior and shell mode.

## Adoption of `sandbox-ref-12` and lab-host fixes (`adopt-lab-host-fixes`): 2026-11-12

Copied from `claude-container` tag `sandbox-ref-12` (commit `fd196c9`),
adopted directly from `sandbox-ref-10`:

- `network/.containerignore`, `network/README.md`, `network/agent_budgets.py`;
- `network/control.py`, `network/guard-build.Containerfile`, `network/guard.c`;
- `network/proxy.py`, `network/proxy_hardening.py`;
- `network/qualification_peer.py`, `network/qualification_probe.py`,
  `network/qualification_records.py`, `network/qualification_runtime.py`;
- `network/qualify.py`, `network/session.py`;
- `setup/setup.py`, `setup/smoke.py`;
- `tests/test_guard.py`, `tests/test_network_policy.py`,
  `tests/test_qualification.py`, `tests/test_session.py`, `tests/test_setup.py`.

The `tests/test_reference_copy.py` manifest moved to the tag.

A first adoption of `sandbox-ref-11` was discarded, as `docs/propagation.md`
requires. The shared
`test_runtime_build_receives_host_ca_only_when_trusted` assumed
`runtime_build: recipe` and failed for Pi's wrapper-built runtime.
`sandbox-ref-12` fixes that test and also runs every qualification container
in `/`.

Pi adaptations, equivalent to the Codex and OpenCode ports:

- the Podman 5 `unix://` socket report is reduced to its pathname;
- each budget is requested only when its cgroup controller is delegated,
  with notices, and the inspection requires enforced budgets and no
  unenforced one;
- the `/run/secrets` mask;
- a `noexec` `/dev`, `devpts` and an empty read-only `/dev/shm` instead of
  `--read-only-tmpfs=false`. The `noexec` `/tmp`, `/var/tmp`, `/run`, the
  home, the npm cache and the delegated Podman storage tmpfs are unchanged;
- the host CA selection moved into `select_ca_bundle()`, before any build,
  so the build-only refresh that setup uses also passes the `build-ca`
  secret. The secret does not enter `build-inputs-hash`;
- `.containerignore` admits `podman-build-secret*`;
- Debian packages are fetched over verified HTTPS in the first `RUN`.

The pin tests also reject a future `WORKDIR` that no build step creates. Pi
declares none.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 358 tests, 68 skipped |
| `python3 -m unittest discover -s tests -p test_wrapper.py` | Passed: 81 tests. New cases: socket URL and invalid `unix://` values; every subset of controllers; unverifiable lists; unenforced budget present or enforced budget missing; device and secrets mounts in every unrestricted mode, offline and provider; proxy secrets mask and budgets; build secret for build-only and launch builds with and without trust, with an unchanged staleness label; an invalid bundle stops build-only before image operations |
| `python3 -m unittest tests.test_image_pins` | Passed: 7 tests. Transport, toolchain and workdir checks with mutations adapted to Pi's two-step recipe; the toolset check accepts `apt-get -o ... install` |
| `bash tests/run-runtime.sh --shared` | Passed: 159 tests, 28 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 71 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 4 tests, including the wrapper-built runtime |
| `bash tests/run-runtime.sh --qualification` | Passed: 27 tests, with `localhost/pi-guard-toolchain:development` (`215f5ffc1023`) |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped (the 305-second idle check) |
| `bash tests/run-runtime.sh --network` | Passed: 21 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 15 tests |
| `./test.sh` (disposable image with Bun, real wrapper checks) | Passed: 15 tests; the test image was removed |
| Runtime image via `PI_CONTAINER_NETWORK=unrestricted PI_CONTAINER_MAINTENANCE=1 PI_CONTAINER_IMAGE=localhost/pi-container:adopt-ref-11 ./pi-container.sh --container-build` | Image `9d90d493f905`. Debian sources `https://`, no `/tmp/apt-bootstrap-ca.pem`, `ca-certificates` installed, Pi `0.80.8` (`.version`), OpenSpec `1.16.0`, no `WORKDIR` (`/`). The `build-inputs-hash` label equals the launcher's current hash (`d37f2c98…`) |
| `bash -n pi-container.sh test-wrapper.sh test.sh tests/run-runtime.sh`, `git diff --check`, `openspec validate adopt-lab-host-fixes --strict` | Passed, clean, valid |
| Parity table | SHA-256 `4079aef2ddc9883bf8208deb0c0906cc825f9228a2a6198b901b9b523d1eb376`, identical to claude-container. Codex and OpenCode will match after adopting `sandbox-ref-12` |
| Operator `--container-setup` on this host | First run failed: the qualification security-probe container was created but never started within the 30-second probe timeout (engine stall). The same invocation completed in under a second right after. The leftover created container was removed. Second run passed (operator-reported, 2026-11-12) |
| Operator `--container-setup` on the Rocky Linux 9 lab host | Passed (operator-reported, 2026-11-12): runtime, toolchain and proxy images rebuilt (tag suffix `setup-c46d9009767b4c8084aeb29378e5e168`); `Sandbox qualification: locally-qualified`; `Sandbox: ready`; both state directories private. Authentication pending (`anthropic-api` key supplied at launch); no authenticated model request |
| Operator `--container-setup` on the newer WSL host | First run failed: the setup's build-only refresh inherited `PI_ENABLE_BUN=1` from the operator's shell (image label = Bun inputs), while qualification keeps only `PATH`, `CONTAINER_HOST` and budgets, so the launcher computed the non-Bun hash and reported the image as stale. After removing `PI_ENABLE_BUN` from the environment, the second run passed (operator-reported, 2026-11-12): images rebuilt (tag suffix `setup-b747721ff2304ba89dfcef90bab26e06`), `locally-qualified`, `Sandbox: ready`; authentication pending (`OPENROUTER_API_KEY` supplied at launch). Bun selection for setup and restricted modes remains an open decision |

Every Pi image is stale until rebuilt (the `Containerfile` and
`.containerignore` change), and restricted installations rerun setup.

## Engine-provided `/dev` for pseudo-terminals: 2026-11-12

Change `use-engine-dev-for-pseudo-terminals`, launcher only, as in the Claude
reference (claude-container `docs/validation.md`, same title), Codex and
OpenCode. No shared file changes.

Pi and shell containers no longer mount their own `/dev` tmpfs or `devpts`.
The explicit `devpts` from `sandbox-ref-11` took the kernel defaults
`mode=600,ptmxmode=000`, so no process in a session could open a
pseudo-terminal ("out of pty devices"). The terminal itself attached,
because the engine allocates the console outside that `devpts`. The engine's
`devpts` is `mode=620,ptmxmode=666`.

On Podman 5, `/dev` is now the engine's writable tmpfs without `noexec`.
Pi's own temporary mounts are all `noexec`, so this is a policy change. The
workspace bind mount was already writable and executable. The requirement
"Terminal-compatible device mounts" is replaced by "Engine-provided device
mounts allow pseudo-terminals".

| Check | Result |
| --- | --- |
| Image `5428725d0274` (`localhost/pi-container:setup-7c06…`, from the operator's setup on this host) with the previous `/dev` arguments | `pty.openpty()`: "out of pty devices" |
| `test_pseudo_terminals_and_device_masks` (new) with the previous launcher | Failed: "out of pty devices" |
| `test_pseudo_terminals_and_device_masks` with the fix | Passed |
| `tests/test_wrapper.py` | Passed: 81 tests. With the previous launcher, the updated assertions fail (12 failures) |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 359 tests, 69 skipped (the runtime tests are opt-in) |
| `bash tests/run-runtime.sh` (`test_runtime.py`, same image) | Passed: 16 tests, including `test_identity_storage_hardening_and_ephemeral_lifetime` and `test_pseudo_terminals_and_device_masks` (`PI_ENABLE_BUN` unset) |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator-reported, 2026-11-13) on all three hosts, with `PI_ENABLE_BUN` unset |

Qualification digests the launcher, so restricted installations rerun
`--container-setup`. The runtime image is unchanged.

## Bun removal: 2026-11-13

Change `remove-bun`, Pi-specific files only. No shared file changes.

The image no longer offers the optional Bun runtime. Setup always built the
runtime image without Bun, and qualification could not accept an image built
with it, so a `PI_ENABLE_BUN` left in the operator's shell made the setup
fail as stale (see "Operator `--container-setup` on the newer WSL host"
above). This closes the open Bun decision recorded there.

- `Containerfile` has no `INSTALL_BUN` or `BUN_VERSION`; the image has a
  single variant.
- `pi-container.sh` no longer reads `PI_ENABLE_BUN`. `PI_BUN_VERSION` is no
  longer warned about, while `PI_PULL_ALWAYS` still is. The build passes only
  `PI_VERSION`.
- The `build-inputs-hash` covers exactly the five build-context files, so
  every existing runtime image is stale once.

| Check | Result |
| --- | --- |
| `tests/test_image_pins.py` with the previous recipe | Failed as intended: `unexpected package is installed: bun@1.3.14`. New cases: unexpected package; the unversioned-package and remote-installer mutations now use OpenSpec |
| Updated `tests/test_wrapper.py` cases with the previous launcher | Failed as intended (build arguments, inert `PI_ENABLE_BUN`/`PI_BUN_VERSION`, help text) |
| `tests/test_image_pins.py` with the change | Passed: 7 tests |
| `tests/test_wrapper.py` | Passed: 81 tests |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 359 tests, 69 skipped (the runtime tests are opt-in) |
| `./test.sh` (disposable image built without Bun, then `tests/run-runtime.sh`) | Passed: 16 tests, including `test_native_pi_help_version_npm_git_and_no_bun` (`bun` absent) and `test_pseudo_terminals_and_device_masks`; the test image was removed |
| `grep -rni bun` over live files | Remaining hits: existing dated records, existing changelog entries, the removal notes in `README.md` and `CHANGELOG.md`, and test assertions that Bun is absent or inert |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator-reported, 2026-11-13) on all three hosts, provider mode with the `openrouter-api` profile |

Qualification digests the launcher and the runtime image changes, so every
installation reruns `--container-setup`.

## Adoption of `sandbox-ref-16` and the toolchain library (`adopt-sandbox-ref-16`): 2026-11-14

Copied from `claude-container` tag `sandbox-ref-16` (commit `1fa091e`),
adopted directly from `sandbox-ref-12`:
`network/agent_profile.py`, `network/control.py`,
`network/qualification_records.py`, `setup/common.py`,
`tests/test_alignment.py`, `tests/test_qualification.py`,
`setup/toolchains.py`, `tests/test_toolchains.py`.
The `tests/test_reference_copy.py` manifest moved to the tag.

Wrapper port of the reference toolchain library (claude-container
`add-toolchain-library`; Codex `adopt-sandbox-ref-14`, OpenCode
`adopt-sandbox-ref-16`):

- `--container-toolchain add|list|remove|verify`, dispatched before the
  network mode and accepted only as the first argument;
- `PI_CONTAINER_TOOLCHAINS`, parsed like the other boolean settings, and
  `PI_CONTAINER_TOOLCHAINS_DIR`;
- the library checked against the workspace and every writable state
  directory (`~/.pi` and `~/.agents`, or the isolated
  `PI_CONTAINER_STATE_DIR`) before any image or container operation;
- the read-only `/toolchains` mount (`ro,nosuid,nodev`), with
  `--mount-target /toolchains` in restricted modes;
- default toolchain `PATH` entries appended after the image `PATH`, read from
  the session image's `.Config.Env`;
- the toolchain environment placed before the launcher's own `--env` values,
  so `PI_OFFLINE=1`, `PI_SKIP_VERSION_CHECK=1` and `PI_TELEMETRY=0` win over a
  toolchain that names them. Since `sandbox-ref-15`, toolchains cannot set
  `LD_`, `XDG_`, `PI_CONTAINER_` or `SANDBOX_` variables.

The README has a "Toolchains" section with the `AGENTS.md` instruction line;
the example recipes are linked in claude-container.

`tests/run-runtime.sh` mounts a private executable tmpfs at
`/sandbox-test-tmp` as `SANDBOX_TEST_TMPDIR`, and `tests/test_wrapper.py`
creates its fixtures there. `./test-wrapper.sh` creates a private
`SANDBOX_TEST_TMPDIR` below `XDG_RUNTIME_DIR` (or `~/.cache`) when it is
unset, and removes it on exit, because the library refuses a world-writable
ancestor such as `/tmp`.

Fixture adaptations required by the new mount:

- `tests/test_wrapper.py`:
  - a workspace that contains the library (sensitive-workspace cases) runs
    with the library moved outside it;
  - the bare wrapper copy without the diagnostics filter runs with
    `PI_CONTAINER_TOOLCHAINS=0`, since it has no `setup/`;
  - the restricted fixture installs `setup/common.py`, `setup/toolchains.py`
    and `Containerfile`;
- `tests/fake_podman.py` answers the image `.Config.Env` inspection;
- `tests/test_runtime.py`: the home moved outside the worktree base, which
  otherwise overlaps the library, and the nested-caller check also mounts
  that home;
- `tests/test_network_runtime.py`: the synthetic installation gains
  `setup/common.py`, `setup/toolchains.py` and `Containerfile`.

| Check | Result |
| --- | --- |
| New `tests/test_wrapper.py` cases with the previous launcher | Failed as intended (dispatch, mount, private creation, unsafe library including state overlap, disabled mount, appended `PATH`, restricted `--mount-target` and Pi settings order) |
| `python3 -m unittest tests.test_reference_copy tests.test_toolchains` (private tmpfs), including the agent-identifier scans | Passed |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 391 tests, 72 skipped (the runtime tests are opt-in) |
| `./test-wrapper.sh` | Passed: 87 tests |
| `bash tests/run-runtime.sh --shared` | Passed: 160 tests, 28 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 71 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 4 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 28 tests |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped (the 305-second idle check) |
| `bash tests/run-runtime.sh --network` | Passed: 22 tests, including a toolchain added on the host during an offline session, usable without direct network |
| `bash tests/run-runtime.sh --wrapper` | 87 tests. An earlier run passed. In the full sequence, `test_lifetime_notice` failed once: exit status 255 without the lifetime notice. The test and the timing code are unchanged. It is timing-sensitive: the fake engine sleeps 2.2 s against a 2-second limit, measured in whole `SECONDS`. Three isolated reruns passed |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 18 tests, including archive and image sources, a failing check, the read-only mount, the image's `node` and `python3` kept first, and the omitted mount |
| `./test.sh` (disposable image, then `tests/run-runtime.sh`) | Passed: 18 tests; the test image was removed |
| Five-wrapper parity table | Identical to claude-container's (`sandbox-ref-16`) |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host, `java -version` with the Temurin 21 toolchain, and `--container-toolchain verify java21` | Passed (operator-reported, 2026-11-14): `main` pushed; `java -version` reports Temurin `21.0.13+9` LTS |

Runtime image: `localhost/pi-container:setup-c027176512b2430e8df55d80e3ea170a`
as `PI_CONTAINER_IMAGE`, with `PI_ENABLE_BUN` unset. Qualification digests
the launcher and `setup/toolchains.py`, so restricted installations rerun
`--container-setup`.

## Adoption of `sandbox-ref-17`: 2026-11-14

Copied from `claude-container` tag `sandbox-ref-17` (commit `a23f155`):
`setup/toolchains.py`, `tests/test_toolchains.py`.
The `tests/test_reference_copy.py` manifest moved to the tag.

`sandbox-ref-17` splits the protected toolchain variables into two groups:

- **Neutral:** the same in every wrapper, now including
  `DBUS_SESSION_BUS_ADDRESS`. `add` rejects them, and `launch-env` fails on
  them.
- **Profile:** Pi's own variables, `PI_CONTAINER_*` and the four credential
  variables. `add` rejects them. When another wrapper's toolchain in the
  shared index sets one, `launch-env` leaves it out of the session and prints
  one warning naming the toolchain.

The README "Protected variables" bullet describes both groups and keeps the
note on Pi's session settings. The launcher reads only the standard output
of `launch-env`, and the warnings go to standard error. The launcher and the
wrapper tests are therefore unchanged.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_toolchains` (private tmpfs) | Passed: 38 tests, 1 skipped |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 393 tests, 72 skipped |
| `bash tests/run-runtime.sh --shared` | Passed: 160 tests, 28 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 71 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 4 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 28 tests |
| `bash tests/run-runtime.sh --wrapper` | Passed: 87 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 18 tests |
| Five-wrapper parity table | Identical to claude-container's (`sandbox-ref-17`) |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator-reported, 2026-11-14); `main` pushed |

Runtime image: `localhost/pi-container:setup-c027176512b2430e8df55d80e3ea170a`
as `PI_CONTAINER_IMAGE`, with `PI_ENABLE_BUN` unset. `setup/toolchains.py`
is qualified code, so restricted installations rerun `--container-setup`.

## Adoption of `sandbox-ref-18`: 2026-11-15

Copied from `claude-container` tag `sandbox-ref-18` (commit `958465b`):
`network/agent_profile.py`, `setup/common.py`, `setup/toolchains.py`,
`tests/test_agent_profile.py`, `tests/test_alignment.py`, `tests/test_setup.py`,
`tests/test_toolchains.py`.
The `tests/test_reference_copy.py` manifest moved to the tag.

`sandbox-ref-18` adds the optional profile field `native.protected_env`, runs
the toolchain check in `/`, refuses an isolated state directory that overlaps
the workspace on managed launches, and makes the alignment test check the
launcher's code and its help text separately. The shared tests passed
without adapting a Pi fixture.

Pi changes, from the cross-wrapper review of 2026-11-14:

- **Agent variables:** `agent/profile.json` declares `PI_`, `ANTHROPIC_`,
  `OPENAI_`, `GEMINI_`, `OPENROUTER_` and `GOOGLE_API_KEY`. A default
  toolchain could previously set `ANTHROPIC_BASE_URL` in Pi sessions;
  `launch-env` now leaves it out with a warning. Pi's own settings
  (`PI_OFFLINE`, `PI_SKIP_VERSION_CHECK`, `PI_TELEMETRY`) are now dropped from
  the toolchain environment instead of only being overridden later, so
  `test_restricted_sessions_declare_the_toolchain_mount_and_keep_pi_settings`
  now expects the toolchain values to be absent and one warning each.
- **Name collisions (M2):** after a failed create without an ID, an existing
  container with the candidate name is a collision only when its session
  label differs. This session's own container is reported as the creation
  failure and removed in cleanup, instead of being left behind while the
  wrapper tried the next name.
- **Label recovery (M2):** when creation was interrupted or failed without a
  published ID, cleanup looks up the session label (`ps --all --no-trunc
  --filter label=…`), confirms exactly one ID by inspecting its label, and
  removes it. A failed lookup, several IDs or an unconfirmed label keep the
  "Creation outcome unresolved" report.

`tests/fake_podman.py` now answers the session-label lookup and label
inspection. The new tests (`test_toolchain_cannot_set_agent_variables`,
`test_owned_name_is_not_a_collision`,
`test_interrupted_creation_is_recovered_by_label`) fail on `main` and pass on
the branch.

| Check | Result |
| --- | --- |
| `shellcheck pi-container.sh` | Same warning as on `main` (SC2054) |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 400 tests, 74 skipped |
| `bash tests/run-runtime.sh --shared` | Passed: 161 tests, 28 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 72 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 4 tests |
| `bash tests/run-runtime.sh --qualification` (not in the tool's checklist; shared `setup/` modules are qualified code) | Passed: 28 tests |
| `bash tests/run-runtime.sh --wrapper` | Passed: 90 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 18 tests |
| Five-wrapper parity table | Identical to claude-container's (`sandbox-ref-18`) |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (2026-11-15, reported by the operator after the push) |

Runtime image: setup image `2fe240ad73ed`
(`localhost/pi-container:setup-c0271765…`), tagged
`localhost/pi-container:latest` only for the runs and untagged by name
afterwards. Shared qualified code changes, so restricted installations rerun
`--container-setup`.

## Adoption of `sandbox-ref-20`: 2026-11-16

`sandbox-container` is now the reference (it replaced `claude-container`).
Copied from `sandbox-container` tag `sandbox-ref-20` (commit `d4fd4ca`) with
`tools/propagate.py`: `network/README.md`, `network/agent_profile.py`,
`network/policy.py`, `network/qualification_records.py`, `network/qualify.py`,
`network/session.py`, `setup/common.py`, `setup/setup.py`, `setup/toolchains.py`,
`tests/sandbox_profile.py`, `tests/test_agent_profile.py`, `tests/test_alignment.py`,
`tests/test_guard.py`, `tests/test_qualification.py`, `tests/test_session.py`,
`tests/test_setup.py` and the fixture profiles in `tests/fixtures/`. The
`tests/test_reference_copy.py` manifest moved to the tag and names
`sandbox-container` as its sibling. Per-agent: `tests/test_setup_wrapper.py`
(copied from Claude), the lifetime notice measured with a monotonic clock
(`/proc/uptime`, since WSL2 steps the wall clock backwards) from just before
container creation plus a boundary test (failed with the old launcher),
documents pointing at `sandbox-container`, parity table fixed by hand.

Runtime image: setup image `2fe240ad73ed`
(`localhost/pi-container:setup-3705f13b…`), tagged `localhost/pi-container:latest`
only for the runs and untagged by name afterwards; `PI_ENABLE_BUN` unset; WSL2
6.6.87.2, Podman 4.9.3.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 418 tests, 72 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 66 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 4 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 28 tests |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped |
| `bash tests/run-runtime.sh --network` | Passed: 22 tests |
| `bash tests/run-runtime.sh --network-policy` | Passed: 15 tests |
| `bash tests/run-runtime.sh --network-feasibility` | Passed: 1 test |
| `bash tests/run-runtime.sh --wrapper` | Passed: 91 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 18 tests |
| `./test.sh` | Passed |
| `git diff --check`, `bash -n pi-container.sh` | Passed |
| Operator `--container-setup` on the three hosts (`sandbox-ref-21`) | Passed (operator, 2026-11-16) |

## Adoption of `sandbox-ref-21`: 2026-11-16

Copied from `sandbox-container` tag `sandbox-ref-21` (commit `4b25eae`) with
`tools/propagate.py`: `tests/sandbox_profile.py`, `tests/test_guard.py`. The
`tests/test_reference_copy.py` manifest moved to the tag; parity table fixed by
hand. The shared guard runtime test now mounts the image's own native home
(`AGENT_HOME`) instead of the fixture profile's home.

Runtime image: `localhost/pi-container:setup-3705f13b91c1402ab8f7f184e1f6e886`; WSL2 6.6.87.2, Podman 4.9.3.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 418 tests, 72 skipped |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped |
| `git diff --check` | Passed |
| Operator `--container-setup` on the three hosts (`sandbox-ref-21`) | Passed (operator, 2026-11-16) |

Only shared test files changed: installations need no new setup for this tag.

## Adoption of `sandbox-ref-25`: 2026-11-18

Change `adopt-sandbox-ref-25`: full adoption of the shared launcher core, from
`sandbox-ref-21` straight to `sandbox-ref-25` (commit `6bed770`). Copied from
`sandbox-container` with `tools/propagate.py`: `network/README.md`,
`network/agent_profile.py`, `network/control.py`, `network/qualification_records.py`,
`network/qualify.py`, `setup/common.py`, `setup/launch.py`, `setup/setup.py`,
`tests/fixtures/agent/profile.json`, `tests/sandbox_profile.py`,
`tests/test_agent_profile.py`, `tests/test_alignment.py`, `tests/test_network_policy.py`,
`tests/test_qualification.py`, `tests/test_setup.py`, `launcher/core.sh`,
`tests/fake_podman.py`, `tests/fixtures/agent/launcher.sh`,
`tests/fixtures/shell-agent/launcher.sh`, `tests/test_launcher.py`. The
`tests/test_reference_copy.py` manifest moved to the tag and lists `launcher` as
a closed directory; the parity rows were copied from their repositories.

- **Launcher:** `pi-container.sh` is the reference entry script with the wrapper
  name replaced. `agent/launcher.sh` holds Pi's profile values,
  `AGENT_EXEC=/usr/local/bin/pi`, `AGENT_EXEC_TMP=0`, `AGENT_INSTALL_FILES=(.version)`,
  one credential per policy profile, `PI_OFFLINE=1`, `PI_SKIP_VERSION_CHECK=1` and
  `PI_TELEMETRY=0` for restricted sessions, and five hooks: `agent_validate`,
  `agent_mounts`, `agent_build_args`, `agent_approval_bypass` and `agent_help`.
  `agent/profile.json` drops `install.runtime_build`.
- **State (U4, U6, M4):** shared `~/.pi` and `~/.agents` stay the default;
  `PI_CONTAINER_READONLY_STATE` replaces `PI_READONLY_CONFIG`.
- **Temporary storage (U7, L7):** `/tmp`, `/var/tmp` and the shared-state home are
  512 MiB `noexec` tmpfs mounts; `/run` (32 MiB) is not writable by the session
  user; the `~/.npm` tmpfs keeps its 256 MiB default.
- **Gitconfig:** the migration notice is dropped with the aliases (design
  decision 2).

Old tests gate (design decision 4): the `sandbox-ref-21` `tests/test_wrapper.py`
(91 cases) ran with its saved fake engine against the new entry script and core,
with only its harness adapted (the fake answers the core's `build-inputs-hash`
label and its one-line socket query; synthetic installations copy the core and
the agent part). 43 cases failed, each classified below. No lost behavior: one
candidate (`test_missing_successful_cid_reports_unresolved`) was classified as
a visible change by the user (2026-11-18). A diagnostic rerun with the new
variable names (`PI_CONTAINER_READONLY_STATE`, `PI_CONTAINER_ENV_VARS`) and the
new YOLO notice passed `test_physical_state_both_directories_and_readonly`,
`test_exact_delegation_and_connection_forwarding` and `test_yolo_has_no_effect`;
an invalid CID record is refused and the created container removed.

| Old case | Outcome | Maps to |
| --- | --- | --- |
| `test_all_names_decimal_bounds_and_listing_error` | visible change | wording ("cannot list Podman containers") |
| `test_application_status_and_cleanup_failure` | visible change | wording; status preserved (U9 cleanup report "cleanup rm failed or timed out") |
| `test_budget_inspection` | visible change | wording ("agent not started"); start still refused |
| `test_budget_validation` | visible change | `--cap-drop=all` spelling; the budget checks passed |
| `test_build_cannot_consume_session_input` | visible change | U3/U16: `--container-build --container-shell` is the build-only operation; the build still gets no session input |
| `test_build_only_refresh` | visible change | U8: the build-only operation checks and pulls the exact bases; wording and status of a failed build |
| `test_common_names_and_deprecated_aliases` | visible change | U2: aliases removed without notice |
| `test_creation_and_collision_query_failures` (exists=125) | visible change | phase 6: collisions confirmed by ownership label, not `container exists`; create diagnostics kept |
| `test_dedicated_home_layout` | visible change | U7 512 MiB home; U11 environment order |
| `test_device_and_secret_mounts_in_every_unrestricted_mode` | visible change | U7 tmpfs sizes and option order |
| `test_exact_delegation_and_connection_forwarding` | visible change | U6 `PI_CONTAINER_ENV_VARS`; passed with the new name |
| `test_gitconfig_deprecated_alias` | visible change | U2: `PI_MOUNT_GITCONFIG` removed |
| `test_gitconfig_opt_in_without_regular_file` | visible change | design decision 2: no migration notice; the refusals passed |
| `test_gitconfig_requires_exact_opt_in` | visible change | design decision 2: no migration notice |
| `test_hash_inspection_build_inputs_and_failures` | visible change | U8 core hash; wording of the stale-image message |
| `test_help_documents_modes_migration_and_provider_limits` | visible change | U1: no migration text; hosts printed from the policy |
| `test_help_missing_version_and_runtime` | visible change | U2 `--wrapper-help`; the copied entry script needs the core; help without `.version` is a hook case in the reduced tests |
| `test_help_without_engine_or_state` | visible change | help text from the core (U2: no deprecated names) |
| `test_image_and_build_status_matrix` | visible change | a failed image inspection exits 1 with a diagnostic instead of the engine status (user, 2026-11-17, Codex) |
| `test_interrupted_creation_invalid_identity_and_control_failures` | visible change | wording of the core's cleanup reports (validated CID record, U9) |
| `test_interrupted_creation_is_recovered_by_label` | visible change | wording of the core's cleanup reports |
| `test_isolated_state_directory` | visible change | U6 `PI_CONTAINER_READONLY_STATE`; the privacy refusal names the directory |
| `test_maintenance_gates_every_build` | visible change | wording of the stale-image message |
| `test_missing_mode_and_removed_network_stop_before_engine` | visible change | U1 provider default and its setup message; U2 `PI_NETWORK` |
| `test_missing_successful_cid_reports_unresolved` | visible change (user, 2026-11-18) | a successful create with a valid stdout ID and an empty CID record starts the session; the record is a cross-check when present |
| `test_mode_and_delegation_rejections_precede_engine` | visible change | phase 1-2 union: setup guidance before mode-specific settings |
| `test_modes_image_override_and_native_help` | visible change | U14: shell receives its arguments |
| `test_non_enforcing_modes_controlled_fixture` | visible change | wording ("use native Linux storage if permissions are not enforced") |
| `test_offline_order_arguments_and_forwarding` | visible change | the qualification check follows the name listing, before create |
| `test_permanently_stalled_creation_signal_matrix` | visible change | U9 immediate shutdown |
| `test_physical_state_both_directories_and_readonly` | visible change | U6 `PI_CONTAINER_READONLY_STATE`; passed with the new name |
| `test_prefix_fallback_identity_records_and_attempt_environment` | visible change | low findings: fallback name `AGENT_NAME`; an invalid CID record is refused and the created container removed |
| `test_provider_order_and_profile_credentials` | visible change | U7 tmpfs sizes |
| `test_restricted_credentials_match_the_agent_profile` | visible change | source inspection of the old launcher; `AGENT_CREDENTIALS` (U10) |
| `test_retained_editors_gitconfig_and_secrets` | visible change | U15 `EDITOR`/`VISUAL` nano; U10 |
| `test_sensitive_workspaces` | visible change | U2 `PI_ALLOW_UNSAFE_PWD`; wording |
| `test_setup_entry_point_is_dedicated_and_help_takes_precedence` | visible change | help text from the core |
| `test_socket_fallbacks_and_symlink` (default path) | visible change | fixture limit: the core checks the default socket before resolving it; shared case covers `/run/user/<uid>/podman/podman.sock` |
| `test_stubborn_application_and_stalled_cleanup_are_bounded` | visible change | U9 rewrite; wording |
| `test_unreapable_client_reports_without_waiting` | visible change | source inspection of the old helper (U9) |
| `test_unrestricted_keeps_forwarding` | visible change | U10: unrestricted sessions forward no key unless listed |
| `test_workspace_parent_identity_tmpfs_and_controls` | visible change | `--cap-drop=all` spelling; U7 |
| `test_yolo_has_no_effect` | Pi-only behavior | notice from `agent_approval_bypass` with new wording; passed with it; kept in the reduced tests |

The other "to verify at adoption" cases passed against the core. The hook cases
are rewritten in the reduced `tests/test_wrapper.py` (13 tests).

Environment: WSL2 6.6.87.2, Podman server 4.9.3; image rebuilt through the
build-only path: `localhost/pi-container:latest` `21762a3dcf25`, Pi 0.80.8,
`build-inputs-hash` `7797baa9d001aece6d7f01bb8cac91425d699f326b548fbb275e23d8b210916c`;
guard toolchain tagged from the setup image of this host.

| Check | Result |
| --- | --- |
| `--container-build` alone (real engine, maintenance) | Passed: built, labeled, no session container |
| `python3 -m unittest tests.test_alignment tests.test_agent_profile tests.test_launcher` (disposable container) | Passed: 145 tests, 1 skipped |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 453 tests, 73 skipped |
| `bash tests/run-runtime.sh --wrapper` | Passed: 120 tests (`test_launcher.py`, `test_wrapper.py`) |
| `bash tests/run-runtime.sh --shared` | Passed: 288 tests, 29 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 67 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 4 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 29 tests |
| `bash tests/run-runtime.sh --network` | Passed: 22 tests |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 18 tests |
| `./test.sh` (image built through `--container-build`) | Passed: 18 tests |
| `git diff --check`, `bash -n` on the entry script and the agent part | Passed |
| ShellCheck (warning) on `pi-container.sh`, `agent/launcher.sh`, `test.sh`, `test-wrapper.sh`, `tests/run-runtime.sh` | Passed. Standalone, `launcher/core.sh` and the launcher fixtures report warnings (unknown shell, variables assigned by `capture_response`); this is the same in every wrapper and is reported to the reference |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host, then a Pi session in provider mode | Passed (operator, 2026-11-18) |

The installed and qualified code changes (entry script, core, agent part,
profile): installations rerun `--container-setup`.

## Pi 1.5.2 and OpenSpec 2.0.0 image pins (2026-11-18)

`pin-pi-1-5-2` selects the newest stable releases at least 72 hours old at the
2026-11-18 freeze. Pi 1.5.2 was released on November 10 and OpenSpec 2.0.0 on
November 11. The base image is
`node:22-bookworm-slim@sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da`.

| Image | Image ID | Reported Pi | Reported OpenSpec |
| --- | --- | --- | --- |
| Baseline | `21762a3dcf255a82042d7d33935d79a7f2c17ad970750ba5bd89e6ff2a537ede` | 0.80.8 | 1.16.0 |
| Updated | `f2097164a9e3a3cdc2d14be40bceec76f67b3251be597e954cb1dc40bd8ef89c` | 1.5.2 | 2.0.0 |

The maintenance build used HTTPS Debian sources and recorded build-inputs hash
`c6fd471da71276109eac82f7fdd3e4867c0a0be16fa975d74c78603a68b664c0`.
The updated image reports Node 22.23.4 and Python 3.11.2. Validation used
WSL2 6.6.87.2 x86_64, Podman client 4.3.1, rootless server 4.9.3 and Netavark.

### Provider inventory and startup controls

The offline inventory scanned literal URLs in the installed JavaScript and
JSON of `pi-coding-agent` and `pi-ai` for both versions, plus `pi-mcp` and
`pi-codemode` for 1.5.2. The four provider hosts remain in the installed
provider code or catalog. The logging proxy received one CONNECT to each
profile's host in a separate dummy-key `pi -p` run per profile. These containers
had `--network=none` and the proxy returned HTTP 403 to every request.

| Profile | Model | Key supplied | Destination in both versions and both control settings |
| --- | --- | --- | --- |
| `anthropic-api` | `claude-sonnet-4-6` | `ANTHROPIC_API_KEY` | `api.anthropic.com:443` |
| `openai-api` | `gpt-4o` | `OPENAI_API_KEY` | `api.openai.com:443` |
| `gemini-api` | `gemini-2.5-flash` | `GEMINI_API_KEY` | `generativelanguage.googleapis.com:443` |
| `openrouter-api` | `anthropic/claude-sonnet-4.6` | `OPENROUTER_API_KEY` | `openrouter.ai:443` |

| Probe | Additional CONNECT attempts on 0.80.8 | Additional CONNECT attempts on 1.5.2 |
| --- | --- | --- |
| Print mode, all controls unset | `pi.dev:443` once per provider | None |
| Print mode, version check and telemetry flags only (Anthropic) | `pi.dev:443` once | None |
| Print mode, all restricted controls | None | None |
| Interactive startup, all controls unset | `api.github.com:443` (1), `pi.dev:443` (2) | `github.com:443` (3), `pi.dev:443` (2) |
| Interactive startup, `PI_SKIP_VERSION_CHECK=1` | `api.github.com:443` (1), `pi.dev:443` (1) | `github.com:443` (3), `pi.dev:443` (1) |
| Interactive startup, `PI_TELEMETRY=0` | `api.github.com:443` (1), `pi.dev:443` (1) | `github.com:443` (3), `pi.dev:443` (1) |
| Interactive startup, all restricted controls | None | None |

Each startup run used new settings with update checks and install telemetry
enabled. The protected combination `PI_OFFLINE=1`,
`PI_SKIP_VERSION_CHECK=1`, `PI_TELEMETRY=0` suppressed the startup traffic and
still permitted model requests to reach the logging proxy. The four required
destinations match policy revision `pi-2026-11-10-v1`.

#### Additional hostname literals in 1.5.2

- `a.co`, `accounts.google.com`, `ae.api.openai.com`,
  `aiplatform.googleapis.com`, `api.meta.ai`, `api.typesafe.ai`,
  `auth.kimi.com`, `auth.meta.com`, `aws.amazon.com`,
  `cloudresourcemanager.googleapis.com`, `codeload.github.com`.
- `developers.openai.com`, `docs.anthropic.com`, `docs.cloud.google.com`,
  `docs.expo.dev`, `dummy.com`, `eu.api.openai.com`, `example.com`,
  `gist.githubusercontent.com`, `help.openai.com`, `huggingface.co`,
  `inference.baseten.co`.
- `json-schema.invalid`, `learn.microsoft.com`, `mcp.sentry.dev`,
  `mtls.api.openai.com`, `oauth2.googleapis.com`, `react-native.canny.io`,
  `redacted.invalid`, `signin-fips.amazonaws-us-gov.com`, `sts.amazonaws.com`.
- `token-plan.ap-southeast-1.maas.aliyuncs.com`,
  `token-plan.cn-beijing.maas.aliyuncs.com`, `us.api.openai.com`,
  `us.openrouter.ai`, `vercel.com`, `workers-binding.ai`,
  `www.googleapis.com`, `www.gstatic.com`.

Only 0.80.8 contained literals for `api.github.com`, `gist.github.com`,
`mistral.ai` and `raw.githubusercontent.com`. The interactive startup
comparison measures which GitHub host the CLI attempted. The provider runs
above exercised the four default API routes.

### Guard, MCP and state

The packaged codemode worker ran a QuickJS script and called a synthetic
tool under guard `abi3-seccomp-mux-v1`. A user-level `mcp.json` pointed at
`mcp.example.invalid`. The proxy logged `policy-denied` and `pi mcp list`
reported `failed` with exit 1. Pi's MCP OAuth callback server bound and
accepted a synthetic callback on the session's private loopback.

The 0.80.8 SDK serialized a session in isolated state with settings, a user
skill and a separate project skill. Pi 1.5.2 read the copy and continued the
session against the synthetic API. The session header stayed at format 3 and
the settings matched byte for byte. The model request contained the old reply
and the user skill. The default print run skipped the project skill and
`--approve` loaded it for a single invocation.

The ordinary TUI executed a synthetic Bash tool call without a tool-approval
prompt. The interactive `/trust` command saved the canonical project path
in the persistent `~/.pi/agent/trust.json`. A subsequent print run loaded the
project skill using the saved decision. The TUI also reported that `fd` was
absent and skipped its download under `PI_OFFLINE=1`.

### Offline OpenSpec round trip

OpenSpec 2.0.0 read the 1.16.0 settings in a qualified offline shell. It
initialized a temporary project with `--tools none`, created a change with
`skip_specs: true`, validated it strictly, and listed it. The names and
checksums of the legacy configuration files matched before and after.

### Generated OpenSpec skills

`openspec update` ran on the checkout from the qualified offline shell in the
updated image. The dry run identified the six tracked skill files and a global
configuration file in the disposable home. The update regenerated all six
`.agents/skills/openspec-*/SKILL.md` files with `generatedBy: "2.0.0"`.

### Acceptance checks

Runtime acceptance ran on November 18–19, 2026 UTC. Both versions passed
all 13 checks in `./test-wrapper.sh` and seven image-pin tests. Unit discovery
on the updated image ran 453 cases with 73 skips and
passed the reference-copy comparison against the sibling `sandbox-ref-25`
checkout.

| Check | Result |
| --- | --- |
| `./test.sh` | Built a disposable image through the wrapper and passed all 18 default runtime tests. |
| `bash tests/run-runtime.sh --wrapper` | 119 passed in the full run. The synthetic lifetime-boundary case passed on a targeted rerun. |
| `bash tests/run-runtime.sh --shared` | Ran 288 cases with 29 skips. All other cases passed. |
| `bash tests/run-runtime.sh --setup` | Passed all 67 tests. |
| `bash tests/run-runtime.sh --setup-runtime` | Passed all four tests. |
| `bash tests/run-runtime.sh --qualification` | Passed all 29 tests. |
| `bash tests/run-runtime.sh --network` | Passed all 22 tests, including the TUI, the native Bash tool through a synthetic API and TLS destination binding. |
| `bash tests/run-runtime.sh --guard` | Ran 20 cases with the opt-in idle check skipped. All other cases passed. |
| `bash tests/run-runtime.sh --guard-idle` | Passed. The guarded provider channel resumed after 305 seconds of inactivity. |
| `bash tests/run-runtime.sh --network-feasibility` | Passed on rerun. The topology harness reproduced its expected unguarded Unix socket control. |
| `bash tests/run-runtime.sh --network-policy` | Passed all 15 tests. |
| `bash tests/run-runtime.sh --mux` | Passed all 26 tests. |

In the full wrapper run, one iteration of the shared lifetime test printed
the one-second expiry notice with the expected exit status 3. The same case
passed in unit discovery, the targeted `--wrapper` rerun, and `--shared`.

The first topology run stopped before a probe started. The OCI runtime
reported a missing UID 0 mapping for one of the concurrently created
containers. The same test passed on an isolated rerun.

The guard tests used the prepared toolchain image
`a33a4e7a708555af127d04f788dc341decf4402077064deb64bb345720365654`.

`bash ../sandbox-container/tools/shellcheck.sh .` produced the same 71 findings
before and after. The shared core accounted for 14 and the two launcher
fixtures for 32 and 25. `git diff --check` and strict change validation passed.
The local OpenSpec 1.16.0 and the image's OpenSpec 2.0.0 both validated the change.

## Adoption of `sandbox-ref-28`: 2026-11-23

Change `adopt-sandbox-ref-28`, from `sandbox-ref-25` directly. It takes in
`sandbox-ref-26`, `sandbox-ref-27` and `sandbox-ref-28`:

- the process rlimit fallback and systemd-only cgroup delegation;
- the shared launcher files passing ShellCheck;
- Windows support on a Podman machine;
- the Windows setup guidance for agent wrappers.

Copied from `sandbox-container` tag `sandbox-ref-28` (commit `ba1ef14`):

- updated: `launcher/core.sh`, `network/README.md`, `network/agent_budgets.py`,
  `network/control.py`, `network/guard.c`, `network/proxy_hardening.py`,
  `network/qualification_probe.py`, `network/qualification_records.py`,
  `network/session.py`, `setup/common.py`, `setup/launch.py`, `setup/setup.py`,
  `setup/smoke.py`, `tests/fake_podman.py`, both fixture `launcher.sh`,
  `tests/test_alignment.py`, `tests/test_guard.py`, `tests/test_launcher.py`,
  `tests/test_qualification.py`, `tests/test_session.py` and
  `tests/test_setup.py`;
- added: the five `launcher/windows/` files, `tests/test_windows_bootstrap.py`,
  `tests/test_windows_enter.py` and `tests/windows/shim_tests.ps1`.

The `tests/test_reference_copy.py` manifest moved to the tag, and
`CONTRIBUTING.md` names it. Pi was the last wrapper on `sandbox-ref-25`, so
no parity row needed restoring: every other row already matched
`sandbox-container`.

By hand, as `docs/propagation.md` says:

- `pi-container.ps1` is a byte-for-byte copy of `sandbox-container.ps1`;
- `.gitattributes` was copied. The LF rewrite changed nothing: every tracked
  file was already LF in the index and the working tree;
- `agent/launcher.sh` already had the ShellCheck header of the reference agent
  part, so it did not change.

Pi's own tests changed where the shared behavior did, as in the other
wrappers:

- `tests/test_setup_wrapper.py` is the shared adapted file, byte for byte: the
  files were identical before. It adds a failing `systemctl`, the budget plan
  with the rlimit fallback and `cgroupfs`, and the case for setup without a
  launch service;
- `tests/test_runtime.py`: `engine_budgets()` reads the delegated controllers
  and the process mechanism with the rule of `network/agent_budgets.py`.
  `test_effective_hardening_and_budgets` follows them, reads a missing
  controller file as unlimited and checks the process rlimit and the launch
  notices. `test_process_limit_enforced` uses a budget of 128 with 200
  children, and is skipped when the engine enforces no process budget.

The README, `docs/setup.md`, `AGENTS.md`, `SECURITY.md` and `CHANGELOG.md`
cover:

- the Windows entry for Pi, with the four API key methods through
  `$env:<KEY>`;
- `PI_NPM_CACHE_SIZE`, which reaches a session from Windows only through
  `PI_CONTAINER_ENV_VARS`, and `PI_CONTAINER_GITCONFIG`;
- the installer;
- host CA trust on Windows;
- the Windows limits, including Bitdefender, and the Windows sensitive
  folders;
- the `cgroupfs` budgets, the rlimit fallback and the guard as init;
- the setup changes.

The change's OpenSpec files, the README, `docs/setup.md`, `AGENTS.md`,
`SECURITY.md`, `CHANGELOG.md` and this file pass markdownlint
(`markdownlint-cli2` v0.18.1, MD013 and MD033 off), as this repository
requires: the delta specs, `design.md` and `docs/setup.md` gained the missing
blank lines around headings, lists and code fences.

**This runner.** WSL2 `6.18.58.1-microsoft-standard-WSL2`, Podman server
4.9.3, the `systemd` cgroup manager and controllers `[cpu memory pids]`.

- The engine had no `localhost/pi-container:latest`. Its
  `localhost/pi-container:setup-b4718cbdce044a7b9d2d6ea52f01ce06`
  (`9ed2a78259d9`) predates the Pi 1.5.2 pin (`build-inputs-hash`
  `7797baa9...`, Pi 0.80.8). The adoption changes no build input.
- `localhost/pi-container:latest` `70c03c7e3703` was rebuilt with
  `--container-build`, `build-inputs-hash` `c6fd471d...`, Pi 1.5.2 and
  OpenSpec 2.0.0. The runner's network intercepts TLS, so the build used host
  CA trust with the session's CA bundle as the build secret.
- For the guard toolchain,
  `localhost/pi-guard-toolchain:setup-b4718cbdce044a7b9d2d6ea52f01ce06`
  (`101d7cadcd1c`) was also tagged `localhost/pi-guard-toolchain:development`,
  the name that `--guard`, `--qualification` and `--network` use.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_reference_copy tests.test_alignment` (host Python, siblings present) | Passed: 26 tests, no skips |
| `bash tools/shellcheck.sh ../pi-container`, `bash tools/powershell.sh ../pi-container` (from `sandbox-container`) | Passed: no finding, 62 shim cases |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 508 tests, 81 skipped |
| `bash tests/run-runtime.sh --wrapper` | Passed: 124 tests, 1 skipped (no drive root under `/mnt`). A first run, while the operator's first Windows setup and a file transfer also loaded the computer, took 1540 s and failed the timing-sensitive shared tests `test_lifetime_notice_preserves_status` (seven boundary attempts), `test_int_and_hup_forwarding` and `test_term_forwarding`; the rerun on its own passed |
| `bash tests/run-runtime.sh --shared` | Passed: 303 tests, 35 skipped. A first run failed the shared signal test `test_int_and_hup_forwarding`, which passed in `--wrapper`; the rerun on its own passed |
| `bash tests/run-runtime.sh --setup` | Passed: 88 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 4 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 31 tests |
| `bash tests/run-runtime.sh --guard` | Passed: 25 tests, 1 skipped (`--guard-idle`) |
| `bash tests/run-runtime.sh --network` | Passed: 22 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 18 tests, including the budget checks above |
| `git diff --check` | Passed |

**Windows** (operator, 2026-11-23). Windows WSL 3.0.5.0, kernel 6.18.58.1-1,
Landlock ABI 7. The Podman Desktop machine `podman-machine-default` uses the
`cgroupfs` manager, with Ubuntu running. The checkouts were snapshots of this
branch and of `sandbox-container` in `C:\Work`.

| Step | Result |
| --- | --- |
| Setup from `pi-container.ps1`: provider networking with the `openrouter` method, shared state, host CA trust with `/etc/ssl/certs/ca-certificates.crt`, permission bypass on | The plan printed `enforced agent budgets: none`, the `cgroupfs` notices and the process rlimit for the agent (512) and the proxy (128). Images built in the machine, `Sandbox qualification: locally-qualified`, `Sandbox: ready`. Setup said `Set $env:OPENROUTER_API_KEY = '...' in PowerShell before pi-container.ps1`, with no distribution path. A first attempt failed; see the notes |
| A Pi session with `$env:OPENROUTER_API_KEY` | Provider session with `openrouter-api`, Pi 1.5.2, model Flint (free) through OpenRouter. Pi wrote `hello.txt` in the project with its tools. `$LASTEXITCODE` was 0 after `/quit` and after two quick Ctrl+C presses (two sessions), as on Linux; once it was 130, see the notes. `podman ps -a` then listed no container of the sessions (operator) |
| `$env:PI_NPM_CACHE_SIZE = '1g'`, then `--container-shell -c 'df -h /pi-home/.npm'` | The tmpfs was 256M; with `$env:PI_CONTAINER_ENV_VARS = 'PI_NPM_CACHE_SIZE'` it was 1.0G |
| `windows-validate.ps1 -Checkout C:\Work\pi-container -Install -StopMachine`, Windows PowerShell 5.1 | 55 passed, 0 failed, 1 skipped (restricted mode without a prepared installation, because setup saved provider). Installer, user `PATH`, uninstall, stopped machine, a distribution started by WSL alone, the restart with Podman, the Windows folders, "Offline qualification", "Offline session", "Redirected input" and "One engine for sessions and the machine" passed |
| The same without `-Install -StopMachine`, PowerShell 7.7.0 | 43 passed, 0 failed, 3 skipped |

Notes:

- **The first setup attempt failed under load.** The computer also ran the
  runner's `--wrapper` suite and an operator file transfer. After the image
  builds, the qualification's security probe timed out (30 s), so setup
  stopped with `run --container-qualify or rerun --container-setup`. Its
  cleanup of the candidate tags then timed out on `podman image exists`
  (20 s) and ended in a `subprocess.TimeoutExpired` traceback, which left the
  candidate tags `setup-f9a1801e...` in the machine; they were removed before
  the rerun. A timed-out probe can also leave its container in `Created`
  state. The rerun, with the runner idle, passed. Both defects are in shared
  setup and qualification code, so `sandbox-container` fixes them in a
  dedicated change; the next tag brings the fix.
- **One session ended with 130.** Pi had written the file, then two Ctrl+C
  presses ended the session with 130, the status the launcher selects for an
  INT signal. Two later sessions ended with 0 after two quick Ctrl+C presses.
  The cause of the single 130 is not established.
- **`fd not found. Offline mode enabled`.** Pi prints it at startup because
  restricted sessions set `PI_OFFLINE=1`, as on Linux.
- **The `transport-closed` diagnostic.** At session end, the
  `recent protected egress diagnostics` line with `transport-closed` is the
  behavior already recorded on Linux.
- **The machine keeps the method of the last setup** (`openrouter`).

The installed launcher core, setup and guard change, so installations rerun
`--container-setup`.

## Adoption of `sandbox-ref-36`: 2026-11-27

Change `adopt-sandbox-ref-36`, from `sandbox-ref-28` (`ba1ef14`) directly to
`sandbox-ref-36` (`ce2c9d2`). It takes in `sandbox-ref-29` through
`sandbox-ref-36` and explicitly excludes `add-read-only-dependency-mirror`
(whose code landed on `sandbox-container/main` after `sandbox-ref-36`):

- host Podman delegation is removed in every mode (`PI_CONTAINER_PODMAN=1`
  stops startup before engine queries with migration guidance) and replaced by
  a private, session-owned rootless Podman engine
  (`localhost/pi-container-engine:latest`) whenever the enabled toolchain
  library holds image toolchains;
- toolchains are provisioned from the shipped release catalog
  (`setup/toolchain-catalog/`) and host-side HTTPS archive downloads without
  maintenance consent, with read-only `.images` storage, idle-engine checks on
  image removal, Windows drive-path translation, and automatic re-verification
  during `--container-setup`;
- the process rlimit fallback is set inside each container by its first process
  (never `--ulimit nproc`), verified per container across agent, proxy and
  engine containers;
- nested systemd containers and explicit nested limits on eligible engines, and
  `io.containers.capabilities` (`SETUID,SETGID,SYS_CHROOT,CHOWN`) declared on
  the engine image;
- guarded terminal availability probing (`tests/guard_terminal_probe.py`) and
  runtime-test portability updates.

Copied from `sandbox-container` tag `sandbox-ref-36` (commit `ce2c9d2`):

- updated (29): `launcher/core.sh`, `launcher/windows/bootstrap.sh`,
  `launcher/windows/core.ps1`, `network/README.md`, `network/agent_budgets.py`,
  `network/agent_profile.py`, `network/proxy_hardening.py`,
  `network/qualification_probe.py`, `network/qualification_records.py`,
  `network/qualify.py`, `network/session.py`, `setup/common.py`,
  `setup/launch.py`, `setup/setup.py`, `setup/smoke.py`, `setup/toolchains.py`,
  `tests/fake_podman.py`, `tests/guard_runtime_fixture.py`,
  `tests/network_fixture.py`, `tests/test_alignment.py`, `tests/test_guard.py`,
  `tests/test_launcher.py`, `tests/test_network_feasibility.py`,
  `tests/test_qualification.py`, `tests/test_session.py`, `tests/test_setup.py`,
  `tests/test_toolchains.py`, `tests/test_windows_bootstrap.py`,
  `tests/windows/shim_tests.ps1`;
- added (17): the eight `launcher/engine/` files, `setup/engine.py`, the six
  `setup/toolchain-catalog/` files, `tests/guard_terminal_probe.py` and
  `tests/test_engine.py`;
- removed: none.

The `tests/test_reference_copy.py` manifest moved to `sandbox-ref-36`
(`ce2c9d28873838a4ac541da34edaf7d8b5264be4`, 92 entries). `pi-container.ps1`,
`.gitattributes`, `Containerfile` (Pi `1.5.2` from `.version`, OpenSpec
`2.0.0`), `.containerignore`, `agent/profile.json`, `agent/launcher.sh` and
`agent/policies/default.json` are unchanged.

Pi-specific updates:

- `tests/run-runtime.sh` and `test.sh`: removed `PI_CONTAINER_PODMAN_SOCKET`,
  selecting the Unix socket from `CONTAINER_HOST` or the runtime directory and
  stripping an optional `unix://` prefix from `Host.RemoteSocket.Path`; aligned
  `--shared` with `tests/test_alignment.py` by adding `test_engine`,
  `test_toolchains`, `test_windows_bootstrap`, `test_windows_enter` and
  `test_image_pins`; forwarded optional `PI_CONTAINER_ENGINE_IMAGE`,
  `SANDBOX_TEST_ENGINE_SAMPLE` and `SANDBOX_TEST_SYSTEMD_SAMPLE`; replaced the
  stale delegated-children comment in `test.sh`;
- `tests/test_wrapper.py`: removed the synthetic
  `PI_CONTAINER_PODMAN_SOCKET` fixture, stale `PI_CONTAINER_PODMAN` entry, and
  duplicate `qualification-input` stub (now provided by `synthetic_install`),
  keeping Pi's help, `PI_CONTAINER_YOLO` notice-only rules,
  `PI_CONTAINER_GITCONFIG`, `PI_NPM_CACHE_SIZE`, `.version` (`PI_VERSION`),
  four provider profiles, restricted `PI_OFFLINE=1` / `PI_SKIP_VERSION_CHECK=1`
  / `PI_TELEMETRY=0` controls, and qualification probe checks;
- `tests/test_setup_wrapper.py` and `tests/test_setup_runtime.py`: removed host
  Podman delegation prompts and summary assertions, isolated `XDG_RUNTIME_DIR`
  in synthetic setup tests, asserted schema 3 preferences (`schema_version == 3`,
  `engine_image`, absent `podman` / `delegation_socket`) and saved-delegation
  refusal, copied the CA fixture into native storage, routed prepared
  `localhost/pi-container-engine:latest` lookups without mutating operator
  images, and tracked disposable `setup-<release>` runtime, engine, toolchain
  and proxy tags while preserving Pi's `1.5.2` version,
  `test_wrapper_built_runtime_passes_the_staleness_check`, rollback, and
  `test_provider_gemini_transcript`;
- `tests/test_runtime.py`: removed
  `test_delegated_child_and_remapped_containerized_caller` and legacy
  `PI_CONTAINER_PODMAN=1` / `PI_CONTAINER_PODMAN_SOCKET` branches, replaced
  with `test_containerized_caller_and_leftover_delegation_refusal`, updated
  `test_identity_storage_hardening_and_ephemeral_lifetime` to check both
  `CONTAINER_HOST` and `DOCKER_HOST` unset, made
  `test_declared_runtime_limits_and_owned_id` respect delegated controllers and
  the rlimit fallback, added `test_process_rlimit_counts_per_container`, and
  ported `SessionEngineTests` (6 cases using
  `localhost/pi-container-engine:latest`: workspace binds with caller-owned
  files, read-only store, build/load, per-container rlimit, no-engine mode,
  concurrent isolation, cgroup delegation, and nested systemd containers) while
  keeping Pi's `1.5.2` / OpenSpec `2.0.0` / npm / worktree / `/pi-home` /
  gitconfig / toolchain checks;
- `tests/test_network_runtime.py`: installed `setup/engine.py`, `engine.INPUTS`,
  `setup/toolchain-catalog/` and the derived engine seccomp profile; replaced
  restricted-only delegation checks with exact `PI_CONTAINER_PODMAN=1` refusal
  across `offline`, `provider` and `unrestricted` modes plus ignored
  non-enabling values; added `test_offline_session_engine_has_no_external_path`,
  `test_image_recipe_check_runs_without_network`, controller-aware agent/proxy
  budget checks, `test_proxy_starts_beside_containers_holding_more_than_its_budget`,
  bounded cleanup for interrupted fixtures, and `guard_terminal_probe.py`
  gating for guarded terminal cases (keeping pipe cases independently runnable
  and preserving Pi's four provider TLS binding checks, credential controls,
  and `test_actual_pi_bash_tool_with_synthetic_chat_api`);
- `README.md`, `AGENTS.md`, `SECURITY.md`, `CONTRIBUTING.md`, `CHANGELOG.md`,
  `docs/setup.md`, `docs/network-contract.md` and
  `openspec/specs/toolchain-library/spec.md` (`## Purpose`): replaced host
  Podman delegation docs with the private session container engine, container
  tests workflow, shipped catalog, host-side HTTPS fetching, image recipes,
  Windows drive-path translation, schema 3 migration, and in-container process
  rlimit fallback.

### Working-session checks (2026-11-27)

Environment: guarded sandbox session (`CONTAINER_HOST=tcp://127.0.0.1:2375`,
rootless Linux `cgroupfs`, controllers `[cpu io memory pids]`, kernel
`6.6.87.2-microsoft-standard-WSL2`), checkout on DrvFS (`/mnt/d/`, mode `777`).
Synthetic suites requiring private executable `0700` storage ran in a
disposable offline `localhost/docgen:1.0.0` container with private executable
`tmpfs` (`SANDBOX_TEST_TMPDIR=/sandbox-test-tmp`). Real Pi images
(`localhost/pi-container:latest`, `localhost/pi-container-engine:latest`,
`localhost/pi-guard-toolchain:development`), `shellcheck`, `pwsh`,
`markdownlint-cli2` and a same-host Unix Podman service (`AF_UNIX` blocked with
`EPERM` by the session guard) are unavailable in this session.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_reference_copy tests.test_alignment -v` (host Python, git and sibling checkouts present) | Passed: 26 tests, 0 skips |
| `python3 -B -m unittest tests.test_wrapper -v` (disposable container, private executable `tmpfs`) | Passed: 13 tests |
| `python3 -B -m unittest tests.test_setup_wrapper -v` (disposable container, private executable `tmpfs`) | Passed: 9 tests |
| `python3 -B -m unittest tests.test_engine tests.test_toolchains tests.test_qualification tests.test_session tests.test_network_policy -v` (disposable container, private executable `tmpfs`) | Passed: 156 tests, 7 opt-in real-engine skips (`test_qualification`) |
| Full non-alignment unit run across all 22 remaining `tests/test_*.py` modules (disposable `localhost/docgen:1.0.0` container, private executable `tmpfs`) | Passed: 562 tests (475 passed, 87 opt-in skips: `test_runtime` 25, `test_network_runtime` 25, `test_guard` 24, `test_qualification` 7, `test_setup_runtime` 4, `test_network_feasibility` 1, `test_launcher` 1; 0 failures, 0 errors); combined with the 26 host `test_reference_copy` + `test_alignment` cases, all 24 test modules (588 tests) verified cleanly |
| `bash -n` on all 11 tracked `*.sh` files | Passed |
| `python3 -B -m py_compile` on updated Python test modules | Passed |
| `git diff --check` | Passed |
| `openspec validate adopt-sandbox-ref-36 --strict` | Passed (0 errors, 0 warnings) |
| Disposable OpenSpec archive/spec-merge preview (`openspec archive --yes` + `openspec validate --specs` in temp copy) | Passed: `container-podman-access` retired, `session-container-engine` created with 20 requirements (valid under `--strict`), launch-engine verification moved to `container-launcher`, Pi contracts preserved (`PI_NPM_CACHE_SIZE`, `PI_CONTAINER_GITCONFIG`, `PI_CONTAINER_YOLO`, four provider profiles), 13/13 specs passed (`+35, ~29, -5`) |
| `python3 -I ../sandbox-container/tools/propagate.py ../pi-container sandbox-ref-28 sandbox-ref-36 --checklist` | Generated 13-entry checklist (`runtime`/`toolchain` images, engine build, 9 runner modes, Windows manual step) |
| `bash tests/run-runtime.sh` (preflight in guarded session) | Failed closed at image preflight (exit 1, `localhost/pi-container:latest` absent in session engine); with `PI_CONTAINER_IMAGE=localhost/docgen:1.0.0`, failed closed at Unix-service preflight (exit 125, `socket: operation not permitted` under session guard) without mutating engine or host state |
| `shellcheck`, `pwsh`, `markdownlint-cli2` | Unavailable in session (not installed; no offline tool images in session engine) |
| Real-engine runner modes (`--shared`, `--setup`, `--setup-runtime`, `--qualification`, `--wrapper`, default, `--network-feasibility`, `--guard`, `--network`) | Unavailable in session (no `localhost/pi-container:latest`, `localhost/pi-container-engine:latest`, `localhost/pi-guard-toolchain:development`, or host Unix Podman service) |
| Authenticated provider checks (`anthropic-api`, `openai-api`, `gemini-api`, `openrouter-api`) | Not run in session (operator-only; prior `sandbox-ref-28` results remain in history) |
| Windows PowerShell 5.1 validation | Not run in session (Linux session; post-closure follow-up) |

### Follow-up after closure

- On WSL or the native Linux host, from `sandbox-container`:
  `bash tools/adoption-run.sh /mnt/d/Workspace/sandboxes/pi-container sandbox-ref-28 sandbox-ref-36`: pending
  (prepare `localhost/pi-container-engine:latest` and record runtime/engine
  image IDs, `io.containers.capabilities`, runner suites, and any host-specific
  skips).
- On a Windows host, rerun `--container-setup` from PowerShell and run from
  `sandbox-container`:
  `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>` on Windows
  PowerShell 5.1 (and PowerShell 7): pending (verify saved-delegation refusal,
  library-image session with private engine, `PI_NPM_CACHE_SIZE`, and
  interactive Pi).
- Static ShellCheck, Markdownlint and PSScriptAnalyzer/shim checks
  (`tools/shellcheck.sh` and `tools/powershell.sh` from `sandbox-container`):
  pending on host with tool images/binaries.
- Cross-repository parity table synchronization (`sandbox-container` and
  sibling wrappers): pending as a separate parity step after closure.

The installed launcher core, setup, guard and engine recipe change, and setup
builds `localhost/pi-container-engine:latest` and migrates schema 1/2
preferences to schema 3, so existing installations must rerun
`--container-setup`.

## Removal of the GitHub pipelines (`remove-github-pipelines`): 2026-11-28

Environment: claude-container session started from Windows (Podman machine,
WSL2 backend), checkout on DrvFS (`/mnt/d/`). The session engine
(`CONTAINER_HOST=tcp://127.0.0.1:2375`) holds only toolchain library images,
and the session has no network.

| Check | Result |
| --- | --- |
| `git ls-files .github .trivyignore`; `test -e .github` | Nothing tracked; `.github` absent |
| `git grep -n -i -e '\.github' -e dependabot -e trivy -e '\bCI\b' -- ':!openspec/changes'` | Matches only the new and historical `CHANGELOG.md` entries, earlier sections of this file (lines 76, 78 and 188, and the Pi endpoint tables from line 1021), and the README heading "Non-interactive use (piped input, CI/CD)" |
| `python3 -B -m unittest tests.test_reference_copy tests.test_alignment -v` (host Python, sibling checkouts present) | Passed: 26 tests, 0 skips |
| `git diff --check` | Passed |
| `openspec validate remove-github-pipelines --strict` | Passed (`skip_specs: true`, no spec deltas) |
| `markdownlint-cli2` on the edited Markdown and the change Markdown | Unavailable in session (not installed; no tool image in the session engine and no network to pull `docker.io/davidanson/markdownlint-cli2:latest`) |

### Follow-up after closure

- Markdownlint with the `AGENTS.md` container command on `README.md`,
  `SECURITY.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `AGENTS.md`, this file and
  the archived change: pending.
- After the push, GitHub starts no workflow run for the new commit: pending.
- Open Dependabot pull requests closed, and Dependabot alerts and security
  updates kept or turned off in the repository settings: pending (operator).

## Unified Pi provider profile (`unify-pi-provider-profile`): 2026-12-07

Replaced the four separate Pi provider profiles (`anthropic-api`, `openai-api`, `openrouter-api`, `opencode-zen`) with a single unified `pi` profile (`agent/policies/default.json` revision `pi-2026-12-07-v2`, `login_args: []`, `prompt_for_provider: false`, no fixed `credential_env`) covering all 38 built-in fixed-host HTTPS:443 Pi providers across 35 unique hosts (verified directly against `earendil-works/pi` `v1.5.2` and `main`: `packages/coding-agent/docs/providers.md`, `packages/ai/src/env-api-keys.ts`, `packages/ai/catalog/providers/*.ts`, `packages/ai/src/api/cloudflare.ts`, and `packages/ai/src/providers/radius-config.ts`). Added `HULL_QUARTZ_PROVIDER`, expanded `native.protected_env` (33 entries) and `native.forwarded_env` (37 entries), and published `docs/providers.md`. Zero shared `hull-core` files or `.version` (`1.5.2`) were modified.

| Check | Result |
| --- | --- |
| `python3 -B -c "import network.agent_profile as ap; ..."` & `network.policy.load(...)` | Passed (`auth=['pi']`, 35 hosts, `login_args=[]`, `protected_env=33`, `forwarded_env=37`, policy valid) |
| `python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_network_policy` | Passed: 68 tests (66 passed, 2 skipped for native protected ancestors, 0 failures) |
| `podman run --rm --network=none ... 21dfb2320b56 ... unittest tests.test_wrapper tests.test_setup_wrapper` (Rocky Linux 9, uid 1000 `tester`, private `0700` `HULL_TEST_TMPDIR`) | Passed: 31 tests (31 passed, 0 failures, 0 errors); 0 leftover containers |
| `python3 -m py_compile tests/test_network_runtime.py tests/test_setup_runtime.py tests/test_wrapper.py tests/test_setup_wrapper.py` | Passed (4/4 files) |
| `bash -n hull-quartz.sh agent/launcher.sh` | Passed |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed (0 findings) |
| `python3 -I ../hull-core/tools/render_docs.py --target . --tag hull-ref-5 --check` | Passed |
| Host coverage check (`agent/policies/default.json` vs `docs/providers.md`) | Passed (all 35 hosts present) |
| `git diff --check` | Passed |
| `openspec validate unify-pi-provider-profile --strict` | Passed |
| Operator live smoke test (Pi + OpenCode Go + Kimi K3 under the unified `pi` profile) | Passed (`opencode.ai:443` routed and verified live by operator on 2026-12-07) |
| Live container runtime checks (`tests/test_network_runtime.py`, `tests/test_setup_runtime.py`), ShellCheck, PowerShell shim checks | Unavailable in sandbox (`localhost/hull-quartz:latest` and tool images not built in this engine) |

### Follow-up after closure

- Re-run `./hull-quartz.sh --hull-setup` on existing developer machines to migrate saved setups from the old per-provider profiles (`anthropic`, `openai`, `openrouter`, `opencode-zen`) to `pi`.
- Rebuild `localhost/hull-quartz:latest` and run live containerized runtime/network checks (`tests/run-runtime.sh --network --setup`) plus `tools/shellcheck.sh .` and `tools/powershell.sh .` on a host with full container-build access.


## 2026-12-07 — Update shared `node:22-bookworm-slim` base digest

- **Change:** `update-node-22-bookworm-slim-base` (workspace root OpenSpec change)
- **Base image:** updated `Containerfile` `FROM` from `docker.io/library/node:22-bookworm-slim@sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da` (Node.js 22.23.4) to `docker.io/library/node:22-bookworm-slim@sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb` (Node.js 22.23.5, multi-arch `linux/amd64` + `linux/arm64`, created `2026-11-24`). `.version` (`1.5.2`), `OPENSPEC_VERSION=2.3.0`, and all shared `hull-core` files remain unchanged.
- **Test fix:** updated `tests/test_image_pins.py` (`version range`, `remote installer`, and `test_workdir_needs_no_engine_creation`) to match the current `Containerfile` (`OPENSPEC_VERSION=2.3.0`, `build-ca` secret mount on `npm install`, and explicit `WORKDIR /workspace` created by `mkdir -p /workspace`).
- **Checks executed:** `python3 -B -m unittest tests.test_image_pins tests.test_alignment tests.test_reference_copy` — **35/35 OK** (0 skipped, 0 failures).
- **Host build & runtime verification:** Operator rebuilt all Hull images on the host with the new base digest; active container runtime verified `node --version` = `v22.23.5` and `openspec --version` = `2.3.0`.


## 2026-12-07 — Upgrade Pi Coding Agent to `1.8.0`

- **Change:** `upgrade-pi-1-8-0`
- **Version pinned:** `.version` updated from `1.5.2` to `1.8.0` (`@earendil-works/pi-coding-agent@1.8.0` verified on npm, `engines.node >=22.19.0`, compatible with `Node.js 22.23.5`).
- **Policy:** updated `agent/policies/default.json` to `revision: "pi-2026-12-07-v3"`, `sources` tag `v1.8.0`, and `tested.cli: "1.8.0 ..."`, keeping all 35 fixed HTTPS:443 destinations unchanged.
- **Tests & docs:** updated `tests/test_image_pins.py` and `tests/test_network_runtime.py` to read `.version` dynamically instead of hardcoding `'1.5.2'`; updated `docs/network-contract.md`, `docs/providers.md`, `docs/setup.md`, and `CHANGELOG.md`.
- **Checks executed:**
  - `python3 -B -m unittest tests.test_image_pins tests.test_network_policy tests.test_agent_profile tests.test_alignment tests.test_reference_copy` — **77 tests, 0 failures, 0 errors** (75 passed, 2 skipped for native protected ancestors).
  - `python3 -B -m py_compile tests/test_network_runtime.py`, `git grep "1\.5\.2" tests/` (0 matches), `../hull-core/tools/render_docs.py --target . --tag hull-ref-5 --check`, `git diff --check`, `openspec validate upgrade-pi-1-8-0 --strict` — **all PASS**.
- **Host build & live smoke test:** Operator rebuilt `localhost/hull-quartz:latest` on the host and confirmed a live Pi `1.8.0` smoke test passed.

## Adoption of `hull-ref-6`: 2026-12-08

Copied from `hull-core` tag `hull-ref-6` (commit `77241a2`): `launcher/core.sh`, `launcher/macos/entry.py`, `launcher/windows/core.ps1`, `setup/common.py`, `tests/sandbox_profile.py`, `tests/test_alignment.py`, `tests/test_launcher.py`, `tests/test_macos_launcher.py`, `tests/test_setup.py`, `tests/windows/shim_tests.ps1`, `.github/scripts/package_release.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `tests/test_release_packaging.py`.
Added `VERSION` (`1.0.0`), consolidated `CHANGELOG.md` (`[1.0.0]`), updated `LICENSE` copyright attribution, added `.github` to `CLOSED_DIRECTORIES` in `tests/test_reference_copy.py`, and synchronized `docs/network-contract.md` parity rows. The `tests/test_reference_copy.py` manifest moved to the tag.
Checklist map: `tools/test-areas.json sha256 98170a496ecc4c568f3e1e2a5c36f96191a4026201c12871f3e9c4d0c5cad569`.

| Check | Result |
| --- | --- |
| `HULL_TEST_TMPDIR=<private> PYTHONPATH=tests python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_image_pins tests.test_release_packaging` | Passed (64 ran, 1 skipped `test_protected_path_and_writable_overlap`) |
| `python3 -I ../hull-core/tools/legacy-names.py .` | Passed |
| Offline schema 3 recipe check (`python3 <workspace>/.release-ref13-logs/schema3-check.py`) | Passed: a schema 3 recipe with clean state is accepted, and a `.config/acli/cache` state path is refused naming the Rovo Dev owner; 17 family reserved paths loaded from the adopted `setup/family-paths.json`. |
| `git diff --check` | Passed |
| `bash ./hull-quartz.sh --hull-version` | Passed (`hull-quartz 1.0.0`) |
| `python3 -I -B .github/scripts/package_release.py --tag v1.0.0` + `sha256sum -c SHA256SUMS` | Passed |
| `bash tests/run-runtime.sh --setup-runtime`, `--qualification`, `--wrapper`, default, `--network` | Unavailable offline in session (no local runtime/toolchain images or network) |

Follow-up after closure:
- on WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-quartz hull-ref-5 hull-ref-6`: pending
- copy the Darwin dispatch from the reference Bash entry into the wrapper Bash entry, then verify setup and launch on Apple Silicon with rootless `libkrun` using the `docs/macos.md` checklist: pending
- on a Windows host, from `hull-core`: `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>`, on Windows PowerShell 5.1: pending
