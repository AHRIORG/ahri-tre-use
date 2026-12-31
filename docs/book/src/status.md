# Check Deployment status

**For authorized operators only.** This reads the installed console of a single-host Deployment. It does not open a Datastore Session, submit jobs or perform upgrades. It is not a workstation controller's `target status`.

## Before connecting

In a private terminal, [set the command shortcut](workspace.md#return-to-your-project). Confirm the exact Deployment, host, SSH user, installation prefix, expected release and authority to read the console. Verify the SSH host key through a trusted channel and configure the approved alias and non-interactive SSH authentication. Do not disable host verification. The remote host needs Bash, `sudo` and `jq`.

Example administration-only `deployment.json` for the [private inventory](inventory.md). If a Client entry already exists for this Deployment, use only an existing **manual** file with the approved `server` section, not a duplicate entry. Never edit an imported entry; ask the installation owner about separate operator setup.

```json
{
  "schema_version": 1,
  "deployment_id": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
  "server": {
    "version": "v0.19.0",
    "layout": "durable-single-host",
    "ssh_destination": "operator@tre.example.org",
    "prefix": "/example/server"
  }
}
```

Use the installed release tag **with** `v`. A local `check` confirms only that the SSH program is available for this entry.

## 1. Test the SSH connection

```bash
"$TRE_USE" status example --check-ssh
```

Success verifies pinned SSH and remote prerequisites. No `sudo` is run and neither the console nor Deployment identity has been verified yet. If the host key differs, stop and contact the host owner.

## 2. Read the console

In a private terminal, with approval to use remote `sudo`:

```bash
"$TRE_USE" status example
```

Respond only to the expected remote prompt. The command verifies the installed owner, Deployment ID, installation prefix, layout, application role and release. An unexpected identity or release is a reason to stop, not to edit the inventory to match.

| Result | What it means |
| --- | --- |
| `installed-owner` | The installed console reports ownership of this Deployment. |
| `Active job: none` | No active job is reported. This is not approval for an upgrade. |
| Active job present | Review the original job with its owner. Do not resubmit it. |
| `Acceptance history: collected` | Historical checks were collected, not rerun now. |

`--batch` and `--format json` do not prompt. A refusal can mean interactive sudo is required. Do not grant new privileges to make a batch check pass. The command finishes the SSH connection; no Client cleanup is needed.
