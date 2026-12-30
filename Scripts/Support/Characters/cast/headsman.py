"""An iron headsman of the Chain legion: a head taller than a tall man and twice as wide, an iron helm with nothing to see but the glow behind its slit, and an axe that was made for one stroke."""
import math

import numpy as np

import brutes as b
import garments as g
import surface
from cast import soldier
from skin import rgb
from surface import Piece, catmull, lerp, sweep, unit

black = "#2a2522"
hide = "#3b251c"
blood = "#5c1d16"


def helm(p):
    """A great helm: a riveted iron pot down to the chin, a ridge over its crown, two swept horns and a slit full of fire."""
    head = p.h.v[p.body_vertices]
    neck = p.joint["Head"]
    mine = head[(head[:, 1] > p.y("neck+0.035")) & (np.abs(head[:, 0]) < 0.2)]
    top = mine[:, 1].max()
    eye = p.h.joint("joint-l-eye")[1]
    low = p.y("neck+0.045")
    center = np.array([0.0, 0.0, (mine[:, 2].max() + mine[:, 2].min()) / 2])
    wide = np.abs(mine[:, 0]).max() + 0.022
    deep = (mine[:, 2].max() - mine[:, 2].min()) / 2 + 0.022
    heights = [low, lerp(low, eye, 0.35), eye - 0.032, eye, eye + 0.034, lerp(eye, top, 0.62), top + 0.004, top + 0.03, top + 0.042]
    shares = [1.06, 1.0, 0.99, 1.02, 1.03, 0.98, 0.74, 0.42, 0.02]
    columns = 24
    a = np.linspace(0, 2 * math.pi, columns, endpoint=False)
    # A keel down the face.
    keel = 1 + 0.14 * np.exp(-((np.angle(np.exp(1j * a)) / 0.35) ** 2))
    grid = np.array([np.stack([np.sin(a) * wide * s, a * 0 + y, center[2] + np.cos(a) * deep * s * (keel if s > 0.5 else 1)], 1) for y, s in zip(heights, shares)])
    w = p.only("Head")
    v = grid.reshape(-1, 3)
    dome = Piece(v, surface.grid_faces(len(heights), columns, True), np.tile(w, (len(v), 1)), surface.grid_uv(len(heights), columns, True) * (0.7, 0.25), material="iron", color="#57504b", wear=0.85)
    if (dome.normals() * (v - (center + (0, eye, 0)))).sum() < 0:
        dome.flip()
    dome.sharp = math.radians(40)
    p.add(dome)
    front = center[2] + deep * 1.02 * 1.14
    ring = lambda row, lift: grid[row] + unit((grid[row] - (center + (0, heights[row], 0))) * (1, 0, 1)) * lift
    # Bands around it, studded.
    for row, high in ((0, 0.04), (5, 0.03)):
        path = ring(row, 0.004)
        out = unit((path - (center + (0, heights[row], 0))) * (1, 0, 1))
        weights = np.tile(w, (columns, 1))
        p.add(sweep(path, surface.strap_profile(high, 0.012, 0.35), out, closed=True, weights=weights, material="rust", color=b.rust, wear=0.75))
        g.studs(p, path + out * 0.012, out, weights, 0.0075, 0.05, closed=True, sides=6, material="iron", color=b.iron, wear=0.9)
    # The slit: black iron around it and the fire behind.
    half = wide * 0.78
    xs = np.linspace(-half, half, 17)
    line = lambda y, lift: np.array([(x, y, center[2] + deep * 1.02 * math.sqrt(max(1 - (x / (wide * 1.02)) ** 2, 0)) * (1 + 0.14 * math.exp(-((math.asin(x / (wide * 1.02)) / 0.35) ** 2))) + lift) for x in xs])
    weights = np.tile(w, (17, 1))
    p.add(sweep(line(eye, 0.002), surface.strap_profile(0.042, 0.006, 0.2), (0, 0, 1), weights=weights, material="plain", color="#0c0807"))
    for x0, x1 in ((-0.86, -0.16), (0.16, 0.86)):
        part = line(eye, 0.009)[(xs >= x0 * half) & (xs <= x1 * half)]
        glow = sweep(part, surface.strap_profile(0.017, 0.004, 0.45), (0, 0, 1), weights=np.tile(w, (len(part), 1)))
        glow.surface, glow.looks["colors"] = "Glow", np.tile(rgb("#e8300a"), (len(glow.v), 1))
        p.pieces.append(glow)
    for up in (0.028, -0.028):
        p.add(sweep(line(eye + up, 0.006), surface.strap_profile(0.014, 0.012, 0.35), (0, 0, 1), weights=weights, material="iron", color=b.iron, wear=0.9))
    # A bar from brow to chin, and holes to breathe through.
    bar = catmull([(0, eye + 0.07, front - 0.012), (0, eye, front + 0.016), (0, lerp(eye, low, 0.6), front + 0.002), (0, low + 0.004, front - 0.004)], 8)
    p.add(sweep(bar, surface.strap_profile(0.024, 0.012, 0.35), (0, 0, 1), weights=np.tile(w, (8, 1)), material="rust", color=b.rust, wear=0.8))
    for x in (-0.042, -0.024, 0.024, 0.042):
        for k in range(3):
            y = eye - 0.058 - k * 0.022
            z = center[2] + deep * 1.0 * math.sqrt(1 - (x / wide) ** 2) * 1.11
            p.place(g.disc(0.0062, 0.004, sides=8, material="plain", color="#0c0807"), (x, y, z), out=(x * 4, 0, 1), snap=False, w=w)
    # Horns that sweep out and then forward.
    for sign in (1, -1):
        o = np.array([sign * wide * 0.96, eye + 0.05, center[2]])
        horn = catmull([o + (-sign * 0.012, 0, 0), o + (sign * 0.085, 0.012, -0.005), o + (sign * 0.14, 0.075, 0.015), o + (sign * 0.13, 0.15, 0.075)], 10)
        thick = np.interp(np.linspace(0, 1, 10), [0, 0.2, 0.7, 1], [0.036, 0.031, 0.017, 0.001])
        p.add(surface.tube(horn, thick, 9, (0, 0, 1), weights=np.tile(w, (10, 1)), material="bone", color="#6e5c40", dirt=1.0))
        p.place(g.stand(surface.lathe([(0.034, -0.01), (0.044, -0.008), (0.044, 0.01), (0.034, 0.012)], 10, material="rust", color=b.rust)), o + (sign * 0.004, 0, 0), out=(sign, 0.1, 0), snap=False, w=w)


def axe():
    """A headsman's axe: a haft as long as a child, a blade as wide as a chest and a spike on its back."""
    pieces = g.handle(-0.24, 0.80, 0.026, "#38210f", turns=9)
    pieces.append(surface.lathe([(0.0, -0.31), (0.03, -0.30), (0.04, -0.27), (0.03, -0.24), (0.0, -0.235)], 8, material="iron", color=b.iron))
    pieces.append(surface.lathe([(0.0, 0.80), (0.03, 0.80), (0.033, 1.02), (0.024, 1.06), (0.0, 1.15)], 8, material="iron", color=b.iron, wear=0.9))
    blade = [(0.022, 0.99), (0.10, 1.015), (0.20, 1.09), (0.285, 1.13), (0.345, 1.02), (0.365, 0.88), (0.34, 0.74), (0.27, 0.61), (0.19, 0.55), (0.165, 0.66), (0.11, 0.76), (0.022, 0.81)]
    pieces.append(b.edged(surface.blade(blade, 0.03, 0.05, material="iron", color="#77706a", wear=0.95)))
    pieces.append(b.edged(surface.blade([(-0.022, 0.95), (-0.09, 0.945), (-0.19, 0.89), (-0.09, 0.855), (-0.022, 0.85)], 0.03, 0.02, material="rust", color=b.rust, wear=0.85)))
    for y in (0.80, 0.99):
        pieces.append(surface.lathe([(0.03, y - 0.018), (0.042, y - 0.012), (0.042, y + 0.012), (0.03, y + 0.018)], 10, material="rust", color=b.rust, wear=0.8))
    return pieces


