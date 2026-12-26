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
4. When ready for production, open [Draft a new release](https://github.com/AHRIORG/ahri-tre-use/releases/new).
   Choose or create a version tag on the reviewed commit containing the handbook
   and workflow. Leave **Set as a pre-release** unchecked, mark it as the latest
   release and click **Publish release**. A tag alone does not publish Production.
5. Check the new workflow run and open [Production](https://ahriorg.github.io/ahri-tre-use/stable/book/).
   Before the first release this page links to Development. Afterwards it uses
   the latest release's handbook, even when `main` changes.

If deployment is blocked, check **Settings → Environments → github-pages**.
Deployment rules must allow `main` and the release tags you use. Alternatively,
run the workflow manually on `main` after publishing the release. This also
refreshes both channels after changing which release is marked latest.
