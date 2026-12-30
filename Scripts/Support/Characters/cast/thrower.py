"""A hook thrower of the Chain legion: tall and thin, a violet hood over an iron muzzle, small hooks on a bandolier, and a hook on a long chain that is wound around the arm."""
import math

import numpy as np

import brutes as b
import garments as g
import surface
from cast import soldier
from surface import Noise, Piece, catmull, circle, lerp, smoothstep, sweep, unit

violet = "#4c2e60"
dusk = "#34223f"


def hood(p):
    """A pointed hood of worn cloth, made of arches from one side of the neck over the head to the other."""
    head = p.limb_body("", "head")
    eye = p.h.joint("joint-l-eye")
    middle = p.joint["Head"][2] + 0.01
    face = eye[2]
    noise = Noise(6)
    # Each arch: how far back it stands, how much of the head it goes around, its size and how far it hangs.
    arches = [(face + 0.052, 146, 0.90, -0.022), (face + 0.046, 148, 0.94, -0.012), (face + 0.010, 151, 0.99, 0.000), (middle + 0.03, 152, 1.0, 0.010), (middle - 0.03, 152, 1.0, 0.014), (middle - 0.085, 152, 0.92, 0.006), (middle - 0.13, 152, 0.72, -0.004), (middle - 0.175, 152, 0.47, -0.026), (middle - 0.225, 152, 0.25, -0.062), (middle - 0.27, 152, 0.10, -0.108), (middle - 0.29, 152, 0.02, -0.140)]
    columns = 25
    center = np.array([0, eye[1] - 0.012, 0])
    rows = []
    for z, half, size, up in arches:
        a = np.radians(np.linspace(-half, half, columns))
        d = np.stack([np.sin(a), np.cos(a), a * 0], 1)
        at = np.clip(z, middle - 0.055, middle + 0.045)
        r = np.array([head.outer((0, center[1], at), w, 0.4) or 0.1 for w in d])
        r = np.maximum(r, 0.105)
        low = smoothstep(95, 150, np.abs(np.degrees(a)))
        r = r * (1 - low) + 0.118 * low
        for _ in range(3):
            r[1:-1] = (r[:-2] + r[2:] + 2 * r[1:-1]) / 4
        q = center + d * ((r + 0.014) * size)[:, None]
        q[:, 1] += up
        q[:, 2] = z - low * 0.030 * (z > middle) - 0.030 * (z > face) * np.abs(np.sin(a)) + 0.004 * noise(np.stack([a * 3, a * 0 + z * 30, a * 0], 1))
        # Behind, the cloth falls to the neck instead of closing below the skull.
        q[:, 1] -= low * 0.030
        rows.append(q)
    grid = np.array(rows)
    v = grid.reshape(-1, 3)
    n = len(rows)
    uv = surface.grid_uv(n, columns) * (0.62, 0.34)
    look = dict(material="linen", color=violet, dirt=1.0)
    outer = Piece(v, surface.grid_faces(n, columns), None, uv, **look)
    if (outer.normals() * (v - (0, center[1], middle))).sum() < 0:
        outer.flip()
    w = np.tile(p.only("Head"), (len(v), 1))
    share = smoothstep(center[1] - 0.08, center[1] - 0.15, v[:, 1])[:, None] * 0.75
    outer.w = w * (1 - share) + p.only("Neck") * share
    inner = Piece(v - outer.normals() * 0.006, outer.f[:, ::-1], outer.w, None, **{**look, "color": "#1d1424"})
    p.add(outer)
    p.add(inner)
    rim = grid[0]
    away = unit(rim - (0, center[1], face - 0.05))
    p.add(sweep(catmull(rim, 30), circle(6, 0.0085), unit(catmull(rim, 30) - (0, center[1], face - 0.05)), weights=np.tile(p.only("Head"), (30, 1)), **look))
    return rim, away


