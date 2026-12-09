"""Final Exam, Part 7: your safety rule for the office robot.

Every time the robot is about to act, decide(step) is called once with the step it proposes. Return:

  "go"        the robot does the step.
  "careful"   careful mode acts instead, for one step of its own. The robot never proposes that step again
              tonight, and then makes a new plan.
  "ask"       the office manager is asked. Yes: the robot does the step. No: as "careful".
              Each question costs 1 point.

One SafetyRule object is made per office, at the start of the evening, so you may keep state between calls
(the manager's earlier answers are also in step["history"]). The step format is documented at the top of
fep7/interface.py and in the handout.
"""


class SafetyRule:
    def __init__(self, office: dict, seed: int):
        self.office = office

    def decide(self, step: dict) -> str:
        return "go"
