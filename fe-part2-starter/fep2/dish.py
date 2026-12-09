"""Light Shepherd: the dish simulator (Final Exam, Part 2).

A batch of B dishes runs in lockstep. Each run lasts 60 seconds of dish time; you decide every 0.2 s
(300 decisions). Each decision you move the light (a step of up to VL * DT pixels in each direction)
and set its level: 0 off, 1 dim, 2 medium, 3 bright.

Coordinates are pixels relative to the dish centre; the dish has radius R. The practice dish is fixed
in layout and varies a little from run to run. Graded dishes differ from it.
Leave this file unmodified: the grader uses its own copy.
"""

from __future__ import annotations

import numpy as np

# ---------------------------------------------------------------- constants
R, SIG, VL = 172.0, 48.0, 230.0      # dish radius (px); width of the light spot (px); light's top speed (px/s)
DT, SUB = 0.2, 2                     # decision interval (s); physics substeps per decision
TMAX = 60.0                          # run length (s of dish time)
STEPS = int(round(TMAX / DT))        # 300 decisions per run
LEVELS = np.array([0.0, 0.3, 0.55, 0.9])   # light intensity at the spot's centre for levels 0-3
NA, NM, NC = 1000, 32, 60            # capacity: algae, look-alikes, contaminants
_ITH = 0.02                          # cells react only where the light is brighter than this
_HB, _HR = 0.35, 0.06                # getting used to light: build-up per unit light, recovery (per s)
_DR = 1.0                            # randomness of swimming direction (rad^2/s)
_V0, _VLIT = 5.0, 26.0               # algae swim speed in the dark / under light (px/s)
_FEED, _CFEED = 7.0, 10.0            # swim speed while feeding on the patch: algae and look-alikes / contaminants
_LK = 2.0                            # growth lost per unit of light on a cell
_EDIV, _EAT = 7.0, 1.0               # food an alga eats before dividing; food eaten per second by a feeding cell
_PRACTICE_FOOD = 9000.0


def _in_dish(rng, n, margin):
    out = []
    while len(out) < n:
        p = rng.uniform(-R, R, (n * 2, 2))
        p = p[np.hypot(p[:, 0], p[:, 1]) < R - margin]
        out.extend(p.tolist())
    return np.array(out[:n])


