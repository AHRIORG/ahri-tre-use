#!/bin/bash
# A fresh host filesystem and network namespace, never the user's Client state.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $(uname -sm) == 'Linux x86_64' ]] || exit 0
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
bwrap --unshare-user --unshare-net --unshare-pid --ro-bind /usr /usr \
  --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
  --ro-bind /etc /etc --dev /dev --proc /proc --tmpfs /run --tmpfs /tmp \
  --bind "$work" /home --setenv HOME '/home/test user' --unsetenv XDG_CONFIG_HOME \
  --setenv PATH /usr/bin:/bin --ro-bind "$PWD/scripts" /tools/scripts \
  --ro-bind "$PWD/tests/workspace.py" /test.py /usr/bin/python3 -IB /test.py
