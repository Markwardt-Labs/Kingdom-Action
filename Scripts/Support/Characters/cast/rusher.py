"""A raider of the Chain legion who runs ahead of the others: wiry, quick and a little mad, with a cargo hook and a red rag around the head."""
import math

import numpy as np

import brutes as b
import garments as g
import hair as hairs
import surface
from cast import soldier
from surface import Noise, lerp, sweep, unit

red = "#a8261a"


def bristles(p, color="#2a2019", tip="#6b4a30"):
    """A crest of stiff hair over the middle of the skull."""
    h = hairs.Hair(p, color, tip=tip, seed=4)
    r = h.random
    spots = []
    for k, e in enumerate(np.linspace(34, 158, 17)):
        for x in ((-0.6, 0.6) if k % 2 else (0.0,)):
            spots.append(h.spot(0 if e < 90 else 180, e if e < 90 else 180 - e) + (x * 0.016 + r.normal() * 0.003, 0, 0))
    paths = []
    for i, o in enumerate(spots):
        spot, n, _ = (q[0] for q in h.p.body.nearest(np.asarray(o)[None]))
        size = r.uniform(0.065, 0.1) * (1.0 - 0.25 * abs(i / len(spots) - 0.4))
        d = unit(n + (r.normal() * 0.16, 0.15, -0.55))
        paths.append(np.array([spot - n * 0.004, spot + d * size * 0.35, spot + unit(d + (0, -0.05, -0.2)) * size * 0.72, spot + unit(d + (0, -0.22, -0.42)) * size]))
    h.locks([surface.catmull(q, 6) for q in paths], 0.026, flat=0.5, segments=5, sides=4, taper=(0.9, 0.1))
    h.add()
    return h


