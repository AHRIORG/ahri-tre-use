# Prepare a governed transformation

Suppose you want one row per person showing the number of visits and the date of the last test. Both source Datasets are High-risk. **You and your agent can develop the calculation without downloading either Dataset.** The Trusted runtime can execute approved SQL against the real inputs.

## 1. Test the idea with fictional records

> **You:** Write SQL using the aliases `visits` and `tests`. Count each person's visits, include people without tests and find their most recent test date. Use synthetic data only. Save the query as `src/transform/visit-summary.sql`. Don't submit it.
>
> **Agent:** I'll aggregate visits and tests separately before joining. Otherwise, two visits and three tests could incorrectly produce a visit count of six.

An illustrative query using the fictional field definitions:

```sql
WITH visit_totals AS (
    SELECT person_id, COUNT(*) AS visit_count
    FROM visits GROUP BY person_id
), last_tests AS (
    SELECT person_id, MAX(test_date) AS last_test
    FROM tests GROUP BY person_id
)
SELECT v.person_id, v.visit_count, t.last_test
FROM visit_totals AS v
LEFT JOIN last_tests AS t ON v.person_id = t.person_id
```

Ask the agent to test these cases locally. The numbers below are invented, not observations from the Deployment.

| Synthetic input | Expected result |
| --- | --- |
| Person A: two visits, three tests on different dates | One row, two visits and the latest test date |
| Person B: one visit, no tests | One row, one visit and a missing test date |
| Person C: tests but no visits | No row, because this summary describes visitors |

Confirm the intended population and what counts as a visit. A local test checks the logic, not whether the Deployment will authorize the inputs or accept the SQL.

## 2. Identify the source and review the plan

**Source provenance** identifies the code responsible for the operation. **Lineage** identifies the actual input and output versions. You need both to explain how a result was produced.

<figure class="workstation-map">
  <div class="workstation-flow">
    <div class="workstation-box"><strong>Project workspace</strong><span>SQL, specifications and synthetic tests</span><span>Reviewed Git commit and file path</span></div>
    <div class="workstation-link"><span>You approve the request</span><span class="workstation-forward" aria-hidden="true"></span><span>SQL and input references</span></div>
    <div class="workstation-box"><strong>Trusted runtime</strong><div class="workstation-stores"><span>Visits<br>High</span><span>Tests<br>High</span></div><span class="workstation-down" aria-hidden="true"></span><span>One new High Dataset version</span></div>
    <div class="workstation-link"><span>Verify the receipt</span><span class="workstation-forward" aria-hidden="true"></span><span>No rows or counts</span></div>
    <div class="workstation-box"><strong>Back on the workstation</strong><span>Transformation identity</span><span>Input and output version references</span></div>
  </div>
  <figcaption>The input data and the new Dataset remain in the Deployment. The references let you trace the work without seeing its contents.</figcaption>
</figure>

Before approving a write, review these items together:

- **Destination:** Deployment, Datastore, Execution profile, Output Study and intended Dataset name.
- **Inputs:** exact Dataset versions and their aliases, not whichever versions happen to be latest. Check access to each input and the Output Study.
- **Source:** retrievable Git revision, relative file path, SQL, any named views, parameters and tests. Keep the actual data out of Git. Review changes before committing.
- **Effect:** the request creates a version. The result of this SQL operation is **always High**, even for an aggregate or when every input is Low.

> **Important:** The native Client's [global `--source-file` option](https://ahriorg.github.io/ahri-tre-rs/stable/book/cli/manual.html#code-provenance) identifies the source for provenance. It does **not** read that file as the SQL to execute or check that it matches `--sql`. A `committed` label alone is not proof of that match. Verify the actual request against the approved revision. If you can't establish the source, stop before submitting governed work.

A host path or a copied SQL file alone won't preserve Git identity inside an isolated WSL workflow. Don't expose your whole project or `.git` directory to work around this. Use an approved procedure that preserves source identity, or stop after preparing the plan.

## 3. Understand execution and verification

**Available in the native Client:** `ahri-tre dataset transform` accepts bounded SQL over one or more declared Dataset inputs and creates one output Dataset version per call. It is not a general Python or R executor. It receives SQL, not a request to fetch a Git repository. In an authorized Session, `ahri-tre transformation list` reads transformation records; it does not execute code.

In a [shared native Session](shared.md), the Client runs directly in the Git workspace. For an authorized write, supply `--source-file` and the corresponding `--sql` text, explicit `--study` for the Output Study and `--inputs` with pinned versions. See [an example](automation.md#shared-workspace-examples). The transform is synchronous, not a pollable Operation. Check the returned registration and lineage, not rows.

**Planned for the workstation:** automatic validation of committed source, a reviewable plan and submission bound to that plan. This example ends at preparation. It does not submit a transformation. Consult the [native CLI manual](https://ahriorg.github.io/ahri-tre-rs/stable/book/cli/dataset.html) matching your release before using the native workflow.

After an authorized submission, use the [Transformation listing](https://ahriorg.github.io/ahri-tre-rs/stable/book/cli/transformation.html) in the verified Session with the **Output Study** explicitly selected. For example, substitute your approved Study and Session:

```bash
ahri-tre --non-interactive --session my-check --study 'Visit Example' transformation list --format json
```

Then match the Transformation ID, source information and input and output versions to the reviewed plan. Keep a private receipt. The Deployment's recorded lineage is authoritative. The new High version can feed another authorized transformation, but success does not permit preview or download. Reclassification is a separate decision for the Study custodian.

**If the response is lost, don't resubmit automatically.** The write may have succeeded. Check the output versions and transformation records with the responsible person first. [Close the Session and sign out](cleanup.md) when you finish.
