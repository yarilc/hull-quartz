<!-- Generated from hull-core docs/templates/README.md.tmpl. Put wrapper-specific notes in agent/readme-notes.md. -->
# hull-quartz

*Hardened Unprivileged Landlock Launcher for Pi Coding Agent.*

> `hull-quartz` is an independent project and is not affiliated with or endorsed by Earendil Inc. or its affiliates. Pi Coding Agent is named only to identify the software this launcher runs.

`hull-quartz` runs `pi` (Pi Coding Agent) inside a read-only, rootless Podman container with restricted networking (Landlock + seccomp), local qualification, resource budgets, a shared host toolchain library, optional dependency mirroring, and a private container engine for container-based tests.

## Quick Start

Download and verify the latest release archive (`SHA256SUMS`) from GitHub Releases—or clone this repository—**outside** your project directories, then follow your platform below. Managed restricted launches qualify automatically when needed, so the first launch after a reboot can take longer.

### Linux / WSL

Prerequisites: rootless Podman, Python 3.9+, Bash, and GNU coreutils (see [docs/linux.md](docs/linux.md)).

```bash
# Make sure ~/.local/bin is on PATH (add this line to ~/.bashrc or ~/.zshrc)
export PATH="$HOME/.local/bin:$PATH"

# Run guided setup once from the checkout
cd /path/to/hull-quartz
./hull-quartz.sh --hull-setup

# Start a session from any project directory
cd /path/to/my-project
hull-quartz
```

### macOS (Apple Silicon)

Install Podman via **Homebrew** rather than the desktop/app installer and ensure `~/.local/bin` is on your `PATH`. Stop `podman-machine-default` if it is running; `--hull-setup` automatically initializes and manages a dedicated rootless `hull` Podman Machine (4 CPUs, 8 GiB memory, 100 GiB disk, `/Users` and `/Volumes` mounted) and persists wrapper state, shared directories, toolchain state, mirror profiles, preferences, and toolchain recipes on the Mac under `~/.config/hull/` (see [docs/macos.md](docs/macos.md)):

```bash
brew update && brew install podman

# Add ~/.local/bin to ~/.zshrc (open a new terminal or export it now)
export PATH="$HOME/.local/bin:$PATH"

# Run guided setup once from a shared checkout on the Mac
cd /path/to/hull-quartz
./hull-quartz.sh --hull-setup

# Start a session from any shared project directory (starts/stops the machine automatically)
cd /path/to/my-project
hull-quartz
```

Both setup modes ask for the Podman Machine's CPU count and memory. To change
either value on an existing machine, follow setup's manual removal guidance
and rerun setup. Removing the machine deletes its guest-resident data.

### Windows (PowerShell 5.1 / 7)

Prerequisites: `podman.exe` (Podman 6.0+ recommended for host CA import), WSL, and PowerShell script execution enabled (`RemoteSigned`). Stop `podman-machine-default` if it is running; `--hull-install` initializes and manages the shared dedicated `hull` Podman Machine automatically and persists wrapper state, shared directories, toolchain state, mirror profiles, preferences, and toolchain recipes on Windows under `%USERPROFILE%\.config\hull\` with user-only NTFS permissions (see [docs/windows.md](docs/windows.md)):

```powershell
# Install the managed command into %LOCALAPPDATA%\Programs\hull-quartz and run setup
cd C:\Work\hull-quartz
.\hull-quartz.ps1 --hull-install

