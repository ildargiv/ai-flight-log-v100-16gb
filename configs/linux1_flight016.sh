#!/bin/bash
# Raw capture for entry 016: spec 4 and 5, n=4, into files; then the spec-5 server back.
cd /home/linux1/lapilli || exit 1
PACK=/home/linux1/basalt-qwen4-v100/models/Qwen4-35B-A3B-UD-IQ4_XS-MTP.basalt
C="--gpu 0 --mmap-experts --vram-reserve-mib 700 --ram-reserve-mib 4096 --max-context 32768 --kv int8"
OUT=/home/linux1/flight016
mkdir -p "$OUT"
pkill -f 'serve.server' 2>/dev/null || true
pkill -f 'bin/basalt --serve' 2>/dev/null || true
sleep 6
for SP in 4 5; do
  ./bin/basalt-bench --model "$PACK" -r 4 -t conv,struct,prose -- $C --spec "$SP" > "$OUT/spec$SP.txt" 2>&1
  echo "== spec $SP"; grep -E '^\| tg' "$OUT/spec$SP.txt"
done
grep -a 'prompt 64278 tokens' /home/linux1/.cache/basalt/e6166749a0355a61/engine.log > "$OUT/mtp65k.txt" 2>/dev/null || true

LOG=/home/linux1/qwen4_thr.log
: > "$LOG"
setsid nohup ./bin/basalt serve "$PACK" --gpu 0 --mmap-experts --vram-reserve-mib 700 \
  --ram-reserve-mib 4096 --spec 5 --max-context 327680 --prefill 16384 \
  --host 0.0.0.0 --port 8790 --alias qwen4-35b-a3b --kv int8 --vision dynamic > "$LOG" 2>&1 < /dev/null &
for i in $(seq 1 90); do sleep 2; grep -qa 'ready\|stopped' "$LOG" && break; done
grep -qa 'ready' "$LOG" && echo "spec-5 server back" || echo "SERVER DID NOT START"
