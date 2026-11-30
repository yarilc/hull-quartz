# Tasks

Run the checks the working session supports and record their results in `docs/validation.md`. Record each check the session cannot run, or that fails for an environmental reason, as unavailable with its reason. These checks move to the follow-up after closure. Use private executable test storage (`SANDBOX_TEST_TMPDIR` on a private `0700` tmpfs, or a new directory on the workspace mount that is removed afterwards) and credential-free fixtures.

## 1. Adopt the shared reference

- [x] 1.1 Adopt the shared files and verify them:
  - Stash only `openspec/changes/adopt-sandbox-ref-38/`.
  - From `sandbox-container`, rerun `python3 -I tools/propagate.py ../pi-container sandbox-ref-37 sandbox-ref-38`, then rerun it with `--apply`.
  - Pop the stash on the branch `adopt-sandbox-ref-38` that the tool creates.
  - Verify 13 modified, 4 added and zero removed files.
  - Verify that the manifest pins `sandbox-ref-38` at `8f5495a6a12b4698e106ebdf0103dafed30811a4`, and that `d16ced2` and `8c37e21` are in the branch history.
  - Verify that `python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_image_pins -v` passes on host Python 3.11.2.
- [x] 1.2 Review every tag rewrite the tool made in `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `docs/setup.md` and `docs/network-contract.md`, and confirm each statement holds at `sandbox-ref-38`:
  - mux protocol 2 and guard revision `abi3-seccomp-mux-v2` are unchanged in the range;
  - the `docs/setup.md` refresh note still requires the prepared image refresh;
  - the shared-file lists in `AGENTS.md` and `CONTRIBUTING.md` still match the manifest;
  - only the reference line and the reference and Pi contract-adoption cells moved in the parity table, and the other wrappers' rows are untouched.

  Verify with `git diff -- README.md AGENTS.md CONTRIBUTING.md docs/setup.md docs/network-contract.md`.

## 2. Update operator guidance

- [x] 2.1 Update the "Dependency mirror profiles" section of `docs/setup.md`, in Pi's condensed style, with:
  - the optional Go `sumdb` origin, with its HTTPS and LAN `addresses` rules, and why `https://proxy.golang.org/` needs `https://sum.golang.org/`;
  - the local `200` answer for `/sumdb/sum.golang.org/supported`;
  - local `404` answers to strict-ancestor `@v/list` and `@latest` probes;
  - the reference's sample Go profile;
  - the four opt-in catalog profiles `maven-central`, `pypi`, `npm` and `crates-io`, named next to their client settings;
  - warnings only for uninstalled names in `.sandbox-mirrors.json`, with silent omission for names declared only by toolchain `registries`;
  - refreshing installed catalog toolchains with `--container-toolchain add <name>`.

  Verify that the sample profile parses as JSON and is accepted by the tagged `network/mirror_policy.py`, and that the profile names match `setup/mirror-catalog/`.
- [x] 2.2 Update the remaining Pi documents:
  - in `README.md`'s "Dependency mirror" section, list the new catalog profiles next to `rocky9` and `al2023`, and add a `sandbox-ref-38` upgrade note: rerun setup and approve the prepared image refresh, with the runtime image unchanged;
  - in `README.md`'s "Managing the library", state that the `go`, `maven3.9`, `python3.13`, `node24` and `rust` recipes declare their mirror profile names, and that `add` prints declared registries and notes;
  - in the "Dependency routes" section of `docs/network-contract.md`, name the Go checksum database origin with the other origins that must come from the protected profile;
  - in `CHANGELOG.md`, add an `[Unreleased]` entry for the adoption.

  Verify that the README upgrade note matches the unchanged runtime `build-inputs-hash` inputs and that no `SANDBOX_CONTAINER_` name or reference-only path enters the prose. Also run `git diff --check`, and the markdownlint spacing rules (blank lines around headings and lists) on the changed Markdown.

## 3. Verify and record the integration

