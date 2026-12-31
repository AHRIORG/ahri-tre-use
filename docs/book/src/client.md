# Find or install the Client

The **Client** connects to your Deployment. It includes the command `ahri-tre` and a background service called `ahri-tred`. For live work ask your site for the **exact release and platform** it approves. The [first signed catalogue](compatibility.md#workstation-and-client-versions) lists Linux 0.19.0 for WSL2 AMD64 only. A newer release is not a substitute.

## Find an existing Client

After [checking the tools](handoff.md#check-workstation-readiness), run this privately:

```bash
"$TRE_USE" doctor --show-paths
```

Discovery reads package information from inventory paths, the standard `~/.local/ahri-tre/current` location, available registrations and your command search path. It shows each physical directory once. Keep paths and reports private.

- **One matching Client:** compare the path and version with your trusted installation record. A package label doesn't prove where it came from.
- **Several Clients:** match both version and directory, not just the first result. If the Deployment is already listed, compare the `client.root` and `client.version` in its [private entry](inventory.md#configuration-reference). Don't change it to fit another installation.
- **None found:** discovery can miss an installation. In particular, it does not directly search the standalone installer’s `native/current` link. If you used that installer, [resolve its path](#check-the-installation) before considering a reinstall. Check your receipt or ask IT for the path, then [check that directory](#check-the-installation). If there really is no Client, choose the appropriate installation route below.

To see the recorded version and directory privately, replace `example` with the local name from `list`:

```bash
jq '.client | {version, root}' "$HOME/.config/ahri-tre-use/deployments/example/deployment.json"
```

If both values are `null`, the entry has no Client settings. Ask for [administrator settings](inventory.md#administrator-settings) rather than adding a duplicate. If records disagree, stop and [ask support](help.md#ask-for-help-safely). Don't run an unknown package to find out whether it works.

## Install a missing Client

If IT manages your Client, skip to [administrator-managed installation](#administrator-managed-installation).

**Standalone, WSL2 AMD64.** Start with the [independently verified installer](handoff.md#verify-the-installer). Use its folder and the same verified file. The following example is only for a site approving **0.19.0**. Preview the Client separately from the scripts:

```bash
python3 -I install.py --client 0.19.0
```

Check for `ahri-tre-0.19.0-x86_64-unknown-linux-gnu.tar`, its size and SHA-256. If the catalogue has expired, verification fails, or the version or platform is absent or withdrawn, **stop**. Check normal clock synchronization and ask support about current approval. Never change the clock to bypass expiry, use a cached archive, or choose “latest”.

If the scripts are not installed yet, [apply the workstation tools](handoff.md#apply-the-tools) first. After `doctor` and `list`, return to [Apply the Client](#apply-the-client) here. You don’t need to start the installer instructions again.

### Apply the Client

After the exact preview and [local tools check](handoff.md#check-workstation-readiness), finish any active Client work. Stay in the verified installer folder. Only if you agree to install the exact Client, run:

```bash
python3 -I install.py --client 0.19.0 --apply
```

This rechecks approval and the archive, then runs the native installer. Stay in your ordinary account. Local administrator consent may be needed to prepare secure credential storage; ask IT if unsure. Don't start a separate daemon or sign in yet. Keep the original receipt and the path printed at completion. [Check the installation](#check-the-installation) next. If interrupted, follow [recovery](#if-installation-stops).

### Administrator-managed installation

If your organization manages the Client, **don't layer the standalone installer over it**. Ask IT to confirm the installed release, physical directory and registration. Only if your integrator supplies `ahri-tre-admin`, follow [existing administrator-managed installations](https://ahriorg.github.io/ahri-tre-rs/stable/book/user-guide/installation.html#existing-administrator-managed-installations) for that release. Keep the receipt and job ID. Receiving `client.toml` alone does **not** mean you need this installer.

## Check the installation

[Select your trusted workstation command](handoff.md#choose-your-command). For a standalone installation, compare the installer’s printed path with your record. Resolve `current` to the actual package directory, not its `bin` folder. For a site-managed installation or a returning user checking a pinned directory, replace the path in the first line with the verified physical directory. If `current` has moved since setup, confirm the saved version is still approved; never silently retarget an entry. Stop on error.

```bash
client_root=$(cd -P "$HOME/.local/share/ahri-tre-use/installer/native/current" && pwd -P)
printf '%s\n' "$client_root"
```

After confirming the physical path, check only that trusted package:

```bash
"$TRE_USE" doctor --client-root "$client_root" --show-paths
```

Expect the selected Client version and physical directory, with no failures. This does not save a selection or authenticate the original download. On WSL2 this check uses isolated environments, not a running host daemon. The [shared route](shared.md) separately checks host registration. In the [Mac development route](mac.md), explicit selection can run native registration and idle checks; automatic discovery never does.

**Next:** If already configured, [check your entry](check.md). Otherwise [choose the settings route](inventory.md) for your site. For v0.19.0 use [administrator settings](inventory.md#administrator-settings) with the confirmed physical path and version. Installation alone does not grant access.

## If installation stops

Keep the original terminal, installer, receipt and any job ID private. Don't delete locks, installation history or credentials, redirect `current`, or start a second job. For standalone installation, keep `receipt.json` under `~/.local/share/ahri-tre-use/installer/native/` if created. Confirm the original operation has stopped and the same verified build is still approved before retrying the same request. For an administrator-managed job, resume the original job with your integrator. If the state is unclear, a build is withdrawn or the problem persists, [ask support](help.md#ask-for-help-safely) before retrying.
