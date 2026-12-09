# Spec Delta

## MODIFIED Requirements

### Requirement: Image with the common toolset

The image SHALL be built on `docker.io/library/node:22-bookworm-slim` referenced by digest and SHALL provide Pi, the Podman client and the common toolset shared with the other wrappers, without a caller identity. OpenSpec SHALL NOT be installed in the image; it comes from the operator toolchain library. Its entrypoint SHALL run Pi.

#### Scenario: Common toolset

- **WHEN** the recipe is inspected
- **THEN** it installs `bash`, `bubblewrap`, `bzip2`, `ca-certificates`, `coreutils`, `curl`, `diffutils`, `file`, `findutils`, `gawk`, `git`, `grep`, `jq`, `less`, `nano`, `patch`, `podman`, `procps`, `python3`, `ripgrep`, `sed`, `tar`, `unzip`, `util-linux`, `xz-utils` and `zip`

#### Scenario: Tool inventory in a session

- **WHEN** a session runs as the mapped non-root user
- **THEN** each listed tool, `pi` and `podman` are available, with or without a session container engine
- **AND** `openspec` is absent unless an operator toolchain supplies it

### Requirement: Runtime image inputs are pinned

The recipe SHALL install the exact Pi version recorded in `.version` from the npm registry and SHALL NOT install OpenSpec or any other npm package. It SHALL reference the base image by digest. No floating tag, `latest` specifier, version range or remote install script SHALL select an image input. Sessions SHALL NOT change installed versions.

#### Scenario: Build uses recorded versions

- **WHEN** the image is built with `--hull-build`
- **THEN** `pi --version` reports exactly the recorded version
- **AND** `openspec` and `bun` are not installed by the recipe

#### Scenario: Unpinned input is rejected by tests

- **WHEN** the recipe uses a base without digest, an npm package without an exact version or with `@latest`, an OpenSpec install or version argument, a remote install script piped to a shell, or misses a toolset package
- **THEN** the credential-free unit suite fails

### Requirement: Version updates follow explicit maintenance

Documentation SHALL describe the update procedure:

- record the new Pi version in `.version` or the new base digest in the recipe;
- rebuild explicitly with `--hull-build`;
- rerun the credential-free and real-engine checks;
- record the tested versions with the date in the validation record.

OpenSpec updates belong to the `openspec-toolchain` kit, not to the image recipe.

#### Scenario: Maintainer updates Pi

- **WHEN** a maintainer follows the documented procedure to move to a new Pi release
- **THEN** the procedure requires the recorded version, an explicit rebuild, a rerun of the checks and a dated validation entry

### Requirement: Image package sources use verified HTTPS

The runtime image recipe SHALL fetch Debian packages only from `https://` sources, with TLS peer verification enabled for every fetch. The build SHALL NOT require outbound port 80 and SHALL NOT fall back to plain HTTP. The built image SHALL keep HTTPS Debian sources.

#### Scenario: Host blocks outbound port 80

- **WHEN** the runtime image is built under maintenance authorization on a host where outbound TCP 80 is blocked and HTTPS to the Debian, npm and container registries is reachable
- **THEN** the build completes and the image reports the recorded Pi version

#### Scenario: Built image keeps HTTPS sources

- **WHEN** a user inspects the Debian source configuration inside a container started from the runtime image
- **THEN** every Debian source URI uses `https://`

#### Scenario: Insecure transport is rejected by tests

- **WHEN** the recipe uses a plain-HTTP Debian source or disables apt TLS peer or host verification
- **THEN** the credential-free unit suite fails and names the violation

## ADDED Requirements

### Requirement: OpenSpec comes from the operator toolchain

The image SHALL contain no OpenSpec CLI, and a session SHALL gain `openspec` only from the read-only operator toolchain library. Its configuration SHALL persist as declared toolchain state, never in the host's `~/.config/openspec` shared directory.

#### Scenario: Image without OpenSpec

- **WHEN** the image pin suite or a real-engine inventory check inspects the runtime image
- **THEN** no `openspec` command or package marker is found

#### Scenario: Toolchain supplies OpenSpec in a session

- **WHEN** the operator adds the `openspec-toolchain` recipe and starts a session
- **THEN** `openspec` is available from `/toolchains` and its declared state directories persist between sessions
