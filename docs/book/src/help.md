# Troubleshoot a problem

Start with the last step that succeeded. Do not keep repeating a failed sign-in or replace configuration to silence an error.

## “Session context is required”

Opening a shell selects a Deployment, not a Session. If you have already opened `my-check`, [verify its live identity](shell.md#3-open-a-named-session), then use `--session my-check` explicitly. If you just finished `qualify` or `workflow`, that Session is closed. [Open a new one](shell.md) or use [one workflow](automation.md).

## Local checks

| Symptom | What to do |
| --- | --- |
| Command not found | [Set the shortcut again](workspace.md#return-to-your-project). Confirm the [installed or checkout path](handoff.md#choose-your-command). Check Bash and `jq`. Use `ahri-tre` inside the Deployment shell. Don't reinstall just because it isn't on your search path. |
| Empty list or unknown Deployment | [Check the inventory](inventory.md) for your current OS account. Use the local folder name, not the host or profile. |
| Invalid inventory or duplicate ID | All entries must be valid, including ones not selected. Check for backup folders, links, unknown fields and duplicate Deployment IDs. Check your original records before changing any entry. |
| Missing bootstrap, checksum or Deployment ID mismatch | Stop. Verify the independently provided checksum, original connection file and intended Deployment. |
| Client diagnostics or registration failed | Check the approved version, complete package and platform. Review [WSL isolation](compatibility.md#wsl2-temporary-files-and-sign-out) or [Mac registration](client.md#check-the-installation). |

## Connection and cleanup

| Symptom | What to do |
| --- | --- |
| Certificate warning, timeout or unreachable callback | Check your VPN, hostname and browser trust against the published instructions. Never bypass TLS warnings. |
| Login fails | Confirm your authorized ORCID account and provider, especially Sandbox versus production. A browser login does not prove Client login. |
| Profile missing or not approved | Compare the Deployment instructions, inventory and published profile. Specify `--execution-profile` when several are approved. Don't guess another profile. |
| Wrong Datastore or Deployment | Stop before catalogue access. [Close your manual Session](cleanup.md) and ask the operator to reconcile the identities. |
| Busy Client or exclusive access refused | Find the original shell or owner. On Mac check for other Client commands across all Deployments. Do not force entry. |
| Cleanup not confirmed | Follow [interrupted cleanup](#interrupted-cleanup) before retrying. |
| SSH or console failed | Operators should [check SSH separately](status.md) and verify the expected installation and sudo policy. |

## Interrupted cleanup

If the original shell is still open, [finish signing out there](cleanup.md). If it is gone, a new shell cannot prove that your previous login ended. A stopped daemon, missing file or closed browser tab only tells you about this computer.

If sign-out is uncertain, contact your Deployment support team with the time and the step that failed. Ask them to check for an active login or Session and end it if necessary. Wait for confirmation before retrying. Don't delete credentials or locks or stop another person's daemon.

## Ask for help safely

Use your institution’s TRE support channel for site settings and access, or local IT for computer problems. Give your authorized support contact the platform, Client version, time, failed step and a sanitized error. Say whether the original terminal is still open. Do not send sign-in URLs, credentials, private keys, connection files, private identifiers, Session references, raw reports, logs or Study metadata.
