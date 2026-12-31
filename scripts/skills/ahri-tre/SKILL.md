---
name: ahri-tre
description: AHRI-TRE project work. Use for workstation checks, TRE CLI automation, Study discovery or access requests, Dataset analysis, governed imports, transformations and exports, or TRE bindings in Python, R or Julia.
---

# Work from the project workspace

## Decide what may reach the agent

Tool results count as disclosure, including stderr. Before opening files, narrow the task to the user's selected inputs. Use public metadata and synthetic examples freely. The user may share authorized Low-risk content even with an external agent. For High-risk content, prepare code against approved definitions and fictional records; real rows, previews and protected counts stay inside the Trusted runtime. Report only permitted references and lineage. If classification or authority is unclear, ask the user to check with the Study custodian first.

Keep private inventory, connection files, credentials, sign-in links and authentication logs out of agent tools, chat and Git. Keep the agent outside the Deployment shell.

## Choose the route

- **Ordinary discovery:** direct the user to their institution's TRE Browser. Check Current Datastore, then **Studies → Explore metadata → Assets**. Select the intended version and check conditions, provenance and **View data dictionary**. Ask for only the published definitions needed.
- **Missing access or denial:** have the user check their account and Datastore in **Signed-in account → Profile**. For existing Studies check **My Studies**, apply via **Studies → Request Study access**, track in **My requests**. For creation check **Current Study creation permission** and use **Request permission to create Studies**. Approval history is not current authority. Stop on denial rather than switching identities.
- **Repeatable work:** automate local checks directly. For authenticated work prepare a command or script the user runs in a separate private terminal. For project code, the user may also have `ahri-tre-py` (Python), `ahri-tre-r` (R) or `ahri-tre-jl` (Julia). Check the available package's version, documentation and Client compatibility before using its API. Use the CLI if support is unconfirmed; leave package setup to the user.

## Automate with the CLI

1. Use the user's trusted `tre-use` workstation command (`"$TRE_USE"` below). If unset, ask for its path. For readiness run `"$TRE_USE" doctor --format json`. For target selection run `"$TRE_USE" list --format json`. The workspace never selects a Deployment. With no configured target, continue offline or direct the user to site setup instructions.
2. Before live work, confirm the Deployment name, Datastore key and approved Execution profile with the user. Run `"$TRE_USE" check NAME --format json`. Stop on failure or identity mismatch. A local pass does not prove access. For structured results require exit zero and one JSON object with `ok: true` before reading `data`.
3. Pick the smallest operation below. Replace placeholders with shell-quoted confirmed values. For writes, show the exact target, inputs, versions and effects for approval first. Preparing, committing, pushing and submitting are separate decisions.

| Goal | Command |
| --- | --- |
| Check the selected native Client without login | `"$TRE_USE" run NAME -- ahri-tre --non-interactive version --format json` |
| Test access only | `"$TRE_USE" qualify NAME KEY --execution-profile PROFILE` |
| Feed visible Studies to a local tool | `"$TRE_USE" workflow NAME list-studies --datastore KEY --execution-profile PROFILE --format json` |
| Several commands in one Session | `"$TRE_USE" shell NAME` |

`run` passes through native output and expects an idle Client before and after. Never split authentication across `run` calls. For the other three routes, have the user handle ORCID privately. JSON does not remove sign-in. Keep stdin and stderr on their private terminal. Ask only for the permitted outcome and cleanup status.

For `qualify` and `workflow`, require successful verification and cleanup before using a result (`data.cleanup == "passed"` for the JSON workflow). An empty `data.studies` means none visible in this context; failure means unknown. After interruption, confirm cleanup before retrying. Resolve the original outcome of a write before resubmitting.

### Build a native Session procedure

Follow the matching workstation handbook's [shell procedure](https://ahriorg.github.io/ahri-tre-use/stable/book/shell.html) for private login, daemon startup and opening a named Session. Keep the shell's fixed configuration. Before any reads, verify the live Session against the expected Deployment, runtime login, Datastore key and ID. Recheck after reopening even if the name is unchanged.

For example, inside that shell, list registrations rather than rows:

```bash
ahri-tre --non-interactive --session "$session" --study "$study" dataset list --include-versions --format json
```

Use the confirmed Session and exact Study name. Check the installed Client's command help or matching [CLI manual](https://ahriorg.github.io/ahri-tre-rs/stable/book/cli/manual.html) for further operations. A workspace path does not transfer a file into an isolated Client. For governed work, test with synthetic cases and preserve reviewed code, specifications and tests at a retrievable Git revision before submission.

Include [cleanup](https://ahriorg.github.io/ahri-tre-use/stable/book/cleanup.html) on success and failure: close only Sessions the user opened, log out of their dedicated login, stop and verify only their own daemon, then exit the shell. Report what was prepared, what actually ran and what remains unverified.
