# Run a command or workflow

Choose `run` for one trusted command, `workflow` for an end-to-end task with human sign-in, or [a shell](shell.md) for several commands using the same Session.

## Check the selected Client version

After [local checks](check.md), run this from your [project workspace](workspace.md#return-to-your-project):

```bash
"$TRE_USE" run example -- ahri-tre --non-interactive version --format json
```

Everything after `--` is the executable and its arguments. Expect the native version result for your package; no browser is needed. The output is passed through, not wrapped as a `tre-use` result. `run` checks for an idle Client before and after. It does not sign you out for you. Don't split login, Session work and logout across separate `run` calls.

## List visible Studies once

Use this when another tool needs the result. For ordinary browsing use the TRE Browser. For a connection test without returning metadata use [qualify](qualify.md).

[Prepare your trusted browser and idle Client](qualify.md#prepare-for-sign-in). Choose **one** example below; each starts a fresh login.

```bash
"$TRE_USE" workflow example list-studies --datastore research \
  --execution-profile research-standard
```

Complete the ORCID prompt and wait for the command to finish. On success the workflow returns Study names and IDs only after verifying the Session, reading the catalogue and cleaning up. An empty list means no Studies were visible in this context. It does not mean the Datastore is empty.

## Count results without displaying names

This alternative runs in Bash. `--format json` changes the result, **not** the sign-in. Keep standard input and standard error attached to a private terminal. Do not enable shell tracing or capture sign-in prompts.

```bash
(
  set -o pipefail
  "$TRE_USE" workflow example list-studies --datastore research \
    --execution-profile research-standard --format json |
    jq -es 'if length == 1 and .[0].ok == true and
                  .[0].data.cleanup == "passed" and
                  (.[0].data.studies | type) == "array"
            then .[0].data.studies | length
            else error("Study discovery did not complete") end'
)
```

Expect a number, possibly `0`. Use the result only if the whole pipeline exits successfully. The filter receives the full private catalogue response even though it prints only a count. Do not log or export the response without authorization. See [what you may share with an agent](disclosure.md).

If the command fails, do not treat failure as zero results. [Confirm cleanup](help.md#interrupted-cleanup) before retrying. For unattended local checks use `list` or `check`, not an automated browser login.
