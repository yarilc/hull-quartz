# Spec Delta

## ADDED Requirements

### Requirement: Pi finds fd in the image

The runtime image SHALL install the Debian package `fd-find` and provide its command as `fd` on `PATH`, so that Pi finds `fd` without a download in every network mode.

#### Scenario: fd in a session

- **WHEN** a session runs `fd --version` as the mapped non-root user
- **THEN** `fd` reports its version and exits with status 0

#### Scenario: Offline Pi startup

- **WHEN** the Pi TUI starts in an offline session, which sets `PI_OFFLINE=1`
- **THEN** Pi prints no diagnostic that `fd` is missing
