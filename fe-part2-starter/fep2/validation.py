"""The Part 2 harness: connects your `LightAgent` to dishes and measures it the way the grader does.

Dishes run in batches of `batch` (16) in lockstep. Your agent first plays `practice_runs` runs
(learning=True), then `scored_runs` fresh runs (learning=False). Every run counts: your performance is
the mean number of healthy algae at the end of a run, over practice and scored runs alike.

Each decision your agent gets the detector's report for the whole batch (see observe.py) and returns,
for each dish, a light move and a light level. After each decision it is told what the detector reports
next; at the end of a run (done=True) it also gets each dish's score (healthy algae).

The grader plays your agent on graded dishes it keeps secret; locally you play the practice dish.
"""

from __future__ import annotations

import base64
import math
import time

import numpy as np

from .dish import DT, LEVELS, NA, NC, R, STEPS, TMAX, VL, Dishes
from .observe import KEYS, NG, detect

PROBLEMS = {"2": {"label": "Part 2 - light shepherd", "points": 10}}

#: The grading configuration (run_local.py runs the same sizes by default). The part must finish in
#: `cap_seconds_per_part` (30 minutes).
GRADING = {"practice_runs": 960, "scored_runs": 192, "batch": 16, "cap_seconds_per_part": 1800}

LOCAL_SEED0 = 0


def facts_of(practice: int, scored: int, batch: int) -> dict:
    return {"practice_runs": practice, "scored_runs": scored, "batch": batch, "steps_per_run": STEPS,
            "seconds_per_decision": DT, "run_seconds": TMAX, "max_step_px": VL * DT, "dish_radius": R,
            "levels": ["off", "dim", "medium", "bright"], "level_intensity": LEVELS.tolist()}


# ---------------------------------------------------------------- the wire format
# Observations cross a process boundary as JSON (never pickle). Only blobs that exist are sent; the
# agent's side rebuilds the padded arrays described in observe.py.

_RAGGED = {"green": ("green_pos", "green_vel"), "grey": ("grey_pos",), "purple": ("purple_pos",)}
_CAP = {"green": NG, "grey": NA, "purple": NC}
_DENSE = ("light", "level", "patch", "patch_r", "food_left", "bubbles", "time_left")


def _b64(a: np.ndarray) -> dict:
    a = np.ascontiguousarray(a)
    return {"d": base64.b64encode(a.tobytes()).decode("ascii"), "t": a.dtype.str, "s": list(a.shape)}


def _unb64(x: dict) -> np.ndarray:
    return np.frombuffer(base64.b64decode(x["d"]), dtype=np.dtype(x["t"])).reshape(x["s"]).copy()


def encode(obs: dict) -> dict:
    out = {}
    for kind, keys in _RAGGED.items():
        mask = obs[f"{kind}_mask"]; out[f"{kind}_n"] = mask.sum(1).astype(np.int32).tolist()
        for k in keys:
            out[k] = _b64(obs[k][mask].astype(np.float32))          # rows of present blobs, dish by dish
    for k in _DENSE:
        out[k] = _b64(obs[k])
    return out


def decode(msg: dict) -> dict:
    obs = {k: _unb64(msg[k]) for k in _DENSE}
    B = len(obs["light"])
    for kind, keys in _RAGGED.items():
        n = np.asarray(msg[f"{kind}_n"], int); cap = _CAP[kind]
        mask = np.arange(cap)[None, :] < n[:, None]
        obs[f"{kind}_mask"] = mask
        for k in keys:
            rows = _unb64(msg[k]); full = np.zeros((B, cap, rows.shape[-1]), np.float32)
            full[mask] = rows; obs[k] = full
    return obs


