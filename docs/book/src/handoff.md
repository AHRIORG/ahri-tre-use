# Get the workstation tools

Start in your [project workspace](workspace.md#start-a-project-today) with a Bash terminal prepared for [Windows with WSL2](wsl.md) or [Apple Silicon Mac](mac.md). You don't need a Client, a Deployment or a login for these steps.

## Download the scripts once

The workstation scripts are public. No GitHub sign-in is required. If you already cloned the tools, skip the download. Otherwise, run this once. The destination is in your home folder, outside the project:

```bash
git clone https://github.com/AHRIORG/ahri-tre-use.git "$HOME/ahri-tre-use"
```

The [repository](https://github.com/AHRIORG/ahri-tre-use) does not include the native Client or grant access to a Datastore.

## Check workstation readiness

Stay in your project folder. Set the shortcut to your trusted copy of the command, adjusting the path if necessary. Run `doctor` before configuring a Deployment, even if you haven't installed the Client yet:

```bash
export TRE_USE="$HOME/ahri-tre-use/scripts/tre-use"
"$TRE_USE" doctor
```

Read the result one line at a time:

- **pass** — the reported local check succeeded. On WSL this includes creating a temporary environment without network access.
- **info** — no action is needed to finish this check. No Client is normal on a new computer. If several are found, don't assume the latest is right for your Deployment.
- **fail** — follow the suggested fix, then repeat the command. For missing tools see [WSL2](wsl.md#check-the-tools) or [macOS](mac.md). If WSL blocks bubblewrap, ask IT about user namespaces and local security policy. Don’t disable security controls.

Doctor checks your computer, not your permissions. It does not install software, choose a Deployment, contact it, start a daemon or change a login. It does not need an inventory. Once you have one, use [check](check.md) for the specific Deployment.

To see which Deployments are configured:

```bash
"$TRE_USE" list
```

Expect a table. A header without rows is normal on a new computer. For offline work you can stop here. In a new terminal, [return to your project](workspace.md#return-to-your-project) and set the shortcut again.

**Next, for live access only:** [Find or install the Client](client.md).
