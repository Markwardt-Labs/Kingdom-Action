"""Clips of the soldiers of the dark army who come over a wall and out of the air: climbing, mounting an edge, jumping down from it, falling, and being swept away.

Supports build.py and is not run directly. Works with the poses of act.py, the fighter of fights.py and the arms of limbs.py.
The wall is 0.35 m ahead of whoever climbs it, and the game moves the body in the way told here, so that hands and feet stay where they hold.
"""
import math

import numpy as np

from act import Keys, change
from fights import nudge, shake
from gestures import bump, hand
from limbs import legs
from moves import wave
from surface import smoothstep, unit

wall = 0.35
# How fast the game has to lift somebody who climbs, in meters a second.
climbing = 0.80
# Whoever mounts an edge goes this far up and ahead, in meters.
rise, ahead = 1.50, 0.42


def way_up(time):
    """How far below and behind its end the body is while it mounts an edge, in meters: what the game has to do with it."""
    return rise * (1 - float(smoothstep(0.10, 0.50, time))), ahead * (1 - float(smoothstep(0.32, 0.62, time)))


def holds(f, fist):
    """Both hands on a wall: the right one hooks what it holds over something, the left one claws or, with a fist, does the same. Places are meters."""
    tall = f.tall

    def right(x, y, z):
        return dict(at=(x / tall, y / tall, (z - 0.085) / tall), fingers=(0.10, 0.25, 0.96), thumb=(0.20, 0.96, -0.25), pole=(-0.75, -0.75, -0.25), grip=1.0, on="world", lead="thumb", hips=0.0, head=0.0)

    def left(x, y, z):
        if fist:
            return dict(at=(x / tall, y / tall, (z - 0.085) / tall), fingers=(-0.10, 0.25, 0.96), thumb=(-0.20, 0.96, -0.25), pole=(0.75, -0.75, -0.25), grip=1.0, on="world", lead="thumb", hips=0.0, head=0.0)
        return dict(hand("Left", (x / tall, y / tall, (z - 0.060) / tall), (-0.10, 0.90, 0.42), (0.0, -0.42, 0.90), pole=(0.75, -0.75, -0.25), grip=0.45, on="world"), lead="fingers")
    return right, left


