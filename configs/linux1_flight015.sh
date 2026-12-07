#!/bin/bash
# Entry-015 measurements on the fixed engine (n=4 for every decode conclusion, per the flight log's rule 5).
cd /home/linux1/lapilli || exit 1
PACK=/home/linux1/basalt-qwen4-v100/models/Qwen4-35B-A3B-UD-IQ4_XS-MTP.basalt
BENCH=./bin/basalt-bench
OUT=/home/linux1/flight015
mkdir -p "$OUT"
pkill -f 'serve.server' 2>/dev/null || true
pkill -f 'bin/basalt --serve' 2>/dev/null || true
sleep 5
COMMON="--gpu 0 --mmap-experts --vram-reserve-mib 700 --ram-reserve-mib 4096 --max-context 32768 --kv int8"

echo "== prefill 4096, n=4, spec 3" | tee "$OUT/prefill4k.txt"
"$BENCH" --model "$PACK" -r 4 -p 4096 -- $COMMON --spec 3 2>&1 | grep -vE '^basalt-bench: engine: warning' | tee -a "$OUT/prefill4k.txt" | tail -12

echo "== decode fixtures, n=4, spec 3" | tee "$OUT/decode_spec3.txt"
"$BENCH" --model "$PACK" -r 4 -t conv,struct,prose -- $COMMON --spec 3 2>&1 | grep -vE '^basalt-bench: engine: warning' | tee -a "$OUT/decode_spec3.txt" | tail -16

echo "== decode fixtures, n=4, spec 0" | tee "$OUT/decode_spec0.txt"
"$BENCH" --model "$PACK" -r 4 -t conv,struct,prose -- $COMMON --spec 0 2>&1 | grep -vE '^basalt-bench: engine: warning' | tee -a "$OUT/decode_spec0.txt" | tail -16

echo "== bench json files"
find /home/linux1/lapilli/runs -name '*.json' -newermt '-30 minutes' 2>/dev/null | head -5 | while read -r j; do cp "$j" "$OUT/$(basename "$j")"; echo "copied $j"; done
ls -la "$OUT"
