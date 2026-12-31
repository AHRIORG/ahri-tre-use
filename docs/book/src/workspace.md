# Set up a project workspace

A **workspace** is a folder for one project or purpose. For example, you might use one folder to prepare a monthly import and another to develop a research analysis. You can start with a folder and a text editor. No agent, Client or sign-in is required.

A project can move from a training Deployment to a research Deployment without changing folders. Several projects can use the same Deployment. **Your folder never chooses where a command runs.** Check the Deployment name, Datastore and Execution profile before each live task.

## Keep three things separate

| Location | What belongs there |
| --- | --- |
| Installed tools or a tools checkout, and the Client | The [workstation software](handoff.md), shared across projects. Don't put your project in the software folders. |
| `~/.config/ahri-tre-use/deployments/` | Your [private inventory](inventory.md): connection settings and expected identities. Don't copy these into a project. |
| `~/tre-work/visit-summary/` | Your own instructions, code, tests and examples. This is a suggested location, not a required path. In WSL use the Linux home folder. |

## Start a project today

After preparing your terminal on [macOS](mac.md) or [WSL2](wsl.md), choose an unused project name. If you already have a project folder, open it instead and skip the creation commands.

```bash
mkdir -p "$HOME/tre-work"
mkdir -m 700 "$HOME/tre-work/visit-summary" && cd "$HOME/tre-work/visit-summary"
```

Check your location with `pwd`. If a command failed or you are in the wrong folder, stop before creating files. You can start by writing a `README.md` that describes the question you want to answer.

**Preparing offline?** Stop here or [explore the Browser](access.md) when online. For terminal commands, [choose your tools](handoff.md). Keep them outside your project.

## Return to your project

In each new Bash terminal, open your project (adjust the path if necessary). If you don’t have a project yet, you can run the workstation checks from your home folder instead (`cd ~`).

```bash
cd "$HOME/tre-work/visit-summary"
```

For workstation commands, [set `TRE_USE` to your trusted command](handoff.md#choose-your-command) again, then run:

```bash
"$TRE_USE" list
```

`TRE_USE` is a shortcut for this terminal, not a Deployment setting. An empty table means this account has no configured Deployments. You can still write and test code against fictional examples.

## Install the optional AHRI-TRE skill

From the project root, check `pwd` and [set `TRE_USE` to your trusted command](handoff.md#choose-your-command). With a workstation version that includes the skill, run once per project:

```bash
"$TRE_USE" install-skill
```

This copies instructions to `.agents/skills/ahri-tre/SKILL.md` in the current folder. It works offline without a Client, sign-in or Git. It leaves existing skills alone. If the directory already exists, review it before moving it aside and installing again. Updating the workstation does not update the project copy. If the command prints usage instead, check your workstation version; you can still use the [agent examples](agent.md) without the skill.

Review the file before trusting the project. The skill helps an agent choose between CLI automation and the TRE Browser. It grants no permissions and installs neither an agent nor language packages.

## Start an agent

If you installed Freehand separately, [check what you can share](disclosure.md), then start it here, **not** in a Deployment shell. Keep sign-in in a separate private terminal.

```bash
freehand
```

Only trust a workspace whose instructions you have reviewed. After trusting it, run `freehand skills` from the same folder in a terminal. Look for `ahri-tre` **and the project copy's path**. Start a new session after installing. For another agent, check whether it reads project skills from `.agents/skills`.

## Choose how to organize your work

**General workspace.** For learning, local checks and exploring public metadata, a folder and some notes may be enough. You don't need Git history for these tasks.

**Governed project workspace.** For work that will ingest, transform or export data, keep the responsible code, specifications and tests in Git. Review and commit them before submission. Preserve a retrievable revision in an approved repository; it can be private. This is a project practice, not a check the current workstation automatically enforces.

```text
visit-summary/
├── README.md          Purpose and instructions for reproducing the work
├── AGENTS.md          Optional project instructions for an agent
├── .gitignore         Keep local material out of normal Git staging
├── src/               Ingest, transformation and export code
├── specifications/    Mappings, input versions and non-secret parameters
├── workflows/         Repeatable procedures
├── tests/             Checks and expected results
├── examples/          Synthetic records only
├── input/             Local source files, outside Git
├── output/            Authorized results, outside Git
├── scratch/           Temporary work, outside Git
└── receipts/          Private execution references, outside Git
```

These folders are a convention. Nothing is automatically imported, exported or mounted. Review files before staging them. A `.gitignore` file doesn't stop an agent reading a file or remove anything already tracked. Keep credentials and connection settings outside the workspace.

## How the components work together

<figure class="workstation-map">
  <div class="workstation-flow">
    <div class="workstation-box"><strong>You and your project</strong><span>Optional agent, such as Freehand</span><span>Project instructions, code and tests</span></div>
    <div class="workstation-link"><span>Choose a target</span><span class="workstation-forward" aria-hidden="true"></span><span>Review the command</span></div>
    <div class="workstation-box"><strong>Workstation tools</strong><span>tre-use reads your private inventory</span><span>The Client sends your request</span></div>
    <div class="workstation-link"><span>Sign in yourself</span><span class="workstation-arrow" aria-hidden="true"></span><span>Receive authorized results</span></div>
    <div class="workstation-box"><strong>Deployment</strong><span>Trusted runtime checks permissions</span><span>Session in one Datastore</span></div>
  </div>
  <figcaption>The agent can prepare work and, in a shared native Session, execute it. The Client connects to the Deployment under your identity. An agent does not get a separate grant of access.</figcaption>
</figure>

The **agent harness** is the application you start in your workspace. It may send prompts and tool results to an external model. Starting it here helps it find the project; it does not restrict its access to this folder. A **skill** gives the agent reusable instructions. Project instructions in `AGENTS.md` can describe local conventions. Neither enforces access rules.

For independent CLI calls, follow [Work in a shared native Session](shared.md). This host route uses the actual project directory.

On **WSL**, isolated Client workflows run in a temporary environment. A file the agent can see on your computer may not be visible to the Client. Passing a path alone does not transfer the file. In the **macOS development** route, workflows use a registered Client and check that it is idle. Don't assume the WSL isolation applies there. On either system, use only supported transfer procedures. You don't need a local copy of a High-risk Dataset to [prepare a transformation](transformation.md).

**Available now:** manual folders, Git, the existing commands and an agent you install yourself. **Planned:** a workspace creation command and automated source checks. None is required for these examples.

**Next:** [Check the tools](handoff.md) or [review your Browser permissions](access.md#current-permissions).
