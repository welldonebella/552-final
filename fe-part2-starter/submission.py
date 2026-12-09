"""COMP 442/552 Final Exam, Part 2: Light Shepherd.

Implement `LightAgent` below and submit this file with CITATIONS.md. You may also submit other files
next to it (for example, trained network weights) and load them in __init__; together they must stay
under 50 MB. The `fep2` package holds the dish simulator, the detector, an example featurization
(fep2/helper.py), a reader for instrument logs (fep2/logs.py) and the local harness. Leave the package
unmodified: the grader uses its own copy. demos/ holds instrument logs: the scientist's five best runs on
the practice dish and the lab's old routine on 48 other dishes. clone_demos.py is an example that imitates them.

Run `python3 run_local.py` to check your agent on the practice dish. Open light-shepherd.html in a web
browser to try the practice dish yourself.

Do not set random seeds yourself (random.seed, np.random.seed, torch.manual_seed, ...) from constants:
use the `seed` you are given. The grader rejects submissions that seed on their own.
"""

import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))     # load your own files from here


class LightAgent:
    """Steers the light in a batch of dishes at once.

    The grader plays your agent on facts["batch"] (16) dishes at a time: first facts["practice_runs"]
    runs with learning=True, then facts["scored_runs"] runs with learning=False. Every run counts
    toward your score: the mean number of healthy algae in a dish at the end of a run.

    Each decision (every 0.2 s of a 60 s run) you get `obs`, the cell detector's report for the batch
    (a dict of NumPy arrays, batch first; see fep2/observe.py), and return:

        moves  : array of shape (batch, 2), each entry in [-1, 1]. The light moves by
                 moves * facts["max_step_px"] pixels this decision (x right, y down, dish frame).
        levels : array of shape (batch,), each 0 (off), 1 (dim), 2 (medium) or 3 (bright).

    After each decision, `observe` gets the next report. When a run ends (done=True) it also gets
    `scores`, the number of healthy algae in each dish; otherwise scores is None. The dishes of the next
    run are new dishes.
    """

    def __init__(self, facts, seed=None):
        """
        facts : dict
            "practice_runs", "scored_runs", "batch", "steps_per_run", "seconds_per_decision",
            "run_seconds", "max_step_px", "dish_radius", "levels", "level_intensity"
        seed : int or None
            Seed your own random number generators with this, so runs reproduce.
        """
        self.facts = facts
        self.batch = facts["batch"]
        self.rng = np.random.default_rng(seed)

    def act(self, obs, learning):
        """Return (moves, levels) for every dish in the batch. This template keeps the light off."""
        return np.zeros((self.batch, 2)), np.zeros(self.batch, dtype=int)

    def observe(self, obs, scores, done, learning):
        """The detector's report after your last decision; scores (batch,) when done, else None."""
        pass
