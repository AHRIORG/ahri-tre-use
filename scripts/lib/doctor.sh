# Offline preflight. Only fixed messages and validated metadata enter the report.
# Do not execute a Client or registration helper found by discovery.
finding() {
  local row
  printf -v row '%s\t%s\t%s' "$1" "$2" "$3"
  if [[ $show_paths == true && -n ${4:-} ]]; then row+=$'\t'"$4"; fi
  row+=$'\n'
  findings+=$row
  if [[ $2 == fail ]]; then ready=false; fi
}

require_tool() {
  if ! command -v "$1" >/dev/null; then
    finding "$1" fail "$2"
  fi
}

linux_preflight() {
  require_tool readlink 'Install coreutils for WSL path handling.'
  require_tool sha256sum 'Install coreutils for checksum verification.'
  if ! command -v bwrap >/dev/null; then
    finding isolation fail 'Install bubblewrap (on Ubuntu: sudo apt install bubblewrap).'
  elif ! bwrap --die-with-parent --unshare-user --unshare-pid --unshare-ipc --unshare-net \
      --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
      --tmpfs /run --dir /run/ahri-tre --perms 0700 --dir /run/ahri-tre/client \
      --clearenv -- /usr/bin/true </dev/null >/dev/null 2>&1; then
    finding isolation fail 'Bubblewrap cannot create the required namespaces. Check WSL2 and local user namespace policy.'
  else
    finding isolation pass 'Bubblewrap created an offline namespace.'
  fi
}

# Run only for a directory the caller explicitly chose to trust. The native
# check owns registration details. Never take a lock or read a credential.
mac_client() {
  local package=$1
  export AHRI_TRE_PREFIX="$package"
  if ! /bin/bash "$package/share/ahri-tre/client-credential-directory.sh" \
        check "$(id -un)" "$package" </dev/null >/dev/null 2>&1; then
    finding registration fail 'Registration not confirmed. Check the installation receipt and resume the original setup if needed.'
  elif ! daemon_stopped "$package/bin/ahri-tre" </dev/null 2>/dev/null; then
    finding idle fail 'Daemon active or status unknown. Check the existing Client with its owner.'
  else
    finding registration pass 'Mac Client registration confirmed and daemon stopped.'
  fi
}

# Collapse aliases by physical directory, not by version. Never infer trust
# from a directory, a manifest or a Deployment with the same version.
candidate() {
  local path=$1 source=$2 expected=${3:-} package manifest version i
  if ! package=$(cd -P -- "$path" 2>/dev/null && [[ ! $PWD =~ [[:cntrl:]] ]] && pwd -P); then
    finding client fail "$source: directory unavailable. Check the installation path."
    return
  fi
  for ((i=0; i<count; i++)); do
    if [[ ${roots[i]} == "$package" ]]; then
      if [[ -n $expected && ${versions[i]} != "$expected" ]]; then
        finding client fail 'Inventory version mismatch. Review the expected release with tre-use check NAME.'
      fi
      return
    fi
  done
  manifest=$package/share/ahri-tre/manifest.json
  if [[ ! -f $package/bin/ahri-tre || ! -x $package/bin/ahri-tre ||
        ! -f $package/bin/ahri-tred || ! -x $package/bin/ahri-tred || ! -f $manifest ]] ||
     ! version=$(jq -esr --arg target "$target" '
       select(length == 1) | .[0] | select(.package_name == "ahri-tre" and .target == $target)
       | .workspace_version | select(type == "string" and test("^[0-9]+[.][0-9]+[.][0-9]+(-[A-Za-z0-9.-]+)?\\z"))
     ' "$manifest" 2>/dev/null); then
    finding client fail "$source: incomplete or incompatible Client. Check the native package and platform."
    return
  fi
  roots[count]=$package
  versions[count]=$version
  count=$((count+1))
  finding client pass "$source: Client $version (package files only)." "$package"
  if [[ -n $expected && $expected != "$version" ]]; then
    finding client fail 'Inventory version mismatch. Review the expected release with tre-use check NAME.'
  fi
}

discover_clients() {
  local records expected path receipt exe
  if records=$(entries | jq -sr '
      if any(.error) or any(group_by(.deployment_id)[]; length>1) then error("invalid inventory")
      else .[] | .client // empty | .version + "\t" + .root end' 2>/dev/null); then
    while IFS=$'\t' read -r expected path; do
      [[ -n $path ]] || continue
      candidate "$path" Inventory "$expected"
    done <<<"$records"
  else
    finding inventory fail 'Review the inventory with tre-use list. No entries were selected.'
  fi
  path=$HOME/.local/ahri-tre/current
  if [[ -e $path || -L $path ]]; then candidate "$path" current; fi
  for receipt in /etc/ahri-tre-client/installations/*; do
    [[ -f $receipt && ! -L $receipt && -r $receipt ]] || continue
    IFS= read -r path <"$receipt" || continue
    [[ $path == "$HOME/"* && ! $path =~ [[:cntrl:]] ]] || continue
    if [[ -d $path/current ]]; then path=$path/current; fi
    candidate "$path" Registration
  done
  while IFS= read -r exe; do
    [[ $exe == /*/bin/ahri-tre ]] || continue
    candidate "${exe%/bin/ahri-tre}" PATH
  done < <(type -aP ahri-tre 2>/dev/null || :)
}

