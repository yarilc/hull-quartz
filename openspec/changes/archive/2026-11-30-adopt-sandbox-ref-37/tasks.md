# Tasks

Run the checks supported by this Podman Machine working session. Use private executable test storage and credential-free fixtures. Record skips and unavailable checks with their reasons in `docs/validation.md`.

## 1. Propagate the reference

- [x] 1.1 Preserve the planning artifacts while preparing a clean Pi checkout. Run `python3 -I tools/propagate.py ../pi-container sandbox-ref-36 sandbox-ref-37` from `sandbox-container`, then run it with `--apply` and restore the artifacts on the adoption branch. Check 33 shared updates, 10 additions, zero removals and the manifest commit `be3756828e78aef03770ad8ad9d273051bfe2311`. Compare the thin PowerShell entry and `.gitattributes` with the tag. Run `tests.test_reference_copy` and `tests.test_alignment`.

## 2. Align Pi's image and restricted runtime

- [x] 2.1 Ship `network/revisions.py` in Pi's runtime recipe and allowlist, and include it in `agent_build_inputs` from the Pi build hook. Update `LABEL_HASH` in `tests/test_wrapper.py` to include the same input. Extend `tests/test_image_pins.py` with the reference context and local import checks. Update `test_build_context_excludes_sensitive_and_unknown_inputs` to cover the six allowed files and nested exclusions. Verify the revision file changes the staleness hash and run the build-context probe when its engine and image are available.
- [x] 2.2 Add the mirror manager and catalog to the synthetic installation in `tests/test_network_runtime.py`. Mutate a current mux protocol 2 record to protocol 1, and remove the tagged ` tls={ENFORCEMENT}` marker from the stale-proxy fixture in `tests/test_setup_runtime.py`. Verify each mutation actually changes the fixture and assert the guard revision `abi3-seccomp-mux-v2`. Run the affected readiness and rollback cases when supported.
- [x] 2.3 Add `test_dependency_mirror` and `test_mirror_profiles` to `tests/run-runtime.sh --shared`. Syntax-check the runner and run both modules, including the cases for read-only routes, multiple approved prefixes and profile selection. Extend Pi's wrapper fixtures to cover mirror launch, preservation of native arguments and the fixed `PI_OFFLINE`, `PI_SKIP_VERSION_CHECK` and `PI_TELEMETRY` values, including a forwarding-list override attempt. Run `tests.test_wrapper` with the four existing provider profile cases and the mirror case, verifying no automatic provider credential or inherited host proxy in mirror mode.

## 3. Align guided setup and operator documentation

- [x] 3.1 Update `tests/test_setup_wrapper.py` and `tests/test_setup_runtime.py` answer helpers for the mirror acknowledgement, private egress runtime and skipped authentication. Cover acceptance and refusal in the setup fixture. Extend the saved-mode matrix through mirror and verify that an empty Bash override selects provider and that invalid-mode guidance lists all four modes. Run `tests.test_setup_wrapper` and the supported setup runtime cases with the existing OpenRouter, Gemini and failed activation coverage.
- [x] 3.2 Update Pi's help, `README.md`, `docs/setup.md`, `AGENTS.md` and `docs/network-contract.md` for the four modes, provider coexistence, profile management and client settings, `.sandbox-mirrors.json`, toolchain selection and operator visibility. Document the Windows drive import and Linux/Windows refresh. Compare examples with the wrapper help and tagged setup behavior, and verify the Pi profiles, npm cache, protection of native state and gitconfig rules are accurately described.

## 4. Validate the adoption in the working session

- [x] 4.1 Run the supported propagation checklist entries for `--shared`, `--setup`, `--setup-runtime`, `--qualification`, `--wrapper`, the default runtime suite, `--network-policy`, `--mux`, `--guard` and `--network`. Check for `localhost/pi-container:latest` and `localhost/pi-guard-toolchain:development`. Use private-storage host suites for affected cases when the runtime runner is unavailable. Run the supported ShellCheck and PowerShell checks. Use the available mirror fixture or prepared installation to exercise protected profile management, approved npm reads, rejected routes, offline isolation and provider coexistence. Run signed nested DNF reads with Rocky Linux 9 or Amazon Linux 2023 systemd toolchains if the session can access them through the private engine.
- [x] 4.2 Verify `git diff --check`, strict validation of the change and a projected spec sync that preserves Pi's existing requirement scenarios. Record the tag, actual results, counts, limitations and pending host checks in `docs/validation.md`. Update the reference and Pi parity rows in `docs/network-contract.md` and check their claims against the evidence, retaining prior validation results.

## Workflow follow-up

- When synchronizing the delta specs for archive, include mirror mode in the existing `network-egress` Purpose.

## Follow-up after closure

- After refreshing the WSL or native Linux installation, run `bash tools/adoption-run.sh ../pi-container sandbox-ref-36 sandbox-ref-37` and `bash tools/mirror-validate.sh ../pi-container` from `sandbox-container`. Use `--require-nested` when the systemd toolchains are prepared.
- After refreshing the Windows installation, run `.\tools\windows-validate.ps1 -Checkout <Windows checkout>` on Windows PowerShell 5.1 and `.\tools\mirror-validate.ps1 -Checkout <Windows checkout>` on both PowerShell 5.1 and PowerShell 7. Record Windows drive profile import and the nested results exercised on each host.
- After merge, copy Pi's updated parity row to the reference and sibling wrappers through the cross-repository parity workflow. Record each follow-up result as it becomes available and track any defect found in a separate change.
