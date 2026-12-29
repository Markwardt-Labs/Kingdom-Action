"""Helps to write clips: hands told by where their palm looks, steps of a foot, and moments of one pose laid over another.

Supports build.py and is not run directly. Works with the poses of act.py.
"""
import math

import numpy as np

from act import change
from surface import smoothstep, unit


def hand(side, at, fingers, palm, pole=None, grip=0.15, on="chest", **more):
    """A goal for a free hand: where the wrist is, where the fingers point and where the palm looks."""
    s = 1 if side == "Left" else -1
    f = unit(np.asarray(fingers, float))
    n = np.asarray(palm, float)
    n = unit(n - f * (n @ f))
    thumb = np.cross(n, f) * s
    return dict(at=tuple(at), fingers=tuple(f), thumb=tuple(thumb), pole=tuple(pole or (0.6 * s, -0.8, -0.35)), grip=grip, on=on, **{**dict(hips=0.0, head=0.0), **more})


def bump(time, start, end, rise=0.3):
    """Goes from 0 to 1 and back between two times."""
    long = end - start
    return float(smoothstep(start, start + long * rise, time) * smoothstep(end, end - long * rise, time))


def step(time, start, end, high=0.045):
    """How far a foot has gone (0 to 1) and how high it is lifted while it steps between two times."""
    t = float(np.clip((time - start) / (end - start), 0, 1))
    return float(smoothstep(0, 1, t)), high * math.sin(math.pi * t)


def stepping(way, steps):
    """A tune that carries feet from place to place: steps are (foot, start, end, (x, z), (x, z), yaw, yaw) with foot "left_foot" or "right_foot"."""
    def run(time, pose):
        out = way(time, pose) if way else pose
        for foot, start, end, a, b, turn_a, turn_b in steps:
            t, lift = step(time, start, end)
            if time < start:
                continue
            goal = dict(out.get(foot, {}))
            goal.update(at=tuple(np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t), yaw=turn_a * (1 - t) + turn_b * t)
            if lift > 1e-4:
                goal["lift"] = lift
                goal["pitch"] = goal.get("pitch", 0) * (1 - math.sin(math.pi * t)) + 18 * math.sin(math.pi * t)
            out = change({k: v for k, v in out.items() if k != foot}, **{foot: goal})
        return out
    return run


def rolled(actor, keys):
    """Keys whose fists keep turning the short way around the shaft: every key gets the roll of its own that looks best there, so that nothing flips on the way between them."""
    from moves import angle_about, two_hands
    out, last = [], {}
    for key in keys:
        pose = key[1]
        if "shaft" in pose:
            full = two_hands(actor, pose)
            along = unit(np.asarray(pose["shaft"]["along"], float))
            edge = np.asarray(pose["shaft"].get("edge", (0, 0, 1)), float)
            edge = unit(edge - along * (edge @ along))
            more = {}
            for side in ("right", "left"):
                if side == "left" and pose["shaft"].get("left") is None:
                    continue
                roll = pose["shaft"].get(f"{side}_roll")
                if roll is None:
                    roll = angle_about(along, edge, np.asarray(full[side]["fingers"], float))
                if side in last:
                    roll += 360 * round((last[side] - roll) / 360)
                last[side] = more[f"{side}_roll"] = roll
            pose = change(pose, shaft=more)
        out.append((key[0], pose, *key[2:]))
    return out
