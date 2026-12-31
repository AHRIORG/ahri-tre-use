# Workstation coordination

The workstation provides `./scripts/tre-use doctor`, `list`, `check NAME`, `status NAME`,
`qualify NAME DATASTORE`, `shell NAME`, `run NAME -- COMMAND [ARG ...]` and
`workflow NAME list-studies --datastore DATASTORE`, plus the experimental
[shared host route](contracts/shared-workspace.md).
For authentication and live Datastore access use the [workstation procedures](book/src/index.md).

## What belongs in this repository

Use the TRE Browser (`ahri-tre-web`) for interactive catalogue exploration.
Before adding a workflow, check the current Browser, native tools and planned
upstream release. Explain which part of the task requires a workstation or is
impractical in the Browser. A missing Browser feature alone is not enough if
it belongs in the product or is already under development.

For example, `list-studies` verifies a complete login, Session and cleanup
cycle and can return structured output for automation. It is not a reason to
reproduce the Browser's Study and Dataset navigation here.

`tre-use` selects a [Deployment](../GLOSSARY.md) and prepares the workstation
for either an interactive environment or a repeatable workflow. Use Bash
compatible with the macOS system shell and `jq` for this coordination. Keep
native `ahri-tre` and `ahri-tre-admin` commands available instead of duplicating
catalogue, governance, query or maintenance commands.

## Project workspaces and agent assistance

Start the agent harness in the [project workspace](book/src/workspace.md),
not the tools checkout or an authenticated Client shell. Neither a folder nor
agent instructions confer access. The Study custodian controls classification:
a user may share authorized Low content with an external AI agent without a
separate agent approval. Keep High content in the Trusted runtime; a field
labelled metadata may still contain protected observations. See the
[disclosure guide](book/src/disclosure.md) and [example requests](book/src/agent.md).

For independent agent calls, `connect` establishes continuity in the registered
native environment. `session status`, `exec` and `disconnect` use that same
host from the project, not a persistent bubblewrap process or a new broker.
Bash and jq select and check the inventory; isolated-mode Python handles the
routing journal, process lifetime and control JSON. The native CLI handles work.

For [governed work](book/src/transformation.md), distinguish the project Git
revision from the workstation release and Client version. A local source path
alone does not cross WSL isolation. A file-only mount lacks Git context, and
`--source-file` does not bind the submitted SQL to the identified file. Do not
mount the user's entire workspace. In shared mode, run the native command from the actual
project. Match the SQL to the reviewed revision, pin inputs and target, and verify
native lineage. Use adds no approval or source-validation layer. Reconcile any
uncertain outcome before a retry.

## Choosing a Deployment

Keep one private directory per Deployment under
`~/.config/ahri-tre-use/deployments/`, with a declarative `deployment.json`
and the verified `client.toml` for Client use. Native tools
retain ownership of credentials and administration state. Keep site-specific
files outside Git; share only documentation and synthetic examples.

Require an explicit Deployment name for every targeted automation invocation.
An interactive environment can retain its selection for its own lifetime.
There is no global default. A reused hostname or stale administration alias
is not proof of identity. Compare live identities with independent expectations;
never rewrite the inventory to agree with a live response.

[Signed import and refresh](contracts/connection-v1/README.md) produce v2
records in the same inventory. Only the verified installer route supports
these operations. Use its launcher for a mixed inventory; the v0.1.0 source
tag reads v1 only. Never edit a signed record or convert a manual one.

## Private inventory v1

