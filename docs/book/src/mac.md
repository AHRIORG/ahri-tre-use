# Apple Silicon Mac

Use this page if you have a Mac with an Apple chip. On Windows, follow [Windows with WSL2](wsl.md) instead.

## Open a Bash terminal

Press **Command–Space**, type **Terminal** and press **Return**. In the window that opens, type each command and press **Return**:

```bash
bash
uname -sm
```

Expect `Darwin arm64`. If your Apple Silicon Mac reports `x86_64`, quit Terminal. In Finder, open **Applications → Utilities**, select **Terminal** and press **Command–I**. If **Open using Rosetta** is selected, clear it. Reopen Terminal and repeat the commands.

## Check Git and install it if needed

Git downloads the workstation scripts. To check that Git actually works, run:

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
command -v bash jq tar shasum
```

Expect four paths, one per tool. If `jq` is missing and you already use Homebrew, run `brew install jq`. Otherwise, follow the [official jq installation instructions](https://jqlang.org/download/) for macOS or ask IT to install it. Repeat the check and confirm that `jq --version` prints a version.

**Next:** Keep this terminal open and [set up your project workspace](workspace.md#start-a-project-today).
