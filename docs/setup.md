# Interactive sandbox setup

The durable contract is [container-setup](../openspec/specs/container-setup/spec.md).
It is copied unchanged from `hull-core` at tag `hull-ref-23`
(`setup/`); Pi values come from `agent/profile.json`. The archived change
`openspec/changes/archive/<date>-add-container-setup/` retains the design, tasks
and delta specifications.

Setup is the mandatory first step for new users. Run
`bash ./hull-quartz.sh --hull-setup` from a reviewed checkout,
as the non-root Linux/WSL user who will use the sandbox. Podman and its rootless
dependencies must already be installed. Host Python 3, Bash and GNU coreutils
are also required. Setup needs terminal stdin/stdout; redirected answers and
combinations with launch flags or Pi arguments are rejected. Help is always
available through `--hull-help` without loading preferences or using Podman.

## Choices and preparation

Basic setup uses provider networking and asks you to choose `anthropic`,
`openai`, `openrouter` or `opencode-zen`, the same methods as OpenCode. On a
fresh install, choose a provider explicitly. On rerun or after desktop
recovery, Enter keeps a compatible saved method. Gemini is no longer a Pi
method: setup stops with `Invalid network/authentication choice.` when the
saved installation or desktop preferences name `gemini`, and changes nothing.
Remove those preferences and set up again. Setup asks for resource budgets and CA trust and
reuses the host CA selection when the desktop entry already collected it.
Use `--hull-advanced-setup` to choose another network mode, API method,
state path, installation path, worktree scope or launch endpoint. The four
methods select `anthropic-api`, `openai-api`, `openrouter-api` or
`opencode-zen` in the protected policy. Setup does not ask for API keys.

Pi 1.10.0 has no tool-approval layer: its tools run without prompts and the
container is the only boundary. The permission-bypass question is kept so the
managed launcher can save `HULL_QUARTZ_YOLO=0` or `1` as for the other
wrappers. `0` is silent; `1` prints a notice that the setting has no
effect.

Project trust controls whether Pi loads resources such as `.agents/skills`
and `.pi/mcp.json`. Use `--approve` for one invocation or use `/trust` in
the Pi UI to save the decision in `~/.pi/agent/trust.json`.

Accept defaults with Enter; invalid choices are requested again. Existing saved
choices are offered for review in advanced setup, including offline and mirror modes.
The managed launcher applies the saved network choice. A direct
invocation with `HULL_QUARTZ_NETWORK` unset or empty selects `provider`;
without a protected installation or the saved provider settings it stops with
setup guidance before engine queries or state creation. Setup is never started
automatically. An explicit empty network override on a managed invocation also
selects `provider`, never the saved mode; remove the override to use the saved
choice. Offline mode cannot reach any model provider.

Offline, mirror and provider networking need a same-host Unix
Podman service. Before the network question, setup checks, without changing
anything, whether a service answers at `CONTAINER_HOST`, at the saved endpoint
or at the default endpoint. It also checks whether a usable systemd user manager
(`systemctl --user show-environment`) could start the user `podman.socket`.

