# Windows with WSL2

For the first approved Client, use 64-bit Intel or AMD Windows with WSL2. In PowerShell, `wsl --list --verbose` should show version `2` for your distribution. If you do not yet have WSL2, follow [Microsoft’s WSL installation instructions](https://learn.microsoft.com/windows/wsl/install) and complete the Linux account setup first.

Open your Linux distribution (for example, **Ubuntu**) from the Windows Start menu. Run the commands below in that Linux terminal, not PowerShell. Use your Linux home folder rather than a Windows drive under `/mnt/`.

```bash
cd ~
uname -sm
```

Expect `Linux x86_64`. If the result differs, check [platform compatibility](compatibility.md) before continuing.

## Check the tools

```bash
command -v bash id awk jq tar sha256sum readlink bwrap
command -v python3 curl openssl
python3 --version
```

Expect one path per tool. The second line checks additional installer tools. Use Python 3.9 or newer for the installer. Only a public checkout needs Git (`git --version`). `bwrap` is the command provided by **bubblewrap**. It provides temporary isolation for `run`, `shell`, `workflow` and `qualify`. The experimental [shared route](shared.md) uses the registered host directly and needs Python 3.9+.

If tools are missing on Ubuntu, and you are allowed to install software, run:

```bash
sudo apt update
sudo apt install bash gawk jq tar coreutils ca-certificates bubblewrap python3 curl openssl util-linux
```

Review the package list before confirming. Repeat the tool check afterwards. If you need Git for a checkout, ask IT or install the `git` package too. If installation is blocked or Python is too old, ask IT for an approved environment. Run the remaining steps as your ordinary user, without `sudo`.

## Before a standalone Client installation

The native installer needs systemd running and `/run` on temporary storage to prepare the private credential directory. Check inside WSL2:

```bash
command -v systemd-tmpfiles findmnt
test -d /run/systemd/system && echo 'systemd active'
findmnt -n -o FSTYPE --target /run
```

Expect two paths, `systemd active`, then `tmpfs`. If not, stop and ask IT about [systemd in WSL](https://learn.microsoft.com/windows/wsl/systemd) and temporary storage. Don't create the directories yourself. Neither `install.py --check` nor `tre-use doctor` proves this setup.

**Next:** [Prepare a project](workspace.md#start-a-project-today) or [choose your tools](handoff.md). A tool path alone does not prove that isolation works: run [doctor](handoff.md#check-workstation-readiness) before connecting.
