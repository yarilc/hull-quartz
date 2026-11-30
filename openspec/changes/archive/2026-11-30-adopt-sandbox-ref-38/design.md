# Design

## Context

Pi adopts `sandbox-ref-37` (`be37568`) through `tests/test_reference_copy.py`. Its local `main` is clean and two commits ahead of `origin/main`: `d16ced2` records Claude on `sandbox-ref-38` and aligns the parity table, and `8c37e21` records Codex on `sandbox-ref-38`. See proposal.md for the motivation.

The dry run of `python3 -I tools/propagate.py ../pi-container sandbox-ref-37 sandbox-ref-38` from `sandbox-container` accepts the checkout as an unforked adopter. It reports:

- 13 modified, 4 added, 0 removed and 0 not adopted files;
- tag rewrites in `README.md` (2), `AGENTS.md` (1), `CONTRIBUTING.md` (1), `docs/setup.md` (2) and `docs/network-contract.md` (3, 11 kept);
- one reference change, `fix-go-mirror-and-toolchain-catalog`, with specs `dependency-mirror`, `toolchain-library` and the reference-only `mirror-validation`;
- the checklist `--shared`, `--setup`, `--setup-runtime` and `--qualification`, which needs the images `localhost/pi-container:latest` and `localhost/pi-guard-toolchain:development`.

Observations that shape the approach:

- The tagged shared files contain none of Pi's identifiers (`pi-container`, `anthropic`, `openai`, `gemini`, `openrouter`), so the literal scan in `tests/test_alignment.py` stays clean.
- `network/revisions.py`, `network/mux.py` and `network/relay.py` are outside the range, so mux protocol 2 and guard revision `abi3-seccomp-mux-v2` stay as they are.
- The runtime image's build context admits only `Containerfile`, `.containerignore`, `.version`, `network/relay.py`, `network/mux.py` and `network/revisions.py`, and the relay imports only `mux`. `core_build_inputs_hash` hashes the same files, so `build-inputs-hash` does not move and the runtime image stays fresh. The proxy image comes from the shared `network/Containerfile`, which already copies `network/mirror*.py`.
- The installer reads the new catalog files from `setup/common.py` `MANIFEST`, which is shared.
- `tests/test_network_runtime.py` copies `setup/mirror-catalog/` with `shutil.copytree`.
- The `--shared` list in `tests/run-runtime.sh` already names `test_toolchains`, `test_dependency_mirror` and `test_mirror_profiles`.
- Pi's six affected requirements match the reference's `sandbox-ref-37` text in content. They differ only in form: a blank line after each requirement and scenario heading, as Pi's markdownlint rule requires, and `pi-container` as the command in the Windows catalog scenario.
- The `sandbox-ref-37` README upgrade note says "When upgrading from `sandbox-ref-36`", which the tool does not rewrite. `CHANGELOG.md` records each adoption under `[Unreleased]`.
- The session's image store holds `localhost/docgen:1.0.0` (Python 3.12.3), Rocky Linux 9 `c7307cfbcff9` (Python 3.9.25) and the two systemd toolchain images. It does not hold the Pi runtime, guard-toolchain, engine or analyzer images. Host Python is 3.11.2.
- The session itself runs in provider mode with a mirror: its relay holds `127.0.0.1:18081`. On the host, the real npm case of `tests.test_dependency_mirror` cannot bind that port, so the run hangs.

## Goals / Non-Goals

**Goals:**

- Adopt the 17 shared files byte for byte through `tools/propagate.py --apply`, with no Pi code or build-context edits.
- Keep every published tag statement true after the rewrite, and describe the new mirror and toolchain behavior in Pi's own wording.
- Close the change in the working session, with every session-supported check recorded.

**Non-Goals:**

- Propagating `sandbox-ref-38` to the other wrappers, which are handled by their own changes and sessions.
- Copying the reference-only `tools/mirror-validate.{sh,ps1}`, `tests/test_mirror_validate.py` or the `mirror-validation` spec into Pi.
- Copying the other wrappers' updated parity rows into Pi's table; that is the cross-repository parity workflow.
- Running the pending `sandbox-ref-37` host follow-ups; they stay listed in `docs/validation.md`.

## Decisions

1. **Path-limited stash around `--apply`.** `propagate.py --apply` refuses a dirty tree and creates the branch `adopt-sandbox-ref-38` from the current `HEAD`. The steps are:
   - stash only `openspec/changes/adopt-sandbox-ref-38/`;
   - apply from `sandbox-container`;
   - pop the stash on the new branch.

   The branch starts from local `main`, so it includes `d16ced2` and `8c37e21`.

   Alternative rejected: copying files onto a hand-made branch. That bypasses the tool's fork, manifest and document guards. The same procedure served the `sandbox-ref-37` adoptions.

2. **No wrapper code, build or runner edits.** The facts in Context show that every new file reaches the installation, the proxy image and the synthetic installation without wrapper changes. `tests.test_image_pins` and `tests.test_alignment` confirm this after the apply.

   Alternative rejected: adding the catalog files to Pi fixtures explicitly. That would duplicate the shared `MANIFEST`.