In a Podman machine distribution on WSL both checks succeed only inside the
PID and mount namespaces of the machine's systemd, where the Windows entry runs
setup ([Windows with Podman machine](#desktop-podman-machine-setup)). In a plain
`wsl.exe` shell of that distribution neither succeeds. When neither check
succeeds, basic setup stops with guidance. Advanced setup offers only
unrestricted networking:

- it explains why, and asks `Continue with unrestricted networking?`, which
  defaults to no;
- it saves the local engine as the launch endpoint;
- it skips the endpoint question.

A saved restricted mode is never changed silently: setup states that
it cannot be kept and asks for the same confirmation. Declining ends setup
without changes. To keep a restricted mode, make a service available first,
then rerun setup:

- start a foreground `podman system service` with a private runtime directory;
- or set `CONTAINER_HOST` to the `unix://` endpoint of an existing same-host
  service.

After the worktree question, setup asks for the agent budgets and lifetime:
`Agent memory limit` (default `6g`), `Agent CPU limit` (default `4`),
`Agent process limit` (default `1024`) and `Session lifetime in seconds, 0
disables` (default `0`). Invalid answers are explained and asked again; `0`,
`-1`, `max` and unitless memory are rejected, so a budget cannot be disabled.
The setup plan lists the values. They are saved in schema 3 preferences and
supplied by the managed launcher as `HULL_QUARTZ_MEMORY_LIMIT`,
`HULL_QUARTZ_CPU_LIMIT`, `HULL_QUARTZ_PIDS_LIMIT` and
`HULL_QUARTZ_RUN_TIMEOUT` unless those are exported. Smoke and
qualification use the saved values. To change a budget, rerun setup; a
managed restricted launch qualifies effective overrides as needed. A direct
restricted launch needs matching evidence from explicit qualification. Preferences saved by an
earlier release are upgraded: schema 1 gets the default budgets proposed, and
schema 1 and 2 lose the removed host Podman delegation settings. Saved
preferences that still enable delegation stop every managed launch with
guidance to rerun setup, which states that delegation was removed and that
image toolchains replace it, and saves the preferences without it.

Setup smoke, qualification and optional login run in a private temporary
workspace, never in the directory from which setup was started. Ordinary
launches refuse sensitive workspace roots such as `/`, your home, system
directories and WSL drive roots unless exact
`HULL_QUARTZ_ALLOW_UNSAFE_WORKSPACE=1` is set.

Operators can still invoke a manually prepared wrapper with explicit `offline`,
`provider` or `unrestricted` mode. All existing prerequisites, protected paths,
qualification and authority checks apply. Image maintenance additionally
requires exact `HULL_QUARTZ_MAINTENANCE=1`; that consent alone does not select
a mode. Help and standalone setup/qualification retain their own dispatch checks.
Standalone `--hull-qualify` qualifies the same default mode when no mode
is set and can run only fixed controls, never a supplied application command.

An unset or empty `HULL_QUARTZ_NETWORK` selects `provider`, Pi's default.
Without a protected installation or the saved provider settings, the launch
stops with setup guidance; managed launchers supply the saved mode and
settings. Install the updated protected wrapper through setup, or update and
requalify a manual restricted installation: changing the entry script, the
shared launcher core `launcher/core.sh` or the agent part `agent/launcher.sh`
invalidates the old qualification identity. Activation and last-working-release
rollback are unchanged.

Provider mode authorizes CONNECT hostname/address and requires matching SNI in
the initial TLS ClientHello, and in the retried ClientHello after a TLS 1.3
HelloRetryRequest, before forwarding client bytes. TLS 1.2 renegotiation is
encrypted and not inspected. It preserves
end-to-end certificate verification. ECH (including GREASE), missing/malformed or
different names and inspection timeout/overflow fail closed. Encrypted HTTP
Host/authority, shared-service routing and provider forwarding remain opaque;
this does not guarantee exclusive access to your provider account. Allowed
services can still receive session data.

The setup plan names the provider profile used for remote inference.
For the destinations allowed by each profile, see the README. Scripts that drive
the setup prompts should omit the former provider acknowledgement answer.

Selecting mirror mode requires acknowledgement that approved upstreams can see
request paths and timing. Choosing no returns to the network question. Setup
skips provider authentication and prepares a private egress runtime and immutable
proxy image for the read-only mirror. Provider mode can use the same dependency
routes alongside approved CONNECT traffic.

The candidate image and protected release must both implement
`tls-clienthello-sni-v2`; missing/old enforcement identity fails readiness before
agent startup and candidate activation. Deploy matching code and image together.
Unsupported clients require a supported non-ECH configuration; failures never
trigger unchecked tunneling. A rollback to a historical release also removes
this guarantee; use offline mode if the stronger boundary is required until a
compatible candidate passes. Existing maintenance consent and rollback remain
in force.

Restricted modes admit native Linux and WSL2 x86_64 with usable Landlock ABI >= 3,
rootless same-host Unix Netavark/Podman >= 4.9 and standard OCI seccomp, followed
by mandatory local qualification. There are no exact kernel pins or server upper
bounds. Enabled SELinux/AppArmor is permitted without guaranteeing compatibility;
denials stop preparation while policies stay active. Setup diagnoses missing
Podman, UID/GID mappings/helpers, runtime directories and unsupported engines.
Fix those host prerequisites separately. Setup never installs host packages,
uses sudo, edits subordinate-ID mappings, enables lingering, changes WSL init,
disables security policy or silently selects unrestricted networking.

When the verified engine reports SELinux enabled
(`podman info --format '{{.Host.Security.SELinuxEnabled}}'`), the plan lists
each planned state directory, the toolchain library, existing toolchain state
subdirectories under `<shared_dirs_base>/.config/hull-toolchain-state`, and any
existing guest cache roots (`${XDG_CACHE_HOME:-$HOME/.cache}/hull/projects` and
`${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror`) that confined containers cannot
use yet: `label for container use (SELinux, container_file_t:s0, recursive): <path>`.
A directory needs no label when it already has the shared container label or
lies on a filesystem mounted with a fixed `context=` option, such as the Podman
machine's host share on a Mac. Applying the basic plan or approving the advanced
plan covers the listed labels. After preparing the state directories, setup
creates a missing library, labels each listed directory with
`chcon -R -t container_file_t -l s0` and reports
`Labeled for container use (SELinux): <path>` among the persistent preparation
effects. Per-session guest scratch mounts (`/hull-scratch`, ephemeral home,
profile `scratch_dirs`, and `READONLY_STATE=1` scratch caches) use private `:Z`
labels at launch without touching host state, while shared project caches and
the trusted proxy-only mirror cache use `container_file_t:s0`. A failing `chcon`
stops setup with its error. Setup also labels its disposable smoke workspace,
which it removes afterwards, and stages any opted-in host CA bundle as a private
`0400` copy in a labeled temporary directory for `build-ca` image build secrets
without relabeling the operator's CA file. It never lists or labels an operator
workspace, and host-sandbox control directories (`machine.json`,
`preferences.json`, `shared/mirrors/`, `shared/acl/`, `shared/toolchains/`, and
`shared/.agents`) remain excluded from writable state mounts. `container_file_t`
is a customizable type in the targeted policy, so a plain `restorecon` keeps the
labels. Rerun setup after `restorecon -F` or a forced relabel of the operating
system has reset them; launches stop with that guidance until then.

Every agent container, in every mode, and every provider proxy drops all
capabilities and enables no-new-privileges. Setup smoke verifies zero capability
sets, no-new-privileges and the effective agent `memory.max`, `pids.max` and
`cpu.max` in every mode. Provider proxies additionally receive 256 MiB and 128
processes.
Setup adapts to the cgroup v2 controllers the rootless engine delegates
(`podman info --format '{{.Host.CgroupControllers}}'`). Reported controllers
count as delegated only with the `systemd` cgroup manager
(`{{.Host.CgroupManager}}`): a rootless `cgroupfs` engine, such as a Podman
machine on WSL, reports every controller and applies none, so the plan prints
`enforced agent budgets: none` and names the `cgroupfs` manager. A budget whose
controller is not delegated is not enforced: the setup plan, the smoke and every
launch name it, and setup continues without asking. Without `pids`, the process
budget falls back to a per-session process rlimit at the saved value, set by
the session's first process, when the engine kernel
(`podman info --format '{{.Host.Kernel}}'`) is Linux 5.14 or later. The plan
then prints
`agent process budget enforced through the process rlimit (1024 tasks of the session user, threads included)`,
and the smoke compares the effective `Max processes` with the saved budget. On
older or unrecognized kernels the plan line names the reason the fallback was
not applied. Enforced budgets are still verified exactly, unenforced ones must
be absent, and the enforced set and the process-budget mechanism are bound into
restricted qualification. Without memory or process budgets an agent can
exhaust host memory or processes for your user; without a CPU budget it can
saturate every CPU. Provider proxy process budgets use the same fallback.
The installed wrapper verifies the effective limits and proxy hardening before
its smoke agent starts. An ignored delegated limit or an incompatible image
makes setup incomplete and preserves the previous working release. Setup never
adds privileges, changes host security policy or removes limits to proceed.

Before activation, setup runs `--hull-qualify` against its protected
candidate using fixed disposable IP/IPC/TLS controls and no real credentials.
Only a complete passing result is published atomically under the release's
private `qualification/` directory. A failed or interrupted candidate keeps the
previous release selected. Authentication remains a separate status.

Existing managed restricted installations must rerun setup and approve the
prepared image refresh for `hull-ref-23`. The current guard revision
`abi3-seccomp-mux-v2` and mux protocol 2 require matching relay and proxy code.
Manually prepared installations can invoke `--hull-qualify` after
refreshing those components, with their explicit environment
configuration; this command never starts an ordinary Pi session or grants
maintenance. Help and unrestricted launches do not require a report.

Use `--hull-toolchain add <recipe.json>` with operator-provided files.
Sessions mount the library read-only at `/toolchains`. Desktop setup can restore
missing toolchains from saved recipes under `shared/toolchains` in the verified
host sandbox root. See the [toolchain guide](toolchains.md).
`--hull-toolchain add` pulls
digest-pinned images and downloads SHA-256-pinned HTTPS archives without
maintenance consent, because it runs no code while fetching; it never builds an
image, and image builds keep requiring `HULL_QUARTZ_MAINTENANCE=1`. After it
selects a new release, setup reruns the check of each installed toolchain
verified on another base image, with the new runtime image, and prints
`Re-verifying toolchains checked on another base image`; a failed check is
reported without failing setup, and that toolchain keeps its previous verified
base until `verify` succeeds.

For the provider idle-channel fix, rerun setup from the updated reviewed checkout
and explicitly approve maintenance and image refresh so both the runtime and
proxy images contain the same updated multiplex receiver. Install the matching
protected release and let normal qualification regenerate reports for its changed
code and immutable image identities; an old report must not be copied or reused.
The guard ABI and mux wire version remain unchanged. Relaunch existing sessions:
their preconnected channel cannot be repaired after closure. The optional
`bash tests/run-runtime.sh --guard-idle` check documented in `network/README.md`
verifies reuse after a real 305-second pause without authentication. Rollback
uses the retained last-working release and its normal qualification checks;
the previous receiver still has the five-minute inactivity defect.

Reports bind kernel/boot, ABI, engine/backend/security artifacts, protected code,
immutable images, selected policy/profile, CA trust and hardening. Relevant changes
require requalification. Unobservable active LSM policy state forces a new gate
each ordinary launch rather than unsafe reuse. Missing/stale/unsafe reports and
unavailable required controls block launch; permissions are not repaired.
Setup distinguishes `locally-qualified` from an exact `release-measured` record.
Local success is not a claim about every native distribution, LSM or auth flow.

For restricted launch, setup verifies the selected
same-host rootless Unix service. `default` derives the socket from the current
`XDG_RUNTIME_DIR` (or `/run/user/<uid>`) on every invocation; an explicit
`unix:///absolute/socket` is retained literally. `local` is available for
unrestricted launch. When a restricted mode is chosen and
the saved endpoint is `local`, setup proposes `default` instead. TCP/SSH, named
contexts and implicitly
remote engines remain unsupported. Bind/build paths must exist at their real
absolute paths on that same Linux host, including when running from a container.

When available, setup can run `systemctl --user enable --now podman.socket`
after separate confirmation. This persistent user-service change gives no
session access to the socket. Without a working user manager, setup
prints foreground `podman system service --time=0` instructions and stays
incomplete until an endpoint is verified. It does not leave a background daemon
or repair an administrator-owned `/run` directory. A service enabled before
later cancellation is reported and retained, since other clients may use it.

Review the settings and image plan before approving preparation. A separate
refresh question allows rebuilding prepared images/guard. Builds and pulls are
host maintenance: their network traffic, including build-time package downloads,
is outside runtime egress filtering even when the chosen session mode is offline.
Consent grants exact maintenance authorization only to these preparation
commands. It is not saved or enabled for subsequent ordinary launches.

When no suitable runtime image exists, or refresh is approved, setup runs the
installed release's `hull-quartz.sh --hull-build` alone with the
candidate tag and the scoped maintenance authorization, as for every wrapper.
That build-only operation uses the same `PI_VERSION` (passed by the agent part
from the installed `.version`) and `build-inputs-hash` label as an ordinary
launch, starts no session, and exits; setup then inspects the candidate's
immutable identity. A reused
`localhost/hull-quartz:latest` keeps its labels: if they are stale for the
installed inputs, the smoke check stops with the stale-image message, and a
rerun with refresh rebuilds through the wrapper. `.version` is installed with
the release because the profile lists it in `install.files`.

Every mode needs a runtime image. Restricted modes also need the static guard
and its digest manifest. Mirror and provider modes also need the immutable
proxy image and private egress runtime directory. Provider mode needs a
selected provider policy. Setup reuses inspected
artifacts when suitable and prepares missing ones from the existing recipes.
Compiler tools are installed only in the pinned toolchain image. Compilation
uses that immutable image without networking. Failed recipe/package acquisition
does not change pins automatically; resolve the reported maintenance stage and
rerun. Unrestricted mode skips the guard and proxy preparation. Offline skips
the proxy and authentication.

Every mode also gets the session container engine image
(`localhost/hull-quartz-engine:latest`), which every session runs unless
`HULL_QUARTZ_ENGINE=0`. Setup builds it from
`launcher/engine/Containerfile` on a digest-pinned `quay.io/podman/stable`
`-immutable` tag, with no network access in the build, and tags it
`localhost/hull-quartz-engine:setup-<release>`. It reuses the previous engine
image when the engine inputs (the Containerfile, its configuration and
entrypoint) are unchanged and no refresh was requested. On every run, setup
also derives the engine's seccomp profile from the engine host's default
profile (`podman info --format '{{.Host.Security.SECCOMPProfilePath}}'`): the
only change is that `sethostname` and `setdomainname` are always allowed, so
nested containers get their own host name. The profile is written to
`launcher/engine/seccomp.json` in the release, and its SHA-256 is saved with
the engine image ID in schema 3 preferences; a changed host default therefore
gives a new profile and a new qualification identity.

### Dependency mirror profiles

Use the managed host command `hull-quartz --hull-mirror` with
`list`, `add <profile.json>`, `remove <name>` or `verify [<name>]`.
Verification probes each upstream over verified HTTPS. The protected shared
library is `${XDG_DATA_HOME:-$HOME/.local/share}/hull-mirrors` on native
Linux, or `shared/mirrors` under the verified desktop host sandbox root.
Use explicit profile files from operator-controlled locations, including the
[standalone toolchain kits](toolchains.md).

Operator JSON profiles contain schema `1`, a name, a revision, a Boolean
`default` and an `upstreams` array. Each upstream declares an `id`, an
`ecosystem` and an HTTPS `base_url` directory prefix. A LAN upstream declares
its permitted `addresses`. An upstream with split metadata and packages can
add multiple HTTPS `artifact_bases`, each with its own address scope. Go
upstreams that can fetch modules on demand declare their approved
`module_prefixes`. A Go upstream can also declare a separate `sumdb`
checksum database origin: an HTTPS `base_url` with optional LAN `addresses`,
under the same rules. Other ecosystems cannot declare it. `probe_path`
selects a small approved index for verification. Profiles describe routes
and carry no credentials.

On Linux and WSL, import from protected native paths outside the workspace,
widened worktree and state mounts. On Windows, import a regular file on a
mounted local drive outside those mounts and the Windows entry directory.
The Windows entry sends the drive path to Podman Machine and saves the
validated profile in the protected host-backed library. For example, from a
project outside the Pi checkout:

```powershell
hull-quartz.ps1 --hull-mirror add 'C:\sandbox-profiles\project-deps.json'
hull-quartz.ps1 --hull-mirror list
```

In mirror and provider sessions, installed defaults are active. Add other
installed profiles by name using `.hull-mirrors.json` with a single
`profiles` array, or through an eligible default toolchain's `registries`
array in its schema 2 recipe. The launcher snapshots the selections before
start and prints active profile names and revisions. It warns about
uninstalled names in `.hull-mirrors.json` and silently omits uninstalled
names that only a toolchain's `registries` declare. Reinstall an existing toolchain using its explicit recipe path to update its
declared registries and notes.

The launcher sets `MAVEN_ARGS` (for example with `maven-central`),
`PIP_INDEX_URL` (`pypi`), `npm_config_registry` (`npm`) and `GOPROXY` with
`GOSUMDB=sum.golang.org` when their ecosystems have active routes. With an
active Cargo route (`crates-io`), use
`cargo --config /opt/hull-egress/client/cargo.toml`.

Go profiles are operator-provided because approved `module_prefixes` are an operator
trust decision. Public `https://proxy.golang.org/` does not serve
`/sumdb/sum.golang.org/supported`, so a profile for it declares `sumdb` with
`https://sum.golang.org/`. The mirror then answers `supported` locally with
`200`, and forwards `latest` and `tile` requests, and `lookup` requests for
approved modules, to `sum.golang.org` over verified HTTPS. `verify` probes
both origins. A Go proxy that serves `/sumdb/sum.golang.org/` itself can omit
`sumdb`. Go's `@v/list` and `@latest` probes for a strict path-segment
ancestor of an approved prefix, such as `golang.org/@v/list` when
`golang.org/x/text` is approved, get a local `404` without an upstream
request. For example:

```json
{
  "schema": 1,
  "name": "go",
  "revision": "1",
  "default": false,
  "upstreams": [
    {
      "id": "goproxy",
      "ecosystem": "go",
      "base_url": "https://proxy.golang.org/",
      "probe_path": "golang.org/x/text/@v/list",
      "module_prefixes": ["golang.org/x/text", "github.com/google/uuid"],
      "sumdb": {
        "base_url": "https://sum.golang.org/"
      }
    }
  ]
}
```

For DNF, configure a repository with the local mirror URL as
`baseurl`, set `gpgcheck=1` and use a trusted distribution or operator key.
Use `repo_gpgcheck=1` when the repository publishes signed metadata.

```ini
[scenario-rocky]
name=Rocky Linux 9 BaseOS through the dependency mirror
baseurl=http://127.0.0.1:18081/mirror/rocky9/baseos/
gpgcheck=1
gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9
```

Select that repository explicitly when refreshing metadata or installing a
package. To reach the same endpoint from a nested container or build, use
`--network=host` with the private session engine and a registered image.
That joins the session's network namespace. For a split RPM repository such
as Amazon Linux 2023, append the complete upstream base path from the selected profile
to the local route so relative artifact links resolve through the mirror.

## Managed installation and launch

Default paths:

- Installation: `$HOME/.local/lib/hull-quartz` on native Linux storage.
- Command: `$HOME/.local/bin/hull-quartz`.
- Egress state: `$HOME/.local/state/hull-quartz-egress`.
- Optional fresh isolated home: `$HOME/.local/share/hull-quartz/home`.

Source may be on a Windows mount; installation, private state and executable
guard output need permission-enforcing native storage with protected ancestors.
Setup copies an explicit input manifest, never a whole checkout or credentials.
Every manifest input must have LF line endings. Bash cannot run a script with
CRLF line endings. Setup refuses an input that contains a carriage return,
names the file, and creates no release. The repository's `.gitattributes`
keeps scripts LF even when Git for Windows has `core.autocrlf=true`. However, a
clone made before that file existed keeps its CRLF working files. In such a
checkout without local changes, rewrite the files with LF:

```bash
git rm -r -q --cached . && git reset --hard
```

Cloning the repository again works too. `git add --renormalize .` does not
help: it fixes the index, not the working files.
Group/other-writable ancestors, unsafe existing modes and paths overlapping the
writable workspace/worktree/state are rejected without recursive repairs.
An existing safe flat manual installation can coexist with managed releases.
An absent installation directory is created with mode `0700`. An existing
caller-owned `0755` installation root is accepted without changing its mode:
installation code requires write protection, while credential/state directories
and managed releases retain their private permission checks. Invalid ownership
or inaccessible existing roots are diagnosed before maintenance confirmation.

Each `releases/<id>/` contains its runtime/setup/build inputs and private
versioned `setup.json`. `current` selects the active release. Setup holds
`.setup.lock` during preparation/activation and publishes the pointer only after
the candidate smoke check passes. A failed candidate is removed; the last
working release and credential state are preserved. Concurrent setup fails with
a busy message. Remove a stale empty `.setup.lock` only after confirming that
no setup process is active. An unrelated command file or reserved-path symlink
is never overwritten.

Use the absolute completion command, or add its directory to PATH yourself:

```bash
cd /path/to/my-project
"$HOME/.local/bin/hull-quartz"
"$HOME/.local/bin/hull-quartz" --hull-shell
"$HOME/.local/bin/hull-quartz" --hull-setup
```

Setup does not edit shell startup files. If the command directory is absent from
PATH, the plan and completion output
show a shell-quoted `export PATH=/absolute/command/directory:"$PATH"` command and
suggest adding that line to the appropriate shell startup file for persistence.
The managed command loads validated
non-secret JSON and execs the installed wrapper; preferences are never sourced
as shell code. It preserves current directory, stdin, arguments, terminal and
exit/signal handling. Settings provide defaults only for variables absent from
the environment. Explicit values, including empty values, take precedence and
must pass normal validation. A nonempty `HULL_QUARTZ_CONFIG_DIR` conflicts with an
isolated home; unset it deliberately rather than expecting setup to discard it.

The installation and command remain outside writable mounts on every managed
launch, including unrestricted mode. A future worktree parent containing them
is rejected with relocation guidance. Rerun setup to change saved workspace
scope, or invoke the installed wrapper directly for per-invocation choices.
The invoked command's own path is checked as well as the configured path,
including relative invocation, copied dispatchers and symlink aliases. A command
or alias inside the effective writable workspace/state is rejected before launch.
When setup changes the managed command path, it retires the previous owned
command after publishing the new one. A retirement/publication failure restores
the previous activation and leaves the previous command intact. The plan names
the command to be retired; unrelated files are never removed.

Existing dispatchers from before this path-check protocol are upgraded
atomically by setup. Such a dispatcher can still request help/setup, but normal
launch against the new helper fails closed until the upgrade. Run setup from the
updated checkout to install both matching components; no image refresh is needed.
Direct `hull-quartz.sh` retains its existing environment-based behavior and
does not load a global configuration. Managed help bypasses preferences and
Python, including when preferences are corrupt. Setup rerun uses saved choices;
to repair invalid JSON, first review/restore the affected file or use a reviewed
checkout and a different installation root.

Rerunning from the installed command reconfigures that installed source version.
To install updated source, run setup from the reviewed updated checkout and
select the same installation root. Runtime images use distinct candidate tags;
proxy, engine and toolchain references are immutable IDs. An explicitly
authorized ordinary `--hull-build` still operates on the selected named runtime
image and is separate from setup's release transaction.

Shared host stores are not guaranteed backward-compatible across Hull upgrades.
All Hull wrappers on a host share the toolchain library (`hull-toolchains` and
host-saved recipe snapshots on macOS/Windows), dependency mirror profiles
(`hull-mirrors`), and project egress ACLs (`hull-acl`). Before upgrading Hull to
a new version, remove existing entries from each shared store; after upgrading,
reload them:

```bash
# Before upgrading Hull:
hull-quartz --hull-toolchain list
hull-quartz --hull-toolchain remove <name>
hull-quartz --hull-mirror list
hull-quartz --hull-mirror remove <name>
# In each project directory that defines ACLs:
hull-quartz --hull-acl list
hull-quartz --hull-acl remove <id>

# After upgrading Hull (run setup from the reviewed updated checkout):
hull-quartz --hull-toolchain add <recipe.json>
hull-quartz --hull-mirror add <profile.json>
# In each project directory that needs ACLs:
hull-quartz --hull-acl add <rule>
```

On macOS and Windows, `--hull-toolchain remove <name>` also deletes the
matching host-saved recipe snapshot under `~/.config/hull/shared/toolchains/`.
Removing entries from these stores never touches wrapper credentials, project
files, or persistent toolchain state (`~/.config/hull-toolchain-state/` on
Linux/WSL, or `~/.config/hull/shared/.config/hull-toolchain-state/` on macOS and
Windows).

The first release whose session engine runs nested containers on the kernel's
overlay file system needs the toolchain image store rebuilt once. Earlier
releases wrote the store's layers for fuse-overlayfs, which containers/storage
records as `true` in `.images/storage/overlay/.has-mount-program` inside the
library. Before it prepares anything, setup checks that marker:

- With no installed toolchain listing an image, setup lists the deletion of the
  old store in its plan and deletes it after your consent, once no session
  engine uses it. The next image toolchain you add creates the store again.
- On macOS and Windows, with image toolchains installed, setup stops. Close the
  wrapper sessions, remove the dedicated machine (`podman machine stop hull`,
  then `podman machine rm hull` for the default machine name), and rerun setup:
  it recreates the machine and offers to restore the toolchains saved on the
  host. Everything inside the machine can be recreated this way, except local
  images: setup names the toolchains that use one, and the restore reports
  them. Build each of those images again in the new machine, for example with
  the kit that built it, and add the recipe that build writes with
  `--hull-toolchain add <recipe.json>`; then run `--hull-toolchain restore`
  again for the toolchains that require them.
- On native Linux, with image toolchains installed, setup stops and names them.
  Remove them with `--hull-toolchain remove <name>`, which the installed release
  still runs, rerun setup, and add them again with
  `--hull-toolchain add <recipe.json>`.

Until the store is rebuilt, `--hull-toolchain add`, `restore` and `verify`
refuse image toolchains, and sessions start their container engine without
the library's image store and warn. Rolling back to an earlier release keeps
working, because its engine reads the new store; its toolchain command marks
the store `true` again, though, so moving forward afterwards needs the rebuild
once more.

The previous release is retained. For rollback, stop setup updates, take the
same installation lock, inspect the previous release and its `setup.json`, then
atomically replace `current` with a symlink to that release. Alternatively run
the prior manual wrapper with its explicit environment. Never delete state to
roll back. Automatic pruning is not provided. A setup that does not activate
its candidate, because it failed, was cancelled or was interrupted, removes the
`setup-<release>` tags it created for that candidate (runtime, engine, proxy,
toolchain), including the tags it added to images it reused. It keeps every
other name of those images, and reports an image left without a name with
`podman image rm <id>`. Enabled user sockets and other
persistent effects remain and are reported; setup does not remove shared
engine resources or undo service enablement automatically.

Each wrapper owns its setup image IDs. Setup labels the proxy, engine and
guard toolchain images it builds with `io.hull.product=<wrapper>`, so different
wrappers on the same Podman engine get distinct immutable image IDs while
Podman still shares their underlying filesystem layers on disk. Multiple
releases of the same wrapper can still share an image ID when build inputs are
unchanged, and pre-migration installations built before this label existed may
still share an unlabeled image ID across wrappers until setup reruns (causing
`podman ps` to display another wrapper's tag for those older containers). Setup
records these images by immutable ID, so a launch always uses the image its
release recorded. To inspect the immutable image ID of each running container
and every tag naming an image:

```bash
podman ps --format '{{.Names}}  {{.ImageID}}'
podman image inspect --format '{{.RepoTags}}' <id>
```

Tags of older releases, of earlier runs that ended before the cleanup rule
above, or of killed runs can remain. Setup does not remove them on its own,
because an image may be in use by any installation root of any wrapper on the
same Podman engine. A `setup-*` tag can be removed by hand only when no release
names it and no release records its image ID, in every installation root of
every wrapper that uses that engine. Run the commands below where the
installations and their images are: on Linux and WSL as the user who ran setup,
and on macOS and Windows inside the machine (`podman machine ssh hull`). The
glob covers the default installation roots, `~/.local/lib/<wrapper>`; add
`<root>/releases/*/setup.json` for every other root, which the `installation=`
line of its managed command names. The commands change nothing: they print the
tags that can be removed, and stop when they find no release.

```bash
(
  files=(~/.local/lib/hull-*/releases/*/setup.json)   # add the other roots here
  [[ -f ${files[0]} ]] || { echo 'No setup.json found: run this where setup installed the wrappers.' >&2; exit 1; }
  keep=$(grep -hoE '"(image|image_id|proxy_image|engine_image|toolchain_image)": "[^"]+"' "${files[@]}" \
      | cut -d'"' -f4 | sed 's/^sha256://')
  podman images --format '{{.Repository}}:{{.Tag}}' | grep ':setup-' | while read -r tag; do
      id=$(podman image inspect --format '{{.Id}}' "$tag") && [[ -n $id ]] || continue
      grep -qxF -e "$tag" -e "${id#sha256:}" <<<"$keep" || printf '%s\n' "$tag"
  done
)
```

Remove each printed tag with `podman untag <tag> <tag>`. Untagging removes only
that name: an image left without names stays until `podman image rm <id>` or a
prune deletes it. Do not remove an image by ID with `podman image rm --force`,
which deletes it for every release or pre-migration installation that records it.

If rolling back across a command-path or dispatcher-protocol change, restore
the matching command/configuration as well; changing only `current` does not
recreate a retired command or adapt an older launch helper's interface.

## Desktop Podman Machine setup

Use the [Apple Silicon guide](macos.md) or the [Windows guide](windows.md)
for host prerequisites and machine controls. On Windows,
`.\hull-quartz.ps1 --hull-install` installs the managed command and
runs setup from the installed copy. Both desktop entries use the dedicated
`hull` Podman Machine by default, collect host CA import before guest
setup, and hold a machine session lock through qualification and execution.
Stop another running Podman Machine before using the dedicated machine.

The active installation remains on native guest storage. The verified host
sandbox root holds `hull-quartz/config`, `hull-quartz/state`,
`hull-quartz/preferences.json`, mirror profiles and saved toolchain recipes,
and the optional global skills directory `shared/.agents`, mounted read-only
only with exact `HULL_QUARTZ_AGENTS_DIR=1`. A recreated machine can seed setup
from the portable preferences and restore missing toolchains. Credentials are
supplied by the operator and stay separate from the portable preferences.

On an SELinux engine, qualification reads the selected CA bundle through a
private labeled, read-only copy and records the digest of the bytes the probe
read. The staged copy is removed after the probe succeeds or fails. The source
bundle is preserved.


## Readiness and authentication

Setup smoke-checks the actual installed wrapper with the selected state, network
and CA settings, without credentials in its environment or a model request. It
checks the Pi executable and that `HULL_QUARTZ_CONFIG_DIR` names a writable
configuration directory (`/hull-home/.pi`) in the session; restricted smoke also exercises enforced Unix
socket denial, direct egress denial, own-loopback/pair compatibility and, for
mirror and provider modes, the confined egress deny path. ABI query success alone is not
accepted. Failure prevents activation and returns nonzero.

Completion distinguishes:

| Result | Meaning |
| --- | --- |
| `Sandbox: ready`, authentication pending | Installation/smoke passed; login/key configuration still needs user action. Setup returns zero. |
| `Sandbox: ready`, authentication not applicable | Offline or mirror sandbox is usable without provider authentication. |
| setup incomplete | A prerequisite/preparation/smoke step failed. Setup returns nonzero and leaves the last activated release selected. |

Pi's four profiles use API keys, so setup always finishes provider mode
with `Authentication pending` and names the variable to supply
(`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `OPENROUTER_API_KEY` or
`OPENCODE_API_KEY`). Setup does not collect or save a key, and makes no model
request. Provider launches forward only the key of the saved profile, by name;
supply it through your normal private secret mechanism when launching. A key
stored in `~/.pi/agent/auth.json` also works, because the profile restricts
hosts, not credential sources. Subscription, browser-callback and OAuth logins
(`/login`) are unsupported in restricted modes: no port is published.

In unrestricted mode, setup prints the shared hint that environment-key
forwarding is the provider mechanism; unrestricted launches forward a key
only when `HULL_QUARTZ_ENV_VARS` lists it, for example
`HULL_QUARTZ_ENV_VARS=ANTHROPIC_API_KEY`.

The wrapper reclassifies Podman 4.3's successful `Should restart: false` message
as informational (`INFO[...]` or `level=info`), preserving its timestamp and
message. All other stderr bytes, including actual restart-check errors, remain
unchanged; interactive prompts do not wait for a newline. The host-side adapter
is installed by setup and its owned process shares the wrapper shutdown budget.
Legacy direct unrestricted installations lacking host Python or the adapter keep
their original Podman diagnostics instead of gaining a Python prerequisite.

## Verification

Synthetic tests use fake engines, PTYs and disposable native state:

```bash
python3 -m unittest discover -s tests -p test_setup.py -v
bash tests/run-runtime.sh --setup       # container-provided Python/native storage
bash tests/run-runtime.sh --setup-runtime  # opt-in real rootless setup acceptance
bash tests/run-runtime.sh --qualification  # installed-path gate and report checks
```

Runtime checks use existing prepared images, disposable installation/state and
an existing same-host service; they do not enable user services or access real
credentials. Real systemd activation and optional real login require a user to
accept their respective setup prompts. Record unexercised variants as unavailable
in `docs/validation.md` and retain the optional status of a real API-key request.

The `container-setup` requirement coverage is:

| Requirement | Verification |
| --- | --- |
| Dedicated interactive setup invocation | PTY early-dispatch, mixed-argument/pipeline rejection and help precedence tests |
| Workflow questionnaire with explicit defaults | Default/retry/conflict PTY checks; saved-choice rerun; real provider/offline/unrestricted paths |
| Setup without a launch service offers only unrestricted networking | Probe order and user-manager unit tests; confirmed, declined and saved-offline questionnaires; real-wrapper PTY run with a failing `systemctl` |
| Optional authority requires deliberate selection | Questionnaire without delegation; separate service confirmation; saved worktree/TTY checks |
| Saved delegation preferences are migrated | Schema 2 preferences with delegation migrated by setup with a notice; managed launches refused until then |
| Setup re-verifies the toolchain library | Setup reruns checks for toolchains verified on a different base and reports failures without blocking setup |
| Installed host prerequisites only | Missing command, unsupported context/platform and strict failed/malformed engine-response tests |
| User-scoped Podman service preparation | Synthetic accepted/declined/unavailable systemd and exact-endpoint tests; real existing-service reuse |
| Reviewed setup mutations and maintenance | Declined plan has no filesystem/image mutation; scoped maintenance/environment tests |
| Protected complete installation | Native manifest copy from Windows checkout; path/ancestor/overlap/state/privacy checks |
| Installation inputs with carriage returns are refused | CRLF manifest input refused before a release exists, with the LF re-checkout command |
| Mode-specific image and guard preparation | Inspection/recipe pin/build failure/guard preflight tests; real compilation and provider/offline/unrestricted smoke |
| Persistent non-secret managed launch preferences | Schema/privacy/secret rejection, empty overrides, argv/stdin/cwd/TTY/status/signal and future-mount tests |
| Credential-preserving authentication assistance | Synthetic direct-terminal login success/failure/cancellation and absent-key cases; real login separately opt-in |
| Verified readiness with separate authentication status | Actual installed guard, proxy deny path, CA off/on, version/shell and explicit pending/not-applicable results |
| Repeatable setup with owned recovery | Lock/publication/interruption/container cleanup tests; real rerun and failed-candidate rollback |

Adversarial regression checks additionally cover managed-command relocation,
retirement failure/rollback, legacy dispatcher upgrade and writable aliases.
Timeout checks include an already-exited group leader and a descendant that
closes pipes on TERM while continuing to run. Tests use a separate Linux
subreaper to collect their own orphaned descendants without leaving zombies.
