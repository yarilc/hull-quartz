# Design

## Context

See `proposal.md` for motivation and `specs/container-session/spec.md` for the behavior contract.

`Containerfile` uses the digest-pinned Debian Bookworm slim base and installs the common tools through one verified-HTTPS `apt-get install --no-install-recommends` step. Image changes require explicit maintenance authorization. Sessions run with a read-only root filesystem as the mapped non-root user, and restricted modes deliberately receive `PI_OFFLINE=1` after all forwarded environment settings.

Debian's `fd-find` package provides `/usr/bin/fdfind`. The pinned Pi looks for `fd`, then `fdfind`, on `PATH`, so the package alone would end the warning; the command name `fd` serves shells and other tools. The current recipe installs neither the package nor that command name. No Quartz source configures a fallback or suppresses Pi's warning.

Three project contracts shape the plan:

- **Spec alignment.** `runtime-image` is a `product` capability (`hull-core` `tools/spec-classes.json`). Its requirements keep the reference's text at the pinned tag, and rules of one agent belong in the wrapper's own capability, `container-session` (`hull-core` `wrapper-spec-alignment` spec). The shared check that `hull-ref-23` brings fails on a changed product text or an extra product requirement.
- **Rendered documentation.** `README.md` and the user guides in `docs/`, `docs/security.md` included, are generated from `hull-core` `docs/templates/`. Wrapper-specific text goes in `agent/readme-notes.md`, which the README template includes, and a wrapper renders with the renderer of its adopted tag (`hull-ref-22`).
- **Session limits.** In an agent session, the wrapper's `--hull-build`, and therefore `./test.sh`, refuse the session's TCP engine. The session engine cannot start a nested session engine (`newuidmap`). At most two containers run at once, and the image needs network access to build.

## Goals / Non-Goals

**Goals:**

- Provide a working `fd` executable in every session without host installation or runtime network access.
- Preserve the existing image trust bootstrap, package-source rules and restricted environment controls.
- Test both the recipe-to-command mapping and the actual Pi startup path that currently emits the warning.
- Keep the product specs equal to the reference's, and the rendered documentation reproducible.

**Non-Goals:**

- Change the pinned Pi release, base image, other package versions, shared launcher, network profiles or other wrappers.
- Add `fd-find` to the family's common toolset: only Pi uses it.
- Weaken `PI_OFFLINE=1`, permit a runtime download, suppress Pi's diagnostic without providing the tool, or add a shell-only alias.
- Match a separately downloaded upstream `fd` binary byte for byte or guarantee behaviors beyond ordinary `fd` command availability and the regression scenarios.

## Decisions

### 1. Install `fd-find` in the existing Debian package step

Add `fd-find` to the existing alphabetized apt package list in `Containerfile`. This reuses the reviewed HTTPS and CA bootstrap path and follows the same repository-version policy as the other Debian tools. It adds no npm package, floating image reference, remote installer or new download channel.

The alternative of downloading Pi's preferred `fd` release separately would add another upstream artifact and integrity policy. A host-side installation would not reach the container and would make availability host-dependent. Neither is necessary for the observed command lookup.

### 2. Map `fdfind` to `fd` in the image, not in shell startup

In the same build layer, create `/usr/local/bin/fd` as a symbolic link to `/usr/bin/fdfind`. `/usr/local/bin` is already on the image `PATH` and remains readable and executable by arbitrary mapped UIDs. Creating the link without a force-overwrite option makes an unexpected path collision fail the build.

A shell alias, Bash function or interactive profile setting would not reliably be seen by Pi's executable lookup and would omit noninteractive shell uses. The symlink provides one ordinary executable for Pi, container shells and tools.

### 3. Cover the recipe, executable and original startup symptom separately

