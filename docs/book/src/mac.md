# Apple Silicon Mac

Open Terminal on your Mac desktop. If your usual shell is zsh, type `bash` first. Check the platform and tools:

```bash
uname -sm
command -v bash git jq tar shasum
```

Expect `Darwin arm64` and one path per tool. On GitHub, **`aarch64-apple-darwin` means macOS on Apple Silicon**. If an Apple Silicon Mac reports `x86_64`, reopen Terminal without Rosetta before choosing a download.

If Git is missing, follow the macOS developer tools prompt. If you already use Homebrew, install the JSON tool with `brew install jq`. Alternatively, use the official [jq download](https://jqlang.org/download/).

## Find and use the Client

[Find your Client directory](handoff.md#3-find-an-existing-client) or follow the first installation procedure. Simply unpacking the Client isn't enough: the installer must register it for your account so it can store sign-in information securely. The workstation checks registration before starting a shell or workflow. If registration fails, check the selected directory against your installation receipt. Do not start another installation over it.

## Before signing in

Your browser needs to trust the site you return to after ORCID sign-in. macOS keeps a list of trusted certificate authorities in Keychain. Browsers such as Safari use that list to check that a site is genuine. **If your browser already trusts the sign-in site, you needn't change anything.** Other browsers may use their own trust settings.

The Client checks the Trusted runtime separately using the certificates in `client.toml`. If the browser warns about a certificate, stop. Check the network, hostname and your organization's published trust instructions. Never accept an unknown certificate or bypass the warning.

## Use one Client at a time

Finish and [clean up](cleanup.md) one account and Deployment before starting another, including in other terminals. `qualify`, `workflow`, `shell` and `run` use a lock to prevent overlapping tasks. Other native Client programs may not respect that lock. If it is busy, return to the original terminal. Never delete the lock to force entry.

**Next:** [Download the tools from GitHub](handoff.md#2-get-the-workstation-scripts-from-github).
