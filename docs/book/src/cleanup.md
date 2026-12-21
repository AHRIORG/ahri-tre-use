# Close a Session and exit

These instructions are for a **manual** `[tre-use:example] $` shell. A successful `qualify` or `workflow` has already cleaned up. Do not run extra cleanup from another terminal.

Stay in the original shell. Run **one command at a time**, checking success before continuing. Skip any resource you did not open. If you never signed in or started a daemon, go straight to `exit 0`.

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

**Success:** your original workstation prompt returns without a cleanup warning. You can now choose another Deployment using `./scripts/tre-use shell` with its own name. Changing a configuration path cannot retarget a running daemon.

## If the shell asks you to return

Answer **`y`** to return for manual cleanup. This opens a fresh shell in the same Client context. Use the actual Session name, not a variable from the previous shell.

If any cleanup step fails, keep the terminal open and [ask for help](help.md). Never delete a lock or credential to clear the warning. Closing a window can leave a login active in the Deployment even if the local files are gone. See [interrupted cleanup](help.md#interrupted-cleanup).
