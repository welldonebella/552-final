"""Check your Part 2 agent before you submit. Unlimited; run it often.

    python3 run_local.py              # the grader's sizes on the practice dish: 960 practice runs, 192 scored
    python3 run_local.py --quick      # 64 practice runs, 32 scored: a fast check
    python3 run_local.py --seed 5     # different dishes

1. Preflight: the things that differ between your machine and the grader.
2. Interface: one practice batch and one scored batch.
3. Performance: your agent on the practice dish, beside keeping the light off on the same dishes.

The practice dish is not a graded dish, and graded dishes differ from it, so
this prints no bands: it tells you whether your agent runs, how it does on the practice dish, and how
long a full grading run takes.
"""

import argparse
import sys
import time

sys.path.insert(0, ".")

import numpy as np  # noqa: E402

from fep2.preflight import preflight  # noqa: E402
from fep2.validation import (GRADING, LOCAL_SEED0, LocalSide, check_interface, facts_of,  # noqa: E402
                             performance, run_part)

parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
parser.add_argument("--quick", action="store_true", help="64 practice runs and 32 scored runs")
parser.add_argument("--seed", type=int, default=LOCAL_SEED0, help=f"seed base (default {LOCAL_SEED0})")
args = parser.parse_args()
batch = GRADING["batch"]
practice, scored = (64, 32) if args.quick else (GRADING["practice_runs"], GRADING["scored_runs"])


def section(title):
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


section("PREFLIGHT")
issues = preflight(".")
for issue in issues:
    print("  FAIL", issue)
if issues:
    sys.exit("\nFix these first: each one passes here and fails on Gradescope.")
print("  imports, package versions, seeding, file sizes and CITATIONS.md match what the grader expects")

from submission import LightAgent  # noqa: E402

section("INTERFACE")
issues = check_interface(LightAgent)
for issue in issues:
    print("  FAIL", issue)
if issues:
    sys.exit("\nFix these before submitting.")
print("  a practice batch and a scored batch ran without error")


class _LightOff:
    def __init__(self, facts, seed=None): self.batch = facts["batch"]
    def act(self, obs, learning): return np.zeros((self.batch, 2)), np.zeros(self.batch, int)
    def observe(self, obs, scores, done, learning): pass


section(f"PERFORMANCE   {practice} practice + {scored} scored runs on the practice dish, seed {args.seed}")


def progress(phase, k, out):
    done = len(out["practice"]) + len(out["scored"])
    print(f"\r  {done}/{practice + scored} runs", end="", flush=True)


t0 = time.monotonic()
mine = run_part(LocalSide(LightAgent, facts_of(practice, scored, batch), seed=args.seed), None, args.seed,
                practice, scored, batch, on_batch=progress)
print()
off = run_part(LocalSide(_LightOff, facts_of(practice, scored, batch), seed=args.seed), None, args.seed, practice, scored, batch)
per_run = mine["seconds"] / (practice + scored)
print(f"  your agent      : performance {performance(mine):7.1f}   (practice runs {np.mean(mine['practice']):.1f}, "
      f"scored runs {np.mean(mine['scored']):.1f})")
print(f"  light kept off  : performance {performance(off):7.1f}")
full = per_run * (GRADING["practice_runs"] + GRADING["scored_runs"])
print(f"\n  {per_run:.2f} s per run here; a full grading run of {GRADING['practice_runs'] + GRADING['scored_runs']} runs would take "
      f"about {full / 60:.0f} min on this machine. Gradescope is typically 2-3x slower and stops at "
      f"{GRADING['cap_seconds_per_part'] // 60} min.")