# Open a new PowerShell window, then start a session from any project folder
cd C:\Work\my-project
hull-quartz
```

## Everyday Usage

| Task | Command |
| --- | --- |
| Start an interactive session in the current project | `hull-quartz` |
| Run a command in the container shell | `hull-quartz --hull-shell -c 'git status'` |
| Work inside a Git worktree (mounts parent directory) | `hull-quartz --hull-git-worktree` |
| Add or list host toolchains | `hull-quartz --hull-toolchain add <recipe.json>` / `list` |
| Add or list dependency mirror profiles | `hull-quartz --hull-mirror add <profile.json>` / `list` |
| Grant this project read-only web access | `hull-quartz --hull-acl add <rule>` / `list` / `remove <id>` |
| Show the session traffic log | `hull-quartz --hull-netlog [--follow] [--session <n>] [--json]` |
| Inspect or prune guest cache and scratch | `hull-quartz --hull-cache list` / `prune <targets...>` |
| Run basic setup or refresh after an update | `hull-quartz --hull-setup` (Windows: `.\hull-quartz.ps1 --hull-install`) |
| Choose networking, paths and other setup options | `hull-quartz --hull-advanced-setup` |
| Show the installed product version | `hull-quartz --hull-version` |
| Show all options and environment variables | `hull-quartz --hull-help` |
| Show the subcommands of a management command | `hull-quartz --hull-toolchain help` (also `--hull-mirror`, `--hull-acl`, `--hull-netlog`, `--hull-cache`) |

The runtime image no longer includes the OpenSpec CLI, and sessions no longer share the host's `~/.config/openspec`. To keep using OpenSpec, add the OpenSpec toolchain from the [`openspec-toolchain`](docs/toolchains.md#standalone-toolchain-repositories) kit; its configuration then persists as [toolchain state](docs/toolchains.md#toolchain-state). Copy an existing configuration by hand if you want it, into `<area>/openspec/.config/openspec/` as described by the host layout in [toolchain state](docs/toolchains.md#toolchain-state): for example `~/.config/hull-toolchain-state/openspec/.config/openspec/` on native Linux, below `${HOME}/.config/hull/shared/.config/hull-toolchain-state` on macOS and Windows Podman Machine hosts.

## Network Modes

| `HULL_QUARTZ_NETWORK` | Behavior |
| --- | --- |
| `provider` *(setup default)* | Restricted CONNECT proxy to the selected auth profile hosts + optional `/mirror/` |
| `offline` | No external network (`--network=none` + Landlock/seccomp guard); loopback only |
| `mirror` | Restricted read-only access to operator-approved dependency mirrors without provider access |
| `unrestricted` | Explicit ordinary runtime networking (same capability drop and resource budgets) |

Restricted modes never fall back to `unrestricted` automatically.

### Authentication & allowed provider hosts

| Method | How to authenticate | Allowed hosts |
| --- | --- | --- |
| `pi` | interactive sign-in inside the session | `ai-gateway.vercel.sh`, `api.ant-ling.com`, `api.anthropic.com`, `api.cerebras.ai`, `api.cloudflare.com`, `api.deepseek.com`, `api.fireworks.ai`, `api.groq.com`, `api.kimi.com`, `api.meta.ai`, `api.minimax.io`, `api.minimaxi.com`, `api.mistral.ai`, `api.moonshot.ai`, `api.moonshot.cn`, `api.openai.com`, `api.together.ai`, `api.typesafe.ai`, `api.x.ai`, `api.xiaomimimo.com`, `api.z.ai`, `gateway.ai.cloudflare.com`, `generativelanguage.googleapis.com`, `inference.baseten.co`, `integrate.api.nvidia.com`, `open.bigmodel.cn`, `opencode.ai`, `openrouter.ai`, `radius.pi.dev`, `router.huggingface.co`, `token-plan-ams.xiaomimimo.com`, `token-plan-cn.xiaomimimo.com`, `token-plan-sgp.xiaomimimo.com`, `token-plan.maas.qianwenaiapi.com`, `token-plan.maas.qwencloudapi.com` |

Remote inference sends prompts and selected context to the configured provider. Offline and mirror modes cannot reach a hosted model. See the [network contract](docs/network-contract.md#remote-inference-and-data-confidentiality).

## Pi session notes

Pi runs tools without approval prompts. `HULL_QUARTZ_YOLO` is accepted for
compatibility and has no effect on tool approval. Project trust controls
whether Pi loads project resources. Use `--approve` for one run or `/trust`
in Pi to save the decision. The runtime image provides `fd` from Debian
`fd-find`, so Pi needs no download in restricted sessions.

Provider and unrestricted sessions can forward one provider's API-key variables
by name with `HULL_QUARTZ_PROVIDER` (default `none`; `OPENAI_BASE_URL` and
`AZURE_OPENAI_BASE_URL` are forwarded only in `unrestricted` mode, and
`offline`/`mirror` modes forward no provider variable). See
[docs/providers.md](docs/providers.md) for the complete list of all 38 built-in
Pi providers (35 HTTPS hosts) enabled by the unified `pi` profile and their
credential variables. You can also store credentials for any supported provider
with `/login` inside Pi (saved in `~/.pi/agent/auth.json`) or forward variables
explicitly with `HULL_QUARTZ_ENV_VARS`.

Managed restricted sessions use the single `pi` profile (38 fixed-host HTTPS
providers across 35 hosts; see [docs/providers.md](docs/providers.md)). Desktop
launchers (`hull-quartz.sh` on macOS and `hull-quartz.ps1` on Windows) also
forward variables listed in `native.forwarded_env` under the shared blocklist;
list any additional variables in `HULL_QUARTZ_ENV_VARS`.

On Linux, Pi reads `~/.pi` in shared mode. On desktop Podman Machines the
shared default is `hull-quartz/config` under the verified host sandbox root.
Isolated mode uses `hull-quartz/state` on desktop. Set
`HULL_QUARTZ_CONFIG_DIR` to an eligible absolute configuration path in shared
mode.

Global skills are not mounted by default. Exact `HULL_QUARTZ_AGENTS_DIR=1`
mounts `~/.agents`, or `shared/.agents` under the host sandbox root on
desktop, read-only at `/hull-home/.agents`; repository `.agents/skills` stay
available through the workspace. Pi's npm cache stays in the session's guest
scratch home, or in the project's guest cache in isolated mode. The host
`~/.gitconfig` is never mounted, so keep a repository's Git identity in its
`.git/config`.

## Guides

| Guide | What it covers |
| --- | --- |
| [Linux & WSL](docs/linux.md) | Rootless Podman prerequisites, `podman.socket` (with/without systemd), direct launches, troubleshooting |
| [macOS (Apple Silicon)](docs/macos.md) | Homebrew Podman, dedicated `hull` machine & auto start/stop, managed Mac command, verification |
| [Windows (PowerShell)](docs/windows.md) | Dedicated `hull` WSL machine & auto start/stop, `--hull-install` / uninstall, Host CA, toolchains, limits |
| [Toolchains & Container Tests](docs/toolchains.md) | Shared `/toolchains` library, the 10 standalone toolchain kits (OpenSpec included), custom recipes and `check`, persistent toolchain state, session container engine & nested systemd |
| [Dependency Mirrors & Host CA](docs/mirrors.md) | `--hull-mirror` profiles, `.hull-mirrors.json`, LAN/public registries, project ACLs and tunnel grants (`--hull-acl`, `hull-fetch`), traffic log and denied destinations (`--hull-netlog`), corporate TLS proxy CA trust |
| [Security, Mounts & Budgets](docs/security.md) | Workspace & Git worktree mounts, shared vs isolated state, capability drop, memory/CPU/process budgets, SELinux/AppArmor |

**Contracts & maintainers:** [Setup reference](docs/setup.md) · [Network contract](docs/network-contract.md) · [Validation record](docs/validation.md)

Shared components and user guides adopted from `hull-core` `hull-ref-22`.
