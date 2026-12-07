#!/bin/bash
# Large-context ladder on the 16 GB V100: 65K / 128K / 260K / 320K / 520K with a needle at 40% depth.
# KV int8 first; if the server cannot start or the request OOMs, the same size is retried with --kv q4_0
# (half the KV). Every attempt is recorded with its exact outcome - a size that does not fit is data too.
cd /home/linux1/lapilli || exit 1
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
           "--ram-reserve-mib 4096 --spec 0 --max-context %d --prefill 16384 "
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
            s = open(LOG, errors='replace').read()
            errs = [l for l in s.splitlines() if 'error' in l.lower() or 'memory' in l.lower()]
            for l in errs[-3:]:
                print("   server:", l[:180], flush=True)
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
print("== done", flush=True)
PY
