#!/bin/bash
# Exercise only the public check command with synthetic workstation inputs.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export HOME="$work/PRIVATE home"
entry="$HOME/.config/ahri-tre-use/deployments/trial"
mkdir -p "$entry"
check() { ./scripts/tre-use check trial "$@"; }
fails() {
  local rc=0
  check --format json >"$work/out" 2>"$work/err" || rc=$?
  [[ $rc == 1 && ! -s $work/err ]]
  jq -es --arg expected "$1" 'length == 1 and .[0].ok == false and (.[0].error | contains($expected))' "$work/out" >/dev/null
  if grep -Eq 'PRIVATE|operator@|aaaaaaaa|bbbbbbbb' "$work/out"; then exit 1; fi
}
rmdir "$entry"
fails 'unknown Deployment'

# An administration-only entry needs the local SSH executable, not a connection.
mkdir -p "$entry" "$work/tools"
export PATH="$work/tools:$PATH"
cat >"$work/tools/ssh" <<'SH'
#!/bin/bash
[[ $* == -V ]] || touch "$HOME/contacted"
SH
chmod +x "$work/tools/ssh"
config="$entry/deployment.json"
jq 'del(.client,.datastores)' examples/deployment.example.json >"$config"
check --format json | jq -e '.ok and .data.name=="trial" and .data.client==null and .data.server=="ssh_available"' >/dev/null
[[ ! -e $HOME/contacted && $(check) == *trial*SSH* ]]

# Manual entries do not depend on the optional Python import environment.
ln -s /usr/bin/false "$work/tools/python3"
check --format json | jq -e '.ok' >/dev/null
rm "$work/tools/python3"

# Client-only: the hash and canonical top-level identity must agree before execution.
package="$work/PRIVATE Client"
bootstrap="$entry/client.toml"
jq --arg root "$package" 'del(.server) | .client.root=$root' examples/deployment.example.json >"$config"
fails 'missing bootstrap'
echo 'deployment_id = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"' >"$bootstrap"
fails 'bootstrap checksum'
set_hash() {
  local sha
  if command -v sha256sum >/dev/null; then sha=$(sha256sum <"$bootstrap"); else sha=$(shasum -a 256 <"$bootstrap"); fi
  jq --arg sha "${sha%% *}" '.client.bootstrap_sha256=$sha' "$config" >"$work/config"
  mv "$work/config" "$config"
}
sed 's/aaaa/eeee/g' "$bootstrap" >"$work/wrong"
cp "$work/wrong" "$bootstrap"
set_hash
fails 'bootstrap Deployment'
id_line='deployment_id = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"'
printf '%s\n' "$id_line" "$id_line" >"$bootstrap"; set_hash
fails 'bootstrap Deployment'
printf '%s\n' '[other]' "$id_line" >"$bootstrap"; set_hash
fails 'bootstrap Deployment'
echo "$id_line" >"$bootstrap"; set_hash
fails 'Client executables'

mkdir -p "$package/bin"
cat >"$package/bin/ahri-tre" <<'SH'
#!/bin/bash
set -eu
# Only accept the explicit bootstrap and the two local-only commands.
[[ $1 == --config && -f $2 && $3 == --non-interactive ]]
shift 3
case $(uname -s) in
  Linux) [[ ${TRE_ISOLATED:-} == 1 ]]; target=x86_64-linux-unix ;;
  Darwin) [[ $AHRI_TRE_PREFIX/bin/ahri-tre == "$0" ]]; target=aarch64-macos-unix ;;
esac
echo PRIVATE >&2
case "$*" in
  'version --format json')
    jq -nc --arg target "$target" '{ok:true,data:{program:"ahri-tre",version:"0.18.0-rc.3",target_platform:$target}}' ;;
  'doctor --strict --format json')
    echo '{"ok":true,"data":{"strict_mode":true,"overall_status":"ok","runtime_context":"local_only"}}' ;;
  *) exit 2 ;;
esac
SH
chmod +x "$package/bin/ahri-tre"
fails 'Client executables'
printf '#!/bin/sh\nexit 1\n' >"$package/bin/ahri-tred"
chmod +x "$package/bin/ahri-tred"
cp "$config" "$work/client-only"
jq '.client.version="0.17.0"' "$work/client-only" >"$config"
fails 'Client version'
cp "$work/client-only" "$config"
check --format json >"$work/out" 2>"$work/err"
jq -e '.ok and .data.client=={version:"0.18.0-rc.3",bootstrap:"verified",doctor:"passed"} and .data.server==null' "$work/out" >/dev/null
[[ ! -s $work/err && $(check) == *trial*Client*0.18.0-rc.3* ]]

# Exercise combined checks and native error handling without printing raw output.
jq -s '.[0].server=.[1].server | .[0]' "$work/client-only" examples/deployment.example.json >"$config"
check --format json | jq -e '.ok and .data.client.doctor=="passed" and .data.server=="ssh_available"' >/dev/null
[[ ! -e $HOME/contacted ]]
cp "$package/bin/ahri-tre" "$work/good"
sed 's/"overall_status":"ok"/"overall_status":"warning"/' "$work/good" >"$package/bin/ahri-tre"
fails 'diagnostics'
sed 's/"ok":true/"ok":false/' "$work/good" >"$package/bin/ahri-tre"
fails 'diagnostics'
sed 's/target=.[^ ;]*/target=wrong/g' "$work/good" >"$package/bin/ahri-tre"
fails 'platform'
cp "$work/good" "$package/bin/ahri-tre"
echo 'exit 1' >>"$package/bin/ahri-tre"
fails 'Client version'
echo 'exit 1' >>"$work/tools/ssh"
fails 'SSH'
cp "$work/client-only" "$config"
cp "$work/good" "$package/bin/ahri-tre"
check --format json | jq -e .ok >/dev/null
rc=0
./scripts/tre-use check >"$work/out" 2>"$work/err" || rc=$?
[[ $rc == 2 && ! -s $work/out ]]
# Exercise the Mac adapter without claiming native Mac verification on Linux.
if [[ $(uname -s) == Linux ]]; then
  cat >"$work/tools/uname" <<'SH'
#!/bin/bash
case $1 in
  -sm) echo Darwin arm64 ;;
  -s) echo Darwin ;;
  *) exit 2 ;;
esac
SH
  chmod +x "$work/tools/uname"
  AHRI_TRE_PREFIX=/PRIVATE check --format json | jq -e '.ok and .data.platform=="Darwin arm64"' >/dev/null
  echo '#!/bin/bash' >"$work/tools/uname"
  echo 'echo Darwin x86_64' >>"$work/tools/uname"
  fails 'unsupported workstation'
fi
echo 'Local Deployment checks passed'
