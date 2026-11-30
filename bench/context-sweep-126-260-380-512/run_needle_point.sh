#!/usr/bin/env bash
set -euo pipefail

# Run one needle_bench point against an ALREADY RUNNING Strata server.
# This script does NOT stop/start the engine (doing so may interrupt active clients
# on port 8080). Start/configure the server for the requested max context first.
#
# Usage:
#   ./run_needle_point.sh <126k|260k|380k|512k> [url] [timeout_seconds]
# Examples:
#   ./run_needle_point.sh 126k
#   ./run_needle_point.sh 380k http://127.0.0.1:8080 7200

LABEL="${1:-}"
URL="${2:-http://127.0.0.1:8080}"
TIMEOUT="${3:-3600}"

if [[ -z "$LABEL" ]]; then
  echo "usage: $0 <126k|260k|380k|512k> [url] [timeout_seconds]" >&2
  exit 2
fi

case "$LABEL" in
  126k) NEEDLE_CTX_MIN=126643; SERVER_CTX_EXPECT=131072 ;;
  260k) NEEDLE_CTX_MIN=261115; SERVER_CTX_EXPECT=262144 ;;
  380k) NEEDLE_CTX_MIN=381538; SERVER_CTX_EXPECT=393216 ;;
  512k) NEEDLE_CTX_MIN=514002; SERVER_CTX_EXPECT=524288 ;;
  *) echo "unknown label: $LABEL (expected 126k|260k|380k|512k)" >&2; exit 2 ;;
esac

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
BENCH="${BENCH:-$HOME/.local/share/strata/terminal/0.1.56/tools/needle_bench.py}"
TS="$(date -u +%Y-%m-%dT%H%M%SZ)"
OUT_JSON="$SCRIPT_DIR/results/needle-${LABEL}-${TS}.json"
OUT_LOG="$SCRIPT_DIR/logs/needle-${LABEL}-${TS}.log"
META="$SCRIPT_DIR/logs/needle-${LABEL}-${TS}.meta.txt"

mkdir -p "$SCRIPT_DIR/results" "$SCRIPT_DIR/logs"

echo "[meta] label=$LABEL url=$URL timeout=$TIMEOUT ts=$TS" | tee "$META"
echo "[meta] bench=$BENCH" | tee -a "$META"

if [[ ! -f "$BENCH" ]]; then
  echo "needle_bench.py not found: $BENCH" | tee -a "$META" >&2
  exit 1
fi

echo "[meta] models:" | tee -a "$META"
curl -fsS "$URL/v1/models" | tee -a "$META" || { echo "failed to query $URL/v1/models" >&2; exit 1; }
echo | tee -a "$META"

echo "[meta] metrics (engine):" | tee -a "$META"
curl -fsS "$URL/metrics" | python3 -c 'import json,sys; d=json.load(sys.stdin); e=d.get("engine") or {}; print(json.dumps({"max_context":e.get("max_context"),"model":e.get("model")}, ensure_ascii=False))' | tee -a "$META" || true

MAX_CTX=$(curl -fsS "$URL/metrics" | python3 -c 'import json,sys; d=json.load(sys.stdin); print((d.get("engine") or {}).get("max_context") or 0)')
if [[ "${MAX_CTX:-0}" -lt "$NEEDLE_CTX_MIN" ]]; then
  echo "ERROR: server max_context=$MAX_CTX is too small for $LABEL (need >= $NEEDLE_CTX_MIN for needle_bench target)." | tee -a "$META" >&2
  echo "       Start/restart server with --max-context $SERVER_CTX_EXPECT (or larger) for this point." | tee -a "$META" >&2
  exit 3
fi

echo "[meta] nvidia-smi:" | tee -a "$META"
nvidia-smi --query-gpu=name,memory.total,memory.used,memory.free,utilization.gpu --format=csv,noheader 2>&1 | tee -a "$META" || true

echo "[run] python3 $BENCH --url $URL --lengths $LABEL --depths 10,50,90 --timeout $TIMEOUT --out $OUT_JSON" | tee -a "$META"
python3 "$BENCH" --url "$URL" --lengths "$LABEL" --depths 10,50,90 --timeout "$TIMEOUT" --out "$OUT_JSON" 2>&1 | tee "$OUT_LOG"
RC=${PIPESTATUS[0]}

echo "[done] rc=$RC json=$OUT_JSON log=$OUT_LOG meta=$META" | tee -a "$META"
exit "$RC"
