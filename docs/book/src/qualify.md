# Verify Datastore access

Choose `qualify` for a yes/no connection test. It checks whether your account can open a Session and run a Study listing **without displaying Study names**. To keep working after sign-in, choose [an interactive shell](shell.md) instead.

## Prepare for sign-in

1. [Check this computer](check.md). Confirm the Deployment, [Datastore key](inventory.md#what-is-a-datastore-key) and approved profile. Finish other Client work first. Use one workflow at a time, even across terminals. [WSL2 starts fresh; native Mac state is shared](compatibility.md#wsl2-temporary-files-and-sign-out). Confirm [platform approval](compatibility.md) before proceeding.
2. Join the approved network or VPN. Use the published addresses for the Trusted runtime and the sign-in callback (the page your browser returns to after ORCID). Both must be reachable with trusted certificates. `tre-use` does not configure DNS, a tunnel or browser trust.
3. Have a private browser and terminal ready. Use the approved ORCID provider and account. Use the same identity as for your Browser approval. Being signed into the TRE Browser does not sign in this Client. The browser can be on Windows; the callback goes to the site, not a local WSL listener.

### Browser trust on macOS

**Mac development guidance only.** Your browser needs to trust the site you return to after ORCID sign-in. macOS keeps a list of trusted certificate authorities in Keychain. Browsers such as Safari use that list to check that a site is genuine. **If your browser already trusts the sign-in site, you needn't change anything.** Other browsers may use their own trust settings.

The Client checks the Trusted runtime separately using the certificates in `client.toml`. If the browser warns about a certificate, stop. Check the network, hostname and your organization's published trust instructions. Never accept an unknown certificate or bypass the warning.

## Run the check

**Several Datastores?** [Inspect the saved records](inventory.md#use-an-existing-entry-first) privately. Match the intended UUID first, then take the key and profile from that same record. For example, if `labs` has `labs-read` and `research` has `research-standard`, use `labs` with `labs-read` for laboratory work. Changing **Current Datastore** in the Browser does not select it here. Verify each separately, finishing one before starting another.

Use the local name and [configured key](inventory.md#what-is-a-datastore-key), not a display name or UUID. Choose **one** command. With exactly one approved profile:

```bash
"$TRE_USE" qualify example research
```

With several, explicitly name the approved profile for this task:

```bash
"$TRE_USE" qualify example research --execution-profile research-standard
```

A profile selects a Datastore; it is not itself proof of the Datastore's identity.

Keep the command running. Open the displayed sign-in link only in your trusted browser. Check the provider and account, complete authorization and return to the terminal. Never record the URL or bypass a certificate warning. Browser success alone is not the final result.

## Read the result

```text
example / research (research-standard): Session verified, ping and Study list passed; Session closed, logout and daemon shutdown complete.
```

The check confirmed a live Session against the expected Deployment ID, Datastore key and ID, then ran a ping and Study listing. Success does not establish access to individual Studies or Datasets. There is no Session left to reuse.

If the check fails or is interrupted, [confirm cleanup](help.md#interrupted-cleanup) before retrying. Do not launch another Client to force a logout.

## Start work after qualification

`qualify` proved you could sign in, enter that Datastore and run the checks **at that time**. It didn't leave you signed in. It doesn't tell you whether the Study list was empty, whether you can create Studies or whether you can read a particular resource. A creator with [no accessible Studies](access.md#current-permissions) can still pass if admitted and allowed to list. Creation and each data operation have their own checks.

- For a one-time list, [run the Study discovery workflow](automation.md#list-visible-studies-once). Complete a new login. It opens and closes its own Session and can legitimately return `No visible Studies.` Treat returned names and IDs as private.
- To work interactively, [open a shell](shell.md). The shell selects the Deployment only. Follow the separate login, Session and identity checks there, then [close and sign out](cleanup.md) yourself.

Before using a Dataset, review the [Study conditions and version history](access.md#explore-a-study) and [Governance and Provenance](https://ahriorg.github.io/ahri-tre-rs/stable/book/governance-provenance.html). If permission changes, [stop and check access](help.md#connection-and-cleanup).
