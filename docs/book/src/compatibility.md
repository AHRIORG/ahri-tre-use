# Platform compatibility

Choose the instructions for the computer where you will run the Client. Use `uname -sm` in your terminal to identify the platform.

| | [Windows with WSL2](wsl.md) | [Apple Silicon Mac](mac.md) |
| --- | --- | --- |
| Terminal | Linux inside WSL2, not PowerShell | Native macOS Terminal, not Rosetta |
| Expected platform | `Linux x86_64` | `Darwin arm64` |
| Tools | Bash, Git, `jq`, `tar`, `sha256sum` and bubblewrap | Bash, Git, `jq`, `tar` and `shasum` |
| Client use | Each workflow has a temporary home and separate login state. | Use one account and Deployment at a time. The Client needs local registration. |
| When leaving a shell | Temporary files disappear; sign out first. | Client state can remain after exit; sign out first. |

Both platforms can check local settings, verify access, open an interactive shell, run a command and list visible Studies. For live work you need network access to the Deployment and a trusted browser for sign-in. Only [Deployment administration](status.md) requires SSH.

Use a Client release compatible with your Deployment. A newer download isn't necessarily compatible. These instructions don't cover native Windows, Intel Macs or Windows on Arm.

## Workstation and Client versions

Run `"$TRE_USE" --version` to identify your workstation tools. The Client and Deployment have independent versions. **Do not match their version numbers to the workstation version.**

- Offline workstation checks need no Client.
- For live work, use the exact native Client release approved for your Deployment and platform. [Find the installed Client](client.md), [check its version against your settings](check.md) and [verify access](qualify.md).
- There is no verified range of Client versions for all Deployments. `0.18.0-rc.3` in the examples is illustrative, not a support guarantee.

## WSL2: temporary files and sign-out

Each `shell`, `run`, `qualify` or `workflow` gets a temporary home folder. Your usual home files aren't available inside it. Files you create there disappear when the command ends.

**Deleting that temporary space is not the same as signing out.** If you close the terminal unexpectedly, the Client can lose its local sign-in information before it tells the Deployment to end your login. A login or Session may still be active there. In a manual shell, [close your Session, log out and stop the daemon](cleanup.md) before leaving. If the terminal is already gone, follow [interrupted cleanup](help.md#interrupted-cleanup).

## macOS: use one Client at a time

Finish and [clean up](cleanup.md) one account and Deployment before starting another, including in other terminals. `qualify`, `workflow`, `shell` and `run` use a lock to prevent overlapping tasks. Other native Client programs may not respect that lock. If it is busy, return to the original terminal. Never delete the lock to force entry.
