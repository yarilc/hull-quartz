# Tasks

## 1. Adopt the tagged shared files

- [x] 1.1 From `hull-core`, dry-run `python3 -I tools/propagate.py ../hull-quartz hull-ref-12 hull-ref-13`, compare it with the reviewed plan, then apply it on `adopt-hull-ref-13`. Verify with `git diff --stat` and review every `review:` line for hand-written lists made stale by the added shared files.
- [x] 1.2 Refresh the stale lists: four hooks plus `agent/help.txt` in `AGENTS.md`, OpenSpec as a toolchain in the `Containerfile` description, the help location in `CONTRIBUTING.md` and `docs/network-contract.md`, and an Unreleased `CHANGELOG.md` entry.

## 2. Wrapper-owned migrations

- [x] 2.1 Copy the `printf` text of `agent_help` verbatim to `agent/help.txt` (LF, ASCII), delete the hook from `agent/launcher.sh`, and render the guides and help with `python3 -I ../hull-core/tools/render_docs.py --target . --tag hull-ref-13`. Verify with `--check`.
- [x] 2.2 Remove `ARG OPENSPEC_VERSION`, the OpenSpec npm install and the build-time `openspec --version` check from `Containerfile`; keep the digest-pinned base, Debian HTTPS bootstrap, package list, Pi npm install and its build-ca secret. Update `tests/test_image_pins.py` and `tests/test_runtime.py` to assert that `openspec` is absent. Verify with the image-pin and wrapper suites.

## 3. Verify in the working session

- [x] 3.1 Run the unit triad with a private workspace `HULL_TEST_TMPDIR`, the legacy-name and rendered-doc checks, `git diff --check`, `bash -n` on the entry scripts and `agent/launcher.sh`, and `openspec validate --specs --strict`.
- [x] 3.2 Run the credential-free Pi-profile and wrapper suites that exercise the migrated image and tests, recording each count. Record the five runner modes as unavailable with the exact session reason.
- [x] 3.3 Append the `Adoption of hull-ref-13 (2026-12-09)` entry to `docs/validation.md` with the map digest, one row per command, reference evidence for the shared checks and the pending follow-ups.

## 4. Synchronize and close

- [x] 4.1 Run `openspec validate adopt-hull-ref-13 --strict`, archive with `openspec archive adopt-hull-ref-13 --yes`, and record the archive directory in `docs/validation.md`.
- [x] 4.2 Commit on `adopt-hull-ref-13` and merge `--no-ff` into `main`, leaving a clean `main`. Do not push.

## Follow-up after closure

- on WSL or the native Linux host, from hull-core: bash tools/adoption-run.sh /Volumes/SSD1/Workspace/sandboxes/hull-quartz hull-ref-12 hull-ref-13
- copy the Darwin dispatch from the reference Bash entry into the wrapper Bash entry, then verify setup and launch on Apple Silicon with rootless libkrun using the docs/macos.md checklist
- on a Windows host, from hull-core: .\tools\windows-validate.ps1 -Checkout <the Windows checkout>, on Windows PowerShell 5.1
