# Platform compatibility

**Shared-workspace agent CLI:** required for v0.19.1, experimental and not yet qualified on any target. Freehand on WSL2 AMD64 is the first proposed combination. [Shared mode](shared.md) uses the registered host Client, not the temporary WSL home described below.

**For live work, check approval before installing.** The first signed catalogue lists Linux Client **0.19.0** for WSL2 AMD64 only. Apple Silicon is being prepared for separate acceptance. You can still [browse and request access](access.md) or prepare a project without a Client.

| | [Windows with WSL2](wsl.md) | [Apple Silicon Mac](mac.md) |
| --- | --- | --- |
| Terminal | Linux inside WSL2 on 64-bit Intel or AMD | Native Terminal, not Rosetta |
| `uname -sm` | `Linux x86_64` | `Darwin arm64` |
| First catalogue | `x86_64-unknown-linux-gnu` | No approved target |
| Local checks | Standalone installation needs active systemd and temporary `/run`; Bubblewrap must create isolated environments | Offline preparation only; native registration and idle checks are development guidance |

**Mac Client support policy:** Apple Silicon Macs running macOS 15 Sequoia or later, with current applicable security updates.

A matching processor or successful dependency check is not approval. These steps don't cover native Windows, Windows on Arm or Intel Macs. For an unsupported computer ask IT about an approved workstation. Research tasks don't need SSH or a TRE administrator account.

## Workstation and Client versions

[Choose your command](handoff.md#choose-your-command) and run `"$TRE_USE" --version` for the workstation scripts. The scripts, native Client, Browser and Deployment are versioned independently. The handbook title is not a Client recommendation.

- For a new standalone installation, require both the site's exact approved Client and a current signed catalogue entry for that version **and** platform. Never select a version from a sample or a file alone.
- [Inspect existing software](client.md#find-an-existing-client) before downloading anything. Withdrawal does not remove installed software. If approval is uncertain, stop and confirm with your site before use.
- For v0.19.0, use [administrator settings](inventory.md#administrator-settings). Personal Browser downloads are disabled and unqualified. Newer script commands don't enable them.
- Personalised Browser downloads are a **mandatory v0.19.1 release requirement**, not an automatic site upgrade. New installations are designed to offer them by default to authenticated, admitted researchers. Administrators may disable or withdraw downloads. No separate permission to download is needed. Require a matching Browser, current trust, verified tools and the exact approved Client target. Keep administrator settings available, including for returning manual users.

The tagged **Production v0.1.0** book lacks the new Profile sections. A **Development v0.1.0** title can cover different commands. If a link lands at the top instead of the named section, instructions disagree, or the site hasn't confirmed the edition, [ask for the matching guide](help.md#ask-for-help-safely). Don't switch to Development to bypass missing support.

## WSL2: temporary files and sign-out

Each `shell`, `run`, `qualify` or `workflow` gets a temporary home folder. Your usual home files aren't available inside it. Files you create there disappear when the command ends.

**Deleting that temporary space is not the same as signing out.** If you close the terminal unexpectedly, the Client can lose its local sign-in information before it tells the Deployment to end your login. A login or Session may still be active there. In a manual shell, [close your Session, log out and stop the daemon](cleanup.md) before leaving. If the terminal is already gone, follow [interrupted cleanup](help.md#interrupted-cleanup).

## macOS: use one Client at a time

**Development only.** Unlike WSL2, native commands share your usual home, registration and Client state across terminals. Exiting a shell need not clear credentials or stop a daemon. Finish and [clean up](cleanup.md) one account and Deployment before starting another, including in other terminals. `qualify`, `workflow`, `shell` and `run` use a lock to prevent overlapping tasks. Other native Client programs may not respect that lock. If it is busy, return to the original terminal. Never delete the lock to force entry.
