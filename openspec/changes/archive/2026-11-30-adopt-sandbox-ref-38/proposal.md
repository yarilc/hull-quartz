# Proposal

## Why

Pi ships the shared sandbox from `sandbox-ref-37` (`be37568`). Reference tag `sandbox-ref-38` (`8f5495a`) fixes public Go dependency mirroring, adds reviewed opt-in language mirror profiles and connects the language toolchain recipes to the mirror. Without it, `go get` with `GOSUMDB=sum.golang.org` fails closed through `https://proxy.golang.org/`, which returns HTTP `404` for `/sumdb/sum.golang.org/supported`. Go's parent-prefix discovery probes also receive HTTP `403` under narrow `module_prefixes`, and a Pi installation rejects any Go profile that declares the new `sumdb` field.

## What Changes

- Propagate the byte-for-byte shared delta from `sandbox-ref-37` to `sandbox-ref-38` with the reference's `tools/propagate.py`. The dry run on Pi's clean `main` reports 13 modified and 4 added files under `network/`, `setup/` and `tests/`, with zero removals and nothing left unadopted.
- Move the `tests/test_reference_copy.py` manifest to `sandbox-ref-38` (`8f5495a6a12b4698e106ebdf0103dafed30811a4`). The same tool also updates the current-state tag references:
  - `README.md` (2);
  - `AGENTS.md` (1);
  - `CONTRIBUTING.md` (1);
  - `docs/setup.md` (2);
  - `docs/network-contract.md` (3, keeping 11 historical references).
- Bring the following to Pi:
  - an optional verified HTTPS `sumdb` origin on Go upstreams, with a local HTTP `200` for `/sumdb/sum.golang.org/supported`;
  - local HTTP `404` answers to Go strict-ancestor `@v/list` and `@latest` probes;
  - dual-origin `--container-mirror verify`;
  - four opt-in public catalog profiles: `maven-central`, `pypi`, `npm` and `crates-io`;
  - silent omission of uninstalled profile names that only toolchain `registries` declare;
  - mirror-aware `registries` and notes in the five language recipes;
  - mirror client guidance in `/toolchains/toolchains.md`;
  - registries and notes printed after `--container-toolchain add`.
- Update Pi's operator documentation:
  - `docs/setup.md` (Dependency mirror profiles): Go `sumdb` with a sample profile, the new catalog profiles, the `registries` warning rule and refreshing installed catalog toolchains;
  - `README.md`: the new catalog profiles in "Dependency mirror", an upgrade note for `sandbox-ref-38`, and the language recipes' `registries` and printed guidance in "Managing the library";
  - `docs/network-contract.md` (Dependency routes): the Go checksum database origin as part of the protected profile;
  - `CHANGELOG.md`: an `[Unreleased]` entry for the adoption.
- Record the adoption in `docs/validation.md` and in Pi's parity row of `docs/network-contract.md`.
- Keep the reference-only mirror validators and their `mirror-validation` spec in `sandbox-container`.
- Keep Pi's existing behavior:
  - the `provider` default and the four API-key profiles;
  - the protected `PI_OFFLINE`, `PI_SKIP_VERSION_CHECK` and `PI_TELEMETRY` values, the npm cache and the opt-in gitconfig mount;
  - the `PI_CONTAINER_*` variables;
  - the Pi 1.5.2 and OpenSpec 2.0.0 pins;
  - the six-file runtime build context, the runner and the wrapper tests.

## Capabilities

### New Capabilities

_(none)_

### Modified Capabilities

- `dependency-mirror`:
  - the four opt-in public language catalog profiles;
  - an optional Go `sumdb` origin and its dual-origin verification;
  - the local `supported` answer and verified forwarding of `latest`, `lookup` and `tile`;
  - local `404` answers to strict-ancestor Go discovery probes;
  - silent omission of uninstalled names declared only by toolchain `registries`.
- `toolchain-library`:
  - mirror client guidance in `toolchains.md`;
  - matching `registries` and mirror notes in the `go`, `maven3.9`, `python3.13`, `node24` and `rust` catalog recipes;
  - declared `registries` and notes printed after `--container-toolchain add`.

## Impact

- **Shared files:** 13 modified and 4 added, copied byte for byte from `sandbox-container` at `sandbox-ref-38`. A shared defect pauses the adoption for a fix in `sandbox-container` under a new tag.
- **Pi files:**
  - `tests/test_reference_copy.py`;
  - `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `docs/setup.md`, `docs/network-contract.md` and `docs/validation.md`;
  - the `dependency-mirror` and `toolchain-library` specs.

  These stay unchanged: the `Containerfile`, `.containerignore`, `.version`, `agent/`, `tests/run-runtime.sh` and the Pi test modules.
- **Operators:** the runtime image's build inputs do not change, so it stays fresh. The egress proxy image embeds `network/mirror.py` and `network/mirror_policy.py`, and qualification digests them. After updating, rerun `--container-setup` (or `--container-install` and `--container-setup` on Windows) and approve the prepared image refresh. Already installed catalog toolchains keep their old notes until `--container-toolchain add <name>` reinstalls them.
- **Validation:** the working session runs the host and containerized unit suites. The runner modes named by the checklist need `localhost/pi-container:latest` and `localhost/pi-guard-toolchain:development`, which the session's image store lacks. These checks run after closure on WSL, native Linux and Windows:
  - those runner modes;
  - `tools/adoption-run.sh`;
  - `tools/mirror-validate.{sh,ps1}`, with the live `go get` check.
