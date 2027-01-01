# Troubleshoot a problem

Start with the last step that succeeded. Do not keep repeating a failed sign-in or replace configuration to silence an error.

- [Missing download or settings failure](#configuration-recovery) · [interrupted import or refresh](#interrupted-settings-update)
- [Local checks](#local-checks) · [connection and permissions](#connection-and-cleanup) · [lost Session or login](#interrupted-cleanup)
- [Ask for help safely](#ask-for-help-safely)

## Configuration recovery

**First, identify the last step that worked.** A Browser error doesn't change your saved settings. A download isn't an import. If a save may have started, [check the outcome first](#interrupted-settings-update). For later problems, see [local checks](#local-checks) or [live access](#connection-and-cleanup). For v0.19.0 use [administrator settings](inventory.md#administrator-settings); personal downloads and signed updates below are conditional development features only.

For all cases, if the next step is unclear or doesn't work, [ask for help safely](#ask-for-help-safely). Never send the file, identifiers, login links or raw output.

### In Profile or Downloads

| What you see | What to do |
| --- | --- |
| No download action | This doesn't establish a denial. A disabled service can remove the action while setup help remains. For a new manual setup use the site's [administrator route](inventory.md#administrator-settings). For a signed entry, keep it intact and ask about service availability; don’t replace it manually. Don't ask for privileged access. |
| No eligible Datastores | Check that you used the right ORCID account. If you’re not yet admitted, [request Study access or Study creation permission](access.md#choose-the-right-request) in the intended Datastore. Wait for the grant, then reload the list in Profile. If you already have a grant, [check current permissions](access.md#current-permissions) and ask the site team to check admission and eligible profiles. Keep existing settings. |
| Temporarily unavailable or too many requests | Wait for the service or ready announcement. There is no automatic retry; closing tabs won’t immediately release offers. Use **Refresh session** when offered, or reload choices manually when ready. Don't keep opening tabs. |
| Browser login expired or account changed | Sign in again, verify the ORCID iD and start a new selection. Don't reuse choices from the old login. |
| Offer expired | **Refresh choices**, recheck every selection, then press **Download workstation configuration** separately. The two-minute offer isn't a file. |
| Selection no longer available | No partial download is offered. Use **Reload Datastores** and select again. If a choice disappeared, check with the site. |
| Timeout or lost reply after Download | Check Downloads before trying again. For an unexpected response or uncertain file, don't import; confirm with the site team. |
| File expired or too old to finish | Get a fresh file from the approved site. The one-hour window starts at issue. Don't change your clock. Previously saved settings aren't timed out by this. |

### During import or refresh

A refusal **before the switch** leaves the previous entry in place or the new name unused. Some failures give only a general verification message. Don't assume the cause or keep retrying. If uncertain, follow [interrupted settings update](#interrupted-settings-update).

| What you see | What to do |
| --- | --- |
| Wrong Browser origin | Decline before contact. Check the independent HTTPS origin, not the Runtime or file. For import correct `--origin`; refresh can't change issuer. |
| Wrong Deployment or issuer | Stop. Compare the site, account, original ID and local name. Use a new name only for a genuinely different Deployment. Ask support about an identity change. |
| File unreadable, invalid or modified | Confirm the exact [private path](inventory.md#locate-the-file) and ownership. Never repair or re-encode the download. Get a new original; report suspected tampering privately. |
| Site verification unavailable, changed or unexpected | Stop on certificate warnings. Confirm network, service availability, issuer and any planned trust change with support. Use a fresh download only after confirmation. Never bypass TLS or supply a key from the file. |
| Missing, unsupported, changed or withdrawn Client | [Check the active installation](client.md#check-the-installation) and current platform approval. Ask IT for the exact approved build or a supported alternative. Keep the inventory; don't install a nearby version. |
| Python dependency missing | [Check isolated Python](handoff.md#signed-settings-prerequisites). Ask IT for the required modules. Manual entries don't need the signed import modules. |
| Local name already used | [Inspect that entry](inventory.md#use-an-existing-entry-first). Choose a different unused name only for a different Deployment. Don't overwrite the folder. |
| Deployment already configured under another name | Use the existing name. Compare Deployment IDs privately, then check the entry or update it by its original route. |
| Refresh refuses a manual entry | Keep both files. [Request manual updates](inventory.md#correct-or-update-manual-settings). Don't change the schema number or import over it. |
| Older revision or conflicting change at the same revision | Don't roll back. Ask the site to confirm the current revision and issue a fresh file. A different subset alone is allowed. |
| Key or Execution profile now points to a different Datastore | Stop. This could redirect work, even if an earlier selection was removed. The site must reconcile the binding; never erase local history to force it. |
| Inventory, installer or Client busy | Find the original job or owner. Finish all workflows and native callers normally, including other Deployments. Never remove locks or credentials. If no owner is known, ask IT. |
| Atomic update unavailable | The filesystem couldn't make the required single switch. Keep the old entry and ask IT about supported local storage. Don't move files into place by hand. |
| Software installation interrupted | This isn't a settings update. Keep the receipt and job ID. Follow [original installation recovery](client.md#if-installation-stops), not import or refresh. |

### Interrupted settings update

Finish or confirm the end of the original command before starting anything else. Signed updates prepare both files in a private temporary folder. One **atomic switch** makes the whole pair visible together. A hard stop may leave a hidden staging directory. Keep it private and ask IT to handle leftovers; don't promote it, merge files or delete the inventory.

| Operation | Before the switch | After the switch, even without a success message |
| --- | --- | --- |
| First import | No new entry | The complete new entry is present |
| Refresh | The complete previous entry remains | The complete replacement is present |

1. [Select the approved launcher](handoff.md#choose-your-command) and run `"$TRE_USE" list`. If listing fails, stop. If a new import is absent, double-check your account and name. Only retry [import](inventory.md#import-settings) if the Deployment is not configured and the file is still valid. A missing **previously configured** entry needs support.
2. If the name exists, [inspect the record](inventory.md#use-an-existing-entry-first). Compare the issuer, Deployment ID, physical Client, bootstrap fingerprint, revision **and every Datastore and profile** with what you reviewed. A revision or count alone doesn't distinguish two selections. Confirm the Client is trusted, then run `"$TRE_USE" check example` with your local name.
3. If the intended pair is present and passes, [finish the saved-entry steps](inventory.md#after-saving); don't import again. If the verified old pair remains and a change is still needed, [refresh](inventory.md#refresh-settings) with a valid file and review again. An identical verified refresh needs no replacement.
4. A mixed, unverifiable or damaged pair is **not** an expected intermediate state. Stop on a failed check or uncertainty. Keep both files untouched and [contact support](#ask-for-help-safely).

For an interrupted **manual** copy, use [manual correction](inventory.md#correct-or-update-manual-settings) instead. If you were signing in or already working, [confirm Session cleanup](#interrupted-cleanup); checking files cannot end a login.

## “Session context is required”

Opening a shell selects a Deployment, not a Session. If you have already opened `my-check`, [verify its live identity](shell.md#3-open-a-named-session), then use `--session my-check` explicitly. If you just finished `qualify` or `workflow`, that Session is closed. [Open a new one](shell.md) or use [one workflow](automation.md).

## Local checks

If `check` fails, don't connect. It didn't change your settings or sign you in. Verify the original records, then correct only a [manual entry](inventory.md#correct-or-update-manual-settings) or ask for recovery of a signed one.

| Symptom | What to do |
| --- | --- |
| Wrong handbook section or unknown signed command | Check the [edition and supported versions](compatibility.md#workstation-and-client-versions). The v0.1.0 source tag lacks `import` and `refresh`. Don’t change a manual entry, try a different site or assume a newer version is approved. |
| Command not found | [Set the shortcut again](workspace.md#return-to-your-project). Confirm the [installed or checkout path](handoff.md#choose-your-command). Check Bash and `jq`. Use `ahri-tre` inside the Deployment shell. Don't reinstall just because it isn't on your search path. |
| Empty list or unknown Deployment | [Check the inventory](inventory.md) for your current OS account. Use the local folder name, not the host or profile. |
| Invalid inventory or duplicate ID | All entries must be valid, including ones not selected. Check for backup folders, links, unknown fields and duplicate Deployment IDs. Check your original records before changing any entry. |
| Missing bootstrap, checksum or Deployment ID mismatch | Stop. Verify the independently provided checksum, original connection file and intended Deployment. |
| Client diagnostics or registration failed | Check the approved version, complete package and platform. Review [WSL isolation](compatibility.md#wsl2-temporary-files-and-sign-out) or [Mac registration](client.md#check-the-installation). |

## Connection and cleanup

| Symptom | What to do |
| --- | --- |
| Certificate warning, timeout or unreachable callback | Check your VPN, hostname and browser trust against the published instructions. Never bypass TLS warnings. |
| Login fails | [Confirm cleanup](#interrupted-cleanup), then confirm your authorized ORCID account and provider, especially Sandbox versus production. A browser login does not prove Client login. |
| Execution profile missing or not approved | Compare the Deployment instructions, inventory and published profile. Specify `--execution-profile` when several are approved. Don't guess another profile. |
| Previously working permission withdrawn | Stop affected work. [Check current permissions](access.md#current-permissions) for the right account and Datastore. A file, refresh or earlier approval cannot reinstate admission, Study access or creation rights. Ask the site or Study team about review. [Close any open Session](cleanup.md). |
| Admission withdrawn | Stop work and [close your Session](cleanup.md). Withdrawal can prevent a new Session even with intact settings. Ask the site about any existing Session. It cannot recall saved files. Losing only Study access or creation permission need not remove admission. |
| Wrong Datastore or Deployment | Stop before catalogue access. [Close your manual Session](cleanup.md) and ask the operator to reconcile the identities. |
| Busy Client or exclusive access refused | Find the original shell or owner. On Mac check for other Client commands across all Deployments. Do not force entry. |
| Cleanup not confirmed | Follow [interrupted cleanup](#interrupted-cleanup) before retrying. |
| SSH or console failed | Operators should [check SSH separately](status.md) and verify the expected installation and sudo policy. |

## Interrupted cleanup

If the original shell is still open, [finish signing out there](cleanup.md). If it is gone, a new shell cannot prove that your previous login ended. A stopped daemon, missing file or closed browser tab only tells you about this computer.

If sign-out is uncertain, contact your Deployment support team with the time and the step that failed. Ask them to check for an active login or Session and end it if necessary. Wait for confirmation before retrying. Don't delete credentials or locks or stop another person's daemon.

## Ask for help safely

In the Browser, look for **Support**. Use your institution’s TRE support channel for site settings and access, or local IT for computer problems. Give your authorized support contact the platform, tools and Client versions, time, failed step and a sanitized error. For example: “WSL2, refresh stopped after the save prompt. The entry is listed and the local check passed. How can I confirm the change?” Say whether the original terminal is still open. Do not send sign-in URLs, credentials, private keys, connection files, private identifiers, Session references, raw reports, logs or Study metadata.

## Shared connection recovery

These steps are for [shared native Sessions](shared.md), not `shell` or `qualify`.

- **Registration or diagnostics failed:** check the physical approved Client root and registered user, systemd and temporary `/run` on WSL. Ask IT to check registration; do not manufacture a credential directory. Check that the agent uses the same home and native configuration environment as the researcher.
- **Busy:** let the active command finish. `rate_limited` at `request_admission` indicates contention; `precondition_failed` there can mean a missed admission window. Neither proves expiry. A failed request isn't an empty list. Check the original operation before considering another submission.
- **Identity mismatch or unavailable opening:** stop ordinary work. Check `session status NAME --format json`. In the original environment, use `exec NAME --native -- session list --include-unavailable --format json` and `exec NAME --native -- daemon status --format json`. Keep results private. Never substitute a same-name replacement. Coordinate other Sessions with their owners before disconnecting. A changed default alone doesn't require reconnecting.
- **Authentication:** normal credential rotation keeps the same login. A direct login has a twelve-hour absolute limit and may end sooner. For `authentication_rejected` or missing credentials, check native `auth status` privately. Distinguish a temporary outage from a rejected login. Resolve the old state before fresh private ORCID; a new login cannot inherit the opening.
- **Interrupted setup or cleanup:** use `disconnect NAME` for verified owned state. If ownership is unknown, inspect the original native context privately with support. Once reconciled, use literal native commands for any remaining exact close, dedicated logout and owned daemon stop, in that order. Check `revoked: true` at logout and stopped status. Never stop another daemon or use blanket close. A lost logout response can leave no local credential and **unknown remote revocation**. Ask the site to reconcile. Only once locally idle, `disconnect NAME --forget` removes a stranded local record and deliberately returns nonzero: it cannot certify remote cleanup. Never delete credentials, locks or routing files to force a pass.