def make(source, aim):
    p = b.body(source, aim, "rusher",
               dict(muscle=0.95, weight=0.22, details={"torso/torso-vshape": 0.7, "torso/torso-muscle-dorsi": 0.6, "stomach/stomach-tone": 1.0, "head/head-triangular": 0.3, "nose/nose-scale-vert": 0.2, "nose/nose-hump": 0.9, "cheek/cheek-volume": -0.8}),
               dict(skin="#6b725c", roughness=0.6), seed=3, tall=1.74)
    p.eye_bones()
    p.weapon_bones()
    noise = Noise(5)
    tear = lambda k, a, size: noise(p.v * k + a) * size + noise(p.v * k * 2.6 + a) * size * 0.6

    # Trousers torn off below the knee.
    def hem(q):
        t = np.maximum(q.polar("LeftLowerLeg")[1] * (q.v[:, 0] > 0), (q.polar("RightUpperLeg")[1] - 0.52) * (q.v[:, 0] < 0))
        field = np.where(q.v[:, 1] < q.joint["LeftLowerLeg"][1] + 0.16, (t - 0.3) * 0.4, -1.0) + tear(24, 3, 0.055)
        return np.maximum(field, q.hole("LeftUpperLeg", 40, 0.62, 0.05, 0.08, seed=4))
    b.lean(p, soldier.trousers(p, "#5a3626", bag=0.020, end=0.7, wrinkle=0.012, hem=hem), 0.3)

    # A red rag around the head, knotted behind the left ear.
    path, out = b.head_ring(p, 0.047, 0.012, 0.002, side=0.042)
    size = 1 + 0.18 * np.sin(np.linspace(0, 2 * math.pi, len(path), endpoint=False) * 5)
    p.add(sweep(path, surface.strap_profile(0.046, 0.009, 0.45), unit(out + (0, 0.28, 0)), scale=np.stack([size, size], 1), closed=True, weights=np.tile(p.only("Head"), (len(path), 1)), material="linen", color=red))
    k = int(np.argmax(out @ unit(np.array([0.75, 0, -0.75]))))
    knot = path[k] + out[k] * 0.012
    p.place(surface.ball(0.019, 5, 8, material="linen", color=red).moved(scale=(1.0, 1.15, 0.8)), knot, out=out[k], snap=False, w=p.only("Head"))
    b.tail(p, "RagA", knot, (0.03, -0.17, -0.07), 0.045, "Head", out[k], 3, 3, red)
    b.tail(p, "RagB", knot, (0.055, -0.11, -0.05), 0.038, "Head", out[k], 2, 7, red)
    bristles(p)
    b.burning_eyes(p)
    b.tusks(p, 0.036, sides=(1.0, 0.7))

    # Iron: the collar, a spiked plate on the left shoulder, a shackle on the right wrist.
    b.collar(p, hanging=0.21, seed=1)
    shoulder = p.joint["LeftUpperArm"]
    center = shoulder + (-0.004, 0.006, 0.0)
    plates = g.plate(p, "Left", center, (0.098, 0.092, 0.098), angles=(-88, 88), reach=(4, 104), lames=2, step=0.012, tilt=8, rows=5, columns=11, thick=0.006, material="rust", color=b.rust, wear=0.8)
    for up, turn, long in ((18, 0, 0.085), (50, -34, 0.065), (50, 34, 0.065), (62, 0, 0.095)):
        a, c = math.radians(up), math.radians(turn)
        d = np.array([math.sin(a) * math.cos(c), math.cos(a), math.sin(c) * math.sin(a)])
        p.place(b.spike(long, 0.0135), center + d * (0.099, 0.093, 0.099), out=d, snap=False, w=plates[0].w[0])
    # Its straps across chest and back.
    y = p.y
    leather = dict(material="leather", color="#4a2c1a", wear=0.6)
    strap = lambda points, width: p.strap([p.body.nearest(np.array([q]))[0][0] for q in points], width, 0.007, every=0.03, lift=0.004, **leather)
    chest = p.joint["UpperChest"][2]
    s1 = strap([(0.10, y("shoulder+0.03"), chest + 0.09), (0.03, y("bust+0.02"), chest + 0.2), (-0.09, y("under-0.02"), chest + 0.18), (-0.2, y("under-0.06"), chest + 0.02), (-0.13, y("under-0.03"), chest - 0.2), (0.02, y("bust+0.02"), chest - 0.2), (0.10, y("shoulder+0.02"), chest - 0.1)], 0.042)
    ridge = s1.v[: len(s1.v) - 2].reshape(-1, 6, 3)[:, 3:5].mean(1)
    normal = unit(np.gradient(ridge, axis=0))
    away = p.body.nearest(ridge)
    g.studs(p, ridge, away[1], away[2], 0.0075, 0.05, sides=6, material="iron", color=b.iron, wear=0.8)
    b.shackle(p, "Right", t=0.9, hanging=0.09, name="Wrist")
    # A rag around the right arm, and an old plate tied over the right knee.
    g.cuff_ring(p, "Right", "UpperArm", 0.62, width=0.036, thick=0.008, lift=0.004, columns=18, tilt=0.008, material="linen", color=red)
    arm = p.limb_body("Right", "arm")
    spot, way, _ = (q[0] for q in arm.nearest((lerp(p.joint["RightUpperArm"], p.joint["RightLowerArm"], 0.62) + (-0.1, 0.0, 0.02))[None]))
    b.tail(p, "ArmA", spot + way * 0.008, (-0.02, -0.15, 0.01), 0.036, "RightUpperArm", way, 2, 11, red)
    b.tail(p, "ArmB", spot + way * 0.010 + (0, 0, 0.012), (-0.03, -0.10, 0.035), 0.030, "RightUpperArm", way, 2, 12, "#8d2016")
    knee = p.joint["RightLowerLeg"]
    w = p.only("RightUpperLeg") * 0.4 + p.only("RightLowerLeg") * 0.6
    cap = surface.ball(0.062, 6, 10, material="rust", color=b.rust, wear=0.8)
    cap.v = cap.v * (1.0, 1.25, 1.0)
    keep = cap.v[cap.f[:, :3]].mean(1)[:, 2] > 0.012
    cap.f, cap.uv = cap.f[keep], cap.uv[keep]
    front = p.limb_body("Right", "leg").outer(knee, (0, 0, 1), 0.3)
    p.place(cap, knee + (0, 0.0, front - 0.036), out=(-0.1, 0.05, 1), snap=False, w=w)
    p.place(b.spike(0.05, 0.012), knee + (-0.002, 0.004, front + 0.022), out=(-0.1, 0.15, 1), snap=False, w=w)
    g.cuff_ring(p, "Right", "LowerLeg", 0.035, width=0.022, thick=0.006, lift=0.004, columns=18, **leather)
    b.wrapped(p, "Left", "LowerArm", 0.35, 0.95, "#8c6b4a", 5, 0.032, 3)
    for side, seed in (("Left", 5), ("Right", 8)):
        b.wrapped(p, side, "LowerLeg", 0.62, 0.97, "#7a5c42", 4, 0.034, seed)

    # The belt with a red rag in front and behind, and what was taken from others.
    belt = g.belt(p, y("hip+0.075"), width=0.05, thick=0.009, lift=0.014, count=40, **leather)
    front = belt.path[np.argmax(belt.path[:, 2])]
    p.place(g.disc(0.036, 0.012, sides=12, material="iron", color=b.iron, wear=0.8), front, out=(0, 0, 1), snap=False, w=belt.path_w[0])
    tooth = lambda u: g.ragged(u, 0.12, 4, 6)
    g.panel(p, "Front", (-30, 30), y("hip+0.07"), 0.36, columns=9, rows=9, chains=1, joints=3, folds=1.5, fold_depth=0.012, hem=tooth, lift=0.016, seed=2, material="linen", color=red)
    g.panel(p, "Back", (140, 220), y("hip+0.07"), 0.33, columns=9, rows=9, chains=1, joints=3, folds=1.5, fold_depth=0.012, hem=lambda u: g.ragged(u, 0.12, 5, 9), lift=0.016, seed=3, material="linen", color="#7a2116")
    side_point = lambda degrees: belt.path[np.argmax(belt.out @ np.array([math.sin(math.radians(degrees)), 0, math.cos(math.radians(degrees))]))]
    at, d = side_point(-62), np.array([-0.88, 0, 0.47])
    for piece in b.skull(0.042):
        p.place(piece, at + (0, -0.075, 0) + d * 0.022, out=d, snap=False, w=p.only("Hips") * 0.5 + p.only("RightUpperLeg") * 0.5)
    b.chain(p, [at + d * 0.01, at + (0, -0.05, 0) + d * 0.016], w=p.only("Hips"), size=0.022, wire=0.0032)
    g.hold(p, b.cargo_hook(thick=0.025))
    return p


