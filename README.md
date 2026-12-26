# AHRI-TRE Workstation

[![Handbook: production](https://img.shields.io/badge/handbook-production-555555)](https://ahriorg.github.io/ahri-tre-use/stable/book/)
[![Handbook: development](https://img.shields.io/badge/handbook-development-007ec6)](https://ahriorg.github.io/ahri-tre-use/dev/book/)

**Production** follows the latest GitHub release. **Development** follows `main`.
Until the first release, use Development or [read the source](docs/book/src/index.md).

Use these tools to connect to an AHRI Trusted Research Environment (TRE) from
WSL2 on AMD64 or macOS on Apple Silicon. Check your configuration, verify
Datastore access, open an interactive shell or run a repeatable workflow.
Use the TRE Browser for routine exploration of Studies and Datasets.

## Workstation versions

Run `./scripts/tre-use --version` offline. [VERSION](VERSION) identifies the
workstation tools and handbook, independently of the [native Client](docs/book/src/compatibility.md#workstation-and-client-versions).
For a reproducible checkout use the tag of a [published release](https://github.com/AHRIORG/ahri-tre-use/releases),
not `main`, which can contain unreleased changes. See the [changelog](CHANGELOG.md).

## Start here

Read the [Workstation Handbook](docs/book/src/index.md) or browse its
[contents](docs/book/src/SUMMARY.md). To check this computer offline,
install Git, Bash and `jq`, then run:

```bash
git clone https://github.com/AHRIORG/ahri-tre-use.git
cd ahri-tre-use
./scripts/tre-use doctor
./scripts/tre-use list
```

[Doctor](docs/book/src/handoff.md#check-workstation-readiness) checks local prerequisites
and looks for Client packages without choosing one. A missing Client and an empty
inventory are normal on a new workstation. Neither command needs GitHub credentials,
a Client login or a connection to a Deployment.

For live work, [obtain a compatible native Client](docs/book/src/client.md)
and [configure a Deployment](docs/book/src/inventory.md) using trusted settings.
This repository does not contain the native binaries, credentials or Deployment
configuration. Downloading these tools does not grant access to data.

| Task | Guide |
| --- | --- |
| Check local settings | [Check this computer](docs/book/src/check.md) |
| Verify a login and Session | [Verify Datastore access](docs/book/src/qualify.md) |
| Work interactively | [Open a shell](docs/book/src/shell.md) and [clean up](docs/book/src/cleanup.md) |
| Automate commands | [Run a command or workflow](docs/book/src/automation.md) |
| Start a research project | [Set up a workspace](docs/book/src/workspace.md) and [work with an AI agent](docs/book/src/agent.md) |
| Prepare SQL for High-risk Datasets | [Disclosure rules](docs/book/src/disclosure.md) and [governed transformations](docs/book/src/transformation.md) |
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
