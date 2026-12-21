#!/bin/bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
session="${1:?Usage: check-connection.sh SESSION_NAME}"

"$script_dir/tre" auth status --format json
"$script_dir/tre" --non-interactive --session "$session" session status --format json
"$script_dir/tre" --non-interactive --session "$session" datastore ping --format json
