# Platform compatibility

Choose the instructions for the computer where you will run the Client. Use `uname -sm` in your terminal to identify the platform.

| | [Windows with WSL2](wsl.md) | [Apple Silicon Mac](mac.md) |
| --- | --- | --- |
| Terminal | Linux inside WSL2, not PowerShell | Native macOS Terminal, not Rosetta |
| Expected platform | `Linux x86_64` | `Darwin arm64` |
| Tools | Bash, `jq`, `tar`, `sha256sum` and bubblewrap | Bash, `jq`, `tar` and `shasum` |
| Client use | Each workflow has a temporary home and separate login state. | Use one account and Deployment at a time. The Client needs local registration. |
| When leaving a shell | Temporary files disappear; sign out first. | Client state can remain after exit; sign out first. |

Both platforms can check local settings, verify access, open an interactive shell, run a command and list visible Studies. For live work you need network access to the Deployment and a trusted browser for sign-in. Only [Deployment administration](status.md) requires SSH.

Use a Client release compatible with your Deployment. A newer download isn't necessarily compatible. These instructions don't cover native Windows, Intel Macs or Windows on Arm.
