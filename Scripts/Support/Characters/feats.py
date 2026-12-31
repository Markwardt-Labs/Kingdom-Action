"""Clips of the champion's great leap and of the grave he builds: through a door, over an edge, down through the air, and a slab of rock carried and set into the ground.

Supports build.py and is not run directly. Works with the poses of act.py, the fighter of fights.py and the arms of limbs.py.
Where he goes over the ground the feet are told in the place where he began, and the game moves him as the ways here say, in meters.
"""
import math

import numpy as np

from act import Keys, change
from fights import nudge, shake, tremble
from gestures import bump, hand
from limbs import legs
from moves import wave
from surface import smoothstep


def through(time):
    """How far he has gone while he breaks a door."""
    return 2.0 * float(smoothstep(0.18, 0.90, time))


def edging(time):
    """How far he has gone while he looks over an edge: a little nearer, and back again."""
    return 0.60 * float(smoothstep(0.10, 1.00, time)) - 0.40 * float(smoothstep(1.90, 2.30, time))


leaves = 0.34


def leaping(time):
    """How far he has gone while he leaps off an edge: from the moment he leaves it he keeps his speed."""
    return 0.90 * (time / leaves) ** 1.7 if time < leaves else 0.90 + 4.5 * (time - leaves)


def going(f, way, steps):
    """A tune that carries the feet over the ground while the body is moved by the game. Steps have places in meters."""
    row = [(foot, start, end, *(tuple(x / f.height for x in place) for place in (a, b)), *more) for foot, start, end, a, b, *more in steps]

    def run(time, pose):
        pose = f.walked(time, pose, row)
        back = way(time) / f.height
        return change(pose, left_foot=dict(at=(pose["left_foot"]["at"][0], pose["left_foot"]["at"][1] - back)), right_foot=dict(at=(pose["right_foot"]["at"][0], pose["right_foot"]["at"][1] - back)))
    return run


def foot(x, z, yaw=0, lift=0.0, pitch=0, pole=(0, 0, 1)):
    return dict(at=(x, z), yaw=yaw, lift=lift, pitch=pitch, pole=pole)


