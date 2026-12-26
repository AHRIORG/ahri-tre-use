# Configure a Deployment

Most people need just **one entry** for their institution's official TRE. Reuse it across projects and Datastores on that Deployment. Add a separate entry only if you need to connect to another Deployment.

Your **Deployment inventory** is a private list of the AHRI-TRE Deployments you have configured on this computer. Only their connection records are stored here. Listing them does not contact a Deployment or prove you have access.

## Use an existing entry first

```bash
"$TRE_USE" list
```

If the intended Deployment is listed, [check the entry](check.md). Don't create a second one for the same Deployment ID.

## What you need

Look for your Deployment's published connection instructions in your organization's trusted software or project area. There is no universal GitHub download for these files. If the settings aren't published, request the current **Deployment connection information**, not access to the host.

| File | Where it comes from |
| --- | --- |
| `client.toml` | The Deployment's exported Client connection and trust settings. One current export can serve several users and Datastores. Don't write it yourself. |
| `deployment.json` | Your local record. Use a trusted template if available, or prepare a Client-only entry using the example below. The Client directory is specific to your computer. |
| `config.toml` | The Deployment's Application configuration. It stays with the Deployment. **You don't need it.** |

Check the Deployment ID, Trusted runtime hostname, expected checksum of `client.toml`, compatible Client version and Datastore details against a trusted source independent of the download. Use the published network, sign-in provider and browser instructions. Neither GitHub access nor these files give you permission to read data.

## What is a Datastore key?

A **Datastore key** is the short name the Deployment uses to look up a Datastore. It is **not a secret or password**. For example:

- `example` is your local **Deployment name**. You choose it.
- `research` is the **Datastore key** within that Deployment. You don't choose it. Another Deployment can also have a `research` key.
- The **Datastore UUID** is the unique identifier of the actual Datastore. Check this as well as the key so that a reused name doesn't silently select different data.
- `research-standard` is an **Execution profile** used to open a Session. Several profiles can lead to the same Datastore.

For a new entry, get the key, UUID and permitted profiles from the Deployment's connection information. They are **not in `client.toml`**. The list of profiles after login shows display information, not a verified key and UUID pair.

For an existing entry, read its configured keys and profiles privately. Replace `example` with your Deployment name:

```bash
jq -r '.datastores[]? | [.key, (.execution_profiles | join(", "))] | @tsv' \
  "$HOME/.config/ahri-tre-use/deployments/example/deployment.json"
```

The first column is the key you use in `"$TRE_USE" qualify example research`. This is a local lookup, not a live access check.

## Add a new entry

1. Agree on a local name. Start with a letter or digit; use only letters, digits, dots, hyphens and underscores. The name is the folder name, **not** an SSH alias or profile.
2. In Bash, create a new private folder. Replace `example` first. Stop if the folder exists or a command fails.

   ```bash
   entry="$HOME/.config/ahri-tre-use/deployments/example"
   (umask 077 && mkdir -p "$(dirname "$entry")" && mkdir "$entry")
   ```

3. Save your `deployment.json` and, for Client access, the unchanged `client.toml` directly in this folder. Use regular files readable only by your account. No shortcuts, symbolic links, credential files or extra backup folders in the inventory. Keep these files out of both your [project workspace](workspace.md) and the tools checkout.
4. Check the values below against the independently verified connection information **before running any Client executable**. If a file is wrong, obtain the current export and matching settings. Don't edit the bootstrap to change a hostname or compute a new expected checksum from a suspect file.

## Configuration reference

For a Client-only entry, use this structure in a plain-text editor. Replace the example IDs, version, [Client directory](client.md#find-an-existing-client), checksum, key and profile. Keep `schema_version` at `1`.

```json
{
  "schema_version": 1,
  "deployment_id": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
  "client": {
    "version": "0.18.0-rc.3",
    "root": "/example/client",
    "bootstrap_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
  },
  "datastores": [{
    "key": "research",
    "id": "cccccccc-cccc-4ccc-8ccc-cccccccccccc",
    "execution_profiles": ["research-standard"]
  }]
}
```

- `deployment_id` and each Datastore `id` are lowercase UUIDs. The Deployment ID must match the original `client.toml`.
- `client.root` is the physical absolute directory **containing** `bin/`, not the executable, a `~` path or an unverified location. `version` has no leading `v`. The hash is 64 lowercase hexadecimal characters.
- Each Datastore needs a distinct key and ID and at least one approved profile. A profile name can occur only once across the entry. `description` is optional. Unknown fields are rejected.
- For administration, you can add [console settings](status.md) or use an administration-only entry. At least one of `client` and `server` is required.

**Next:** [Verify the local configuration](check.md). No logout is needed.
