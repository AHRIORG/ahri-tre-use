# AHRI-TRE Workstation Handbook

The **AHRI-TRE Workstation** lets you work with a Trusted Research Environment (TRE) from a terminal on your own computer. It is useful when you need to repeat a check, run several commands in the same Session or pass a result to another program. For everyday browsing and exploration, use the TRE Browser.

You install the **Client** on your computer. You connect to a **Deployment** — the AHRI-TRE environment that provides access to one or more **Datastores**. You don't install those Datastores on your computer. The same access rules apply whether you work from a terminal or the TRE Browser.

## How the parts fit together

<figure class="workstation-map">
  <div class="workstation-flow">
    <div class="workstation-box"><strong>Your workstation</strong><span>Workstation tools and Client</span><span>Private list of Deployments</span></div>
    <div class="workstation-link"><span>Sign in and send requests</span><span aria-hidden="true" class="workstation-arrow"></span><span>Receive authorized results</span></div>
    <div class="workstation-box"><strong>AHRI-TRE Deployment</strong><span>Trusted runtime</span><div class="workstation-stores"><span>Datastore A</span><span>Datastore B</span></div></div>
  </div>
  <figcaption>One Client can connect to different Deployments. Each Session connects you to one Datastore.</figcaption>
</figure>

Your **Deployment inventory** is a private address book on your computer. An entry tells the Client where you intend to connect and which identities to expect. Adding an entry does not create an account or grant access.

When you sign in, the Deployment authenticates you. To start work, you choose an **Execution profile**. It selects the Datastore for your **Session**. The Deployment checks your access before opening the Session.

## What you can do

- **Prepare your computer.** Install the tools, configure a Deployment and check your setup without signing in.
- **Verify access.** Test a connection from sign-in to sign-out without printing Study names.
- **Work interactively.** Open a Session and reuse it for several commands before signing out.
- **Automate a task.** Run a single command or return structured results for another program. Workflows that sign you in still require you to complete that step.
- **Prepare a project.** Work on your own or with an AI agent. Develop and test code using synthetic examples before asking the Trusted runtime to process real data.
- **Check a Deployment you administer.** Inspect its status without opening a Datastore Session. This requires separate administrative access.

## Where to start

| If you want to… | Read… |
| --- | --- |
| Set up a computer | [Get the right tools](handoff.md) |
| Check a new computer | [Run doctor](handoff.md#check-workstation-readiness) |
| Connect for the first time | [Configure a Deployment](inventory.md) and [check this computer](check.md) |
| Test your access | [Verify Datastore access](qualify.md) |
| Work in a terminal | [Open a shell and a Session](shell.md) and [leave safely](cleanup.md) |
| Use results in another program | [Run a command or workflow](automation.md) |
| Start a project or use Freehand | [Set up a workspace](workspace.md) and [try example prompts](agent.md) |
| Decide what an agent may see | [Check the disclosure rules](disclosure.md) |
| Work with High-risk Datasets | [Prepare a governed transformation](transformation.md) |
| Check a Deployment you administer | [Check Deployment status](status.md) |

## Reading the examples

The examples use a fictional Deployment named `example`, Datastore key `research`, Execution profile `research-standard` and Session name `my-check`. Substitute your own values. See the [glossary](glossary.md) for the differences.

`./scripts/tre-use` assumes you are in the [tools checkout](handoff.md#2-get-the-workstation-scripts-from-github). You can also [run it from your own project folder](workspace.md#start-a-project-today).

Run commands in a private Bash terminal, one step at a time. If a command fails or reports `ok: false`, stop. If you signed in manually, [clean up](cleanup.md) what you opened. Keep sign-in links and credentials private. Follow the [disclosure rules](disclosure.md) for research results.

---

[AHRI-TRE Workstation Handbook](https://github.com/AHRIORG/ahri-tre-use) by Africa Health Research Institute · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
