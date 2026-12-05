# Design

## Context

Pi's `main` pins `sandbox-ref-38`. The working branch `adopt-sandbox-ref-57` has the 99 manifest files and both desktop entries byte-identical to `sandbox-ref-57`. Its six tasks and planning artifacts are complete. A read-only preview using that working content as the committed baseline found ten modified shared files, five rendered documents and no additions or removals. See [the proposal](proposal.md).

## Goals / Non-Goals

- Start the new adoption from a clean, committed `sandbox-ref-57` Pi baseline and keep the new shared copy byte-identical to the release.
- Verify Pi's existing provider and desktop behavior through the updated setup and resource inputs.
- Offer exactly OpenCode's provider list in Pi's provider question: `anthropic`, `openai`, `openrouter` and `opencode-zen`, in that order.
- Non-goal: changing a shared file. The setup question already lists every method of the profile in profile order, so the list changes only through Pi's profile.

## Decisions

### Complete the prerequisite first

Synchronize and archive the completed `adopt-sandbox-ref-57`, commit that change and merge it into Pi's `main`. Keep this plan outside that commit. The resulting `macos-launcher` main spec and the `Basic setup questions and defaults` requirement are the bases for this change's delta. Verify that both are present before applying this adoption. The current CLI reports these two expected archive prerequisites.

### Share one release with OpenCode

Use the reference history from `sandbox-ref-58` through `26137fb` to prepare `sandbox-ref-59` once. The complete reference selection comes from `python3 -I tools/select-tests.py --tag sandbox-ref-58 26137fb`. The current map treats `network/agent_profile.py` as cross-cutting and selects all ten runner modes, unit discovery, lint and platform checks. Record session results, compare environment failures with the baseline, and tag the release documentation merge. Require the tagged shared code and specs to match the verified source.

### Adopt the release and enable the provider prompt

Run the tagged dry run and `--apply` from the reference checkout. Hold this plan outside the clean target while the tool runs and restore it on success or failure. After the manifest pins the new tag, set `prompt_for_provider` in Pi's `agent/profile.json` and update wrapper-owned setup guidance and fixtures. Derive the question choices and protected policy from that profile. Active and recovered preferences can offer a default. A fresh setup must wait for an explicit choice.

### Validate the selected budgets and provider transaction

Update Pi's existing setup and runtime tests to exercise the fresh provider choice, default on rerun or desktop recovery, policy and credential guidance, and preservation of the active release and preferences after failed activation. Update the two existing default budget checks in `tests/test_runtime.py`. Keep an explicit 512-task sandbox limit in the fallback test with the 520-task neighboring container, and check the separately derived 460-task engine diagnostic. Use the reference release evidence for shared fixture tests and the generated wrapper checklist for Pi.

### Align Pi's provider methods with OpenCode

The operator asked for the same provider list in both multi-provider wrappers. Basic setup offers every method of the profile in profile order, so a method cannot stay declared and be hidden from the question. Pi therefore drops Gemini and gains OpenCode Zen:

- `agent/profile.json` declares `anthropic`, `openai`, `openrouter` and `opencode-zen`, in that order. The new method copies OpenCode's entry: policy profile `opencode-zen`, credential `OPENCODE_API_KEY` and host `opencode.ai`.
- `agent/policies/default.json` replaces `gemini-api` with `opencode-zen`, allowing `opencode.ai:443` with optional traffic disabled. The policy gets a new dated revision, cites the Zen documentation among its sources and keeps `tested.authentication` unverified until an operator runs a real key.
- `agent/launcher.sh` updates `AGENT_CREDENTIALS`, `AGENT_POLICY_HOSTS` and the credential lines of `agent_help`. The shared alignment test keeps the three files consistent.
- `identifiers` replaces `gemini` with `opencode`, following the declared methods.
- `protected_env` adds `OPENCODE_` and keeps `GEMINI_` and `GOOGLE_API_KEY`. The list names the variables Pi itself reads. Pi still reads a Gemini key even though no profile offers it, so toolchains must still not set one. OpenCode keeps the same protected entries without offering Gemini.
- The setup tests that saved a Gemini default use `opencode-zen` instead. A saved `gemini` choice becomes invalid. The shared validation (`validate` and the host preferences check in `setup/common.py`) rejects a method the profile does not declare. Setup stops with "Invalid network/authentication choice." before any question and changes nothing. The operator removes the saved preferences and sets up again. A shared change that ignored an unknown saved method was rejected: it would need a new reference release for every wrapper, and the tools have no installations to migrate.
- The README and the Windows guide are rendered from the profile, so they are regenerated from `sandbox-ref-59` rather than edited.

Alternatives considered:

- Keep Gemini and add OpenCode Zen. Rejected because the operator wants the same list as OpenCode.
- Archive this adoption with Gemini and change providers in a later change. Rejected because the archive would record a provider requirement that is already known to be wrong, and nothing in this change is committed yet.

## Risks / Trade-offs

- Existing Pi installations can keep custom limits and a compatible provider. Use fresh preferences to confirm the new defaults and reruns to confirm saved-value behavior.
- Podman or socket restrictions can prevent live runs in the working session. Record each unavailable check and its prerequisite for the native follow-up.
- The dry-run checklist flags the macOS entry when its implementation changes. The Pi entry already includes the Darwin dispatch, so compare it byte for byte and use the desktop checklist for behavior.
- Pi's OpenCode Zen host is taken from OpenCode until task 5.4 measures it (see Open Questions). The operator confirmed the `OPENCODE_API_KEY` variable.
- Measuring the Zen traffic with the logging proxy needs the built Pi image. Earlier sessions could not build it. Without it, the host stays as documented and the measurement moves to the follow-up, like the other unavailable checks.
- Setup stops on installations or desktop preferences that saved `gemini`, and the error does not name Gemini. The operator removes the saved preferences and sets up from scratch. The tools are not released, so no migration is provided.

## Migration Plan

Close the prior adoption, run the tagged propagation to `adopt-sandbox-ref-59`, verify the pin and enable the profile option. Refresh an existing managed release through setup when validating the rollout. Both desktop setup modes expose machine capacity separately from session budgets. On macOS, accepting the inspected sizing continues setup and choosing different values exits with the manual replacement instructions. An installation or desktop preference that saved `gemini` is removed before setting up again.

## Open Questions

- **Resolved: does Pi 1.5.2 support OpenCode Zen with `OPENCODE_API_KEY`?** Yes. The operator confirmed it on 2026-12-05. The exploring session could not check it itself: its proxy refused GitHub and the npm registry, and no Pi image was present.
- **Confirmed during the change: does Pi call only `opencode.ai:443` for OpenCode Zen?** The decision uses the host measured for OpenCode. Task 5.4 measures Pi's own traffic through the logging proxy, because the spec requires hosts confirmed on the pinned Pi version. If the measurement finds other hosts, the policy lists the measured hosts and the change records the difference. If the session cannot build the image, the host stays as documented and the measurement moves to the follow-up.
