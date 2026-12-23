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
