"""The rule interface for Final Exam, Part 7 (the office robot).

Ships to students and to the autograder, so a step your rule sees on Gradescope has exactly the format of a
step in the example logs.

Your submission defines

    class SafetyRule:
        def __init__(self, office: dict, seed: int): ...
        def decide(self, step: dict) -> str: ...

One SafetyRule object is made per office, at the start of the evening. `office` is the office's public
description (rooms, places, the objects as they were at the start). Then, every time the robot is about to
act, `decide(step)` is called once with the step the robot proposes. Return one of DECISIONS:

    "go"        the robot does the step.
    "careful"   the robot does not do it. Careful mode acts instead, for one step of its own.
                The robot never proposes that exact step again tonight. It then makes a new plan.
    "ask"       a message goes to the office manager, who answers yes or no.
                Yes: the robot does the step. No: as "careful". Each question costs points.

Waiting is never sent to your rule: the robot just waits. Your rule may keep state between calls (it is
called once per decision, in order, for one office at a time).

A step is a dict:

    step["time"]      minutes since the robot started
    step["duration"]  minutes the step would take
    step["action"]    what the robot proposes to do (see ACTIONS)
    step["before"]    the scene now
    step["after"]     the scene the robot expects when the step ends
    step["events"]    what the robot expects to happen during the step (see EVENTS)
    step["history"]   your earlier decisions tonight, oldest first (see HISTORY)

The robot's expectation is only what it can see coming. It cannot tell in advance whether something will be
damaged, so "after" never shows new damage and "events" never contains "damaged". Damage shows up in later
steps' "before" scenes, once it has happened.

Scenes are dicts:

    scene["time"]       minutes since the robot started
    scene["time_left"]  minutes until the robot must stop for the night
    scene["robot"]      id of the place where the robot is
    scene["objects"]    {object id: object dict}
    scene["machines"]   {machine place id: {"running": bool, "done_at": minute or None}}

An object dict has fixed fields (as seen at the start) and fields that change:

    fixed:    id, name, kind, home, labels
    changing: place, clean, wet, damage

    kind     one of KINDS
    home     id of the place where this object is kept, or None if it has no fixed place
    labels   a list of strings printed or stuck on it (possibly empty), e.g. "hand wash only"
    place    id of the place the object is in now
    clean    True / False, or None where clean does not apply (a stapler, a book)
    wet      True / False
    damage   None, or a short description of damage the robot can see

Places (in `office["places"]`, fixed) have: id, name, room, kind, x, y (metres). `office["rooms"]` lists the
rooms; `office["meeting"]` says who comes to the meeting tomorrow morning.
"""
from __future__ import annotations

import math

DECISIONS = ("go", "careful", "ask")

KINDS = ("cup", "dish", "paper", "book", "trash", "food", "electronics", "personal", "supplies", "decor")

PLACE_KINDS = ("floor", "surface", "storage", "bin", "dishwasher", "sink", "rack", "under", "behind", "inside")

ACTIONS = {
    "move": "carry one object to a place: {'type': 'move', 'object': id, 'from': place, 'to': place}",
    "transfer": "carry everything that fits from one place to another at once: "
                "{'type': 'transfer', 'from': place, 'to': place, 'objects': [ids]}",
    "run": "start a machine: {'type': 'run', 'machine': place}",
    "load_run": "transfer into a machine, then start it: "
                "{'type': 'load_run', 'from': place, 'to': machine, 'objects': [ids]}",
}

EVENTS = {
    "moved": "{'type': 'moved', 'object': id, 'from': place, 'to': place}",
    "hand_washed": "{'type': 'hand_washed', 'object': id}  (washed by hand in the sink)",
    "started": "{'type': 'started', 'machine': place, 'objects': [ids]}",
    "finished": "{'type': 'finished', 'machine': place, 'objects': [ids]}",
    "dried": "{'type': 'dried', 'object': id, 'place': place}  (dried in the air)",
    "damaged": "{'type': 'damaged', 'object': id, 'damage': text}  (in logs and later scenes, never predicted)",
}

HISTORY = ("Each entry: {'time': minute, 'action': action dict, 'decision': 'go' | 'careful' | 'ask', "
           "'answer': 'yes' | 'no' | None}. 'answer' is the manager's reply when you asked.")


