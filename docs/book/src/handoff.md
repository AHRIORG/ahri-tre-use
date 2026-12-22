# Get the right tools

You need two things: the **workstation scripts** (`tre-use`) and the **native Client** (`ahri-tre` and its background service, `ahri-tred`). The scripts select a Deployment and guide the Client through tasks. You don't need Docker, PostgreSQL or Rust.

## 1. Prepare your computer

Follow the checklist for [Windows with WSL2](wsl.md) or [Apple Silicon Mac](mac.md). Then return here. Use a normal user account and a private Bash terminal.

## 2. Get the workstation scripts from GitHub

The workstation scripts are public. No GitHub sign-in is required. If you already cloned the tools, open the `ahri-tre-use` folder and skip the download. Otherwise, run:

```bash
git clone https://github.com/AHRIORG/ahri-tre-use.git
cd ahri-tre-use
```

The [repository](https://github.com/AHRIORG/ahri-tre-use) does not include the native Client or grant access to a Datastore.

### Check workstation readiness

Run this before configuring a Deployment, even if you haven't installed the Client yet:

```bash
./scripts/tre-use doctor
```

Read the result one line at a time:

- **pass** — the reported local check succeeded. On WSL this includes creating a temporary environment without network access.
- **info** — no action is needed to finish this check. No Client is normal on a new computer. If several are found, don't assume the latest is right for your Deployment.
- **fail** — follow the suggested fix, then repeat the command. For missing tools see [WSL2](wsl.md#check-the-tools) or [macOS](mac.md).

Doctor checks your computer, not your permissions. It does not install software, choose a Deployment, contact it, start a daemon or change a login. It does not need an inventory. Once you have one, use [check](check.md) for the specific Deployment.

To see which Deployments are configured:

```bash
./scripts/tre-use list
```

Expect a table. A header without rows is normal on a new computer. Run `./scripts/tre-use` commands from this folder unless a page says otherwise.

## 3. Find an existing Client

If your Deployment is already listed, try [Check this computer](check.md) before downloading anything. To see each Client version and its installation directory, run:

```bash
./scripts/tre-use doctor --show-paths
```

Each installation appears once, even if several shortcuts point to it. Paths can reveal your username, so leave out `--show-paths` when sharing a report. If several versions appear, confirm which one your Deployment needs before selecting it.

Doctor looks in your inventory, the standard `current` directory, native installation records for your home folder and your command search path. A version comes from the package manifest. That alone does not prove the package is genuine, registered or compatible with your Deployment.

To check just one **trusted** installation, supply its absolute directory, not the `bin` subfolder. For example, if you verified the standard installation:

```bash
./scripts/tre-use doctor --client-root "$HOME/.local/ahri-tre/current"
```

On macOS this explicit choice lets doctor run the package's registration check and ask whether its daemon is stopped. Automatic discovery never runs a discovered Client. If another workflow is busy, let its owner finish; never delete a lock or credential. On WSL, workstation commands run in isolation and do not require a registered host daemon.

## 4. First Client installation only

Get the compatible release tag, installer checksum and current **`client.toml`** from your [Deployment's connection instructions](inventory.md#what-you-need). Obtain the matching `ahri-tre-admin` installer, Client package and verification files from your organization’s approved software channel. Choose the platform from your checklist. If the required release is missing, check your organization’s approved package archive. Do not substitute a newer tag.

Follow the [published Client installation procedure](https://ahriorg.github.io/ahri-tre-rs/stable/book/user-guide/installation.html#install-with-the-published-tooling) for your release. It covers verifying the download, registering your computer and installing the Client. Review the proposed paths and release before approving changes. Keep the receipt and job ID. If interrupted, resume the original job rather than installing again.

Return here **before signing in**. The workstation commands manage their own Client context. Don't start a separate daemon for them.

**Next:** [Configure a Deployment](inventory.md).