- Extend `tests/test_image_pins.py`'s required Debian toolset with `fd-find`, and add a recipe assertion for the exact `fdfind`-to-`fd` link. Include a missing-link mutation so package-only implementations cannot pass accidentally.
- Extend the existing runtime home/tool inventory check, `test_home_layout_tools_and_isolated_state`, to resolve `fd`, run `fd --version`, and use `fd` to find a known workspace fixture. This verifies the target of the link and basic execution as the mapped user under the read-only root filesystem.
- Extend `test_pi_tui_starts_and_quits_under_the_guard` to search both captured stderr and terminal output for the missing-`fd` diagnostic, after removing ANSI escape sequences from the terminal output, so that cursor or color codes cannot split the text. The existing offline TUI case, in both state modes, then proves the reported startup path without credentials or external model access. Existing restricted-environment tests continue to prove that `PI_OFFLINE=1` remains set in offline, mirror and provider sessions, so the offline case stands for all three.

These checks deliberately test different failure modes: a missing apt entry, a missing command mapping, a broken executable and a Pi startup regression.

### 4. State the rule in the wrapper's own capability

The requirement "Pi finds fd in the image" goes to `container-session`, beside "Pi session settings from the agent part", which sets `PI_OFFLINE=1`. It names `fd-find` and `fd` and does not restate a product requirement. `runtime-image` keeps the reference's text: "The runtime image provides the common toolset" requires the listed packages, and the Quartz image installs them plus `fd-find`.

**Alternatives:**

- Modifying the product requirement would need a `variant` entry in `openspec/reference-exceptions.json`, to be reviewed at every reference change of that requirement, for a rule only Pi needs.
- Adding `fd-find` to the family's common toolset would be a `hull-core` change adopted by every wrapper, for six images that do not use it.

### 5. Keep documentation and rollout within the existing maintenance model

- **README.** Add one sentence on `fd` to `agent/readme-notes.md` ("Pi session notes"): the image provides `fd` from Debian `fd-find`, so Pi needs no download in restricted sessions. Render `README.md` with the `hull-ref-22` renderer, from a disposable `hull-ref-22` checkout of `hull-core` under `.scratch/fix-quartz-fd-warning/`, and check it with `--check`. `docs/security.md` keeps the template's tool list.
- **Changelog.** Record the fix under `CHANGELOG.md`'s `## [Unreleased]`, in `Fixed`.
- **Validation record.** Add a dated `docs/validation.md` entry with actual evidence and any environment-limited checks.

Launcher help text needs no change, because it contains no tool inventory.

## Risks / Trade-offs

- **[The Debian package exposes `fdfind`, not `fd`]** → Mitigation: create the absolute symlink in the image and test both its recipe declaration and real invocation.
- **[The distribution `fd` version may differ from Pi's optional downloaded version]** → Mitigation: use the same Debian repository policy as the existing toolset and validate basic operation plus compatibility with the pinned Pi startup; do not claim parity with a separate upstream binary.
- **[The negative TUI assertion could pass without the diagnostic ever being searchable]** → Mitigation: the case keeps its assertions that the terminal output exceeds 1000 bytes and that stderr reports `network mode=offline`, and ANSI sequences are removed before the search. The user decided on 2026-12-24 not to add a control run against an image without `fd`.
- **[The changed image invalidates existing image identities and qualification evidence]** → Mitigation: treat this as expected maintenance, rebuild under explicit authorization and rerun setup or qualification before starting restricted sessions with the new image.
- **[A full runtime or network runner may be unavailable in the development session]** → Mitigation: run every supported check, record unavailable modes and their environmental reason in `docs/validation.md`, and leave host-specific runs as follow-up rather than counting them as passes.

## Migration Plan

1. Update the recipe and its credential-free tests.
2. In the session, build the image in an unrestricted session with `podman build`, passing the launcher's build arguments (`PI_VERSION` from `.version`), its `build-inputs-hash` label and the `build-ca` secret, because `--hull-build` refuses the session's TCP engine. Outside a session, `./test.sh` builds a disposable image through the wrapper.
3. Run the focused runtime and offline-TUI checks, followed by the available acceptance, lint and OpenSpec checks; record the results.
4. For an existing installation, rebuild with `HULL_QUARTZ_MAINTENANCE=1 ./hull-quartz.sh --hull-build` and rerun `./hull-quartz.sh --hull-setup` or the normal qualification flow, so that the protected installation and the new immutable image are qualified together. No persistent-state migration is needed.
5. **Rollback:** revert the `fd-find` package, symlink and related documentation, then rebuild and requalify under the same maintenance procedure. Restricted sessions keep their existing network and state behavior throughout.
