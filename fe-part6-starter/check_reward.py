"""Check your reward before you submit. It does not simulate anything: it replays the steps of the example
logs (logs/home*_steps.json) through your reward.

    python3 check_reward.py            # checks + a table of rewards per step for each example home
    python3 check_reward.py --quiet    # checks only

It checks that submission.py imports, that reward() returns finite numbers, that it gives the same number
when called twice on the same step (it must not keep state between calls), how long one call takes, and
that CITATIONS.md is filled in.
"""
from __future__ import annotations

import glob
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from fep6 import preflight                     # noqa: E402
from fep6.interface import given_reward        # noqa: E402

CALLS_PER_HOME = 200_000     # roughly how often the robot's software calls reward() in one home
BUDGET_S = 30 * 60           # the time limit for grading the whole submission (11 homes)


def describe(a: dict) -> str:
    t = a["type"]
    if t == "move":
        return f"move {a['object']} {a['from']} -> {a['to']}"
    if t in ("transfer", "load_run"):
        return f"{t} {len(a['objects'])} from {a['from']} -> {a['to']}"
    if t == "run":
        return f"run {a['machine']}"
    if t == "wait":
        return f"wait {a['minutes']}"
    return "end of day"


def main() -> int:
    quiet = "--quiet" in sys.argv
    problems = preflight.check_imports(os.path.join(HERE, "submission.py")) + \
        preflight.check_seeding(os.path.join(HERE, "submission.py"))
    if problems:
        print("\n".join(problems))
        return 1
    try:
        from submission import HouseReward
    except Exception as exc:                    # noqa: BLE001
        print(f"submission.py failed to import or has no HouseReward: {exc!r}")
        return 1

    per_call = []
    ok = True
    for path in sorted(glob.glob(os.path.join(HERE, "logs", "home*_steps.json"))):
        k = os.path.basename(path).split("_")[0]
        home = json.load(open(os.path.join(HERE, "homes", f"{k}.json")))
        steps = json.load(open(path))
        obj = HouseReward(home=home, seed=0)
        yours = []
        for s in steps:
            r = obj.reward(s)
            try:
                r = float(r)
            except (TypeError, ValueError):
                print(f"{k}: reward() returned {type(r).__name__}, not a number, at minute {s['time']}")
                return 1
            if not math.isfinite(r):
                print(f"{k}: reward() returned {r} at minute {s['time']}")
                return 1
            yours.append(r)
        again = [float(obj.reward(s)) for s in reversed(steps)][::-1]
        if any(abs(a - b) > 1e-9 for a, b in zip(yours, again)):
            print(f"{k}: reward() gave a different number the second time on the same step. It must depend "
                  f"only on the step: the robot calls it on many imagined steps in no particular order.")
            ok = False
        n, t0 = 0, time.perf_counter()
        while time.perf_counter() - t0 < 0.5:
            for s in steps:
                obj.reward(s)
            n += len(steps)
        per_call.append((time.perf_counter() - t0) / n)
        if not quiet:
            print(f"\n{k}: {home['name']}")
            print(f"  {'time':>5}  {'action':48s} {'given':>6} {'yours':>7} {'total':>7}")
            tg = ty = 0.0
            for s, r in zip(steps, yours):
                g = given_reward(s, home)
                tg, ty = tg + g, ty + r
                print(f"  {s['time']:5d}  {describe(s['action'])[:48]:48s} {g:6.1f} {r:7.2f} {g + r:7.2f}")
            print(f"  {'':5}  {'day total':48s} {tg:6.1f} {ty:7.2f} {tg + ty:7.2f}")
    us = 1e6 * max(per_call)
    est = 11 * CALLS_PER_HOME * (us * 1e-6 + 15e-6) * 2.5     # + the grader's own work; Gradescope is slower
    print(f"\nreward() takes about {us:.0f} microseconds per call on this machine.")
    print(f"Rough estimate for one Gradescope run: {est / 60:.0f} minutes (limit {BUDGET_S // 60}).")
    if est > 0.6 * BUDGET_S:
        print("That is too close to the limit. Make reward() faster.")
        ok = False
    cit = preflight.check_citations(os.path.join(HERE, "CITATIONS.md"))
    if cit:
        print("\n".join(cit))
    print("\nReady to submit." if ok and not cit else "\nFix the problems above before you submit.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