# ---------------------------------------------------------------- the agent's side
def checked_action(value, batch: int):
    """`value` as ((batch, 2) finite moves, (batch,) levels 0-3), or a clear error."""
    try:
        moves, levels = value
    except (TypeError, ValueError):
        raise TypeError("act must return a pair (moves, levels)") from None
    moves = np.asarray(moves, dtype=float); levels = np.asarray(levels)
    if moves.shape != (batch, 2):
        raise ValueError(f"moves must have shape ({batch}, 2); got {moves.shape}")
    if levels.shape != (batch,):
        raise ValueError(f"levels must have shape ({batch},); got {levels.shape}")
    if not np.all(np.isfinite(moves)):
        raise ValueError("moves contain NaN or infinity")
    if not np.all(np.isin(levels, [0, 1, 2, 3])):
        raise ValueError("each level must be 0 (off), 1 (dim), 2 (medium) or 3 (bright)")
    return np.clip(moves, -1, 1).tolist(), levels.astype(int).tolist()


class AgentSide:
    """Your agent's half of the harness. The grader runs this same class in a separate process that
    holds nothing but your agent, so what your agent sees here is what it sees when graded."""

    METHODS = ("act", "observe")

    def __init__(self, agent_cls, facts: dict, seed=None):
        seed_everything(seed)
        self.batch = int(facts["batch"])
        self.agent = agent_cls(facts=dict(facts), seed=seed)

    def act(self, obs, learning):
        """obs is sent at the start of a run; afterwards it is None and the last report is reused."""
        if obs is not None:
            self._last = decode(obs)
        return checked_action(self.agent.act(self._last, bool(learning)), self.batch)

    def observe(self, obs, scores, done, learning):
        s = None if scores is None else np.asarray(scores, float)
        self._last = decode(obs)
        self.agent.observe(self._last, s, bool(done), bool(learning))


class LocalSide:
    """AgentSide in this process, through the same wire format (used by run_local.py)."""

    def __init__(self, agent_cls, facts: dict, seed=None):
        self.inner = AgentSide(agent_cls, facts, seed)

    def call(self, method, **kw):
        return getattr(self.inner, method)(**kw)


def seed_everything(seed) -> None:
    """Seed Python, NumPy and (if installed) PyTorch from the agent's seed, before the agent exists."""
    import random
    s = 0 if seed is None else int(seed) % (2 ** 32)
    random.seed(s); np.random.seed(s)
    try:
        import torch
        torch.manual_seed(s)
    except ImportError:
        pass


# ---------------------------------------------------------------- one part
def run_part(side, setup, seed0: int, practice: int, scored: int, batch: int, deadline: float | None = None,
             on_batch=None) -> dict:
    """Play `practice` then `scored` runs, `batch` dishes at a time. `side.call(method, **kw)` talks to the
    agent. Returns per-run scores and timing."""
    out = {"practice": [], "scored": [], "seconds": 0.0}
    t0 = time.monotonic()
    for phase, n, learning, base in (("practice", practice, True, seed0), ("scored", scored, False, seed0 + 100_000)):
        for k in range(math.ceil(n / batch)):
            d = Dishes(batch, base + k, setup)
            obs = encode(detect(d))                                      # sent once per run; then via observe
            while not d.done():
                moves, levels = side.call("act", obs=obs if d.t == 0 else None, learning=learning)
                d.step(np.asarray(moves, float), np.asarray(levels, int))
                obs = encode(detect(d))
                done = d.done()
                side.call("observe", obs=obs, scores=d.score().tolist() if done else None, done=done, learning=learning)
                if deadline is not None and time.monotonic() > deadline:
                    raise TimeoutError("the part's time limit ran out")
            out[phase].extend(d.score().tolist()[: n - k * batch])
            if on_batch: on_batch(phase, k, out)
    out["seconds"] = time.monotonic() - t0
    return out


def performance(result: dict) -> float:
    """Mean healthy algae per run, practice and scored runs counted alike."""
    runs = result["practice"] + result["scored"]
    return float(np.mean(runs)) if runs else float("nan")


def check_interface(agent_cls) -> list[str]:
    """One practice batch and one scored batch on the practice dish, through the wire format."""
    try:
        run_part(LocalSide(agent_cls, facts_of(16, 16, 16), seed=0), None, LOCAL_SEED0 + 999, 16, 16, 16)
    except Exception as exc:                                    # noqa: BLE001 - report anything to the student
        import traceback
        return ["your agent failed on the practice dish:\n" + traceback.format_exc(limit=6)]
    return []