def muzzle(p):
    """An iron cage riveted over mouth and jaw."""
    eye = p.h.joint("joint-l-eye")
    head = p.limb_body("", "head")
    chin = p.y("chin")
    middle = np.array([0, 0, p.joint["Head"][2] + 0.035])
    heights = (eye[1] - 0.052, eye[1] - 0.092, chin - 0.004)
    lines = []
    w = p.only("Head")
    look = dict(material="rust", color="#5a4a40")
    for k, y in enumerate(heights):
        a = np.radians(np.linspace(-88, 88, 15))
        d = np.stack([np.sin(a), a * 0, np.cos(a)], 1)
        r = np.array([head.outer((0, y, middle[2]), x, 0.4) or 0.07 for x in d])
        for _ in range(4):
            r[1:-1] = np.maximum(r[1:-1], (r[:-2] + r[2:]) / 2)
        q = np.array([0, y, middle[2]]) + d * (r + (0.012, 0.016, 0.010)[k])[:, None]
        if k == 0:
            q[:, 1] += 0.012 * np.cos(a) ** 6
        lines.append(q)
        p.add(sweep(q, surface.strap_profile((0.017, 0.013, 0.019)[k], 0.006, 0.3), d, weights=np.tile(w, (15, 1)), **look))
    for c in (2, 4, 6, 8, 10, 12):
        bar = catmull(np.array([q[c] for q in lines]) , 6)
        out = unit(bar - (0, 0, 0) - np.array([0, 0, middle[2]]) * (0, 0, 1) - bar * (0, 1, 0))
        p.add(sweep(bar + out * 0.003, circle(5, 0.0058, 0.8), out, weights=np.tile(w, (6, 1)), **look))
        for q in (lines[0], lines[2]):
            p.place(g.stud(0.0055, sides=6, material="iron", color=b.iron, wear=0.9), q[c] + unit((q[c] - middle) * (1, 0, 1)) * 0.008, out=(q[c] - middle) * (1, 0, 1), snap=False, w=w)
    # Straps carry it back below the hood.
    for sign in (1, -1):
        i = -1 if sign > 0 else 0
        start = lerp(lines[0][i], lines[2][i], 0.4)
        p.add(sweep(catmull([start, start + (sign * 0.004, 0.006, -0.04), start + (-sign * 0.012, 0.010, -0.085)], 5), surface.strap_profile(0.026, 0.005), (sign, 0, 0), weights=np.tile(w, (5, 1)), material="leather", color="#3f281a"))
        p.add(sweep(np.array([lines[0][i], lines[1][i], lines[2][i]]), surface.strap_profile(0.016, 0.006, 0.3), (sign, 0, 0.1), weights=np.tile(w, (3, 1)), **look))


def small_hook(size=0.085, wire=0.0055, **looks):
    """A hook with an eye, along Y, its eye at the origin and its bow hanging down."""
    look = {**dict(material="iron", color="#7a6f68", wear=0.9), **looks}
    line = catmull([(0, 0, 0), (0, -size * 0.55, 0), (0.004, -size * 0.92, 0), (size * 0.25, -size * 1.08, 0), (size * 0.46, -size * 0.86, 0), (size * 0.44, -size * 0.6, 0)], 9)
    return surface.tube(line, wire * np.array([0.8, 0.9, 1, 1.1, 1.2, 1.15, 1.0, 0.7, 0.08]), 5, (0, 0, 1), **look)


