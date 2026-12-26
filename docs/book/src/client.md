# Find or install the Client

For live work you need the **Client** (`ahri-tre` and its background service, `ahri-tred`). Start after the [offline workstation checks](handoff.md#check-workstation-readiness) pass. Keep the same terminal open. You don't need to sign in or create an inventory entry yet.

## Find an existing Client

If `"$TRE_USE" list` already showed your Deployment, [check the existing entry](check.md) before downloading anything. Otherwise, ask your organization for the [compatible Client release](compatibility.md#workstation-and-client-versions) for the Deployment you intend to use. Don't assume the newest release is suitable.

If `doctor` found no Client, skip to [Install a missing Client](#install-a-missing-client). Otherwise, show the installation directories:

```bash
"$TRE_USE" doctor --show-paths
```

Each installation appears once, even if several shortcuts point to it. Paths can reveal your username, so leave out `--show-paths` when sharing a report. If several versions appear, confirm which one your Deployment needs before selecting it.

Doctor looks in your inventory, the standard `current` directory, native installation records for your home folder and your command search path. A version comes from the package manifest. That alone does not prove the package is genuine, registered or compatible with your Deployment.

If you have a trusted installation of the right release, [check that installation](#check-the-installation). Otherwise, follow the installation steps below.

## Install a missing Client

Get the release tag, installer checksum and current **`client.toml`** from your organization's trusted connection instructions. Keep these files outside your project. Obtain the matching `ahri-tre-admin` installer, Client package and verification files from your organization’s approved software channel. Choose `x86_64-unknown-linux-gnu` for WSL2 AMD64 or `aarch64-apple-darwin` for Apple Silicon. If the required release is missing, check your organization’s approved package archive. Do not substitute a newer tag.

Follow the [published Client installation procedure](https://ahriorg.github.io/ahri-tre-rs/stable/book/user-guide/installation.html#install-with-the-published-tooling) for your release. It covers verifying the download, registering your computer and installing the Client. Review the proposed paths and release before approving changes. Keep the receipt and job ID. If interrupted, resume the original job rather than installing again.

Return here **before signing in**. The workstation commands manage their own Client context. Don't start a separate daemon for them.

## Check the installation

On macOS, unpacking the Client isn't enough. The installer must register it for your account so it can store sign-in information securely. If registration fails, check the directory against your installation receipt. Don't install over it.

To check just one **trusted** installation, supply its absolute directory, not the `bin` subfolder. For example, if you verified the standard installation:

```bash
"$TRE_USE" doctor --client-root "$HOME/.local/ahri-tre/current"
```

On macOS this explicit choice lets doctor run the package's registration check and ask whether its daemon is stopped. Automatic discovery never runs a discovered Client. If another workflow is busy, let its owner finish; never delete a lock or credential. On WSL, workstation commands run in isolation and do not require a registered host daemon.

If the checks pass, keep the Client directory and version handy for your private inventory.

**Next:** [Configure a Deployment](inventory.md).