def climbs(f, arms, ready, beside, fist=False, wild=1.0):
    """Scale and Mount. Beside is the right arm while he crouches on the edge. Gives back that last pose."""
    tall = f.tall
    right, left = holds(f, fist)
    bare = {k: v for k, v in ready.items() if k not in ("shaft", "left", "right")}
    length = 0.9
    top = 1.10 * tall
    share = 0.60

    def going(phase):
        """How far a hand or a foot is below its highest place and how far off the wall, in meters: it holds for a part of the round and reaches up again in the rest."""
        phase = phase % 1.0
        drop = climbing * length * share
        if phase < share:
            return climbing * length * phase, 0.0
        t = (phase - share) / (1 - share)
        s = float(smoothstep(0, 1, t))
        # It leaves and meets the wall at the speed of the wall.
        return drop * (1 - s) + climbing * length * (1 - share) * t * (1 - t) * (1 - 2 * t), math.sin(math.pi * t)

    def scale(time):
        t = time / length
        (r, ro), (l, lo) = going(t), going(t + 0.5)
        (fr, fro), (fl, flo) = going(t + 0.58), going(t + 0.08)
        a = math.sin(2 * math.pi * (t - 0.05))
        q = change(bare, hips=(-0.026 * a * wild, -0.030 + 0.012 * math.cos(4 * math.pi * t), -0.018), turn=(9 * a, 9, 6 * a * wild), spine=(6 * a, 7, 5 * a * wild), look=(-7 * a, -34 + 4 * math.cos(4 * math.pi * t), -5 * a * wild), shoulders=(9 + 7 * a, 9 - 7 * a),
                   right=right(-0.21 - 0.05 * ro, top - r, wall - 0.13 * ro), left=left(0.21 + 0.05 * lo, top - l, wall - 0.13 * lo))
        for side, s, d, off in (("left_foot", 1, fl, flo), ("right_foot", -1, fr, fro)):
            q[side] = dict(at=((0.15 + 0.03 * off) * s / tall, (wall - 0.235 - 0.07 * off) / tall), lift=(0.60 - d) / tall, yaw=24 * s, pitch=26 + 16 * off, toes=2, roll=0, pole=(1.0 * s, 0.25, 0.55))
        return q
    f.add("Scale", length, scale)

    # The edge stays where it is while the body goes up and over it.
    edge = lambda time: (way_up(time)[0], way_up(time)[1] - ahead + wall)
    perched = dict(hips=(0.0, -0.285, -0.050), turn=(4, 36, 0), spine=(0, 26, 0), look=(0, -6, 6), shoulders=(8, 8))
    standing = dict(left_foot=dict(at=(0.090, 0.045), yaw=20, lift=0.0, pitch=14, pole=(0.7, 0, 1)), right_foot=dict(at=(-0.090, -0.020), yaw=-26, lift=0.0, pitch=26, pole=(-0.7, 0, 1)))
    hang = change(bare, hips=(0.0, -0.010, 0.0), turn=(0, 4, 0), spine=(0, 0, 0), look=(0, -40, 0), shoulders=(18, 18), left_foot=dict(at=(0.085, 0.040), lift=0.120, yaw=16, pitch=34, pole=(0.6, 0, 1)), right_foot=dict(at=(-0.080, 0.045), lift=0.010, yaw=-16, pitch=40, pole=(-0.6, 0, 1)))
    dip = change(hang, hips=(0.0, -0.045, -0.015), spine=(0, 6, 0), left_foot=dict(lift=0.180), right_foot=dict(lift=0.120))
    pulled = change(hang, hips=(0.012, -0.010, -0.040), turn=(-6, 34, -4), spine=(-4, 22, -4), look=(0, -20, 4), shoulders=(20, 20), left_foot=dict(at=(0.120, 0.060), lift=0.300, yaw=26, pitch=30, pole=(1.0, 0.2, 0.6)), right_foot=dict(at=(-0.070, -0.010), lift=0.060, pitch=54))
    over = change(hang, **{**perched, "hips": (0.010, -0.190, -0.030), "turn": (-4, 48, -3), "look": (0, 2, 0)}, left_foot=dict(at=(0.110, 0.060), lift=0.030, yaw=24, pitch=8, pole=(0.9, 0, 0.8)), right_foot=dict(at=(-0.080, -0.110), lift=0.110, yaw=-20, pitch=50, pole=(-0.5, 0, 1)))
    crouch = change(hang, **perched, **standing)
    body = Keys([(0, hang), (0.10, dip, "flow"), (0.34, pulled, "flow"), (0.50, over, "flow"), (0.66, crouch, "flow"), (0.80, nudge(crouch, look=(-24, 0, 6), hips=(0, -0.008, 0)), "flow"), (1.0, crouch)])

    down = np.array([-0.15, -0.12, 0.95])
    # What the arms do once the edge is behind him: the weapon beside the knee, the other hand on the stone before his feet.
    rested = arms(crouch, beside, None)
    rested["left"] = dict(at=(0.085, 0.062 if fist else 0.066, 0.165), fingers=tuple(down), thumb=(-0.95, 0.0, 0.15), pole=(0.9, 0.2, -0.5), grip=1.0 if fist else 0.12, on="world", hips=0.0, head=0.0)
    rested = f.loose([(0, rested)])[0][1]

    def mount(time):
        q = dict(body(time))
        up, on = edge(time)
        # The left hand lets go last: it turns over on the edge and presses down on it.
        flat = float(smoothstep(0.25, 0.42, time))
        hold = left(0.20, up + 0.01 + 0.10 * flat, on + 0.09)
        for k, end in (("fingers", down), ("thumb", np.array([-0.95, 0, -0.2])), ("pole", np.array([0.9, 0.3, -0.4]))):
            hold[k] = tuple(np.asarray(hold[k]) * (1 - flat) + end * flat)
        q["right"], q["left"] = right(-0.20, up + 0.03, on + 0.10), hold
        if time < 0.31:
            return q
        limbs = f.loose([(0, q)])[0][1]["limbs"]
        for name, end in rested["limbs"].items():
            t = float(smoothstep(0.31, 0.50, time) if name.startswith("Right") else smoothstep(0.54, 0.74, time))
            if name in limbs and not name.endswith(("Leg", "Foot", "Toes")):
                x, y = np.asarray(limbs[name]), np.asarray(end)
                limbs[name] = tuple(unit(x * (1 - t) + (y if x @ y >= 0 else -y) * t))
        return {**q, "limbs": {k: v for k, v in limbs.items() if not k.endswith(("Leg", "Foot", "Toes"))}, "slant": q.get("slant", 0.0) * (1 - t) + rested.get("slant", 0.0) * t}
    f.add("Mount", 1.0, mount)
    return {**crouch, "limbs": rested["limbs"], "slant": rested.get("slant", 0.0)}


