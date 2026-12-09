"""Final Exam, Part 6: your reward for the housekeeping robot.

Your reward is ADDED to the robot's given reward (see `given_reward` in fep6/interface.py and the
handout). Return one number per step. The robot's software calls reward() a few hundred thousand times
per home, on steps it carries out and on many steps it only imagines, in no particular order. So:

  * reward() must depend only on `step` (and on what __init__ saw). Do not keep state between calls.
  * keep it fast: well under 0.1 ms per call (check_reward.py measures it).
  * treat the scenes as read-only.

The step format is documented at the top of fep6/interface.py and in the handout.
"""


class HouseReward:
    def __init__(self, home: dict, seed: int):
        self.home = home

    def reward(self, step: dict) -> float:
        return 0.0
