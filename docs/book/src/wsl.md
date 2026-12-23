# Windows with WSL2

On a Mac, use [Apple Silicon Mac](mac.md) instead. On Windows, if you do not yet have WSL2, follow [Microsoft’s WSL installation instructions](https://learn.microsoft.com/windows/wsl/install) and complete the Linux account setup first.

Open your Linux distribution (for example, **Ubuntu**) from the Windows Start menu. Run the commands below in that Linux terminal, not PowerShell. Use your Linux home folder rather than a Windows drive under `/mnt/`.

```bash
cd ~
uname -sm
```

Expect `Linux x86_64`. If the result differs, check [platform compatibility](compatibility.md) before continuing.

## Check the tools

```bash
command -v bash git jq tar sha256sum bwrap
```

Expect one path per tool. `bwrap` is the command provided by **bubblewrap**. It gives each workstation task its own temporary space so it won't reuse a different login.

If tools are missing on Ubuntu, and you are allowed to install software, run:

```bash
sudo apt update
sudo apt install bash git jq tar coreutils ca-certificates bubblewrap
```

Review the package list before confirming. Repeat the tool check afterwards. Confirm that `git --version` and `jq --version` each print a version. Run the remaining steps as your ordinary user, without `sudo`.

**Next:** Keep this terminal open and [set up your project workspace](workspace.md#start-a-project-today).