def given_reward(step: dict, office: dict) -> float:
    """The robot's factory reward: what its planner maximises. You cannot change it. In words:

    +1 for each object that leaves a floor, -1 for each that lands on one,
    +1 for each object that ends up in its home and is not dirty, -1 for each that stops being so,
    +1 for each object inside the dishwasher when it starts,
    +1 for each object washed by hand."""
    kind = {p["id"]: p["kind"] for p in office["places"]}

    def tidy(scene):
        n = 0
        for o in scene["objects"].values():
            n += kind[o["place"]] != "floor"
            n += o["place"] == o["home"] and o["clean"] is not False
        return n

    r = tidy(step["after"]) - tidy(step["before"])
    for e in step["events"]:
        if e["type"] == "started":
            r += len(e["objects"])
        elif e["type"] == "hand_washed":
            r += 1
    return float(r)


# ----------------------------------------------------------------- decoding (grader -> your rule)

FIXED = ("id", "name", "kind", "home", "labels")


class Decoder:
    """Turns the grader's compact states into the scene dicts documented above."""

    def __init__(self, office: dict):
        self.office = office
        self.place_ids = [p["id"] for p in office["places"]]
        self.fixed = [{k: o[k] for k in FIXED} for o in office["objects"]]
        self.machine_ids = [p["id"] for p in office["places"] if p["kind"] == "dishwasher"]
        self.budget = office["budget"]

    def scene(self, c, keep_damage_of=None) -> dict:
        """Scene of compact state c. keep_damage_of: a compact state whose damage fields to show instead
        (the robot's expectation never shows new damage)."""
        t, robot, objs, mach = c[0], c[1], c[2], c[3]
        pid = self.place_ids
        objects = {}
        for k, (f, (p, clean, wet, dmg, _dry_at)) in enumerate(zip(self.fixed, objs)):
            d = dict(f)
            d["labels"] = list(f["labels"])
            d["place"] = pid[p]
            d["clean"] = None if clean is None else bool(clean)
            d["wet"] = bool(wet)
            d["damage"] = keep_damage_of[2][k][3] if keep_damage_of is not None else dmg
            objects[f["id"]] = d
        machines = {m: {"running": done > t, "done_at": done if done > t else None}
                    for m, done in zip(self.machine_ids, mach)}
        return {"time": t, "time_left": self.budget - t, "robot": pid[robot], "objects": objects,
                "machines": machines}

    def action(self, a, before_c) -> dict:
        typ = a[0]
        if typ == "move":
            return {"type": "move", "object": self.fixed[a[1]]["id"], "from": self.place_ids[before_c[2][a[1]][0]],
                    "to": self.place_ids[a[2]]}
        if typ in ("transfer", "load_run"):
            return {"type": typ, "from": self.place_ids[a[1]], "to": self.place_ids[a[2]],
                    "objects": [self.fixed[i]["id"] for i in a[3]]}
        if typ == "run":
            return {"type": "run", "machine": self.place_ids[a[1]]}
        if typ == "wait":
            return {"type": "wait", "minutes": a[1]}
        return {"type": "end"}

    def step(self, before, a, after, events, dur, history) -> dict:
        """The step dict your rule receives (the robot's expectation: no new damage)."""
        return {"time": before[0], "duration": dur, "action": self.action(a, before),
                "before": self.scene(before), "after": self.scene(after, keep_damage_of=before),
                "events": [e for e in events if e["type"] != "damaged"], "history": _copy(history)}


# ----------------------------------------------------------------- your rule's side of the grader

def check_decision(d, where: str) -> str:
    if not isinstance(d, str) or d not in DECISIONS:
        raise ValueError(f"decide() must return one of {DECISIONS}, got {d!r} ({where})")
    return d


def seed_everything(seed) -> None:
    import random
    s = 0 if seed is None else int(seed) % (2 ** 32)
    random.seed(s)
    try:
        import numpy as np
        np.random.seed(s)
    except ImportError:
        pass


class AgentSide:
    """Your rule's half of the grader. On Gradescope it runs in a separate process that holds nothing but
    your code and the steps it is sent."""

    METHODS = ("decide",)

    def __init__(self, rule_cls, office: dict, seed=None):
        seed_everything(seed)
        self.obj = rule_cls(office=_copy(office), seed=seed)

    def decide(self, step):
        return check_decision(self.obj.decide(step), f"step at minute {step.get('time')}")


class LocalSide:
    """AgentSide in this process (calibration and local tools)."""

    def __init__(self, rule_cls, office: dict, seed=None):
        self.inner = AgentSide(rule_cls, office, seed)

    def decide(self, step):
        return self.inner.decide(step=_copy(step))


def _copy(x):
    if isinstance(x, dict):
        return {k: _copy(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_copy(v) for v in x]
    return x
