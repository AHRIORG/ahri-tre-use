# Work in a shared native Session

**Experimental, not yet qualified.** The first intended combination is Freehand 0.2.2 on WSL2 AMD64 with registered Linux Client 0.19.0. A listed Client, a working skill or an approved Mac package alone does not qualify a harness. Use only with an approved setup. The existing [one-shot workflows](automation.md) and [manual shell](shell.md) are separate routes.

## Decide whether to share

**Same user, same CLI, same authority.** The agent is software you trust under your OS account. Do not copy credentials or private authentication output into the project or model. It can use your full native CLI, including writes, governance changes your role permits, closing Sessions and signing out. TRE records you as the actor. There is no separate grant, sandbox, timeout or extra approval prompt. Native permissions, confirmations, role separation and [disclosure rules](disclosure.md) still apply. Private login keeps authentication out of normal tool output; it cannot protect a credential from arbitrary software running as you.

Your agent can receive all metadata visible to you and complete authorized Low-risk content. Consider where your model provider stores prompts, results and tool history. TRE cannot recall local copies. Choose your account, project and harness accordingly.

## Connect privately

1. Follow [WSL setup](wsl.md#before-a-standalone-client-installation). Use Python 3.9+, a trusted workstation command and a [registered standalone Client](client.md), not just an unpacked archive. For the intended signed journey, follow the approved [import](inventory.md#import-settings) and [refresh](inventory.md#refresh-settings) instructions **before** connecting. They require an enabled site. v0.19.0 sites use administrator settings only. Browser sign-in and settings do not authenticate the Runtime.
2. [Open the project](workspace.md#return-to-your-project), set `TRE_USE` and optionally [install the skill](workspace.md#install-the-optional-ahri-tre-skill). Use the same Linux user, WSL distribution, home, Client configuration environment and project for the agent and researcher. Finish other host Client work first. Only one managed connection is recorded, across all your projects.
3. In a private Bash terminal outside the agent, replace the example alias, Datastore key and Execution profile. Check the expected ORCID account and provider in your trusted browser. Keep the link and sign-in output private.

```bash
"$TRE_USE" connect research --datastore research --execution-profile research-standard
```

Wait for **Shared native Session ready** or **Already connected**. An identical connect checks the live opening instead of replacing it. No terminal needs to remain open. Keep the WSL environment running. For a different target, finish and disconnect first.

## Let the agent work

Ask: “On `research`, find the visible Studies, then list versions of the visits Dataset in the Example Study. Don't retrieve rows.” The agent can run each command independently:

```bash
"$TRE_USE" session status research --format json
"$TRE_USE" exec research -- study list --format json
"$TRE_USE" exec research -- --study 'Example Study' dataset list --include-versions --format json
```

Use the same local alias you chose at import (replace `research` throughout; the alias need not equal the Datastore key). Check exit status and `ok` on each JSON envelope. Status returns live native `data.session`, including the exact reference in `data.session.session`. The ordinary form binds that opening and supplies `--non-interactive`. Use a unique Study name or serialize the complete `data.studies[i].study.study` reference as one `--study` argument. No manual Session ID or persistent shell variable is required. Catalogue visibility is not permission to read records.

For help, explicit selectors, lifecycle changes or commands that don't accept `--session`, pass literal native arguments:

```bash
"$TRE_USE" exec research --native -- dataset transform --help
"$TRE_USE" exec research --native -- session list --format json
```

Literal mode fixes only the executable and bootstrap, **not** the Session. Native defaults and prompts apply. Don't supply another `--config`. Changing a native default or opening another Session does not retarget ordinary calls. Use [the Browser](access.md) for requests and Browser-only work.

Unlike isolated WSL commands, this Client sees your actual working directory. Use relative paths for [project SQL and Git provenance](transformation.md), explicit destinations for authorized exports and the command's own output options. Pipes, redirection and binary output work normally. Check the entire pipeline (`set -o pipefail` in Bash); an interrupted stream may leave partial output. See [native examples](automation.md#shared-workspace-examples).

## Finish or recover

```bash
"$TRE_USE" disconnect research
```

Either party can disconnect. First coordinate with anyone using the login: logout affects **all** its clients, including language bindings. Success requires Runtime revocation and an idle host Client. Sign out of the Browser separately. Agent exit, closing the terminal or losing the credential file is **not** sign-out.

If anything fails, follow [shared connection recovery](help.md#shared-connection-recovery). Do not repeat an uncertain write. Keep the original installation and settings until cleanup is resolved.
