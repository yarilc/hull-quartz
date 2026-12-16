# Tasks

## 1. Adopt `hull-ref-18` and migrate storage

- [x] 1.1 Dry run and apply `python3 -I tools/propagate.py ../hull-quartz hull-ref-17 hull-ref-18`; verify the manifest pins `hull-ref-18` and the rendered files pass `render_docs.py --check --target ../hull-quartz --tag hull-ref-18`.
- [x] 1.2 Empty `native.shared_dirs`, drop `private_shared_dirs`, declare `AGENT_SHARED_DIRS=()`, `AGENT_PRIVATE_SHARED_DIRS=0`, `AGENT_CACHE_DIRS=()` and `AGENT_SCRATCH_DIRS=()`, remove `pi_gitconfig`, `HULL_QUARTZ_GITCONFIG`, `HULL_QUARTZ_NPM_CACHE_SIZE` and `agent_mounts()` and their `agent/help.txt` lines, re-render the docs and help, and update `agent/readme-notes.md`, `docs/setup.md`, `SECURITY.md`, `AGENTS.md`, `docs/network-contract.md`, `tests/test_wrapper.py` and `tests/test_runtime.py`; verify `migration_notes()` returns `[]` and `bash -n agent/launcher.sh` exits 0.
- [x] 1.3 Validate `adopt-hull-ref-18` with `--strict` and archive it with spec sync; verify `openspec validate --specs --strict` reports no new warnings.

## 2. Verify adoption in the working session

- [x] 2.1 Run the printed checklist (unit triad, `legacy-names.py`, runner-mode probes) plus `tests.test_wrapper` (on the host and in Docgen, against the `hull-ref-17` baseline) and `tests.test_setup_wrapper`, the tagged `render_docs.py --check`, and `git diff --check`.
- [x] 2.2 Record the results, checklist map digest, reference citation and pending follow-up in `docs/validation.md` under `Adoption of hull-ref-18`, then run and record the CI-equivalent packaging dry-run on the adoption commit.

## Follow-up after closure

- On WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../hull-quartz hull-ref-17 hull-ref-18`.
- On a real host: open a shared-state and an isolated-state Pi session and confirm `/hull-cache`, `/hull-scratch`, the guest-scratch `/hull-home` with its npm cache, the isolated `/hull-home/.npm` guest overlay, `HULL_QUARTZ_AGENTS_DIR=1` read-only, no `~/.gitconfig`, and `--hull-cache list`.
