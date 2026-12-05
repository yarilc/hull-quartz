<!-- Generated from sandbox-container docs/templates/README.md.tmpl. Put wrapper-specific notes in agent/readme-notes.md. -->
# Pi in Podman

`pi-container` runs `pi` (Pi) inside a read-only, rootless Podman container with restricted networking (Landlock + seccomp), local qualification, resource budgets, a shared host toolchain library, optional dependency mirroring, and a private container engine for container-based tests.

## Quick Start

Clone this repository **outside** your project directories, then follow your platform below. Managed restricted launches qualify automatically when needed, so the first launch after a reboot can take longer.

### Linux / WSL

Prerequisites: rootless Podman, Python 3.9+, Bash, and GNU coreutils (see [docs/linux.md](docs/linux.md)).

```bash
# Make sure ~/.local/bin is on PATH (add this line to ~/.bashrc or ~/.zshrc)
export PATH="$HOME/.local/bin:$PATH"

# Run guided setup once from the checkout
cd /path/to/pi-container
./pi-container.sh --container-setup

# Start a session from any project directory
cd /path/to/my-project
pi-container
```

### macOS (Apple Silicon)

Install Podman via **Homebrew** rather than the desktop/app installer and ensure `~/.local/bin` is on your `PATH`. Stop `podman-machine-default` if it is running; `--container-setup` automatically initializes and manages a dedicated rootless `sandboxes` Podman Machine (4 CPUs, 8 GiB memory, 100 GiB disk, `/Users` and `/Volumes` mounted) and persists wrapper state, shared directories, mirror profiles, preferences, and toolchain recipes on the Mac under `~/.config/sandboxes/` (see [docs/macos.md](docs/macos.md)):

```bash
brew update && brew install podman

# Add ~/.local/bin to ~/.zshrc (open a new terminal or export it now)
export PATH="$HOME/.local/bin:$PATH"

# Run guided setup once from a shared checkout on the Mac
cd /path/to/pi-container
./pi-container.sh --container-setup

# Start a session from any shared project directory (starts/stops the machine automatically)
cd /path/to/my-project
pi-container
```

Both setup modes ask for the Podman Machine's CPU count and memory. To change
either value on an existing machine, follow setup's manual removal guidance
and rerun setup. Removing the machine deletes its guest-resident data.

### Windows (PowerShell 5.1 / 7)

Prerequisites: `podman.exe` (Podman 6.0+ recommended for host CA import), WSL, and PowerShell script execution enabled (`RemoteSigned`). Stop `podman-machine-default` if it is running; `--container-install` initializes and manages the shared dedicated `sandboxes` Podman Machine automatically and persists wrapper state, shared directories, mirror profiles, preferences, and toolchain recipes on Windows under `%USERPROFILE%\.config\sandboxes\` with user-only NTFS permissions (see [docs/windows.md](docs/windows.md)):

```powershell
# Install the managed command into %LOCALAPPDATA%\Programs\pi-container and run setup
cd C:\Work\pi-container
.\pi-container.ps1 --container-install

# Open a new PowerShell window, then start a session from any project folder
cd C:\Work\my-project
pi-container
```

## Everyday Usage

| Task | Command |
| --- | --- |
| Start an interactive session in the current project | `pi-container` |
| Run a command in the container shell | `pi-container --container-shell -c 'git status'` |
| Work inside a Git worktree (mounts parent directory) | `pi-container --container-git-worktree` |
| Add or list host toolchains | `pi-container --container-toolchain add <recipe.json>` / `list` |
| Add or list dependency mirror profiles | `pi-container --container-mirror add <profile.json>` / `list` |
| Run basic setup or refresh after an update | `pi-container --container-setup` (Windows: `.\pi-container.ps1 --container-install`) |
| Choose networking, paths and other setup options | `pi-container --container-advanced-setup` |
| Show all options and environment variables | `pi-container --container-help` |

## Network Modes

| `PI_CONTAINER_NETWORK` | Behavior |
| --- | --- |
| `provider` *(setup default)* | Restricted CONNECT proxy to the selected auth profile hosts + optional `/mirror/` |
| `offline` | No external network (`--network=none` + Landlock/seccomp guard); loopback only |
| `mirror` | Restricted read-only access to operator-approved dependency mirrors without provider access |
| `unrestricted` | Explicit ordinary runtime networking (same capability drop and resource budgets) |

Restricted modes never fall back to `unrestricted` automatically.

### Authentication & allowed provider hosts

| Method | How to authenticate | Allowed hosts |
| --- | --- | --- |
| `anthropic` | export `ANTHROPIC_API_KEY` (Windows: `$env:ANTHROPIC_API_KEY`) | `api.anthropic.com` |
| `openai` | export `OPENAI_API_KEY` (Windows: `$env:OPENAI_API_KEY`) | `api.openai.com` |
| `openrouter` | export `OPENROUTER_API_KEY` (Windows: `$env:OPENROUTER_API_KEY`) | `openrouter.ai` |
| `opencode-zen` | export `OPENCODE_API_KEY` (Windows: `$env:OPENCODE_API_KEY`) | `opencode.ai` |

> **Provider mode limit (residual exfiltration):** destination and TLS SNI binding cannot distinguish your credentials from attacker-supplied ones, so any allowed host listed above can receive workspace data sent with a foreign API key or account. Neither this disclosure nor reducing allowed hosts removes that channel; only `offline` mode starts without any external channel.

## Pi session notes

Pi runs tools without approval prompts. `PI_CONTAINER_YOLO` is accepted for
compatibility and has no effect on tool approval. Project trust controls
whether Pi loads project resources. Use `--approve` for one run or `/trust`
in Pi to save the decision.

On Linux, Pi reads `~/.pi` and `~/.agents` in shared mode. On desktop
Podman Machines the shared defaults are `pi-container/config` and
`shared/.agents` under the verified host sandbox root. Isolated mode uses
`pi-container/state` on desktop. Set `PI_CONTAINER_CONFIG_DIR` to an
eligible absolute configuration path in shared mode.

## Guides

| Guide | What it covers |
| --- | --- |
| [Linux & WSL](docs/linux.md) | Rootless Podman prerequisites, `podman.socket` (with/without systemd), direct launches, troubleshooting |
| [macOS (Apple Silicon)](docs/macos.md) | Homebrew Podman, dedicated `sandboxes` machine & auto start/stop, managed Mac command, verification |
| [Windows (PowerShell)](docs/windows.md) | Dedicated `sandboxes` WSL machine & auto start/stop, `--container-install` / uninstall, Host CA, toolchains, limits |
| [Toolchains & Container Tests](docs/toolchains.md) | Shared `/toolchains` library, the 9 standalone toolchain kits, custom recipes, session container engine & nested systemd |
| [Dependency Mirrors & Host CA](docs/mirrors.md) | `--container-mirror` profiles, `.sandbox-mirrors.json`, LAN/public registries, corporate TLS proxy CA trust |
| [Security, Mounts & Budgets](docs/security.md) | Workspace & Git worktree mounts, shared vs isolated state, capability drop, memory/CPU/process budgets, SELinux/AppArmor |

**Contracts & maintainers:** [Setup reference](docs/setup.md) · [Network contract](docs/network-contract.md) · [Validation record](docs/validation.md)

Shared components and user guides adopted from `sandbox-container` `sandbox-ref-59`.