def leaps(f, arms, ready, start, held):
    """JumpDown, from where Mount has ended: held says how the right arm brings its weapon, as a function from a name of a moment to an arm."""
    (lx, lz), (rx, rz) = ready["left_foot"]["at"], ready["right_foot"]["at"]
    foot = lambda x, z, yaw=0, lift=0.0, pitch=0, pole=(0, 0, 1): dict(at=(x, z), yaw=yaw, lift=lift, pitch=pitch, pole=pole)
    spring = arms(change(ready, hips=(0.0, 0.010, 0.040), turn=(0, 14, 0), spine=(0, -6, 0), look=(0, 26, 0), shoulders=(10, 12), left_foot=foot(0.090, 0.030, 14, 0.050, 40, (0.4, 0, 1)), right_foot=foot(-0.090, -0.070, -18, 0.055, 56, (-0.4, 0, 1))), held[0], held[1])
    air = arms(change(spring, hips=(0.0, 0.0, 0.020), turn=(4, 20, 0), spine=(0, 4, 0), look=(0, 30, 0), left_foot=foot(0.110, 0.110, 16, 0.170, 14, (0.6, 0.2, 1)), right_foot=foot(-0.110, -0.070, -20, 0.170, 46, (-0.6, 0.2, 1))), held[0], held[1])
    landed = arms(change(ready, hips=(0.0, -0.225, 0.0), turn=(10, 32, 0), spine=(-4, 30, 0), look=(0, 2, 0), shoulders=(2, 4), left_foot=foot(lx + 0.015, lz, 18, pole=(0.7, 0, 1)), right_foot=foot(rx - 0.015, rz, -40, 0, 22, (-0.7, 0, 1))), held[2], held[3])
    f.flail("JumpDown", [(0, start), (0.10, nudge(start, hips=(0, -0.020, 0.010)), "flow"), (0.20, spring, "snap"), (0.32, air, "flow"), (0.42, landed, "snap"), (0.50, nudge(landed, hips=(0, -0.012, 0), look=(0, -4, 0)), "flow"), (0.75, ready)], hips=0.0, spine=0.0, look=0.0, tune=lambda t, q: nudge(q, spine=(0, shake(t, 0.42, 3), 0)))