beats = {"Attack1": 0.8, "Attack2": 0.95, "Taunt": 0.5, "HitA": 0.07, "HitB": 0.07, "DieA": 0.62, "DieB": 0.78, "DieC": 1.36, "JumpDown": 0.42, "PlungeLand": 0.05, "Pounce": 0.98}


def acts(p, libraries):
    """Never still: he hops, scratches, jerks his head and comes in low."""
    import brawls
    import raids
    from act import breathe, change
    from brawls import planted, weapon
    from fights import Fighter, flex, gait, nudge, shake
    from gestures import bump
    from limbs import Limbs, mixed
    from moves import wave

    f = Fighter(p, libraries, 0.46)
    arms = Limbs(f)
    hanging = dict(swing=6, out=15, turn=24, bend=26, palm=35, flex=14, grip=0.42)
    stand = arms(change(f.rest, hips=(-0.012, -0.060, -0.045), turn=(12, 20, 3), spine=(-6, 28, -4), look=(4, 2, 5), shoulders=(2, 0), **planted((0.105, 0.060), (-0.085, -0.045), (28, -24))),
                 dict(swing=2, out=15, turn=14, bend=26, along=(-0.14, -0.28, 0.95)), hanging)

    def twitching(t, q):
        q = breathe(q, t, 1.25, 2.2)
        jerk = lambda at, long=0.5: bump(t, at, at + long, 0.12)
        scratch = bump(t, 2.65, 4.15, 0.22)
        itch = scratch * wave(t, 0.25)
        q = nudge(q, hips=(0.010 * wave(t, 5.0) + 0.012 * bump(t, 1.2, 2.4), 0.004 * wave(t, 2.5), 0), turn=(3 * wave(t, 5.0, 0.2), 0, 2 * wave(t, 5.0)), spine=(-4 * jerk(0.5, 0.7) + 6 * scratch, 3 * scratch, 4 * scratch),
                  look=(-38 * jerk(0.5, 0.8) + 30 * jerk(1.45, 0.9) + 8 * scratch + 1.5 * itch, -8 * jerk(0.5, 0.8) + 7 * scratch, -14 * jerk(0.5, 0.8) + 16 * jerk(1.45, 0.9) + 16 * scratch))
        # He weighs the hook in his hand, twice, and scratches his ribs.
        weigh = bump(t, 1.35, 1.75, 0.3) + bump(t, 1.75, 2.15, 0.3)
        left = mixed(hanging, dict(swing=4, out=40, turn=72, bend=122 + 5 * itch, palm=62, flex=26, grip=0.4), scratch)
        return arms(q, dict(swing=2 + 9 * weigh, out=15, turn=14, bend=26 + 16 * weigh, along=(-0.14, -0.28 + 0.28 * weigh, 0.95)), {**left, "swing": left["swing"] + 1.5 * wave(t, 2.5)})
    f.loop("Idle", 5.0, stand, tune=twitching)

    ready = arms(change(f.rest, hips=(-0.005, -0.088, -0.035), turn=(20, 22, 0), spine=(-8, 26, 0), look=(0, 2, 0), shoulders=(4, 6), **planted((0.095, 0.115), (-0.095, -0.105), (14, -42), 0.45)),
                 dict(swing=22, out=30, turn=-6, bend=104, along=(-0.12, 0.92, 0.36)), dict(swing=44, out=20, turn=24, bend=66, palm=55, flex=8, grip=0.35))

    def lurking(t, q):
        a = wave(t, 1.6)
        return nudge(q, hips=(0.022 * a, 0.012 * wave(t, 1.6, 0.13, 2), 0), turn=(4 * a, 0, 3 * a), spine=(-5 * a, 2 * wave(t, 1.6, 0.1, 2), -4 * a), look=(3 * a, -2 * wave(t, 1.6, 0.05, 2), 9 * wave(t, 1.6, -0.08)),
                     shaft=(0.006 * a, 0.012 * wave(t, 1.6, 0.2, 2), 0.014 * wave(t, 1.6, 0.1)), left=(0.008 * wave(t, 1.6, 0.3), 0.012 * wave(t, 1.6, 0.05, 2), 0.014 * wave(t, 1.6, 0.4)))
    f.loop("Ready", 1.6, ready, tune=lurking)

    # On the way: a low prowl on swinging arms, and a greedy run with the free hand grabbing ahead.
    low = dict(hips=(0, -0.030, 0), turn=(0, 9, 0), spine=(0, 14, 0), look=(0, 2, 0), shoulders=(2, 0))
    head = lambda size, long, phase: lambda t, q: nudge(q, look=(5 * wave(t, long, phase), 3 * wave(t, long, phase * 2, 2), size * wave(t, long, phase)))
    arms.march("Walk", 1.0, ("Walk_Loop", 1.33333), low, right=lambda a, t: dict(swing=5 + 20 * a, out=15, turn=14, bend=30 + 9 * a, along=(-0.14, -0.12 + 0.34 * a, 0.95)), left=lambda a, t: dict(swing=7 + 25 * a, out=15, turn=20, bend=33 + 14 * a, palm=35, flex=12, grip=0.4),
               gait=gait(1.0, 9, 14, 5, 0.012, bob=0.010, line=1.35, right=0, left=0, more=head(9, 1.0, 0.1)), frame="half")
    dash = dict(knees=0.05, hips=(0, -0.030, 0), turn=(0, 4, 0), spine=(0, 0, 0), look=(0, 4, 0), shoulders=(4, 2))
    arms.march("Run", 0.6, ("Sprint_Loop", 0.66667), dash, right=lambda a, t: dict(swing=-6 + 36 * a, out=18, turn=12, bend=68 + 14 * a, along=(-0.14, 0.45 + 0.35 * a, 0.88)), left=lambda a, t: dict(swing=10 + 46 * a, out=17, turn=12, bend=62 + 4 * a, palm=50, flex=4, grip=0.3),
               gait=gait(0.6, 8, 13, 5, 0.008, bob=0.006, phase=0.37, line=1.25, right=0, left=0, more=head(7, 0.6, 0.1)), phase=0.37, frame="half")

    # He shakes the hook at the sky and roars.
    dip = arms(change(ready, hips=(0, -0.125, -0.030), turn=(6, 26, 0), spine=(0, 36, 0), look=(0, 22, 0)), dict(swing=34, out=20, turn=30, bend=104, along=(-0.20, 0.85, 0.48)), dict(swing=36, out=16, turn=42, bend=98, palm=20, flex=10, grip=0.75))
    howl = arms(change(f.rest, hips=(0, -0.018, 0.010), turn=(4, -6, 0), spine=(0, -16, 0), look=(0, -30, 0), shoulders=(8, 16), **planted((0.120, 0.085), (-0.115, -0.045), (28, -30), 0.4)),
                dict(swing=146, out=22, turn=0, bend=40, along=(-0.05, 0.92, -0.38)), dict(swing=22, out=48, turn=-18, bend=62, palm=-20, flex=18, grip=0.4))

    def howling(t, q):
        a = bump(t, 0.42, 1.38, 0.10)
        q = flex(q, RightUpperArm=(0, 6 * a * wave(t, 0.26667, 0.1), 8 * a * wave(t, 0.26667)), RightLowerArm=(9 * a * wave(t, 0.26667, -0.1), 0, 0), LeftUpperArm=(4 * a * wave(t, 0.2), 0, 3 * a * wave(t, 0.2, 0.3)))
        return nudge(q, hips=(0, 0.006 * a * wave(t, 0.2), 0), spine=(3 * a * wave(t, 0.4), 2.5 * a * wave(t, 0.2), 0), look=(9 * a * wave(t, 0.26667), 3 * a * wave(t, 0.13333), 8 * a * wave(t, 0.26667, 0.2)))
    f.flail("Taunt", [(0, ready), (0.28, dip, "flow"), (0.50, howl, "snap"), (0.95, nudge(howl, hips=(0, 0.004, 0), look=(0, -4, 0)), "flow"), (1.36, howl, "hold"), (1.70, ready)], hips=0.03, spine=0.02, look=0.0, tune=howling,
            steps=[("right_foot", 0.24, 0.48, (-0.095, -0.105), (-0.115, -0.045), -42, -30, 0.05), ("right_foot", 1.42, 1.64, (-0.115, -0.045), (-0.095, -0.105), -30, -42, 0.03), ("left_foot", 1.36, 1.56, (0.120, 0.085), (0.095, 0.115), 28, 14, 0.03)])

    # A start, a sniff, and there it is.
    start = arms(change(nudge(stand, hips=(0.01, 0.050, -0.01)), spine=(4, 6, 0), look=(24, -10, 14), shoulders=(16, 16), left_foot=dict(lift=0.018, pitch=14), right_foot=dict(lift=0.018, pitch=14)),
                 dict(swing=18, out=26, turn=6, bend=62, along=(-0.20, 0.40, 0.88)), dict(swing=22, out=32, turn=6, bend=72, palm=40, flex=-18, grip=0.05))
    peer = arms(change(nudge(stand, hips=(0.0, -0.030, 0.015)), turn=(10, 24, 0), spine=(-4, 28, 0), look=(0, -4, 20), shoulders=(6, 6)), dict(swing=16, out=17, turn=14, bend=44, along=(-0.12, 0.0, 0.98)), {**hanging, "swing": 30, "bend": 46})
    f.flail("Alert", [(0, stand), (0.13, start, "snap"), (0.27, change(start, hips=(-0.002, -0.052, -0.045), left_foot=dict(lift=0.0, pitch=0), right_foot=dict(lift=0.0, pitch=0)), "flow"), (0.50, peer, "flow"), (0.68, nudge(peer, look=(0, -2, -30)), "snap"), (1.0, ready)], hips=0.02, spine=0, look=0.03,
            steps=[("left_foot", 0.62, 0.84, (0.105, 0.060), (0.095, 0.115), 28, 14, 0.04), ("right_foot", 0.74, 0.96, (-0.085, -0.045), (-0.095, -0.105), -24, -42, 0.04)])

    # The wide swing: wound up like a spring, held for a moment, and let go.
    coil = arms(change(ready, hips=(-0.030, -0.120, -0.075), turn=(-44, 16, -4), spine=(-32, 20, -6), look=(4, 4, -10), shoulders=(4, 8), left_foot=dict(pitch=0, lift=0.05), right_foot=dict(yaw=-62)),
                dict(swing=-14, out=56, turn=-14, bend=78, along=(-0.35, 0.85, -0.25)), dict(swing=64, out=8, turn=34, bend=44, palm=65, flex=6, grip=0.3))
    sweep_by = arms(change(ready, hips=(0.0, -0.105, 0.030), turn=(6, 20, 0), spine=(8, 18, 0), look=(0, 4, 0), shoulders=(4, 4), left_foot=dict(at=(0.105, 0.165), yaw=10), right_foot=dict(pitch=24, yaw=-30)),
                    dict(swing=44, out=48, turn=14, bend=34, along=(-0.86, 0.30, 0.42)), dict(swing=34, out=36, turn=20, bend=60, palm=40, flex=6, grip=0.3))
    struck = arms(change(sweep_by, hips=(0.012, -0.115, 0.070), turn=(30, 24, 4), spine=(26, 20, 5), look=(2, 8, 4), right_foot=dict(pitch=42, yaw=-14)), dict(swing=70, out=6, turn=42, bend=18, along=(-0.45, 0.05, 0.89)), dict(swing=-8, out=46, turn=8, bend=48, palm=20, flex=10, grip=0.35))
    past = arms(change(struck, hips=(0.030, -0.110, 0.075), turn=(54, 24, 8), spine=(38, 20, 8), look=(16, 12, 10), right_foot=dict(pitch=52, yaw=6)), dict(swing=62, out=-20, turn=58, bend=52, along=(0.30, 0.45, 0.84)), dict(swing=-34, out=34, turn=10, bend=54, palm=10, flex=12, grip=0.4))
    home = arms(change(ready, hips=(0.004, -0.100, 0.005), turn=(30, 22, 3), spine=(8, 24, 3), look=(4, 6, 3)), dict(swing=40, out=8, turn=44, bend=96, along=(-0.02, 0.92, 0.38)), dict(swing=6, out=28, turn=16, bend=66, palm=35, flex=10, grip=0.4))
    lx, lz, rx, rz = 0.095, 0.115, -0.095, -0.105
    f.flail("Attack1", [(0, ready), (0.30, coil, "flow"), (0.58, nudge(coil, hips=(-0.006, -0.010, -0.010), turn=(-5, 0, 0)), "hold"), (0.715, sweep_by, "snap"), (0.80, struck, "flow"), (0.90, past, "flow"), (1.00, nudge(past, hips=(-0.006, 0.006, -0.012), look=(-10, -4, -8)), "flow"), (1.18, home, "flow"), (1.35, ready)], hips=0.05, spine=0.03, look=0.02,
            tune=lambda t, q: nudge(flex(q, RightUpperArm=(1.6 * bump(t, 0.25, 0.62) * wave(t, 0.1), 0, 2 * bump(t, 0.25, 0.62) * wave(t, 0.13333))), spine=(shake(t, 0.80, 2), 0, 0)),
            steps=[("left_foot", 0.10, 0.30, (lx, lz), (lx - 0.01, lz - 0.02), 14, 4, 0.0), ("left_foot", 0.54, 0.74, (lx - 0.01, lz - 0.02), (0.105, 0.165), 4, 10, 0.055), ("left_foot", 1.10, 1.30, (0.105, 0.165), (lx, lz), 10, 14, 0.035)])

    # The leap: down into the knees with both arms thrown back, up with the hook over the head, and down with all he has.
    squat = arms(change(ready, hips=(0.0, -0.200, -0.060), turn=(4, 30, 0), spine=(-6, 30, 0), look=(0, -6, 0), shoulders=(4, 4), left_foot=dict(at=(0.105, 0.055), pitch=16, pole=(0.6, 0, 1)), right_foot=dict(at=(-0.105, -0.055), pitch=26, yaw=-30, pole=(-0.6, 0, 1))),
                 dict(swing=-62, out=26, turn=6, bend=36, along=(-0.25, 0.45, 0.85)), dict(swing=-60, out=26, turn=6, bend=32, palm=10, flex=8, grip=0.4))
    launch = arms(change(ready, hips=(0.0, 0.030, 0.030), turn=(-6, -4, 0), spine=(-10, -20, -4), look=(0, 14, 0), shoulders=(10, 16), left_foot=dict(at=(0.095, 0.050), lift=0.060, pitch=46, yaw=10, pole=(0.3, 0, 1)), right_foot=dict(at=(-0.095, -0.080), lift=0.060, pitch=58, yaw=-14, pole=(-0.3, 0, 1))),
                  dict(swing=138, out=16, turn=6, bend=52, along=(-0.05, 0.30, -0.95)), dict(swing=104, out=24, turn=12, bend=34, palm=70, flex=-10, grip=0.12))
    air = arms(change(launch, hips=(0.0, 0.105, 0.045), turn=(-4, 8, 0), spine=(-8, -18, -3), look=(0, 26, 0), left_foot=dict(at=(0.105, 0.120), lift=0.205, pitch=30, pole=(0.5, 0.2, 1)), right_foot=dict(at=(-0.100, -0.120), lift=0.235, pitch=66, pole=(-0.5, 0.2, 1))),
               dict(swing=156, out=16, turn=6, bend=74, along=(-0.05, -0.15, -0.98)), dict(swing=90, out=30, turn=14, bend=36, palm=70, flex=-10, grip=0.12))
    rake = arms(change(ready, hips=(0.0, -0.165, 0.040), turn=(8, 34, 0), spine=(6, 34, 0), look=(0, 14, 0), shoulders=(2, 2), left_foot=dict(at=(0.110, 0.125), pitch=0, lift=0, yaw=20, pole=(0.55, 0, 1)), right_foot=dict(at=(-0.105, -0.045), pitch=26, lift=0, yaw=-26, pole=(-0.55, 0, 1))),
                dict(swing=56, out=4, turn=24, bend=16, along=(-0.05, 0.22, 0.97)), dict(swing=6, out=36, turn=8, bend=46, palm=30, flex=10, grip=0.35))
    drag = arms(change(rake, hips=(0.006, -0.190, 0.010), turn=(16, 32, 3), spine=(10, 34, 4), look=(0, 6, 4)), dict(swing=24, out=14, turn=16, bend=48, along=(-0.05, 0.25, 0.97)), dict(swing=-6, out=32, turn=10, bend=56, palm=25, flex=10, grip=0.4))

    def leaping(t, q):
        return nudge(flex(q, RightUpperArm=(0, 0, 2 * bump(t, 0.15, 0.5) * wave(t, 0.13333))), hips=(0, 0.004 * bump(t, 0.2, 0.52) * wave(t, 0.1), 0), spine=(0, shake(t, 0.95, 3), 0))
    f.flail("Attack2", [(0, ready), (0.28, squat, "flow"), (0.50, nudge(squat, hips=(0, -0.014, -0.008)), "hold"), (0.62, launch, "snap"), (0.80, air, "flow"), (0.95, rake, "snap"), (1.06, drag, "flow"), (1.24, nudge(drag, hips=(0, 0.012, -0.012), look=(0, -4, 0)), "flow"), (1.60, ready)], hips=0.0, spine=0.03, look=0.02, tune=leaping,
            steps=[("left_foot", 0.06, 0.24, (lx, lz), (0.105, 0.055), 14, 20, 0.03), ("right_foot", 0.10, 0.28, (rx, rz), (-0.105, -0.055), -42, -30, 0.03), ("left_foot", 0.62, 0.93, (0.105, 0.055), (0.110, 0.125), 20, 20, 0.0), ("right_foot", 0.62, 0.93, (-0.105, -0.055), (-0.105, -0.045), -30, -26, 0.0), ("left_foot", 1.24, 1.40, (0.110, 0.125), (lx, lz), 20, 14, 0.02), ("right_foot", 1.34, 1.54, (-0.105, -0.045), (rx, rz), -26, -42, 0.03)])

    brawls.hits(f, ready, arms=dict(HitA=arms.at(dict(swing=30, out=46, turn=-8, bend=82, along=(-0.30, 0.90, 0.20)), dict(swing=58, out=22, turn=36, bend=92, palm=40, flex=-10, grip=0.15)),
                                    HitB=arms.at(dict(swing=46, out=24, turn=18, bend=98, along=(-0.15, 0.95, 0.10)), dict(swing=36, out=48, turn=-4, bend=64, palm=30, flex=-12, grip=0.15))))
    dazed = arms(change(f.rest, hips=(0.0, -0.060, -0.030), turn=(4, 8, 0), spine=(0, 14, 0), look=(0, 14, 0), shoulders=(-6, -6), **planted((0.115, 0.050), (-0.110, -0.030), (30, -30), 0.2)),
                 dict(swing=8, out=14, turn=10, bend=18, along=(-0.14, -0.22, 0.96)), dict(swing=12, out=14, turn=22, bend=18, palm=35, flex=16, grip=0.25))
    brawls.reels(f, dazed)

    flat = lambda x, z, way, edge, pole: {**weapon((x, 0.024, z), way, edge, pole=pole), "right_roll": None}
    claw = lambda at, fingers, thumb, pole, grip: dict(at=at, fingers=fingers, thumb=thumb, pole=pole, grip=grip, on="world")
    brawls.fall_back(f, ready, flung=arms.at(dict(swing=60, out=42, turn=-6, bend=58, along=(-0.30, 0.90, 0.15)), dict(swing=74, out=30, turn=8, bend=46, palm=35, flex=-10, grip=0.1), "chest"),
                     falling=arms.at(dict(swing=78, out=54, turn=-10, bend=42, along=(-0.45, 0.85, 0.20)), dict(swing=94, out=42, turn=0, bend=32, palm=35, flex=-10, grip=0.12), "chest"),
                     lying=dict(slant=20, shaft=flat(-0.470, -0.760, (-0.85, 0.02, -0.5), (0.5, 0, -0.85), (-0.4, 0.15, 0.9)), left=claw((0.460, 0.030, -0.480), (0.85, 0.02, 0.5), (0.5, 0.1, -0.85), (0.3, 0.1, -0.9), 0.35)))
    brawls.spin_down(f, ready, wheeling=arms.at(dict(swing=30, out=60, turn=6, bend=38, along=(-0.60, 0.75, 0.25)), dict(swing=14, out=58, turn=4, bend=40, palm=45, flex=-6, grip=0.1)),
                     falling=arms.at(dict(swing=70, out=26, turn=16, bend=48, along=(-0.15, 0.85, 0.50)), dict(swing=74, out=22, turn=16, bend=44, palm=70, flex=-22, grip=0.05)),
                     lying=dict(slant=20, shaft=flat(0.400, -0.860, (0.55, 0.02, -0.83), (0.83, 0, 0.55), (0.9, 0.3, 0.5)), left=claw((-0.330, 0.026, -0.890), (-0.25, -0.05, -0.97), (0.95, 0, -0.25), (-0.9, 0.3, 0.5), 0.3)))
    limp = lambda s: arms.at(dict(swing=8 + s, out=20, turn=10, bend=38, along=(-0.20, 0.45, 0.87)), dict(swing=6 + s, out=18, turn=18, bend=30, palm=35, flex=16, grip=0.2))
    brawls.kneel_down(f, ready, slack=limp(4), swaying=limp(-4),
                      lying=dict(slant=20, shaft=flat(-0.440, 0.480, (-0.55, 0.02, 0.83), (-0.83, 0, -0.55), (-0.6, 0.3, -0.8)), left=claw((0.330, 0.026, 0.020), (0.55, -0.05, -0.83), (-0.83, 0, -0.5), (0.9, 0.3, 0.4), 0.3)))
    # Over the wall and out of the air.
    raised = dict(swing=142, out=34, turn=2, bend=62, along=(-0.10, 0.72, -0.68))
    crouch = raids.climbs(f, arms, ready, dict(swing=26, out=34, turn=16, bend=58, along=(-0.20, 0.62, 0.76)))
    raids.leaps(f, arms, ready, crouch, (dict(swing=132, out=24, turn=4, bend=60, along=(-0.10, 0.80, -0.58)), dict(swing=74, out=52, turn=4, bend=34, palm=60, flex=-10, grip=0.12), dict(swing=20, out=34, turn=8, bend=60, along=(-0.35, 0.60, 0.72)), dict(swing=52, out=24, turn=14, bend=34, palm=70, flex=-14, grip=0.12)))
    raids.falls(f, arms, ready, raised, dict(swing=-34, out=62, turn=-10, bend=44, along=(-0.55, 0.60, -0.58)), 0.12)
    pounce(f, arms, ready)
    p.clips = f.clips


