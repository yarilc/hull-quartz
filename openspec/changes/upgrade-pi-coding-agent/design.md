# Design

## Context

The wrapper owns its CLI inputs, provider policy and evidence. The existing narrower traffic policy covers the unified `pi` profile. Upgrading the CLI also changes the build and qualification identity. See `proposal.md` for the affected input.

## Goals / Non-Goals

**Goals**

- Select and verify an admitted release of Pi Coding Agent.
- Preserve the existing acceptance contracts that the updated input serves.

**Non-Goals**

- Unrelated pin changes or publication outside the existing release procedure.

## Decisions

1. **Admission and evidence.** Use the family update admission policy in `hull-core/docs/propagation.md` before editing the pin. The December 19 availability check is a baseline for review. Record the check time, source publication times, any exclusions, package and advisory findings, and the decision in the owning repository's `docs/validation.md`. Confirm matching npm and release artifacts and the Node.js `>=22.19.0` requirement. Review 1.9.0, 1.9.1 and 1.10.0. Late extension tool registration and the Radius provider are the relevant changes.
2. **Update scope.** Compare the provider catalog, approved hosts and forwarded variables with the current unified profile. Document extension compatibility and treat the Radius endpoint as outside the approved profile unless separately justified. Use the existing pin and policy sources as the source of truth for version checks.
3. **Integration and rollout.** Use the wrapper's existing image maintenance flow. Refresh version-bound setup evidence after a rebuild and distinguish session checks from the later host follow-up.

## Risks / Trade-offs

- A new host, runtime requirement or regression can invalidate the qualification evidence → keep the old pin when compatibility cannot be established, or revise the scope with a reviewed spec delta before allowing new traffic.

## Migration Plan

1. Verify the source and artifact identity before selecting the candidate.
2. Stage the scoped changes and run the applicable session checks before treating the candidate as usable.
3. If validation finds a regression, retain the previous pin and record the failure. If a candidate image or kit was already installed for a smoke run, revert to the last verified installation through its existing rollback or registration procedure.

## Upstream Sources

- [Pi 1.10.0 release](https://github.com/earendil-works/pi/releases/tag/v1.10.0) and [npm metadata](https://registry.npmjs.org/@earendil-works%2Fpi-coding-agent)
