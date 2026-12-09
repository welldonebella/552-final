"""An example: learn to steer the light by imitating logged runs (behavioural cloning).

    python3 clone_demos.py              # learns from every log in demos/ and writes clone.pt
    python3 clone_demos.py my_logs/     # also learns from logs you saved in the viewer

demos/scientist/ holds the scientist's five best runs on the practice dish. demos/routine/ holds runs of
the lab's automatic routine on 48 other dishes.

To try the result, put this line in submission.py in place of the template class:

    from clone_demos import CloneAgent as LightAgent

and upload clone_demos.py and clone.pt with it. You may change anything here.

How it works. Each log is read as the cell detector's reports (fep2/logs.py). Each report is
turned into numbers with the example featurization (fep2/helper.py), which looks at the dish from the
light, turned toward the patch. The label is what was done next: where the light went over the
next second (people move the mouse in bursts, so one decision alone is mostly "stay"), as one of 33 moves,
and the light level. A small network learns to predict the label from the numbers.
"""

import glob
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from fep2.dish import DT, VL  # noqa: E402
from fep2.helper import DIM, features, to_dish_frame, to_patch_frame  # noqa: E402

WEIGHTS = os.path.join(HERE, "clone.pt")
WINDOW = 5                                     # decisions (1 s of dish time) used to read where the light went
_ANG = np.arange(8) * np.pi / 4
MOVES = np.concatenate([[[0.0, 0.0]]] + [np.stack([np.cos(_ANG), np.sin(_ANG)], 1) * s for s in (0.04, 0.1, 0.35, 1.0)])


def _net():
    import torch.nn as nn
    import torch

    class Net(nn.Module):
        def __init__(self, h=256):
            super().__init__()
            self.body = nn.Sequential(nn.Linear(DIM, h), nn.Tanh(), nn.Linear(h, h), nn.Tanh())
            self.move = nn.Linear(h, len(MOVES))
            self.level = nn.Linear(h, 4)

        def forward(self, x):
            z = self.body(x)
            return self.move(z), self.level(z)
    return Net()


def examples(paths):
    """(features, move index, level) for every decision in the given logs."""
    from fep2.logs import read_log
    X, M, L = [], [], []
    for path in paths:
        reports = read_log(path)["reports"]
        for k in range(len(reports) - 1):
            obs = reports[k]; later = reports[min(k + WINDOW, len(reports) - 1)]
            move = (later["light"] - obs["light"]).astype(float) / (WINDOW * VL * DT)
            local = np.clip(to_patch_frame(move, obs), -1, 1)
            X.append(features(obs)); M.append(np.argmin(((local[:, None] - MOVES[None]) ** 2).sum(-1), 1))
            L.append(reports[k + 1]["level"])              # report k+1 records the level set at decision k
    return np.concatenate(X), np.concatenate(M), np.concatenate(L)


def train(paths, epochs=40):
    import torch
    import torch.nn.functional as F
    X, M, L = examples(paths)
    net = _net(); opt = torch.optim.Adam(net.parameters(), 1e-3)
    x = torch.from_numpy(X); m = torch.from_numpy(M).long(); lv = torch.from_numpy(L).long()
    for _ in range(epochs):
        for j in torch.randperm(len(x)).split(512):
            pm, pl = net(x[j])
            loss = F.cross_entropy(pm, m[j]) + F.cross_entropy(pl, lv[j])
            opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        pm, pl = net(x)
    print(f"{len(paths)} runs, {len(x)} decisions; training accuracy: move {(pm.argmax(1) == m).float().mean():.2f}, "
          f"level {(pl.argmax(1) == lv).float().mean():.2f}")
    torch.save(net.state_dict(), WEIGHTS); print("wrote", WEIGHTS)


class CloneAgent:
    """Steers the light as the cloned network does. It does not learn from its own runs."""

    def __init__(self, facts, seed=None):
        import torch
        self.torch = torch; self.net = _net()
        self.net.load_state_dict(torch.load(WEIGHTS)); self.net.eval()

    def act(self, obs, learning):
        with self.torch.no_grad():
            pm, pl = self.net(self.torch.from_numpy(features(obs)))
        return to_dish_frame(MOVES[pm.argmax(1).numpy()], obs), pl.argmax(1).numpy()

    def observe(self, obs, scores, done, learning):
        pass


if __name__ == "__main__":
    paths = sorted(glob.glob(os.path.join(HERE, "demos", "**", "*.json"), recursive=True))
    for extra in sys.argv[1:]:
        paths += sorted(glob.glob(os.path.join(extra, "*.json")))
    train(paths)
