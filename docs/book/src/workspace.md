# Set up a project workspace

A **workspace** is a folder for one project or purpose. For example, you might use one folder to prepare a monthly import and another to develop a research analysis. Start your agent application, such as Freehand, **in the project folder**. You can also work there without an agent.

A project can move from a training Deployment to a research Deployment without changing folders. Several projects can use the same Deployment. **Your folder never chooses where a command runs.** Check the Deployment name, Datastore and Execution profile before each live task.

## Keep three things separate

| Location | What belongs there |
| --- | --- |
| Tools checkout (`ahri-tre-use/`) and installed Client | The [workstation software](handoff.md), shared across projects. Don't put your project in the software folders. |
| `~/.config/ahri-tre-use/deployments/` | Your [private inventory](inventory.md): connection settings and expected identities. Don't copy these into a project. |
| `~/tre-work/visit-summary/` | Your own instructions, code, tests and examples. This is a suggested location, not a required path. In WSL use the Linux home folder. |

## Start a project today

Start in the folder you cloned in [Get the right tools](handoff.md#2-get-the-workstation-scripts-from-github). In Bash, save the path to the command **before** changing folders. `TRE_USE` is a shortcut for this terminal, not a Deployment setting.

```bash
export TRE_USE="$PWD/scripts/tre-use"
"$TRE_USE" doctor
```

If the command isn't found, check your starting folder. Once local checks pass, make a new workspace. Choose an unused project name. For an existing project, just change to its folder.

```bash
mkdir -p "$HOME/tre-work"
mkdir -m 700 "$HOME/tre-work/visit-summary" && cd "$HOME/tre-work/visit-summary"
```

Confirm the folder with `pwd`. Run the tool from here without copying it:

```bash
"$TRE_USE" list
```

An empty table means this account has no configured Deployments. You can still write and test code against fictional examples. In a new terminal, set `TRE_USE` again from the tools checkout. Where this handbook shows `./scripts/tre-use` in that checkout, use `"$TRE_USE"` from the project instead.

If you use Freehand and have installed it separately, start it here, **not** inside a Deployment shell:

```bash
freehand
```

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
  <figcaption>The agent helps you prepare work. The Client connects to the Deployment under your identity. An agent does not get a separate grant of access.</figcaption>
</figure>

The **agent harness** is the application you start in your workspace. It may send prompts and tool results to an external model. Starting it here helps it find the project; it does not restrict its access to this folder. A **skill** gives the agent reusable instructions. Project instructions in `AGENTS.md` can describe local conventions. Neither enforces access rules.

On **WSL**, isolated Client workflows run in a temporary environment. A file the agent can see on your computer may not be visible to the Client. Passing a path alone does not transfer the file. On **macOS**, workflows use a registered Client and check that it is idle. Don't assume the WSL isolation applies there. On either system, use only supported transfer procedures. You don't need a local copy of a High-risk Dataset to [prepare a transformation](transformation.md).

**Available now:** manual folders, Git, the existing commands and an agent you install yourself. **Planned:** a workspace creation command, automated source checks and an optional AHRI-TRE skill. None is required for these examples.

**Next:** [Decide what to share with an agent](disclosure.md).
