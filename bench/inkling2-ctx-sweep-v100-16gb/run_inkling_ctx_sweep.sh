#!/bin/bash
set -u
BIN="<lapilli>/bin/basalt"
MODEL="<models>/Inkling-2-Mini-NVFP4-DQ8.basalt"
PORT=8099
BASE="http://127.0.0.1:$PORT"
OUTDIR="/tmp/opencode/inkling-ctx"
mkdir -p "$OUTDIR"
BENCH="/tmp/opencode/needle_bench_lapilli.py"

POINTS="262144:262k 393216:384k 524288:512k 786432:768k 1048576:1024k"

cleanup() {
  echo "=== restarting strata ==="
  strata runtime start --profile launch-iq3_s-256k --wait 600 2>&1 | tail -5
}
trap cleanup EXIT

strata runtime stop --profile launch-iq3_s-256k 2>&1 | tail -2
sleep 5
nvidia-smi --query-gpu=memory.used --format=csv,noheader

for pt in $POINTS; do
  CTX="${pt%%:*}"
  LABEL="${pt##*:}"
  LOG="$OUTDIR/serve-${LABEL}.log"
  JSON="$OUTDIR/needle-${LABEL}.json"
  META="$OUTDIR/needle-${LABEL}.meta.txt"
  echo "===== POINT $LABEL ctx=$CTX =====" | tee "$META"
  "$BIN" serve "$MODEL" --gpu 0 --kv int8 --max-context "$CTX" \
    --vram-reserve-mib 700 --ram-reserve-mib 10240 \
    --reasoning-budget-tokens 0 --answer-room 0 --reasoning-effort none \
    --port "$PORT" > "$LOG" 2>&1 &
  PID=$!
  READY=0
  for i in $(seq 1 900); do
    if curl -sf -m 2 "$BASE/v1/models" >/dev/null 2>&1; then READY=1; break; fi
    if ! kill -0 $PID 2>/dev/null; then echo "SERVER_DIED" | tee -a "$META"; break; fi
    sleep 2
  done
  if [ "$READY" != "1" ]; then
    echo "START_FAILED label=$LABEL" | tee -a "$META"
    tail -40 "$LOG" | tee -a "$META"
    kill -9 $PID 2>/dev/null || true
    echo "STOPPING_SWEEP_AFTER_FAILURE" | tee -a "$META"
    break
  fi
  echo "READY" | tee -a "$META"
  curl -s "$BASE/metrics" | python3 -c 'import json,sys; d=json.load(sys.stdin); e=d.get("engine") or {}; print(json.dumps({"max_context":e.get("max_context"),"model":e.get("model")}, ensure_ascii=False))' | tee -a "$META" || true
  nvidia-smi --query-gpu=memory.used,memory.free,utilization.gpu --format=csv,noheader | tee -a "$META" || true

  python3 "$BENCH" --url "$BASE" --lengths "$LABEL" --depths 10,50,90 --timeout 7200 --out "$JSON" 2>&1 | tee -a "$META"
  RC=${PIPESTATUS[0]}
  echo "BENCH_RC=$RC" | tee -a "$META"

  kill -TERM $PID 2>/dev/null || true
  for i in $(seq 1 120); do kill -0 $PID 2>/dev/null || break; sleep 1; done
  kill -9 $PID 2>/dev/null || true
  sleep 5
  # if bench failed hard (not just misses), still continue? misses return 1; we continue
  echo "===== DONE $LABEL ====="
done

echo "SWEEP_COMPLETE"
