#!/usr/bin/env python3
"""Small auto-checkable quality battery for flight-log entries.

10 tasks x 2 reps, greedy, temp 0. Writes JSONL with prompt, answer, reasoning,
usage, timings, pass, task, rep, wall_s.
"""
from __future__ import annotations
import argparse, json, time, urllib.request, hashlib, sys, os

def chat(base, model, messages, max_tokens=256, temperature=0):
    body = json.dumps({
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "seed": 1,
    }).encode()
    req = urllib.request.Request(base.rstrip('/') + '/v1/chat/completions', data=body,
                                 headers={'Content-Type': 'application/json'})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=600) as r:
        raw = r.read()
    wall = time.time() - t0
    d = json.loads(raw)
    msg = d.get('choices', [{}])[0].get('message', {})
    content = msg.get('content', '') or ''
    reasoning = msg.get('reasoning_content', '') or ''
    return {
        'answer': content,
        'reasoning': reasoning,
        'usage': d.get('usage', {}),
        'timings': d.get('timings', {}),
        'finish_reason': d.get('choices', [{}])[0].get('finish_reason'),
        'wall_s': round(wall, 3),
        'raw': d,
    }

def norm(s):
    return ' '.join((s or '').strip().split())

def check_exact(expected):
    return lambda ans: norm(ans) == norm(expected)

def check_json_obj(expected):
    def f(ans):
        try:
            obj = json.loads(ans.strip())
        except Exception:
            # try to extract first {...}
            import re
            m = re.search(r'\{.*\}', ans, re.S)
            if not m: return False
            try: obj = json.loads(m.group(0))
            except Exception: return False
        return obj == expected
    return f

def check_json_array(expected):
    def f(ans):
        try:
            obj = json.loads(ans.strip())
        except Exception:
            import re
            m = re.search(r'\[.*\]', ans, re.S)
            if not m: return False
            try: obj = json.loads(m.group(0))
            except Exception: return False
        return obj == expected
    return f

def check_one_of(options):
    opts = [norm(o) for o in options]
    return lambda ans: norm(ans) in opts

TASKS = [
    {
        'id': 1, 'name': 'json_strict',
        'messages': [{'role': 'user', 'content': 'Return only a JSON object with keys "ok" set to true and "count" set to the integer 3. No other keys, no markdown, no explanation.'}],
        'check': check_json_obj({"ok": True, "count": 3}),
    },
    {
        'id': 2, 'name': 'json_array_sort',
        'messages': [{'role': 'user', 'content': 'Sort these numbers ascending and return only a JSON array: [9, -4, 2, 1]. No markdown, no explanation.'}],
        'check': check_json_array([-4, 1, 2, 9]),
    },
    {
        'id': 3, 'name': 'json_nested',
        'messages': [{'role': 'user', 'content': 'Return only this JSON object, no markdown: {"name":"v100","vram_gb":16,"ok":true}'}],
        'check': check_json_obj({"name": "v100", "vram_gb": 16, "ok": True}),
    },
    {
        'id': 4, 'name': 'arithmetic',
        'messages': [{'role': 'user', 'content': 'Compute 17*3 + 15. Return only the number.'}],
        'check': check_one_of(['66']),
    },
    {
        'id': 5, 'name': 'code_string',
        'messages': [{'role': 'user', 'content': 'Return only this Python expression, no markdown, no explanation: sum(range(100))'}],
        'check': check_exact('sum(range(100))'),
    },
    {
        'id': 6, 'name': 'retrieval_short',
        'messages': [{'role': 'user', 'content': 'Remember this code word: ORBIT-731. What is the code word? Return only the code word.'}],
        'check': check_one_of(['ORBIT-731']),
    },
    {
        'id': 7, 'name': 'retrieval_noise',
        'messages': [{'role': 'user', 'content': (
            'Read the text and answer with only the code word.\n\n'
            'Log entry: system started normally. Cache warmed. Operator note: keep monitoring.\n'
            'The secret code word for this test is DELTA-906.\n'
            'Additional notes: temperature stable, no ECC errors, PCIe link x16.\n'
            'Question: What is the secret code word? Return only the code word.'
        )}],
        'check': check_one_of(['DELTA-906']),
    },
    {
        'id': 8, 'name': 'multiturn_count',
        'messages': [
            {'role': 'user', 'content': 'I will say some colors. red, blue, red, green, red.'},
            {'role': 'assistant', 'content': 'Got it.'},
            {'role': 'user', 'content': 'How many times did I say "red"? Return only the number.'},
        ],
        'check': check_one_of(['3']),
    },
    {
        'id': 9, 'name': 'filtering',
        'messages': [{'role': 'user', 'content': 'From this list [3, -1, -2, 0, 5, -7], return only a JSON array of numbers greater than 0. No markdown, no explanation.'}],
        'check': check_json_array([3, 5]),
    },
    {
        'id': 10, 'name': 'instruction_one_word',
        'messages': [{'role': 'user', 'content': 'Answer with exactly one word, lowercase: what is the opposite of "up"?'}],
        'check': check_one_of(['down']),
    },
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='http://127.0.0.1:8099')
    ap.add_argument('--model', default=None)
    ap.add_argument('--reps', type=int, default=2)
    ap.add_argument('--max-tokens', type=int, default=256)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    if args.model is None:
        with urllib.request.urlopen(args.base.rstrip('/') + '/v1/models', timeout=30) as r:
            models = json.loads(r.read())
        args.model = models['data'][0]['id']
        print('model:', args.model)

    os.makedirs(os.path.dirname(args.out) or '.', exist_ok=True)
    rows = []
    for task in TASKS:
        for rep in range(1, args.reps + 1):
            r = chat(args.base, args.model, task['messages'], max_tokens=args.max_tokens)
            ans = r['answer']
            ok = bool(task['check'](ans))
            row = {
                'task': task['id'], 'name': task['name'], 'rep': rep,
                'pass': ok, 'answer': ans, 'reasoning': r['reasoning'],
                'finish_reason': r['finish_reason'],
                'usage': r['usage'], 'timings': r['timings'],
                'wall_s': r['wall_s'],
                'ans_sha': hashlib.sha256(ans.encode()).hexdigest()[:16],
                'prompt': task['messages'],
            }
            rows.append(row)
            print(f"t{task['id']}r{rep} {task['name']} pass={ok} ans={ans!r:.60}")
            sys.stdout.flush()
    with open(args.out, 'w', encoding='utf-8') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')
    passed = sum(1 for r in rows if r['pass'])
    print(f"TOTAL {passed}/{len(rows)}")
    return 0 if passed == len(rows) else 1

if __name__ == '__main__':
    raise SystemExit(main())