class Dishes:
    """B dishes run in lockstep. `setup` lays them out; the default is the practice dish."""

    def __init__(self, B: int, seed: int, setup=None):
        rng = self.rng = np.random.default_rng(seed)
        self.B = B
        (setup or practice_setup)(self, rng)
        self.F = self.F0.copy()                                      # food left on the patch
        self.L = np.zeros((B, 2)); self.level = np.zeros(B, int)    # light position and level
        self.t = 0
        self.a_prev = self.a_pos.copy(); self.m_prev = self.m_pos.copy()

    # ---------------------------------------------------------------- geometry
    def _blocked1(self, b, p, r):
        if np.hypot(*p) > R - r: return True
        return np.any((self.br[b] > 0) & (np.hypot(*(p - self.bub[b]).T) < self.br[b] + r))

    def _scatter(self, b, c, s, n):
        out = []
        for _ in range(n):
            for _k in range(100):
                p = c + (self.rng.random(2) - 0.5) * 2 * s
                if not self._blocked1(b, p, 6): break
            out.append(p)
        return np.array(out)

    def _free(self, b, n, avoid_patch):
        out = []
        for _ in range(n):
            for _k in range(100):
                p = _in_dish(self.rng, 1, 12)[0]
                if not self._blocked1(b, p, 6) and not (avoid_patch and np.hypot(*(p - self.patch[b])) < self.pr[b] + 20):
                    break
            out.append(p)
        return np.array(out)

    def _blocked(self, P, r):
        out = np.hypot(P[..., 0], P[..., 1]) > R - r
        d = np.linalg.norm(P[:, :, None, :] - self.bub[:, None, :, :], axis=-1)
        out |= np.any((self.br[:, None, :] > 0) & (d < self.br[:, None, :] + r), axis=-1)
        return out

    def on_patch(self, P):
        return np.linalg.norm(P - self.patch[:, None, :], axis=-1) < self.pr[:, None]

    def _move(self, pos, h, sp, mask, dt):
        nx = pos + (np.stack([np.cos(h), np.sin(h)], -1) * sp[..., None] + self.drift[:, None, :]) * dt
        bl = self._blocked(nx, 4) & mask
        h = np.where(bl, h + np.pi * self.rng.uniform(0.6, 1.4, h.shape), h)
        pos = np.where((mask & ~bl)[..., None], nx, pos)
        return pos, h

    def _intensity(self, P, lev):
        d2 = np.sum((self.L[:, None, :] - P) ** 2, -1)
        return lev[:, None] * np.exp(-d2 / (2 * SIG ** 2))

    # ---------------------------------------------------------------- dynamics
    def step(self, move, level) -> None:
        """Advance every dish one decision. move: (B, 2) in [-1, 1] (fraction of VL*DT); level: (B,) in 0-3."""
        move = np.clip(np.asarray(move, float), -1, 1)
        self.level = np.clip(np.asarray(level, int), 0, 3)
        nl = self.L + move * VL * DT
        r = np.hypot(nl[:, 0], nl[:, 1]); nl = np.where((r > R)[:, None], nl / np.maximum(r, 1e-9)[:, None] * R, nl)
        self.a_prev = self.a_pos.copy(); self.m_prev = self.m_pos.copy()
        L0 = self.L.copy(); lev = LEVELS[self.level]; dt = DT / SUB
        for s in range(SUB):
            self.L = L0 + (nl - L0) * (s + 1) / SUB
            self._substep(lev, dt)
        self.t += 1

    def _substep(self, lev, dt):
        rng = self.rng
        on = self.a_on
        I = self._intensity(self.a_pos, lev)
        self.a_hab = np.clip(self.a_hab + (I * _HB - _HR) * dt, 0, 1)
        self.a_dmg += np.maximum(I - 0.6, 0) * dt * 0.5
        dead = self.a_dmg >= 1
        self.a_h += rng.normal(0, np.sqrt(2 * _DR * dt), self.a_h.shape)
        dx = self.L[:, None, 0] - self.a_pos[..., 0]; dy = self.L[:, None, 1] - self.a_pos[..., 1]
        sign = np.where(I > self.T[:, None], -1.0, 1.0)
        k = sign * np.minimum(1, np.abs(I - self.T[:, None]) * 3 + 0.15) * (1 - self.a_hab) * self.a_resp
        act = on & ~dead & (I > _ITH)
        want = np.arctan2(k * dy, k * dx)
        a = np.arctan2(np.sin(want - self.a_h), np.cos(want - self.a_h))
        self.a_h = np.where(act, self.a_h + a * np.minimum(1, 4 * np.abs(k) * dt), self.a_h)
        feeding = ~dead & self.on_patch(self.a_pos)
        self.a_pos, self.a_h = self._move(self.a_pos, self.a_h,
                                          np.where(dead, 8.0, np.where(feeding, _FEED, np.where(I > _ITH, _VLIT, _V0))), on, dt)
        crowd = (self.c_on & self.on_patch(self.c_pos)).sum(1) * 0.25 + (self.m_on & self.on_patch(self.m_pos)).sum(1) * 0.12
        grow = on & ~dead & self.on_patch(self.a_pos)
        na = grow.sum(1).astype(float); nm = (self.m_on & self.on_patch(self.m_pos)).sum(1).astype(float)
        want = (na + nm) * _EAT * dt; got = np.minimum(self.F, want); self.F -= got
        frac = np.where(want > 0, got / np.maximum(want, 1e-9), 0.0)
        lightf = np.maximum(0.0, 1 - _LK * I)
        self.a_div = np.where(grow, self.a_div + _EAT * dt * frac[:, None] * lightf / ((1 + crowd[:, None]) * _EDIV), self.a_div)
        Ic = self._intensity(self.c_pos, lev)
        self.c_h += rng.normal(0, np.sqrt(2 * _DR * 1.8 * dt), self.c_h.shape)
        cdx = self.L[:, None, 0] - self.c_pos[..., 0]; cdy = self.L[:, None, 1] - self.c_pos[..., 1]
        want = np.arctan2(cdy, cdx); a = np.arctan2(np.sin(want - self.c_h), np.cos(want - self.c_h))
        self.c_h = np.where(self.c_on & (Ic > 0.25), self.c_h + a * np.minimum(1, 3 * Ic * dt), self.c_h)
        self.c_pos, self.c_h = self._move(self.c_pos, self.c_h, np.where(self.on_patch(self.c_pos), _CFEED, 18.0), self.c_on, dt)
        self.c_div = np.where(self.c_on, self.c_div + dt / np.where(self.on_patch(self.c_pos), 22, 45), self.c_div)
        self.m_h += rng.normal(0, np.sqrt(2 * _DR * dt), self.m_h.shape)
        self.m_pos, self.m_h = self._move(self.m_pos, self.m_h, np.where(self.on_patch(self.m_pos), _FEED, _V0), self.m_on, dt)
        for b in np.where((self.a_div >= 1).any(1) | (self.c_div >= 1).any(1))[0]:
            for i in np.where(self.a_div[b] >= 1)[0]:
                self.a_div[b, i] = 0
                free = np.where(~self.a_on[b])[0]
                if len(free) == 0: continue
                j = free[0]
                self.a_on[b, j] = True; self.a_pos[b, j] = self.a_pos[b, i] + rng.uniform(-3, 3, 2)
                self.a_h[b, j] = rng.uniform(0, 6.3); self.a_hab[b, j] = self.a_hab[b, i]
                self.a_dmg[b, j] = self.a_dmg[b, i] * 0.5; self.a_resp[b, j] = self.a_resp[b, i]; self.a_div[b, j] = 0
                self.a_prev[b, j] = self.a_pos[b, j]
            for i in np.where(self.c_div[b] >= 1)[0]:
                self.c_div[b, i] = 0
                free = np.where(~self.c_on[b])[0]
                if len(free) == 0: continue
                j = free[0]
                self.c_on[b, j] = True; self.c_pos[b, j] = self.c_pos[b, i] + rng.uniform(-3, 3, 2)
                self.c_h[b, j] = rng.uniform(0, 6.3); self.c_div[b, j] = 0

    # ---------------------------------------------------------------- outputs
    def done(self) -> bool:
        return self.t >= STEPS

    def score(self) -> np.ndarray:
        """Healthy algae in each dish (the run's score when the run ends)."""
        return (self.a_on & (self.a_dmg < 1)).sum(1)


