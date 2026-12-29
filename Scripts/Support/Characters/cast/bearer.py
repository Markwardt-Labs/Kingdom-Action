"""A shield bearer of the Chain legion: wide, heavy and slow, a pot belly under an iron cap, behind a cellar door that still has its ring."""
import math

import numpy as np

import brutes as b
import garments as g
import surface
from cast import soldier
from surface import Noise, catmull, circle, lerp, smoothstep, sweep, unit

ochre = "#c08a22"


def helmet(p):
    """Half an iron helmet, riveted together from plates, with a nose guard and one horn left."""
    eye = p.h.joint("joint-l-eye")[1]
    path, out = b.head_ring(p, 0.032, -0.012, 0.008, 28, side=0.026)
    middle = path.mean(0)
    w = p.only("Head")
    top = p.h.v[p.body_vertices, 1].max() + 0.018
    rows = 7
    grid = []
    for t in np.linspace(0, 1, rows):
        a = t * math.pi / 2
        ring = middle + (path - middle) * (1, 0, 1) * max(math.cos(a) ** 0.75, 0.02)
        ring[:, 1] = lerp(path[:, 1], top, math.sin(a) ** 0.95)
        grid.append(ring)
    v = np.concatenate(grid)
    look = dict(material="iron", color="#5e5248", wear=0.8)
    f = surface.grid_faces(rows, 28, True)
    dome = surface.Piece(v, f, np.tile(w, (len(v), 1)), surface.grid_uv(rows, 28, True) * (0.6, 0.2), **look)
    if (dome.normals() * (v - middle)).sum() < 0:
        dome.flip()
    p.add(dome)
    tip = unit(out + (0, 0.25, 0))
    weights = np.tile(w, (28, 1))
    p.add(sweep(path, surface.strap_profile(0.036, 0.011, 0.35), tip, closed=True, weights=weights, material="rust", color=b.rust, wear=0.75))
    g.studs(p, path + tip * 0.011, tip, weights, 0.006, 0.045, closed=True, sides=6, material="iron", color=b.iron, wear=0.9)
    # Two bands cross on top.
    for turn in (0, 7):
        line = np.concatenate([[grid[k][turn] for k in range(rows)], [grid[k][(turn + 14) % 28] for k in range(rows - 1, -1, -1)]])
        line = catmull(line, 17)
        up = unit(line - (middle + (0, 0.03, 0)))
        p.add(sweep(line + up * 0.001, surface.strap_profile(0.028, 0.007, 0.35), up, weights=np.tile(w, (17, 1)), material="rust", color=b.rust, wear=0.75))
    front = path[0]
    nose = p.body.outer((0, eye - 0.022, middle[2]), (0, 0, 1), 0.4)
    guard = catmull([front + (0, 0.004, 0.008), (0, eye + 0.002, front[2] + 0.014), (0, eye - 0.022, middle[2] + nose + 0.010)], 6)
    p.add(sweep(guard, surface.strap_profile(1.0, 0.008, 0.3), (0, 0, 1), scale=np.stack([np.array([0.03, 0.026, 0.024, 0.026, 0.03, 0.022]), np.ones(6)], 1), weights=np.tile(w, (6, 1)), material="rust", color=b.rust, wear=0.8))
    # The horn on the left, and the stump of the other one.
    for sign, whole in ((1, True), (-1, False)):
        k = 7 if sign > 0 else 21
        o = grid[2][k]
        d = np.array([sign, 0, 0.0])
        size = 0.2 if whole else 0.045
        line = catmull([o - d * 0.012, o + d * size * 0.32 + (0, size * 0.05, 0), o + d * size * 0.62 + (0, size * 0.34, 0.01), o + d * size * 0.66 + (0, size * 0.78, 0.03)] if whole else [o - d * 0.012, o + d * size * 0.6, o + d * size], 10 if whole else 4)
        thick = np.interp(np.linspace(0, 1, len(line)), [0, 0.2, 0.7, 1], [0.030, 0.026, 0.015, 0.002]) if whole else np.array([0.030, 0.027, 0.022, 0.003])
        p.add(surface.tube(line, thick, 9, (0, 0, 1), weights=np.tile(w, (len(line), 1)), material="bone", color="#a08a5e", dirt=1.0))
        ring = surface.lathe([(0.028, -0.008), (0.036, -0.006), (0.036, 0.008), (0.028, 0.010)], 10, material="rust", color=b.rust)
        p.place(g.stand(ring), o + d * 0.006, out=d, snap=False, w=w)


def cleaver():
    """A butcher's cleaver made longer by a smith who had no patience."""
    pieces = g.handle(-0.10, 0.085, 0.019, "#4a2c18", turns=7)
    pieces.append(surface.lathe([(0.0, -0.13), (0.021, -0.126), (0.026, -0.112), (0.02, -0.098), (0.0, -0.097)], 8, material="iron", color=b.iron))
    outline = [(-0.022, 0.08), (-0.026, 0.2), (-0.03, 0.44), (-0.012, 0.462), (0.05, 0.452), (0.112, 0.40), (0.118, 0.33), (0.104, 0.315), (0.112, 0.25), (0.098, 0.18), (0.045, 0.145), (0.022, 0.13), (0.02, 0.08)]
    pieces.append(b.edged(surface.blade(outline, 0.017, 0.013, material="iron", color="#6d625a", wear=0.95)))
    pieces.append(surface.lathe([(0.0, 0.076), (0.026, 0.076), (0.03, 0.09), (0.024, 0.102), (0.0, 0.102)], 8, material="rust", color=b.rust))
    # A hole in the corner, seen from both sides.
    for s in (-1, 1):
        ring = g.stand(surface.lathe([(0.017, 0.0), (0.021, 0.0035), (0.013, 0.004), (0.011, 0.0)], 10, material="rust", color=b.rust))
        turn = np.array([[0, 0, float(s)], [0, 1.0, 0], [-float(s), 0, 0]])
        pieces.append(ring.moved(turn, (s * 0.0075, 0.395, 0.055)))
        dark = g.stand(surface.lathe([(0.013, 0.0), (0.0, 0.0008)], 10, material="plain", color="#17110d"))
        pieces.append(dark.moved(turn, (s * 0.0085, 0.395, 0.055)))
    return pieces


