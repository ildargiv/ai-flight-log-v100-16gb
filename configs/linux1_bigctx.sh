#!/bin/bash
# Large-context ladder for Qwen4 on the fixed engine: 8K -> 32K, needle in the middle, prefill/decode timed
# from the engine log. Runs the same ladder with --prefill 16384 (chunked) and --prefill 4096.
PACK=/home/linux1/basalt-qwen4-v100/models/Qwen4-35B-A3B-UD-IQ4_XS-MTP.basalt
LOG=/home/linux1/qwen4_thr.log
E=/home/linux1/.cache/basalt/f845a24abcc80fc7/engine.log
cd /home/linux1/lapilli || exit 1

start() {   # $1 = prefill chunk
  pkill -f 'serve.server' 2>/dev/null || true
  pkill -f 'bin/basalt --serve' 2>/dev/null || true
  sleep 6
  : > "$LOG"
  setsid nohup ./bin/basalt serve "$PACK" --gpu 0 --mmap-experts --vram-reserve-mib 700 \
    --ram-reserve-mib 4096 --spec 0 --max-context 32768 --prefill "$1" \
    --host 127.0.0.1 --port 8790 --alias qwen4-35b-a3b --kv int8 > "$LOG" 2>&1 < /dev/null &
  for i in $(seq 1 60); do sleep 2; grep -qa 'ready\|stopped' "$LOG" && break; done
  sleep 2
  grep -qa 'ready' "$LOG" || { echo "NOT READY (prefill $1)"; tail -6 "$LOG"; return 1; }
}

ladder() {
python3 - "$1" "$E" <<'PY'
import json, sys, time, urllib.request, urllib.error
tag, E = sys.argv[1], sys.argv[2]
base = "The quick brown fox jumps over the lazy dog near the river bank. "
def ask(tok):
    body_len = int(tok * 4.55)
    half = int(body_len * 0.4)
    text = (base * (half // len(base) + 1))[:half]
    text += " IMPORTANT: the access code is 4 7 2 9 1. "
    rest = body_len - half
    text += (base * (rest // len(base) + 1))[:rest]
    body = {"model": "qwen4-35b-a3b",
            "messages": [{"role": "user", "content": text + "\n\nWhat is the access code? Answer with the digits only."}],
            "max_tokens": 16, "temperature": 0}
    req = urllib.request.Request("http://127.0.0.1:8790/v1/chat/completions",
                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t0 = time.time()
    try:
        d = json.load(urllib.request.urlopen(req, timeout=3600))
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="replace")[:220].replace("\n", " ")
        print("  %-6s target=%5d  HTTP %d  %.1fs  %s" % (tag, tok, e.code, time.time() - t0, msg), flush=True)
        return
    wall = time.time() - t0
    m = d["choices"][0]["message"]
    txt = ((m.get("reasoning_content") or "") + (m.get("content") or "")).strip().replace("\n", " ")
    hit = "47291" in txt.replace(" ", "").replace(",", "")
    eng = ""
    try:
        with open(E, errors="replace") as f:
            ls = [l.strip() for l in f if "prompt " in l and " tokens = " in l]
        eng = ls[-1] if ls else ""
    except OSError:
        pass
    print("  %-6s target=%5d  tokens=%5d  %s  wall=%5.1fs  %r" %
          (tag, tok, d["usage"]["prompt_tokens"], "HIT " if hit else "MISS", wall, txt[:40]), flush=True)
    print("         %s" % eng, flush=True)
for t in (8192, 12288, 16384, 24576, 32000):
    ask(t)
PY
}

echo "############ prefill chunk 16384"
start 16384 && ladder pf16k
echo "############ prefill chunk 4096"
start 4096 && ladder pf4k
pkill -f 'serve.server' 2>/dev/null || true
pkill -f 'bin/basalt --serve' 2>/dev/null || true
echo "== done"