3. **Keep the tool's tag rewrites and review each one.** After the move to `sandbox-ref-38`, each rewritten statement must stay true:
   - `README.md`: the restricted implementation "copied unchanged from its tag" and the shared-components paragraph;
   - `AGENTS.md` and `CONTRIBUTING.md`: the shared-file lists, which must still match the manifest;
   - `docs/setup.md`: the copied `container-setup` contract and "approve the prepared image refresh for `sandbox-ref-38`", which still holds because the proxy image changes, while the guard revision and mux protocol stay;
   - `docs/network-contract.md`: the reference line and the reference and Pi contract-adoption cells only.

   A rewrite that turned false would be corrected in Pi's own prose, not by reverting the tool's edit.

4. **Port the reference's operator guidance into Pi's condensed style.** Pi's `docs/setup.md` "Dependency mirror profiles" section is shorter than the reference's. It gains:
   - the optional Go `sumdb` origin and why `https://proxy.golang.org/` needs it;
   - the local `supported` answer and the strict-ancestor `404` probes;
   - the sample `proxy.golang.org` + `sum.golang.org` profile from the reference;
   - the four opt-in profiles;
   - the warning rule: warnings for `.sandbox-mirrors.json` only;
   - refreshing installed catalog toolchains with `--container-toolchain add <name>`.

   Other documents:
   - `README.md` lists the new catalog profiles in "Dependency mirror";
   - the README upgrade note covers `sandbox-ref-38`: the prepared image refresh, with the runtime image unchanged;
   - "Managing the library" states that the language recipes declare their profile names and that `add` prints registries and notes;
   - `docs/network-contract.md` "Dependency routes" names the Go checksum database origin with the other profile-declared origins;
   - `CHANGELOG.md` gains an `[Unreleased]` entry.

   The reference-only RPM fixture and Molecule paragraphs are not ported, and no `SANDBOX_CONTAINER_` name enters Pi's prose.

5. **Spec deltas carry the reference text in Pi's form.** Both deltas take the reference's `sandbox-ref-38` requirement text, with these properties:
   - they start with `# Spec Delta`;
   - each requirement and scenario heading is followed by a blank line;
   - the Windows catalog scenario keeps the `pi-container` command.

   Every existing scenario survives. Only `Unknown or malformed selection` and `Unapproved module lookup` change, as in the reference. Each description stays at or under 500 characters. The sync is checked against `openspec archive --yes` in a scratch copy.

6. **Validation sweeps follow the Antigravity `sandbox-ref-38` session.**
   - **Host Python 3.11.2:**
     - `test_reference_copy`, `test_alignment` and `test_image_pins`;
     - `test_dependency_mirror`, run in a private network namespace (`unshare -rn` with `lo` up), because the session relay holds `127.0.0.1:18081`; the run includes the real `npm` case;
     - a protected temporary release check that lists and installs the new catalog profiles with `default: false`.
   - **`localhost/docgen:1.0.0`:** full unit discovery as UID 1000 on a private `0700` tmpfs, with the HOME under it.
   - **Rocky 9:** the host-side modules. For `test_dependency_mirror`, run only `RequestTests`, `UpstreamTests`, `VerifiedUpstreamTests` and `CacheTests`, because `ConfinedTransportTests` uses Python 3.11 `asyncio.timeout` APIs that only the runtime has.

## Risks / Trade-offs

- **[Risk] Forward incompatibility of the `sumdb` field.** A `sumdb`-bearing Go profile in the shared mirror library is rejected by installations still on `sandbox-ref-37`, including other wrappers not yet adopted. → **Mitigation:** document the setup refresh. Rollback to the retained release requires removing such profiles.
- **[Risk] Stale toolchain metadata.** Installed catalog toolchains keep their old notes and empty `registries`. → **Mitigation:** document `--container-toolchain add <name>` as the refresh.
- **[Risk] Runner modes cannot run in the session.** The Pi runtime and guard images are absent, so the checklist modes cannot run here. → **Mitigation:** record them as unavailable with the reason, cover their credential-free modules in the unit sweeps, and list `tools/adoption-run.sh` and `tools/mirror-validate.{sh,ps1}` as follow-up after closure.
- **[Risk] The session's own relay port.** A host run of the mirror suite hangs on `127.0.0.1:18081`. → **Mitigation:** run that module in a private network namespace and record why.
- **[Risk] Parallel work on the same tag.** Other sessions adopt `sandbox-ref-38` in sibling wrappers and copy parity rows into Pi. → **Mitigation:** this change edits only `pi-container`. It touches only the reference line and the reference and Pi cells of the parity table. Pi's row is copied to other repositories only after merge, as a separate step.

## Migration Plan

1. Apply the shared delta and the documentation, spec and validation updates on `adopt-sandbox-ref-38`.
2. Close in the session.
3. Archive and sync the specs, commit, and merge `--no-ff` into `main` when the operator asks.
4. Operators pull `main` and rerun `--container-setup` on Linux or WSL, or `--container-install` and `--container-setup` on Windows, approving the prepared image refresh so the proxy image and the release catalogs update.
5. Rollback uses the retained previous release with its matching proxy image, after removing any Go profile that declares `sumdb`.