def breaks(f, arms, ready, stand):
    """DoorSmash and PeerDown."""
    tall = f.height
    (lx, lz), (rx, rz) = ready["left_foot"]["at"], ready["right_foot"]["at"]
    ly, ry = ready["left_foot"]["yaw"], ready["right_foot"]["yaw"]
    # The left shoulder goes first, the arm folded before the ribs and the sword far behind.
    coil = arms(change(ready, hips=(0.0, -0.110, -0.050), turn=(-34, 14, 0), spine=(-14, 16, 0), look=(4, 2, 0), shoulders=(4, 2)), dict(swing=-28, out=30, turn=6, bend=52, along=(-0.35, 0.30, 0.88)), dict(swing=46, out=20, turn=46, bend=96, palm=40, flex=4, grip=1.0))
    drive = arms(change(ready, hips=(0.0, -0.090, 0.040), turn=(-24, 26, 0), spine=(-16, 14, 2), look=(6, -4, 0), shoulders=(8, 2)), dict(swing=-36, out=34, turn=4, bend=44, along=(-0.40, 0.10, 0.90)), dict(swing=54, out=22, turn=52, bend=112, palm=40, flex=4, grip=1.0))
    ram = arms(change(ready, hips=(0.010, -0.120, 0.060), turn=(-58, 22, 6), spine=(-26, 10, 14), look=(30, 10, 6), shoulders=(16, -4)), dict(swing=-44, out=44, turn=4, bend=30, along=(-0.50, 0.05, 0.86)), dict(swing=58, out=34, turn=62, bend=122, palm=40, flex=4, grip=1.0))
    after = arms(change(ready, hips=(0.0, -0.105, 0.040), turn=(-20, 24, 2), spine=(-4, 18, 0), look=(4, -6, 0), shoulders=(4, 2)), dict(swing=6, out=48, turn=0, bend=34, along=(-0.62, 0.20, 0.75)), dict(swing=30, out=48, turn=20, bend=56, palm=40, flex=0, grip=0.7))
    walked = going(f, through, [("right_foot", 0.22, 0.40, (rx * tall, rz * tall), (rx * tall * 0.7, 0.85), ry, -16, 0.05), ("left_foot", 0.41, 0.60, (lx * tall, lz * tall), (lx * tall * 0.8, 1.75), ly, 14, 0.055),
                                ("right_foot", 0.63, 0.82, (rx * tall * 0.7, 0.85), (rx * tall, 2.0 + rz * tall), -16, ry, 0.05), ("left_foot", 0.86, 1.02, (lx * tall * 0.8, 1.75), (lx * tall, 2.0 + lz * tall), 14, ly, 0.035)])
    f.flail("DoorSmash", [(0, ready), (0.20, coil, "flow"), (0.44, drive, "flow"), (0.61, ram, "snap"), (0.67, nudge(ram, spine=(-2, 3, 2), hips=(0, -0.006, 0.006))), (0.86, after, "flow"), (1.2, ready)], hips=0.02, spine=0.0, look=0.0,
            tune=lambda t, q: walked(t, nudge(q, spine=(shake(t, 0.62, 3), shake(t, 0.62, 4), 0))))

    # To the edge, a look into the depth, and away from it faster than he came.
    plain = {k: v for k, v in stand.items() if k != "limbs"}
    (sx, sz), (tx, tz) = stand["left_foot"]["at"], stand["right_foot"]["at"]
    creeping = arms(change(plain, hips=(0.0, -0.045, -0.015), turn=(0, 6, 0), spine=(0, 8, 0), look=(0, 14, 0), shoulders=(8, 8)), dict(swing=6, out=40, turn=0, bend=38, along=(-0.45, 0.15, 0.88)), dict(swing=24, out=42, turn=10, bend=44, palm=66, flex=-22, grip=0.08))
    over = arms(change(plain, hips=(0.0, -0.075, -0.045), turn=(0, 30, 0), spine=(2, 32, 0), look=(0, 34, 0), shoulders=(8, 8)), dict(swing=-24, out=46, turn=0, bend=34, along=(-0.55, 0.20, 0.80)), dict(swing=-16, out=50, turn=4, bend=36, palm=70, flex=-20, grip=0.05), "level")
    deeper = nudge(arms(change(over, hips=(0.0, -0.085, -0.030), turn=(0, 34, 0), spine=(4, 38, 0), look=(4, 40, 3)), dict(swing=-30, out=50, turn=0, bend=30, along=(-0.60, 0.20, 0.78)), dict(swing=-20, out=54, turn=4, bend=32, palm=70, flex=-20, grip=0.05)))
    # The arms wheel backward, one after the other, and the seat goes back over the heels.
    wheel = lambda r, l: (dict(swing=70 + 78 * math.cos(r), out=46 + 24 * math.sin(r), turn=0, bend=26, along=(-0.55, 0.50, 0.67)), dict(swing=70 + 78 * math.cos(l), out=46 + 24 * math.sin(l), turn=0, bend=24, palm=50, flex=-10, grip=0.05))
    recoil = change(plain, hips=(0.0, -0.095, -0.060), turn=(0, -12, 2), spine=(0, -8, 4), look=(0, 20, 0), shoulders=(16, 16))
    fright = [arms(nudge(recoil, turn=(6 * s, 3 * d, 4 * s), spine=(4 * s, 6 * d, 5 * s), hips=(0.012 * s, 0, 0.014 * d)), *wheel(a, a + 2.6)) for a, s, d in ((0.4, 1, 0), (2.5, -1, 1), (4.6, 1, 0.3), (6.7, -0.6, 0.6))]
    relief = arms(change(plain, hips=(0.0, -0.050, -0.020), turn=(0, 6, 0), spine=(0, 16, 0), look=(0, 20, 0), shoulders=(-4, -4)), dict(swing=10, out=22, turn=4, bend=34, along=(-0.25, -0.05, 0.96)), dict(swing=30, out=14, turn=46, bend=86, palm=60, flex=10, grip=0.2))
    crept = going(f, edging, [("left_foot", 0.12, 0.46, (sx * tall, sz * tall), (sx * tall, sz * tall + 0.36), 26, 12, 0.03), ("right_foot", 0.50, 0.92, (tx * tall, tz * tall), (tx * tall, tz * tall + 0.60), -14, -12, 0.03), ("left_foot", 0.98, 1.20, (sx * tall, sz * tall + 0.36), (sx * tall, sz * tall + 0.46), 12, 14, 0.015),
                              ("right_foot", 1.90, 2.08, (tx * tall, tz * tall + 0.60), (tx * tall * 1.2, tz * tall + 0.10), -12, -24, 0.05), ("left_foot", 2.10, 2.30, (sx * tall, sz * tall + 0.46), (sx * tall, sz * tall + 0.20), 14, 26, 0.045), ("right_foot", 2.55, 2.78, (tx * tall * 1.2, tz * tall + 0.10), (tx * tall, tz * tall + 0.20), -24, -14, 0.025)])
    f.flail("PeerDown", [(0, stand), (0.35, creeping, "flow"), (0.95, nudge(creeping, look=(0, 8, 0), spine=(0, 5, 0)), "flow"), (1.35, over, "flow"), (1.72, deeper, "flow"), (1.80, nudge(deeper, look=(0, -4, 0), hips=(0, 0.004, 0))), (1.96, fright[0], "snap"), (2.09, fright[1], "flow"), (2.22, fright[2], "flow"), (2.35, fright[3], "flow"), (2.62, relief, "flow"), (3.0, stand)], hips=0, spine=0, look=0,
            tune=lambda t, q: crept(t, nudge(q, hips=(0, 0.002 * tremble(t, 3.0, bump(t, 1.0, 1.9)), 0), look=(5 * wave(t, 0.9) * bump(t, 0.2, 1.1), 0, 0))))


