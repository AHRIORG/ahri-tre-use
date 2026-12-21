# Sourced by tre-use. Interactive SSH must inherit the operator's terminal.
server_status() {
  if ! jq -e '.server' >/dev/null <<<"$result"; then
    result='{"ok":false,"error":"Server administration not configured"}'
    return
  fi
  if ! jq -e '.server.layout == "durable-single-host"' >/dev/null <<<"$result"; then
    result='{"ok":false,"error":"unsupported Server layout"}'
    return
  fi

  local destination prefix deployment release
  IFS=$'\t' read -r destination prefix deployment release < <(
    jq -r '[.server.ssh_destination, .server.prefix, .deployment_id, .server.version] | @tsv' <<<"$result"
  )
  local args=("$destination" "$prefix" "$deployment")
  local adapter="$scripts/server-status.sh"
  # Use the inventory's SSH alias, not a routing override for another site.
  unset TRE_SSH_HOSTNAME
  if [[ $mode == check ]]; then
    if [[ $format == text ]]; then exec "$adapter" --check-ssh "${args[@]}"; fi
    if "$adapter" --check-ssh "${args[@]}" >/dev/null 2>&1; then
      result=$(jq -n --arg name "$selected" '{ok:true,data:{name:$name,ssh:"verified",console:null}}')
    else
      result='{"ok":false,"error":"SSH preflight failed"}'
    fi
    return
  fi
  args=(--expect-release "$release" "${args[@]}")
  if [[ $format == text ]]; then
    if [[ $mode == batch ]]; then exec "$adapter" --batch "${args[@]}"; fi
    exec "$adapter" "${args[@]}"
  fi
  # JSON is non-interactive. Reject banners, extra documents and unverified
  # reports instead of mixing transport output into the public result.
  local report
  if report=$("$adapter" --json "${args[@]}" </dev/null 2>/dev/null) &&
     result=$(jq -es --arg name "$selected" --arg release "$release" '
       select(length == 1) | .[0] |
       select(.release == $release and .role == "application" and .observation == "installed-owner" and
         (.active_job | type == "boolean") and
         (.acceptance_history == "collected" or .acceptance_history == "not_confirmed")) |
       {ok:true,data:{name:$name,ssh:"verified",console:{release,role,observation,active_job,acceptance_history}}}
     ' 2>/dev/null <<<"$report"); then
    return
  fi
  result='{"ok":false,"error":"Server console status failed; check SSH, sudo, identity and expected release"}'
}
