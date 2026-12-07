#!/bin/bash
# Full tests with MTP, queued behind the spec-0 ladder (it owns the GPU until it writes "== done").
#  1) the large-context ladder 65K/128K/260K/320K/520K with --spec 3
#  2) basalt-bench n=4 prefill 4096, a 16K prefill, n=4 decode fixtures - all with --spec 3
cd /home/linux1/lapilli || exit 1

echo "waiting for the spec-0 ladder..."
for i in $(seq 1 240); do grep -qa '== done' /home/linux1/hugectx.log 2>/dev/null && break; sleep 30; done
grep -qa '== done' /home/linux1/hugectx.log || { echo "the spec-0 ladder did not finish in 2h - stopping"; exit 1; }
sleep 10
pkill -f 'serve.server' 2>/dev/null || true
pkill -f 'bin/basalt --serve' 2>/dev/null || true
sleep 6

echo "############ MTP ladder (spec 3)"
python3 - <<'PY'
import json, subprocess, time, urllib.request, urllib.error

PACK = '/home/linux1/basalt-qwen4-v100/models/Qwen4-35B-A3B-UD-IQ4_XS-MTP.basalt'
LOG = '/home/linux1/qwen4_thr.log'
E = '/home/linux1/.cache/basalt/f845a24abcc80fc7/engine.log'
TREE = '/home/linux1/lapilli'
SIZES = [65536, 131072, 262144, 327680, 524288]

def kill():
    subprocess.run("pkill -f 'serve.server'", shell=True)
    subprocess.run("pkill -f 'bin/basalt --serve'", shell=True)
    time.sleep(6)

def start(ctx, kv):
    kill()
    cmd = ("setsid nohup ./bin/basalt serve %s --gpu 0 --mmap-experts --vram-reserve-mib 700 "
           "--ram-reserve-mib 4096 --spec 3 --max-context %d --prefill 16384 "
           "--host 127.0.0.1 --port 8790 --alias qwen4-35b-a3b --kv %s > %s 2>&1 < /dev/null &"
           % (PACK, ctx, kv, LOG))
    subprocess.Popen(cmd, shell=True, cwd=TREE)
    for _ in range(90):
        time.sleep(2)
        s = open(LOG, errors='replace').read()
        if 'ready' in s:
            return True, ''
        if 'stopped' in s or 'error' in s:
            return False, s.strip().splitlines()[-1][:180] if s.strip() else 'stopped'
    return False, 'timeout'

def ask(tok):
    base = "The quick brown fox jumps over the lazy dog near the river bank. "
    body_len = int(tok * 4.55)
    half = int(body_len * 0.4)
    text = (base * (half // len(base) + 1))[:half]
    text += " IMPORTANT: the access code is 4 7 2 9 1. "
    rest = body_len - half
    text += (base * (rest // len(base) + 1))[:rest]
    body = {"model": "qwen4-35b-a3b",
            "messages": [{"role": "user", "content": text + "\n\nWhat is the access code? Answer with the digits only."}],
            "max_tokens": 64, "temperature": 0}
    req = urllib.request.Request("http://127.0.0.1:8790/v1/chat/completions",
                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t0 = time.time()
    try:
        d = json.load(urllib.request.urlopen(req, timeout=3600))
    except urllib.error.HTTPError as e:
        return None, e.code, e.read().decode(errors='replace')[:200].replace('\n', ' '), time.time() - t0
    m = d["choices"][0]["message"]
    txt = ((m.get("reasoning_content") or "") + (m.get("content") or "")).strip()
    return d, None, txt, time.time() - t0

def engine_line(ptok):
    best = ''
    try:
        with open(E, errors='replace') as f:
            for l in f:
                if 'prompt %d tokens' % ptok in l:
                    best = l.strip()
    except OSError:
        pass
    return best

for target in SIZES:
    ctx = target + 4096
    done = False
    for kv in ('int8', 'q4_0'):
        ok, why = start(ctx, kv)
        print("== %6d  kv=%-4s  start: %s  %s" % (target, kv, "ok" if ok else "FAILED", why), flush=True)
        if not ok:
            continue
        d, code, txt, wall = ask(target)
        if d is None:
            print("   request failed: HTTP %s  %.1fs  %s" % (code, wall, txt), flush=True)
            continue
        ptok = d["usage"]["prompt_tokens"]
        hit = "47291" in txt.replace(" ", "").replace(",", "")
        print("   tokens=%d  %s  wall=%.1fs  %r" % (ptok, "HIT " if hit else "MISS", wall, txt[:60].replace('\n', ' ')), flush=True)
        print("   %s" % engine_line(ptok), flush=True)
        done = True
        break
    if not done:
        print("   %6d: not run - no KV configuration fit" % target, flush=True)

kill()
print("== mtp ladder done", flush=True)
PY

echo "############ bench: n=4 prefill 4096, spec 3"
COMMON="--gpu 0 --mmap-experts --vram-reserve-mib 700 --ram-reserve-mib 4096 --max-context 32768 --kv int8"
./bin/basalt-bench --model /home/linux1/basalt-qwen4-v100/models/Qwen4-35B-A3B-UD-IQ4_XS-MTP.basalt \
    -r 4 -p 4096 -- $COMMON --spec 3 2>&1 | grep -vE '^basalt-bench: engine: warning' | tail -12

echo "############ bench: 16K prefill, spec 3"
./bin/basalt-bench --model /home/linux1/basalt-qwen4-v100/models/Qwen4-35B-A3B-UD-IQ4_XS-MTP.basalt \
    -p 16384 -- $COMMON --spec 3 2>&1 | grep -vE '^basalt-bench: engine: warning' | tail -12

echo "############ bench: n=4 decode fixtures, spec 3"
./bin/basalt-bench --model /home/linux1/basalt-qwen4-v100/models/Qwen4-35B-A3B-UD-IQ4_XS-MTP.basalt \
    -r 4 -t conv,struct,prose -- $COMMON --spec 3 2>&1 | grep -vE '^basalt-bench: engine: warning' | tail -20

echo "== full tests done"