def flies(f, arms, ready):
    """Brace, LeapOut, Freefall, DiveDown and HeroLand."""
    tall = f.height
    (lx, lz), (rx, rz) = ready["left_foot"]["at"], ready["right_foot"]["at"]
    ly, ry = ready["left_foot"]["yaw"], ready["right_foot"]["yaw"]
    # Everything shakes. He looks back over his left shoulder at what is coming.
    braced = arms(change(ready, hips=(0.0, -0.120, 0.0), turn=(26, 8, 0), spine=(22, 8, 0), look=(104, -10, 0), shoulders=(8, 8), left_foot=foot(0.135, 0.075, 44, pole=(0.5, 0, 1)), right_foot=foot(-0.145, -0.040, -26, pole=(-0.5, 0, 1))),
                  dict(swing=36, out=54, turn=0, bend=42, along=(-0.60, 0.40, 0.70)), dict(swing=22, out=60, turn=4, bend=40, palm=66, flex=-24, grip=0.08))

    def quake(t, q):
        s = [tremble(t, 1.2, 1.0, k + 1) for k in range(6)]
        a, b = wave(t, 1.2), wave(t, 1.2, 0.3, 2)
        return nudge(q, hips=(0.011 * a + 0.003 * s[0], -0.010 * b + 0.003 * s[1], 0.005 * b), turn=(2 * b, 1.4 * s[2], 3 * a), spine=(3 * a + s[3], 2.5 * b + 1.4 * s[4], -4 * a), look=(-4 * a + 1.6 * s[5], 2 * b, 0))
    joints = f.loose([(0, braced)])[0][1]
    still = {k: v for k, v in joints["limbs"].items() if not k.endswith(("Leg", "Foot", "Toes"))}

    def rowing(t, q):
        q = quake(t, q)
        a, b = wave(t, 1.2, 0.08), wave(t, 1.2, 0.36, 2)
        return arms(q, dict(swing=36 + 12 * b, out=54 + 13 * a, turn=0, bend=42 - 8 * a, along=(-0.60, 0.40, 0.70)), dict(swing=22 - 12 * b, out=60 - 14 * a, turn=4, bend=40 + 9 * a, palm=66, flex=-24, grip=0.08))
    f.add("Brace", 1.2, {k: v for k, v in joints.items() if k != "limbs"} | {"left": braced["left"], "shaft": braced["shaft"]}, tune=rowing)

    # Falling and not liking it: the arms row, the legs run on nothing.
    lost = change(ready, hips=(0.0, 0.040, 0.0), turn=(0, 12, 0), spine=(0, -10, 0), look=(0, 34, 0), shoulders=(14, 14))

    def kicking(t, q):
        a, b, c = wave(t, 1.0), wave(t, 1.0, 0.25), wave(t, 1.0, 0.1, 2)
        q = nudge(q, hips=(0.004 * a, 0.006 * c, 0), turn=(7 * b, 4 * c, 5 * a), spine=(-9 * b, 5 * c, -4 * a), look=(8 * b, 4 * c, -4 * a))
        # The blade keeps its place in the fist however the arm goes round.
        r = math.radians(104 + 62 * a + 30 - 14 * b + 62)
        q = arms(q, dict(swing=104 + 62 * a, out=44 + 24 * b, turn=0, bend=30 - 14 * b, along=(-0.25, -math.cos(r), math.sin(r))), dict(swing=104 - 62 * a, out=46 - 24 * b, turn=0, bend=30 + 14 * b, palm=50, flex=-10, grip=0.05), "chest")
        return legs(q, dict(swing=34 + 42 * b, out=10, turn=8, bend=62 + 34 * a, point=26), dict(swing=34 - 42 * b, out=10, turn=8, bend=62 - 34 * a, point=26))
    f.add("Freefall", 1.0, lost, tune=kicking)

    # Two strides and off the last stone, the knee high and both arms thrown up.
    begin = kicking(0.0, lost)
    stride = arms(change(ready, hips=(0.0, -0.090, 0.030), turn=(16, 24, 0), spine=(-14, 10, 0), look=(0, -4, 0)), dict(swing=44, out=20, turn=4, bend=70, along=(-0.20, 0.60, 0.77)), dict(swing=-46, out=18, turn=4, bend=70, palm=10, flex=0, grip=0.9))
    sunk = arms(change(ready, hips=(0.0, -0.125, 0.020), turn=(-8, 20, 0), spine=(4, 16, 0), look=(0, 0, 0)), dict(swing=-40, out=24, turn=4, bend=42, along=(-0.30, 0.15, 0.94)), dict(swing=-38, out=22, turn=4, bend=36, palm=10, flex=0, grip=0.6))
    off = arms(change(ready, hips=(0.0, 0.020, 0.060), turn=(0, 12, 0), spine=(0, -14, 0), look=(0, 0, 0), shoulders=(14, 14), left_foot=foot(0.070, 0.150, 4, 0.260, -10, (0.2, 0.3, 1)), right_foot=foot(rx * 0.7, 0, -8, 0.045, 58)), dict(swing=140, out=26, turn=2, bend=34, along=(-0.20, 0.90, 0.38)), dict(swing=136, out=24, turn=2, bend=32, palm=40, flex=-6, grip=0.2))
    soar = legs(arms(change(ready, hips=(0.0, 0.050, 0.030), turn=(0, 6, 0), spine=(0, -24, 0), look=(0, 14, 0), shoulders=(16, 16)), dict(swing=156, out=40, turn=0, bend=24, along=(-0.35, 0.90, 0.25)), dict(swing=150, out=44, turn=0, bend=22, palm=40, flex=-8, grip=0.1), "chest"), dict(swing=72, out=10, turn=8, bend=74, point=20), dict(swing=-26, out=8, turn=8, bend=36, point=46))
    ran = going(f, leaping, [("right_foot", 0.04, 0.20, (rx * tall, rz * tall), (rx * tall * 0.7, 0.62), ry, -8, 0.05)])

    def run(t, q):
        if t >= leaves - 1e-6:
            return q
        keep = q["left_foot"]
        q = ran(t, q)
        # The left foot stays behind until its knee swings up.
        g = float(smoothstep(0.14, leaves, t))
        behind = (lx, lz - leaping(t) / tall)
        return change(q, left_foot=dict(at=(behind[0] * (1 - g) + keep["at"][0] * g, behind[1] * (1 - g) + 0.150 * g), lift=0.260 * g ** 1.5, pitch=60 * bump(t, 0.08, 0.32) - 10 * g))
    f.flail("LeapOut", [(0, ready), (0.14, stride, "flow"), (0.23, sunk, "flow"), (leaves, off, "snap"), (0.52, soar, "flow"), (0.8, begin, "flow")], hips=0, spine=0, look=0, free=leaves, tune=run)

    # Collected: head first, one fist ahead, the sword along the leg.
    dive = change(ready, hips=(0.0, 0.0, 0.0), turn=(0, 66, 0), spine=(8, -8, 0), look=(0, 24, 0), shoulders=(14, 0))

    def diving(t, q):
        a, b = wave(t, 1.0), wave(t, 1.0, 0.3)
        s = [tremble(t, 1.0, 1.0, k) for k in range(4)]
        q = nudge(q, hips=(0.004 * a, 0.006 * b, 0), turn=(1.5 * a + 0.4 * s[0], 1.5 * b, 3 * a), spine=(1.2 * b, 0.6 * s[1], -1.5 * a), look=(-1.5 * a, 0.7 * s[2], 0))
        q = arms(q, dict(swing=-26 + 3 * b, out=22 + 2 * a, turn=0, bend=16 + 2 * s[3], along=(-0.60, -0.80, -0.05)), dict(swing=162 + 2 * a, out=2, turn=0, bend=8 + 2 * b, palm=60, flex=0, grip=1.0), "chest")
        return legs(q, dict(swing=-4 + 5 * a, out=5, turn=6, bend=12 - 6 * b, point=54, toes=6), dict(swing=22 - 5 * a, out=5, turn=8, bend=62 + 8 * b, point=52, toes=6))
    f.add("DiveDown", 1.0, dive, tune=diving)

    # Down on one knee and one fist, and nothing moves for a second but the dust.
    falling = legs(arms(change(ready, hips=(0.0, 0.010, 0.0), turn=(-4, 20, 0), spine=(-6, 4, 0), look=(0, 34, 0), shoulders=(10, 8)), dict(swing=-20, out=66, turn=0, bend=20, along=(-0.60, 0.30, 0.74)), dict(swing=128, out=12, turn=6, bend=64, palm=60, flex=0, grip=1.0)), dict(swing=66, out=14, turn=12, bend=84, point=4), dict(swing=22, out=12, turn=8, bend=92, point=20))
    down = change(ready, hips=(0.0, -0.325, -0.040), turn=(-12, 42, 0), spine=(-12, 29, -2), look=(6, 38, 4), shoulders=(8, 0), left_foot=foot(0.125, 0.120, 16, 0, 0, (0.35, 0, 1)), right_foot=foot(-0.115, -0.245, -12, 0, 66, (-0.30, -0.4, 1)))
    down = arms(down, dict(swing=-46, out=66, turn=-10, bend=12, along=(-0.70, 0.42, -0.58)), None)
    down["left"] = dict(at=(0.036, 0.093, 0.225), pole=(0.9, 0.15, -0.5), fingers=(-0.10, -0.99, 0.10), thumb=(-0.95, 0.10, 0.25), grip=1.0, on="world", hips=0.0, head=0.0)
    lower = nudge(down, hips=(0, -0.014, 0), spine=(0, 8, 0), look=(0, 10, 0))
    gaze = change(down, hips=(0.0, -0.322, -0.042), spine=(-12, 24, -2), look=(8, -16, 0))
    rising = arms(change(ready, hips=(0.0, -0.170, 0.0), turn=(-10, 26, 0), spine=(-4, 18, 0), look=(4, -8, 0), left_foot=foot(0.125, 0.120, 16, 0, 0, (0.35, 0, 1)), right_foot=foot(-0.115, -0.200, -16, 0, 44, (-0.25, 0, 1))), dict(swing=-10, out=34, turn=0, bend=26, along=(-0.35, 0.10, 0.93)), dict(swing=30, out=18, turn=18, bend=44, palm=40, flex=0, grip=0.9))
    upright = arms(change(ready, hips=(0.0, -0.045, 0.0), turn=(-12, 4, 0), spine=(-4, 2, 0), look=(6, -4, 0)), dict(swing=10, out=26, turn=0, bend=40, along=(-0.20, 0.20, 0.96)), dict(swing=6, out=20, turn=10, bend=34, palm=20, flex=0, grip=0.8))
    f.flail("HeroLand", [(0, falling), (0.05, down, "snap"), (0.11, lower, "flow"), (0.24, down, "flow"), (1.20, nudge(down, look=(0, -2, 0))), (1.75, gaze, "flow"), (1.95, nudge(gaze, look=(0, -2, 0))), (2.32, rising, "flow"), (2.68, upright, "flow"), (3.0, ready)], hips=0, spine=0, look=0, free=[(0, 0.05)],
            tune=lambda t, q: nudge(q, hips=(0, 0.004 * shake(t, 0.05, 1, 0.3), 0), spine=(0, shake(t, 0.05, 5, 0.3) + 1.2 * wave(t, 1.0) * bump(t, 0.3, 2.0), 0)), steps=[("right_foot", 2.30, 2.62, (-0.115, -0.200), (rx, rz), -16, ry, 0.03), ("left_foot", 2.60, 2.84, (0.125, 0.120), (lx, lz), 16, ly, 0.025)])


