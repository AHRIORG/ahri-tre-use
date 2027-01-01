# Explore Studies and request access

Use the TRE Browser to find out what a Study contains and who can approve your work. You don't need a Client or a workstation configuration to start. Already have a decision? [Check what it means now](#after-approval).

## Sign in to the Browser

1. Open the Browser address supplied by your institution. If you don't know the address or see a certificate warning, stop and check with the site team.
2. Choose **Log in with ORCID** and use your own account for this site. Complete the sign-in and return to the Browser.
3. Open **Signed-in account** (the person icon) → **Profile**. Check the ORCID iD against your own record. If it is wrong or unavailable, don't submit a request. **Sign out**, check which account you used and contact support if necessary.
4. For discovery or requests, check **Current Datastore**. The Browser may select the only ready one automatically. Otherwise follow **Choose a Datastore** and select **Enter** beside the name. A Datastore is a collection with its own rules. Use **Switch Datastore** if offered. If yours is missing, ask the site team rather than choosing a similar name. On a small screen, open **Menu** for navigation.

Browser sign-in identifies you. It does not open a Runtime Session, admit you to a Datastore for live work or give you permission to read protected data.

## Explore a Study

Suppose you want to count visits by month. Before requesting access, check whether visits are recorded by date and what each record represents.

1. In **Studies**, find a relevant Study and choose **Explore metadata**. Metadata describes the research and its contents. Read the description and any access conditions.
2. Open **Assets**. An Asset can be a Dataset (structured records) or a Datafile. For a Dataset, open the version you need. Use **Version history** to compare versions and check whether one has been withdrawn. Don't assume the latest version is the one used in an earlier analysis.
3. Inspect **Provenance** where provided: what is known about how that version was produced and the inputs behind it. Missing information doesn't mean that no processing took place.
4. Choose **View data dictionary** for the Dataset version. Look for the variables and their meanings. For example, is a date the visit date or the date of entry? Ask the Study team if the distinction is unclear.

Finding a description, a variable or even a Study in your list is not permission to read rows, download files or share the metadata. Follow the [disclosure rules](disclosure.md).

## Choose the right request

**Governance** is how the site decides who can do what. Request the permission you need in the correct Datastore. You don't need to enter a custodian or Governance workspace.

### Use an existing Study

On the **Studies** result, choose **Request Study access** if offered. Read the conditions and fill in **Intended use**, for example “Compare monthly visit counts for a service planning report.” Include only what the reviewer needs, never participant details. Choose **Submit request** once. A Study custodian reviews it.

Follow **View my requests** or return to **My requests** for that Datastore. Reload to check the decision. If there is no request action, check [Profile](#current-permissions) and ask the Study team about the site process.

### Create new Studies

Choose **Request permission to create Studies** in the Datastore navigation. No existing Study is required. Check the current permission first. If needed, describe the **Purpose** of the proposed work and choose **Submit creation permission request**. An authorized Governance reviewer decides. This does not create a Study.

On the request details page, use **Refresh own requests**. To find it later, return to **Request permission to create Studies** → **Your creation permission requests**. Match the purpose and submission time. This history is separate from **My requests**, which tracks access to existing Studies. In newer Browsers, **My requests → View your creation permission requests** also leads there.

## After approval

For an existing Study, check **My requests**. For creation, check **Your creation permission requests** under **Request permission to create Studies**. If you aren’t sure a submission succeeded, check here before sending another.

- **Pending:** wait for review, or withdraw the pending request if no longer needed. There is no new permission yet.
- **Rejected:** read the reason if shown. Ask the reviewing team what needs to change before applying again. A withdrawn or expired request grants nothing either.
- **Approved:** follow **Check current access in Profile**. A decision tells you what happened then, not whether you can enter today or download settings.

Left the page? Use **Signed-in account → Profile** at any time. You don't need a notification or another request. [Workstation setup](index.md#workstation-setup) is separate from both decisions.

## Current permissions

In **Profile**, check your account and the selected Datastore. If none is selected, choose one for the two checks below, then reopen **Signed-in account → Profile**. The panels can update or fail independently.

- **Current Study creation permission** → **Refresh permission**. Look for a current grant. Site rules differ: some sites grant creation on first admission through Study approval. Never infer that from a Study decision. If permission has been revoked, don’t try to create a Study; existing Study access is a separate check.
- **My Studies** → **Refresh My Studies**. Check the Study and your relationship to it, for example **Regular access**. A link opens an overview, not protected content. **No accessible Studies** is a valid result even for someone permitted to create Studies.

**Creation permission but no Studies?** You don't need to apply for an unrelated Study. [Prepare your workstation](index.md#workstation-setup), [verify admission](qualify.md) and follow the [creator route](shell.md#choose-permitted-work). If you expected an existing Study instead, check its request and the selected Datastore.

An unavailable list or permission is **unknown**, not a refusal or an empty result. Retry that section later. If a Study disappears or access is withdrawn, stop that work and confirm with the site team. Do not rely on an old approval or saved settings. The Runtime checks current admission and permissions when you work.

## From Profile to workstation setup

[Set up your workstation](index.md#workstation-setup) even if you haven't chosen a Datastore or have no Studies. If your Browser shows **Set up your workstation**, look under **Already set up?** for returning-user guidance. You can return to this handbook directly if Profile has no help link.

**Get access before you download.** If you haven’t already been admitted to the Datastore, [choose the request that matches your work](#choose-the-right-request):

- To work on an existing Study, wait until you’re **granted access to that Study**.
- To start a new Study, wait until you’re **granted Study creation permission**. You don’t need access to an existing Study as well.

Either grant normally admits you to that Datastore. A pending request does not. If your site has already admitted you separately, you don’t need to request an unrelated permission just to download settings. The file itself grants no access.

For **v0.19.0**, personal downloads are disabled. [Ask for administrator settings](inventory.md#administrator-settings). Personalised downloads are required for the upcoming v0.19.1 release, and intended to be available by default unless the administrator disables them. If you are signed in and admitted, **Profile → Workstation configuration** may offer a personal file. Follow the conditional development guidance for [first import](inventory.md#import-settings) or [refresh of a signed entry](inventory.md#refresh-settings). A missing option doesn't tell you why, or mean you were denied access. If the service reports temporary unavailability, check again later or ask the site team for the approved alternative.

[Troubleshoot a missing or interrupted download](help.md#configuration-recovery). When finished in the Browser, choose **Sign out**. If you also used a Client, [end that Session and sign out separately](cleanup.md).
