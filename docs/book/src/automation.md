# Run a command or workflow

For repeated calls from the project directory, use the experimental [shared native Session](shared.md). The one-shot commands below do not attach to that Session.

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

Expect a number, possibly `0`. Use the result only if the whole pipeline exits successfully. The filter receives the full private workflow result (including Study names and IDs) even though it prints only a count. Do not log or export the response without authorization. See [what you may share with an agent](disclosure.md).

If the command fails, do not treat failure as zero results. [Confirm cleanup](help.md#interrupted-cleanup) before retrying. For unattended local checks use `list` or `check`, not an automated browser login.

## What about R or Python?

You can develop scripts locally with fictional data. Python used by the installer is not a TRE analysis package. The [Rust binding status](https://ahriorg.github.io/ahri-tre-rs/dev/book/bindings.html#current-package-status) describes separately versioned packages; their tests do not establish compatibility with Client v0.19.0. No live R or Python procedure is qualified here. Use the [verified shell steps](shell.md) or the experimental [shared route](shared.md) for CLI work.

## Shared workspace examples

Use a verified [shared connection](shared.md) and replace these fictional names. The first example streams CSV to stdout. It requires authorized Low-risk inputs. No global Study selector is needed for `query`.

```bash
inputs='[{"alias":"visits","asset":{"kind":"name","study":{"kind":"name","name":"Example"},"name":"visits","asset_type":"dataset"},"version":"1.0.0"}]'
"$TRE_USE" exec research -- query --inputs "$inputs" \
    --sql 'SELECT count(*) AS n FROM visits' --format csv --to -
```

**Write example, not a connectivity test.** Only for an authorized output and reviewed, committed SQL in `src/count.sql`. In the same Bash terminal, with `inputs` set as above, this creates a **High** version even for Low inputs. Compare the file, SQL, Git revision, destination and input versions before submission. Use the [transformation guidance](transformation.md) to check the result.

```bash
sql=$(cat src/count.sql) &&
  "$TRE_USE" exec research -- --source-file src/count.sql --study 'Example Output' \
    dataset transform --dataset counts --description 'Example counts' \
    --inputs "$inputs" --sql "$sql" --max-rows 10000 --max-transfer-seconds 60 --format json
```

Shell command substitution trims trailing newlines. `--source-file` does not validate SQL equivalence. For a lost result, reconcile the output before any retry. [Disconnect](shared.md#finish-or-recover) when finished.

### Language bindings

Python (`ahri-tre-py`), R (`ahri-tre-r`) and Julia (`ahri-tre-jl`) are separate packages, not requirements for this CLI route. A compatible ABI 2 binding can in principle select the opening using `{"ref": ...}` around `data.session.session` from live status, in the same registered environment with matching bootstrap. Its own client registry need not see the CLI default. Verify native library, ABI, protocol and wrapper versions before use. No binding is qualified by the CLI examples.