def marvels(f, arms, stand):
    """PatDown: is everything still there? The hands are empty."""
    plain = {k: v for k, v in stand.items() if k not in ("limbs", "shaft", "clasp")}
    both = lambda q, l, r, **more: {**change(q, **more), "left": l, "right": r}
    left = lambda at, fingers, palm, pole=(0.8, -0.7, -0.2), grip=0.15, on="chest": hand("Left", at, fingers, palm, pole=pole, grip=grip, on=on)
    right = lambda at, fingers, palm, pole=(-0.8, -0.7, -0.2), grip=0.15, on="chest": hand("Right", at, fingers, palm, pole=pole, grip=grip, on=on)
    chest_l, chest_r = left((0.115, 0.690, 0.150), (-0.70, 0.55, 0.10), (-0.1, 0.0, -1)), right((-0.130, 0.665, 0.150), (0.75, 0.45, 0.10), (0.1, 0.0, -1))
    away_l, away_r = left((0.150, 0.655, 0.235), (-0.60, 0.50, 0.50), (-0.4, 0.0, -1), grip=0.1), right((-0.160, 0.640, 0.235), (0.60, 0.50, 0.50), (0.4, 0.0, -1), grip=0.1)
    shocked = both(plain, away_l, away_r, hips=(0.0, -0.030, -0.020), turn=(0, 4, 0), spine=(0, 10, 0), look=(0, 26, 0), shoulders=(10, 10))
    pat = both(shocked, chest_l, chest_r, hips=(0.0, -0.036, -0.024), spine=(0, 14, 0), look=(0, 32, 0))
    pat = f.touching(f.touching(pat, "trunk", "Left"), "trunk", "Right")
    belly = both(shocked, left((0.095, 0.560, 0.150), (-0.75, -0.10, 0.10), (0, 0.1, -1)), right((-0.105, 0.555, 0.150), (0.75, -0.10, 0.10), (0, 0.1, -1)), hips=(0.0, -0.045, -0.030), spine=(0, 20, 0), look=(0, 36, 0))
    belly = f.touching(f.touching(belly, "trunk", "Left"), "trunk", "Right")
    bow = dict(hips=(0.0, -0.085, -0.050), turn=(0, 22, 0), spine=(0, 26, 0), look=(0, 26, 0), shoulders=(4, 4))
    thighs = both(shocked, left((0.115, 0.440, 0.205), (-0.10, -0.80, 0.50), (-0.2, -0.45, -0.85), on="world"), right((-0.115, 0.440, 0.205), (0.10, -0.80, 0.50), (0.2, -0.45, -0.85), on="world"), **bow)
    off_thighs = both(thighs, left((0.150, 0.470, 0.260), (-0.10, -0.75, 0.60), (-0.2, -0.45, -0.85), on="world"), right((-0.150, 0.470, 0.260), (0.10, -0.75, 0.60), (0.2, -0.45, -0.85), on="world"))
    knees = both(thighs, left((0.120, 0.370, 0.225), (-0.10, -0.80, 0.50), (-0.2, -0.45, -0.85), on="world"), right((-0.120, 0.370, 0.225), (0.10, -0.80, 0.50), (0.2, -0.45, -0.85), on="world"), hips=(0.0, -0.110, -0.060), turn=(0, 30, 0), spine=(0, 30, 0))
    palms = both(plain, left((0.100, 0.600, 0.215), (-0.15, 0.40, 0.90), (-0.25, 0.75, -0.45), grip=0.12), right((-0.100, 0.600, 0.215), (0.15, 0.40, 0.90), (0.25, 0.75, -0.45), grip=0.12), hips=(0.0, -0.016, -0.010), turn=(0, 0, 0), spine=(0, 8, 0), look=(0, 30, 0), shoulders=(4, 4))
    turned = both(palms, left((0.105, 0.625, 0.215), (-0.20, 0.60, 0.80), (0.10, -0.75, 0.60), grip=0.08), right((-0.105, 0.625, 0.215), (0.20, 0.60, 0.80), (-0.10, -0.75, 0.60), grip=0.08), look=(0, 28, 6))
    amazed = both(plain, left((0.215, 0.545, 0.150), (0.45, -0.15, 0.85), (0.1, 0.95, 0.2), grip=0.15), right((-0.215, 0.545, 0.150), (-0.45, -0.15, 0.85), (-0.1, 0.95, 0.2), grip=0.15), hips=(0.0, -0.010, -0.010), turn=(0, -8, 0), spine=(4, -18, 0), look=(8, -42, 4), shoulders=(8, 8))
    f.flail("PatDown", [(0, stand), (0.28, shocked, "flow"), (0.42, pat, "snap"), (0.53, nudge(pat, look=(0, -2, 0))), (0.64, shocked, "flow"), (0.76, belly, "snap"), (0.86, belly), (1.02, off_thighs, "flow"), (1.13, thighs, "snap"), (1.24, off_thighs, "flow"), (1.36, knees, "snap"), (1.44, knees), (1.80, palms, "flow"), (2.02, turned, "flow"), (2.12, turned), (2.42, amazed, "flow"), (2.70, nudge(amazed, look=(-6, -2, -3), spine=(0, -2, 0))), (3.0, stand)], hips=0.02, spine=0.02, look=0.03,
            tune=lambda t, q: nudge(q, spine=(0, shake(t, 0.42, 1.2) + shake(t, 0.76, 1.2), 0)))


