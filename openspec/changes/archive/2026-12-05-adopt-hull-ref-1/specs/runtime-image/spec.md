# Spec Delta

## MODIFIED Requirements

### Requirement: Runtime image inputs are pinned

The recipe SHALL install the exact Pi version recorded in `.version` and an exact `@fission-ai/openspec` version, both recorded in the repository and installed from the npm registry. It SHALL reference the base image by digest. No floating tag, `latest` specifier, version range or remote install script SHALL select an image input. Sessions SHALL NOT change installed versions.

#### Scenario: Build uses recorded versions

- **WHEN** the image is built with `--hull-build`
- **THEN** `pi --version` and `openspec --version` report exactly the recorded versions
- **AND** `bun` is not installed

#### Scenario: Unpinned input is rejected by tests

- **WHEN** the recipe uses a base without digest, an npm package without exact version or with `@latest`, a remote install script piped to a shell, or misses a toolset package
- **THEN** the credential-free unit suite fails

### Requirement: Version updates follow explicit maintenance

Documentation SHALL describe the update procedure:

- record the new Pi version in `.version`, or the new OpenSpec version or base digest in the recipe;
- rebuild explicitly with `--hull-build`;
- rerun the credential-free and real-engine checks;
- record the tested versions with the date in the validation record.

#### Scenario: Maintainer updates Pi

- **WHEN** a maintainer follows the documented procedure to move to a new Pi release
- **THEN** the procedure requires the recorded version, an explicit rebuild, a rerun of the checks and a dated validation entry

### Requirement: Default-deny build context

The effective Podman build context MUST allow only the root `Containerfile`, `.containerignore` and `.version`, plus `network/relay.py`, `network/mux.py` and `network/revisions.py`, which the image copies to `/opt/hull-egress/`. The image SHALL NOT contain the guard. Unknown files, nested lookalikes, repository metadata, local state and credentials MUST be excluded.

#### Scenario: Probe context contents

- **WHEN** a disposable build context includes unknown root files, nested recipe names and synthetic credentials
- **THEN** a build that copies the whole context sees only the six allowed files

#### Scenario: Runtime relay imports its tagged revision

- **WHEN** the built runtime image loads the relay modules under `/opt/hull-egress/`
- **THEN** the mux resolves its local revision import from the image

### Requirement: Proxy image acquisition requires maintenance and a digest

Mirror and provider modes SHALL use the immutable egress proxy image named by `HULL_QUARTZ_EGRESS_IMAGE`. An absent proxy image SHALL be pulled only with exact `HULL_QUARTZ_MAINTENANCE=1` and only when the reference is pinned by digest. Otherwise startup SHALL fail with maintenance guidance before agent execution.

#### Scenario: Proxy image absent without authorization

- **WHEN** the proxy image is absent and maintenance is not authorized or the reference has no digest
- **THEN** startup fails without pulling and names the required operator action

### Requirement: Package-source trust bootstrap uses pinned inputs and opt-in host CA
Before Debian `ca-certificates` is installed, the recipe SHALL verify HTTPS package fetches with roots from the digest-pinned base image, plus the operator's selected CA bundle only when host CA trust is enabled. It SHALL add no image, digest or download input. It SHALL remove the bootstrap bundle in the same build step, and the built image SHALL contain Debian `ca-certificates`.

#### Scenario: No bootstrap residue
- **WHEN** a user lists the bootstrap bundle path inside a container started from the runtime image
- **THEN** the file does not exist
- **AND** the Debian `ca-certificates` package is installed

#### Scenario: Host CA trust disabled
- **WHEN** setup or `--hull-build` builds the runtime image with host CA trust disabled
- **THEN** the build receives no host CA bundle and verifies only against the base image's roots

#### Scenario: TLS-intercepting network with host CA trust
- **WHEN** setup or `--hull-build` builds the runtime image with host CA trust enabled and a CA bundle that includes the network's interception CA
- **THEN** the build receives that bundle only as a build secret, the HTTPS package fetches verify against it, and the build completes

#### Scenario: Host CA bundle is not persisted
- **WHEN** a user searches a container started from an image built with host CA trust enabled
- **THEN** neither the bootstrap bundle nor the build secret is present in the image

### Requirement: Separate runtime and session engine images

Pi's runtime image (`localhost/hull-quartz:latest`, built from `Containerfile`) and its session container engine image (`localhost/hull-quartz-engine:latest`, built from `launcher/engine/Containerfile` by guided setup) SHALL remain separate images with distinct inputs and lifecycles. Runtime builds (`--hull-build`) SHALL remain independent of the session engine image.

#### Scenario: Derived engine image name

- **WHEN** guided setup prepares the session container engine for Pi's profile (`images.agent = localhost/hull-quartz`)
- **THEN** setup builds and records `localhost/hull-quartz-engine:latest` without modifying `localhost/hull-quartz:latest`