def shield():
    """The door as it is held: X looks away from the back of the hand, Y runs along the thumb, Z ahead of the knuckles."""
    pieces = b.door(0.76, 1.2, 5, seed=4)
    z = 0.017
    # A spike in the middle, on a plate of its own.
    pieces.append(g.stand(surface.lathe([(0.098, 0.0), (0.094, 0.010), (0.07, 0.022), (0.042, 0.05), (0.032, 0.056)], 14, material="rust", color=b.rust, wear=0.8)).moved(offset=(0, 0.02, z)))
    pieces.append(b.spike(0.17, 0.028, 7).moved(offset=(0, 0.02, z + 0.05)))
    for k in range(6):
        a = k * math.pi / 3 + 0.3
        pieces.append(g.stud(0.009, sides=6, material="iron", color=b.iron, wear=0.9).moved(offset=(math.cos(a) * 0.08, 0.02 + math.sin(a) * 0.08, z + 0.014)))
    # Its old ring, and the two hinges it was torn from.
    a = np.linspace(0, 2 * math.pi, 14, endpoint=False)
    pieces.append(sweep(np.stack([np.sin(a) * 0.05 + 0.24, np.cos(a) * 0.05 + 0.01, a * 0 + z + 0.012], 1), circle(6, 0.008), (0, 0, 1), closed=True, material="iron", color=b.iron, wear=0.9))
    pieces.append(surface.box((0.035, 0.05, 0.02), 0.3, material="rust", color=b.rust).moved(offset=(0.24, 0.065, z + 0.008)))
    # A chain is slung around it from corner to corner.
    for y0, y1 in ((0.30, -0.52),):
        line = [(-0.385, y0 + 0.05, z - 0.03), (-0.37, y0, z + 0.012), (-0.18, y0 - 0.24, z + 0.018), (0.12, y1 + 0.24, z + 0.018), (0.375, y1 + 0.05, z + 0.012), (0.39, y1, z - 0.03)]
        pieces += [q for q, _ in b.links(line, size=0.056, wire=0.0078, material="rust", color=b.rust, wear=0.75)]
    # A face has been daubed on it: two eyes and a crooked grin.
    paint = dict(material="linen", color=ochre, dirt=1.0, wear=0.4)
    daub = lambda outline: surface.extrude(outline, 0.0015, 0.0004, **paint).moved(offset=(0, 0, z + 0.0016))
    r = np.random.default_rng(2)
    for x, y, size in ((-0.2, 0.27, 0.062), (0.17, 0.25, 0.075)):
        a = np.linspace(0, 2 * math.pi, 11, endpoint=False)
        pieces.append(daub(np.stack([x + np.cos(a) * size * r.uniform(0.75, 1.1, 11), y + np.sin(a) * size * r.uniform(0.75, 1.1, 11)], 1)))
    grin = [(-0.31, -0.16), (-0.25, -0.12), (-0.2, -0.2), (-0.12, -0.17), (-0.06, -0.25), (0.02, -0.21), (0.08, -0.25), (0.15, -0.18), (0.21, -0.2), (0.29, -0.1), (0.33, -0.14), (0.24, -0.29), (0.12, -0.34), (-0.02, -0.355), (-0.16, -0.32), (-0.26, -0.25)]
    pieces.append(daub(grin))
    # Behind: a grip for the fist and a strap for the arm.
    back = [surface.tube(catmull([(0, 0.09, -z), (0, 0.075, -0.075), (0, -0.075, -0.075), (0, -0.09, -z)], 9), 0.014, 7, (1, 0, 0), material="iron", color=b.iron)]
    strap = catmull([(0, 0.085, -z), (0, 0.075, -0.09), (0, 0, -0.135), (0, -0.075, -0.09), (0, -0.085, -z)], 9)
    back.append(sweep(strap, surface.strap_profile(0.055, 0.008), np.array([0, 0, -1.0]) + strap * (0, 1, 0) * 8, material="leather", color="#4a2c1a").moved(offset=(-0.25, 0, 0)))
    pieces += back
    # The fist is right of the middle, so that the door covers the forearm. Its front (Z) becomes X of the hand, its right (X) the way of the knuckles.
    turn = np.array([[0, 0, 1.0], [0, 1.0, 0], [-1.0, 0, 0]])
    return [q.moved(turn @ np.diag([1.0, 1, 1]), (0.078, 0.0, -0.14)) for q in pieces]


