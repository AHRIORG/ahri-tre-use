# Open a shell and a Session

Use a shell when several commands need the same login. **You own cleanup.** If you only want to test the connection, [run `qualify`](qualify.md) instead.

## 1. Select a Deployment

Complete the [sign-in preparations](qualify.md#prepare-for-sign-in), then run this from your [project workspace](workspace.md#return-to-your-project):

```bash
"$TRE_USE" shell example
```

Look for `[tre-use:example] $`. This prompt means the Client and connection file are selected. It does **not** mean you are signed in or have selected a Datastore. Use `ahri-tre` in this shell; do not supply another `--config`.

## 2. Sign in and start the daemon

Run each command separately at that prompt. Complete ORCID sign-in in the trusted browser when prompted and return to this same terminal.

```bash
ahri-tre auth login
ahri-tre auth status --format json
```

Confirm success, the intended identity and Deployment before continuing. Keep status output private. A daemon is the local background process that forwards your requests.

```bash
ahri-tre daemon start
ahri-tre daemon status --format json
ahri-tre execution-profile list --format json
```

Require `data.running` to be `true` and confirm the approved profile is published. If an unexpected daemon is running, stop and check who owns it. If the profile is missing, compare the account and Deployment with the [connection information](inventory.md#what-you-need). Do not guess another profile.

## 3. Open a named Session

Choose an unused Session name. Replace the example profile with the one approved for your Datastore.

```bash
ahri-tre session open my-check --execution-profile research-standard --format json
ahri-tre --non-interactive --session my-check session status --format json
```

**Before reading the catalogue**, check the following fields in the status response against the expected values from your [Deployment connection information](inventory.md#what-you-need):

| Field | Expected value |
| --- | --- |
| `data.session.availability` | `live` |
| `data.session.session.deployment_id` | Your Deployment ID |
| `data.session.datastore_key` | Your Datastore key, here `research` |
| `data.session.datastore_id` | Your Datastore's unique ID |

If anything differs, do not read Studies. [Close what you opened](cleanup.md) and report the mismatch.

## 4. Use the verified Session

```bash
ahri-tre --non-interactive --session my-check datastore ping --format json
```

If it succeeds and you need the visible Studies, run:

```bash
ahri-tre --non-interactive --session my-check study list --format json
```

Treat the response as private. `--session my-check` supplies the context that a bare `study list` can lack. If the Session has been closed or reopened under the same name, verify the new opening again.

**Finish here:** [Close the Session, log out and exit](cleanup.md). Closing the terminal is not a substitute.
