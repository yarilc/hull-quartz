# Design

## Context

`hull-ref-13` is commit `48971b7` in `hull-core`. The plan produced by
`tools/propagate.py` lists eight reference changes in the tag range:
`add-project-egress-acls`, `align-openspec-toolchain-docs`, `expand-hull-help`,
`move-openspec-to-toolchain`, `prepare-hull-ref-13`, `trim-wrapper-readme-notes`,
`use-notmpcopyup-for-ephemeral-home` and
`use-powershell-toolchain-and-fix-pssa`. Two have no spec change, and the
reference-only capabilities are not in the wrapper's spec set. The deltas here
are the subset of the remaining changes that apply to this wrapper's existing
capabilities, adapted from `<P>` and `HULL_CORE_*` to `HULL_QUARTZ*` names.

## Goals / Non-Goals

**Goals:** copy the tagged shared files byte for byte; keep the wrapper-owned
changes reviewable in one adoption branch; make the main specs agree with the
adopted behavior before archival.

**Non-Goals:** changing shared code or the runner; adding reference-only
capabilities to this wrapper's specs; changing the pinned Pi version; pushing
the result.

## Decisions

- **D1. Propagation first.** `propagate.py` writes the shared files, manifest,
  tag references and rendered documents on `adopt-hull-ref-13`. Its dry run
  matched the reviewed plan exactly before `--apply`. Wrapper-owned edits follow
  on the same branch.
- **D2. Static help.** The `printf` output of `agent_help` is copied verbatim to
  `agent/help.txt` (LF, ASCII), the hook is deleted and `render_docs.py` renders
  `help/` from that text. The help suite checks that no wrapper still defines
  the hook.
- **D3. OpenSpec is a toolchain.** The image keeps Node.js for the Pi npm
  install (and the build-ca secret that npm needs) but installs no OpenSpec
  package. The image pin tests reject any OpenSpec marker; the real-engine
  inventory check asserts that `openspec` is absent.
- **D4. Versioned evidence.** `docs/validation.md` gets a dated entry with the
  checklist map digest `1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`,
  one row per command, and the three follow-ups marked pending.

## Risks / Trade-offs

- [The images are absent from the sandbox engine] → The five runner modes are
  recorded as unavailable in the working session, not as change-caused failures.
- [A stale hand-written list survives propagation] → The plan's `review:` lines
  were checked after `--apply`; only lists made stale by this adoption were
  edited.
- [OpenSpec users lose the CLI after an image rebuild] → A breaking CHANGELOG
  note and the rendered README and toolchain guide point to the
  `openspec-toolchain` kit and to toolchain state.