def make(source, aim):
    p = b.body(source, aim, "headsman",
               dict(muscle=1.0, weight=0.8, height=0.75, details={
                   "torso/torso-vshape": 0.7, "torso/torso-scale-horiz": 1.5, "torso/torso-scale-depth": 0.9, "torso/torso-muscle-dorsi": 1.0, "torso/torso-muscle-pectoral": 0.8, "stomach/stomach-tone": 0.2,
                   "arms/upperarm-muscle": 1.0, "arms/upperarm-shoulder-muscle": 1.0, "arms/upperarm-scale-horiz": 0.7, "arms/upperarm-scale-depth": 0.7, "arms/lowerarm-fat": 0.6, "neck/neck-scale-horiz": 1.0, "neck/neck-scale-depth": 0.8,
                   "legs/upperleg-scale-horiz": 0.6, "legs/upperleg-scale-depth": 0.5, "legs/lowerleg-scale-horiz": 0.6, "legs/lowerleg-scale-depth": 0.5, "arms/measure-lowerarm-length": 1.0, "arms/measure-upperarm-length": 0.8, "legs/measure-upperleg-height": -0.4, "legs/measure-lowerleg-height": -0.3}),
               dict(skin="#7a6a5c", shade="#3b2c25", muscle=1.0, muscle_parts=("chest", "back", "limbs"), roughness=0.56, seed=4), seed=11, tall=2.3, head=1.06, hands=1.35, feet=1.25)
    p.eye_bones()
    p.weapon_bones()
    y = p.y
    leather = dict(material="leather", color=hide, wear=0.65)
    b.lean(p, soldier.trousers(p, black, bag=0.012, end=0.62, wrinkle=0.012), 0.35)
    g.boots(p, top=0.8, offset=0.016, rows=14, columns=16, wrinkle=0.006, color="#1f1613", sole=0.03, heel_size=0.04, heel_tip=1.0, bulk=0.012)
    helm(p)
    b.collar(p, radius=0.115, height=0.065, thick=0.018, hanging=0.0, seed=6, spikes=11, ahead=0.012)

    # A wide belt with a buckle the size of a fist, and the apron of his trade.
    low = lambda a: y("hip+0.075") - 0.03 * np.cos(np.radians(a))
    belt = g.belt(p, low, width=0.11, thick=0.016, lift=0.016, count=48, **leather)
    ridge, out, w = belt.path, belt.out, belt.path_w
    for shift in (0.034, -0.034):
        g.studs(p, ridge + (0, shift, 0), out, w, 0.009, 0.065, closed=True, sides=6, material="iron", color=b.iron, wear=0.85)
    front = ridge[np.argmax(ridge[:, 2])]
    p.place(g.disc(0.085, 0.025, ((1.0, 0.35), (0.86, 1.0), (0.74, 0.5), (0.35, 0.6), (0.0, 0.9)), 14, material="rust", color=b.rust, wear=0.8), front + (0, 0, -0.004), out=(0, 0.05, 1), snap=False, w=w[0])
    for piece in b.skull(0.05):
        p.place(piece, front + (0, 0, 0.026), out=(0, 0.05, 1), snap=False, w=w[0])
    path = (ridge - out * 0.004, out)
    g.panel(p, "Front", (-34, 34), y("hip+0.04"), 0.62, columns=11, rows=12, chains=1, joints=4, folds=1.0, fold_depth=0.012, lift=0.018, hem=lambda u: g.ragged(u, 0.08, 5, 3), path=path, seed=2, material="leather", color="#2b1a14", wear=0.7, dirt=1.0)
    g.panel(p, "Back", (142, 218), y("hip+0.04"), 0.52, columns=9, rows=10, chains=1, joints=3, folds=1.5, fold_depth=0.016, hem=lambda u: g.ragged(u, 0.14, 5, 8), path=path, seed=5, material="linen", color=blood)
    for side, sign in g.sides:
        for k, degrees in enumerate((55, 88, 119)):
            a = math.radians(degrees * sign)
            d = np.array([math.sin(a), 0, math.cos(a)])
            o = ridge[np.argmax(out @ d)]
            tall, wide = (0.3, 0.34, 0.27)[k], 0.12
            plate = surface.extrude([(-wide / 2, 0.02), (wide / 2, 0.02), (wide * 0.56, -tall * 0.62), (wide * 0.12, -tall), (-wide * 0.2, -tall * 0.9), (-wide * 0.55, -tall * 0.6)], 0.012, 0.004, material="iron", color="#4d433d" if k % 2 else b.rust, wear=0.8)
            share = p.only("Hips") * 0.55 + p.only(f"{side}UpperLeg") * 0.45
            p.place(plate, o + d * 0.016 + (0, -0.03, 0), out=d + (0, 0.2, 0), snap=False, w=share)
            for x in (-0.038, 0.038):
                p.place(g.stud(0.011, sides=6, material="iron", color=b.iron, wear=0.9), o + d * 0.026 + np.cross((0, 1, 0), d) * x + (0, -0.026, 0), out=d + (0, 0.2, 0), snap=False, w=share)

    # Iron on both shoulders, spiked, held by straps with chains slung over them.
    for side, sign in g.sides:
        shoulder = p.joint[f"{side}UpperArm"]
        center = shoulder + (sign * 0.008, 0.012, 0)
        plates = g.plate(p, side, center, (0.165, 0.15, 0.162), angles=(-88, 88), reach=(2, 104), lames=3, step=0.016, tilt=8, rows=5, columns=13, thick=0.01, material="rust", color="#4f3d30", wear=0.85)
        for up, turn, long in ((16, 0, 0.14), (46, -38, 0.09), (46, 38, 0.09), (58, 0, 0.12)):
            a, c = math.radians(up), math.radians(turn)
            d = np.array([sign * math.sin(a) * math.cos(c), math.cos(a), math.sin(c) * math.sin(a)])
            p.place(b.spike(long, 0.022), center + d * (0.167, 0.152, 0.164), out=d, snap=False, w=plates[0].w[0])
    chest = p.joint["UpperChest"][2]
    snap = lambda points: [p.body.nearest(np.array([q]))[0][0] for q in points]
    for sign in (1, -1):
        points = [(sign * 0.18, y("shoulder+0.03"), chest + 0.05), (sign * 0.09, y("bust+0.02"), chest + 0.22), (-sign * 0.05, y("under-0.02"), chest + 0.2), (-sign * 0.17, y("under-0.09"), chest + 0.1), (-sign * 0.2, y("under-0.1"), chest - 0.08),
                  (-sign * 0.05, y("under"), chest - 0.24), (sign * 0.09, y("bust+0.04"), chest - 0.22), (sign * 0.18, y("shoulder+0.03"), chest - 0.07)]
        s = p.strap(snap(points), 0.07, 0.01, every=0.035, lift=0.005, closed=True, **leather)
        links = s.v.reshape(-1, 6, 3)[:, 3:5].mean(1)
        links = np.concatenate([links, links[:1]])
        spots = p.body.nearest(links)
        b.chain(p, links + spots[1] * (0.016 + 0.006 * (sign > 0)), size=0.066, wire=0.0105)
    middle = np.array([0, y("bust-0.05"), 0.0])
    middle[2] = p.body.outer((0, middle[1], chest), (0, 0, 1), 0.6) + chest
    p.place(g.stand(surface.lathe([(0.05, 0.0), (0.085, 0.0), (0.085, 0.022), (0.05, 0.022)], 14, material="rust", color=b.rust, wear=0.8)), middle, lift=0.026)
    for side in ("Left", "Right"):
        b.shackle(p, side, t=0.55, width=0.14, thick=0.016)
        b.shackle(p, side, t=0.9, width=0.05, thick=0.014, hanging=0.16 if side == "Left" else 0.0, name="Wrist")
        g.cuff_ring(p, side, "UpperArm", 0.66, width=0.055, thick=0.012, lift=0.005, columns=18, **leather)
    g.hold(p, axe())
    return p