Configure each workstation separately. For v0.19.0 follow the
[administrator settings procedure](book/src/inventory.md#administrator-settings).
The [synthetic example](../examples/deployment.example.json) combines a Client
and operator console for offline tests. Its historical release candidate is
not an installation recommendation. Researchers should use the handbook's
Client-only template instead.

Replace the synthetic values with independently verified expectations before
use. Do not commit this file or put credentials, keys, passwords or tokens in
it. Keep directories owner-only (0700) and files private (0600). For Client
access place the unmodified, verified `client.toml` alongside `deployment.json`.
Never transfer a login, daemon state or SSH private key to another workstation.

- **Directory name:** local name starting with a letter or digit, then letters,
  digits, dots, underscores or hyphens. Use ASCII. Discovery scans non-hidden
  directories; avoid symlinks for the inventory, entries and JSON files.
- **`schema_version`** must be the number `1`. **`deployment_id`** is the
  lowercase UUID, unique across entries. `description` is optional text.
- Provide **`client`**, **`server`**, or both. Omit unused sections; do not use
  null or invent values. For `client` use the Client version without `v`, an
  absolute `root` containing `bin/ahri-tre` and `bin/ahri-tred`, and the
  lowercase 64-character `bootstrap_sha256` of the original public file.
  Prefer a persistent package root. A temporary root can disappear even while
  the inventory and bootstrap remain intact.
- For `server` use the release with `v`, the installation `layout`, an SSH
  `ssh_destination` of the form `user@host` and the absolute Server `prefix`.
  Routing and trust remain workstation-specific. A listed layout does not
  imply support in the single-host console script.
- **`datastores`** is optional, defaulting to an empty array. Record only
  approved associations. Each entry needs a unique `key`, a unique lowercase
  UUID `id` and one or more distinct `execution_profiles`. A profile selects
  one Datastore within a Deployment; several profiles can select the same one.
  No other fields are accepted in v1.

### Offline listing contract

`./scripts/tre-use list [--format text|json]` sorts by local name. A missing
inventory is empty and is not created. Text is the default; `-` means that
capability is not configured. JSON success has `ok: true` and a
`data.deployments` array of `name`, `client_version`, `server_version` and
`datastore_count`. An absent version is `null`. Counts are of configured
Datastores, not profiles or all Datastores on the Server.

A malformed entry, unsupported version or duplicate Deployment identity fails
the whole listing (exit 1), not a partial success. Text errors go to stderr;
JSON errors return `ok: false` and `error` without `data`. Usage errors exit 2.
The command reads no bootstrap, runs no native CLI and does not verify paths,
network, trust, login or permissions. Run `./tests/tre-use.sh` for the offline
contract with a temporary home.

## Workstation readiness

`tre-use doctor [--client-root DIR] [--show-paths] [--format text|json]` runs before selection.
[Setup instructions](book/src/handoff.md#check-workstation-readiness) explain the
readiness checks. Missing or multiple packages are informational; invalid package
files, wrong targets, conflicting expected versions and broken prerequisites fail.
Discovery deduplicates physical directories. It checks package metadata without
executing discovered Clients. Explicit selection bypasses inventory discovery and
allows the native read-only registration and daemon checks on macOS. It does
not persist a selection or replace `check NAME`.

Exit 0 means no reported failure, not that a Deployment is ready. Exit 1 means
a failed check; exit 2 indicates usage errors. JSON success has `ok: true` and
`data.checks` with `check`, `status` (`pass`, `info` or `fail`) and `message`.
Failure has `ok: false`, `error` and, when available, top-level `checks`.
Even without `jq`, doctor can report the missing dependency. Paths are hidden by
default. Only `--show-paths` reports each validated Client's physical directory
(`root` on its JSON check). Never include inventory names, identifiers or raw
tool diagnostics in the result.

## Local workstation check

```bash
./scripts/tre-use check example
./scripts/tre-use check example --format json
```

Use an explicit local name. The command checks the inventory, including duplicate
IDs, before selecting an entry. It supports native Linux x86_64 (WSL2) and
Darwin arm64. For each configured capability:

- **Client:** the bootstrap must be a readable regular file, not a symlink. Its
  SHA-256 and single canonical top-level `deployment_id = "..."` must match
  the inventory. This checks the native export format, not arbitrary TOML.
  Both `bin/ahri-tre` and `bin/ahri-tred` must be executable. `version` must
  report the expected Client release and platform. `doctor --strict` must
  report local-only success. Use only trusted package roots; this check runs
  software and does not verify archive provenance or startup registration.
- **Server:** only local `ssh -V` is run. No Server helper, SSH connection,
  credentials, installed Server release or host identity is checked.

On WSL, the Client probes in `check` require bubblewrap and run in a private namespace with
no external network, host login or daemon. On macOS only the native local
commands run, with the selected package prefix and explicit bootstrap; the
normal serialized access rules still apply. Neither branch signs in or starts,
retargets or stops a daemon. For TLS and live access use the separate
[workstation checks](book/src/qualify.md).

Success returns `ok: true` with `data.name`, `platform`, `client` (verified
version, bootstrap and doctor status) and `server` (`ssh_available`). An absent
capability is `null`. As with listing, failures return no partial data and a
nonzero exit. Run `./tests/tre-use-check.sh` with synthetic inputs; the Mac
branch simulation on Linux is not a substitute for a native Mac retest.

## Server status

`./scripts/tre-use status NAME [--check-ssh | --batch] [--format text|json]`
contacts the configured Server. Only `durable-single-host` entries with a
`server` section are supported. No Client, bootstrap, ORCID login or local
controller is required. The SSH destination must be an operator-approved,
pinned host or alias. Unlike the low-level adapter, inventory-based status
ignores `TRE_SSH_HOSTNAME` so another site's route cannot leak into this call.

- `--check-ssh` checks pinned SSH and remote prerequisites only. JSON returns
  `data.name`, `ssh: "verified"` and `console: null`. No sudo or Deployment
  verification occurs.
- Default text mode requires a terminal for remote sudo. `--batch` uses
  `sudo -n`. JSON always uses non-interactive SSH and, for console reads,
  `sudo -n`. A password requirement is a failure, not a reason to change policy.
- The [adapter](../scripts/server-status.sh) verifies installed ownership,
  role, layout, prefix, Deployment ID and the expected release before reporting
  status. The raw console document remains on the Server. Successful JSON
  contains `ok: true`, `data.name`, `data.ssh` and `data.console` with `role`,
  `release`, `observation`, `active_job` (boolean) and `acceptance_history`
  (`collected` or `not_confirmed`). On failure expect a nonzero exit and no
  usable status. Run in a private terminal to investigate a batch failure.

Success means a verified read, not a clean bill of health. Stop on an active job;
never resume it from this command. Historical acceptance is not a fresh probe.
`./tests/tre-use-status.sh` uses simulated SSH and sudo, not a live installation.

## Datastore qualification

```bash
./scripts/tre-use qualify NAME DATASTORE [--execution-profile PROFILE] [--format text|json]
```

This is a live, interactive Client workflow. No Server section or SSH is
required. The Datastore key must be in the selected inventory entry. A sole
approved profile is implicit. If several are approved, name one explicitly;
never infer it from the key. The Client checks from `check` must pass before
sign-in. Check [browser trust and isolation](book/src/qualify.md#prepare-for-sign-in)
first. Both standard input and standard error must be terminals, including for
JSON. Do not log the prompt or redirect it into the result.

The workflow requires an idle Client context, a new human login and a daemon
it starts itself. It confirms the profile is published, opens one named Session
and passes independent expectations to [the Session gate](../scripts/check-session.sh).
A live Deployment UUID, Datastore key and Datastore UUID match is required
before ping; ping must succeed before listing Studies. The response is discarded.
Success also requires closing the Session, logging out, stopping the dedicated
daemon and checking for a stopped daemon and absent credential. This does not
prove individual Study permissions.

JSON success contains `ok: true` and `data` with `name`, `datastore`,
`execution_profile`, `session: "closed"`, `ping: "passed"`, `study_list: "passed"`
and `cleanup: "passed"`. Failures exit nonzero without partial success. The
[offline suite](../tests/tre-use-qualify.sh) uses a synthetic inventory and
Client. Its terminal tests require Linux, bubblewrap and util-linux `script`;
the simulated Apple Silicon path is not a native Mac test.

## Study discovery workflow

```bash
./scripts/tre-use workflow NAME list-studies --datastore DATASTORE [--execution-profile PROFILE] [--format text|json]
```

`list-studies` is a built-in read-only workflow, not a path to an executable.
It uses the same approved Datastore/profile selection, private terminal, fresh
login, daemon and Session lifecycle as [qualification](#datastore-qualification).
Unlike `qualify`, it intentionally returns private catalogue metadata.

Before ping, require a live Session in the expected Deployment and Datastore
with both Session and Runtime login UUIDs. After a successful ping, read native
`study list` once. Check that the response carries the same Session reference
and Datastore and that every Study reference has kind `study`, the expected
Datastore UUID and a valid object UUID. Return only the name and ID of each
Study, not the raw response, descriptions, domains, tags or login details.
The count is the number returned by that call, not a Server-wide total.

The launcher withholds results until Session close, logout, daemon shutdown
and the idle check succeed. A malformed row, failed read, identity mismatch
or unconfirmed cleanup fails the whole workflow without partial results.
JSON success contains `ok: true` and `data` with `name`, `datastore`,
`execution_profile`, `studies` (an array of `{name,id}`) and `cleanup: "passed"`.
An empty array is a successful read. Usage errors exit 2; operational errors
exit nonzero with no `data`. Test with `tests/check-session.sh` and
`tests/tre-use-qualify.sh`. See [operator steps](book/src/automation.md#list-visible-studies-once).

## Interactive shell

`./scripts/tre-use shell NAME` takes only a Deployment name. It requires a
private terminal on stdin, stdout and stderr, not a pipe, JSON format or a
command string. It uses the Client portion of `check`, regardless of whether
SSH is configured. Like `qualify`, it requires a fresh Client context: one
bubblewrap namespace for the lifetime of the WSL shell or the registered
Mac prefix under the same exclusive lock as qualification. Existing credentials,
a non-stopped daemon or unreadable status prevent entry.

The prompt shows the local name. Bash skips user startup files and disables
history. The `ahri-tre` function runs the selected executable with its explicit
`--config` and rejects another `--config`. These are safeguards against mistakes,
not a restricted shell. A separate process or absolute executable can bypass
the function. Do not change Deployments inside the shell. No profile or Session
is selected and the inventory does not enforce permissions on native commands.

[Work interactively](book/src/shell.md) and clean up
before `exit`. On a normal exit, a non-idle Client triggers an offer to return
to the same environment. The launcher independently rechecks local idle state
and fails if it cannot confirm cleanup; otherwise it preserves the shell exit
code. Local idle state is not proof of remote revocation. Neither check closes
Sessions, logs out or stops a daemon on the user's behalf.

`tests/tre-use-shell.sh` exercises the CLI with a temporary inventory. Terminal
tests on Linux use bubblewrap, `timeout` and util-linux `script` with a fake
Client, including a simulated Mac environment.

## Run one command

`./scripts/tre-use run NAME -- COMMAND [ARG ...]` uses the same Client-only
checks and idle-state requirements as `shell`, without requiring a terminal.
Supply one trusted executable and its arguments after the required `--`.
`tre-use` does not evaluate a shell string. The child owns stdin, stdout and
stderr, including `--format` options. There is no `tre-use` JSON envelope or
output filtering. Check the exit status **and** the native result before use.

- `TRE_DEPLOYMENT` names the local entry. `CLIENT_CONFIG` and `AHRI_TRE_PREFIX`
  point to the selected bootstrap and package **inside** the environment.
  Calling `ahri-tre` by name via `PATH` supplies that bootstrap, even inside a
  child script. A conflicting `--config` is rejected. Absolute paths and
  scripts that replace `PATH` can bypass this convenience. It is not an
  authorization boundary or a sandbox for untrusted code.
- On WSL the command runs from `/work` with `scripts/` mounted read-only, the
  isolated Client, a temporary home and system tools, not the host checkout or
  user files. Networking is available. On Mac it runs in the caller's directory
  under the registered prefix and shared `.qualify.lock`. Only one Client
  workflow can run there at a time.
- The child must finish all work, including any Session, login and daemon
  cleanup, before returning. No cleanup prompt or automatic logout is provided.
  On normal return the launcher checks local idle state again. A nonzero child
  status is preserved; unconfirmed cleanup turns a zero status into 1. Failures
  before execution include invalid usage (2) and invalid inventory (1).

[Run examples](book/src/automation.md) use local reads only. The
[offline tests](../tests/tre-use-run.sh) use a synthetic Client on Linux,
including a simulated Mac registration, lock and private credential directory.

## Ownership and cleanup

An automated workflow closes the Sessions it opens, including on failure.
An interactive user controls the lifetime of their Sessions. Neither takes
over an existing login, daemon or Session. Preserve the [platform-specific
isolation rules](book/src/compatibility.md): on WSL keep the entire
isolated workflow in a single invocation; on macOS serialize access.