inspect_clients() {
  local -a roots versions
  local count=0 lock=$HOME/.config/ahri-tre-use/.qualify.lock
  local credential=/private/var/run/ahri-tre/client/credential
  if [[ -n $client_root ]]; then
    candidate "$client_root" Selected
  else
    discover_clients
  fi
  if [[ $count == 0 ]]; then
    finding discovery info 'No usable Client found. Obtain a compatible package before connecting.'
  elif [[ $count -gt 1 ]]; then
    if [[ $show_paths == true ]]; then
      finding discovery info 'Multiple Clients found. Use --client-root DIR to inspect one trusted installation.'
    else
      finding discovery info 'Multiple Clients found. Use doctor --show-paths to see their directories.'
    fi
  fi
  if [[ $platform == 'Darwin arm64' ]]; then
    if [[ -e $lock || -L $lock ]]; then
      finding idle fail 'Mac Client lock present. Finish the existing workflow; do not remove its lock.'
    elif [[ -e $credential || -L $credential ]]; then
      finding idle fail 'A credential is present. Finish the existing login with its owner.'
    elif [[ -n $client_root && $ready == true && $count == 1 ]]; then
      source "$scripts/lib/client-idle.sh"
      mac_client "${roots[0]}"
    elif [[ $count -gt 0 ]]; then
      finding registration info 'Registration not checked. Use --client-root DIR for a trusted Mac installation.'
    fi
  fi
}

doctor() {
  local platform target findings='' ready=true
  platform=$(uname -sm 2>/dev/null) || platform=unknown
  case $platform in
    'Linux x86_64') target=x86_64-unknown-linux-gnu ;;
    'Darwin arm64') target=aarch64-apple-darwin ;;
    *) finding platform fail 'Use WSL2 AMD64 or a native Apple Silicon terminal.' ;;
  esac
  if [[ $EUID == 0 ]]; then finding account fail 'Use an ordinary account without sudo.'; fi
  require_tool id 'Install the standard user account tools.'
  require_tool tar 'Install tar for unpacking native packages.'
  require_tool awk 'Install awk for checking the Deployment identity.'
  if [[ -n ${target:-} ]]; then
    finding platform pass "$platform"
    if [[ $platform == 'Linux x86_64' ]]; then
      linux_preflight
    else
      require_tool shasum 'Install shasum for checksum verification.'
    fi
  fi
  if ! jq -ne 'true' </dev/null >/dev/null 2>&1; then
    if [[ $format == json ]]; then
      echo '{"ok":false,"error":"Install jq (Ubuntu: sudo apt install jq; macOS: brew install jq), then rerun doctor."}'
      return 1
    fi
    finding jq fail 'Install jq (Ubuntu: sudo apt install jq; macOS: brew install jq), then rerun doctor.'
  elif [[ -n ${target:-} ]]; then
    if [[ $ready == true ]]; then finding tools pass 'Required command-line tools available.'; fi
    inspect_clients
  fi
  if [[ $format == json ]]; then
    printf '%s' "$findings" | jq -Rn --argjson ready "$ready" '
      [inputs | split("\t") | {check:.[0],status:.[1],message:.[2]} +
        (if .[3] then {root:.[3]} else {} end)] as $checks |
      if $ready then {ok:true,data:{checks:$checks}}
      else {ok:false,error:"Workstation checks failed",checks:$checks} end'
  else
    printf 'AHRI-TRE workstation\n'
    local check status message directory
    while IFS=$'\t' read -r check status message directory; do
      printf '  %-5s %-14s %s\n' "$status" "$check" "$message"
      if [[ -n $directory ]]; then printf '%22s %s\n' '' "$directory"; fi
    done <<<"${findings%$'\n'}"
    if [[ $ready == true ]]; then echo 'Local prerequisites passed. Use check NAME for a configured Deployment.'; fi
  fi
  [[ $ready == true ]]
}
