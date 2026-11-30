# Design

## Context

Pi's manifest pins `sandbox-ref-36` at `ce2c9d28873838a4ac541da34edaf7d8b5264be4`. The target `sandbox-ref-37` resolves to `be3756828e78aef03770ad8ad9d273051bfe2311`. A read-only propagation dry run against a disposable clone of Pi's `main` found 33 shared updates, 10 additions and zero removals. Pi's thin PowerShell entry and `.gitattributes` already match the tagged reference.

The working session reaches rootless Podman on the WSL2 machine. The Pi runtime and guard toolchain image tags were absent from the image inventory during proposal. The apply phase can use the images and fixtures available in that session and records any missing prerequisites.

## Goals / Non-Goals

Pi owns its runtime build recipe, agent hooks, wrapper-specific test fixtures and operator documentation. The reference owns the shared code, transport and mirror validators. Pi 1.5.2 and OpenSpec 2.0.0 are the inputs for this adoption. Authenticated dependency upstreams are a roadmap item.

## Decisions

1. **Use the tagged propagation tool.** Preserve the planning artifacts while preparing the clean checkout required by `tools/propagate.py`. Use the tool to produce the adoption branch and byte-identical shared files, then restore the artifacts on that branch. Verify against the tag and its manifest. Keep the existing Pi scenarios when applying the deltas, including the provider default, the four API-key profiles, Pi's state and npm cache behavior and the session engine capability label.
2. **Keep selection and upstream trust in the host-managed release.** The launcher's `PI_CONTAINER_NETWORK` and managed preferences select the effective mode. The shared code snapshots protected profiles selected through operator defaults, workspace names and eligible default toolchains. Mirror-only mode serves approved reads through the loopback endpoint. Provider mode can carry those reads together with exact-destination CONNECT through the same guarded transport. Pi keeps its fixed restricted environment settings in all three restricted modes. An existing Pi offline requirement forbids API-key forwarding even through `PI_CONTAINER_ENV_VARS`, while the shared launcher in both tags permits explicit forwarding by name outside provider mode. That baseline discrepancy is separate from the mirror contract, which specifies no automatic key forwarding and permits explicit name-based forwarding. Mirror upstream requests remain credential-free regardless of the application's environment.
3. **Add the revision module to the explicit build inputs.** Copy `network/revisions.py` alongside `relay.py` and `mux.py` in Pi's `Containerfile`. Allow the three files under a recursive network exclusion in `.containerignore` so unknown descendants stay out. Declare `network/revisions.py` through the existing `agent_build_inputs` output of Pi's build hook because the tagged core hashes the relay and mux by default. Assert the existing image becomes stale after the revision input changes. Use the existing full-context acceptance fixture to verify the six allowed files and keep the proxy and compiled guard out of the runtime context.
4. **Adapt Pi's acceptance fixtures to the tagged setup and transport.** Include `setup/mirrors.py` and the catalog in synthetic installations that run the real launcher. Exercise mirror setup acknowledgement and refusal, the saved-mode matrix, and an empty managed Bash override selecting provider. Include the mirror and profile modules in the shared runner. Extend the Pi wrapper smoke cases for mirror launch, preservation of native arguments and fixed optional-traffic settings, and no automatic API key or inherited host proxy. Preserve the provider tests and use their existing credential-free fixture. Change stale readiness fixtures to introduce a real protocol or TLS binding mismatch under the tagged revisions.
5. **Use the current Podman Machine working session for acceptance.** Run the applicable propagation checks and a credential-free mirror smoke when its prerequisites are available. Verify read-only allow and deny cases using the reference fixtures. Exercise nested RPM reads with signature checks when the installed systemd toolchains and session engine are accessible. Record actual outcomes and unavailable checks in `docs/validation.md`, retain historic evidence and update Pi's parity row. Host-specific adoption and mirror validators are follow-up after closure.

## Risks / Trade-offs

- **Mixed component generations fail restricted startup.** Mux protocol 2 and guard revision `abi3-seccomp-mux-v2` require matching prepared components and qualification. Setup stages and qualifies a candidate before changing the active release.
- **Runtime or lint prerequisites may be unavailable inside the working session.** Use private executable test storage on the workspace mount or a private executable container mount. Run the supported synthetic checks and record the reason for any environmental exclusion.
- **Approved upstreams see request paths and timing.** Document that the application uses a confined loopback service and the trusted mirror connects to configured upstreams over verified HTTPS. Keep the distinct provider CONNECT disclosure and describe offline as the mode with no external channel.

## Migration Plan

After installing the adoption, rerun `pi-container --container-setup` or `pi-container.ps1 --container-setup` on Windows and approve the prepared image refresh. Setup retains the previous active release if candidate preparation or qualification fails. To roll back an activated release, use setup from the prior known-good checkout to restore matching images and qualification together. After closure, verify the refreshed installations using the reference's adoption, Windows and mirror validators.
