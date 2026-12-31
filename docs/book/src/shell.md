# Open a shell and a Session

For an agent or several independent processes in your project directory, see [shared native Sessions](shared.md) instead. An isolated shell cannot attach to a host login.

Use a shell when several commands need the same login. **You own cleanup.** If you only want to test the connection, [run `qualify`](qualify.md) instead.

## 1. Select a Deployment

Complete the [sign-in preparations](qualify.md#prepare-for-sign-in), then run this from your [project workspace](workspace.md#return-to-your-project):

```bash
"$TRE_USE" shell example
```

Look for `[tre-use:example] $`. This prompt means the Client and connection file are selected. It does **not** mean you are signed in or have selected a Datastore. Use `ahri-tre` in this shell; do not supply another `--config`.

## 2. Sign in and start the daemon

Run each command separately at that prompt. Keep the login command running. Open its private link in your trusted browser, confirm the provider and ORCID account used for approval, authorize and return to this same terminal. Wait for success before running status. Never paste the link into an agent or support message.

```bash
ahri-tre auth login
ahri-tre auth status --format json
```

Require `ok: true` on each JSON result. Check `data.deployment_id` against the saved UUID and `data.issuer` and `data.subject` against your expected sign-in provider and account. This issuer identifies the login provider, not the signed file’s Browser origin. If uncertain, [sign out](cleanup.md) and check with support. Keep status output private. A daemon is the local background process that forwards your requests.

```bash
ahri-tre daemon start --format json
```

Require `data.action` to be `started`. If it says `already_running`, that daemon kept its original settings. Stop and [ask its owner for help](help.md#interrupted-cleanup); don't stop someone else's daemon.

```bash
ahri-tre daemon status --format json
ahri-tre execution-profile list --format json
```

Require `data.running` to be `true` and confirm the approved profile is published. If an unexpected daemon is running, stop and check who owns it. If the profile is missing, [clean up](cleanup.md) and compare the account and Deployment with the [connection information](inventory.md#what-you-need). Do not guess another profile.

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
| `data.session.session.runtime_login_id` | `data.runtime_login_id` from your login status |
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

Check that `data.session.session` in the list result matches the opening you verified, including `session_id` and `runtime_login_id`. `data.studies` is the visible catalogue, not the same as **My Studies** in Profile. An empty array is a valid result. A failed request is not an empty list.

## Choose permitted work

**Existing Study:** if authorized to inspect its Datasets, replace `Visit Example` with the exact Study name you verified. This read lists Dataset registrations and versions, not rows:

```bash
ahri-tre --non-interactive --session my-check --study 'Visit Example' dataset list --include-versions --format json
```

Check the intended version and [conditions of use](access.md#explore-a-study). Keep results private. Stop on ambiguity or denial; [check permissions](access.md#current-permissions) rather than trying another identity. For more work, consult the [native CLI manual](https://ahriorg.github.io/ahri-tre-rs/stable/book/cli/manual.html) for your release. Keep the shell’s fixed configuration and your actual Session name; don't repeat direct Client startup.

**Creator with no Studies:** confirm [current creation permission](access.md#current-permissions) for this Datastore. If you came straight from Profile, [start at step 1](#1-select-a-deployment) to open and verify a Session first. Approval doesn't create a Study. Agree the name, external ID, Study type and Domain with the site before following the [Study registration instructions](https://ahriorg.github.io/ahri-tre-rs/stable/book/cli/study.html#ahri-tre-study-add). `study add` is a write, not a connection test. If you lack those details, sign out and prepare [offline](workspace.md).

**Finish here:** [Close the Session, log out and exit](cleanup.md). Closing the terminal is not a substitute.
