#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="${SACOCAST_PYTHON:-python3}"
LOCAL_PORT="${SACOCAST_LOCAL_PORT:-18765}"
SERVER_PID=""
SERVER_LOG=""

validate_local_port() {
  if [[ ! "$1" =~ ^[0-9]+$ ]] || ((10#$1 < 1 || 10#$1 > 65535)); then
    echo "validate-local: invalid loopback port: $1" >&2
    return 1
  fi
}

require_local_port_available() {
  local port="$1"
  validate_local_port "$port"
  if ! "$PYTHON_BIN" - "$port" <<'PY'
import socket
import sys

port = int(sys.argv[1])
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    sock.settimeout(0.2)
    raise SystemExit(0 if sock.connect_ex(("127.0.0.1", port)) != 0 else 1)
PY
  then
    echo "validate-local: loopback port $port is occupied; refusing to use an existing server" >&2
    return 1
  fi
}

cleanup_local_server() {
  if [[ -n "$SERVER_PID" ]] && kill -0 "$SERVER_PID" 2>/dev/null; then
    kill "$SERVER_PID" 2>/dev/null || true
    wait "$SERVER_PID" 2>/dev/null || true
  fi
  SERVER_PID=""
  if [[ -n "$SERVER_LOG" ]]; then
    rm -f -- "$SERVER_LOG"
    SERVER_LOG=""
  fi
}

start_local_server() {
  local port="${1:-$LOCAL_PORT}"
  local directory="${2:-dist}"
  validate_local_port "$port"
  [[ -d "$directory" ]] || {
    echo "validate-local: artifact directory is unavailable: $directory" >&2
    return 1
  }
  require_local_port_available "$port"
  SERVER_LOG="${TMPDIR:-/tmp}/sacocast-local-server.$$.$port.log"
  "$PYTHON_BIN" -m http.server "$port" --bind 127.0.0.1 --directory "$directory" >"$SERVER_LOG" 2>&1 &
  SERVER_PID=$!
}

wait_for_local_artifact() {
  local port="${1:-$LOCAL_PORT}"
  local expected_marker="${2:-<title>SacoCast |}"
  local attempts="${3:-30}"
  local url="http://127.0.0.1:$port/index.html"
  local body=""
  for ((attempt = 1; attempt <= attempts; attempt++)); do
    if ! kill -0 "$SERVER_PID" 2>/dev/null; then
      echo "validate-local: owned artifact server exited before serving $url" >&2
      [[ -s "$SERVER_LOG" ]] && sed -n '1,80p' "$SERVER_LOG" >&2
      return 1
    fi
    if body="$(curl --fail --silent --show-error --max-time 2 "$url" 2>/dev/null)"; then
      if grep -Fq "$expected_marker" <<<"$body"; then
        return 0
      fi
      echo "validate-local: wrong server response at $url; expected the assembled SacoCast artifact" >&2
      return 1
    fi
    sleep 1
  done
  echo "validate-local: assembled artifact unavailable at $url" >&2
  return 1
}

run_validation() {
  cd "$ROOT_DIR"
  if ! "$PYTHON_BIN" -c 'import playwright, PIL' >/dev/null 2>&1; then
    echo 'Browser checks require Playwright and Pillow. Install with: python3 -m pip install -r tests/requirements-browser.txt && python3 -m playwright install chromium' >&2
    return 2
  fi
  "$PYTHON_BIN" -m unittest discover -s tests -v
  node --test tests/*.mjs alerts/test/*.test.mjs
  for file in js/*.js js/*.mjs alerts/src/*.mjs; do node --check "$file"; done
  node --check push-sw.js
  "$PYTHON_BIN" scripts/build_validation_artifact.py dist
  "$PYTHON_BIN" scripts/verify_site_artifact.py dist
  trap cleanup_local_server EXIT
  start_local_server "$LOCAL_PORT" dist
  wait_for_local_artifact "$LOCAL_PORT"
  local base_url="http://127.0.0.1:$LOCAL_PORT/"
  export SACOCAST_SMOKE_URL="$base_url"
  export SACOCAST_MAP_BASE_URL="$base_url"
  export SACOCAST_EASTCAST_BASE_URL="${base_url}eastcast/"
  "$PYTHON_BIN" tests/map_fallback_smoke.py
  "$PYTHON_BIN" tests/map_smoke.py
  "$PYTHON_BIN" tests/tide_outlook_smoke.py
  "$PYTHON_BIN" tests/responsive_accessibility_smoke.py
  "$PYTHON_BIN" tests/weather_alerts_smoke.py
  "$PYTHON_BIN" tests/camp_ellis_forecast_smoke.py
  "$PYTHON_BIN" tests/coastal_intelligence_smoke.py
  "$PYTHON_BIN" tests/eastcast_smoke.py
  "$PYTHON_BIN" tests/push_ui_smoke.py
  "$PYTHON_BIN" tests/location_marine_smoke.py
  printf '%s\n' 'Local deterministic validation and Chromium desktop/mobile smoke tests passed.' 'This command does not deploy the Worker, apply D1 migrations, modify Cloudflare, or publish GitHub Pages.'
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  run_validation
fi
