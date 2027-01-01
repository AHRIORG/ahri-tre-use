# Configure a Deployment

Your **inventory** is a private address book on this computer. Use one entry per Deployment (your institution's TRE), even if you work on several projects or use several Datastores there. Settings tell the Client where to connect. They don't sign you in or grant access.

| Where are you starting? | Next step |
| --- | --- |
| Everything worked last time | [Check the existing entry](check.md). You don't need to download settings for each login. |
| An administrator gave me `client.toml`, or Profile offers no download | [Administrator settings](#administrator-settings) — the supported route for v0.19.0. |
| I downloaded `workstation.tre` | [Import settings](#import-settings) for a new Deployment or [refresh settings](#refresh-settings) for an existing signed entry. Conditional development only. |
| I'm not sure what I have | [Identify the entry](#use-an-existing-entry-first) before changing anything. |
| I'm adding another Deployment | Compare its unique ID with your entries. For a different ID choose a [new local name](#choose-a-local-name) and follow that site's route. |
| I need to update settings | [Update a manual entry](#correct-or-update-manual-settings) or [refresh a signed entry](#refresh-settings). Never convert one into the other. |
| A change failed or was interrupted | [Recover your settings](help.md#configuration-recovery) before trying again. |

Personalised downloads are required for the upcoming **v0.19.1** release. That does not make them available on v0.19.0 or enable them at every site. [Check site and platform support](compatibility.md#workstation-and-client-versions) first.

## Use an existing entry first

In a private Bash terminal outside any TRE shell, [choose your trusted command](handoff.md#choose-your-command). `"$TRE_USE"` runs that exact command. If you have any signed entries, use the approved installer launcher for **all** entries. Older scripts such as the v0.1.0 source checkout cannot read signed records and can fail the entire listing.

```bash
"$TRE_USE" list
```

A header with no rows means no entries for this account. A failure is **not** an empty list: [resolve it first](help.md#local-checks). For each possible match, replace `example` with the local name shown. Inspect the record privately; don't post the output.

```bash
entry="$HOME/.config/ahri-tre-use/deployments/example"
jq '{schema_version, deployment_id, issuer, revision, client, datastores}' \
  "$entry/deployment.json"
```

- `schema_version` **1** means manual settings. A missing issuer or revision appears as `null` here and is normal. If `client` is `null`, ask the installation owner about adding Client settings to the existing entry.
- **2** means an imported entry. `issuer` is the saved Browser address; `revision` is the site's settings generation, not the number of times you downloaded it. Don't edit either file.
- Compare `deployment_id`, the Client version and physical directory, and the complete list of Datastores with your trusted records. If anything is unfamiliar, damaged or missing, [ask for help](help.md#ask-for-help-safely) before running the Client. Otherwise [check the entry](check.md).

## Choose a local name

Choose a short name that tells you where you are working, such as `training` or `cohort-live`. Start with an ASCII letter or digit, then use letters, digits, dots, hyphens or underscores. Choose a name that isn’t listed and that you won’t confuse with another entry. **Never give the same Deployment ID a second name.**

The examples below use `example`. Substitute your own name throughout. There is no global default. For example, `"$TRE_USE" check training` and `"$TRE_USE" check cohort-live` check different entries even if both use a Datastore key called `research`.

## Administrator settings

**Use this route for v0.19.0.** No personal download, signed import, installer-managed tools or Client upgrade is required just to create a manual entry. A [trusted checkout or installed command](handoff.md) and an [approved Client](client.md) are suitable. Already have tools? Check for an [existing entry](#use-an-existing-entry-first) first.

If no download is offered, that alone says nothing about your permissions. For an existing signed entry, keep it intact and [check service availability](help.md#configuration-recovery) instead of adding a manual entry. Ask your institution's TRE support team through its approved channel:

> Where can I obtain the current generated `client.toml` and independently verify its SHA-256, Deployment UUID and Runtime address? Please confirm the approved Client version for my computer, Datastore names, keys, UUIDs and permitted Execution profiles, and the network and sign-in instructions.

If you have no tools yet, [check your platform](compatibility.md), [choose the tools](handoff.md) and [confirm your Client](client.md) before copying settings. Your administrator can consult the [system integrator handoff](https://ahriorg.github.io/ahri-tre-rs/stable/book/system-integrator/client-handoff.html). You don't need SSH, a developer account or administrative access to the TRE. [Keep support requests private](help.md#ask-for-help-safely).

### What you need

- `client.toml` is the site's **bootstrap**: the Deployment identity, Trusted runtime address and certificates used to check the service. It can serve several users and Datastores. It contains neither your login nor the Datastore keys, IDs and profiles. Keep the original bytes, including line endings. Don't create it yourself or request the site's Application `config.toml`.
- `deployment.json` is your own record of what to expect and which Client to use. Prepare it from a verified site template or the [example below](#configuration-reference). Never put passwords, tokens or private keys in it.

### What is a Datastore key?

| Item | How to use it |
| --- | --- |
| Deployment name | Your local label, `example`. It names a folder, not a host. |
| Deployment UUID | The site’s unique identifier (a UUID is a long ID that distinguishes otherwise similar names). Compare it with `deployment_id` in the export. |
| Datastore display name | A Browser label such as “Research visits”. Labels can repeat. |
| Datastore key | The site's command selector, for example `research`. Not a password. Don't derive it from the display name. |
| Datastore UUID | The unique ID of that particular collection. Compare it even when the name or key looks familiar. |
| Execution profile | A named way to open a Session, for example `research-standard`. Several can lead to one Datastore. |

For manual settings the site supplies everything except your local name and workstation path. A login's profile list alone doesn't establish a key and UUID pair. For saved entries, [inspect `datastores`](#use-an-existing-entry-first): use `key` and one of its `execution_profiles` when connecting.

### Add a new entry

For a **new manual entry only**. Finish active work before changing settings. [Confirm your trusted Client](client.md#check-the-installation) and note the physical directory containing `bin/` and the exact version. Use your own Linux home in WSL2. Keep settings outside projects, Git, shared folders and the tools checkout.

1. Create an unused private folder (for example, `mkdir -m 700 "$HOME/TRE settings"`). Put the unchanged `client.toml` there. If the original is in Windows Downloads, use its actual Windows path and copy into the **new** Linux folder without overwriting anything:

   ```bash
   original=$(wslpath -u 'C:\Users\Example User\Downloads\client.toml')
   (umask 077; set -C; cat "$original" > "$HOME/TRE settings/client.toml")
   ```

   If your administrator already placed the file in your Linux home, skip that copy. Substitute the actual Linux location below. Double quotes keep spaces in a path together and let Bash expand `$HOME`. Run one step at a time; stop on any error.

   ```bash
   source_file="$HOME/TRE settings/client.toml"
   sha256sum "$source_file"
   ```

   On a Mac the equivalent checksum command is `shasum -a 256 "$source_file"`; this does not imply [Client approval](compatibility.md). Compare the entire checksum with the independently supplied value. Read the file privately with `less "$source_file"` (press `q` to leave) or a read-only editor. Compare `deployment_id` and `trusted_runtime_origin` with the independent details. If they differ, stop. Don't use a new checksum from a suspect file as your expectation.

2. Use a local plain-text editor to prepare `deployment.json` in the same private folder. For example, if installed, `nano "$HOME/TRE settings/deployment.json"` opens the file in WSL2. Paste the [manual template](#configuration-reference), replace **all** example values, then press Ctrl+O, Enter and Ctrl+X. Check the file isn't named `deployment.json.txt`. Check the JSON syntax and manual format number:

   ```bash
   record="$HOME/TRE settings/deployment.json"
   jq -e 'type == "object" and .schema_version == 1' "$record"
   ```

   Expect `true`. If not, stop and check that you have the manual template. This does not verify the settings. Use ordinary files that you own, not shortcuts or links.

3. Choose your [unused name](#choose-a-local-name). Set `entry` for the new folder, **not** a folder you inspected earlier. The following block creates the directory and copies the two files only if creation succeeds. It refuses an existing entry. Don't run the individual copy lines by themselves.

   ```bash
   entry="$HOME/.config/ahri-tre-use/deployments/example"
   (
     set -eC
     umask 077
     mkdir -p "$(dirname "$entry")"
     mkdir "$entry"
     cat "$source_file" > "$entry/client.toml"
     cat "$record" > "$entry/deployment.json"
   )
   ```

   Confirm the folder and files are yours with `ls -ld "$entry"` and `ls -l "$entry"`. Expect `drwx------` for the folder and `-rw-------` for each file. Keep directories owner-only (`700`) and files private (`600`). Don't use linked directories or store backup folders in `deployments`. This manual copy isn't an atomic update. If it stops halfway, [inspect the new folder](#correct-or-update-manual-settings) rather than repeating the block.

### Configuration reference

For a Client-only entry, use this structure in a plain-text editor. Replace the example IDs, version, [Client directory](client.md#find-an-existing-client), checksum, key and profile. Keep `schema_version` at `1`.

```json
{
  "schema_version": 1,
  "deployment_id": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
  "client": {
    "version": "0.19.0",
    "root": "/example/client",
    "bootstrap_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
  },
  "datastores": [{
    "key": "research",
    "id": "cccccccc-cccc-4ccc-8ccc-cccccccccccc",
    "execution_profiles": ["research-standard"]
  }]
}
```

- `deployment_id` and each Datastore `id` are lowercase UUIDs. The Deployment ID must match the original `client.toml`.
- `client.root` is the physical absolute directory **containing** `bin/`, not the executable, a `~` path or an unverified location. `version` has no leading `v`. The hash is 64 lowercase hexadecimal characters.
- Each Datastore needs a distinct key and ID and at least one approved profile. A profile name can occur only once across the entry. Use keys and profiles without spaces, control characters or a leading hyphen. Keep Browser display names out of manual records. `description` is optional. Unknown fields are rejected.
- For administration, you can add [console settings](status.md) or use an administration-only entry. At least one of `client` and `server` is required.

**Next:** [Verify the local configuration](check.md). No logout is needed.

### Correct or update manual settings

First confirm this is your manual entry, not an imported one. Finish all Client work. For a previously working entry, keep an unchanged private copy of both original files together **outside** the inventory before making corrections.

- **New folder incomplete:** if you are certain you just created it and one file is missing, copy only the missing verified file into that folder with your file manager. Decline any replacement prompt. Check privacy and [run the local checks](check.md). An incomplete folder can block other entries too.
- **Typo or new approved profile:** compare with the administrator's record. Correct only the manual `deployment.json` in a private editor. For another Datastore in this Deployment, add its complete record to `datastores` separated by a comma, not a new Deployment folder. Keep the other records intact. [List and check](check.md) before connecting.
- **New bootstrap, changed identity or trust, or damaged working pair:** preserve the existing files and ask the installation owner for the verified replacement pair and site change procedure. Don't edit `client.toml`, change a checksum to silence a failure or point a running Client at a new site. A software update is not a settings update.

If you can't confirm which copy is correct, stop and [ask support](help.md#ask-for-help-safely). Do not run `refresh` on a manual entry.

## Import settings

**Conditional development only — not available for v0.19.0.** [Check the upcoming v0.19.1 requirements](compatibility.md#workstation-and-client-versions). Use this for a **new** Deployment on this computer when downloads are available and the software combination is supported. Otherwise use [administrator settings](#administrator-settings). A visible button does not verify the file or grant access. Never use a preview sample or test fixture.

**Already downloaded `workstation.tre`?** Keep it private. You have **one hour from issue** to finish verification and save, not one hour from opening it. If you need more time, obtain a fresh file. Neither import nor refresh installs software, signs you in, opens a Session or grants access.

1. [Check for existing entries](#use-an-existing-entry-first). If the same Deployment is already present, use [refresh](#refresh-settings) for a signed entry or [manual updates](#correct-or-update-manual-settings) for a manual one. Don't create a second name.
2. [Prepare the software, download and locate the file](#get-a-private-download). Return here with `file` set in the same private terminal. Don't create an inventory folder for this entry yourself.
3. [Choose an unused name](#choose-a-local-name). Replace `example` and the **fictional** address below. Use the **Browser HTTPS origin** from your institution's independently trusted instructions, not the Runtime address, a login link or anything inside the file. Compare it with the origin shown in Profile. Use `https://` plus the lowercase host and, only if nonstandard, the port. No `:443`, trailing slash, path, query or fragment. Stop if they don't match.

   ```bash
   "$TRE_USE" import example "$file" --origin https://browser.example.test
   ```

4. [Review the request and save decision](#review-and-save). The new entry will contain a private `deployment.json` and the verified `client.toml`. If anything fails, [check what happened](help.md#configuration-recovery).

## Refresh settings

**Conditional development only — not available for v0.19.0.** [Check the upcoming v0.19.1 requirements](compatibility.md#workstation-and-client-versions). Use this to update a previously **imported** entry for the same Deployment, for example to add a Datastore. No routine refresh is required when the download expires. A manual entry has no verified issuer or selection history; [update it manually](#correct-or-update-manual-settings) instead. For another Deployment use [import](#import-settings) with a different name.

1. [Inspect your entry](#use-an-existing-entry-first). Confirm `schema_version` **2**, the original Browser origin, Deployment ID and current selection. If the issuer or identity must change, or either saved file is damaged, stop for [separate recovery](help.md#configuration-recovery). Refresh isn't a repair or site transfer.
2. [Prepare and download again](#get-a-private-download). Finish active work first. Select **everything you want to keep**, not just additions. For example, if you have visits and labs and select only labs, visits will be removed from this computer's entry. This doesn't revoke access at the site.
3. Use the existing local name and the new private file. The command uses the stored issuer to check the original site, so there is **no** `--origin` option.

   ```bash
   "$TRE_USE" refresh example "$file"
   ```

4. [Review and save](#review-and-save). Compare **Before** with **Replacement**, including each ID under **Added**, **Removed** and **Changed**. A subset can shrink or expand at the same revision. A higher revision can change approved details. An older revision, a conflicting record at the same revision, or a key or profile reassigned to another Datastore is refused. Never combine old and new lists yourself.

A physical Client change matters even at the same version: the saved entry points to the actual directory, not the moving `current` link. If the tool reports a change, compare the active directory with your installation receipt. If unexpected, decline and confirm the change with IT. If the exact Client is unavailable or withdrawn, preserve the entry and ask for an approved plan; don't redirect it or substitute another release.

## Get a private download

**For approved development import and refresh only.** If you already downloaded the file, confirm the prerequisites and [locate your copy](#locate-the-file) rather than requesting another. Use a private, unrecorded Bash terminal as your ordinary user. Don't redirect input or output, pipe answers or use a shared screen.

### Before downloading

- Ask the site for its independently confirmed Browser HTTPS origin and the expected [review details](#review-and-save), including the signer, revision, bootstrap fingerprint and Datastore bindings. Don’t send support a download or identifiers.
- [Check the signed settings prerequisites](handoff.md#signed-settings-prerequisites), including isolated Python dependencies. Select the authenticated installer's launcher, not a checkout. The shortcut below invokes the same command as bare `tre-use` only if that name resolves to this launcher.

  ```bash
  export TRE_USE="$HOME/.local/bin/tre-use"
  "$TRE_USE" --version
  "$TRE_USE" doctor
  "$TRE_USE" list
  ```

- [Check the active Client](client.md#check-the-installation) under the installer's `native/current`. Match the physical path and exact site-approved version for your platform. A package found elsewhere or the scripts version is not enough. Install separately if needed and approved. The first catalogue lists Linux 0.19.0 for WSL2 AMD64 only; that is **not** approval for signed downloads.
- Finish other workflows across all Deployments, [close your Sessions and sign out](cleanup.md), and let other native callers and installer jobs finish. The tools lock the installer and inventory during review, but unrelated programs may not respect those locks. Don't interrupt someone else's work.

### In the Browser

**Before downloading:** For each Datastore you want to include, you must already be admitted. If you aren’t, [request Study access or Study creation permission](access.md#choose-the-right-request) there and wait for the grant. Either is sufficient to establish admission; you don’t need both. Then return to Profile with the same ORCID account.

1. [Sign in](access.md#sign-in-to-the-browser). Open **Signed-in account → Profile**, verify your ORCID iD and open **Workstation configuration**. Compare the displayed Browser HTTPS origin with the address your site provided independently. No selected Datastore is needed. No separate download approval is needed. An administrator can disable downloads. Eligibility depends on current Datastore admission, site policy, readiness and an allowed profile, not a minimum number of Studies. If unavailable, [check the site options](help.md#configuration-recovery).
2. Select **1–128** eligible Datastores for this Deployment. For identical names, compare the displayed UUIDs with the site team. Don't guess by order. This selection doesn't switch the Datastore you're browsing.
3. The offer expires after **120 seconds**. Download can pause a little earlier. Choose **Refresh choices** when prompted. Checks survive only if the login, revision and every selected ID and label still match. Review the selection and count again. This button doesn't download a file or refresh your inventory.
4. Press **Download workstation configuration** once. The service rechecks each selected Datastore separately. A denial at any final check rejects the whole selection; a later withdrawal may not stop delivery. A file is not proof of current admission. **Download started** means check Downloads, not that a file was saved. If the Browser labels it a preview sample, delete it without importing. Sign out of the Browser when finished.

Choosing **Cancel**, navigating away or signing out discards pending choices, not files already saved.

### Locate the file

Keep the original bytes private. Don't unpack, edit, execute, email or put the file in a shared, synced or project folder. Use the Browser's download history to identify the **exact** file, including any renamed copy such as `workstation (1).tre`. Stop if unsure which one is current.

**Windows browser with WSL2:** Windows Downloads is not the Linux `Downloads` folder. In WSL2, convert the actual Windows path using `wslpath`. Keep the single quotes around the Windows path. Copy the file into a fresh private Linux folder, not the inventory. Stop if any step fails.

```bash
original=$(wslpath -u 'C:\Users\Example User\Downloads\workstation.tre')
private_dir=$(mktemp -d "$HOME/tre-download.XXXXXXXX")
file="$private_dir/workstation.tre"
(umask 077; set -C; cat "$original" > "$file")
```

**Already in your own Linux home**, or **native macOS only after separate platform approval**: if the file is in your private Downloads folder there, use this instead:

```bash
file="$HOME/Downloads/workstation.tre"
```

In either case, keep the double quotes around `"$file"` so a space doesn't split the name. Use a regular file owned by you, not a link. The file and parent folders must not be reached through symbolic links. Keep the same terminal open. Complete [first import](#import-settings) or [refresh](#refresh-settings) within **one hour of issue**. Expiry does not end a Session or expire installed settings or permissions.

## Review and save

**For signed import and refresh only.** Read the prompts yourself. Only lowercase `yes` followed by Enter means proceed. Type `no` to decline. Never send support a copy of the terminal review.

1. **Allow verification?** Check the proposed Browser origin against your independently known site **before** answering. Consent allows public requests for the site's current verification information and the release catalogue and Client archive. It doesn't send the personal file to the site or use your Browser login. The tool first checks the file against current site information. It may create the empty inventory folder even if you decline. If the origin is wrong, decline; don't try addresses until one works.
2. **Review the proposal.** Check the Deployment UUID and revision, Runtime address (which may differ from the Browser), exact Client version, **Signer** (the site’s verification key, not a person’s name) and **Bootstrap SHA-256** (the fingerprint of `client.toml`). Compare with the site's trusted information. Review every Datastore name, ID, key and allowed profile. Check the whole replacement on refresh. If anything is unexpected or you can't confirm a change, decline and [ask the site team](help.md#ask-for-help-safely).
3. **Save after verification?** For new or changed settings, confirm the local name and type `yes` only if you accept the whole proposal. The proposal is staged privately before the save prompt. After consent the tool downloads the approved Client archive for comparison, verifies the active installation and staged settings, and checks current site trust again before switching. This can take time. It does **not** install the archive. Catalogue verification history may advance even if saving fails.

**Unchanged refresh:** there is no second prompt if the proposed entry is identical. Verification still runs. `Already current. No settings changed.` means neither settings file was rewritten.

**New or changed entry:** wait for `Settings saved.` If interrupted or unsure of the result, [inspect the saved state](help.md#interrupted-settings-update) before retrying. Declining at either prompt does not replace the entry, but can't undo requests already sent.

### After saving

1. [List and inspect the saved entry](#use-an-existing-entry-first) against the proposal, then [run the local check](check.md). `list` alone shows a count, not which choices were saved.
2. After successful import or refresh, delete the private download and any working copy, including the Windows original if copied to WSL. Remove those items from Trash or Recycle Bin too. The tool reminds you; it doesn't delete them. **Keep** the installed pair under `deployments`.
3. [Sign in separately and verify live access](qualify.md). A local success does not guarantee that you can enter a Datastore or read a Study.
