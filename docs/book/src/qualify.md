# Verify Datastore access

Choose `qualify` for a yes/no connection test. It checks whether your account can open a Session and run a Study listing **without displaying Study names**. To keep working after sign-in, choose [an interactive shell](shell.md) instead.

## Prepare for sign-in

1. [Check this computer](check.md). Confirm the Deployment, [Datastore key](inventory.md#what-is-a-datastore-key) and approved profile. Use an idle Client. Confirm [platform approval](compatibility.md) before proceeding.
2. Join the approved network or VPN. Use the published addresses for the Trusted runtime and the sign-in callback (the page your browser returns to after ORCID). Both must be reachable with trusted certificates. `tre-use` does not configure DNS, a tunnel or browser trust.
3. Have a private browser and terminal ready. Use the approved ORCID provider and account. Being signed into the TRE Browser does not sign in this Client.

### Browser trust on macOS

**Mac development guidance only.** Your browser needs to trust the site you return to after ORCID sign-in. macOS keeps a list of trusted certificate authorities in Keychain. Browsers such as Safari use that list to check that a site is genuine. **If your browser already trusts the sign-in site, you needn't change anything.** Other browsers may use their own trust settings.

The Client checks the Trusted runtime separately using the certificates in `client.toml`. If the browser warns about a certificate, stop. Check the network, hostname and your organization's published trust instructions. Never accept an unknown certificate or bypass the warning.

## Run the check

```bash
"$TRE_USE" qualify example research --execution-profile research-standard
```

If the inventory lists exactly one profile for `research`, you can omit `--execution-profile research-standard`. Otherwise choose one explicitly. A profile selects a Datastore; it is not itself proof of the Datastore's identity.

Keep the command running. Open the displayed sign-in link only in your trusted browser. Check the provider and account, complete authorization and return to the terminal. Never record the URL or bypass a certificate warning. Browser success alone is not the final result.

## Read the result

```text
example / research (research-standard): Session verified, ping and Study list passed; Session closed, logout and daemon shutdown complete.
```

The check confirmed a live Session against the expected Deployment ID, Datastore key and ID, then ran a ping and Study listing. Success does not establish access to individual Studies or Datasets. There is no Session left to reuse.

If the check fails or is interrupted, [confirm cleanup](help.md#interrupted-cleanup) before retrying. Do not launch another Client to force a logout.
