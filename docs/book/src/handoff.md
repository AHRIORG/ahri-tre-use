# Get the right tools

You need two things: the **workstation scripts** (`tre-use`) and the **native Client** (`ahri-tre` and its background service, `ahri-tred`). The scripts select a Deployment and guide the Client through tasks. You don't need Docker, PostgreSQL or Rust.

## 1. Prepare your computer

Follow the checklist for [Windows with WSL2](wsl.md) or [Apple Silicon Mac](mac.md). Then return here. Use a normal user account and a private Bash terminal.

## 2. Get the workstation scripts from GitHub

The workstation scripts are public. No GitHub sign-in is required. If you already have the workspace, open it and skip the download. Otherwise, run:

```bash
git clone https://github.com/AHRIORG/ahri-tre-use.git
cd ahri-tre-use
```

The [repository](https://github.com/AHRIORG/ahri-tre-use) does not include the native Client or grant access to a Datastore.

Check the scripts before connecting:

```bash
./scripts/tre-use list
```

Expect a table. A header without rows is normal on a new computer. Run `./scripts/tre-use` commands from this folder unless a page says otherwise.

## 3. Find an existing Client

If your Deployment is already listed, try [Check this computer](check.md) before downloading anything. Otherwise, in Bash, look for the standard installation or a Client on your command search path:

```bash
if test -x "$HOME/.local/ahri-tre/current/bin/ahri-tre"; then
  (cd "$HOME/.local/ahri-tre/current" && pwd -P)
else
  type -a ahri-tre
fi
```

The first result is the full Client directory. If `type` lists a path ending in `/bin/ahri-tre`, the directory above `bin` is a candidate. Confirm it against your installation receipt. If several versions appear, use the one compatible with the Deployment. Do not infer the version from a shortcut or reinstall just because the search path is empty.

## 4. First Client installation only

Get the compatible release tag, installer checksum and current **`client.toml`** from your [Deployment's connection instructions](inventory.md#what-you-need). Obtain the matching `ahri-tre-admin` installer, Client package and verification files from your organization’s approved software channel. Choose the platform from your checklist. If the required release is missing, check your organization’s approved package archive. Do not substitute a newer tag.

Follow the [published Client installation procedure](https://ahriorg.github.io/ahri-tre-rs/stable/book/user-guide/installation.html#install-with-the-published-tooling) for your release. It covers verifying the download, registering your computer and installing the Client. Review the proposed paths and release before approving changes. Keep the receipt and job ID. If interrupted, resume the original job rather than installing again.

Return here **before signing in**. The workstation commands manage their own Client context. Don't start a separate daemon for them.

**Next:** [Configure a Deployment](inventory.md).