def pounce(f, arms, ready):
    """The great leap: everything he has goes far behind his head, and all of it comes down at once."""
    from act import change
    from fights import nudge, shake
    from limbs import legs

    lx, lz, rx, rz = 0.095, 0.115, -0.095, -0.105
    foot = lambda x, z, yaw=0, lift=0.0, pitch=0, pole=(0, 0, 1): dict(at=(x, z), yaw=yaw, lift=lift, pitch=pitch, pole=pole)
    squat = arms(change(ready, hips=(0.0, -0.215, -0.050), turn=(4, 40, 0), spine=(-4, 30, 0), look=(0, -8, 0), shoulders=(4, 4), left_foot=foot(lx + 0.010, lz - 0.020, 16, 0, 12, (0.6, 0, 1)), right_foot=foot(rx - 0.010, rz, -34, 0, 30, (-0.6, 0, 1))),
                 dict(swing=-66, out=24, turn=6, bend=30, along=(-0.20, 0.45, 0.87)), dict(swing=-64, out=24, turn=6, bend=28, palm=10, flex=8, grip=0.4))
    launch = arms(change(ready, hips=(0.0, 0.035, 0.040), turn=(0, 10, 0), spine=(0, -16, 0), look=(0, 8, 0), shoulders=(12, 12), left_foot=foot(0.080, 0.020, 10, 0.060, 52, (0.3, 0, 1)), right_foot=foot(-0.080, -0.110, -12, 0.065, 62, (-0.3, 0, 1))),
                  dict(swing=128, out=14, turn=6, bend=40, along=(-0.05, 0.75, -0.66)), dict(swing=124, out=14, turn=8, bend=42, palm=40, flex=0, grip=0.5))
    # Bent like a bow, from the heels over the belly to the point of the hook.
    back = dict(swing=172, out=8, turn=10, bend=76, along=(0.04, -0.62, -0.78))
    claw = dict(swing=170, out=8, turn=12, bend=78, palm=30, flex=14, grip=0.6)
    bow = legs(arms(change(ready, hips=(0.0, 0.060, 0.060), turn=(0, 14, 0), spine=(0, -52, 0), look=(0, 4, 0), shoulders=(20, 20)), back, claw, "chest"), dict(swing=-20, out=8, turn=8, bend=84, point=46, toes=16), dict(swing=-34, out=8, turn=8, bend=98, point=48, toes=18))
    more = legs(arms(nudge(bow, hips=(0, 0.004, 0.004), turn=(0, 3, 0), spine=(0, -5, 0), look=(0, 6, 0)), dict(back, swing=175, bend=80), dict(claw, swing=173, bend=82), "chest"), dict(swing=-24, out=8, turn=8, bend=90, point=48, toes=18), dict(swing=-38, out=8, turn=8, bend=104, point=50, toes=20))
    snap = legs(arms(change(ready, hips=(0.0, 0.020, 0.030), turn=(0, 26, 0), spine=(0, 14, 0), look=(0, 24, 0), shoulders=(8, 10)), dict(swing=126, out=6, turn=14, bend=34, along=(-0.02, 0.90, 0.30)), dict(swing=118, out=10, turn=14, bend=36, palm=70, flex=-10, grip=0.2)), dict(swing=42, out=14, turn=12, bend=50, point=0), dict(swing=6, out=12, turn=10, bend=58, point=30))
    struck = arms(change(ready, hips=(0.0, -0.215, 0.040), turn=(4, 42, 0), spine=(2, 36, 0), look=(0, 8, 0), shoulders=(0, 0), left_foot=foot(0.120, 0.135, 20, 0, 0, (0.6, 0, 1)), right_foot=foot(-0.115, -0.090, -28, 0, 36, (-0.6, 0, 1))),
                  dict(swing=62, out=4, turn=24, bend=14, along=(-0.04, 0.20, 0.98)), dict(swing=58, out=16, turn=16, bend=26, palm=74, flex=-16, grip=0.15))
    dragged = arms(change(struck, hips=(0.006, -0.230, 0.005), turn=(12, 40, 2), spine=(8, 34, 3), look=(0, 0, 4)), dict(swing=20, out=14, turn=16, bend=54, along=(-0.05, 0.34, 0.94)), dict(swing=10, out=30, turn=10, bend=84, palm=35, flex=8, grip=0.35))
    f.flail("Pounce", [(0, ready), (0.22, squat, "flow"), (0.31, nudge(squat, hips=(0, -0.012, -0.006)), "hold"), (0.39, launch, "snap"), (0.55, bow, "flow"), (0.75, more, "flow"), (0.90, snap, "flow"), (0.98, struck, "flow"), (1.06, nudge(struck, hips=(0, -0.014, 0), spine=(0, 4, 0)), "flow"), (1.22, dragged, "flow"), (1.55, ready)], hips=0, spine=0, look=0, free=[(0.39, 0.98)], tune=lambda t, q: nudge(q, spine=(0, shake(t, 0.98, 4), 0)),
            steps=[("left_foot", 1.24, 1.40, (0.120, 0.135), (lx, lz), 20, 14, 0.02), ("right_foot", 1.34, 1.52, (-0.115, -0.090), (rx, rz), -28, -42, 0.03)])