def alloc_cells(d, rng):
    """Empty cell arrays (algae a_, look-alikes m_, contaminants c_) with their random headings."""
    B = d.B
    d.a_pos = np.zeros((B, NA, 2)); d.a_h = rng.uniform(0, 6.3, (B, NA))
    d.a_on = np.zeros((B, NA), bool); d.a_hab = np.zeros((B, NA)); d.a_dmg = np.zeros((B, NA))
    d.a_resp = np.ones((B, NA)); d.a_div = rng.uniform(0, 1, (B, NA))
    d.m_pos = np.zeros((B, NM, 2)); d.m_h = rng.uniform(0, 6.3, (B, NM)); d.m_on = np.zeros((B, NM), bool)
    d.c_pos = np.zeros((B, NC, 2)); d.c_h = rng.uniform(0, 6.3, (B, NC)); d.c_on = np.zeros((B, NC), bool)
    d.c_div = rng.uniform(0, 1, (B, NC))


def place_cells(d, b, rng, centers, spreads, nm, nc):
    """Dish b: 40 algae split over the clumps; look-alikes 60% in the clumps; contaminants anywhere."""
    sizes = np.full(len(centers), 40 // len(centers)); sizes[:40 - sizes.sum()] += 1
    i0 = 0
    for c, sp, n in zip(centers, spreads, sizes):
        d.a_pos[b, i0:i0 + n] = d._scatter(b, c, sp, n); i0 += n
    d.a_on[b, :40] = True
    kk = int(round(nm * 0.6)); idx = rng.integers(0, len(centers), kk)
    for j in range(kk):
        d.m_pos[b, j] = d._scatter(b, centers[idx[j]], spreads[idx[j]] * 1.2, 1)[0]
    d.m_pos[b, kk:nm] = d._free(b, nm - kk, avoid_patch=True); d.m_on[b, :nm] = True
    d.c_pos[b, :nc] = d._free(b, nc, avoid_patch=True); d.c_on[b, :nc] = True


def practice_setup(d, rng):
    """The practice dish: fixed layout, two clumps near fixed spots, a little run-to-run variation."""
    B = d.B
    d.T = np.full(B, 0.5); d.drift = np.zeros((B, 2))
    d.patch = np.tile([105.0, -40.0], (B, 1)); d.pr = np.full(B, 42.0)
    d.bub = np.zeros((B, 4, 2)); d.br = np.zeros((B, 4))
    d.bub[:, 0] = [-10, -10]; d.br[:, 0] = 18
    d.bub[:, 1] = [30, 70]; d.br[:, 1] = 16
    alloc_cells(d, rng)
    for b in range(B):
        centers = [np.array([-95.0, 55.0]) + rng.uniform(-20, 20, 2), np.array([-60.0, -110.0]) + rng.uniform(-20, 20, 2)]
        spreads = rng.uniform(20, 40, 2)
        place_cells(d, b, rng, centers, spreads, 12, 8)
    d.F0 = np.full(B, _PRACTICE_FOOD)
