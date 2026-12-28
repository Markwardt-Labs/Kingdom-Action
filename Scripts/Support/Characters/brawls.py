"""Clips that all common soldiers of the dark army share: how they are thrown back, reel, and fall. Each brings the places of its own hands.

Supports build.py and is not run directly. Works with the poses of act.py and the fighter of fights.py. Lengths are shares of the body's height.
"""
import math

import numpy as np

from act import change
from act import mix as mixed
from fights import nudge, shake
from moves import wave


def weapon(at, along, edge=(0, 0, 1), on="world", pole=(-0.7, -0.5, -0.5)):
    """The goal of what the right fist holds."""
    return dict(at=tuple(at), along=tuple(along), edge=tuple(edge), on=on, right_pole=tuple(pole))


def planted(left, right, spread=(20, -20), knees=0.3, pitch=(0, 0), lift=(0, 0)):
    """Both feet: (x, z) places, the ways they point, and how far the knees stand apart."""
    return dict(left_foot=dict(at=left, yaw=spread[0], pitch=pitch[0], lift=lift[0], pole=(knees, 0, 1)), right_foot=dict(at=right, yaw=spread[1], pitch=pitch[1], lift=lift[1], pole=(-knees, 0, 1)))


def told(f, pose, on="chest"):
    """The same pose with the hands told from the chest, so that they move with the body."""
    return f.settled(f.over(pose, on))


def mix(f, a, b, t):
    """Between two poses whose hands may be told in different spaces."""
    return mixed(told(f, a), told(f, b), t)


def hits(f, ready, length=0.4, force=1.0, left=None, right=None):
    """HitA and HitB: the body is thrown back by a blow from its left and from its right, and catches itself."""
    left, right = left or {}, right or {}
    for name, s in (("HitA", 1), ("HitB", -1)):
        far = nudge(ready, hips=(-0.026 * s * force, -0.022 * force, -0.062 * force), turn=(-15 * s * force, -13 * force, -7 * s * force), spine=(-17 * s * force, -26 * force, -10 * s * force), look=(-26 * s, -16 * force, -14 * s), shoulders=(10, 10),
                    shaft=(-0.03 - 0.02 * s, 0.05, 0.05 + 0.03 * s))
        far = change(far, left=dict(at=tuple(np.asarray(ready["left"]["at"]) + (0.05 - 0.02 * s, 0.06, 0.03 - 0.03 * s))), left_foot=dict(pitch=-15 * force))
        far = change(far, left=left.get(name, {}), **right.get(name, {}))
        slack = nudge(far, hips=(-0.006 * s, -0.014, -0.012), spine=(0, 9, 0), look=(8 * s, 16, 6 * s))
        f.flail(name, [(0, ready), (0.07, far, "snap"), (0.15, slack, "flow"), (0.27, nudge(ready, hips=(0, -0.022, 0.012), spine=(0, 7, 0), look=(0, 6, 0)), "flow"), (length, ready)], hips=0, spine=0, look=-0.012,
               tune=lambda t, q: nudge(q, spine=(shake(t, 0.07, 2.5), 0, 0)))


def reels(f, dazed, length=1.0, size=1.0, more=None):
    """Stagger: the body sways in a circle on knees that give way, the head rolls after it."""
    def run(t, q):
        a, b = wave(t, length), wave(t, length, 0.25)
        q = nudge(q, hips=(0.024 * a * size, -0.012 * wave(t, length, 0.1, 2) * size, 0.018 * b * size), turn=(4 * a, 3 * b, 5 * a * size), spine=(6 * wave(t, length, -0.08), 7 * wave(t, length, 0.17) * size, 8 * wave(t, length, -0.08) * size),
                  look=(10 * wave(t, length, -0.15), 9 * wave(t, length, 0.1), 16 * wave(t, length, -0.18) * size), shaft=(0.012 * wave(t, length, -0.12), 0, 0.022 * wave(t, length, 0.1)), left=(0.014 * wave(t, length, -0.12), 0, 0.024 * wave(t, length, 0.12)))
        return more(t, q) if more else q
    f.loop("Stagger", length, dazed, tune=run)


