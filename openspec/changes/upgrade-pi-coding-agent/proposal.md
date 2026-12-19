# Proposal

## Why

`hull-quartz` pins Pi Coding Agent 1.8.0. Upstream has published newer Linux releases that can be taken once the admission and provider compatibility evidence is current.

## What Changes

- Move Pi Coding Agent from `1.8.0` to 1.10.0, subject to the update admission policy.
- Update `.version`, passed to `PI_VERSION` by `agent/launcher.sh`. Bind the selected CLI, evidence and revision to `agent/policies/default.json` and refresh the wrapper's current notes, changelog and parity record.
- Link the wrapper's existing pinned-input procedure to the family admission policy.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Existing requirements cover the maintenance change.

## Impact

- Affected repository — `hull-quartz`. The wrapper owns its CLI inputs, provider policy and evidence. The existing narrower traffic policy covers the unified `pi` profile. Upgrading the CLI also changes the build and qualification identity.
- On an authorized operator host, perform the maintenance rebuild and setup or qualification as applicable, and record authenticated and interactive behavior separately. Sync the wrapper-owned parity row using the family procedure.
