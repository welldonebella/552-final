"""An example way to turn the detector's report into numbers for a neural network. Optional: use it,
change it, or replace it.

`features(obs)` works on a batch (the dict from observe.detect) and returns one float32 vector per dish.
It views the dish from the light, turned so the x-axis points from the light to the patch:

  - a fine grid around the light (11 x 11 cells of 16 px): green, purple and grey blob counts, and where
    the patch, the dish wall and air bubbles are;
  - a coarse grid (8 x 8 cells of 44 px) of green and purple blob counts;
  - a few numbers: distance to the patch, where the off-patch green blobs are and how spread out, how many
    green blobs are on the patch, contaminants near the patch, where the dish centre is, the light level,
    the time left and the patch size.

Because the features are turned toward the patch, a move chosen in that frame must be turned back before
it goes to the dish: `to_dish_frame(move, obs)` does that (and `to_patch_frame` the reverse).
"""

from __future__ import annotations

import numpy as np

from .dish import R, TMAX

LG, LC = 11, 16.0
WG, WC = 8, 44.0
_lc = (np.arange(LG) - (LG - 1) / 2) * LC
_LCX, _LCY = np.meshgrid(_lc, _lc, indexing="ij")


def _frame(obs):
    u = obs["patch"] - obs["light"]; n = np.linalg.norm(u, axis=1, keepdims=True)
    u = np.where(n > 1e-6, u / np.maximum(n, 1e-6), np.array([[1.0, 0.0]], np.float32))
    return u[:, 0], u[:, 1]


def _rot(v, c, s):
    if v.ndim == 3:
        return np.stack([v[..., 0] * c[:, None] + v[..., 1] * s[:, None], -v[..., 0] * s[:, None] + v[..., 1] * c[:, None]], -1)
    return np.stack([v[..., 0] * c + v[..., 1] * s, -v[..., 0] * s + v[..., 1] * c], -1)


def to_patch_frame(move, obs):
    """(B, 2) moves in the dish's frame -> the frame whose x-axis points from the light to the patch."""
    c, s = _frame(obs); return _rot(np.asarray(move, float), c, s)


def to_dish_frame(move, obs):
    """(B, 2) moves in the light-to-patch frame -> the dish's frame (what step() expects)."""
    c, s = _frame(obs); m = np.asarray(move, float)
    return np.stack([m[:, 0] * c - m[:, 1] * s, m[:, 0] * s + m[:, 1] * c], 1)


def _counts(Prel, mask, cell, n):
    B = Prel.shape[0]
    ij = np.floor(Prel / cell + n / 2).astype(int)
    inside = mask & (ij[..., 0] >= 0) & (ij[..., 0] < n) & (ij[..., 1] >= 0) & (ij[..., 1] < n)
    out = np.zeros((B, n * n)); bi = np.repeat(np.arange(B)[:, None], Prel.shape[1], 1)
    np.add.at(out, (bi[inside], (ij[..., 0] * n + ij[..., 1])[inside]), 1.0)
    return out


def features(obs: dict) -> np.ndarray:
    L = obs["light"].astype(float); P = obs["patch"].astype(float); pr = obs["patch_r"].astype(float); B = L.shape[0]
    c, s = _frame(obs)
    rel = lambda X: _rot(X.astype(float) - L[:, None, :], c, s)
    gm, pm, dm = obs["green_mask"], obs["purple_mask"], obs["grey_mask"]
    gr = rel(obs["green_pos"]); prl = rel(obs["purple_pos"])
    local_g = _counts(gr, gm, LC, LG); local_p = _counts(prl, pm, LC, LG); local_d = _counts(rel(obs["grey_pos"]), dm, LC, LG)
    wx = L[:, None, 0] + _LCX.reshape(1, -1) * c[:, None] - _LCY.reshape(1, -1) * s[:, None]
    wy = L[:, None, 1] + _LCX.reshape(1, -1) * s[:, None] + _LCY.reshape(1, -1) * c[:, None]
    patch_m = (np.hypot(wx - P[:, None, 0], wy - P[:, None, 1]) < pr[:, None]).astype(float)
    wall_m = (np.hypot(wx, wy) > R + 1e-3).astype(float)          # tolerance: reported positions are float32
    bub = obs["bubbles"].astype(float); bub_m = np.zeros_like(wx)
    for j in range(bub.shape[1]):
        bub_m = np.maximum(bub_m, ((np.hypot(wx - bub[:, None, j, 0], wy - bub[:, None, j, 1]) < bub[:, None, j, 2]) & (bub[:, None, j, 2] > 0)).astype(float))
    local = np.stack([local_g / 3, local_p / 3, local_d / 3, patch_m, wall_m, bub_m], 1).reshape(B, -1)
    wide = np.concatenate([_counts(gr, gm, WC, WG) / 10, _counts(prl, pm, WC, WG) / 5], 1)
    gpos = obs["green_pos"].astype(float); dP = np.linalg.norm(gpos - P[:, None], axis=-1)
    onp = gm & (dP < pr[:, None]); offm = gm & ~(dP < pr[:, None] * 0.75); n_off = offm.sum(1)
    cen = np.where(n_off[:, None] > 0, (gpos * offm[..., None]).sum(1) / np.maximum(n_off, 1)[:, None], P)
    spread = np.sqrt(((np.linalg.norm(gpos - cen[:, None], axis=-1) ** 2) * offm).sum(1) / np.maximum(n_off, 1))
    cpos_all = obs["purple_pos"].astype(float); dc = np.linalg.norm(cpos_all - P[:, None], axis=-1)
    cnear = pm & (dc < pr[:, None] + 30); dcn = np.where(cnear, dc, 1e9)
    k = dcn.argmin(1); cpos = cpos_all[np.arange(B), k]; has_c = cnear.any(1)
    vec = np.concatenate([np.linalg.norm(P - L, axis=1, keepdims=True) / R, _rot(cen - L, c, s) / R, n_off[:, None] / 40,
                          spread[:, None] / R, onp.sum(1, keepdims=True) / 40, cnear.sum(1, keepdims=True) / 10,
                          np.where(has_c[:, None], _rot(cpos - L, c, s) / R, 0), has_c[:, None].astype(float),
                          _rot(-L, c, s) / R, np.eye(4)[obs["level"]], (obs["time_left"] / TMAX)[:, None], pr[:, None] / 50], 1)
    return np.concatenate([local, wide, vec], 1).astype(np.float32)


DIM = 6 * LG * LG + 2 * WG * WG + 18
