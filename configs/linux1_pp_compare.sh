#!/bin/bash
# Is the pp4096 drop caused by spec 3, or by something else? Same pack, same flags, repeats of 2.
cd /home/linux1/lapilli || exit 1
PACK=/home/linux1/basalt-qwen4-v100/models/Qwen4-35B-A3B-UD-IQ4_XS-MTP.basalt
C="--gpu 0 --mmap-experts --vram-reserve-mib 700 --ram-reserve-mib 4096 --max-context 32768 --kv int8"
for SP in 0 2 3; do
  echo "== spec $SP"
  ./bin/basalt-bench --model "$PACK" -r 2 -p 4096 -- $C --spec "$SP" 2>&1 | grep -E 'pp4096|run [0-9]'
done