beats = {"Attack1": 0.9, "Attack2": 0.8, "Taunt": 0.6, "HitA": 0.07, "HitB": 0.07, "GuardHit": 0.05, "DieA": 0.62, "Crash": 0.05, "Slam": (0.88, 1.72), "Whirl": (0.50, 0.95, 1.28), "LeapSlam": 0.94, "Kick": 0.47, "LockBroken": 0.05, "KneeHit": (0.08, 0.36), "HelmHit": 0.06, "Execute": 1.70, "Pound": (0.45, 1.72)}


def acts(p, libraries):
    """In no hurry at all: every stroke is wound up where it can be seen, and nothing stops it once it falls. He carries the axe in one hand and fights with both."""
    import brawls
    from act import breathe, change
    from brawls import planted, weapon
    from fights import Fighter, gait, nudge, shake
    from gestures import bump
    from limbs import Grip, Limbs
    from moves import wave

    f = Fighter(p, libraries, 0.5)
    arms = Limbs(f)
    # Where the left hand holds the haft, in meters from the right one: below it to strike, above it to carry and to ward.
    low, high = -0.175, 0.40

    grip = Grip(arms, low)
    both, alone, clasped = grip.both, grip.alone, grip.kept

    # The head of the axe rests low at his side, and the other hand hangs half closed.
    hanging = dict(swing=2, out=16, turn=28, bend=20, palm=20, flex=12, grip=0.55)
    stand = alone(change(f.rest, hips=(0.0, -0.025, -0.015), turn=(8, 0, 0), spine=(-3, 8, 0), look=(0, 6, 0), shoulders=(0, -2), **planted((0.120, 0.040), (-0.120, -0.030), (20, -20))),
                  dict(swing=0, out=17, turn=8, bend=16, along=(-0.20, -0.36, 0.91)), hanging)

    def looming(t, q):
        # The weight goes from foot to foot; the shoulders heave with every breath.
        a = wave(t, 3.6)
        q = nudge(breathe(q, t, 1.8, 2.4), look=(9 * wave(t, 3.6, -0.06), 0, 2 * a), hips=(0.010 * a, -0.002 * wave(t, 3.6, 0, 2), 0), turn=(0, 0, 1.5 * a), spine=(0, 0, -1.5 * a))
        return nudge(q, shaft=(0, 0.003 * wave(t, 1.8), 0.006 * wave(t, 3.6, 0.2)), left=(0, 0.003 * wave(t, 1.8), 0.006 * wave(t, 3.6, 0.3)))
    f.loop("Idle", 3.6, stand, tune=looming)

    footing = planted((0.125, 0.125), (-0.130, -0.110), (16, -46), 0.4)
    ready = both(change(f.rest, hips=(0.0, -0.075, -0.030), turn=(-24, 6, 0), spine=(-8, 12, 0), look=(0, 4, 0), shoulders=(4, 6), **footing), dict(swing=14, out=20, turn=38, bend=96, along=(-0.42, 0.88, -0.10)))
    f.loop("Ready", 2.2, ready, tune=clasped(lambda t, q: nudge(breathe(q, t, 1.1, 2.0), hips=(0.012 * wave(t, 2.2), 0.006 * wave(t, 1.1), 0), turn=(2 * wave(t, 2.2, 0.1), 0, 1.5 * wave(t, 2.2)), shaft=(0.004 * wave(t, 2.2, 0.1), 0.008 * wave(t, 1.1, 0.2), 0.008 * wave(t, 2.2)))))

    # He does not hurry, and the floor knows it: the free arm swings like a bell, the axe hardly at all. When he does run, the axe lies across him in both hands.
    sway = lambda long, size: lambda t, q: nudge(q, look=(0, 0, -size * wave(t, long, 0.1)))
    heavy = dict(knees=0.03, hips=(0, -0.025, 0), turn=(0, 2, 0), spine=(0, 2, 0), look=(0, 2, 0), shoulders=(0, -2))
    arms.march("Walk", 1.3, ("Walk_Loop", 1.33333), heavy, right=lambda a, t: dict(swing=2 + 11 * a, out=16, turn=8, bend=20 + 5 * a, along=(-0.16, -0.27 + 0.05 * a, 0.95)), left=lambda a, t: dict(swing=4 + 22 * a, out=15, turn=26, bend=30 + 13 * a, palm=15, flex=10, grip=0.6),
               gait=gait(1.3, 8, 9, 5, 0.018, bob=0.012, line=1.5, right=0, left=0, more=sway(1.3, 5)))
    charge = dict(knees=0.05, hips=(0, -0.030, 0), turn=(0, 0, 0), spine=(0, -11, 0), look=(0, 2, 0), shoulders=(2, 4))
    arms.march("Run", 0.8, ("Jog_Fwd_Loop", 0.93333), charge, right=lambda a, t: dict(swing=-6 + 7 * a, out=20, turn=36, bend=78 + 5 * a, along=(0.62, 0.74, 0.26)), gait=gait(0.8, 6, 6, 4, 0.012, bob=0.012, phase=0.37, line=1.4, right=0, left=0, more=sway(0.8, 4)), phase=0.37, frame="world", hold=(high, (0.8, -0.8, 0.0)))

    # The haft across him, to take a sword on it.
    guard = both(change(ready, hips=(0.0, -0.095, -0.045), turn=(-8, 2, 0), spine=(-2, 8, 0), look=(0, 8, 0), shoulders=(8, 10)), dict(swing=14, out=30, turn=20, bend=92, along=(0.92, 0.36, 0.16)), high + 0.20, (0.9, -0.8, -0.2))
    f.loop("Guard", 2.0, guard, tune=clasped(lambda t, q: breathe(q, t, 1.0, 1.4)))
    jolt = nudge(guard, hips=(0.0, -0.016, -0.045), turn=(3, -7, 0), spine=(3, -10, 0), look=(0, -8, 4), shaft=(-0.006, 0.010, -0.050))
    f.flail("GuardHit", [(0, guard), (0.055, jolt, "snap"), (0.14, nudge(jolt, hips=(0, -0.006, -0.004)), "flow"), (0.36, guard)], hips=0, spine=0, look=-0.01, tune=clasped(lambda t, q: nudge(q, spine=(shake(t, 0.055, 2.5), 0, 0))))

    # A roar: he gathers himself around the axe, then throws both arms wide and the chest to the sky.
    gather = both(nudge(ready, hips=(0, -0.055, -0.015), turn=(10, 0, 0), spine=(4, 22, 0), look=(0, 14, 0)), dict(swing=30, out=14, turn=48, bend=100, along=(-0.50, 0.85, 0.10)))
    roar = alone(change(ready, hips=(0.0, -0.030, 0.010), turn=(-4, -4, 0), spine=(0, -16, 0), look=(0, -26, 0), shoulders=(12, 14)), dict(swing=20, out=62, turn=-28, bend=62, along=(-0.42, 0.90, 0.05)), dict(swing=18, out=56, turn=-22, bend=58, palm=-40, flex=22, grip=0.55))
    f.flail("Taunt", [(0, ready), (0.30, gather, "flow"), (0.60, roar, "snap"), (1.25, nudge(roar, look=(0, -3, 0)), "hold"), (1.8, ready)], hips=0.03, spine=0.02, look=0.0,
            tune=clasped(lambda t, q: nudge(q, look=(6 * bump(t, 0.6, 1.3, 0.12) * wave(t, 0.23), 0, 5 * bump(t, 0.6, 1.3, 0.12) * wave(t, 0.23, 0.2)), spine=(0, 1.5 * bump(t, 0.6, 1.3, 0.12) * wave(t, 0.2), 0))))

    lx, lz, rx, rz = 0.125, 0.125, -0.130, -0.110
    # The headsman's stroke: the axe goes up past the shoulder and hangs behind the helm, a long look, and down.
    hoist = both(change(ready, hips=(-0.006, -0.055, -0.045), turn=(-20, 0, -2), spine=(-10, 0, -3), look=(2, 4, -2), shoulders=(8, 14)), dict(swing=72, out=18, turn=24, bend=98, along=(-0.25, 0.90, -0.35)))
    lofty = both(change(ready, hips=(-0.010, -0.012, -0.055), turn=(-16, -6, -2), spine=(-6, -18, -3), look=(2, 6, -2), shoulders=(16, 20), left_foot=dict(pitch=0)), dict(swing=140, out=12, turn=16, bend=78, along=(-0.05, -0.05, -1.0)), pole=(0.6, 0.4, 0.8))
    over = both(change(ready, hips=(0.0, -0.040, 0.035), turn=(-6, 8, 0), spine=(-2, 10, 0), look=(0, 10, 0), shoulders=(12, 14)), dict(swing=122, out=2, turn=14, bend=46, along=(-0.10, 0.88, -0.10)), pole=(0.8, -0.2, 0.5))
    cleft = both(change(ready, hips=(0.004, -0.150, 0.095), turn=(4, 24, 2), spine=(6, 34, 2), look=(0, 12, 0), shoulders=(2, 4)), dict(swing=62, out=2, turn=30, bend=22, along=(-0.06, 0.42, 0.90)), pole=(0.7, -0.6, 0.0))
    sunk = both(change(cleft, hips=(0.004, -0.166, 0.095), turn=(6, 26, 2), spine=(8, 38, 2)), dict(swing=34, out=3, turn=40, bend=14, along=(-0.02, 0.05, 0.99)), pole=(0.7, -0.6, -0.1))
    heave = both(change(cleft, hips=(-0.004, -0.115, 0.045), turn=(-8, 16, 0), spine=(0, 24, 0), look=(0, 6, 0)), dict(swing=18, out=12, turn=42, bend=66, along=(-0.14, 0.45, 0.88)))
    f.flail("Attack1", [(0, ready), (0.22, hoist, "flow"), (0.44, lofty, "flow"), (0.70, nudge(lofty, hips=(-0.004, 0.006, -0.012), spine=(-2, -5, 0)), "hold"), (0.82, over, "snap"), (0.90, cleft, "flow"), (0.99, sunk, "flow"), (1.20, nudge(sunk, hips=(0, 0.006, -0.006)), "flow"), (1.42, heave, "flow"), (1.7, ready)],
            hips=0.05, spine=0.03, look=0.02, tune=clasped(lambda t, q: nudge(q, spine=(0, shake(t, 0.91, 4), 0))),
            steps=[("left_foot", 0.60, 0.86, (lx, lz), (0.120, 0.200), 16, 12, 0.06), ("left_foot", 1.38, 1.62, (0.120, 0.200), (lx, lz), 12, 16, 0.04)])

    # The felling stroke, from far behind him all the way round.
    coil = both(change(ready, hips=(-0.030, -0.105, -0.060), turn=(-46, 6, -4), spine=(-30, 10, -4), look=(4, 4, -8), shoulders=(8, 12)), dict(swing=24, out=46, turn=20, bend=86, along=(-0.40, 0.45, -0.80)), pole=(0.8, -0.5, 0.3))
    wide = both(change(ready, hips=(0.0, -0.100, 0.030), turn=(-4, 12, 0), spine=(-4, 14, 0), look=(0, 4, 0), shoulders=(4, 6)), dict(swing=48, out=36, turn=26, bend=46, along=(-0.88, 0.05, 0.46)), pole=(0.8, -0.6, 0.2))
    struck = both(change(wide, hips=(0.012, -0.115, 0.070), turn=(26, 16, 3), spine=(20, 16, 4), look=(2, 8, 4)), dict(swing=62, out=12, turn=44, bend=20, along=(-0.38, -0.05, 0.92)), pole=(0.7, -0.7, -0.2))
    past = both(change(struck, hips=(0.028, -0.110, 0.066), turn=(50, 16, 6), spine=(34, 14, 6), look=(16, 10, 8)), dict(swing=66, out=-14, turn=62, bend=52, along=(0.62, 0.15, 0.77)), pole=(0.6, -0.7, -0.6))
    home = both(change(ready, hips=(0.008, -0.090, 0.010), turn=(6, 10, 2), spine=(8, 14, 2), look=(6, 8, 2)), dict(swing=34, out=8, turn=46, bend=92, along=(0.05, 0.93, 0.36)))
    f.flail("Attack2", [(0, ready), (0.36, coil, "flow"), (0.62, nudge(coil, turn=(-6, 0, 0)), "hold"), (0.73, wide, "snap"), (0.80, struck, "flow"), (0.93, past, "flow"), (1.08, nudge(past, turn=(4, 0, 0), hips=(-0.004, 0.004, -0.008)), "flow"), (1.32, home, "flow"), (1.55, ready)],
            hips=0.05, spine=0.03, look=0.02, tune=clasped(lambda t, q: nudge(q, spine=(shake(t, 0.80, 2), 0, 0))),
            steps=[("left_foot", 0.56, 0.78, (lx, lz), (0.115, 0.190), 16, 10, 0.055), ("left_foot", 1.18, 1.42, (0.115, 0.190), (lx, lz), 10, 16, 0.035)])

    brawls.hits(f, ready, force=0.6, tune=clasped())
    dazed = alone(change(f.rest, hips=(0.0, -0.060, -0.030), turn=(4, 6, 0), spine=(0, 14, 0), look=(0, 14, 0), shoulders=(-6, -6), **planted((0.130, 0.050), (-0.130, -0.030), (30, -30), 0.2)),
                  dict(swing=6, out=15, turn=10, bend=18, along=(-0.16, -0.20, 0.96)), dict(swing=8, out=15, turn=26, bend=18, palm=30, flex=15, grip=0.3))
    brawls.reels(f, dazed, size=0.7)
    flat = lambda x, z, way, edge, pole: {**weapon((x, 0.03, z), way, edge, pole=pole), "right_roll": None}
    claw = lambda at, fingers, thumb, pole, grip: dict(at=at, fingers=fingers, thumb=thumb, pole=pole, grip=grip, on="world")
    brawls.fall_back(f, {**ready, "share": 0.0}, length=1.4, flung=arms.at(dict(swing=66, out=34, turn=0, bend=62, along=(-0.35, 0.90, 0.10)), dict(swing=72, out=30, turn=10, bend=48, palm=30, grip=0.2), "chest"),
                     falling=arms.at(dict(swing=84, out=48, turn=-10, bend=48, along=(-0.60, 0.80, 0.20)), dict(swing=92, out=42, turn=0, bend=36, palm=30, grip=0.15), "chest"),
                     lying=dict(slant=20, shaft=flat(-0.400, -0.760, (-0.85, 0.02, -0.5), (0.5, 0, -0.85), (-0.4, 0.15, 0.9)), left=claw((0.400, 0.040, -0.560), (0.85, 0.02, 0.5), (0.5, 0.1, -0.85), (0.3, 0.1, -0.9), 0.35)))
    duel(f, ready, arms, grip)
    p.clips = f.clips