def make(source, aim):
    p = b.body(source, aim, "bearer",
               dict(muscle=0.55, weight=1.0, height=0.4, details={
                   "stomach/stomach-pregnant": 1.7, "stomach/stomach-tone": -1.0, "torso/torso-scale-horiz": 2.4, "torso/torso-scale-depth": 1.3, "arms/upperarm-scale-horiz": 0.7, "arms/upperarm-scale-depth": 0.7, "hip/hip-scale-horiz": 0.8, "arms/upperarm-fat": 0.6, "torso/torso-muscle-dorsi": 0.6, "arms/upperarm-muscle": 1.0, "arms/upperarm-shoulder-muscle": 1.0, "arms/lowerarm-fat": 0.5,
                   "neck/neck-scale-horiz": 0.8, "neck/neck-double": 0.8, "head/head-fat": 0.7, "head/head-square": 0.9, "nose/nose-scale-horiz": 0.8, "nose/nose-point": 0.9, "legs/upperleg-scale-horiz": 0.5, "legs/lowerleg-scale-horiz": 0.6, "legs/lowerleg-scale-depth": 0.5}),
               dict(skin="#74695b", shade="#3a302a", muscle=0.35, muscle_parts=("chest", "back", "limbs"), roughness=0.58, seed=2), seed=5, tall=1.82, head=1.1, hands=1.3)
    p.eye_bones()
    p.weapon_bones()
    y = p.y
    noise = Noise(9)
    tear = lambda k, a, size: noise(p.v * k + a) * size + noise(p.v * k * 2.6 + a) * size * 0.6
    leather = dict(material="leather", color="#4a2d1b", wear=0.6)
    b.lean(p, soldier.trousers(p, "#4e3a2b", bag=0.016, end=0.6, wrinkle=0.012, hem=lambda q: q.hole("RightUpperLeg", 30, 0.7, 0.05, 0.07, seed=2)), 0.3)
    g.boots(p, top=0.55, offset=0.016, rows=12, columns=16, wrinkle=0.008, color="#3f2a1d", sole=0.022, heel_size=0.036, heel_tip=1.0, bulk=0.008)
    helmet(p)
    b.burning_eyes(p)
    b.tusks(p, 0.05, sides=(0.75, 1.0), thick=0.0095, x=0.23)
    b.collar(p, radius=0.105, height=0.055, thick=0.015, hanging=0.2, joints=3, seed=4, spikes=9, ahead=0.016)

    # Studded leather: a wide belt under the belly, a harness, and tassets at the sides.
    low = lambda a: y("hip+0.055") - 0.035 * np.cos(np.radians(a))
    belt = g.belt(p, low, width=0.075, thick=0.012, lift=0.014, count=44, **leather)
    ridge, out, w = belt.path, belt.out, belt.path_w
    g.studs(p, ridge + (0, 0.022, 0), out, w, 0.007, 0.06, closed=True, sides=6, material="iron", color=b.iron, wear=0.8)
    g.studs(p, ridge - (0, 0.022, 0), out, w, 0.007, 0.06, closed=True, sides=6, start=0.0, material="iron", color=b.iron, wear=0.8)
    front = ridge[np.argmax(ridge[:, 2])]
    p.place(g.disc(0.062, 0.02, ((1.0, 0.35), (0.86, 1.0), (0.74, 0.5), (0.35, 0.6), (0.0, 0.9)), 14, material="rust", color=b.rust, wear=0.8), front + (0, 0, -0.004), out=(0, 0.05, 1), snap=False, w=w[0])
    p.place(b.spike(0.05, 0.016), front + (0, 0, 0.012), out=(0, 0.05, 1), snap=False, w=w[0])
    chest = p.joint["UpperChest"][2]
    middle = np.array([0, y("bust-0.05"), 0.0])
    middle[2] = p.body.outer((0, middle[1], chest), (0, 0, 1), 0.6) + chest
    back = np.array([0, y("bust-0.03"), 0.0])
    back[2] = chest - p.body.outer((0, back[1], chest), (0, 0, -1), 0.6)
    snap = lambda points: [p.body.nearest(np.array([q]))[0][0] for q in points]
    for sign in (1, -1):
        for points in ([middle, (sign * 0.12, y("bust+0.04"), chest + 0.2), (sign * 0.155, y("shoulder+0.05"), chest + 0.04), (sign * 0.11, y("shoulder-0.02"), chest - 0.16), back],
                       [middle, (sign * 0.16, y("bust-0.10"), chest + 0.17), (sign * 0.3, y("bust-0.09"), chest - 0.02), (sign * 0.16, y("bust-0.07"), chest - 0.2), back]):
            s = p.strap(snap(points), 0.044, 0.008, every=0.032, lift=0.005, **leather)
            line = s.v[: len(s.v) - 2].reshape(-1, 6, 3)[:, 3:5].mean(1)
            spots = p.body.nearest(line)
            g.studs(p, line, spots[1], spots[2], 0.0075, 0.055, sides=6, material="iron", color=b.iron, wear=0.8)
    ring = lambda size: g.stand(surface.lathe([(size * 0.6, 0.0), (size, 0.0), (size, 0.012), (size * 0.6, 0.012)], 12, material="rust", color=b.rust, wear=0.8))
    p.place(ring(0.04), middle, lift=0.008)
    p.place(ring(0.04), back, lift=0.008)

    # A dirty yellow rag hangs in front, a longer one behind; iron scraps guard the sides.
    path = (ridge - out * 0.004, out)
    g.panel(p, "Front", (-26, 26), y("hip+0.02"), 0.40, columns=9, rows=9, chains=1, joints=3, folds=1.5, fold_depth=0.014, hem=lambda u: g.ragged(u, 0.13, 4, 3), path=path, seed=2, material="linen", color=ochre)
    g.panel(p, "Back", (145, 215), y("hip+0.02"), 0.42, columns=9, rows=9, chains=1, joints=3, folds=1.5, fold_depth=0.014, hem=lambda u: g.ragged(u, 0.14, 5, 8), path=path, seed=5, material="linen", color="#7c5a1e")
    for side, sign in g.sides:
        for k, degrees in enumerate((52, 84, 116)):
            a = math.radians(degrees * sign)
            d = np.array([math.sin(a), 0, math.cos(a)])
            o = ridge[np.argmax(out @ d)]
            tall, wide = (0.21, 0.24, 0.19)[k], 0.088
            plate = surface.extrude([(-wide / 2, 0.02), (wide / 2, 0.02), (wide * 0.56, -tall * 0.6), (wide * 0.2, -tall), (-wide * 0.25, -tall * 0.94), (-wide * 0.55, -tall * 0.55)], 0.008, 0.003, material="iron" if (k + (sign > 0)) % 2 else "leather", color=b.rust if (k + (sign > 0)) % 2 else "#4a2d1b", wear=0.75)
            share = p.only("Hips") * 0.55 + p.only(f"{side}UpperLeg") * 0.45
            p.place(plate, o + d * 0.010 + (0, -0.02, 0), out=d + (0, 0.2, 0), snap=False, w=share)
            for x in (-0.03, 0.03):
                p.place(g.stud(0.008, sides=6, material="iron", color=b.iron, wear=0.9), o + d * 0.017 + np.cross((0, 1, 0), d) * x + (0, -0.018, 0), out=d + (0, 0.2, 0), snap=False, w=share)

    # The arm with the cleaver has a pad of iron, the arm behind the door only a rag.
    shoulder = p.joint["RightUpperArm"]
    plates = g.plate(p, "Right", shoulder + (0.004, 0.004, 0), (0.125, 0.118, 0.125), angles=(-86, 86), reach=(2, 100), lames=3, step=0.012, tilt=8, rows=4, columns=11, thick=0.007, material="rust", color=b.rust, wear=0.8)
    for q in plates[:1]:
        for turn in (-50, 0, 50):
            a, c = math.radians(26), math.radians(turn)
            d = np.array([-math.sin(a) * math.cos(c), math.cos(a), math.sin(c) * math.sin(a)])
            p.place(g.stud(0.012, sides=7, material="iron", color=b.iron, wear=0.9), shoulder + (0.004, 0.004, 0) + d * (0.128, 0.121, 0.128), out=d, snap=False, w=q.w[0])
    b.shackle(p, "Left", t=0.88, width=0.055, thick=0.011)
    b.shackle(p, "Right", t=0.88, width=0.055, thick=0.011, hanging=0.10, name="Wrist")
    b.wrapped(p, "Right", "LowerArm", 0.3, 0.75, "#8c6b4a", 4, 0.036, 3)
    g.hold(p, cleaver())
    g.hold(p, shield(), "Left")
    return p


