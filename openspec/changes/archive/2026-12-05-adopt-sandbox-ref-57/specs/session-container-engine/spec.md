# Spec Delta

## MODIFIED Requirements

### Requirement: Fixed engine hardening exceptions
The engine container SHALL run as an unprivileged user after its startup step. Over the standard policy it SHALL relax only what nested containers and image operations need:
- the user-namespace helper capabilities;
- the chroot capability, for layer extraction and builds;
- the FUSE and TUN devices;
- an unmasked procfs;
- disabled SELinux labelling, including explicit `label = false` in the engine image's `containers.conf`;
- `sethostname` and `setdomainname` over the host's default seccomp profile;
- the startup step that delegates its cgroup subtree.

The wrapper SHALL NOT widen these for a nested tool.

#### Scenario: Engine container inspected
- **WHEN** an engine container is inspected
- **THEN** its configured user, capabilities, devices, masks, labels and seccomp profile match exactly the documented exceptions, and its running processes run as the engine user with the ownership-change capability only in their bounding set

#### Scenario: Engine container configuration disables nested SELinux labeling
- **WHEN** the session engine image's `containers.conf` is inspected
- **THEN** it sets `label = false` under `[containers]` alongside `log_driver = "k8s-file"`, while keeping rootless private namespace defaults

#### Scenario: Image operations in a session
- **WHEN** a session builds an image with a `RUN` step, or loads an image whose layers its engine does not have
- **THEN** the operation succeeds within these exceptions

#### Scenario: Tool needs more
- **WHEN** a nested tool fails because it needs a privilege outside these exceptions
- **THEN** the wrapper adds nothing, and the limitation is recorded in the validation record

### Requirement: Engine containment is qualified
Restricted local qualification SHALL include engine containment checks (no route outside the session, private procfs and UTS for nested containers, read-only image store, no secrets, workspace-only mounts, unwritable engine cgroup root limit files, and nested cgroups below the engine's on eligible engines). A restricted session SHALL NOT start an engine on an installation whose current qualification lacks them.

#### Scenario: Qualified installation
- **WHEN** qualification runs on an installation with the engine image
- **THEN** the report records the engine containment results and the engine's eligibility, bound to the engine image identity

#### Scenario: Qualification without engine checks
- **WHEN** a restricted session would start an engine and the installation's qualification predates the engine checks or failed them
- **THEN** the managed bootstrap requires a successful fixed gate including engine containment before starting Pi, if the installed engine prerequisites are eligible
- **AND** missing or ineligible prerequisites, a failed gate, or a direct manual launch lacking matching evidence stops before Pi startup

#### Scenario: Ineligible engine host
- **WHEN** qualification runs where the engine is ineligible
- **THEN** the report records the engine as ineligible, the delegation check is not required, and the other engine checks still apply
