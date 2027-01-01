# AHRI-TRE Workstation Handbook

A Trusted Research Environment (TRE) lets you work with research data under the rules set for it. Your institution’s TRE is called a **Deployment**.

## Where to start

- **What data might answer my question?** [Sign in to the TRE Browser](access.md) to explore descriptions of Studies and Datasets and request access. No workstation software needed.
- **Can I prepare while I wait?** [Start in your project workspace](#start-in-your-project-workspace) with notes, code and fictional data. No login needed.
- **Am I ready to work with the TRE?** Follow [workstation setup](#workstation-setup) for a first connection or to return to an existing one.

## Workstation setup

For agent-led work, see the experimental [shared native Session](shared.md) after setting up the Client and Deployment.

Coming from **Profile**? Keep the Browser tab open. To return, switch back to your institution’s Browser and choose **Signed-in account → Profile**. If help there is text only, open the handbook supplied by your site separately. You can start here without a selected Datastore, a Study or a download. If you just received a decision, [read the outcome](access.md#after-approval) and [check current permissions](access.md#current-permissions).

**Before you can download a workstation configuration**, you need admission to at least one Datastore. If you’re new and not already admitted, [request access to an existing Study or permission to create Studies](access.md#choose-the-right-request) in the Datastore you need. Wait for **one** of those permissions to be granted. Signing in or submitting a request isn’t enough. You can prepare your computer while you wait.

| What you have | Where to go next |
| --- | --- |
| No software | Check [platform support](compatibility.md), prepare [WSL2](wsl.md), then [choose your tools](handoff.md) and [find or install the Client](client.md). |
| Tools or a Client already installed | [Identify the command](handoff.md#choose-your-command), run the [offline checks](handoff.md#check-workstation-readiness) and [confirm the Client](client.md#find-an-existing-client). No reinstall needed. |
| An existing inventory (your private list of settings) | [Return to your project](workspace.md#return-to-your-project), [confirm the Client is trusted](client.md#find-an-existing-client) and [check the entry](check.md). Keep manual entries manual. |
| No download option, or an administrator’s `client.toml` | [Get or use administrator settings](inventory.md#administrator-settings). This is the normal route for v0.19.0. |
| A personal file from an enabled site | See [first import](inventory.md#import-settings) or [refresh a signed entry](inventory.md#refresh-settings). These routes are conditional, not available for v0.19.0. |
| Updating or recovering settings | [Identify the entry](inventory.md#use-an-existing-entry-first), [update a manual entry](inventory.md#correct-or-update-manual-settings) or [recover from an interruption](help.md#configuration-recovery). |
| Checked settings | [Verify Datastore access](qualify.md) with a separate sign-in. Then [open a Session](shell.md) for permitted work and [sign out](cleanup.md). |

**Which settings?** Personalised Browser downloads are required for the upcoming **v0.19.1** release, and intended to be available by default to signed-in researchers with current Datastore admission unless the administrator disables them. They are unavailable in **v0.19.0**. [Check versions and availability](compatibility.md#workstation-and-client-versions) before choosing a route.

**Check your edition.** Production follows the released handbook. Development can describe newer tools or Browser screens. If a step is missing or differs, confirm the approved version with [site support](help.md#ask-for-help-safely) rather than switching software to match an example.

## Start in your project workspace

[Create or open a project folder](workspace.md) for your code and tests. For example, plan a monthly visit summary using made-up visits. A folder never selects a Deployment. Add the workstation tools only when you need the commands.

## How the parts fit together

The **Browser** identifies you for web tasks. On your computer **tre-use** reads your settings and runs the **Client**, the software that connects to the **Trusted runtime** where work is performed. Neither installing software nor saving settings signs you in.

<figure class="workstation-map">
  <div class="workstation-flow">
    <div class="workstation-box"><strong>Your workstation</strong><span>Project workspace: code and tests</span><span>Workstation tools and Client</span><span>Private list of Deployments</span></div>
    <div class="workstation-link"><span>Sign in and send requests</span><span aria-hidden="true" class="workstation-arrow"></span><span>Receive authorized results</span></div>
    <div class="workstation-box"><strong>AHRI-TRE Deployment</strong><span>Trusted runtime</span><div class="workstation-stores"><span>Datastore A</span><span>Datastore B</span></div></div>
  </div>
  <figcaption>One Deployment can serve several Datastores. Each Session connects you to one Datastore.</figcaption>
</figure>

For live work, sign in to the Runtime through the Client. An **Execution profile** selects a **Datastore**, a collection with its own access rules. The service checks admission (whether you can enter) when you open a **Session**. Permission to use a particular Study or perform an operation is a separate question.

## What you can do

See [interactive work](shell.md), [repeatable workflows](automation.md), [governed transformations](transformation.md) and [safe AI assistance](disclosure.md).

If you are stuck, [find your last successful step](help.md) before retrying.

## Reading the examples

The examples use a fictional Deployment named `example`, Datastore key `research`, Execution profile `research-standard` and Session name `my-check`. Substitute your own values. See the [glossary](glossary.md) for the differences.

`"$TRE_USE"` runs the workstation command from your project folder. In a new terminal, [set the shortcut again](workspace.md#return-to-your-project).

Run commands in a private Bash terminal, one step at a time. If a command fails or reports `ok: false`, stop. If you signed in manually, [clean up](cleanup.md) what you opened. Keep sign-in links and credentials private. Follow the [disclosure rules](disclosure.md) for research results.

---

[AHRI-TRE Workstation Handbook](https://github.com/AHRIORG/ahri-tre-use) by Africa Health Research Institute · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