beats = {"Attack1": 0.85, "Attack2": 0.7, "Taunt": (0.45, 0.72, 0.99), "HitA": 0.07, "HitB": 0.07, "GuardHit": 0.05, "GuardBroken": 0.08, "DieA": (0.62, 0.8), "DieB": 0.78, "DieC": 1.36}


def acts(p, libraries):
    """Slow, sure of his door, and never quite awake behind it."""
    import brawls
    from act import breathe, change
    from brawls import planted, weapon
    from fights import Fighter, flex, gait, nudge, shake
    from gestures import bump
    from limbs import Limbs
    from moves import fist, wave

    f = Fighter(p, libraries, 0.46)
    arms = Limbs(f)

    def door(looks, top=(0, 1, 0), **arm):
        """The left arm behind the door: where that looks and where its top is."""
        return {**dict(swing=36, out=20, turn=52, bend=80), **arm, "door": (looks, top)}

    def laid(at, looks, top, pole):
        """The door where it lies on the ground."""
        top = unit(np.asarray(top, float))
        looks = unit(np.asarray(looks, float) - top * (np.asarray(looks, float) @ top))
        return fist(f.who, "Left", at, top, np.cross(looks, top), pole=pole, on="world")

    hanging = dict(swing=0, out=17, turn=12, bend=24, along=(-0.14, -0.35, 0.93))
    stand = arms(change(f.rest, hips=(-0.010, -0.030, -0.030), turn=(10, 10, 3), spine=(-4, 20, -4), look=(6, 8, 6), shoulders=(0, -2), **planted((0.130, 0.055), (-0.115, -0.050), (30, -30))),
                 hanging, door((0.42, -0.04, 0.9), (0.06, 1, 0), swing=12, out=20, turn=40, bend=58))

    def dozing(t, q):
        q = breathe(q, t, 2.5, 2.6)
        # The door slides down while his head sinks; then he hoists it up again and looks about.
        sag = float(smoothstep(0.2, 2.5, t) * smoothstep(2.95, 2.75, t))
        hoist = bump(t, 2.72, 3.25, 0.3)
        about = bump(t, 3.2, 4.8, 0.25)
        q = nudge(q, hips=(0.010 * wave(t, 5.0), -0.010 * sag + 0.012 * hoist, 0), turn=(0, 0, 2 * wave(t, 5.0)), spine=(5 * about, 6 * sag - 5 * hoist, 2 * sag), look=(-30 * about * math.cos((t - 3.2) / 1.6 * math.pi) - 4 * sag, 22 * sag - 14 * hoist, 9 * sag - 6 * about))
        l, r = q["shoulders"]
        q["shoulders"] = (l + 12 * hoist - 5 * sag, r)
        return arms(q, {**hanging, "swing": 1.5 * wave(t, 2.5), "bend": 24 + 3 * wave(t, 5.0, 0.2)}, door((0.42, -0.04 - 0.08 * sag, 0.9), (0.06, 1, 0.08 * sag), swing=12 - 4 * sag + 6 * hoist, out=20, turn=40, bend=58 - 12 * sag + 14 * hoist))
    f.loop("Idle", 5.0, stand, tune=dozing)

    raised = dict(swing=18, out=38, turn=-10, bend=98, along=(-0.14, 0.95, 0.20))
    ready = arms(change(f.rest, hips=(0.0, -0.060, -0.030), turn=(-14, 14, 0), spine=(-6, 22, 0), look=(0, 6, 5), shoulders=(4, 6), **planted((0.120, 0.125), (-0.120, -0.095), (12, -44), 0.4)), raised, door((0.24, 0.0, 1), (0.03, 1, 0)))

    def stamping(t, q):
        a = wave(t, 2.0)
        return nudge(q, hips=(0.014 * a, 0.008 * wave(t, 2.0, 0.1, 2), 0), turn=(2 * a, 0, 2.5 * a), spine=(-3 * a, 2 * wave(t, 2.0, 0.1, 2), -3 * a), look=(3 * wave(t, 2.0, 0.1), 2 * wave(t, 2.0, 0.05, 2), 6 * wave(t, 2.0, -0.08)),
                     shaft=(0.004 * a, 0.012 * wave(t, 2.0, 0.2, 2), 0.010 * wave(t, 2.0, 0.1)), left=(0.004 * a, 0.008 * wave(t, 2.0, 0.05, 2), 0.006 * wave(t, 2.0, 0.3)))
    f.loop("Ready", 2.0, ready, tune=stamping)

    # He waddles, and when he runs the door goes first.
    slow = dict(knees=0.03, hips=(0, -0.012, 0), turn=(0, 6, 0), spine=(0, 6, 0), look=(0, 6, 0), shoulders=(2, 0))
    waddle = lambda long, size, phase: lambda t, q: nudge(q, look=(0, 2 * wave(t, long, phase * 2, 2), -size * wave(t, long, phase - 0.25)))
    lifted = lambda t, long, phase: 2.5 * wave(t, long, phase * 2 + 0.2, 2)
    arms.march("Walk", 1.2, ("Walk_Loop", 1.33333), slow, right=lambda a, t: dict(swing=2 + 15 * a, out=17, turn=12, bend=28 + 7 * a, along=(-0.14, -0.28 + 0.2 * a, 0.94)), left=lambda a, t: door((0.34, 0.02, 1), swing=26 + lifted(t, 1.2, 0.24), out=20, turn=50, bend=74),
               gait=gait(1.2, 7, 8, 6, 0.022, bob=0.008, line=1.7, right=0, left=0, more=waddle(1.2, 7, 0.24)), frame="half")
    rush = change(slow, knees=0.05, turn=(0, 2, 0), spine=(0, -8, 0), look=(0, 4, 0))
    arms.march("Run", 0.76667, ("Jog_Fwd_Loop", 0.93333), rush, right=lambda a, t: dict(swing=-14 + 26 * a, out=24, turn=4, bend=66 + 12 * a, along=(-0.18, 0.50 + 0.3 * a, 0.85)), left=lambda a, t: door((0.10, 0.03, 1), (0.02, 1, -0.03), swing=48 + lifted(t, 0.76667, 0.37), out=14, turn=56, bend=72),
               gait=gait(0.76667, 6, 9, 5, 0.014, bob=0.010, phase=0.37, line=1.5, right=0, left=0, more=waddle(0.76667, 6, 0.37)), phase=0.37, frame="world")

    # Behind the door only the horn and two eyes are left to see.
    lurking, shut = dict(swing=-20, out=36, turn=-6, bend=96, along=(-0.20, 0.95, 0.22)), door((0.0, -0.03, 1), swing=48, out=6, turn=58, bend=76)
    hidden = arms(change(ready, hips=(0.0, -0.100, -0.045), turn=(-6, 14, 0), spine=(-4, 24, 0), look=(0, 6, 8), shoulders=(8, 6), **planted((0.115, 0.115), (-0.125, -0.085), (14, -40), 0.45)), lurking, shut)

    def peeping(t, q):
        left = bump(t, 0.5, 1.5, 0.25)
        return nudge(breathe(q, t, 2.0, 1.8), hips=(0.012 * wave(t, 2.0), 0.006 * wave(t, 2.0, 0.1, 2), 0), look=(5 * wave(t, 2.0, 0.1), -3 * left, 8 * wave(t, 2.0, 0.1)), left=(0.004 * wave(t, 2.0), 0.006 * wave(t, 2.0, 0.05, 2), 0), shaft=(0.004 * wave(t, 2.0, 0.2), 0.010 * wave(t, 2.0, 0.2, 2), 0))
    f.loop("Guard", 2.0, hidden, tune=peeping)
    creep = change(slow, hips=(0, -0.050, 0), turn=(0, 8, 0), spine=(0, 10, 0), look=(0, 6, 4), shoulders=(6, 4))
    arms.march("GuardWalk", 1.2, ("Walk_Loop", 1.33333), creep, right=lambda a, t: {**lurking, "swing": -20 + 6 * a}, left=lambda a, t: {**shut, "swing": 46 + lifted(t, 1.2, 0.24)},
               gait=gait(1.2, 5, 5, 4, 0.018, bob=0.008, line=1.7, right=0, left=0, more=waddle(1.2, 5, 0.24)), frame="half")
    jolt = nudge(hidden, hips=(0.0, -0.022, -0.055), turn=(6, -8, 3), spine=(6, -14, 4), look=(4, -12, 10))
    jolt = arms(change(jolt, left_foot=dict(pitch=-12)), dict(swing=-6, out=42, turn=-10, bend=92, along=(-0.26, 0.94, 0.18)), door((0.08, 0.04, 1), (0.05, 1, -0.05), swing=26, out=12, turn=66, bend=98))
    f.flail("GuardHit", [(0, hidden), (0.055, jolt, "snap"), (0.13, nudge(jolt, hips=(0, -0.008, -0.006), look=(-6, 8, -8)), "flow"), (0.23, nudge(hidden, hips=(0, -0.010, 0.010), spine=(0, 4, 0)), "flow"), (0.36667, hidden)], hips=0, spine=0, look=-0.01,
            tune=lambda t, q: nudge(flex(q, LeftLowerArm=(shake(t, 0.055, 4), 0, shake(t, 0.055, 3))), spine=(shake(t, 0.055, 2), 0, 0)))

    # Beaten open: the door flies aside and takes him along.
    dazed = arms(change(f.rest, hips=(0.0, -0.045, -0.030), turn=(8, 8, 0), spine=(0, 16, 0), look=(0, 18, 0), shoulders=(-6, -8), **planted((0.140, 0.050), (-0.130, -0.030), (32, -32), 0.2)),
                 dict(swing=4, out=15, turn=10, bend=30, along=(-0.14, -0.42, 0.90)), door((0.85, 0.08, 0.50), (0.16, 0.98, 0.10), swing=6, out=26, turn=24, bend=62))
    lx, lz, rx, rz = 0.115, 0.115, -0.125, -0.085
    open_wide = arms(change(hidden, hips=(0.020, -0.050, -0.075), turn=(38, -8, 8), spine=(30, -20, 8), look=(24, -14, 12), shoulders=(10, 10), left_foot=dict(pitch=-16)),
                     dict(swing=34, out=46, turn=-14, bend=70, along=(-0.30, 0.93, 0.20)), door((0.75, 0.15, 0.40), (0.25, 0.95, 0.05), swing=34, out=68, turn=6, bend=28))
    reel = arms(change(open_wide, hips=(-0.020, -0.070, -0.120), turn=(10, -4, -6), spine=(4, -10, -10), look=(-10, -16, -16), left_foot=dict(at=(0.140, -0.02), pitch=0, yaw=30), right_foot=dict(at=(-0.130, -0.15))),
                dict(swing=4, out=46, turn=-4, bend=50, along=(-0.45, 0.60, 0.66)), door((0.90, 0.1, 0.35), (0.12, 0.97, 0.15), swing=14, out=50, turn=8, bend=34))
    sag = arms(change(reel, hips=(0.022, -0.080, -0.085), turn=(14, 12, 7), spine=(4, 22, 9), look=(12, 24, 16)), dict(swing=12, out=18, turn=12, bend=24, along=(-0.14, -0.25, 0.95)), door((0.85, 0.08, 0.50), (0.16, 0.98, 0.10), swing=16, out=28, turn=26, bend=52))
    f.flail("GuardBroken", [(0, hidden), (0.08, open_wide, "snap"), (0.20, nudge(open_wide, hips=(0.004, -0.008, -0.012), look=(6, 0, 6)), "flow"), (0.42, reel, "flow"), (0.76, sag, "flow"), (1.2, dazed)], hips=0, spine=0, look=-0.02, tune=lambda t, q: nudge(q, spine=(shake(t, 0.08, 4), 0, 0)),
            steps=[("right_foot", 0.10, 0.30, (rx, rz), (-0.130, -0.15), -40, -34, 0.04), ("left_foot", 0.28, 0.48, (lx, lz), (0.140, -0.02), 14, 30, 0.04), ("right_foot", 0.62, 0.84, (-0.130, -0.15), (-0.130, -0.030), -34, -32, 0.03), ("left_foot", 0.88, 1.06, (0.140, -0.02), (0.140, 0.050), 30, 32, 0.025)])

    # Three knocks on the door, and a roar over its rim.
    lx, lz, rx, rz = 0.120, 0.125, -0.120, -0.095
    front = door((-0.10, 0, 1), swing=30, out=20, turn=60, bend=80)
    drum = arms(change(ready, hips=(0.0, -0.050, -0.030), turn=(-6, 12, 0), spine=(-8, 18, 0), look=(0, 0, 0)), dict(swing=58, out=26, turn=18, bend=84, along=(-0.20, 0.92, 0.34)), front)
    knock = arms(change(drum, hips=(0.004, -0.066, -0.026), spine=(2, 22, 0), look=(0, 6, 4)), dict(swing=60, out=14, turn=36, bend=54, along=(0.36, 0.72, 0.60)), {**front, "swing": 26})
    roar = arms(change(ready, hips=(0.0, -0.020, 0.010), turn=(-4, -2, 0), spine=(0, -10, 0), look=(0, -20, 0), shoulders=(10, 12)), dict(swing=24, out=60, turn=-26, bend=68, along=(-0.32, 0.94, 0.08)), door((0.72, 0.0, 0.70), (0.10, 1, 0), swing=28, out=46, turn=20, bend=66))
    f.flail("Taunt", [(0, ready), (0.27, drum, "flow"), (0.45, knock, "snap"), (0.585, drum, "flow"), (0.72, knock, "snap"), (0.855, drum, "flow"), (0.99, knock, "snap"), (1.12, change(drum, hips=(0, -0.070, -0.04), spine=(-4, 30, 0), look=(0, 14, 0)), "flow"), (1.32, roar, "snap"), (1.72, nudge(roar, look=(0, -4, 0)), "hold"), (2.0, ready)], hips=0, spine=0.02, look=0.0,
            tune=lambda t, q: nudge(q, look=(8 * bump(t, 1.25, 1.8, 0.15) * wave(t, 0.26667), 0, 5 * bump(t, 1.25, 1.8, 0.15) * wave(t, 0.26667, 0.2)), spine=(0, sum(shake(t, k, 3) for k in (0.45, 0.72, 0.99)), 0)))

    startled = arms(change(nudge(stand, hips=(0.0, 0.026, -0.030)), spine=(6, 2, 0), look=(26, -12, 12), shoulders=(16, 14), left_foot=dict(pitch=12), right_foot=dict(pitch=12)), dict(swing=14, out=28, turn=4, bend=58, along=(-0.22, 0.30, 0.92)), door((0.42, 0.02, 0.9), (0.06, 1, 0), swing=22, out=24, turn=46, bend=80))
    squint = arms(change(ready, hips=(0.012, -0.050, 0.005), turn=(-6, 18, 3), spine=(-2, 28, 6), look=(0, 0, 20)), dict(swing=6, out=20, turn=10, bend=46, along=(-0.16, 0.05, 0.98)), door((0.24, 0.0, 1), swing=32, out=20, turn=52, bend=78))
    f.flail("Alert", [(0, stand), (0.15, startled, "snap"), (0.30, nudge(startled, hips=(0, -0.035, 0.0), look=(-10, 0, 0)), "flow"), (0.58, squint, "flow"), (0.74, nudge(squint, look=(0, 0, -5)), "hold"), (1.0, ready)], hips=0.02, spine=0, look=0.03, steps=[("left_foot", 0.34, 0.54, (0.130, 0.055), (lx, lz), 30, 12, 0.04), ("right_foot", 0.72, 0.92, (-0.115, -0.050), (rx, rz), -30, -44, 0.035)])

    # The chop: up on the toes, the cleaver far behind the helmet, then down past the rim of the door, which he swings out of the way.
    aside = lambda swing=22, out=34, bend=74, looks=(0.55, 0.0, 0.85): door(looks, (0.05, 1, 0), swing=swing, out=out, turn=34, bend=bend)
    heave = arms(change(ready, hips=(-0.012, -0.010, -0.060), turn=(-26, -4, -4), spine=(-20, -14, -6), look=(2, 2, -4), shoulders=(4, 16), left_foot=dict(pitch=0, lift=0.045), right_foot=dict(pitch=4, yaw=-54)), dict(swing=138, out=20, turn=4, bend=84, along=(0.0, 0.20, -0.98)), door((0.18, 0.02, 1), swing=44, out=20, turn=48, bend=74))
    over = arms(change(ready, hips=(0.0, -0.045, 0.030), turn=(-4, 12, 0), spine=(-2, 14, 0), look=(0, 8, 0), shoulders=(0, 12), left_foot=dict(at=(0.120, 0.180)), right_foot=dict(pitch=26, yaw=-32)), dict(swing=118, out=8, turn=6, bend=52, along=(-0.06, 0.95, -0.05)), aside(28, 28, 76, (0.4, 0.0, 0.9)))
    chop = arms(change(over, hips=(0.004, -0.095, 0.085), turn=(12, 26, 2), spine=(14, 24, 3), look=(0, 14, 2), shoulders=(-2, 4), right_foot=dict(pitch=44, yaw=-18)), dict(swing=74, out=6, turn=10, bend=20, along=(-0.06, 0.40, 0.91)), aside(34, 34, 92))
    low = arms(change(chop, hips=(0.012, -0.125, 0.085), turn=(20, 30, 4), spine=(18, 30, 5), look=(2, 18, 6)), dict(swing=46, out=8, turn=14, bend=22, along=(-0.05, 0.10, 0.99)), aside(26, 38, 92))
    haul = arms(change(ready, hips=(0.004, -0.090, 0.030), turn=(2, 20, 2), spine=(4, 24, 2), look=(0, 8, 4)), dict(swing=14, out=20, turn=14, bend=72, along=(-0.14, 0.62, 0.77)), aside(24, 28, 78, (0.4, 0.0, 0.9)))
    f.flail("Attack1", [(0, ready), (0.34, heave, "flow"), (0.64, nudge(heave, hips=(-0.004, 0.006, -0.012), spine=(-3, -4, 0)), "hold"), (0.755, over, "snap"), (0.85, chop, "flow"), (0.94, low, "flow"), (1.06, nudge(low, hips=(-0.006, 0.010, -0.014), look=(0, -8, -4)), "flow"), (1.23, haul, "flow"), (1.4, ready)], hips=0.05, spine=0.03, look=0.02,
            tune=lambda t, q: nudge(flex(q, RightUpperArm=(0, 0, 2.5 * bump(t, 0.3, 0.66) * wave(t, 0.13333))), spine=(0, shake(t, 0.86, 3), 0)),
            steps=[("left_foot", 0.12, 0.34, (lx, lz), (lx, lz - 0.02), 12, 12, 0.0), ("left_foot", 0.58, 0.80, (lx, lz - 0.02), (0.120, 0.180), 12, 12, 0.05), ("left_foot", 1.16, 1.34, (0.120, 0.180), (lx, lz), 12, 12, 0.03)])

    # The bash: he leans back behind the door, and then the whole weight goes into it.
    gather = arms(change(ready, hips=(-0.006, -0.110, -0.085), turn=(24, 8, 0), spine=(22, 12, 0), look=(0, 6, 4), shoulders=(8, 4), left_foot=dict(lift=0.04, pitch=0), right_foot=dict(yaw=-50)), dict(swing=-26, out=34, turn=0, bend=88, along=(-0.24, 0.92, 0.30)), door((-0.40, -0.03, 1), swing=8, out=26, turn=56, bend=100))
    slam = arms(change(ready, hips=(0.004, -0.095, 0.115), turn=(-12, 20, 0), spine=(-14, 16, 0), look=(0, 0, 4), shoulders=(4, 4), left_foot=dict(at=(0.115, 0.250), pitch=0), right_foot=dict(at=(rx, rz + 0.06), pitch=40, yaw=-24)), dict(swing=-34, out=30, turn=6, bend=44, along=(-0.24, 0.10, 0.96)), door((0.30, 0.05, 1), (0.0, 1, -0.05), swing=74, out=8, turn=62, bend=50))
    f.flail("Attack2", [(0, ready), (0.30, gather, "flow"), (0.50, nudge(gather, hips=(0, -0.008, -0.012), spine=(3, 3, 0)), "hold"), (0.70, slam, "snap"), (0.80, nudge(slam, hips=(0, -0.008, 0.010), spine=(-2, 5, 0)), "flow"), (0.98, nudge(slam, hips=(0, 0.004, -0.012), spine=(0, -6, 0)), "flow"), (1.3, ready)], hips=0.045, spine=0.02, look=0.02,
            tune=lambda t, q: nudge(flex(q, LeftLowerArm=(shake(t, 0.70, 4), 0, 0)), spine=(0, shake(t, 0.70, 4), 0)),
            steps=[("left_foot", 0.46, 0.69, (lx, lz), (0.115, 0.250), 12, 10, 0.05), ("right_foot", 0.60, 0.82, (rx, rz), (rx, rz + 0.06), -44, -24, 0.0), ("left_foot", 1.0, 1.18, (0.115, 0.250), (lx, lz), 10, 12, 0.035), ("right_foot", 1.10, 1.28, (rx, rz + 0.06), (rx, rz), -24, -44, 0.03)])

    brawls.hits(f, ready, force=0.8, arms=dict(HitA=arms.at(dict(swing=30, out=48, turn=-12, bend=84, along=(-0.28, 0.94, 0.18)), door((0.10, 0.06, 1), (0.10, 1, -0.05), swing=30, out=16, turn=60, bend=92)),
                                               HitB=arms.at(dict(swing=42, out=26, turn=10, bend=98, along=(-0.14, 0.97, 0.10)), door((0.50, 0.04, 0.85), (0.02, 1, 0), swing=38, out=36, turn=34, bend=74))))
    brawls.reels(f, dazed, size=0.9, more=lambda t, q: nudge(q, left=(0, 0, -0.014 * wave(t, 1.0, 0.12))))

    # He falls like a tree, and the door falls on him.
    flat = lambda x, z, way, edge, pole: {**weapon((x, 0.026, z), way, edge, pole=pole), "right_roll": None}
    brawls.fall_back(f, ready, length=1.4, flung=arms.at(dict(swing=62, out=44, turn=-8, bend=58, along=(-0.32, 0.90, 0.15)), door((0.25, 0.15, 1), (0.1, 0.98, -0.15), swing=62, out=22, turn=44, bend=66), "chest"),
                     falling=arms.at(dict(swing=78, out=54, turn=-10, bend=44, along=(-0.45, 0.85, 0.20)), door((0.10, 0.10, 1), (0.05, 1, -0.10), swing=58, out=14, turn=56, bend=78), "chest"),
                     lying=dict(slant=20, shaft=flat(-0.480, -0.720, (-0.85, 0.02, -0.5), (0.5, 0, -0.85), (-0.4, 0.15, 0.9)), left=laid((0.010, 0.205, -0.470), (0.10, 1, 0.10), (0.05, 0.09, -1), (1, 0.2, 0.2))))
    brawls.spin_down(f, ready, tip=95, wheeling=arms.at(dict(swing=30, out=60, turn=4, bend=40, along=(-0.60, 0.75, 0.25)), door((0.75, 0.05, 0.60), (0.08, 1, 0), swing=26, out=58, turn=12, bend=44)),
                     falling=arms.at(dict(swing=66, out=30, turn=14, bend=52, along=(-0.15, 0.88, 0.45)), door((0.60, 0.05, 0.80), (0.10, 1, 0), swing=44, out=44, turn=26, bend=58)),
                     lying=dict(slant=20, shaft=flat(0.450, -0.820, (0.55, 0.02, -0.83), (0.83, 0, 0.55), (0.9, 0.3, 0.5)), left=laid((-0.560, 0.045, -0.660), (0, 1, 0), (0.10, 0, -1), (-0.3, 0.6, 0.6))))
    limp = dict(swing=4, out=22, turn=8, bend=58, along=(-0.20, 0.55, 0.81))
    brawls.kneel_down(f, ready, slack=arms.at(limp, door((0.05, -0.03, 1), swing=42, out=10, turn=58, bend=84)), swaying=arms.at({**limp, "swing": -2}, door((0.05, 0.05, 1), (0, 1, -0.05), swing=36, out=10, turn=58, bend=88)), height=0.036, z=0.04, tip=97,
                      lying=dict(slant=20, shaft=flat(-0.460, 0.440, (-0.55, 0.02, 0.83), (-0.83, 0, -0.55), (-0.6, 0.3, -0.8)), left=laid((-0.020, 0.062, 0.240), (0, -1, 0), (0, 0, 1), (1, 0.5, -0.2))))
    p.clips = f.clips
