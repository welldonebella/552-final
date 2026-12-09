"""Read the instrument logs that the dish viewer (light-shepherd.html) saves after each run.

`read_log(path)` returns the run as the cell detector would have reported it: a list of reports, one
per decision (every 0.2 s of dish time), each in the same format as observe.detect with a batch of one
dish. Report k describes the dish at decision k; the light's position and level are part of it.

    log = read_log("practice_dish007_run003.json")
    log["meta"]      # the dish, the run's score, ...
    log["reports"]   # list of dicts of arrays, each with a leading batch axis of size 1
"""

from __future__ import annotations

import json

import numpy as np

from .dish import DT, NA, NC, NM
from .observe import NG


def _rows(flat, k):
    a = np.asarray(flat, float)
    return a.reshape(-1, k) if a.size else np.zeros((0, k))


def _pad(rows, cap, k):
    out = np.zeros((1, cap, k), np.float32); m = np.zeros((1, cap), bool)
    n = min(len(rows), cap); out[0, :n] = rows[:n, :k]; m[0, :n] = True
    return out, m


def _sort(pos, mask, *extra):
    key = np.where(mask[0], pos[0, :, 0], np.inf); key2 = np.where(mask[0], pos[0, :, 1], np.inf)
    order = np.lexsort((key2, key))
    return (pos[:, order], mask[:, order]) + tuple(e[:, order] for e in extra)


def read_log(path: str) -> dict:
    log = json.load(open(path)); meta, steps = log["meta"], log["steps"]
    dt = float(meta.get("DT", DT)); tmax = float(meta["TMAX"])
    patch = np.array([[meta["patch"]["x"], meta["patch"]["y"]]], np.float32)
    pr = np.array([meta["patch"]["r"]], np.float32)
    bubbles = np.zeros((1, 4, 3), np.float32)
    for j, b in enumerate(meta["bubbles"][:4]):
        bubbles[0, j] = [b["x"], b["y"], b["r"]]
    reports, prev = [], None
    for k, s in enumerate(steps[:-1]):
        a = _rows(s["a"], 3); m = _rows(s["m"], 2); c = _rows(s["c"], 2)
        if prev is None:
            pa, pm = a, m
        else:
            pa = _rows(prev["a"], 3); pm = _rows(prev["m"], 2)
        va = np.zeros((len(a), 2)); n = min(len(a), len(pa)); va[:n] = (a[:n, :2] - pa[:n, :2]) / dt
        vm = np.zeros((len(m), 2)); n = min(len(m), len(pm)); vm[:n] = (m[:n] - pm[:n]) / dt
        healthy = a[:, 2] == 0
        gp = np.concatenate([a[healthy, :2], m]); gv = np.concatenate([va[healthy], vm])
        g_pos, g_mask = _pad(gp, NG, 2); g_vel, _ = _pad(gv, NG, 2)
        g_pos, g_mask, g_vel = _sort(g_pos, g_mask, g_vel)
        d_pos, d_mask = _pad(a[~healthy, :2], NA, 2); d_pos, d_mask = _sort(d_pos, d_mask)
        c_pos, c_mask = _pad(c, NC, 2); c_pos, c_mask = _sort(c_pos, c_mask)
        level = (prev["lvl"] if prev["down"] else 0) if prev is not None else 0     # level applied over the last 0.2 s
        reports.append({
            "green_pos": g_pos, "green_vel": g_vel, "green_mask": g_mask,
            "grey_pos": d_pos, "grey_mask": d_mask, "purple_pos": c_pos, "purple_mask": c_mask,
            "light": np.array([s["L"]], np.float32), "level": np.array([level], np.int64),
            "patch": patch, "patch_r": pr, "food_left": np.array([s.get("F", meta.get("F0", 1)) / meta.get("F0", 1)], np.float32),
            "bubbles": bubbles, "time_left": np.array([tmax - s["t"]], np.float32)})
        prev = s
    return {"meta": meta, "reports": reports}
