"""Band placement: how a measured performance becomes points.

The five bands are defined by the baselines they beat, not by absolute
numbers:

    Floor         the floor baseline (random light)                    2 points
    Basic         the naive baseline (dim light parked on the patch)   4 points
    Intermediate  halfway from Basic to Competent                      6 points
    Competent     87% of the way from Basic to Strong                  8 points
    Strong        the reference solution                               10 points

Each problem's record says which way is better. In this part it is
"higher": more healthy algae.
"""

from __future__ import annotations

import json
import os

#: Points for each band, best first.
POINTS = (("Strong", 10.0), ("Competent", 8.0), ("Intermediate", 6.0), ("Basic", 4.0), ("Floor", 2.0))

#: Where the Competent boundary sits between Basic and Strong.
COMPETENT_FRACTION = 0.87

#: Where the Intermediate boundary sits between Basic and Competent.
INTERMEDIATE_FRACTION = 0.5

#: How many run-to-run standard deviations each boundary sits on the
#: forgiving side of its baseline's mean.
MARGIN_SDS = 2.0

_REFERENCE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "bands_reference.json")
_ORDER = ("Floor", "Basic", "Intermediate", "Competent", "Strong")


def _sign(problem: dict) -> float:
    """+1 when higher is better, -1 when lower is better."""
    return -1.0 if problem.get("better", "higher") == "lower" else 1.0


def thresholds(problem: dict) -> dict:
    """The five boundaries for one problem, from its calibration record."""
    sign = _sign(problem)
    def boundary(run):
        return run["mean"] - sign * MARGIN_SDS * run["sd"]
    # Work in "higher is better" units, then convert back.
    floor = sign * boundary(problem["random"])
    basic = max(floor, sign * boundary(problem["naive"]))
    strong = max(basic, sign * boundary(problem["reference"]))
    competent = basic + COMPETENT_FRACTION * (strong - basic)
    up = {"Floor": floor, "Basic": basic, "Intermediate": basic + INTERMEDIATE_FRACTION * (competent - basic),
          "Competent": competent, "Strong": strong}
    return {name: sign * value for name, value in up.items()}


def place(value: float, problem: dict) -> tuple[float, str]:
    """Return ``(points, band_name)`` for a measured performance."""
    sign, bounds = _sign(problem), thresholds(problem)
    for name, points in POINTS:
        if sign * value >= sign * bounds[name]:
            return points, name
    return 0.0, "Below Floor"


def describe(problem: dict) -> str:
    """One line listing all five boundaries."""
    bounds = thresholds(problem)
    op = "<=" if _sign(problem) < 0 else ">="
    return " | ".join(f"{name} {op} {bounds[name]:.1f}" for name in _ORDER)


def load_reference(path: str | None = None) -> dict:
    """The calibrated boundaries shipped alongside this module."""
    with open(path or _REFERENCE_PATH) as fh:
        return json.load(fh)


def place_problem(problem: str, value: float) -> tuple[float, str]:
    """Place a measured performance in the calibrated bands for one problem."""
    return place(value, load_reference()["problems"][problem])
