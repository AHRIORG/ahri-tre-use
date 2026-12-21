# Windows with WSL2

Open your Linux terminal in WSL2, not PowerShell. Use your Linux home folder rather than a Windows drive under `/mnt/`.

```bash
cd ~
uname -sm
```

Expect `Linux x86_64`. On GitHub, choose files marked `x86_64-unknown-linux-gnu` for a supported Linux distribution such as Ubuntu on WSL2.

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

Review the package list before confirming. Repeat the tool check afterwards. Use your **ordinary account**, not `sudo`, to run the Client. If Linux won't allow bubblewrap to create an isolated environment, check your [WSL setup](https://learn.microsoft.com/windows/wsl/systemd) and local security policy. Don't disable security controls to continue.

## What happens when you leave?

Each `shell`, `run`, `qualify` or `workflow` gets a temporary home folder. Your usual home files aren't available inside it. Files you create there disappear when the command ends.

**Deleting that temporary space is not the same as signing out.** If you close the terminal unexpectedly, the Client can lose its local sign-in information before it tells the Deployment to end your login. A login or Session may still be active there. In a manual shell, [close your Session, log out and stop the daemon](cleanup.md) before leaving. If the terminal is already gone, follow [interrupted cleanup](help.md#interrupted-cleanup).

**Next:** [Download the tools from GitHub](handoff.md#2-get-the-workstation-scripts-from-github).
