# Design

## Context

Pi's manifest pins `sandbox-ref-38` at `8f5495a6a12b4698e106ebdf0103dafed30811a4`. The target is `sandbox-ref-57` at `f09d90b3e4d3a397a811429db69a77bbf476b805`. The old commit is present and is an ancestor of the target. The original `sandbox-ref-38` tag is missing from the current reference checkout.

A read-only propagation dry run against Pi succeeded from a disposable reference clone. The temporary clone used a lightweight `sandbox-ref-38` alias at the exact manifest commit. The dry run selected 43 modifications, 5 additions and 12 removals in the shared copy, with no excluded shared files, plus the reference manifest and seven generated guides. It flagged the missing Bash Darwin dispatch, the old runner modes and the wrapper-owned fixture review.

## Goals / Non-Goals

**Goals**

- Keep Pi's shared copy aligned byte for byte with the tagged reference while integrating the new desktop launch paths.
- Verify Pi-specific setup, provider policy selection and qualification with the final shared baseline.

**Non-Goals**

- Pi CLI or base-image upgrades, provider allowlist expansion, automatic transfer of old guest credentials, and cross-repository parity rollout.

## Decisions

1. **Adopt in one jump.** Run the tagged propagation tool against the exact two commits, using an isolated reference clone with the verified old pin if the historical tag is still absent. This preserves the assumptions in the manifest and the propagation checks with no dependency on recreating the historical tag in the primary reference checkout.
2. **Keep Pi-specific settings in the wrapper.** The shared implementation reads `agent/profile.json` and the existing four provider methods. Pi has no approval layer, so its accepted `PI_CONTAINER_YOLO` compatibility flag has no approval effect. Take the Darwin dispatch from the tagged reference and resolve Pi's copy inventories, host paths and setup fixtures in wrapper-owned files.
3. **Use protected guest runtime and host-backed desktop data.** Active releases, images and built toolchains stay inside the guest. The wrapper validates the desktop host root before accepting Pi configuration, state, shared `.agents`, preferences, mirrors and saved recipes from it. Existing installations can be refreshed through setup's candidate activation checks.
4. **Use release-batched verification.** The reference release evidence covers shared fixture suites. Pi runs the checklist-selected host tests and its own setup, qualification, wrapper, default runtime and network modes. Port the fixture installation to `SHARED_CODE`; keep Pi-specific runtime cases and use distinct workspace names, scoped cleanup and executable engine-visible scratch space.

## Risks / Trade-offs

- A stopped, missing or conflicting Podman Machine changes desktop setup and launch behavior. Provide new-machine setup, stop-conflicting-machine guidance and recovery instructions in the generated and operator guides.
- Stale protected installations and removed catalogs can require operator action. Document setup refresh and explicit recipe/profile paths, including recovery after a machine recreation.
- The session may lack an eligible engine or prepared images. Run all supported checks, record exact preflight failures, and use provider and probe simulations for covered behavior. Live desktop and native-host validation remains a follow-up.

## Migration Plan

1. On Apple Silicon or Windows, stop a conflicting Podman Machine and run the relevant setup or Windows install entry to prepare `sandboxes`.
2. Restore explicit profile/recipe files as needed and prepare Pi credentials under the validated host-backed configuration directory. Keep any credentials in the previous guest under operator control.
3. On existing native Linux installations, refresh the protected release with basic or advanced setup and verify the elected mode before use. A failed candidate leaves the prior active release in place.
