# Command quick reference

From your [project workspace](workspace.md#return-to-your-project), run `"$TRE_USE"` followed by one of the forms below. Replace `NAME` with your local Deployment name, `KEY` with the [Datastore key](inventory.md#what-is-a-datastore-key) and `PROFILE` with the approved Execution profile. Brackets mark optional arguments; don't type the brackets.

| Arguments | Purpose |
| --- | --- |
| `--version` | Print the workstation version offline. This is not the [Client version](compatibility.md#workstation-and-client-versions). |
| `install-skill` | [Install the optional agent skill](workspace.md#install-the-optional-ahri-tre-skill) in the current project, offline. |
| `connect NAME --datastore KEY --execution-profile PROFILE` | [Connect privately](shared.md#connect-privately) with a registered host Client. |
| `session status NAME [--format json]` | Verify the original live opening. |
| `exec NAME [--native] -- ARG ...` | [Run native arguments](shared.md#let-the-agent-work). Ordinary calls supply the exact Session and `--non-interactive`; literal calls supply neither. |
| `disconnect NAME [--forget]` | [Disconnect](shared.md#finish-or-recover). `--forget` only removes an idle local record and returns failure, not proof of revocation. |
| `doctor [--client-root DIR] [--show-paths]` | [Check this workstation](handoff.md#check-workstation-readiness) before setup. Use `--show-paths` to see Client directories. Select only a trusted absolute directory. |
| `list` | [List expectations](check.md) offline. No Client required. |
| `check NAME` | [Check local prerequisites](check.md) for the configured capabilities. |
| `qualify NAME KEY [--execution-profile PROFILE]` | [Test access](qualify.md) with a fresh login, then clean up. |
| `shell NAME` | [Work interactively](shell.md). You manage login and cleanup. |
| `run NAME -- COMMAND [ARG ...]` | [Run one trusted command](automation.md) with an idle Client. |
| `workflow NAME list-studies --datastore KEY [--execution-profile PROFILE]` | [Return visible Studies](automation.md) after login and cleanup. |
| `status NAME [--check-ssh \| --batch]` | [Operator only](status.md): check SSH, or read the installed console. Without options the console can prompt for remote sudo. |

`connect` always requires the Execution profile. For `qualify` and `workflow`, `--execution-profile` is required if several profiles are configured for that key. Add `--format json` **last** to `doctor`, `list`, `check`, `qualify`, `workflow` or `status`. JSON status never prompts. JSON qualification and discovery still need a human at the terminal. With `run`, output options belong to the command after `--`.

## Signed settings commands

**Conditional development only, not for v0.19.0.** Personalised downloads are mandatory for the upcoming v0.19.1 release, available by default on new installations unless disabled by the administrator. The v0.1.0 source tag lacks both commands. Use the verified installed launcher and exact active Client. These commands need network access and a private interactive terminal (all three streams). No JSON mode, unattended consent, installation, sign-in or Session. They can write local settings after verification and consent.

| Arguments | Purpose |
| --- | --- |
| `import NAME FILE --origin HTTPS_ORIGIN` | [Add a new Deployment](inventory.md#import-settings). Supply the independently known Browser origin. |
| `refresh NAME FILE` | [Replace a signed selection](inventory.md#refresh-settings) using its stored issuer. Never for manual entries. |

`FILE` is the quoted local path to a private download. For [administrator settings](inventory.md#administrator-settings) neither command applies. For interruptions [check what was saved](help.md#interrupted-settings-update).

## Using results safely

- Require a zero exit status and, for structured `tre-use` results, a single JSON object with `ok: true`. Read `data` only after those checks. A usage error can occur before any JSON is produced.
- Keep error output separate from results. Treat login prompts, returned names and IDs as private. Failure is not an empty catalogue.
- Inside a shell, [verify the live Session](shell.md) before using `ahri-tre --non-interactive --session my-check …`. Include an explicit `--study` when required, as in [listing Dataset versions](shell.md#choose-permitted-work); omit it for `study list`. A reusable Session name is not a permanent identity.
- [Close only what you opened](cleanup.md). Never retry a write without checking its original operation with the owner.
