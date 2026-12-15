#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
release="${1:?Supply the staged release ID}"
[[ "$release" =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]*$ ]]
exec 9>releases/.lock
flock -x 9

apply_release() {
  local config="releases/$1.env" domain
  [[ -r "$config" ]] || return 1
  grep -Eq '^BACKEND_IMAGE=ghcr\.io/[^[:space:]@]+@sha256:[0-9a-f]{64}$' "$config" || return 1
  grep -Eq '^FRONTEND_IMAGE=ghcr\.io/[^[:space:]@]+@sha256:[0-9a-f]{64}$' "$config" || return 1
  grep -Eq '^HOUSEPREDICT_MODEL_SHA256=[0-9a-f]{64}$' "$config" || return 1
  domain="$(sed -n 's/^HOUSEPREDICT_DOMAIN=//p' "$config")"
  [[ "$domain" =~ ^[a-zA-Z0-9][a-zA-Z0-9.-]*$ ]] || return 1
  local compose=(docker compose --env-file "$config" -f compose.yaml)
  "${compose[@]}" pull || return 1
  "${compose[@]}" up -d --wait --wait-timeout 150 || return 1
  "${compose[@]}" exec -T backend python -c \
    'from urllib.request import urlopen; urlopen("http://127.0.0.1:8000/ready", timeout=5)' || return 1
  curl --proto '=https' --fail --silent --show-error --max-time 10 --retry 8 --retry-connrefused \
    "https://$domain/_stcore/health" >/dev/null
}

previous=""
if [[ -r releases/current ]]; then
  read -r previous < releases/current
  [[ "$previous" =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]*$ ]]
fi
if apply_release "$release"; then
  printf '%s\n' "$release" > releases/current.next
  mv -- releases/current.next releases/current
  echo "Release $release passed readiness and HTTPS checks"
  exit 0
fi

echo "Release $release failed its deployment check" >&2
if [[ -n "$previous" && "$previous" != "$release" ]]; then
  if apply_release "$previous"; then
    echo "Restored release $previous" >&2
  else
    echo "Rollback to $previous failed" >&2
  fi
fi
exit 1
