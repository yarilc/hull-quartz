# Tasks

## 1. Propagate the tagged baseline and integrate the entry

- [x] 1.1 Resolve the exact source and target commits from the Pi manifest and `sandbox-ref-57`. If the historical tag is still absent, make the verified `sandbox-ref-38` alias in a disposable reference clone at `8f5495a6a12b4698e106ebdf0103dafed30811a4`. Temporarily hold the planning directory outside the Pi checkout for the clean-tree checks and restore it on success or failure. Run the tagged propagation dry run, then `--apply`. Verify the branch, the manifest pin `f09d90b3e4d3a397a811429db69a77bbf476b805`, shared file hashes and catalog removals.
- [x] 1.2 Copy the Darwin dispatch into `pi-container.sh` and review `pi-container.ps1` against the tagged thin entry. Resolve propagation review items in the Pi-owned docs and notes, including machine defaults, Pi configuration and shared state, basic/advanced setup, explicit profiles and recipes, and the lack of a Pi approval layer. Regenerate the README and six guides from the tag. Verify thin-entry equivalence, Bash syntax and `tools/render_docs.py --check`.

## 2. Adapt Pi-owned setup and runner checks

- [x] 2.1 Update Pi's setup fixtures for basic provider/`anthropic` defaults, saved provider selection, advanced mode selection, desktop CA handoff, portable preferences and managed qualification. Verify `tests.test_setup_wrapper` and the applicable setup runtime cases, including failure before Pi starts when qualification fails and preservation of launch input when it succeeds.
- [x] 2.2 Apply the first release-batched adoption migration to `tests/run-runtime.sh` and the Pi runtime suites. Remove `--shared`, route `--wrapper` to Pi's own test module, use `SHARED_CODE` in protected install fixtures, and remove cases owned by the reference per its launcher test map. Scope container and engine cleanup to each run and use executable, engine-visible scratch space for CA staging. Verify runner syntax, the protected fixture inventory, and Pi's wrapper and provider fixture cases.

## 3. Verify and record the adoption

- [x] 3.1 Run the selected manifest, alignment and profile host tests with private workspace scratch space. Verify managed policy selection for `anthropic-api`, `openai-api`, `gemini-api` and `openrouter-api`, with synthetic inputs. Exercise the checklist's engine image preparation, `--setup-runtime`, `--qualification`, `--wrapper`, default and `--network` modes where available. If live qualification is unavailable, exercise provider fingerprints, staged CA digest and cleanup with simulated engine replies and record the actual preflight failure.
- [x] 3.2 Record the propagation scope, checklist map digest, reference release evidence, Pi-specific results and unavailable checks in `docs/validation.md`. Update Pi's parity row and the reference row while preserving adoption history. Verify `git diff --check`, the tagged render check and `openspec validate adopt-sandbox-ref-57 --type change --strict`.

## Follow-up after closure

- On Apple Silicon with rootless `libkrun`, verify basic and advanced setup, imported host CA, first cold managed launch, overlapping sessions, last-session shutdown and host-backed Pi state after machine recreation.
- On Windows PowerShell 5.1 and 7, verify install, managed setup, cold launch and host-backed state. Run `tools/windows-validate.ps1` on Windows PowerShell 5.1 from the reference checkout.
- On native Linux or WSL, run `bash tools/adoption-run.sh ../pi-container sandbox-ref-38 sandbox-ref-57` with the verified reference refs and prepared images.
- Include Pi's row in the cross-repository parity sync after the wrapper adoptions.
