#!/usr/bin/env python3
"""Reproduce the B7 audit numbers from b7_resume_7eplnuw5_evidence (read-only).
Usage: python3 b7_audit.py /path/to/unzipped/b7_resume_7eplnuw5_evidence
"""
import collections, glob, json, os, statistics as st, sys

import numpy as np

root = sys.argv[1] if len(sys.argv) > 1 else "b7_resume_7eplnuw5_evidence"
EXPECTED = {
    "read_file": {"filepath", "start_line", "end_line"},
    "edit_file": {"filepath", "old_string", "new_string", "allow_multiple"},
    "write_file": {"filepath", "content"},
    "run_command": {"command"}, "get_status": set(), "submit_patch": set(),
}


def events(run):
    for line in open(os.path.join(run, "raw_events.jsonl")):
        if line.strip():
            yield json.loads(line)


runs = sorted(glob.glob(os.path.join(root, "comparison", "*/")))
calls, tool_counter = [], collections.Counter()
turn_x, turn_y, per_run = [], [], {}
for run in runs:
    name = os.path.basename(run.rstrip("/"))
    res = json.load(open(os.path.join(run, "result.json")))
    prev, tool_s, first_edit, n_status = 0.0, 0.0, None, 0
    turns = []
    for r in events(run):
        if r.get("kind") == "exec_end" and r.get("phase") == "agent":
            tool_s += r.get("duration_seconds", 0)
        if r.get("kind") != "adk_event":
            continue
        e, t = r["event"], r["elapsed_s"]
        um = e.get("usage_metadata") or {}
        if um.get("candidates_token_count") is not None and e.get("author"):
            turn_x.append((um["candidates_token_count"], um["prompt_token_count"]))
            turn_y.append(t - prev)
            turns.append((t - prev, um["candidates_token_count"]))
        for p in (e.get("content") or {}).get("parts") or []:
            fc = p.get("function_call")
            if fc:
                a, n = fc["args"], fc["name"]
                tool_counter[n] += 1
                n_status += n == "get_status"
                if n == "edit_file" and first_edit is None:
                    first_edit = t
                bad = (n in EXPECTED and not set(a) <= EXPECTED[n]) or (
                    isinstance(a.get("filepath"), str) and "`" in a["filepath"])
                calls.append((name, n, len(a), bad, um.get("prompt_token_count")))
        prev = t
    per_run[name] = dict(res=res, tool_s=tool_s, first_edit=first_edit, turns=turns, n_status=n_status)

print("== outcomes (all runs hit the agent time limit?)")
for n, d in per_run.items():
    r = d["res"]
    print(f"{n:28s} resolved={r['resolved']!s:5s} patch_chars={r['patch_chars']:5d} "
          f"agent_s={r['agent_outcome']['agent_elapsed_seconds']:.1f} submit={r['agent_outcome']['explicit_submit']!s:5s} "
          f"tool_exec_s={d['tool_s']:.1f} first_edit_s={d['first_edit'] and round(d['first_edit'],1)} get_status={d['n_status']}")

X, Y = np.array(turn_x, float), np.array(turn_y)
A = np.c_[np.ones(len(X)), X[:, 0], X[:, 1]]
coef = np.linalg.lstsq(A, Y, rcond=None)[0]
r2 = 1 - ((Y - A @ coef) ** 2).sum() / ((Y - Y.mean()) ** 2).sum()
print(f"\n== latency model: n={len(Y)} turns; latency = {coef[0]:.2f} + {coef[1]:.4f}*completion_tokens + {coef[2]:.6f}*prompt_tokens; R2={r2:.3f}")
print(f"   total model time {Y.sum():.0f}s; turns >20s: {(Y>20).sum()} = {Y[Y>20].sum():.0f}s; turns >1000 tok: {(X[:,0]>1000).sum()} = {Y[X[:,0]>1000].sum():.0f}s")

print("\n== per-run share of model time in long turns (>800 completion tokens) and cap-at-1100 upper-bound saving")
sav = []
for n, d in per_run.items():
    lt = sum(l for l, t in d["turns"] if t > 800)
    tt = sum(l for l, t in d["turns"])
    s = sum(max(0, t - 1100) * coef[1] for l, t in d["turns"])
    sav.append(s)
    print(f"{n:28s} turns={len(d['turns']):3d} long_share={100*lt/tt:4.0f}%  cap_saving<= {s:5.0f}s")
print(f"   median saving {st.median(sav):.0f}s, mean {st.mean(sav):.0f}s")

print("\n== tool usage:", dict(tool_counter))
bad = [c for c in calls if c[3]]
multi_intended = [c for c in calls if c[2] >= 2] + [c for c in bad if c[2] < 2]
print(f"\n== corrupted-structure calls: {len(bad)} of {len(calls)}; runs affected: {sorted(set(c[0] for c in bad))}")
print(f"   intended multi-argument calls: {len(multi_intended)}, corrupted {len(bad)} ({100*len(bad)/len(multi_intended):.0f}%)")
single = [c for c in calls if c[2] < 2 and not c[3]]
print(f"   single-argument calls: {len(single)}, corrupted 0")
print("   prompt tokens at corrupted calls:", sorted(c[4] for c in bad))