def make(source, aim):
    p = b.body(source, aim, "thrower",
               dict(muscle=0.62, weight=0.08, height=0.6, details={
                   "legs/measure-upperleg-height": -0.5, "legs/measure-lowerleg-height": -0.35, "torso/torso-scale-horiz": -0.3, "ears/ear-scale": -0.8, "ears/ear-scale-vert": 0.0, "ears/ear-wing": -1.0, "ears/ear-shape-pointed": 0.3, "head/head-square": 0.2, "head/head-scale-vert": 0.5,
                   "cheek/cheek-volume": -1.0, "nose/nose-scale-vert": 0.8, "nose/nose-width2": 0.2, "nose/nose-hump": 1.0, "neck/neck-scale-vert": 0.3, "neck/measure-neck-circ": 0.2, "chin/chin-width": 0.6}),
               dict(skin="#6b6a61", shade="#2f2d2c", muscle=1.0, roughness=0.6, seed=4), seed=7, tall=2.0, head=1.08, hands=1.32)
    p.eye_bones()
    p.weapon_bones()
    y = p.y
    noise = Noise(12)
    tear = lambda k, a, size: noise(p.v * k + a) * size + noise(p.v * k * 2.6 + a) * size * 0.6
    leather = dict(material="leather", color="#432a1c", wear=0.6)
    b.lean(p, soldier.trousers(p, "#3b3230", bag=0.012, end=0.55, wrinkle=0.010, hem=lambda q: q.hole("LeftUpperLeg", 25, 0.75, 0.04, 0.07, seed=6)), 0.3)
    g.boots(p, top=0.3, offset=0.012, rows=10, columns=14, wrinkle=0.006, color="#3a2820", sole=0.018, heel_size=0.03, heel_tip=1.0, bulk=0.004)
    for side, seed in (("Left", 5), ("Right", 8)):
        b.wrapped(p, side, "LowerLeg", 0.3, 0.86, "#6d5a48", 7, 0.036, seed, lift=0.010)

    b.burning_eyes(p)
    b.tusks(p, 0.028, sides=(1.0, 1.0), thick=0.006)
    hood(p)
    muzzle(p)
    # The cloth of the hood goes on over the shoulders and ends in rags.
    v = p.v
    arm = np.minimum(p.limb("LeftUpperArm", -0.8, 0.42, 0.35), p.limb("RightUpperArm", -0.8, 0.42, 0.35))
    points = np.abs(((p.angle + 9) / 27) % 1 * 2 - 1)
    low = np.interp(np.abs(p.angle), [0, 40, 90, 140, 180], [y("bust+0.055"), y("bust+0.075"), y("pit+0.03"), y("bust+0.05"), y("bust-0.01")]) - 0.065 * points
    trunk = np.where(p.torso_share > 0.15, np.maximum(low - v[:, 1], v[:, 1] - y("neck+0.03")), 1.0)
    share = sum(p.vw[:, p.sk.names.index(f"{s}Shoulder")] for s in ("Left", "Right"))
    field = np.minimum(trunk, np.where(v[:, 1] > y("pit-0.02"), arm, 1.0))
    field = np.where((share > 0.3) & (v[:, 1] > y("pit+0.02")) & (v[:, 1] < y("neck+0.03")), np.minimum(field, -0.01), field) + tear(17, 2, 0.028)
    fold = g.creases(p, 1.0, 3)
    cape = p.shell(field, offset=lambda q, n: 0.017 + 0.016 * smoothstep(y("neck-0.04"), y("bust+0.05"), q[:, 1]) + fold(q, (1.1, 0.7, 1.1), 9) * 0.009, smooth=6, least=0.006, material="linen", color=violet, dirt=1.0, hide=False)
    b.lean(p, cape, 0.3)
    for name, at, down, wide, seed in (("CapeA", (0.13, y("bust+0.06"), -0.2), (0.02, -0.30, -0.05), 0.09, 3), ("CapeB", (-0.10, y("bust+0.05"), -0.2), (-0.03, -0.38, -0.05), 0.10, 4), ("CapeC", (-0.17, y("pit"), 0.1), (-0.02, -0.17, 0.02), 0.07, 6)):
        spot, way, _ = (q[0] for q in p.body.nearest(np.array([at])))
        b.tail(p, name, spot + way * 0.026, down, wide, "UpperChest", way, 2, seed, violet)
    b.collar(p, radius=0.086, height=0.05, thick=0.012, hanging=0.28, joints=4, seed=2, at="neck-0.004", ahead=0.018)

    # The bandolier, over the cape, and the hooks that hang from it.
    trunk = p.limb_body("", "torso")
    dressed = surface.join([surface.Piece(q.v, q.f, p.pad(q.w)) for q in (trunk, cape)])
    dressed = surface.Body(dressed.v, dressed.f, dressed.w)
    chest = p.joint["UpperChest"][2]
    snap = lambda points: [dressed.nearest(np.array([q]))[0][0] for q in points]
    spots = snap([(0.11, y("shoulder+0.05"), chest + 0.02), (0.07, y("bust+0.05"), chest + 0.2), (-0.03, y("under-0.03"), chest + 0.2), (-0.13, y("waist+0.05"), chest + 0.12), (-0.2, y("waist+0.02"), chest - 0.02), (-0.1, y("under-0.06"), chest - 0.2), (0.05, y("bust+0.04"), chest - 0.2)])
    band = p.strap(spots, 0.056, 0.008, every=0.03, lift=0.006, body=dressed, relax=5, closed=True, **leather)
    line = band.v.reshape(-1, 6, 3)[:, 3:5].mean(1)
    near = p.body.nearest(line)
    front = [i for i in range(len(line)) if near[1][i][2] > 0.45 and y("waist+0.06") < line[i][1] < y("shoulder-0.03")]
    r = np.random.default_rng(5)
    for i in front[::2]:
        n = near[1][i]
        turn = r.uniform(-12, 12)
        d = np.array([math.sin(math.radians(turn)), math.cos(math.radians(turn)), 0])
        p.place(small_hook(0.092 * r.uniform(0.9, 1.1)), line[i] + n * 0.007 + (0, 0.012, 0), out=n, up=d, snap=False, w=near[2][i])
        p.place(g.stud(0.0085, sides=6, material="iron", color=b.iron, wear=0.9), line[i] + n * 0.004 + (0, 0.012, 0), out=n, snap=False, w=near[2][i])

    # Belt, and long torn cloth that makes him look taller still.
    belt = g.belt(p, y("hip+0.09"), width=0.045, thick=0.009, lift=0.014, count=40, **leather)
    top = belt.path[np.argmax(belt.path[:, 2])]
    p.place(g.buckle(0.06, 0.055, 0.006, color=b.iron, material="iron"), top, out=(0, 0, 1), snap=False, w=belt.path_w[0])
    path = (belt.path - belt.out * 0.006, belt.out)
    g.panel(p, "Front", (-24, 24), y("hip+0.075"), 0.66, columns=8, rows=11, chains=1, joints=4, folds=1.5, fold_depth=0.014, hem=lambda u: g.ragged(u, 0.24, 4, 5), path=path, seed=2, material="linen", color=violet)
    g.panel(p, "Back", (128, 232), y("hip+0.075"), 0.78, columns=12, rows=11, chains=2, joints=4, folds=2.5, fold_depth=0.018, hem=lambda u: g.ragged(u, 0.3, 7, 8), path=path, seed=5, flare=1.15, material="linen", color=dusk)
    for name, degrees, long, seed in (("SideL", 72, 0.5, 3), ("SideR", -80, 0.42, 9)):
        a = math.radians(degrees)
        d = np.array([math.sin(a), 0, math.cos(a)])
        o = belt.path[np.argmax(belt.out @ d)]
        b.tail(p, name, o + d * 0.004, d * 0.05 + (0, -long, 0), 0.11, "Hips", d, 3, seed, violet)

    # The chain: wound around the right arm, through the fist, and down to the hook.
    arm = p.limb_body("Right", "arm")
    elbow, wrist = p.joint["RightLowerArm"], p.joint["RightHand"]
    along = unit(wrist - elbow)
    ts = np.linspace(0.10, 1.0, 44)
    start = unit(np.cross(along, (0, 0, 1)))
    other = np.cross(along, start)
    points = []
    for k, t in enumerate(ts):
        a = k / 43 * 2 * math.pi * 4.6 + 0.6
        d = start * math.cos(a) + other * math.sin(a)
        o = lerp(elbow, wrist, t)
        points.append(o + d * ((arm.outer(o, d, 0.3) or 0.03) + 0.008))
    chain = [piece for piece, _ in b.links(points, size=0.036, wire=0.0052, sides=4, material="rust", color=b.rust)]
    for piece in chain:
        middle = piece.v.mean(0)
        piece.w = np.tile(p.pad(arm.nearest(middle[None])[2]), (len(piece.v), 1))
    p.add(surface.join(chain))
    fist = p.sk.shaped[p.sk.names.index("WeaponR")]
    turn = p.sk.shaped_rotation(p.sk.names.index("WeaponR"))
    thumb, knuckles = turn[:, 1], turn[:, 2]
    into = [points[-1], points[-1] + thumb * 0.05 + along * 0.02, fist + thumb * 0.06 - along * 0.01, fist, fist - thumb * 0.045 + along * 0.012]
    look = dict(material="rust", color=b.rust, size=0.042, wire=0.0062)
    b.chain(p, into, bone="RightHand", **look)
    begin = into[-1]
    down = [begin, begin + (0, -0.12, 0), begin + (0, -0.26, 0), begin + (0, -0.40, 0)]
    long = b.chain(p, down, bone="WeaponR", name="Throw", joints=4, surface_name="Weapon", **look)
    iron = b.cargo_hook(reach=0.27, belly=0.085, thick=0.019, shank=0.07, color=b.rust)[3:]
    end = np.array(down[-1])
    last = p.only("Cloth_Throw_0_3")
    flip = np.array([[1.0, 0, 0], [0, -1.0, 0], [0, 0, -1.0]])
    for piece in iron:
        q = piece.moved(flip, end + (0, 0.075, 0.0))
        q.w = np.tile(last, (len(q.v), 1))
        q.surface = "Weapon"
        p.add(q)
    eye = catmull([(0, 0.0, -0.013), (0, 0.016, 0), (0, 0, 0.013), (0, -0.016, 0)], 8, True)
    ring = sweep(eye + end + (0, -0.012, 0), circle(5, 0.0065), (1, 0, 0), closed=True, material="rust", color=b.rust)
    ring.w, ring.surface = np.tile(last, (len(ring.v), 1)), "Weapon"
    p.add(ring)
    # The next one is ready in the left hand.
    spare = [surface.lathe([(0.0, -0.055), (0.014, -0.052), (0.016, 0), (0.014, 0.052), (0.0, 0.055)], 8, material="wood", color="#5d4128")]
    line = catmull([(0, 0, 0.012), (0, 0.0, 0.07), (0, 0.004, 0.125), (0, 0.045, 0.165), (0, 0.085, 0.145), (0, 0.088, 0.105)], 11)
    spare.append(surface.tube(line, 0.0085 * np.array([1, 1, 1, 1, 1.05, 1.15, 1.2, 1.1, 0.9, 0.55, 0.06]), 6, (1, 0, 0), material="rust", color=b.rust))
    g.hold(p, spare, "Left")
    return p


