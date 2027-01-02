# Apple Silicon Mac

**Offline preparation only.** Native Client qualification would not by itself establish [shared agent](shared.md) acceptance on Apple Silicon. The first signed catalogue has no Apple Silicon Client. A successful tool check does not change that. For live work ask IT for an approved workstation; do not install a Linux or unofficial Mac package. On Windows, follow [Windows with WSL2](wsl.md) instead.

**Mac Client support policy:** Apple Silicon Macs running macOS 15 Sequoia or later, with current applicable security updates.

This excludes Intel Macs. In **Apple menu → About This Mac**, check your macOS version. Check **System Settings → General → Software Update** with IT for applicable security updates. The 15.0 build target is not a recommendation to use an unpatched Mac. Meeting the policy does not mean a Client is available or that every system version has been tested.

## Open a Bash terminal

Press **Command–Space**, type **Terminal** and press **Return**. In the window that opens, type each command and press **Return**:

```bash
bash
uname -sm
```

Expect `Darwin arm64`. If your Apple Silicon Mac reports `x86_64`, quit Terminal. In Finder, open **Applications → Utilities**, select **Terminal** and press **Command–I**. If **Open using Rosetta** is selected, clear it. Reopen Terminal and repeat the commands.

## Check Git and install it if needed

Skip this section unless you need a public checkout or Git for your project. Git downloads the workstation scripts. To check that Git actually works, run:

```bash
git --version
```

If you see `git version` followed by a number, continue to [Check the other tools](#check-the-other-tools). Otherwise, macOS may offer to install the **Command Line Tools**. These include Git. You don't need the full Xcode app.

1. If the installation window is already open, go to step 2. If no window appeared and Git didn't report a version, run `xcode-select --install` in Terminal to request it.
2. Click **Install**. Read the licence agreement and click **Agree** if you accept it.
3. Leave your Mac connected to the internet while it downloads and installs the tools. When installation finishes, click **Done**.
4. Return to Terminal and run `git --version` again. Confirm that it now prints a version number.

If macOS says the tools are already installed but Git still fails, check **System Settings → General → Software Update** for Command Line Tools updates. If installation is blocked or Git still doesn't work, ask your IT support team before continuing.

## Check the other tools

```bash
command -v bash id awk jq tar shasum
```

Expect six paths, one per tool. If `jq` is missing and you already use Homebrew, run `brew install jq`. Otherwise, follow the [official jq installation instructions](https://jqlang.org/download/) for macOS or ask IT to install it. Repeat the check and confirm that `jq --version` prints a version.

**Next:** [Prepare a project](workspace.md#start-a-project-today) or [browse Studies](access.md).

## Native checks in development

The installer also checks for Python 3.9+, curl and OpenSSL. These prerequisites are not an invitation to install. Unlike WSL2, native workflows share persistent state. A package must be registered for your account; unpacking it isn't enough. With an explicitly trusted root, `doctor` checks registration and that the daemon is stopped. A lock or existing credential can block this check. Finish the original workflow first; never delete a lock or credential to force access. See [one Client at a time](compatibility.md#macos-use-one-client-at-a-time).
