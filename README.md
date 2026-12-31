# AHRI-TRE Workstation

[![Handbook: production](https://img.shields.io/badge/handbook-production-555555)](https://ahriorg.github.io/ahri-tre-use/stable/book/)
[![Handbook: development](https://img.shields.io/badge/handbook-development-007ec6)](https://ahriorg.github.io/ahri-tre-use/dev/book/)

**Production** follows the latest GitHub release. **Development** follows `main`.
The [researcher handbook](docs/book/src/index.md) is the starting point for
working with an AHRI Trusted Research Environment (TRE). Development may
describe features that your site has not approved.

## Start here

- [Explore the Browser and request access](docs/book/src/access.md) without installing software.
- [Prepare a project offline](docs/book/src/workspace.md) with fictional examples.
- [Set up or return to a workstation](docs/book/src/index.md#workstation-setup).
  Check existing tools and settings before installing anything.

The first signed catalogue lists Linux Client 0.19.0 for WSL2 AMD64, not
Apple Silicon. A public clone can support manual workflows but isn't the
[verified installer route](docs/book/src/handoff.md). For v0.19.0 use
[administrator settings](docs/book/src/inventory.md#administrator-settings),
not a personal Browser download. Personalised downloads are **required for
the upcoming v0.19.1 release**, not available on v0.19.0. Each site must
separately approve and enable them. Neither software nor settings grant access.

The tagged v0.1.0 handbook predates the Profile destinations and signed
commands. If a link opens the wrong section or the editions differ, ask for
the matching approved instructions; don't switch channels to enable a feature.

## Workstation versions

Run `./scripts/tre-use --version` offline. [VERSION](VERSION) identifies the
workstation tools and handbook, independently of the [native Client](docs/book/src/compatibility.md#workstation-and-client-versions).
For a reproducible checkout use the tag of a [published release](https://github.com/AHRIORG/ahri-tre-use/releases),
not `main`, which can contain unreleased changes. See the [changelog](CHANGELOG.md).

| Task | Guide |
| --- | --- |
| Choose or update settings | [Configure a Deployment](docs/book/src/inventory.md) or [recover an interrupted change](docs/book/src/help.md#configuration-recovery) |
| Check local settings | [Check this computer](docs/book/src/check.md) |
| Verify a login and Session | [Verify Datastore access](docs/book/src/qualify.md) |
| Work interactively | [Open a shell](docs/book/src/shell.md) and [clean up](docs/book/src/cleanup.md) |
| Automate commands | [Run a command or workflow](docs/book/src/automation.md) |
| Start a research project | [Set up a workspace](docs/book/src/workspace.md) and [work with an AI agent](docs/book/src/agent.md) |
| Run independent agent commands | [Experimental shared native Session](docs/book/src/shared.md) (live qualification pending) |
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
