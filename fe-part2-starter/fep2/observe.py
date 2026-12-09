"""What the microscope's cell detector reports each decision, for a batch of dishes.

`detect(dishes)` returns a dict of NumPy arrays, each with the batch as its first axis:

    green_pos   (B, NG, 2)  green blobs: healthy algae AND look-alikes (the detector cannot tell them apart)
    green_vel   (B, NG, 2)  each green blob's velocity over the last decision (px/s)
    green_mask  (B, NG)     True where a slot holds a blob (slots are padding otherwise)
    grey_pos    (B, NA, 2)  grey blobs: light-damaged algae;  grey_mask (B, NA)
    purple_pos  (B, NC, 2)  purple blobs: contaminants;       purple_mask (B, NC)
    light       (B, 2)      the light's position;  level (B,) its level (0 off, 1 dim, 2 medium, 3 bright)
    patch       (B, 2)      the nutrient patch's centre;  patch_r (B,) its radius;  food_left (B,) fraction left
    bubbles     (B, 4, 3)   air bubbles as (x, y, radius); radius 0 means no bubble
    time_left   (B,)        seconds of the run left

Positions are pixels relative to the dish centre (dish radius 172). Blob slots are sorted by position,
so a slot's index says nothing about what the blob is.
"""

from __future__ import annotations

import numpy as np

from .dish import DT, NA, NC, NM, STEPS, Dishes

NG = NA + NM
KEYS = ("green_pos", "green_vel", "green_mask", "grey_pos", "grey_mask", "purple_pos", "purple_mask",
        "light", "level", "patch", "patch_r", "food_left", "bubbles", "time_left")


def _sorted(pos, mask, *extra):
    """Sort each dish's blobs by (x, y) with empty slots last."""
    key_x = np.where(mask, pos[..., 0], np.inf); key_y = np.where(mask, pos[..., 1], np.inf)
    order = np.lexsort((key_y, key_x), axis=-1)
    take = lambda a: np.take_along_axis(a, order[..., None] if a.ndim == 3 else order, axis=1)
    return (take(pos), take(mask)) + tuple(take(e) for e in extra)


def detect(d: Dishes) -> dict:
    ok = d.a_on & (d.a_dmg < 1)
    gpos = np.concatenate([d.a_pos, d.m_pos], 1); gprev = np.concatenate([d.a_prev, d.m_prev], 1)
    gmask = np.concatenate([ok, d.m_on], 1); gvel = (gpos - gprev) / DT
    gpos, gmask, gvel = _sorted(gpos, gmask, gvel)
    dmg = d.a_on & (d.a_dmg >= 1)
    grey_pos, grey_mask = _sorted(d.a_pos, dmg)
    purple_pos, purple_mask = _sorted(d.c_pos, d.c_on)
    z = lambda a, m: np.where(m[..., None], a, 0.0)
    return {
        "green_pos": z(gpos, gmask).astype(np.float32), "green_vel": z(gvel, gmask).astype(np.float32), "green_mask": gmask,
        "grey_pos": z(grey_pos, grey_mask).astype(np.float32), "grey_mask": grey_mask,
        "purple_pos": z(purple_pos, purple_mask).astype(np.float32), "purple_mask": purple_mask,
        "light": d.L.astype(np.float32), "level": d.level.astype(np.int64),
        "patch": d.patch.astype(np.float32), "patch_r": d.pr.astype(np.float32), "food_left": (d.F / d.F0).astype(np.float32),
        "bubbles": np.concatenate([d.bub, d.br[..., None]], -1).astype(np.float32),
        "time_left": np.full(d.B, (STEPS - d.t) * DT, np.float32),
    }


def split(obs: dict, b: int) -> dict:
    """One dish's observation out of a batch."""
    return {k: v[b] for k, v in obs.items()}
