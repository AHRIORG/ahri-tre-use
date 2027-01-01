# Get the workstation tools

`tre-use` is the command that checks your computer and runs the Client with your chosen settings. It isn't the Client itself. Use a private Bash terminal as your ordinary user. Check [your platform](compatibility.md) first.

- **Already have tools?** [Choose your command](#choose-your-command). Don't install again just to check.
- **New WSL2 workstation for live work?** Use the [verified installer](#verify-the-installer) unless your organization supplies the software. No GitHub account, Git checkout, Client, inventory or TRE sign-in is needed.
- **Working from source?** A [public checkout](#download-the-scripts-once) can support offline checks and manual settings with a separately trusted Client. It is not a verified installation.

## Verify the installer

For WSL2 AMD64, follow the [standalone Client procedure](https://ahriorg.github.io/ahri-tre-rs/stable/book/user-guide/installation.html#standalone-client-for-wsl2-amd64). Use its **workstation installer** link to a specific revision, not the later administration package. If the standalone section is missing, stop and ask your site for the approved instructions.

For the [experimental shared Session](shared.md), use the independently verified workspace-capable installer and a signed catalogue listing matching tools and skill. The first catalogue's tools do **not** include this route. Check the tools revision at preview, not just the version number. If your guide points to the older installer or the catalogue still selects the original tools, stop and ask support. Never add missing files to an installed tree.

Stay in this handbook for settings: older Rust instructions may mention a personal file, but v0.19.0 requires [administrator settings](inventory.md#administrator-settings). Check [WSL2 credential prerequisites](wsl.md#before-a-standalone-client-installation) before applying the Client. If a return link takes you to another edition, go back to the handbook you started with.

1. Obtain the expected **SHA-256** (a fingerprint of the exact `install.py` file) from your organization through a separate trusted channel. A checksum beside a download is not an independent check.
2. Save the linked file as `install.py` in an unused private folder outside your project. For example, in [WSL2](wsl.md) create a folder, then copy the installer link address from the procedure and substitute it for `URL` below. Run one line at a time; stop on any error.

   ```bash
   mkdir -m 700 "$HOME/tre-setup"
   cd "$HOME/tre-setup"
   curl -q --fail --proto '=https' --output install.py 'URL'
   sha256sum install.py
   ```

3. Compare **all 64 characters**. If either value is missing or they differ, don't run the file. [Ask support](help.md#ask-for-help-safely) for the correct source and independent fingerprint. Never pipe a download into a shell.
4. Only after a match, check local dependencies. Run from the same folder, without `sudo`:

   ```bash
   python3 -I install.py --check
   ```

   `-I` isolates Python from personal settings. A pass means the installer found its prerequisites, not that a Client is available. If a tool is missing, [check WSL2 tools](wsl.md#check-the-tools) and repeat this step.

## Preview and install the tools

A **catalogue** is a signed list of approved downloads. The verified installer checks it online. Preview the workstation scripts first:

```bash
python3 -I install.py
```

Expect `ahri-tre-use-` followed by a source revision, the archive size and SHA-256, then `Preview only`. This does not install anything. For a new live setup, [preview the exact Client](client.md#install-a-missing-client) too, before committing to changes.

### Apply the tools

Finish active workflows first. **Only if you agree to install or update the scripts**, run:

```bash
python3 -I install.py --apply
```

`--apply` is your consent, not another preview. Each apply fetches and checks the catalogue again, then checks the selected archive before unpacking. A preview does not reserve a release. Stop on a verification error or unexpected selection. Don't replace an existing unmanaged command to get past a refusal. Installing the scripts does not install a Client. [Select the installed command](#choose-your-command) and check readiness before [applying a Client you previewed](client.md#apply-the-client).

## Download the scripts once

**Alternative, not an extra installer step.** If your site accepts a source checkout, use Git and its approved revision. For example, this public source release supports manual entries; it does not include the newer signed settings commands and cannot list an inventory containing signed entries. Use the approved installer launcher for a mixed inventory. No GitHub sign-in is required. Skip this if you already have a trusted checkout.

```bash
git clone --branch v0.1.0 https://github.com/AHRIORG/ahri-tre-use.git "$HOME/ahri-tre-use"
```

A clone copies source, not native software, release verification or access rights. Don't run an installer from a checkout merely because the repository is public.

## Choose your command

In Bash, `type -a tre-use` shows what the bare name would run, including aliases and other copies on your search path. “Not found” can simply mean neither copy is on that path. Check your installation record. Choose **one** trusted absolute path in each new terminal.

For the verified installer:

```bash
export TRE_USE="$HOME/.local/bin/tre-use"
```

**Or**, for the checkout above:

```bash
export TRE_USE="$HOME/ahri-tre-use/scripts/tre-use"
```

For site-supplied tools use the path your administrator verified instead. Check the path before running the second line:

```bash
printf '%s\n' "$TRE_USE"
"$TRE_USE" --version
```

Use `"$TRE_USE"` throughout, even when both copies exist. A matching version number alone does not distinguish them or prove authenticity.

## Check workstation readiness

```bash
"$TRE_USE" doctor
"$TRE_USE" list
```

- **pass** means that local check succeeded. On WSL2 this includes creating a temporary environment without network access.
- **info** can mean no Client or several Clients. [Check the installation record](client.md#find-an-existing-client) before deciding what to use.
- **fail** means stop and correct the reported problem first. For blocked namespaces ask IT about WSL2 and local security policy. Never disable security controls.

With no directory specified, `doctor` discovers packages without running them or choosing one. `list` shows configured Deployments. A header without rows is normal on a new computer. Neither command contacts the TRE, starts a background service or checks permission. For offline preparation, stop here.

**Next:** [Find or install the Client](client.md), or [request access in the Browser](access.md).

## Signed settings prerequisites

**Development only; not required for administrator settings.** Signed import and refresh need independently confirmed origin, current trust information, verified tools and the exact approved active Client under the workstation installer. A checkout alone isn't enough. Neither command installs the Client.

In addition to the installer prerequisites, use Python 3.9+ with `cryptography` (Ed25519 support) and, before Python 3.11, `tomli`. Check the same isolated Python the commands use:

```bash
python3 -I -c '
import sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
if sys.version_info < (3, 11):
    import tomli
else:
    import tomllib
'
```

Success is silent. If a module is missing, ask IT for an approved Python environment where this check passes. Packages installed only for your user may be invisible in isolated mode. A pass does not enable downloads or qualify the site.
