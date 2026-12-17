# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability in hull-quartz, please report it
privately by opening a GitHub Security Advisory at:

[Open a private security advisory](https://github.com/yarilc/hull-quartz/security/advisories/new)

**Do not report security vulnerabilities via public GitHub issues.**

You should receive a response within 48 hours. If you don't, please follow
up to ensure the message was received.

## Scope

This security policy covers:

- The `hull-quartz.sh` wrapper script
- The `Containerfile` (container image definition)
- The build and runtime behavior of the containerized Pi agent

Issues in the upstream `@earendil-works/pi-coding-agent` package or Podman
itself should be reported to their respective projects.

## Known Security Considerations

### API Keys

API keys are passed to the container via environment variables. Keys are
forwarded by name (`-e KEY`) to avoid placing secret values on the process
command line. However, the following exposure surfaces exist:

- **Container `/proc`:** Processes with appropriate access to the agent environment
  can extract keys; untrusted code running as the same user shares its authority.
- **`podman inspect`:** The environment variables are visible in
  `podman inspect <container>` output on the host.
- **Host process list:** While keys are not on argv, they remain in the
  podman process's environment block, accessible to the host root user
  via `/proc/<pid>/environ`.
- **Diagnostics:** keys are forwarded by name only (`--env KEY`, never
  `--env KEY=value`), so their values never appear in wrapper diagnostics.

Provider sessions receive only the selected profile's key. Provider keys are
forwarded automatically only in provider mode. Mirror upstream requests carry
no client credentials.

**Recommendations:**

- Use API keys with usage limits and minimal permissions
- Rotate keys regularly
- Consider using `podman secret` for production deployments
- Do not use this tool on shared/multi-tenant systems without additional
  secret management

### Container Privileges

Pi runs as the caller's numeric UID/GID with keep-id, a read-only root
filesystem, all capabilities dropped without additions, no-new-privileges,
and configurable resource limits. Every build/session requires a verified
Linux rootless launch engine; the old PI_ALLOW_ROOTFUL bypass is removed.
Local and explicit same-host absolute Unix engines are supported; named,
TCP/SSH, and implicit remote connections are rejected. Complete engine
responses are validated before image operations.

Writable state must be physically resolved, caller-owned, accessible, and
private (no group/other permissions). Missing state is created privately;
existing invalid state is rejected without chmod/chown or credential import.
Read-only state needs existing readable/traversable directories; the wrapper
does not enforce their ownership/privacy, so confidentiality remains the
caller's responsibility. Prefer native Linux storage enforcing Unix modes.

Temporary stores are explicit, bounded, nosuid/nodev/noexec: /tmp 128 MiB,
/var/tmp 64 MiB and /run 32 MiB (not writable by the session user) are RAM
`tmpfs` mounts. The shared-state and read-only-state home is a fresh
per-session directory on native Linux guest scratch storage, and `/hull-scratch`
is an executable per-session scratch directory there. None of them persists
after the session. `/hull-cache` (`noexec`) persists per project and state
scope on native guest storage; in isolated mode `/hull-home/.npm` and
`/hull-home/.cache` are backed by that project cache, never by the state
directory.

### Persistent Compromise via Extensions and Skills ⚠️

The directory `~/.pi` (which contains Pi extensions at
`~/.pi/agent/extensions/`) is **mounted read-write** by default. Global skills
in `~/.agents` are not mounted unless `HULL_QUARTZ_AGENTS_DIR` is exactly `1`,
and then only read-only.

This creates a **persistence vector**: a prompt-injected or compromised
agent can write a malicious Pi extension into this directory.
Because these directories survive container rebuilds and image removal,
the malicious code will be loaded on **all future Pi invocations** — both
inside the container and, critically, when running `pi` natively on the
host without the container.

**Impact:** A one-time container compromise becomes a durable host-side
code execution path. The same attack surface exists for any file in
`~/.pi/` that Pi loads at startup, including `settings.json` and
session files.

**Mitigations:**

- Set `HULL_QUARTZ_READONLY_STATE=1` to mount `~/.pi` **read-only** when
  working with untrusted prompts or projects. This prevents the agent from
  writing any files into this directory.
- Leave `HULL_QUARTZ_AGENTS_DIR` unset unless the session needs the global
  skills; even then they stay read-only.
- Treat the agent as trusted with everything it can read and write. Do not
  expose it to untrusted content without read-only config.
- Be aware that extensions in `~/.pi/agent/extensions/` have full access to
  Pi's internal APIs and can read/write any file the user can.

### Network Egress and Data Exfiltration (Primary Residual Risk)

In `unrestricted` mode the container has **unrestricted outbound network
access**, and it mounts `~/.pi` (which contains `~/.pi/agent/auth.json` auth tokens) and the
current project directory read-write. The AI agent runs as the mapped caller with read access to all of this.

This means a **prompt-injected or misbehaving agent could read auth tokens or
project source and transmit them to an arbitrary endpoint.** The filesystem
and capability hardening does not mitigate this, because the agent legitimately
has read access and unrestricted egress.

**Recommendations:**

- Treat the agent as trusted with everything it can read and reach over the
  network. Do not run it on projects containing secrets you would not give it.
- Use `provider` for the selected provider profile and approved dependency
  reads, `mirror` for approved dependency reads only, or `offline` to block
  external egress. The native guard and trusted service enforce these modes.
  Approved mirror upstreams can see allowed request paths and timing.
- Remote inference sends prompts and selected context to the configured provider.
  See [the provider network contract](docs/network-contract.md#remote-inference-and-data-confidentiality).
- Be cautious with untrusted project content or untrusted prompts.

### Host Git Config Exposure

The file `~/.gitconfig` is never mounted. The former `HULL_QUARTZ_GITCONFIG`
opt-in was removed and has no effect. Git configurations routinely contain:

- Credential helper invocations (`credential.helper`)
- URL-based authentication tokens (`[url "https://token@github.com/"]`)
- `includePath` directives pointing at other host files
- Signing keys references (`user.signingkey`)

Keeping it out of the session means a compromised agent cannot read those
credentials.

**Mitigations:**

- Keep a repository's Git identity (`user.name`, `user.email`) in its
  `.git/config`, which the workspace mount provides.
- Keep `HULL_QUARTZ_NETWORK=offline` when working with untrusted content.

### Sensitive Working Directories

The physical workspace is mounted at the same absolute path and used as
workdir. No automatic :z/:Z relabeling or host policy bypass is performed.
SELinux denials require explicit host policy/permission inspection. The
sensitive-workspace guard compares physical paths and rejects /, the caller's
home, /home, /root, /etc, /usr, /var, /bin, /sbin, /lib, /lib64, /boot, /opt,
/srv, /mnt, /media, /proc, /sys, /dev, /run, /tmp and /mnt/<letter> drive
roots, and on a drive mount the Windows `Users`, profile, `Documents`,
`OneDrive`, `Windows`, `Program Files` and `ProgramData` folders and anything
inside the profile's `AppData`, in any letter case, unless exactly
`HULL_QUARTZ_ALLOW_UNSAFE_WORKSPACE=1` is set. Worktree mode applies
the guard to the immediate parent it exposes. That explicit mode permits
read/write access to siblings in the whole parent while retaining the
original workdir. Always use a suitably narrow project directory.

### No Tool-Approval Layer

Pi runs its tools without approval prompts, so the container is the only
boundary around them. `HULL_QUARTZ_YOLO` exists for setup and future Pi
releases; enabling it changes nothing and prints a notice. Pi's `--approve`
option trusts project-local files for a run; it does not approve tools.
Combine `HULL_QUARTZ_NETWORK=offline`, `HULL_QUARTZ_READONLY_STATE=1` and narrow
workspaces for untrusted tasks.

### Resource Budgets

Every session has validated memory, CPU and process budgets
(`HULL_QUARTZ_MEMORY_LIMIT`, `HULL_QUARTZ_CPU_LIMIT`,
`HULL_QUARTZ_PIDS_LIMIT`; defaults 4g, 2 and 512). Each budget is enforced
only when the rootless engine delegates its cgroup v2 controller, which needs
the `systemd` cgroup manager; with `cgroupfs`, as on a Podman machine on
Windows, no controller counts as delegated. Without the `pids` controller, the
process budget falls back to a per-container process rlimit set by the
container's first process (never `--ulimit nproc`) on Linux 5.14 or later. A
budget without a mechanism stays unenforced, and every launch prints a notice
for it. The wrapper inspects the created container and starts it only when
every enforced budget equals its value and no unenforced one is present.
Budgets do not bound workspace or state storage growth.

### Host Podman Delegation Removed and Session Container Engine

Host Podman socket delegation (`HULL_QUARTZ_PODMAN=1`,
`HULL_QUARTZ_PODMAN_SOCKET`) is removed in every mode. Exact
`HULL_QUARTZ_PODMAN=1` stops every launch and build-only operation before
engine queries with migration guidance pointing to image toolchains; other
values and `HULL_QUARTZ_PODMAN_SOCKET` are ignored, and no host Podman socket
is ever mounted. Without image toolchains in the library, both `CONTAINER_HOST`
and `DOCKER_HOST` are unset in every session.

When the enabled toolchain library holds at least one image toolchain, the
session gets a private, session-owned rootless Podman engine
(`localhost/hull-quartz-engine:latest`) reachable only on loopback TCP
(`CONTAINER_HOST=tcp://127.0.0.1:2375` and `DOCKER_HOST`) inside the session's
own network namespace. The engine shares the session's network boundary:
offline blocks external egress, mirror permits approved dependency reads, and
provider also permits approved CONNECT destinations. The engine mounts only the
session workspace and the library's read-only image store (`.images`), carries
no secrets or state mounts, and is removed with its writable storage when the
session ends. Its fixed hardening exceptions are limited to `SETUID`, `SETGID`,
`SYS_CHROOT`, and startup-only `CHOWN` (declared in
`io.containers.capabilities`), `/dev/net/tun` (no FUSE device), unmasked
procfs, disabled SELinux labelling, and a derived seccomp profile adding
`sethostname` and `setdomainname`; after delegating its cgroup subtree on
eligible hosts, all running engine processes execute as the unprivileged
`podman` user. Because a session joining the engine's network namespace
receives a read-only bind-mount of host `/sys` from Podman, host interface
names appear in `/sys/class/net` while the network namespace retains only
loopback (`/proc/net/dev`).

### Owned Cleanup and Residual Resources

Only the invocation's verified full CID from private bookkeeping authorizes
removal; no container is deleted by reusable name or prefix. TERM/INT/HUP
preserve the first interruption status (143/130/129); application exit codes,
including 125, survive cleanup errors. A signal starts shutdown at once, also
during creation, and shutdown ends within one 20-second deadline: 5 seconds of
grace after the forwarded signal, then forced removal; each shutdown engine
call is bounded by the time left, and local clients are terminated and reaped
within the deadline. Interrupted creation is recovered through the validated
CID record, the create output and the session ownership label. Repeated
signals cannot renew the deadline.

Unknown/malformed IDs, unresponsive engines, SIGKILL, and delayed server
results may leave resources requiring explicit engine inspection. Local
client cancellation is not server cancellation. Diagnostics report owned IDs
or unresolved creation rather than attempting wider deletion.

### Supply Chain

Every image input is pinned: the base image `node:22-bookworm-slim` by
digest and `@earendil-works/pi-coding-agent` at the version in `.version`.
OpenSpec is not an image input: it comes from the operator toolchain library
that registers the standalone kit when needed. npm verifies each package's
registry integrity; no remote install script is piped to a shell, and
`tests/test_image_pins.py` rejects floating inputs. A stale image is never
rebuilt silently. A pinned input changes only through an explicit update; see
"Updating pinned image inputs" in README.md for the procedure.