def flat_back(f, ready, z=-0.30, yaw=0, hands=None, knees=(0.10, 0.0), look=(38, -80, 0), height=0.004):
    """Lying on the back, one knee drawn up, the head on its side."""
    hands = hands or {}
    leg = 0.42
    q = change(ready, hips=(0.0, -0.40, z), turn=(yaw, -89, 0), spine=(0, 3, 0), look=look, shoulders=(4, 4),
               left_foot=dict(at=(0.115, z + leg - 0.16), lift=0.0, yaw=24, pitch=-8, roll=0, pole=(0.45, 0.4, 1)), right_foot=dict(at=(-0.105, z + leg + 0.02), lift=0.0, yaw=-38, pitch=-72, roll=0, pole=(-0.9, 1.6, 0.4)))
    q = change(q, **hands)
    return f.lying(q, height)


def flat_front(f, ready, z=0.2, yaw=0, hands=None, look=(62, 80, 0), height=0.004, way=1, tip=88):
    """Lying on the belly, face to one side. Way is -1 for a body that has turned its back."""
    hands = hands or {}
    q = change(ready, hips=(0.0, -0.42, z), turn=(yaw, tip, 0), spine=(0, 0, 0), look=(yaw + look[0], look[1], look[2]), shoulders=(6, 6),
               left_foot=dict(at=(0.120 * way, z - 0.645 * way), lift=0.034, yaw=yaw - 14, pitch=148, toes=140, roll=0, pole=(0.25, -1, 0.1)), right_foot=dict(at=(-0.200 * way, z - 0.615 * way), lift=0.034, yaw=yaw + 34, pitch=146, toes=140, roll=0, pole=(-0.9, -1, 0.1)))
    q = change(q, **hands)
    return f.lying(q, height)


def fall_back(f, ready, name="DieA", length=1.3, flung=None, falling=None, lying=None, z=-0.30, bounce=1.0, more=None, look=(38, -80, 0)):
    """Thrown off the feet onto the back: seat first, then the shoulders, then the legs."""
    flung, falling, lying = flung or {}, falling or {}, lying or {}
    a, b = ready["left_foot"]["at"], ready["right_foot"]["at"]
    hit = change(nudge(ready, hips=(-0.01, 0.0, -0.06), turn=(-6, -26, 0), spine=(-8, -34, -4), look=(-6, -42, -8), shoulders=(12, 12)), left_foot=dict(pitch=-24, lift=0.02), **flung)
    tip = change(hit, hips=(-0.005, -0.16, z * 0.62), turn=(0, -46, 0), spine=(0, -4, 0), look=(4, -20, 0), left_foot=dict(at=(a[0], a[1] + 0.03), pitch=-34, lift=0.05, pole=(0.3, 0, 1)), right_foot=dict(at=(b[0], b[1] + 0.02), pitch=-10, pole=(-0.4, 0, 1)), **falling)
    down = flat_back(f, ready, z, hands=lying, look=look)
    seat = change(mix(f, tip, down, 0.55), hips=(0, down["hips"][1] + 0.012, z * 0.96), turn=(0, -58, 0), spine=(0, 14, 0), look=(6, -34, 0), left_foot=dict(at=(0.11, z + 0.36), lift=0.16, pitch=-36, yaw=18, pole=(0.35, 0.3, 1)), right_foot=dict(at=(-0.10, z + 0.40), lift=0.11, pitch=-34, yaw=-20, pole=(-0.45, 0.3, 1)))
    flat = change(down, spine=(0, -4, 0), look=(10, -96, 0), left_foot=dict(at=(0.115, z + 0.36), lift=0.17 * bounce, pitch=-50, pole=(0.35, 0.6, 1)), right_foot=dict(at=(-0.11, z + 0.40), lift=0.10 * bounce, pitch=-52, pole=(-0.5, 0.8, 1)))
    flat = change(flat, hips=(0, down["hips"][1] + 0.022, z * 1.0))
    late = change(down, look=(look[0] * 0.4, look[1], 0), right_foot=dict(lift=0.012))
    keys = [(0, ready), (0.09, hit, "snap"), (0.33, tip, "flow"), (0.50, seat, "flow"), (0.63, flat, "flow"), (0.90, late, "flow"), (length, down)]
    f.flail(name, keys, hips=0, spine=0, look=0, floor=("trunk", "arms", "legs"), free=0.33, tune=lambda t, q: nudge(more(t, q) if more else q, spine=(0, shake(t, 0.62, 2.5), 0)))


