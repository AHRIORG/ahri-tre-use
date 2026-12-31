# Check this computer

Use these two commands before signing in, especially after switching computers or updating a Client. Run them from your [project workspace](workspace.md#return-to-your-project), not inside a Deployment shell.

## 1. Find the Deployment name

```bash
"$TRE_USE" list
```

Example with one Deployment configured for Client access only:

```text
DEPLOYMENT             CLIENT             SERVER             DATASTORES
example                0.19.0             -                  1
```

`CLIENT` and `SERVER` show the **expected** versions of your local Client and the remote software respectively. `DATASTORES` counts configured Datastores, not the ones you have permission to use. A dash means that capability is not configured. This reads the inventory offline, not the Client, bootstrap or current permissions. [Inspect the entry](inventory.md#use-an-existing-entry-first) for its type and exact selection. If there are no rows, [set up the inventory](inventory.md).

**Returning user?** If the expected entry is there, use it without reimporting. If `CLIENT` is `-`, stop: this entry is for administration only. Ask the owner about adding Client settings. A zero Datastore count means there is nothing to qualify yet. [Choose the appropriate update route](inventory.md#use-an-existing-entry-first) rather than adding another name for the same Deployment.

## 2. Check the selected entry

This runs Client software. [Confirm the trusted installation](client.md#check-the-installation) and the directory recorded in your entry first.

```bash
"$TRE_USE" check example
```

Example on WSL2:

```text
example (Linux x86_64): local checks passed
Client: 0.19.0, bootstrap checksum and identity verified, strict diagnostics passed
```

For a Client, `check` compares the bootstrap checksum and Deployment ID, verifies the executable version and platform, and runs strict local diagnostics. It does not independently verify the package archive. For the administration part of an entry, it checks only whether local SSH is available. An administration-only pass says nothing about a Client.

A pass does not recheck the Browser signature, current site trust, release catalogue or Datastore bindings. Compare the saved selection with your verified instructions or signed review before live use.

**If the checksum or identity differs, stop.** Compare your entry to the [current Deployment connection information](inventory.md#what-you-need). See [troubleshooting](help.md) for other failures.

**Success:** no remote connection, login or Session was opened. Nothing needs closing. To test actual access, [verify a Datastore](qualify.md).
