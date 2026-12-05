# Tasks

## 1. Complete Pi's reference baseline

- [x] 1.1 Verify the six completed tasks of `adopt-sandbox-ref-57`, synchronize its deltas, archive it and commit and merge it into Pi's `main`. Keep this plan outside that commit. Confirm the working tree has only this new plan, the committed manifest pins `f09d90b3e4d3a397a811429db69a77bbf476b805`, and the prerequisite `macos-launcher` main spec and `Basic setup questions and defaults` requirement now exist.

## 2. Prepare and adopt the release

- [x] 2.1 Resolve `sandbox-ref-59` in `sandbox-container`. If it is absent, prepare it once for both adoptions from the merged provider change at `26137fb`. Run the available tag-tier checks selected by `python3 -I tools/select-tests.py --tag sandbox-ref-58 26137fb` in full, record each result and unavailability reason in `docs/validation.md`, and update the reference parity row. Verify the annotated release tag contains the merged shared code and specs and record its full commit.
- [x] 2.2 From the reference checkout, temporarily move this plan out of the clean Pi checkout. Run `python3 -I tools/propagate.py ../pi-container sandbox-ref-57 sandbox-ref-59`, then repeat with `--apply`. Restore the plan after the commands, including on failure. Verify ten updated shared files, the new pin, and both thin entries against the tag. Run `python3 -B -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` with private workspace scratch storage.

## 3. Enable Pi's provider prompt and update resource checks

- [x] 3.1 Set `prompt_for_provider` in Pi's `agent/profile.json` after adoption. Update `tests/test_setup_wrapper.py` and `docs/setup.md` to cover the four choices, a required first selection, a saved Gemini default on rerun and desktop recovery, the corresponding policy and credential guidance, and unchanged activation state after a failed candidate. Update expectations for 4 CPUs, 6 GiB and 1024 tasks. Run `python3 -B -m unittest tests.test_agent_profile tests.test_setup_wrapper` with private workspace scratch storage and verify the tag-rendered guides.
- [x] 3.2 Update the effective and declared default budget cases in `tests/test_runtime.py`. Give the existing engine fallback case `PI_CONTAINER_PIDS_LIMIT=512` and verify the agent rlimit of 512, derived engine limit of 460 and nested run beside the crowd. Confirm the changed-budget qualification fixture uses a value distinct from the new defaults. Exercise the affected cases in the applicable runner modes when available.

## 4. Verify the adoption in the working session

- [x] 4.1 Read the adopted checklist with `tools/propagate.py --checklist` and the verified reference refs. Run the five selected runner modes (`--setup-runtime`, `--qualification`, `--wrapper`, the default mode and `--network`) where supported. Record the command outcomes, unavailable checks, fixture-only reference evidence and map digest `f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b` in `docs/validation.md`. Update the Pi parity row and verify `git diff --check` and `openspec validate adopt-sandbox-ref-59 --strict`.

## 5. Align Pi's provider methods with OpenCode

Start only after the design's open question on OpenCode Zen is answered. If the answer changes the variable or the host, revise the design, the deltas and these tasks first.

- [x] 5.1 In `agent/profile.json`, declare the methods `anthropic`, `openai`, `openrouter` and `opencode-zen` in that order. Copy OpenCode's `opencode-zen` entry (policy profile `opencode-zen`, credential `OPENCODE_API_KEY`, host `opencode.ai`) and remove `gemini`. In `identifiers`, replace `gemini` with `opencode`. Add `OPENCODE_` to `protected_env` and keep `GEMINI_` and `GOOGLE_API_KEY`. In `agent/policies/default.json`, replace `gemini-api` with `opencode-zen` allowing `opencode.ai:443` with optional traffic disabled, under a new dated revision that cites the Zen documentation. Update `AGENT_CREDENTIALS`, `AGENT_POLICY_HOSTS` and the credential lines of `agent_help` in `agent/launcher.sh`. Verify with `python3 -B -m unittest tests.test_agent_profile tests.test_alignment tests.test_reference_copy` using private workspace scratch storage, `bash -n agent/launcher.sh`, and `--container-help` without Podman listing the four credentials and no `GEMINI_API_KEY`.
- [x] 5.2 Replace Gemini with OpenCode Zen in the provider cases of `tests/test_setup_wrapper.py`. Cover the four choices in profile order, an explicit first choice, a saved `opencode-zen` default on rerun and desktop recovery, `OPENCODE_API_KEY` guidance, and saved installation and desktop preferences with `gemini` that stop setup with the invalid choice error before any question, leaving the release and the preferences unchanged. Make the same replacement in the profile and credential cases of `tests/test_wrapper.py`, `tests/test_setup_runtime.py` and `tests/test_network_runtime.py`, including `GEMINI_API_KEY` not being forwarded to an `opencode-zen` session. Verify with `python3 -B -m unittest tests.test_setup_wrapper tests.test_wrapper` using private workspace scratch storage, and run `python3 -m py_compile` on the two runtime modules.
- [x] 5.3 Update `docs/setup.md`, `AGENTS.md` (the identifier list and the method keys) and `docs/network-contract.md`, where Pi's profiles and the residual exfiltration hosts must name OpenCode Zen and no longer Gemini. Add an `Unreleased` entry to `CHANGELOG.md` for the provider change. Regenerate the README and the six guides from `sandbox-ref-59` with the new profile. Verify `tools/render_docs.py --target . --tag sandbox-ref-59 --check`, markdownlint on the changed Markdown, and a search for `gemini` that finds only historical records and the protected variables.
- [x] 5.4 With a dummy `OPENCODE_API_KEY`, measure Pi 1.5.2 through the logging proxy, as the 1.5.2 pin did for the other profiles, with and without the restricted controls. Confirm that `opencode.ai:443` is the only provider destination and record the result in the policy's `tested` field and in `docs/validation.md`. If the session cannot build the Pi image, record the measurement as unavailable with its prerequisite.

## 6. Verify the revised adoption in the working session

- [x] 6.1 Rerun the adoption checks the provider change affects: the host synthetic wrapper, setup, profile and fixture suites; the Rocky Linux 9 wrapper and setup cases when available; and the five selected runner modes where supported. Compare failures with Pi's `main`. Update the `sandbox-ref-59` section of `docs/validation.md`: the provider methods, the saved OpenCode Zen choice and each new result or unavailability reason. Verify `git diff --check` and `openspec validate adopt-sandbox-ref-59 --strict`.

## Follow-up after closure

- Run `bash tools/adoption-run.sh ../pi-container sandbox-ref-57 sandbox-ref-59` from the reference checkout on native Linux or WSL with the prepared images.
- On Apple Silicon, verify both sizing questionnaires and the exit with manual replacement guidance before changing VM settings. Measure 2 CPUs, 4 GiB and 921 tasks for the default private engine with a registered image toolchain and delegated controllers.
- On Windows PowerShell 5.1, verify the live WSL CPU and memory display in both setup modes and run `tools/windows-validate.ps1`. Verify Pi's saved provider choice after desktop recovery.
- If task 5.4 was unavailable, measure Pi's OpenCode Zen traffic through the logging proxy on a host that can build the Pi image.
- With a real OpenCode Zen key, open a Pi provider session through `opencode-zen` and record the authenticated result.

## Workflow follow-up

- Synchronize this adoption's eight deltas, archive the completed change and commit and merge it when requested. Update the parity record for the two adoptions through the reference propagation procedure.
