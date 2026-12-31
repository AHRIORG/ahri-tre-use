# Sourced by tre-use. Emit only the public result, never the selected record.
check_error() {
  jq -n --arg message "$1" '{ok:false,error:$message}'
  exit 0  # tre-use renders the error and sets the public exit code
}

# Only run the two local metadata/diagnostic commands. Do not use a PATH Client.
probe() {
  if [[ $platform == 'Linux x86_64' && ${workspace:-false} != true ]]; then
    CLIENT_ROOT="$package" CLIENT_CONFIG="$bootstrap" "$scripts/isolated-client" --offline \
      scripts/tre --non-interactive "$@" --format json
  else
    AHRI_TRE_PREFIX="$package" "$package/bin/ahri-tre" --config "$bootstrap" \
      --non-interactive "$@" --format json
  fi
}

check_local() {
  local platform target server='' version=''
  platform=$(uname -sm)
  case $platform in
    'Linux x86_64') target=x86_64-linux-unix ;;
    'Darwin arm64') target=aarch64-macos-unix ;;
    *) check_error 'unsupported workstation platform' ;;
  esac
  if [[ ${1:-} != client-only ]] && jq -e '.server' >/dev/null <<<"$result"; then
    ssh -V >/dev/null 2>&1 || check_error 'local SSH unavailable'
    server=ssh_available
  fi
  if jq -e '.client' >/dev/null <<<"$result"; then
    local bootstrap="$root/$selected/client.toml"
    [[ -f $bootstrap && -r $bootstrap && ! -L $bootstrap ]] || check_error "missing bootstrap"
    local digest expected
    local hash=(sha256sum)
    if [[ $platform == 'Darwin arm64' ]]; then hash=(shasum -a 256); fi
    expected=$(jq -r .client.bootstrap_sha256 <<<"$result")
    digest=$("${hash[@]}" 2>/dev/null <"$bootstrap") || check_error 'cannot compute bootstrap checksum'
    [[ ${digest%% *} == "$expected" ]] || check_error 'bootstrap checksum mismatch'
    # Only the canonical top-level, double-quoted ID from a native export.
    local id
    id=$(jq -r .deployment_id <<<"$result")
    awk -v expected="$id" '
      /^[[:space:]]*\[/ { table=1 }
      /^[[:space:]]*deployment_id[[:space:]]*=/ {
        if (table) exit 1
        sub(/^[[:space:]]*deployment_id[[:space:]]*=[[:space:]]*/, "")
        sub(/[[:space:]]+$/, "")
        if ($0 != "\"" expected "\"") exit 1
        count++
      }
      END { if (count != 1) exit 1 }
    ' 2>/dev/null <"$bootstrap" || check_error 'bootstrap Deployment ID missing or mismatched'
    local package exe
    package=$(jq -r .client.root <<<"$result")
    for exe in ahri-tre ahri-tred; do
      [[ -f $package/bin/$exe && -x $package/bin/$exe ]] || check_error 'Client executables missing'
    done
    if [[ ${workspace:-false} == true ]]; then
      # The native registration helper checks the exact physical installation,
      # host owner, systemd/tmpfs (Linux) and private credential directory.
      AHRI_TRE_PREFIX="$package" /bin/bash "$package/share/ahri-tre/client-credential-directory.sh" \
        check "$(id -un)" "$package" </dev/null >/dev/null 2>&1 || check_error 'Check registered host Client setup'
    fi
    local report
    version=$(jq -r .client.version <<<"$result")
    report=$(probe version </dev/null 2>/dev/null) || check_error 'cannot run Client version locally'
    jq -es --arg version "$version" --arg target "$target" '
      length == 1 and (.[0] | .ok == true and .data.program == "ahri-tre" and
        .data.version == $version and .data.target_platform == $target)
    ' >/dev/null 2>&1 <<<"$report" || check_error 'Client version or platform mismatch'
    report=$(probe doctor --strict </dev/null 2>/dev/null) || check_error 'Client diagnostics failed'
    jq -es 'length == 1 and (.[0] | .ok == true and .data.strict_mode == true and
      .data.runtime_context == "local_only" and .data.overall_status == "ok")
    ' >/dev/null 2>&1 <<<"$report" || check_error 'Client diagnostics failed'
  fi
  jq -n --arg name "$selected" --arg platform "$platform" --arg server "$server" --arg version "$version" '
    {ok:true,data:{name:$name,platform:$platform,
      client:(if $version == "" then null else {version:$version,bootstrap:"verified",doctor:"passed"} end),
      server:(if $server == "" then null else $server end)}}'
}
