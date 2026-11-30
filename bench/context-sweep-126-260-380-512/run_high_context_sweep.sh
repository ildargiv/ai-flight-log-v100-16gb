#!/usr/bin/env bash
# Restart Strata at 384k and 512k, run needle_bench, then restore 262144.
# Intended to run in the background because restarting :8080 can interrupt clients.
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
TS="$(date -u +%Y-%m-%dT%H%M%SZ)"
LOG="$SCRIPT_DIR/logs/high-context-sweep-${TS}.log"
MODEL_PATH="/home/linux1/models/strata/Qwen3.8-Flash-Next-GSQ-RCO-IQ3_S"
URL="http://127.0.0.1:8080"

mkdir -p "$SCRIPT_DIR/logs" "$SCRIPT_DIR/results"
exec > >(tee -a "$LOG") 2>&1

echo "=== high-context sweep start $(date -u +%FT%TZ) ==="
echo "log=$LOG"

wait_ready() {
  local want="$1"
  local i n
  for i in $(seq 1 180); do
    n=$(curl -fsS --max-time 3 "$URL/v1/models" 2>/dev/null | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["data"][0].get("meta",{}).get("n_ctx",0))' 2>/dev/null || true)
    if [[ "${n:-0}" -ge "$want" ]]; then
      echo "[ready] n_ctx=$n after $((i*5))s"
      return 0
    fi
    sleep 5
  done
  echo "[ERROR] server did not reach n_ctx >= $want within 900s"
  return 1
}

start_ctx() {
  local ctx="$1" label="$2"
  echo
  echo "=== start $label ctx=$ctx $(date -u +%FT%TZ) ==="
  # --restart stops the current model and starts this choice.
  strata launch \
    --model-path "$MODEL_PATH" \
    --model IQ3_S \
    --context "$ctx" \
    --vision cpu \
    --tune skip \
    --access lan \
    --no-api-key \
    --restart \
    --no-tui || return 1
  wait_ready "$ctx" || return 1
  echo "[args]"
  pgrep -af 'components/engine/.*/strata --serve' | tail -1 || true
  echo "[models]"
  curl -fsS --max-time 5 "$URL/v1/models" || true
  echo
}

run_point() {
  local label="$1" ctx="$2" timeout="${3:-7200}"
  start_ctx "$ctx" "$label" || { echo "[ERROR] start failed for $label"; return 1; }
  echo "=== needle $label $(date -u +%FT%TZ) ==="
  "$SCRIPT_DIR/run_needle_point.sh" "$label" "$URL" "$timeout"
  local rc=$?
  echo "[needle] label=$label rc=$rc"
  return "$rc"
}

run_point 380k 393216 7200
RC380=$?
run_point 512k 524288 7200
RC512=$?

echo
echo "=== restore 262144 $(date -u +%FT%TZ) ==="
strata launch \
  --model-path "$MODEL_PATH" \
  --model IQ3_S \
  --context 262144 \
  --vision cpu \
  --tune skip \
  --access lan \
  --no-api-key \
  --restart \
  --no-tui || echo "[ERROR] restore launch failed"
wait_ready 262144 || echo "[ERROR] restore readiness check failed"

echo "=== high-context sweep done $(date -u +%FT%TZ) rc380=$RC380 rc512=$RC512 ==="
exit 0
