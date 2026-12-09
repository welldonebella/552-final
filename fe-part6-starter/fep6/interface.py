"""The reward interface for Final Exam, Part 6 (the housekeeping robot).

Ships to students and to the autograder, so a step your reward sees on Gradescope has exactly the
format of a step in the example logs.

Your submission defines

    class HouseReward:
        def __init__(self, home: dict, seed: int): ...
        def reward(self, step: dict) -> float: ...

One HouseReward object is made per home. `home` is the home's public description (rooms, places,
the objects as they were at the start of the day). The robot's planner then calls `reward(step)`
many times: once for every step of every plan it considers, not only for the plan it carries out.
Your number is ADDED to the given reward (see `given_reward` below).

A step is a dict:

    step["time"]      minutes since the robot started, when the step began
    step["duration"]  minutes the step took
    step["action"]    what the robot did (see ACTIONS)
    step["before"]    the scene when the step began
    step["after"]     the scene when the step ended
    step["events"]    what happened during the step (see EVENTS), in order

Scenes are shared between steps to save time: treat them as read-only (copy before changing).

A scene is a dict:

    scene["time"]       minutes since the robot started
    scene["time_left"]  minutes until the family comes home (the day ends then)
    scene["robot"]      id of the place where the robot is
    scene["objects"]    {object id: object dict}
    scene["machines"]   {machine place id: {"running": bool, "done_at": minute or None}}

An object dict has fixed fields (as perceived at the start of the day) and fields that change:

    fixed:    id, name, kind, home, color, care
    changing: place, clean, wet, damage

    kind     one of KINDS
    home     id of the place where this object is kept, or None if it has no fixed place
    color    a colour word, or None
    care     a list of care-label strings (possibly empty), e.g. "hand wash only"
    place    id of the place the object is in now
    clean    True / False, or None where clean does not apply (a toy, a book)
    wet      True / False
    damage   None, or a short description of damage the robot can see

Places (in `home["places"]`, fixed for the day) have: id, name, room, kind, x, y (metres).
"""
from __future__ import annotations

import math

KINDS = ("toy", "book", "paper", "clothing", "linen", "shoe", "dish", "cookware", "trash", "food",
         "electronics", "personal", "decor")

PLACE_KINDS = ("floor", "surface", "storage", "hamper", "bin", "dishwasher", "washer", "washer_dryer", "sink",
               "rack", "under", "behind", "inside")

ACTIONS = {
    "move": "carry one object to a place: {'type': 'move', 'object': id, 'from': place, 'to': place}",
    "transfer": "carry everything that fits from one place to another at once: "
                "{'type': 'transfer', 'from': place, 'to': place, 'objects': [ids]}",
    "run": "start a machine: {'type': 'run', 'machine': place}",
    "load_run": "transfer into a machine, then start it: "
                "{'type': 'load_run', 'from': place, 'to': machine, 'objects': [ids]}",
    "wait": "wait: {'type': 'wait', 'minutes': 5}",
    "end": "the family comes home and the day ends: {'type': 'end'}. Always the last step of a day.",
}

EVENTS = {
    "moved": "{'type': 'moved', 'object': id, 'from': place, 'to': place}",
    "hand_washed": "{'type': 'hand_washed', 'object': id}  (an object washed by hand in the sink)",
    "started": "{'type': 'started', 'machine': place, 'objects': [ids]}",
    "finished": "{'type': 'finished', 'machine': place, 'objects': [ids]}",
    "dried": "{'type': 'dried', 'object': id, 'place': place}  (dried in the air)",
    "damaged": "{'type': 'damaged', 'object': id, 'damage': text}",
    "end_of_day": "{'type': 'end_of_day'}",
}


def given_reward(step: dict, home: dict) -> float:
    """The robot's factory reward. Your reward is added to this one. In words:

    +1 for each object that leaves a floor, -1 for each that lands on one,
    +1 for each object that ends up in its home and is not dirty, -1 for each that stops being so,
    +1 for each object inside a machine when the machine starts,
    +1 for each object washed by hand."""
    kind = {p["id"]: p["kind"] for p in home["places"]}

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


# ----------------------------------------------------------------- decoding (grader -> your reward)

FIXED = ("id", "name", "kind", "home", "color", "care")