def spin_down(f, ready, name="DieB", length=1.5, flung=None, wheeling=None, falling=None, lying=None, z=-0.20, look=(62, 80, 0), more=None, tip=88):
    """Spun round by the blow, a last stumble, and down on the face with the back to the one who struck."""
    flung, wheeling, falling, lying = flung or {}, wheeling or {}, falling or {}, lying or {}
    a, b = ready["left_foot"], ready["right_foot"]
    (lx, lz), (rx, rz) = a["at"], b["at"]
    hit = change(nudge(ready, hips=(-0.02, -0.01, -0.03), turn=(34, -8, -6), spine=(38, -16, -8), look=(30, -10, -12), shoulders=(10, 10)), **flung)
    spin = change(hit, hips=(-0.03, -0.055, -0.07), turn=(105, 4, 5), spine=(24, 6, 6), look=(116, 0, 10), left_foot=dict(at=(lx - 0.02, lz - 0.03), yaw=60, pitch=22), right_foot=dict(at=(rx + 0.02, rz - 0.13), yaw=74, pitch=0, pole=(0, 0, 1)), **wheeling)
    turned = change(spin, hips=(-0.02, -0.10, -0.14), turn=(166, 24, 2), spine=(8, 26, 0), look=(172, 24, 4), left_foot=dict(at=(-0.075, -0.20), yaw=164, pitch=0, pole=(0, 0, 1)), right_foot=dict(at=(0.085, -0.06), yaw=168, pitch=34, pole=(0, 0, 1)), **falling)
    down = flat_front(f, ready, z - 0.14, 180, lying, look, way=-1, tip=tip)
    diving = change(mix(f, turned, down, 0.5), hips=(-0.01, down["hips"][1] * 0.62, z * 0.95), turn=(176, 62, 0), spine=(4, 4, 0), look=(182, 34, 6), left_foot=dict(at=(-0.08, -0.12), yaw=174, pitch=58, toes=10, lift=0.0, pole=(0, -0.4, 1)), right_foot=dict(at=(0.09, -0.02), yaw=176, pitch=74, toes=30, lift=0.05, pole=(0, -0.4, 1)))
    slap = change(down, hips=(0, down["hips"][1] + 0.012, down["hips"][2] + 0.02), spine=(0, -10, 0), look=(196, 58, 0), left_foot=dict(lift=0.15, pitch=128, toes=118), right_foot=dict(lift=0.21, pitch=124, toes=112))
    keys = [(0, ready), (0.09, hit, "snap"), (0.27, spin, "flow"), (0.46, turned, "flow"), (0.66, diving, "flow"), (0.78, slap, "flow"), (1.05, change(down, look=(198, 78, 0)), "flow"), (length, down)]
    steps = [("right_foot", 0.10, 0.27, (rx, rz), (rx + 0.02, rz - 0.13), b["yaw"], 74, 0.05), ("left_foot", 0.26, 0.45, (lx - 0.02, lz - 0.03), (-0.075, -0.20), 60, 164, 0.06)]
    f.flail(name, keys, hips=0.0, spine=0.0, look=0.0, floor=lambda time: ("trunk", "arms", "legs") if time > 0.4 else (), free=0.46, tune=lambda t, q: carried(more(t, q) if more else q, t, steps))


def carried(pose, time, steps):
    """Lifts the feet while they are on their way in keys that already carry them from place to place."""
    for foot, start, end, *_, high in steps:
        if start < time < end:
            up = math.sin(math.pi * (time - start) / (end - start))
            pose = {**pose, foot: {**pose[foot], "lift": pose[foot].get("lift", 0) + high * up}}
    return pose


