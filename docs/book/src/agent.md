# Work with an AI agent

For independent authenticated commands, use the experimental [shared native Session](shared.md). Start with “Check the live Session for `research`, list visible Studies and tell me what you actually verified.” The private `qualify` example below tests access once; it does not leave a Session for the agent.

Start in your [project workspace](workspace.md) and [check what you can share](disclosure.md). These conversations use a fictional project called `visit-summary`. They work as instructions for a general-purpose agent; the [AHRI-TRE skill](workspace.md#install-the-optional-ahri-tre-skill) is optional. The replies illustrate what to expect, not actual results from your computer.

## Is my workstation ready?

> **You:** Check this computer offline. Use the `tre-use` command at the path I saved in `TRE_USE`. Don't install anything or show local paths.
>
> **Agent:** The local prerequisites passed. I didn't find a Client. You can prepare examples now, but you'll need a compatible Client to connect.

The agent can run `"$TRE_USE" doctor --format json` if its terminal inherited the shortcut. Otherwise, give it the path to your [trusted workstation command](handoff.md#choose-your-command), not a configuration file. `doctor` does not choose between multiple Clients. If a tool is missing, review the suggested fix before changing your computer.

## Is this the right Deployment?

> **You:** Check the local configuration for `example`. Don't sign in or change the inventory.
>
> **Agent:** The Client version, connection file checksum and expected Deployment identity match. This is a local check. I haven't tested your access.

The agent can use `"$TRE_USE" check example --format json` for a configured Client. If the name is uncertain, [list your entries](check.md) and choose one yourself. A failed identity check is a reason to stop, not to edit the expected identity to match the response.

## Can I connect to Research Data?

> **You:** Help me test access to Research Data on `example`. Its Datastore key is `research` and the profile is `research-standard`. Give me the command to run myself.
>
> **Agent:** In your private terminal, run the access check below. Complete sign-in in your browser. Tell me whether verification **and cleanup** succeeded. Don't send me the sign-in link.

In a separate private terminal outside the agent's session, [open your workspace and set the shortcut](workspace.md#return-to-your-project), then run:

```bash
"$TRE_USE" qualify example research --execution-profile research-standard
```

[Check the final message](qualify.md#read-the-result). A successful check closes its Session, signs out and stops the daemon. It does not establish permission to read any particular Dataset. If interrupted, [confirm cleanup](help.md#interrupted-cleanup) before trying again.

## Which fields can I use?

> **You:** Here are the published variable definitions for visits and tests. Find a possible join key and identify anything I should check. Don't retrieve records.
>
> **Agent:** Both descriptions mention `person_id`. Confirm that it identifies the same person across both Datasets. Multiple visits and multiple tests per person could multiply the rows in a join.

Use the TRE Browser to find public descriptions and field definitions. Check that the definitions apply to the intended versions. A matching column name alone doesn't establish a valid join.

## Can you analyse this Low-risk file?

> **You:** I'm authorized to use this Low-risk summary. In this file only, check whether any month is missing. Don't change the file or publish it.
>
> **Agent:** The series skips April. I can't tell from the file whether that means zero visits or a missing report. Shall I draft a check for the next import?

You can use an external AI provider for this task. Select the authorized file, not the whole export folder. Keep any script you want to reuse separate from the data.

## Can you prepare a repeatable procedure?

> **You:** Prepare an import check for monthly visits. Use only synthetic records. Test a missing date and duplicate visit IDs. Don't submit anything.
>
> **Agent:** I've prepared a validation script, fictional input and two tests. Both cases are detected. Would you like to review the changes before committing them?

Review the script, examples and tests. Record any mapping rules and dependencies needed to reproduce the result. Preparing a procedure, committing it, pushing it to a remote repository and executing it against a Deployment are separate decisions.

For a High-risk Dataset, ask for **code rather than records**. The next example follows that code from a local test to an authorized transformation.

**Next:** [Prepare a governed transformation](transformation.md).
