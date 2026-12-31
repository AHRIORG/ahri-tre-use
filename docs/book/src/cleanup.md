# Close a Session and exit

**Connected with `tre-use connect`?** Use [disconnect](shared.md#finish-or-recover) in the host workspace instead of these manual steps.

These instructions are for a **manual** `[tre-use:example] $` shell. A successful `qualify` or `workflow` has already cleaned up. Do not run extra cleanup from another terminal.

Stay in the original shell. Run **one command at a time**, checking success before continuing. Skip any resource you did not open. If you neither signed in nor started a daemon, go straight to `exit 0`. If login succeeded but the daemon never started, log out and skip daemon shutdown. If you are unsure what started, [check with support](help.md#interrupted-cleanup) before exiting.

1. Close each Session you opened. Substitute its actual name:

   ```bash
   ahri-tre session close my-check
   ```

2. Sign out of your dedicated login:

   ```bash
   ahri-tre auth logout
   ```

3. Stop only the daemon you started. Check for `data.running: false` and `data.status: "stopped"`:

   ```bash
   ahri-tre daemon stop
   ahri-tre daemon status --format json
   ```

4. Leave the Deployment shell:

   ```bash
   exit 0
   ```

**Success:** your original workstation prompt returns without a cleanup warning. You can now choose another Deployment using `"$TRE_USE" shell` with its own name. Changing a configuration path cannot retarget a running daemon.

These steps leave your installed software, settings and access rights in place. They don't sign you out of the TRE Browser. Return to **Signed-in account → Profile** to [check permissions](access.md#current-permissions) or choose **Sign out** in the Browser when done. If you need access removed, contact the site or Study team; deleting files or logging out does not withdraw permissions.

## If the shell asks you to return

Answer **`y`** to return for manual cleanup. This opens a fresh shell in the same Client context. Use the actual Session name, not a variable from the previous shell.

If any cleanup step fails, keep the terminal open and [ask for help](help.md). Never delete a lock or credential to clear the warning. Closing a window can leave a login active in the Deployment even if the local files are gone. See [interrupted cleanup](help.md#interrupted-cleanup).
