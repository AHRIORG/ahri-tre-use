# Contributing to AHRI-TRE Workstation

1. Fork the repository, clone your fork and create a topic branch from `main`.
2. Keep the change focused on [workstation tasks](docs/architecture.md#what-belongs-in-this-repository).
   Use synthetic examples. Never include real hostnames, configuration, login
   links, tokens, SSH material, Study metadata or private logs in Git or issues.
3. Test your changes and push the topic branch to your fork.
4. Open a pull request targeting `AHRIORG/ahri-tre-use:main`. Describe what
   changed, why, and which checks you ran. Only the designated maintainer
   can merge into `main`. Contributors with write access may also use a
   non-`main` branch in this repository.

Submit only work you may share under the [repository licence](README.md#licence-and-attribution).
Retain notices for separately licensed material. For vulnerabilities, use
[private reporting](SECURITY.md), not an issue or pull request.

## Local checks

Run from the repository root. On Linux the offline shell tests use Bash, `jq`,
bubblewrap with working user namespaces, coreutils and util-linux. They use
synthetic fixtures, not a live Deployment. On Apple Silicon macOS, run the same
loop; Linux namespace and util-linux terminal checks still need a Linux run.

```bash
for suite in tests/*.sh; do bash "$suite" || break; done
```

For handbook changes, use Python 3.9+, Bash, `jq` and
[mdBook 0.5.4](https://github.com/rust-lang/mdBook/releases/tag/v0.5.4):

```bash
python3 tests/handbook.py
mdbook serve docs/book --hostname 127.0.0.1 --port 3000
```

Open <http://127.0.0.1:3000/> and press Ctrl+C when finished. Do not commit generated HTML.

For changes to the [maintainer release checks](docs/release-review.md), run
`python3 tests/client-release.py`. These tests use synthetic archives only.
For [installer and release catalogue](docs/contracts/releases-v1/README.md)
changes, also run `python3 tests/installer.py` on either supported platform with
Python 3.9+ and OpenSSL. It signs temporary synthetic fixtures and makes no network requests.

For [connection package](docs/contracts/connection-v1/README.md) or inventory
changes, also run the following with Python 3.9+, `cryptography` (Ed25519),
`tomli` on Python <3.11, OpenSSL, a C compiler (`cc`) and the shell suite
prerequisites. The Python packages must be available in isolated mode (`-I`),
for example in a virtual environment, not only in user site-packages.

```bash
python3 -B tests/connection.py
python3 -B tests/import-refresh.py
```

On Apple Silicon, use native Homebrew Python 3.11+ in a persistent virtual
environment. Run the first two commands **once**, with installation approval,
using a new directory. In later shells use the environment's interpreter
directly, or prepend its `bin` directory to `PATH` for `tre-use`. Isolated
Python does not use packages installed only in the user site directory.

```bash
/opt/homebrew/bin/python3 -I -m venv "$HOME/.venvs/ahri-tre-use"
"$HOME/.venvs/ahri-tre-use/bin/python3" -I -m pip install --only-binary=:all: cryptography
export PATH="$HOME/.venvs/ahri-tre-use/bin:/opt/homebrew/bin:$PATH"
python3 -I -c 'from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey'
python3 -B tests/connection.py
python3 -B tests/import-refresh.py
bash tests/tre-use-workspace.sh
```

The Mac workspace fixture checks lock contention and signal propagation only.
It does not establish [installed agent support](docs/contracts/shared-workspace.md).

The CLI tests use a private temporary home and terminal, disposable signing
keys, simulated HTTPS and a small C stand-in. They do not check real native
bootstrap acceptance, registration or an actual site. Never use a real download.

## Publish the handbook on GitHub Pages

Maintainers publish both channels as one site. No `gh-pages` branch or committed
HTML is needed. Review the handbook for public release before enabling Pages.

1. In [Settings → Pages](https://github.com/AHRIORG/ahri-tre-use/settings/pages),
   under **Build and deployment**, set **Source** to **GitHub Actions**.
2. Merge the [Workstation handbook workflow](.github/workflows/documentation.yml)
   into `main`. Pull requests only run checks. If the workflow is already on
   `main`, open [Actions → Workstation handbook](https://github.com/AHRIORG/ahri-tre-use/actions/workflows/documentation.yml),
   choose **Run workflow**, select `main` and click **Run workflow**.
3. Wait for `check` and `deploy` to pass. Approve the `github-pages` deployment
   if prompted. Open [Development](https://ahriorg.github.io/ahri-tre-use/dev/book/)
   and check a chapter and the search box. Each push to `main` refreshes Development.
4. Follow [Release the workstation](#release-the-workstation) to publish Production.
   Before the first release, [Production](https://ahriorg.github.io/ahri-tre-use/stable/book/)
   links to Development. Later builds read the handbook and version from the
   latest release tag, not from `main`.

If the handbook deployment fails, check **Settings → Environments → github-pages**
allows `main`, then rerun **Workstation handbook** on `main`. Don't recreate a release
just to refresh the site.

## Release the workstation

[VERSION](VERSION) is the single source of the workstation version. Use stable
[Semantic Versioning](https://semver.org/) numbers without a `v` in this file.
Start at `0.1.0`. While the interface is evolving, increment the minor version
for features or breaking changes and the patch for fixes. From `1.0.0`, increment
the major version for incompatible changes to commands, JSON results or inventory
formats, the minor for compatible features and the patch for fixes. The native
Client and Deployment are versioned separately.

1. Keep changes under `## Unreleased` in [CHANGELOG.md](CHANGELOG.md). For a
   release, move them into a new `## MAJOR.MINOR.PATCH` section immediately
   below it, update `VERSION` and review [Client compatibility](docs/book/src/compatibility.md#workstation-and-client-versions).
   Check the notes with `python3 tools/workstation-release.py "v$(cat VERSION)"`.
2. Merge the reviewed release changes to `main`. A pull request runs checks only.
   Confirm the commit and that the release notes are suitable for public distribution.
3. In **Actions → Workstation release → Run workflow**, select `main` and enter
   the exact new tag (for example `v0.1.0`). **This publishes immediately after
   the checks pass.** Do not create the tag or GitHub release separately.
4. Check [Releases](https://github.com/AHRIORG/ahri-tre-use/releases) and the
   separate **Workstation handbook** run. Verify the Production title matches
   the tag. Development can include newer changes than the version it displays.

This publishes a source release only. It does not publish a signed catalogue,
installer archives or Client binaries. Those require [separate review](docs/release-review.md).