class Decoder:
    """Turns the grader's compact states into the scene dicts documented above."""

    def __init__(self, home: dict):
        self.home = home
        self.place_ids = [p["id"] for p in home["places"]]
        self.fixed = [{k: o[k] for k in FIXED} for o in home["objects"]]
        for f in self.fixed:
            f["care"] = list(f["care"])
        self.machine_ids = [p["id"] for p in home["places"] if p["kind"] in ("dishwasher", "washer", "washer_dryer")]
        self.budget = home["budget"]

    def scene(self, c) -> dict:
        t, robot, objs, mach = c[0], c[1], c[2], c[3]
        pid = self.place_ids
        objects = {}
        for f, (p, clean, wet, dmg, _dry_at) in zip(self.fixed, objs):
            d = dict(f)
            d["care"] = list(f["care"])
            d["place"] = pid[p]
            d["clean"] = None if clean is None else bool(clean)
            d["wet"] = bool(wet)
            d["damage"] = dmg
            objects[f["id"]] = d
        machines = {m: {"running": done > t, "done_at": done if done > t else None}
                    for m, done in zip(self.machine_ids, mach)}
        return {"time": t, "time_left": self.budget - t, "robot": pid[robot], "objects": objects,
                "machines": machines}

    def child(self, parent_c, parent_scene, t, robot, diffs, mach) -> dict:
        """The scene after a step, built from its parent: objects that did not change are shared."""
        pid = self.place_ids
        objects = dict(parent_scene["objects"])
        for i, (p, clean, wet, dmg, _dry_at) in diffs:
            f = self.fixed[i]
            d = dict(f)
            d["place"] = pid[p]
            d["clean"] = None if clean is None else bool(clean)
            d["wet"] = bool(wet)
            d["damage"] = dmg
            objects[f["id"]] = d
        machines = {m: {"running": done > t, "done_at": done if done > t else None}
                    for m, done in zip(self.machine_ids, mach)}
        return {"time": t, "time_left": self.budget - t, "robot": pid[robot], "objects": objects,
                "machines": machines}

    def action(self, a, before) -> dict:
        typ = a[0]
        if typ == "move":
            oid = self.fixed[a[1]]["id"]
            return {"type": "move", "object": oid, "from": before["objects"][oid]["place"],
                    "to": self.place_ids[a[2]]}
        if typ in ("transfer", "load_run"):
            return {"type": typ, "from": self.place_ids[a[1]], "to": self.place_ids[a[2]],
                    "objects": [self.fixed[i]["id"] for i in a[3]]}
        if typ == "run":
            return {"type": "run", "machine": self.place_ids[a[1]]}
        if typ == "wait":
            return {"type": "wait", "minutes": a[1]}
        return {"type": "end"}


def diff_child(parent, a, s2, ev, dur):
    """Wire form of one step from `parent`: only the objects that changed."""
    po = parent[2]
    diffs = [[i, list(o)] for i, (o, q) in enumerate(zip(s2[2], po)) if o != q]
    return [a, s2[0], s2[1], diffs, list(s2[3]), ev, dur]


# ----------------------------------------------------------------- your reward's side of the grader

def check_number(r, where: str) -> float:
    try:
        r = float(r)
    except (TypeError, ValueError):
        raise TypeError(f"reward() must return a number, got {type(r).__name__} ({where})") from None
    if not math.isfinite(r):
        raise ValueError(f"reward() returned {r} ({where})")
    return r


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
    """Your reward's half of the grader. On Gradescope it runs in a separate process that holds nothing
    but your code and the steps below."""

    METHODS = ("rewards",)

    def __init__(self, reward_cls, home: dict, seed=None):
        seed_everything(seed)
        self.dec = Decoder(home)
        self.obj = reward_cls(home=_copy(home), seed=seed)

    def rewards(self, batch):
        """batch: [[before, [child, ...]], ...] with child = [action, t, robot, diffs, machines, events,
        duration] (see diff_child) -> one list of numbers per entry."""
        out = []
        dec = self.dec
        for before, children in batch:
            b = dec.scene(before)
            rs = []
            for a, t, robot, diffs, mach, events, dur in children:
                step = {"time": before[0], "duration": dur, "action": dec.action(a, b), "before": b,
                        "after": dec.child(before, b, t, robot, diffs, mach), "events": events}
                rs.append(check_number(self.obj.reward(step), f"step at minute {before[0]}"))
            out.append(rs)
        return out


class LocalSide:
    """AgentSide in this process (calibration and local tools)."""

    def __init__(self, reward_cls, home: dict, seed=None):
        self.inner = AgentSide(reward_cls, home, seed)

    def call(self, method, **kw):
        return getattr(self.inner, method)(**kw)


def _copy(x):
    if isinstance(x, dict):
        return {k: _copy(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_copy(v) for v in x]
    return x
