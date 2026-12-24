# Tasks

Session scratch goes under `.scratch/fix-quartz-fd-warning/` in the workspace root, with one directory and one log per subagent or run. Independent checks run in parallel subagents on a cheaper, faster model, each with a prepared script, and every report is checked against its log. At most two containers run at once.

## 1. Provide `fd` in the runtime image

- [x] 1.1 Create the branch `fix-quartz-fd-warning` from `main` `085eef3`, and commit this change's planning artifacts on it. Verify that `openspec validate fix-quartz-fd-warning --strict` passes and that `git status` is clean.
- [x] 1.2 Update `Containerfile` to install Debian `fd-find` in the existing alphabetized apt step and create `/usr/local/bin/fd` as a non-forced symbolic link to `/usr/bin/fdfind`, preserving the verified-HTTPS bootstrap and cleanup commands. Verify with `git diff -- Containerfile` that the recipe adds no npm input, remote installer or runtime download path.
- [x] 1.3 Extend `tests/test_image_pins.py` so `TOOLSET` requires `fd-find`, the shipped recipe must contain the exact `fdfind`-to-`fd` link, and a missing-link mutation is rejected. Verify with `python3 -B -m unittest -v tests.test_image_pins`.
- [x] 1.4 Lint the changed image recipe with `podman run --rm -v "$PWD:$PWD:ro" -w "$PWD" docker.io/hadolint/hadolint:latest-alpine hadolint --config .hadolint.yaml Containerfile`. If the lint image is unavailable in the session, record the check and reason as unavailable instead of pulling through a restricted session.

## 2. Add and run runtime regressions

- [x] 2.1 Extend `test_home_layout_tools_and_isolated_state` in `tests/test_runtime.py` to resolve `fd`, run `fd --version`, and find a known workspace fixture with `fd`. Extend `test_pi_tui_starts_and_quits_under_the_guard` in `tests/test_network_runtime.py` to reject the missing-`fd` diagnostic in stderr and in the terminal output, after removing ANSI escape sequences, while keeping its existing assertions. Verify with `python3 -B -m py_compile tests/test_runtime.py tests/test_network_runtime.py`.
- [x] 2.2 If the session engine lacks the images the runner modes need, ask the user for an unrestricted session now (shared memory, working practices, "Runner modes in change sessions"). In that session, build `localhost/hull-quartz:latest` with `podman build`, passing `PI_VERSION` from `.version`, the launcher's `build-inputs-hash` label and the `build-ca` secret, because `--hull-build` and `./test.sh` refuse the session's TCP engine. Verify that the image's label equals the hash the launcher computes, and that the user's answer is in the scratch log.
- [x] 2.3 Run `bash tests/run-runtime.sh -k test_home_layout_tools_and_isolated_state`, then the rest of the default mode in the selections that fit two containers. Verify that the extended case passes and exercises `fd` as the mapped non-root user. Record `SessionEngineTests` as unavailable in the session (`newuidmap`), and any other unavailable selection with its reason.
- [x] 2.4 Run `bash tests/run-runtime.sh --network -k test_pi_tui_starts_and_quits_under_the_guard` and `-k test_cli_credentials_and_optional_controls_both_state_modes`. Verify that the offline TUI starts and quits in both state modes without the missing-`fd` diagnostic, and that the protected `PI_OFFLINE=1` check still passes. Record environment-caused unavailable cases rather than counting them as passes.
- [x] 2.5 Run `bash tests/run-runtime.sh --wrapper`, the mode that the reference's test map selects for a `Containerfile` change, or `./test-wrapper.sh` where the runner image is unavailable. Verify that `tests/test_wrapper.py` passes.
- [x] 2.6 Run the credential-free compatibility checks: `python3 -B -m unittest tests.test_image_pins tests.test_reference_copy tests.test_alignment tests.test_agent_profile` and `python3 -I ../hull-core/tools/legacy-names.py .`. Verify that both pass.

## 3. Document, validate and merge

- [x] 3.1 Add one sentence on `fd` to the "Pi session notes" of `agent/readme-notes.md`: the image provides `fd` from Debian `fd-find`, so Pi needs no download in restricted sessions. Render `README.md` with the `hull-ref-22` renderer, from a disposable `hull-ref-22` clone of `hull-core` under the scratch directory: `python3 -I tools/render_docs.py --target <quartz checkout> --tag hull-ref-22`. Add a `## [Unreleased]` `Fixed` entry to `CHANGELOG.md`, stating that the image supplies `fd`, so restricted Pi sessions no longer warn about it. Verify that:
  - the same renderer's `--check` passes;
  - `git diff` changes only the notes in `README.md` and leaves `docs/security.md` and the other rendered guides unchanged.
- [x] 3.2 Add a dated `fix-quartz-fd-warning` entry to `docs/validation.md`. It contains:
  - the actual recipe, build, runtime, offline-TUI, `--wrapper`, render and lint results;
  - every unavailable check, with its session reason;
  - the maintenance rebuild and requalification requirement;
  - the pending follow-up.

  Verify that the entry distinguishes passed, failed and unavailable evidence.
- [x] 3.3 Run `git diff --check` and `openspec validate fix-quartz-fd-warning --strict`. Run the repository's markdownlint container over `README.md`, `CHANGELOG.md`, `docs/validation.md`, `agent/readme-notes.md` and the change artifacts. If the lint image is unavailable in the session, record it as unavailable. Review the final diff. Verify that:
  - all available checks pass;
  - no shared file, product spec, `openspec/reference-exceptions.json` entry, network policy or pinned CLI file changed.
- [x] 3.4 Commit with the co-author trailer. Run `python3 -I .github/scripts/privacy.py check --ref refs/heads/fix-quartz-fd-warning`. Merge the branch into `main` with `--no-ff`, using `Merge fix-quartz-fd-warning`. In a `hull-core` commit, update the `hull-quartz` line of the shared memory's `status.md` and its `Updated:` lines. Verify that the privacy check passes for `main` too, and that `git status` is clean in both repositories.
- [x] 3.5 Check the contents of `.scratch/fix-quartz-fd-warning/`, then remove it. Verify that the directory no longer exists.

## Follow-up after closure

- The user pushes `hull-quartz` `main`. Then check hosted CI on the exact commit.
- Run the applicable WSL and macOS Podman Machine runtime and network modes during the next product release's host runs, including `SessionEngineTests` and the full `--network` mode. Refresh a managed Windows installation to confirm warning-free provider startup. Record the outcomes in the relevant validation record.

## Workflow follow-up

- Merge this change before `hull-quartz` adopts `hull-ref-23`, so that the adoption's edit of `tests/test_runtime.py` lands on top of it.
- After review and an explicit archive request, synchronize the delta into `openspec/specs/container-session/spec.md`, archive the change, and verify the archived result.