def kneel_down(f, ready, name="DieC", length=1.8, flung=None, slack=None, swaying=None, lying=None, side=1, look=(-58, 82, 0), more=None, height=0.004, z=0.02, tip=88):
    """Down on both knees, a last sway with an empty look, and over like a sack."""
    flung, slack, swaying, lying = flung or {}, slack or {}, swaying or {}, lying or {}
    knee = 0.20
    hit = change(nudge(ready, hips=(0, -0.03, -0.045), turn=(-ready["turn"][0] * 0.6, -4, 0), spine=(0, 6, 0), look=(0, 18, 4)), **flung)
    feet = dict(left_foot=dict(at=(0.085, -knee), lift=0.0, yaw=8, pitch=80, pole=(0.25, -0.6, 1)), right_foot=dict(at=(-0.085, -knee - 0.02), lift=0.0, yaw=-8, pitch=80, pole=(-0.25, -0.6, 1)))
    rest = f.who.t
    # The thighs stand upright on the knees.
    from act import I
    shin, thigh, ankle = (np.linalg.norm(rest[I["LeftLowerLeg"]] - rest[I["LeftFoot"]]) / f.tall, np.linalg.norm(rest[I["LeftUpperLeg"]] - rest[I["LeftLowerLeg"]]) / f.tall, rest[I["LeftFoot"]][1] / f.tall)
    hip = rest[I["LeftUpperLeg"]][1] / f.tall
    drop = thigh * 0.93 + ankle * 1.15 - hip
    knees = change(ready, hips=(0.0, drop, -0.01), turn=(4, 4, 0), spine=(0, 20, 0), look=(0, 26, 4), shoulders=(-4, -4), **feet)
    knees = change(knees, **slack)
    sway = change(change(knees, hips=(0.012 * side, drop - 0.004, -0.028), turn=(6, -6, 3 * side), spine=(4, -10, 4 * side), look=(6, -26, 10 * side)), **swaying)
    down = flat_front(f, ready, z, 0, lying, look, height, tip=tip)
    over = change(mix(f, sway, down, 0.5), hips=(0.0, drop * 0.9 - 0.03, 0.03), turn=(2, 44, 0), spine=(0, 6, 0), look=(0, 20, 6 * side), left_foot=dict(at=(0.085, -0.24), lift=0.0, yaw=10, pitch=80, toes=0, pole=(0.25, -0.8, 1)), right_foot=dict(at=(-0.09, -0.25), lift=0.0, yaw=-12, pitch=80, toes=0, pole=(-0.3, -0.8, 1)))
    slap = change(down, hips=(0, down["hips"][1] + 0.016, down["hips"][2]), spine=(0, -8, 0), look=(look[0] * 0.3, 60, 0), left_foot=dict(lift=0.10, pitch=130, toes=120), right_foot=dict(lift=0.14, pitch=126, toes=114))
    bend = change(mix(f, hit, knees, 0.6), left_foot=dict(at=(0.095, -0.06), yaw=12, pitch=40, lift=0.0, pole=(0.3, 0, 1)), right_foot=dict(at=(-0.09, -0.14), yaw=-10, pitch=52, lift=0.0, pole=(-0.3, 0, 1)))
    t = length / 1.8
    keys = [(0, ready), (0.09, hit, "snap"), (0.27, bend, "flow"), (0.42, change(knees, hips=(0, drop - 0.010, 0.0), spine=(0, 30, 0), look=(0, 40, 4)), "snap"), (0.62 * t, knees, "flow"), (0.95 * t, sway, "hold"), (1.22 * t, over, "flow"), (1.36 * t, slap, "flow"), (1.55 * t, change(down, look=(look[0] * 0.7, look[1], 0)), "flow"), (length, down)]
    f.flail(name, keys, hips=0, spine=0, look=0, floor=lambda time: ("trunk", "arms", "legs") if time > 0.5 else ("knees",), free=0.27, tune=lambda t, q: nudge(more(t, q) if more else q, spine=(0, shake(t, 0.42, 4), 0)))