- [x] 3.1 Run the session-supported checks and record exact counts:
  - **Host Python 3.11.2:**
    - `tests.test_dependency_mirror` in a private network namespace (`unshare -rn`, `lo` up), with the real `npm` case;
    - the mirror host command in a protected temporary release: `--container-mirror list` shows `rocky9`, `al2023`, `maven-central`, `pypi`, `npm` and `crates-io`; `add pypi` installs it with `default: false`; `remove pypi` restores its catalog-only listing;
    - `bash -n` on the tracked Bash scripts;
    - `git diff --check`;
    - `openspec validate adopt-sandbox-ref-38 --strict`.
  - **`localhost/docgen:1.0.0` (Python 3.12.3):** full unit discovery as UID 1000, with the HOME on a private `0700` tmpfs.
  - **Rocky Linux 9 `c7307cfbcff9` (Python 3.9.25):**
    - the host-side modules: `test_mirror_profiles`, `test_toolchains`, `test_setup`, `test_setup_wrapper`, `test_session`, `test_agent_profile`, `test_platform`, `test_qualification`, `test_windows_bootstrap`, `test_windows_enter`, `test_wrapper`, `test_engine`, `test_tls_client_hello` and `test_image_pins`;
    - `test_dependency_mirror` limited to `RequestTests`, `UpstreamTests`, `VerifiedUpstreamTests` and `CacheTests`.

  Confirm that the change causes no failure. Record these checks as unavailable, with their reasons:
  - the checklist runner modes `--shared`, `--setup`, `--setup-runtime` and `--qualification` (the `localhost/pi-container:latest` and `localhost/pi-guard-toolchain:development` images are absent);
  - the pinned ShellCheck and PSScriptAnalyzer (the analyzer images are absent).
- [x] 3.2 Project the spec sync in a scratch copy with `openspec archive adopt-sandbox-ref-38 --yes`. Verify that:
  - the three `dependency-mirror` and three `toolchain-library` requirements are replaced and every existing scenario remains;
  - the synced requirements keep Pi's heading spacing and the `pi-container` command;
  - `openspec validate --specs` passes;
  - the strict canonical findings do not increase over the current baseline of 27.
- [x] 3.3 Record the adoption:
  - Add `## Adoption of sandbox-ref-38: 2026-11-30` at the top of `docs/validation.md`. Fill in the tool's template with the copied files, the manifest move, the environment, the results from 3.1 and 3.2, the unavailable checks and the pending follow-up.
  - Cite the reference's live Windows Go validation as reference evidence, distinct from Pi's own.
  - Update Pi's row in `docs/network-contract.md`: mention the Go `sumdb` and catalog support in the Implementation cell, and add the `sandbox-ref-38` working-session results to Real enforcement.
  - Keep every historical entry and the other rows verbatim.

  Verify that the table has five columns per row, that its claims match the validation record, and that `git diff --check` passes.

## Workflow follow-up

- Sync the specs, archive `adopt-sandbox-ref-38`, commit on the branch and merge `--no-ff` into `main` when the operator asks.

## Follow-up after closure

- After merge, copy Pi's updated parity row into `sandbox-container`, `claude-container`, `codex-container`, `antigravity-container` and `opencode-container` through the cross-repository parity workflow. Antigravity's `sandbox-ref-38` row reaches Pi through the same workflow.
- On WSL or native Linux, after refreshing Pi's prepared images, run these from `sandbox-container`:
  - `bash tools/adoption-run.sh ../pi-container sandbox-ref-37 sandbox-ref-38`;
  - `bash tools/mirror-validate.sh ../pi-container`, with the live `go get` under `GOSUMDB=sum.golang.org` and provider plus `/mirror/` coexistence;
  - `bash tools/shellcheck.sh ../pi-container`;
  - `bash tools/powershell.sh ../pi-container`.
- On Windows, after `.\pi-container.ps1 --container-install` and `--container-setup` with the image refresh, run `.\tools\mirror-validate.ps1 -Checkout <Windows checkout>` on Windows PowerShell 5.1 and PowerShell 7.
- The `sandbox-ref-37` host follow-ups in `docs/validation.md` remain pending. Record each host result in the validation record and the parity table, and track any defect found in a separate change.