def falls(f, arms, ready, raised, landing, free_hand, flailing=1.0):
    """Plunge, PlungeLand and Swept. Raised is the right arm in the air, landing the same arm on the ground."""
    spread = change(ready, hips=(0.0, 0.060, 0.0), turn=(6, 44, 0), spine=(-4, -16, 0), look=(0, 44, 0), shoulders=(10, 14))
    left_air = dict(swing=70, out=78, turn=-10, bend=34, palm=60, flex=-10, grip=free_hand)
    thighs = dict(swing=26, out=34, turn=20, bend=66, point=36), dict(swing=-14, out=28, turn=16, bend=52, point=40)

    def fall(t, q):
        a, b, c = wave(t, 0.8), wave(t, 0.8, 0.25), wave(t, 0.8, 0.6)
        q = nudge(q, hips=(0.006 * b, 0.008 * a, 0), turn=(3 * b, 2 * a, 5 * c), spine=(3 * a, 2 * b, 3 * b), look=(4 * a, 0, 5 * b))
        q = arms(q, {**raised, "swing": raised["swing"] + 7 * a, "out": raised["out"] + 5 * b}, {**left_air, "swing": 70 + 16 * c, "out": 78 + 8 * b, "bend": 34 + 12 * a})
        l, r = thighs
        return legs(q, {**l, "swing": l["swing"] + 13 * b, "bend": l["bend"] - 14 * a}, {**r, "swing": r["swing"] - 13 * b, "bend": r["bend"] + 14 * c})
    f.add("Plunge", 0.8, spread, tune=fall)

    tall = f.tall
    foot = lambda x, z, yaw=0, lift=0.0, pitch=0, pole=(0, 0, 1): dict(at=(x, z), yaw=yaw, lift=lift, pitch=pitch, pole=pole)
    falling = legs(arms(change(spread, turn=(4, 30, 0), look=(0, 40, 0)), raised, dict(swing=62, out=30, turn=6, bend=30, palm=70, flex=-30, grip=free_hand)), dict(swing=40, out=20, turn=16, bend=56, point=10), dict(swing=20, out=20, turn=14, bend=62, point=20))
    three = change(ready, hips=(0.0, -0.265, -0.050), turn=(-6, 52, 0), spine=(-14, 26, -4), look=(0, 44, 0), shoulders=(10, 8), left_foot=foot(0.150, 0.030, 24, pole=(0.9, 0, 0.8)), right_foot=foot(-0.150, -0.110, -34, 0, 40, (-0.8, 0, 0.9)))
    three = arms(three, landing, None)
    if free_hand > 0.9:
        three["left"] = dict(at=(0.100, 0.062, 0.240), fingers=(0.05, -0.12, 0.98), thumb=(-0.98, 0.0, 0.10), pole=(0.9, 0.2, -0.5), grip=1.0, on="world", hips=0.0, head=0.0)
    else:
        three["left"] = dict(at=(0.100, 0.066, 0.235), fingers=(0.10, -0.10, 0.98), thumb=(-0.98, 0.0, 0.10), pole=(0.9, 0.2, -0.5), grip=0.12, on="world", hips=0.0, head=0.0)
    glare = change(three, look=(0, -14, 8), hips=(0.0, -0.255, -0.045))
    f.flail("PlungeLand", [(0, falling), (0.05, three, "snap"), (0.12, nudge(three, hips=(0, -0.018, 0), spine=(0, 8, 0), look=(0, 8, 0)), "flow"), (0.30, glare, "flow"), (0.44, nudge(glare, look=(0, -2, 0))), (0.80, ready)], hips=0, spine=0, look=0, free=[(0, 0.05)], tune=lambda t, q: nudge(q, spine=(0, shake(t, 0.05, 5), 0)))

    # Somebody whom nothing holds any more.
    lost = change(ready, hips=(0.0, 0.060, 0.0), turn=(0, -26, 0), spine=(0, -18, 0), look=(0, -30, 0), shoulders=(12, 12))

    def tumble(t, q):
        w = lambda phase, times=1: wave(t, 1.0, phase, times) * flailing
        q = nudge(q, hips=(0.010 * w(0.2), 0.010 * w(0.0, 2), 0), turn=(9 * w(0.1), 12 * w(0.35), 14 * w(0.0)), spine=(12 * w(0.55), 9 * w(0.2, 2), 9 * w(0.8)), look=(16 * w(0.4), 12 * w(0.15, 2), 14 * w(0.7)))
        q = arms(q, dict(swing=96 + 52 * w(0.0), out=48 + 22 * w(0.3), turn=8, bend=42 + 24 * w(0.5, 2), along=raised["along"]), dict(swing=104 - 56 * w(0.12), out=50 + 20 * w(0.7), turn=4, bend=40 + 26 * w(0.1, 2), palm=40, flex=-6, grip=free_hand), "chest")
        return legs(q, dict(swing=42 + 40 * w(0.1), out=18 + 8 * w(0.4), turn=14, bend=62 + 34 * w(0.45), point=30), dict(swing=38 - 42 * w(0.02), out=16 + 8 * w(0.9), turn=12, bend=60 - 34 * w(0.3), point=30))
    f.add("Swept", 1.0, lost, tune=tumble)
