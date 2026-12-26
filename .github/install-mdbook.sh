#!/bin/bash
set -euo pipefail
cd "$RUNNER_TEMP"
curl -fsSL --retry 3 -o mdbook.tar.gz https://github.com/rust-lang/mdBook/releases/download/v0.5.4/mdbook-v0.5.4-x86_64-unknown-linux-gnu.tar.gz
echo '3f28de05dafca9d0f2eab99c662116b0e37b89b1d96a08f8f430b9eeae958cd7  mdbook.tar.gz' | sha256sum --check -
tar xzf mdbook.tar.gz mdbook