def duel(f, ready, arms, grip):
    """The fight on the stair and the gate after it: patient, enormous, and sure of how it ends."""
    from act import breathe, change
    from fights import nudge, shake, tremble
    from gestures import bump
    from limbs import legs, wheeled
    from moves import wave

    both, alone, clasped = grip.both, grip.alone, grip.kept
    lx, lz, rx, rz = 0.125, 0.125, -0.130, -0.110
    foot = lambda x, z, yaw=0, lift=0.0, pitch=0, pole=None: dict(at=(x, z), yaw=yaw, lift=lift, pitch=pitch, **({"pole": pole} if pole else {}))
    behind = dict(swing=146, out=12, turn=16, bend=80, along=(-0.05, -0.10, -1.0))
    above = (0.6, 0.4, 0.8)
    floor_deep = dict(swing=42, out=3, turn=36, bend=14, along=(-0.02, -0.26, 0.96))

    # Down from the gallery, and the stair knows it.
    fall = legs(both(change(ready, hips=(0.0, 0.020, 0.0), turn=(-10, 14, 0), spine=(-6, -14, 0), look=(0, 34, 0), shoulders=(16, 20)), behind, pole=above), dict(swing=66, out=16, turn=16, bend=84, point=30), dict(swing=4, out=14, turn=12, bend=62, point=40))

    def falling(t, q):
        a, b = wave(t, 0.8), wave(t, 0.8, 0.3)
        q = nudge(q, hips=(0.004 * b, 0.006 * a, 0), turn=(2 * b, 1.5 * a, 2 * wave(t, 0.8, 0.6)), spine=(2 * a, 2 * wave(t, 0.4), 0), look=(2 * b, 0, 3 * a), shaft=(0.006 * a, 0.006 * b, 0))
        return legs(q, dict(swing=66 + 5 * a, out=16 + 2 * b, turn=16, bend=84 + 7 * b, point=30 + 5 * a), dict(swing=4 + 7 * b, out=14 + 2 * a, turn=12, bend=62 - 9 * a, point=40))
    f.loop("Plummet", 0.8, fall, tune=clasped(falling))
    wide = dict(left_foot=foot(0.170, 0.110, 26, pole=(0.6, 0, 1)), right_foot=foot(-0.165, -0.090, -40, 0, 14, (-0.6, 0, 1)))
    reaching = both(change(ready, hips=(0.0, -0.060, 0.0), turn=(-6, 12, 0), spine=(-2, 6, 0), look=(0, 26, 0), shoulders=(12, 14), left_foot=foot(0.160, 0.110, 24, 0.040, 16), right_foot=foot(-0.155, -0.090, -36, 0.030, 24)), dict(swing=112, out=4, turn=16, bend=30, along=(-0.05, 0.80, 0.60)), pole=(0.8, -0.2, 0.5))
    landed = both(change(ready, hips=(0.0, -0.245, 0.010), turn=(0, 32, 0), spine=(4, 36, 0), look=(0, 26, 0), shoulders=(4, 6), **wide), floor_deep, pole=(0.7, -0.6, 0.0))
    folded = nudge(landed, hips=(0, -0.030, -0.006), spine=(0, 6, 0), look=(0, 14, 0))
    planted_at = grip.spot(landed)
    held_down = lambda t, start, end: float(np.clip((t - start) / 0.05, 0, 1) * np.clip((end - t) / 0.12, 0, 1))
    glare = change(landed, hips=(0.0, -0.250, 0.004), look=(0, -4, 0), spine=(4, 32, 0))
    risen = both(change(ready, hips=(0.0, -0.100, -0.005), turn=(-8, 16, 0), spine=(-2, 20, 0), look=(0, 2, 0), left_foot=foot(0.170, 0.110, 26), right_foot=foot(-0.165, -0.090, -40)), dict(swing=16, out=14, turn=40, bend=44, along=(-0.12, 0.05, 0.99)))
    f.flail("Crash", [(0, reaching), (0.05, landed, "snap"), (0.13, folded, "flow"), (0.34, landed), (0.62, nudge(landed, spine=(0, 1, 0))), (0.98, glare), (1.24, nudge(glare, hips=(0, 0.004, 0))), (1.72, risen, "flow"), (2.2, ready)], hips=0, spine=0, look=0.0, tune=clasped(lambda t, q: grip.stuck(nudge(q, spine=(shake(t, 0.05, 2), shake(t, 0.05, 5, 0.3), 0)), planted_at, held_down(t, 0.02, 1.42))),
            steps=[("left_foot", 1.72, 1.94, (0.170, 0.110), (lx, lz), 26, 16, 0.03), ("right_foot", 1.88, 2.12, (-0.165, -0.090), (rx, rz), -40, -46, 0.04)])

    # So hard that the blade stays in the floor. He has to tear at it twice.
    hoist = both(change(ready, hips=(-0.006, -0.055, -0.045), turn=(-20, 0, -2), spine=(-10, 0, -3), look=(2, 4, -2), shoulders=(8, 14)), dict(swing=72, out=18, turn=24, bend=98, along=(-0.25, 0.90, -0.35)))
    lofty = both(change(ready, hips=(-0.010, 0.004, -0.060), turn=(-14, -10, -2), spine=(-6, -22, -3), look=(2, 14, -2), shoulders=(18, 22), left_foot=dict(pitch=0), right_foot=dict(pitch=8)), behind, pole=above)
    over = both(change(ready, hips=(0.0, -0.050, 0.045), turn=(-4, 12, 0), spine=(-2, 14, 0), look=(0, 14, 0), shoulders=(12, 14)), dict(swing=122, out=2, turn=14, bend=40, along=(-0.05, 0.90, 0.20)), pole=(0.8, -0.2, 0.5))
    sunk = both(change(ready, hips=(0.004, -0.215, 0.080), turn=(4, 32, 0), spine=(4, 38, 0), look=(0, 18, 0), shoulders=(4, 6), right_foot=dict(pitch=26)), floor_deep, pole=(0.7, -0.6, 0.0))
    tugged = both(change(sunk, hips=(0.0, -0.200, -0.010), turn=(0, 24, 0), spine=(2, 28, 0), look=(0, 14, 0), right_foot=dict(pitch=0)), dict(floor_deep, swing=52, bend=6, along=(-0.02, -0.24, 0.97)), pole=(0.7, -0.6, 0.0))
    braced = both(change(sunk, hips=(0.006, -0.225, 0.050), spine=(6, 40, 0), look=(4, 16, 0), right_foot=dict(pitch=10)), dict(floor_deep, swing=38, bend=24, along=(0.0, -0.26, 0.96)), pole=(0.7, -0.6, 0.0))
    torn = both(change(ready, hips=(-0.010, -0.080, -0.065), turn=(-22, 0, -3), spine=(-14, -2, -4), look=(0, 6, 0), shoulders=(10, 12), left_foot=foot(0.120, 0.200, 12, 0, -10)), dict(swing=52, out=18, turn=34, bend=62, along=(-0.20, 0.80, 0.56)))
    cloven = grip.spot(sunk)
    tried = lambda t: bump(t, 1.10, 1.26, 0.4) + bump(t, 1.36, 1.58, 0.4)
    f.flail("Slam", [(0, ready), (0.24, hoist, "flow"), (0.48, lofty, "flow"), (0.70, nudge(lofty, hips=(-0.002, 0.006, -0.010), spine=(0, -4, 0)), "hold"), (0.80, over, "flow"), (0.88, sunk, "flow"), (0.95, nudge(sunk, hips=(0, -0.016, 0.004), spine=(0, 4, 0))), (1.08, braced, "flow"), (1.20, tugged, "flow"), (1.32, braced, "flow"), (1.48, nudge(tugged, hips=(0, 0.004, -0.012))), (1.58, nudge(tugged, hips=(0, 0.010, -0.020), spine=(0, -4, 0)), "flow"), (1.72, torn, "snap"), (1.84, nudge(torn, hips=(0, 0.004, -0.010)), "flow"), (2.2, ready)], hips=0.0, spine=0.0, look=0.02,
            tune=clasped(lambda t, q: grip.stuck(nudge(q, spine=(0.8 * tried(t) * wave(t, 0.07), shake(t, 0.88, 5, 0.3), 0), look=(0, 0, 3 * tried(t) * wave(t, 0.09))), cloven, held_down(t, 0.85, 1.66))),
            steps=[("left_foot", 0.58, 0.84, (lx, lz), (0.120, 0.200), 16, 12, 0.07), ("left_foot", 1.88, 2.10, (0.120, 0.200), (lx, lz), 12, 16, 0.04)])

    # Twice around, the axe at the end of his arms.
    coil = both(change(ready, hips=(-0.030, -0.110, -0.050), turn=(-50, 8, -4), spine=(-32, 12, -4), look=(4, 4, -8), shoulders=(8, 12)), dict(swing=24, out=46, turn=20, bend=82, along=(-0.40, 0.40, -0.82)), pole=(0.8, -0.5, 0.3))
    reaped = dict(swing=60, out=24, turn=34, bend=16, along=(-0.62, -0.06, 0.78))
    turn_base = change(ready, hips=(0.0, -0.115, 0.0), turn=(0, 4, -4), spine=(-10, 6, -4), look=(24, 4, 0), shoulders=(4, 8), left_foot=foot(0.120, 0.020, 14, pole=(0.4, 0, 1)), right_foot=foot(-0.120, -0.020, -14, pole=(-0.4, 0, 1)))

    def around(degrees):
        # The weight goes from one foot to the other; whichever is free is carried round.
        stands = (degrees // 120) % 2 == 0
        q = wheeled(turn_base, degrees)
        free, still = ("right_foot", "left_foot") if stands else ("left_foot", "right_foot")
        q = change(q, **{free: dict(lift=0.045, pitch=16), still: dict(pitch=14)})
        return both(q, reaped, pole=(0.7, -0.7, -0.2))
    whole = lambda q: {**q, "turn": (q["turn"][0] + 720, *q["turn"][1:]), "look": (q["look"][0] + 720, *q["look"][1:]), "left_foot": {**q["left_foot"], "yaw": q["left_foot"]["yaw"] + 720}, "right_foot": {**q["right_foot"], "yaw": q["right_foot"]["yaw"] + 720}}
    spins = [(0.44 + 0.15 * k, around(120 * k), "flow") for k in range(6)]
    carried = both(whole(change(ready, hips=(0.030, -0.120, 0.050), turn=(36, 12, 6), spine=(28, 14, 6), look=(16, 8, 8), left_foot=foot(0.155, 0.130, 24), right_foot=foot(rx, rz, -20, 0, 24))), dict(swing=58, out=-8, turn=58, bend=48, along=(0.66, 0.08, 0.75)), pole=(0.7, -0.7, -0.3))
    f.flail("Whirl", [(0, ready), (0.24, coil, "flow"), (0.34, nudge(coil, turn=(-4, 0, 0)), "flow")] + spins + [(1.34, carried, "flow"), (1.48, nudge(carried, turn=(6, 0, 0), hips=(0.004, 0.004, -0.010)), "flow"), (1.95, whole(ready))], hips=0.0, spine=0.0, look=0.0, tune=clasped(),
            steps=[("left_foot", 1.56, 1.74, (0.155, 0.130), (lx, lz), 744, 736, 0.035), ("right_foot", 1.70, 1.90, (rx, rz), (rx, rz), 700, 674, 0.02)])

    # So heavy, and yet he leaves the ground.
    squat = both(change(ready, hips=(0.0, -0.230, -0.040), turn=(-10, 30, 0), spine=(-4, 28, 0), look=(0, -8, 0), left_foot=dict(pitch=12, pole=(0.5, 0, 1)), right_foot=dict(pitch=20, pole=(-0.5, 0, 1))), dict(swing=6, out=34, turn=20, bend=72, along=(-0.50, 0.35, -0.70)))
    launch = both(change(ready, hips=(0.0, 0.030, 0.030), turn=(-8, 0, 0), spine=(-6, -14, 0), look=(0, 8, 0), shoulders=(14, 18), left_foot=foot(0.120, 0.050, 14, 0.070, 48), right_foot=foot(-0.125, -0.110, -30, 0.055, 58)), dict(behind, swing=126, bend=62, along=(-0.05, 0.50, -0.86)), pole=above)
    summit = both(change(launch, hips=(0.0, 0.045, 0.020), turn=(-10, 4, 0), spine=(-6, -24, 0), look=(0, 28, 0), left_foot=foot(0.135, 0.100, 16, 0.240, 24, (0.5, 0.3, 1)), right_foot=foot(-0.125, -0.180, -20, 0.200, 66, (-0.4, 0, 1))), behind, pole=above)
    descent = both(change(reaching, hips=(0.0, -0.020, 0.020)), dict(swing=128, out=4, turn=16, bend=36, along=(-0.05, 0.94, 0.20)), pole=(0.8, -0.2, 0.5))
    f.flail("LeapSlam", [(0, ready), (0.26, squat, "flow"), (0.40, nudge(squat, hips=(0, -0.012, -0.004)), "hold"), (0.50, launch, "snap"), (0.70, summit, "flow"), (0.86, descent, "flow"), (0.94, landed, "flow"), (1.02, folded, "flow"), (1.18, landed), (1.44, risen, "flow"), (1.75, ready)], hips=0.0, spine=0.0, look=0.0, tune=clasped(lambda t, q: grip.stuck(nudge(q, spine=(0, shake(t, 0.94, 5, 0.3), 0)), planted_at, held_down(t, 0.91, 1.28))),
            steps=[("left_foot", 1.40, 1.56, (0.170, 0.110), (lx, lz), 26, 16, 0.03), ("right_foot", 1.52, 1.70, (-0.165, -0.090), (rx, rz), -40, -46, 0.04)])

    # The axe goes up, all eyes go with it, and the boot comes from below.
    feint = both(change(ready, hips=(0.010, -0.050, -0.030), turn=(-16, 0, -2), spine=(-8, -4, -2), look=(0, 4, 0), shoulders=(8, 14), right_foot=dict(lift=0.012, pitch=14)), dict(swing=84, out=20, turn=22, bend=90, along=(-0.25, 0.92, -0.30)))
    knee_up = both(change(ready, hips=(0.050, -0.045, -0.040), turn=(6, -8, 3), spine=(4, 8, 2), look=(-4, 8, 0), left_foot=foot(lx, lz, 28), right_foot=foot(-0.050, 0.120, -6, 0.360, 8, (-0.15, 0.6, 1))), dict(swing=48, out=26, turn=26, bend=94, along=(-0.35, 0.92, 0.10)))
    stamped = both(change(ready, hips=(0.055, -0.050, 0.030), turn=(24, -26, 4), spine=(6, 6, 2), look=(-6, 14, 0), left_foot=foot(lx, lz, 34, 0, 8), right_foot=foot(-0.010, 0.520, -4, 0.400, -72, (-0.1, 0.6, 0.6))), dict(swing=36, out=36, turn=20, bend=82, along=(-0.45, 0.88, 0.05)))
    set_down = both(change(ready, hips=(0.020, -0.120, 0.060), turn=(10, 14, 0), spine=(4, 14, 0), look=(-4, 4, 0), left_foot=foot(lx, lz, 30, 0, 16), right_foot=foot(-0.110, 0.230, -10, 0, 0)), dict(swing=22, out=20, turn=36, bend=90, along=(-0.40, 0.90, 0.0)))
    f.flail("Kick", [(0, ready), (0.20, feint, "flow"), (0.36, knee_up, "flow"), (0.47, stamped, "snap"), (0.55, nudge(stamped, hips=(0, 0, 0.004)), "hold"), (0.74, set_down, "hold"), (1.15, ready)], hips=0.0, spine=0.0, look=0.0, tune=clasped(lambda t, q: nudge(q, spine=(0, shake(t, 0.47, 2), 0))), steps=[("right_foot", 0.84, 1.08, (-0.110, 0.230), (rx, rz), -10, -46, 0.05)])

    # Haft against blade: he only has to lean on it.
    press = both(change(ready, hips=(0.0, -0.090, 0.060), turn=(-6, 20, 0), spine=(-2, 18, 0), look=(0, 16, 0), shoulders=(8, 10), left_foot=foot(0.130, 0.160, 14, pole=(0.3, 0, 1)), right_foot=foot(-0.140, -0.150, -36, 0, 24)), dict(swing=82, out=22, turn=30, bend=44, along=(0.94, 0.12, 0.10)), far=0.52, pole=(0.8, -0.6, 0.0))

    def pressing(t, q):
        s = [tremble(t, 1.2, 1.0, k) for k in range(4)]
        push = 0.5 + 0.5 * wave(t, 1.2, 0.1)
        return nudge(q, hips=(0.002 * s[0], -0.012 * push, 0.008 * push), spine=(0.8 * s[1], 3 * push, 1.5 * wave(t, 1.2)), look=(1.2 * s[2], 2 * push, 3 * wave(t, 1.2)), shaft=(0.003 * s[3], -0.008 * push + 0.003 * s[1], 0.002 * s[0]))
    f.loop("Lock", 1.2, press, tune=clasped(pressing))
    hurled = both(change(ready, hips=(0.020, -0.050, -0.050), turn=(26, -10, 6), spine=(24, -14, 8), look=(30, -6, 10), shoulders=(12, 16), left_foot=foot(0.130, 0.160, 14, 0, -14), right_foot=foot(-0.140, -0.150, -36)), dict(swing=104, out=-16, turn=40, bend=44, along=(0.72, 0.66, 0.10)), pole=(0.7, -0.4, 0.2))
    toppling = both(change(hurled, hips=(0.024, -0.075, -0.115), turn=(18, -14, 8), spine=(20, -8, 6), look=(12, -2, 4), left_foot=foot(0.120, -0.050, 20, 0.0, -6), right_foot=foot(-0.140, -0.200, -40)), dict(swing=60, out=-8, turn=46, bend=52, along=(0.80, 0.36, 0.40)), pole=(0.7, -0.6, 0.0))
    f.flail("LockBroken", [(0, press), (0.10, nudge(press, hips=(0, 0.010, -0.014), shaft=(0, 0.02, -0.01)), "flow"), (0.24, hurled, "snap"), (0.44, toppling, "flow"), (0.62, nudge(toppling, hips=(-0.010, -0.030, 0.020), spine=(-6, 16, -4)), "flow"), (1.0, ready)], hips=0.0, spine=0.0, look=0.0, tune=clasped(),
            steps=[("left_foot", 0.24, 0.42, (0.130, 0.160), (0.120, -0.050), 14, 20, 0.05), ("right_foot", 0.42, 0.60, (-0.140, -0.150), (-0.150, -0.230), -36, -46, 0.045), ("left_foot", 0.70, 0.88, (0.120, -0.050), (lx, lz), 20, 16, 0.04), ("right_foot", 0.80, 0.96, (-0.150, -0.230), (rx, rz), -46, -46, 0.03)])

    # The knee gives way before he understands why.
    jerk = both(change(ready, hips=(0.018, -0.110, -0.020), turn=(-10, 14, 10), spine=(-4, 16, 8), look=(14, 30, 6), left_foot=foot(lx, lz - 0.02, 20, 0.02, 22)), dict(swing=26, out=24, turn=34, bend=88, along=(-0.45, 0.86, 0.15)))
    prop = dict(swing=30, out=22, turn=20, bend=34, along=(-0.10, -0.40, 0.91))
    down = alone(change(ready, hips=(0.020, -0.262, -0.040), turn=(-16, 14, 8), spine=(-4, 26, 6), look=(26, 40, 8), shoulders=(2, 14), left_foot=foot(0.110, -0.215, 6, 0, 74, (0.4, -0.5, 1)), right_foot=foot(-0.140, 0.090, -24, pole=(-0.5, 0, 1))), prop, dict(swing=36, out=12, turn=20, bend=30, palm=60, flex=20, grip=0.3))
    growl = nudge(down, hips=(-0.004, 0.006, 0.004), look=(-24, -34, -6), spine=(0, -8, -2))
    lifting = both(change(ready, hips=(-0.010, -0.150, 0.010), turn=(-20, 24, 0), spine=(-6, 24, 0), look=(0, 6, 0), left_foot=foot(0.120, -0.120, 12, 0, 40), right_foot=foot(-0.140, 0.090, -30)), dict(swing=30, out=22, turn=36, bend=84, along=(-0.40, 0.90, 0.05)))
    f.flail("KneeHit", [(0, ready), (0.08, jerk, "snap"), (0.36, down, "snap"), (0.48, nudge(down, hips=(0, 0.008, 0), spine=(0, 4, 0)), "flow"), (0.92, growl), (1.26, lifting, "flow"), (1.75, ready)], hips=0, spine=0, look=0.0, tune=clasped(lambda t, q: nudge(q, spine=(shake(t, 0.08, 3), shake(t, 0.36, 3), 0))), floor=("knees",),
            steps=[("left_foot", 1.24, 1.46, (0.110, -0.215), (lx, lz), 6, 16, 0.05), ("right_foot", 1.44, 1.68, (-0.140, 0.090), (rx, rz), -24, -46, 0.05)])

    # The helm rings. Then it turns back, slowly.
    rung = nudge(ready, hips=(-0.016, -0.014, -0.030), turn=(-8, -4, -4), spine=(-16, -10, -10), look=(-62, -4, -22), shaft=(-0.012, 0.0, -0.012))
    dull = nudge(ready, hips=(-0.010, -0.006, -0.016), turn=(-6, 0, -3), spine=(-12, 2, -6), look=(-54, 12, -12))
    f.flail("HelmHit", [(0, ready), (0.06, rung, "snap"), (0.18, nudge(rung, look=(8, 10, 8)), "flow"), (0.36, dull), (0.50, dull), (0.95, ready)], hips=0, spine=0, look=0, tune=clasped(lambda t, q: nudge(q, look=(shake(t, 0.06, 6, 0.3), 0, shake(t, 0.06, 4, 0.3)))))

    # It is not a merry laugh. Come here, little man.
    stand = dict(left_foot=foot(lx, lz, 20), right_foot=foot(rx, rz, -36))
    side = dict(swing=8, out=26, turn=16, bend=52, along=(-0.55, 0.62, 0.56))
    chuckle = alone(change(ready, hips=(0.0, -0.030, -0.030), turn=(-14, -4, 0), spine=(-4, -8, 0), look=(4, -20, 4), shoulders=(10, 10), **stand), side, dict(swing=14, out=24, turn=18, bend=46, palm=20, flex=12, grip=0.6))
    offered = alone(change(ready, hips=(0.0, -0.050, 0.0), turn=(-2, 6, 0), spine=(-2, 6, 0), look=(0, 8, 8), shoulders=(4, 8), **stand), side, dict(swing=78, out=14, turn=4, bend=26, palm=-84, flex=0, grip=0.1))
    curled = alone(change(offered, look=(0, 2, 10)), side, dict(swing=72, out=14, turn=4, bend=52, palm=-84, flex=46, grip=0.75))
    laughing = lambda t: bump(t, 0.24, 0.98, 0.15)
    f.flail("Laugh", [(0, ready), (0.30, chuckle, "flow"), (0.92, nudge(chuckle, look=(0, -3, 0))), (1.14, offered, "flow"), (1.28, curled, "snap"), (1.42, offered, "flow"), (1.56, curled, "snap"), (1.70, nudge(curled, look=(0, 2, 0))), (2.1, ready)], hips=0.0, spine=0.02, look=0.03,
            tune=clasped(lambda t, q: nudge(q, hips=(0, 0.004 * laughing(t) * wave(t, 0.17), 0), spine=(0, 3.5 * laughing(t) * wave(t, 0.17), 0), shoulders=(7 * laughing(t) * wave(t, 0.17, 0.1), 7 * laughing(t) * wave(t, 0.17, 0.1)), look=(0, 5 * laughing(t) * wave(t, 0.17, 0.2), 0))))

    # The stroke he was made for. He takes his time.
    hold_low = both(change(ready, hips=(-0.004, -0.050, -0.020), turn=(-18, 10, 0), spine=(-6, 16, 0), look=(0, 18, 0)), dict(swing=6, out=20, turn=34, bend=52, along=(-0.35, 0.10, 0.93)))
    half = both(change(ready, hips=(-0.008, -0.020, -0.035), turn=(-18, 0, -1), spine=(-8, -2, -2), look=(0, 22, 0), shoulders=(10, 14)), dict(swing=84, out=18, turn=22, bend=86, along=(-0.20, 0.96, -0.20)))
    aloft = both(change(ready, hips=(-0.010, 0.010, -0.055), turn=(-14, -10, -2), spine=(-6, -24, -2), look=(0, 34, -2), shoulders=(20, 24), right_foot=dict(pitch=6)), dict(behind, swing=150, bend=66, along=(-0.05, 0.20, -0.98)), pole=above)
    felled = both(change(ready, hips=(0.004, -0.165, 0.095), turn=(4, 28, 2), spine=(6, 36, 2), look=(0, 20, 0), shoulders=(2, 4), left_foot=foot(0.120, 0.200, 12), right_foot=foot(rx, rz, -36, 0, 26)), dict(swing=56, out=2, turn=30, bend=16, along=(-0.04, 0.14, 0.99)), pole=(0.7, -0.6, 0.0))
    spent = both(change(felled, hips=(0.004, -0.195, 0.090), spine=(6, 42, 2)), dict(swing=34, out=3, turn=38, bend=14, along=(-0.02, -0.22, 0.97)), pole=(0.7, -0.6, 0.0))
    f.flail("Execute", [(0, ready), (0.30, hold_low, "flow"), (0.80, half, "flow"), (1.22, aloft, "flow"), (1.52, nudge(aloft, hips=(-0.002, 0.004, -0.008), spine=(0, -4, 0))), (1.62, over, "flow"), (1.70, felled, "flow"), (1.79, spent), (2.12, nudge(spent, hips=(0, 0.004, -0.004), look=(0, 6, 0))), (2.8, ready)], hips=0.0, spine=0.0, look=0.0,
            tune=clasped(lambda t, q: nudge(q, spine=(0, shake(t, 1.70, 4), 0), hips=(0, 0.002 * wave(t, 0.7) * bump(t, 0.2, 1.5), 0))), steps=[("left_foot", 1.44, 1.67, (lx, lz), (0.120, 0.200), 16, 12, 0.06), ("left_foot", 2.40, 2.66, (0.120, 0.200), (lx, lz), 12, 16, 0.04)])

    # The gate: the axe, then the fist, and all of him behind each.
    before = change(ready, hips=(0.0, -0.060, 0.0), turn=(-10, 10, 0), spine=(-4, 12, 0), look=(0, 0, 0), left_foot=foot(0.130, 0.090, 14), right_foot=foot(-0.135, -0.130, -36))
    resting = dict(swing=30, out=20, turn=30, bend=74, palm=20, flex=6, grip=1.0)
    raised = alone(change(before, hips=(-0.016, -0.040, -0.050), turn=(-34, -4, -3), spine=(-20, -10, -5), look=(20, 2, 0), shoulders=(4, 18)), dict(swing=112, out=34, turn=2, bend=96, along=(-0.20, 0.45, -0.87)), dict(resting, swing=62, bend=62))
    hewn = alone(change(before, hips=(0.006, -0.105, 0.060), turn=(16, 20, 2), spine=(14, 22, 4), look=(-8, -4, 0), shoulders=(2, 6), right_foot=dict(pitch=24)), dict(swing=74, out=10, turn=16, bend=30, along=(0.0, 0.62, 0.78)), dict(resting, swing=-4, out=26))
    cocked = alone(change(before, hips=(0.014, -0.055, -0.040), turn=(26, 0, 4), spine=(22, -4, 6), look=(-26, 4, 0), shoulders=(16, 2)), dict(swing=22, out=28, turn=18, bend=64, along=(-0.40, 0.80, 0.45)), dict(swing=100, out=38, turn=0, bend=112, palm=10, flex=0, grip=1.0))
    hammered = alone(change(before, hips=(-0.004, -0.110, 0.070), turn=(-26, 20, -2), spine=(-18, 20, -4), look=(24, -4, 0), shoulders=(6, 2), right_foot=dict(pitch=20)), dict(swing=-4, out=32, turn=14, bend=58, along=(-0.45, 0.70, 0.55)), dict(swing=94, out=10, turn=14, bend=34, palm=20, flex=0, grip=1.0))
    keys = [(0, raised, "flow"), (0.30, nudge(raised, hips=(0, 0.006, -0.010), spine=(-4, -3, 0)), "flow"), (0.45, hewn, "snap"), (0.60, nudge(hewn, hips=(0, 0.004, -0.008)), "flow"), (1.20, cocked, "flow"), (1.55, nudge(cocked, spine=(4, -3, 0), hips=(0, 0.006, -0.008)), "flow"), (1.72, hammered, "snap"), (1.86, nudge(hammered, hips=(0, 0.004, -0.010)), "flow"), (2.6, raised, "flow")]
    from squad import round_of
    looped = [(t, {**q, "limbs": {k: v for k, v in q["limbs"].items() if not k.endswith(("Leg", "Foot", "Toes"))}}, how) for t, q, how in f.loose(keys)]
    f.add("Pound", 2.6, round_of(looped), tune=lambda t, q: nudge(q, spine=(shake(t, 0.45, 3), shake(t, 1.72, 3), 0)))
