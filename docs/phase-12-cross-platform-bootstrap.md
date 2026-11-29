# Phase 12 — P4 cross-platform dependency bootstrap

## Objective

Provide a predictable, idempotent way to install the minimum machine prerequisite (Git) on Linux, macOS, and Windows, while keeping Claude Code installation and authentication explicit and local.

## Supported package managers

| Platform | Detection order | Git install command | Privilege behavior |
|---|---|---|---|
| Linux | apt-get, dnf, pacman, zypper | Native package-manager install | Requires an already elevated terminal; no automatic sudo |
| macOS | Homebrew | brew install git | Runs as the current user |
| Windows | winget, Scoop, Chocolatey | Git for Windows package | winget uses user scope; Chocolatey requires an already elevated terminal |

Only the first detected manager for the host OS is selected. Unknown platforms and missing package managers produce a manual-action result; the tool does not guess commands.

## Commands

~~~bash
python3 installer/bootstrap.py plan
python3 installer/bootstrap.py apply --yes
~~~

The plan is read-only and prints JSON describing the detected platform, package manager, exact argument vector, privilege requirement, and expected side effects. apply --yes is the only path that executes the package manager.

## Safety invariants

- Python 3.10+ is required to run the utility.
- Only Git is installed automatically. Claude Code installation is kept separate because its official installation flow can change; this utility never executes a downloaded shell script or PowerShell payload.
- Claude Code authentication, OAuth/session files, API keys, environment variables, MCP credentials, SSH keys, and private Brain data are never read.
- Commands are argument arrays passed to subprocess with shell=False; no shell interpolation is used.
- The utility never invokes sudo, runas, UAC, or another elevation mechanism. If the selected manager needs administrator privileges, the user must start an elevated terminal explicitly.
- Existing packages are not upgraded or removed. If Git is already on PATH, the plan is a no-op.
- The tool does not edit project files, provider settings, PATH, shell profiles, or global Claude configuration.
- No configuration backup is created because the operation does not modify user configuration. Package-manager transaction history remains owned by the operating system.

## Verification and limits

The test suite uses mocked platform detection and package-manager execution. CI runs it on Ubuntu, macOS, and Windows. These tests verify plan selection, idempotence, explicit confirmation, privilege boundaries, argument-array execution, and post-install verification. They do not install packages or claim that a real host has been provisioned.

P4 remains in progress until cross-platform CI passes and a real-machine smoke test is reviewed. P5 project attachment, P6 Claude runtime compatibility, and P7 usage-aware recovery remain planned.