def buries(f, stand):
    """CarryStone, CarryWalk and SetStone, with a slab 1.2 m high, 0.62 m wide and 0.2 m thick between his palms."""
    tall = f.height
    plain = {k: v for k, v in stand.items() if k not in ("limbs", "shaft", "clasp")}
    side = 0.31
    # The wrists lie behind the slab and the fingers around its edges. Places are meters.
    grasp = lambda y, z, down=0.2, on="world", wide=side: dict(left=hand("Left", ((wide + 0.026) / tall, y / tall, (z - 0.115) / tall), (-0.04, -down, 1), (-1, 0, 0), pole=(0.9, -0.5, -0.5), grip=0.22, on=on), right=hand("Right", (-(wide + 0.026) / tall, y / tall, (z - 0.115) / tall), (0.04, -down, 1), (1, 0, 0), pole=(-0.9, -0.5, -0.5), grip=0.22, on=on))
    carrying = {**change(plain, hips=(0.0, -0.014, -0.012), turn=(0, 0, 0), spine=(0, -4, 0), look=(0, 4, 0), shoulders=(-2, -2), left_foot=foot(0.095, 0.020, 18), right_foot=foot(-0.095, -0.015, -18)), **grasp(1.10, 0.47)}

    def easy(t, q):
        a, b = wave(t, 2.4), wave(t, 2.4, 0.1, 2)
        return nudge(q, hips=(0.003 * a, 0, 0), spine=(0, -1.2 * b, 0.5 * a), look=(4 * wave(t, 2.4, 0.2), 1.0 * b, 0), left=(0, 0.0015 * b, 0), right=(0, 0.0015 * b, 0))
    f.add("CarryStone", 2.4, carrying, tune=easy)

    step = dict(hips=(0, -0.010, -0.014), turn=(0, 0, 0), spine=(0, -12, 0), look=(0, 4, 0), shoulders=(-2, -2), **grasp(1.10, 0.47))

    def strides(t, q):
        ahead, stands = wave(t, 1.2, 0.24), wave(t, 1.2, -0.01)
        # Hips and chest turn against each other, and hardly anything of it reaches the stone.
        sway = (0.002 * stands, 0.003 * wave(t, 1.2, 0.73, 2), 0)
        return nudge(q, hips=(0.007 * stands, 0, 0), turn=(-4 * ahead, 0, -2.5 * stands), spine=(4 * ahead, 0, 2.5 * stands), left=sway, right=sway)
    f.add("CarryWalk", 1.2, step, tune=lambda t, q: {**strides(t, q), "line": 1.2}, base="Walk_Loop", base_time=lambda t: t * 1.33333 / 1.2)

    # Down with the back straight until it stands, then the weight of the whole man on its upper edge.
    low = {**change(carrying, hips=(0.0, -0.215, -0.120), turn=(0, 30, 0), spine=(0, 8, 0), look=(0, 14, 0), shoulders=(0, 0), left_foot=foot(0.130, -0.010, 26, 0, 0, (0.55, 0, 1)), right_foot=foot(-0.130, -0.035, -26, 0, 0, (-0.55, 0, 1))), **grasp(0.58, 0.47, 0.45)}
    top = 1.20
    on_top = lambda y, x=0.17: dict(left=hand("Left", (x / tall, (y + 0.030) / tall, 0.385 / tall), (-0.22, -0.10, 0.97), (0, -1, -0.1), pole=(0.9, 0.5, -0.4), grip=0.18, on="world"), right=hand("Right", (-x / tall, (y + 0.030) / tall, 0.385 / tall), (0.22, -0.10, 0.97), (0, -1, -0.1), pole=(-0.9, 0.5, -0.4), grip=0.18, on="world"))
    stands_there = dict(left_foot=low["left_foot"], right_foot=low["right_foot"])
    above = {**change(carrying, hips=(0.0, -0.060, -0.045), turn=(0, 14, 0), spine=(0, 14, 0), look=(0, 22, 0), shoulders=(8, 8), **stands_there), **on_top(top + 0.05)}
    leaning = {**change(above, hips=(0.0, -0.045, -0.020), turn=(0, 20, 0), spine=(0, 22, 0), look=(0, 14, 0), shoulders=(4, 4)), **on_top(top)}
    pressed = {**change(leaning, hips=(0.0, -0.090, -0.015), turn=(0, 26, 0), spine=(0, 28, 0), look=(0, 14, 0), shoulders=(0, 0)), **on_top(top - 0.10)}
    mourning = {**change(carrying, hips=(-0.006, -0.018, -0.020), turn=(0, 4, 0), spine=(-2, 14, 0), look=(2, 38, 2), shoulders=(-4, -8), left_foot=foot(0.105, 0.010, 22), right_foot=foot(-0.105, -0.020, -22)), "right": hand("Right", (-0.060 / tall, (top - 0.10 + 0.030) / tall, 0.375 / tall), (0.10, -0.10, 0.98), (0, -1, -0.1), pole=(-0.9, -0.5, -0.4), grip=0.15, on="world"), "left": plain["left"]}
    # Until the stone stands both hands go with it, so they are told and not swung by their joints.
    lowering = Keys([(0, carrying), (0.18, nudge(carrying, hips=(0, 0.006, 0), left=(0, 0.004, 0), right=(0, 0.004, 0)), "flow"), (0.95, low, "flow"), (1.08, nudge(low, hips=(0, -0.006, 0)), "flow")])
    grown = f.loose([(1.08, nudge(low, hips=(0, -0.006, 0)), "flow"), (1.20, {**low, **grasp(0.68, 0.47, 0.3, wide=side + 0.07)}, "flow"), (1.42, above, "flow"), (1.55, leaning, "snap"), (1.74, pressed, "hold"), (1.84, pressed), (2.02, {**change(above, hips=(0.0, -0.040, -0.030), spine=(0, 16, 0), look=(0, 26, 0)), **on_top(top - 0.095)}, "flow"), (2.32, mourning, "flow"), (2.6, nudge(mourning, look=(0, 3, 0), spine=(0, 2, 0)))])
    row = Keys([(key[0] - 1.08, *key[1:]) for key in grown])
    places = [("left_foot", 0.22, 0.44, (0.095, 0.020), (0.130, -0.010), 18, 26, 0.02), ("right_foot", 0.46, 0.68, (-0.095, -0.015), (-0.130, -0.035), -18, -26, 0.02), ("right_foot", 1.98, 2.14, (-0.130, -0.035), (-0.105, -0.020), -26, -22, 0.015), ("left_foot", 2.14, 2.30, (0.130, -0.010), (0.105, 0.010), 26, 22, 0.015)]

    def setting(t):
        if t < 1.08:
            return lowering(t)
        q = row(t - 1.08)
        return {**q, "limbs": {k: v for k, v in q["limbs"].items() if not k.endswith(("Leg", "Foot", "Toes"))}}
    f.add("SetStone", 2.6, setting, tune=lambda t, q: nudge(q, spine=(0.8 * tremble(t, 2.6, bump(t, 1.55, 1.85)), 0, 0)), steps=places)


def perform(f, arms, ready, stand):
    """All of them."""
    breaks(f, arms, ready, stand)
    flies(f, arms, ready)
    marvels(f, arms, stand)
    buries(f, stand)
