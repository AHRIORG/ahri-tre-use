# Decide what to share with an agent

In a [shared native Session](shared.md), the agent acts with your CLI authority. The native protocol determines what reaches your workspace. You and the agent can use the full metadata returned for either classification. Direct queries require authorized Low-risk dependencies throughout; even aggregate results over High-risk inputs cannot be returned directly. Changes in permission or classification apply to new admissions, not an already admitted snapshot or an existing copy.

**The Study custodian controls data disclosure through classification.** If you are authorized to access Low-risk data, you may share it with an agent, including one using an external AI provider. No separate agent-specific approval is required. To withhold data from agents, the Study custodian classifies it as High-risk.

## Follow the data, not the tool

<figure class="workstation-map">
  <div class="workstation-flow">
    <div class="workstation-box"><strong>Low risk</strong><span>Trusted runtime checks your right to receive the data</span><span class="workstation-down" aria-hidden="true"></span><span>Authorized data can reach your workstation</span><span class="workstation-down" aria-hidden="true"></span><span>You may share it with your agent, including an external provider</span></div>
    <div class="workstation-box"><strong>High risk</strong><span>Prepare code on your workstation using metadata and synthetic examples</span><span class="workstation-down" aria-hidden="true"></span><span>Send the code, not the records, for authorized processing</span><span class="workstation-down" aria-hidden="true"></span><span>High content stays in the Trusted runtime. Only permitted references and lineage return.</span></div>
  </div>
  <figcaption>Both paths use the same AHRI-TRE permissions. A successful computation is not permission to download its result.</figcaption>
</figure>

| What you have | What you can do |
| --- | --- |
| Public metadata or synthetic examples | Share descriptions, published variable definitions and fictional test cases. Use the TRE Browser for ordinary discovery. |
| Content-derived information | Check what AHRI-TRE permits. A count, frequency or observed dictionary value can disclose data even when shown next to metadata. |
| Low-risk data you may access | Ask an agent to analyse it, including on an external service. This does not authorize publishing it in a public Git repository. |
| High-risk data | Work with approved metadata and fictional records. Keep real rows, previews and protected counts inside the Trusted runtime. |
| Credentials and connection material | Keep sign-in links, tokens, keys, configuration files and raw authentication logs out of prompts, agent tools and Git. They are not Low-risk research data. |

If the classification or your authority is unclear, **stop before sharing**. Check the current classification and access with the Study custodian. Don't infer either from a filename, from an earlier export or from being able to see a Study in the catalogue.

## Before asking an agent to help

1. Check what the agent can read and send. A tool's output or a recorded terminal session can reach the model even if you never paste a file into the conversation.
2. Choose the material for this task. For example, to plan a join, provide the published field definitions and a few synthetic records. Don't grant access to unrelated directories.
3. Keep authentication in your own private browser and terminal. Review the target, inputs and intended changes before authorizing a write. Permission to share Low-risk content is not permission for an agent to change data or access rights.

**Example:** A Study has a public description, a Low-risk summary and a High-risk participant history. You may ask an agent to explain the description and analyse the summary if you have access. To work with the history, ask it to write SQL against a fictional history instead. The [Trusted runtime can execute the reviewed SQL](transformation.md) without sending the history back.

**Next:** [Try the agent examples](agent.md).
