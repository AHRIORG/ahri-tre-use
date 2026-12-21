# AHRI-TRE Workstation

Use these tools to connect to an AHRI Trusted Research Environment (TRE) from
WSL2 on AMD64 or macOS on Apple Silicon. Check your configuration, verify
Datastore access, open an interactive shell or run a repeatable workflow.
Use the TRE Browser for routine exploration of Studies and Datasets.

## Start here

Read the [Workstation Handbook](docs/book/src/index.md) or browse its
[contents](docs/book/src/SUMMARY.md). To try the offline inventory command,
install Git, Bash and `jq`, then run:

```bash
git clone https://github.com/AHRIORG/ahri-tre-use.git
cd ahri-tre-use
./scripts/tre-use list
```

An empty table is normal on a new workstation. No GitHub account, Client login
or connection to a Deployment is needed for this check.

For live work, [obtain a compatible native Client](docs/book/src/handoff.md)
and [configure a Deployment](docs/book/src/inventory.md) using trusted settings.
This repository does not contain the native binaries, credentials or Deployment
configuration. Downloading these tools does not grant access to data.

| Task | Guide |
| --- | --- |
| Check local settings | [Check this computer](docs/book/src/check.md) |
| Verify a login and Session | [Verify Datastore access](docs/book/src/qualify.md) |
| Work interactively | [Open a shell](docs/book/src/shell.md) and [clean up](docs/book/src/cleanup.md) |
| Automate commands | [Run a command or workflow](docs/book/src/automation.md) |
| Check an installation you administer | [Deployment status](docs/book/src/status.md) |

See the [command reference](docs/book/src/commands.md), [glossary](GLOSSARY.md)
and [workstation design](docs/architecture.md). For changes, read
[Contributing](CONTRIBUTING.md). Report [security concerns privately](SECURITY.md).

## Licence and attribution

Except where separately marked, the workstation scripts, examples, tests and
documentation are licensed under [Creative Commons Attribution-NonCommercial-ShareAlike
4.0 International](https://creativecommons.org/licenses/by-nc-sa/4.0/) ([legal text](LICENSE)).
Credit **Africa Health Research Institute**, link to the source and licence,
indicate changes and share adaptations under the same terms. Commercial use
requires separate permission. The [handbook stylesheet](docs/book/theme/ahri-tre.css)
retains its MIT notice. These terms do not license separately distributed AHRI-TRE
binaries or research data.

Suggested attribution: [AHRI-TRE Workstation](https://github.com/AHRIORG/ahri-tre-use)
by Africa Health Research Institute, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