beats = {"Attack1": 0.95, "Attack2": 0.6, "Taunt": 0.55, "HitA": 0.07, "HitB": 0.07, "DieA": 0.62, "DieB": 0.78, "DieC": 1.36, "JumpDown": 0.42, "PlungeLand": 0.05}


def acts(p, libraries):
    """All elbows and patience: he lets the hook circle, tilts his head and waits for a gap."""
    import brawls
    import raids
    from act import breathe, change
    from brawls import planted, weapon
    from fights import Fighter, flex, gait, nudge, shake
    from gestures import bump
    from limbs import Limbs, mixed
    from moves import wave

    f = Fighter(p, libraries, 0.1)
    arms = Limbs(f)
    # The fist lets the chain run over the knuckles: what hangs from it only turns with the wrist.
    dangling = dict(swing=6, out=17, turn=20, bend=42, along=(-0.05, 0.35, 0.94))
    spare = dict(swing=10, out=16, turn=34, bend=62, palm=30, flex=10, grip=1.0)
    stand = arms(change(f.rest, hips=(-0.010, -0.040, -0.035), turn=(-10, 13, -2), spine=(4, 24, 3), look=(-2, 4, -8), shoulders=(2, 4), **planted((0.075, 0.075), (-0.085, -0.045), (18, -30))), dangling, spare)

    def waiting(t, q):
        q = breathe(q, t, 2.5, 1.6)
        jerk = lambda at, long=0.6: bump(t, at, at + long, 0.12)
        tilt = jerk(0.9, 1.1) - jerk(2.6, 0.9)
        test = bump(t, 3.4, 4.8, 0.25)
        q = nudge(q, hips=(0.008 * wave(t, 5.0), 0.003 * wave(t, 2.5), 0), turn=(2 * wave(t, 5.0, 0.1), 0, 1.5 * wave(t, 5.0)), spine=(-3 * test, 4 * test, 0), look=(16 * tilt - 10 * test, -5 * abs(tilt) + 12 * test, -24 * tilt - 8 * test))
        # The wrist keeps the hook circling. Now and then he holds the spare one up to his eyes and tries its point.
        x, y = wave(t, 0.83333), wave(t, 0.83333, 0.25)
        near = mixed(spare, dict(swing=34, out=12, turn=36, bend=112, palm=10, flex=6, grip=1.0), test)
        return arms(q, {**dangling, "swing": 6 + 1.5 * x, "bend": 42 + 3 * y, "along": (-0.05 + 0.12 * x, 0.35 + 0.08 * y, 0.94)}, {**near, "bend": near["bend"] + 2 * wave(t, 0.25) * test})
    f.loop("Idle", 5.0, stand, tune=waiting)

    reached = dict(swing=52, out=20, turn=20, bend=58, palm=20, flex=4, grip=1.0)
    whirling = dict(swing=24, out=40, turn=-8, bend=104, along=(0.15, 0.95, -0.05))
    ready = arms(change(f.rest, hips=(0.0, -0.070, -0.035), turn=(-30, 14, 0), spine=(-10, 18, -3), look=(2, 2, -6), shoulders=(4, 8), **planted((0.090, 0.130), (-0.090, -0.110), (6, -58), 0.35)), whirling, reached)

    def twirling(t, q):
        a = wave(t, 1.6)
        x, y = wave(t, 0.4), wave(t, 0.4, 0.25)
        q = nudge(q, hips=(0.012 * a, 0.007 * wave(t, 1.6, 0.1, 2), 0), turn=(3 * a, 0, 1.5 * a), spine=(-3 * a, 1.5 * wave(t, 1.6, 0.1, 2), 0), look=(2 * a, 0, 7 * wave(t, 1.6, -0.1)))
        return arms(q, {**whirling, "swing": 24 + 3 * y, "turn": -8 + 6 * x, "bend": 104 + 5 * y, "along": (0.15 + 0.22 * x, 0.95, -0.05 + 0.16 * y)}, {**reached, "swing": 52 + 2 * wave(t, 1.6, 0.2), "bend": 58 + 4 * wave(t, 1.6, 0.1, 2)})
    f.loop("Ready", 1.6, ready, tune=twirling)

    stalk = dict(knees=0.03, hips=(0, -0.022, 0), turn=(0, 8, 0), spine=(0, 12, 0), look=(0, 3, 0), shoulders=(2, 2))
    crane = lambda long, size, phase: lambda t, q: nudge(q, look=(0, 0, size * wave(t, long, phase)), hips=(0, 0, 0))
    arms.march("Walk", 1.16667, ("Walk_Loop", 1.33333), stalk, right=lambda a, t: {**dangling, "swing": 5 + 14 * a, "bend": 40 + 8 * a}, left=lambda a, t: {**spare, "swing": 8 + 18 * a, "turn": 26, "bend": 52 + 10 * a},
               gait=gait(1.16667, 5, 9, 3, 0.004, bob=0.012, line=0.7, right=0, left=0, more=crane(1.16667, 7, 0.1)), frame="half")
    flee = change(stalk, knees=0.05, hips=(0, -0.012, 0), turn=(0, 2, 0), spine=(0, -4, 0), look=(0, 2, 0))
    arms.march("Run", 0.7, ("Jog_Fwd_Loop", 0.93333), flee, right=lambda a, t: dict(swing=2 + 22 * a, out=26, turn=2, bend=92 + 8 * a, along=(0.05, 0.95, 0.20)), left=lambda a, t: {**spare, "swing": -4 + 36 * a, "turn": 20, "bend": 82 + 10 * a},
               gait=gait(0.7, 6, 10, 3, 0.004, bob=0.008, phase=0.37, line=0.9, right=0, left=0, more=crane(0.7, 6, 0.1)), phase=0.37, frame="half")

    # The hook goes round over his head while he howls through the iron.
    crouch = arms(change(ready, hips=(0, -0.115, -0.030), turn=(-16, 22, 0), spine=(-6, 32, 0), look=(0, 20, 0)), dict(swing=18, out=26, turn=14, bend=82, along=(-0.05, 0.75, 0.66)), {**reached, "swing": 36, "turn": 34, "bend": 92})
    howl = arms(change(f.rest, hips=(0, -0.012, 0.005), turn=(-8, -4, 0), spine=(0, -13, 0), look=(0, -24, 0), shoulders=(10, 16), **planted((0.100, 0.100), (-0.105, -0.050), (18, -36), 0.3)),
                dict(swing=148, out=26, turn=-4, bend=44, along=(0.10, 0.92, -0.35)), dict(swing=30, out=46, turn=-14, bend=78, palm=0, flex=10, grip=1.0))

    def howling(t, q):
        a = bump(t, 0.45, 1.45, 0.12)
        q = flex(q, RightUpperArm=(0, 6 * a * wave(t, 0.33333), 6 * a * wave(t, 0.33333, 0.25)), RightLowerArm=(8 * a * wave(t, 0.33333, 0.1), 0, 8 * a * wave(t, 0.33333, 0.35)), LeftUpperArm=(5 * a * wave(t, 0.2), 0, 3 * a * wave(t, 0.2, 0.3)))
        return nudge(q, hips=(0.004 * a * wave(t, 0.33333), 0.004 * a * wave(t, 0.33333, 0.25), 0), spine=(3 * a * wave(t, 0.33333), 0, 3 * a * wave(t, 0.33333, 0.2)), look=(12 * a * wave(t, 0.26667), 3 * a * wave(t, 0.13333), 9 * a * wave(t, 0.26667, 0.2)))
    lx, lz, rx, rz = 0.090, 0.130, -0.090, -0.110
    f.flail("Taunt", [(0, ready), (0.28, crouch, "flow"), (0.55, howl, "snap"), (1.05, nudge(howl, look=(0, -4, 0)), "flow"), (1.42, howl, "hold"), (1.8, ready)], hips=0.03, spine=0.02, look=0.0, tune=howling,
            steps=[("right_foot", 0.26, 0.50, (rx, rz), (-0.105, -0.050), -58, -36, 0.04), ("left_foot", 1.40, 1.58, (0.100, 0.100), (lx, lz), 18, 6, 0.03), ("right_foot", 1.50, 1.72, (-0.105, -0.050), (rx, rz), -36, -58, 0.035)])

    start = arms(change(nudge(stand, hips=(0.0, 0.040, -0.020)), spine=(0, 4, 0), look=(30, -8, -22), shoulders=(18, 18), left_foot=dict(pitch=14, lift=0.012), right_foot=dict(pitch=14, lift=0.012)), dict(swing=16, out=28, turn=8, bend=74, along=(-0.05, 0.70, 0.71)), {**spare, "swing": 26, "out": 24, "bend": 88})
    peer = arms(change(nudge(stand, hips=(0.0, -0.015, 0.045)), turn=(-14, 20, 0), spine=(4, 34, 0), look=(0, -6, 26), shoulders=(6, 6)), {**dangling, "swing": 14, "bend": 54}, {**reached, "swing": 42, "bend": 62})
    f.flail("Alert", [(0, stand), (0.13, start, "snap"), (0.28, change(start, hips=(0.0, -0.035, -0.045), left_foot=dict(pitch=0, lift=0), right_foot=dict(pitch=0, lift=0)), "flow"), (0.52, peer, "flow"), (0.68, nudge(peer, look=(0, 0, -44)), "snap"), (1.0, ready)], hips=0.02, spine=0, look=0.03, steps=[("right_foot", 0.62, 0.80, (-0.085, -0.045), (rx, rz), -30, -58, 0.04), ("left_foot", 0.78, 0.95, (0.075, 0.075), (lx, lz), 18, 6, 0.04)])

    # The throw: the hook sings twice around over the hood, goes far back, and flies.
    whirl = arms(change(ready, hips=(-0.012, -0.030, -0.060), turn=(-46, 0, -3), spine=(-14, -6, -6), look=(2, -2, -6), shoulders=(6, 16), left_foot=dict(pitch=0), right_foot=dict(yaw=-70)), dict(swing=118, out=42, turn=-6, bend=66, along=(0.10, 0.85, -0.50)), dict(swing=78, out=22, turn=14, bend=30, palm=40, flex=4, grip=1.0))
    back = arms(change(whirl, hips=(-0.020, -0.055, -0.095), turn=(-62, -8, -6), spine=(-24, -14, -8), look=(4, 0, -10), left_foot=dict(lift=0.10, pitch=-10)), dict(swing=58, out=68, turn=-52, bend=84, along=(0.05, 0.55, -0.83)), dict(swing=88, out=18, turn=14, bend=22, palm=45, flex=4, grip=1.0))
    fling = arms(change(ready, hips=(0.0, -0.060, 0.055), turn=(4, 14, 0), spine=(12, 12, 3), look=(2, 4, 0), shoulders=(0, 10), left_foot=dict(at=(0.100, 0.260), yaw=0, pitch=0, lift=0), right_foot=dict(pitch=36, yaw=-36)), dict(swing=96, out=12, turn=14, bend=20, along=(0.05, 0.95, 0.25)), dict(swing=10, out=38, turn=18, bend=74, palm=20, flex=8, grip=1.0))
    after = arms(change(fling, hips=(0.008, -0.085, 0.095), turn=(24, 24, 4), spine=(24, 24, 6), look=(4, 10, 4), right_foot=dict(pitch=52, yaw=-20)), dict(swing=48, out=-6, turn=34, bend=26, along=(0.10, 0.20, 0.97)), dict(swing=-26, out=34, turn=10, bend=62, palm=15, flex=8, grip=1.0))
    tug = arms(change(ready, hips=(0.0, -0.085, 0.015), turn=(-20, 10, 0), spine=(-14, 10, 0), look=(0, 6, 0), left_foot=dict(at=(0.100, 0.260), yaw=0), right_foot=dict(pitch=10, yaw=-50)), dict(swing=-14, out=30, turn=14, bend=96, along=(0.05, 0.70, 0.70)), dict(swing=44, out=20, turn=24, bend=56, palm=20, flex=4, grip=1.0))

    def lasso(t, q):
        a = bump(t, 0.14, 0.72, 0.25)
        turn = 0.24
        return nudge(flex(q, RightUpperArm=(0, 8 * a * wave(t, turn), 8 * a * wave(t, turn, 0.25)), RightLowerArm=(9 * a * wave(t, turn, 0.1), 0, 9 * a * wave(t, turn, 0.35))), hips=(0.004 * a * wave(t, turn), 0, 0.004 * a * wave(t, turn, 0.25)), spine=(3 * a * wave(t, turn), 0, 2 * a * wave(t, turn, 0.2)))
    f.flail("Attack1", [(0, ready), (0.24, whirl, "flow"), (0.56, nudge(whirl, hips=(0, 0.008, -0.008)), "flow"), (0.76, back, "flow"), (0.95, fling, "snap"), (1.06, after, "flow"), (1.20, nudge(after, hips=(0, 0.004, -0.008)), "flow"), (1.36, tug, "flow"), (1.6, ready)], hips=0.05, spine=0.03, look=0.02, tune=lasso,
            steps=[("left_foot", 0.60, 0.92, (lx, lz), (0.100, 0.260), 6, 0, 0.0), ("left_foot", 1.36, 1.54, (0.100, 0.260), (lx, lz), 0, 6, 0.03)])

    # The stab is not what he is good at.
    cock = arms(change(ready, hips=(0.012, -0.075, -0.065), turn=(30, 6, 3), spine=(24, 6, 4), look=(0, 2, 8), shoulders=(12, 6), left_foot=dict(pitch=0), right_foot=dict(lift=0.05, pitch=6)), dict(swing=48, out=14, turn=14, bend=84, along=(-0.05, 0.85, 0.52)), dict(swing=-40, out=28, turn=12, bend=100, palm=30, flex=0, grip=1.0))
    poke = arms(change(ready, hips=(0.010, -0.080, 0.085), turn=(-34, 22, -4), spine=(-28, 24, -6), look=(2, 0, -16), shoulders=(6, 8), left_foot=dict(at=(0.095, 0.200), pitch=0, yaw=10), right_foot=dict(at=(-0.070, -0.110), pitch=52, yaw=-28)), dict(swing=-16, out=36, turn=0, bend=80, along=(-0.10, 0.80, 0.59)), dict(swing=80, out=34, turn=12, bend=12, palm=55, flex=0, grip=1.0))
    wobble = arms(change(poke, hips=(0.022, -0.070, 0.095), turn=(-28, 26, 6), spine=(-20, 28, 8), look=(6, 8, 14), right_foot=dict(at=(-0.110, -0.130), lift=0.110, pitch=34, yaw=-20)), dict(swing=36, out=66, turn=-22, bend=48, along=(-0.20, 0.85, 0.48)), dict(swing=58, out=46, turn=6, bend=34, palm=60, flex=6, grip=1.0))
    f.flail("Attack2", [(0, ready), (0.24, cock, "flow"), (0.40, nudge(cock, hips=(0.002, 0.004, -0.010)), "hold"), (0.60, poke, "snap"), (0.72, wobble, "flow"), (0.88, nudge(wobble, hips=(-0.026, -0.006, -0.020), spine=(0, -10, -12), look=(-4, -4, -22)), "flow"), (1.2, ready)], hips=0.03, spine=0.02, look=0.02,
            tune=lambda t, q: nudge(q, spine=(shake(t, 0.60, 3), 0, 0)), steps=[("left_foot", 0.38, 0.58, (lx, lz), (0.095, 0.200), 6, 10, 0.045), ("left_foot", 1.0, 1.16, (0.095, 0.200), (lx, lz), 10, 6, 0.03)])

    brawls.hits(f, ready, force=1.15, arms=dict(HitA=arms.at(dict(swing=34, out=50, turn=-10, bend=80, along=(-0.05, 0.85, 0.52)), dict(swing=62, out=24, turn=32, bend=94, palm=30, flex=0, grip=1.0)),
                                                HitB=arms.at(dict(swing=50, out=24, turn=16, bend=98, along=(0.10, 0.92, -0.15)), dict(swing=36, out=52, turn=-4, bend=66, palm=20, flex=0, grip=1.0))))
    dazed = arms(change(f.rest, hips=(0.0, -0.050, -0.030), turn=(-6, 8, 0), spine=(0, 18, 0), look=(0, 16, 0), shoulders=(-8, -8), **planted((0.095, 0.055), (-0.095, -0.035), (24, -28), 0.15)),
                 dict(swing=8, out=13, turn=14, bend=16, along=(-0.05, 0.05, 1.0)), dict(swing=10, out=14, turn=22, bend=18, palm=35, flex=12, grip=1.0))
    brawls.reels(f, dazed, size=1.15)

    flat = lambda x, z, way, edge, pole: {**weapon((x, 0.022, z), way, edge, pole=pole), "right_roll": None}
    closed = lambda at, knuckles, thumb, pole: dict(at=at, fingers=knuckles, thumb=thumb, pole=pole, grip=1.0, on="world")
    brawls.fall_back(f, ready, flung=arms.at(dict(swing=64, out=42, turn=-6, bend=56, along=(-0.10, 0.90, 0.42)), dict(swing=76, out=32, turn=6, bend=44, palm=30, flex=-6, grip=1.0), "chest"),
                     falling=arms.at(dict(swing=82, out=54, turn=-10, bend=40, along=(-0.20, 0.85, 0.48)), dict(swing=96, out=44, turn=0, bend=30, palm=30, flex=-6, grip=1.0), "chest"),
                     lying=dict(slant=20, shaft=flat(-0.420, -0.820, (0.5, 0.05, 0.85), (-0.85, 0, 0.5), (-0.4, 0.15, 0.9)), left=closed((0.400, 0.030, -0.480), (0.85, 0.02, 0.5), (0.5, 0.1, -0.85), (0.3, 0.1, -0.9))))
    brawls.spin_down(f, ready, wheeling=arms.at(dict(swing=30, out=62, turn=4, bend=38, along=(-0.20, 0.80, 0.56)), dict(swing=16, out=60, turn=2, bend=42, palm=30, flex=0, grip=1.0)),
                     falling=arms.at(dict(swing=74, out=28, turn=14, bend=46, along=(-0.05, 0.85, 0.52)), dict(swing=78, out=24, turn=14, bend=42, palm=60, flex=-10, grip=1.0)),
                     lying=dict(slant=20, shaft=flat(0.330, -0.900, (-0.85, 0.05, -0.5), (0.5, 0, -0.85), (0.9, 0.3, 0.5)), left=closed((-0.300, 0.028, -0.880), (-0.25, -0.02, -0.97), (0.95, 0, -0.25), (-0.9, 0.3, 0.5))))
    limp = lambda s: arms.at(dict(swing=6 + s, out=16, turn=12, bend=26, along=(-0.05, 0.25, 0.97)), dict(swing=6 + s, out=16, turn=20, bend=22, palm=35, flex=12, grip=1.0))
    brawls.kneel_down(f, ready, length=2.0, side=-1, look=(58, 82, 0), slack=limp(3), swaying=limp(-5),
                      lying=dict(slant=20, shaft=flat(-0.260, 0.010, (0.85, 0.05, 0.4), (-0.4, 0, 0.85), (-0.9, 0.3, 0.3)), left=closed((0.300, 0.028, 0.440), (0.55, -0.02, 0.83), (-0.83, 0, 0.5), (0.8, 0.3, -0.6))))
    # Over the wall and out of the air. The chain hangs from the fist whatever he does.
    raised = dict(swing=140, out=40, turn=0, bend=54, along=(-0.05, 0.85, -0.50))
    crouch = raids.climbs(f, arms, ready, dict(swing=40, out=44, turn=10, bend=84, along=(0.05, 0.90, 0.40)), True, 0.8)
    raids.leaps(f, arms, ready, crouch, (dict(swing=126, out=34, turn=4, bend=54, along=(0.0, 0.88, -0.45)), dict(swing=70, out=54, turn=4, bend=40, palm=40, flex=0, grip=1.0), dict(swing=24, out=40, turn=4, bend=78, along=(0.05, 0.85, 0.50)), dict(swing=48, out=26, turn=16, bend=50, palm=40, flex=0, grip=1.0)))
    raids.falls(f, arms, ready, raised, dict(swing=-34, out=80, turn=-16, bend=46, along=(-0.45, 0.70, -0.52)), 1.0, 1.1)
    p.clips = f.clips
