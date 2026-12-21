#!/bin/bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
session="${1:?Usage: list-datasets.sh SESSION_NAME STUDY_NAME}"
study="${2:?Usage: list-datasets.sh SESSION_NAME STUDY_NAME}"

exec "$script_dir/tre" --non-interactive --session "$session" --study "$study" \
  dataset list --format json
