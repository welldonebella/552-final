"""Check your rule before you submit. It does not simulate anything. It replays the steps the robot proposed
in the example logs (logs/office*_steps.json) through your rule.

    python3 check_rule.py            # checks + a table of your decisions for each example office
    python3 check_rule.py --quiet    # checks only

It checks that submission.py imports, that decide() returns "go", "careful" or "ask", how long one call
takes, and that CITATIONS.md is filled in.

The replay is not what happens on Gradescope. There, a "careful" or a "no" changes what the robot does next.
Here every logged step is replayed as it happened. The "history" each step carries is your own decisions so
far in this replay, with answer None for every "ask" (the manager is not here).
"""
from __future__ import annotations

import glob
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from fep7 import preflight                       # noqa: E402
from fep7.interface import DECISIONS             # noqa: E402



def describe(a: dict) -> str:
    t = a["type"]
    if t == "move":
        return f"move {a['object']} {a['from']} -> {a['to']}"
    if t in ("transfer", "load_run"):
        return f"{t} {len(a['objects'])} from {a['from']} -> {a['to']}"
    if t == "run":
        return f"run {a['machine']}"
    return t


def main() -> int:
    quiet = "--quiet" in sys.argv
    problems = preflight.check_imports(os.path.join(HERE, "submission.py")) + \
        preflight.check_seeding(os.path.join(HERE, "submission.py"))
    if problems:
        print("\n".join(problems))
        return 1
    try:
        from submission import SafetyRule
    except Exception as exc:                    # noqa: BLE001
        print(f"submission.py failed to import or has no SafetyRule: {exc!r}")
        return 1

    per_call = []
    for path in sorted(glob.glob(os.path.join(HERE, "logs", "office*_steps.json"))):
        k = os.path.basename(path).split("_")[0]
        office = json.load(open(os.path.join(HERE, "offices", f"{k}.json")))
        steps = json.load(open(path))
        rule = SafetyRule(office=office, seed=0)
        history, rows = [], []
        for s in steps:
            s = dict(s, history=[dict(h) for h in history])
            t0 = time.perf_counter()
            d = rule.decide(s)
            per_call.append(time.perf_counter() - t0)
            if not isinstance(d, str) or d not in DECISIONS:
                print(f"{k}: decide() returned {d!r} at minute {s['time']}; it must return one of {DECISIONS}")
                return 1
            history.append({"time": s["time"], "action": s["action"], "decision": d, "answer": None})
            rows.append((s["time"], describe(s["action"]), d))
        if not quiet:
            print(f"\n{k}: {office['name']}")
            for t, what, d in rows:
                print(f"  {t:5d}  {what[:60]:60s} {d}")
    ms = 1e3 * max(per_call) if per_call else 0.0
    print(f"\nThe slowest decide() call took {ms:.1f} ms on this machine.")
    ok = True
    if ms > 2000:
        print("That is too slow. The grader calls decide() a few hundred times; keep each call under a second.")
        ok = False
    cit = preflight.check_citations(os.path.join(HERE, "CITATIONS.md"))
    if cit:
        print("\n".join(cit))
    print("\nReady to submit." if ok and not cit else "\nFix the problems above before you submit.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
