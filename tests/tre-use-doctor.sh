#!/bin/bash
# Only synthetic tools and Client packages. No network, credentials or native login.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
# Doctor reports physical paths; macOS temporary paths can start with /var.
work=$(cd "$work" && pwd -P)
trap 'rm -rf -- "$work"' EXIT
export HOME="$work/PRIVATE home"
tools=$work/tools
mkdir "$HOME" "$tools"
for tool in jq tar awk id readlink; do ln -s "$(command -v "$tool")" "$tools/$tool"; done
for tool in shasum sha256sum; do ln -s /usr/bin/true "$tools/$tool"; done
cat >"$tools/uname" <<'SH'
#!/bin/bash
echo "${PLATFORM:-Linux x86_64}"
SH
cat >"$tools/bwrap" <<'SH'
#!/bin/bash
[[ " $* " == *' --unshare-user '*' --unshare-net '* && ${DENIED:-0} == 0 ]]
SH
chmod +x "$tools/uname" "$tools/bwrap"
doctor() { PATH="$tools${extra_path:+:$extra_path}" ./scripts/tre-use doctor "$@"; }
report() {
  local rc=0 expected=$1
  shift
  doctor "$@" --format json >"$work/report" 2>"$work/errors" || rc=$?
  [[ $rc == "$expected" && ! -s $work/errors ]]
  jq -es --argjson rc "$rc" 'length==1 and (.[0].ok == ($rc==0))' "$work/report" >/dev/null
  if grep -Eq 'PRIVATE|aaaaaaaa|bbbbbbbb|/run/|operator@' "$work/report"; then exit 1; fi
}
assert_report() { jq -e "$1" "$work/report" >/dev/null; }
for arg in trial --install --client-root '--client-root relative' '--format xml'; do
  rc=0
  # Intentional splitting for invalid argument lists.
  doctor $arg >"$work/out" 2>/dev/null || rc=$?
  [[ $rc == 2 && ! -s $work/out ]]
done
report 0
assert_report 'any(.data.checks[]; .message | contains("No usable Client"))'
[[ -z $(ls -A "$HOME") ]]
mv "$tools/jq" "$work/jq"
report 1
assert_report '.error | contains("Install jq")'
rc=0; doctor >"$work/out" || rc=$?
[[ $rc == 1 ]]
grep -q 'Install jq' "$work/out"
mv "$work/jq" "$tools/jq"
DENIED=1 report 1
assert_report 'any(.checks[]; .message | contains("namespaces"))'
mv "$tools/bwrap" "$work/bwrap"
report 1
assert_report 'any(.checks[]; .message | contains("Install bubblewrap"))'
mv "$work/bwrap" "$tools/bwrap"
PLATFORM='Darwin x86_64' report 1
assert_report 'any(.checks[]; .check=="platform" and .status=="fail")'

package="$HOME/PRIVATE Client"
entry="$HOME/.config/ahri-tre-use/deployments/PRIVATE"
mkdir -p "$entry" "$package/bin" "$package/share/ahri-tre" "$HOME/.local/ahri-tre"
ln -s "$package" "$HOME/.local/ahri-tre/current"
manifest="$package/share/ahri-tre/manifest.json"
cat >"$package/bin/ahri-tre" <<'SH'
#!/bin/bash
echo PRIVATE >&2
[[ $* == 'daemon status --format json' && $AHRI_TRE_PREFIX/bin/ahri-tre == "$0" ]] || exit 2
echo '{"ok":true,"data":{"status":"stopped","running":false,"path":"PRIVATE"}}'
SH
chmod +x "$package/bin/ahri-tre"
cp "$package/bin/ahri-tre" "$package/bin/ahri-tred"
echo '{"workspace_version":"0.18.0-rc.3","target":"x86_64-unknown-linux-gnu","package_name":"ahri-tre"}' >"$manifest"
jq --arg root "$package" '.client.root=$root' examples/deployment.example.json >"$entry/deployment.json"
report 0
assert_report '[.data.checks[] | select(.check=="client")] | length==1'
cp -R "$package" "$work/second"
extra_path="$work/second/bin"
report 0
assert_report 'any(.data.checks[]; .message | contains("Multiple Clients"))'
doctor >"$work/out"
if grep -Fq "$HOME" "$work/out"; then exit 1; fi
doctor --show-paths >"$work/out"
[[ $(grep -Fc "$package" "$work/out") == 1 ]]
grep -Fq "$work/second" "$work/out"
doctor --show-paths --format json | jq -e --arg first "$package" --arg second "$work/second" '
  [.data.checks[].root // empty] == [$first, $second]' >/dev/null
doctor --client-root "$HOME/.local/ahri-tre/current" --show-paths --format json |
  jq -e --arg first "$package" '[.data.checks[].root // empty] == [$first]' >/dev/null
report 0 --client-root "$package"
assert_report 'all(.data.checks[]; .status=="pass")'
jq --arg root "$package" '.client.root=$root | .client.version="1.2.3"' examples/deployment.example.json >"$entry/deployment.json"
report 1
assert_report 'any(.checks[]; .message | contains("version mismatch"))'
echo PRIVATE >"$entry/deployment.json"
report 1
assert_report 'any(.checks[]; .check=="inventory")'
report 0 --client-root "$package"
report 1 --client-root "$work/missing"
rm "$package/bin/ahri-tred"
report 1 --client-root "$package"
cp "$package/bin/ahri-tre" "$package/bin/ahri-tred"
rm "$entry/deployment.json"; rmdir "$entry"
export PLATFORM='Darwin arm64'
report 1 --client-root "$package"
assert_report 'any(.checks[]; .message | contains("incompatible"))'
echo '{"workspace_version":"0.18.0-rc.3","target":"aarch64-apple-darwin","package_name":"ahri-tre"}' >"$manifest"
unset extra_path
helper="$package/share/ahri-tre/client-credential-directory.sh"
cat >"$helper" <<'SH'
echo PRIVATE
echo checked >>"$HOME/probes"
[[ $1 == check && $3 == "$AHRI_TRE_PREFIX" && ${STAGED:-0} == 0 ]]
SH
report 0
[[ ! -e $HOME/probes ]]
assert_report 'any(.data.checks[]; .check=="registration" and .status=="info")'
lock="$HOME/.config/ahri-tre-use/.qualify.lock"
mkdir "$lock"
report 1 --client-root "$package"
[[ -d $lock && ! -e $HOME/probes ]]
rmdir "$lock"
STAGED=1 report 1 --client-root "$package"
assert_report 'any(.checks[]; .check=="registration" and .status=="fail")'
report 0 --client-root "$package"
assert_report 'any(.data.checks[]; .check=="registration" and .status=="pass")'
sed 's/"stopped"/"running"/;s/"running":false/"running":true/' "$package/bin/ahri-tre" >"$work/busy"
cp "$work/busy" "$package/bin/ahri-tre"
report 1 --client-root "$package"
assert_report 'any(.checks[]; .check=="idle" and .status=="fail")'
[[ ! -e $lock ]]
echo 'Workstation preflight, discovery, missing prerequisites and simulated Mac readiness passed.'
