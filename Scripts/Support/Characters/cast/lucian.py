"""Lucian, duelist of the court: tall and lanky, silver hair swept back, a long royal blue coat embroidered in gold and lined in crimson, a silk shirt open down the chest and a rapier in a gilded cage."""
import math

import numpy as np

import finery
import garments as g
import hair as hairs
import surface
from act import rotation
from cast import soldier
from decals import Decal
from surface import Noise, catmull, lerp, smoothstep, sweep, unit

blue, crimson, frost, gold, violet = "#172e80", "#8c1624", "#92bcd8", "#d6a034", "#33244e"
aslant = 42


def make(source, aim):
    p = soldier.body(source, aim, "lucian",
                     dict(muscle=0.58, weight=0.30, height=0.78, proportions=0.95, age=0.3, details={
                         "torso/torso-vshape": 0.45, "torso/measure-shoulder-dist": 0.15, "torso/measure-waist-circ": -0.35, "legs/upperlegs-height": 0.45, "legs/lowerlegs-height": 0.35, "neck/neck-scale-vert": 0.35, "neck/neck-scale-horiz": -0.15,
                         "chin/chin-jaw-drop": 0.25, "chin/chin-width": -0.15, "chin/chin-prominent": 0.25, "chin/chin-height": 0.25, "head/head-square": 0.15, "head/head-scale-horiz": -0.25, "head/head-oval": 0.2, "nose/nose-scale-horiz": -0.3, "nose/nose-hump": 0.2, "nose/nose-point": 0.4, "nose/nose-volume": -0.2, "nose/nose-scale-vert": 0.15,
                         "cheek/cheek-bones": 0.8, "cheek/cheek-volume": -0.5, "eyes/eye-scale": 0.15, "eyes/eye-corner2": 0.35, "eyebrows/eyebrows-angle": 0.35, "eyebrows/eyebrows-trans": -0.1, "mouth/mouth-scale-horiz": 0.2, "mouth/mouth-lowerlip-volume": 0.1}),
                     dict(skin="#d0936a", stubble=0.0, liner=0.7, liner_color="#2a1a18", lips="#a8604e", lips_amount=0.6, blush=0.18, nose=0.14, cavity=0.55, muscle=0.5, muscle_parts=("chest", "collar", "belly"), brow=None, socket=0.26,
                          layers=[brows]),
                     eyes="#8d9c98", head=1.02, hands=1.08, heel=0.034, sole=0.014, tall=1.92, mood={"mouth-corner-puller": 0.55, "eyebrows-left-up": 1.25, "eyebrows-right-down": 0.55, "mouth-compression": 0.15, "eye-left-slit": 0.10, "eye-right-slit": 0.25})
    p.own_expressions = {"Wink": {"eye-right-closure": 1.12, "mouth-corner-puller": 0.6}, "Haughty": {"eye-left-slit": 0.35, "eye-right-slit": 0.4, "eyebrows-left-up": 0.8, "mouth-corner-puller": 0.3}}
    p.eye_bones()
    p.weapon_bones()
    # A rapier lies aslant in the hand, so that arm and blade can make one line.
    i = p.sk.names.index("WeaponR")
    p.sk.rest[i] = p.sk.rest[i] @ rotation(0, aslant, 0)
    p.loose_below = p.y("chin")
    trousers = soldier.trousers(p, violet, bag=0.007, top="hip+0.115", end=0.42, cloth="gloss", wrinkle=0.0075, rough=0.42, contrast=0.8, folds=0.5)
    shirt(p)
    waist(p, trousers)
    coat(p)
    boots(p)
    hair(p)
    rapier(p)
    return p


def brows(painter):
    """One brow is drawn higher than the other."""
    for side, line in ((1, ((-0.66, 0.50), (-0.2, 0.80), (0.34, 1.10), (1.0, 0.80))), (-1, ((-0.70, 0.40), (-0.2, 0.60), (0.36, 0.82), (1.0, 0.62)))):
        front = painter.front
        painter.front = front * (painter.x * side > 0)
        finery.brow("#2a2220", 0.135, line, 0.95)(painter)
        painter.front = front


def scrolls(d, stops, size, line, metal=gold):
    """Tendrils along a line of places, curling to one side and the other in turn."""
    for i, (x, y, angle) in enumerate(stops):
        way = 1 if i % 2 else -1
        d.scroll((x, y), size, metal, turn=way, angle=math.radians(angle), width=line)


def shirt(p):
    """Frost blue silk, open down the chest, with a wide collar that stands away from the neck."""
    v = p.v
    fold = g.creases(p, 1.0, 5)
    low, end = p.y("hip+0.10"), p.y("under-0.055")
    front = v[:, 2] > p.spine(p.y("bust"))[2]
    body = p.torso([(0, "neck-0.05"), (30, "neck-0.018"), (60, "neck-0.004"), (56, "shoulder"), (46, "bust"), (50, "under"), (60, low), (0, low)])
    gap = np.interp(v[:, 1], [end, p.y("under"), p.y("bust"), p.y("shoulder"), p.y("neck")], [-0.004, 0.024, 0.048, 0.066, 0.072])
    field = np.maximum(body, np.where(front, gap - np.abs(v[:, 0]), -0.05))
    fit = np.stack([v[:, 0] * 2 + 0.5, (v[:, 1] - low) / 0.6], 1)

    def offset(q, n):
        y = q[:, 1]
        deep = np.interp(y, [low, low + 0.05, p.y("under"), p.y("neck")], [0.5, 1.5, 1.0, 0.3])
        return 0.007 + 0.008 * np.interp(y, [low, low + 0.04, p.y("under"), p.y("shoulder")], [0.1, 1.0, 0.8, 0.1]) + fold(q, (1.2, 0.9, 1.0), 10) * 0.009 * deep * smoothstep(0.0, 0.03, np.abs(q[:, 0]) - np.interp(y, [end, p.y("under"), p.y("bust"), p.y("neck")], [-0.03, 0.022, 0.046, 0.07]))

    s = p.shell(field, offset=offset, smooth=3, least=0.004, fit=fit, material="silk", color=frost, contrast=0.9, folds=0.7, bump=0.4, light=0.2)
    finery.piping(p, s, width=0.010, thick=0.012, rounds=14, material="silk", color="#a8cce4")
    finery.only_front(p, p.pieces[-1:], 42)
    for y in np.linspace(end - 0.02, low + 0.05, 4):
        p.place(g.stud(0.0052, material="bone", color="#dfe8f0"), finery.ahead(p, 0.004, y, 0.014), out=(0, 0, 1), snap=False)
    # The collar stands up around the neck, runs down along the opening and has a long point on each side.
    look = dict(material="silk", color="#a4c8e2", contrast=0.6, bump=0.25, light=0.3)
    base_y = p.y("neck+0.004")
    neck = p.limb_body("", "head")
    middle = p.spine(base_y) + np.array([0, 0, 0.004])
    stops = [0, 0.35, 0.56, 0.74, 0.88, 1.0]
    for s in (1, -1):
        rows, columns = 9, 34
        grid = np.zeros((rows, columns, 3))
        corner = finery.ahead(p, 0.068, "neck-0.026", 0.020)
        end_ = finery.ahead(p, 0.060, "neck-0.115", 0.026)
        for c, t in enumerate(np.linspace(0, 1, columns)):
            a = math.radians(np.interp(t, [0, 0.62], [182, 44]))
            d = np.array([math.sin(a), 0, math.cos(a)])
            r = min(neck.outer(middle, d, 0.3) or 0.06, 0.082)
            around = middle + d * (r + 0.008) - np.array([0, 0.010 + 0.016 * smoothstep(0.3, 0.62, t), 0])
            foot = lerp(around, lerp(corner, end_, smoothstep(0.62, 1.0, t)), smoothstep(0.50, 0.70, t))
            out, up, fore = (np.interp(t, stops, x) for x in ([0.010, 0.014, 0.034, 0.066, 0.046, 0.004], [0.055, 0.060, 0.068, 0.046, 0.006, -0.004], [0, 0, 0.008, 0.024, 0.018, 0.004]))
            sharp = max(0.0, 1 - abs(t - 0.74) / 0.17) ** 1.5
            out, up = out + 0.084 * sharp, up + 0.022 * sharp
            side = unit(lerp(d, np.array([1.0, 0, 0]), smoothstep(0.45, 0.7, t)))
            tip = foot + side * out + np.array([0, up, fore])
            line = np.stack([lerp(foot, tip, v) + np.array([0, 0.010, 0.012]) * math.sin(v * math.pi) for v in np.linspace(0, 1, rows)])
            grid[:, c] = line * (s, 1, 1)
        flat = grid.reshape(-1, 3)
        w = lerp(p.body.nearest(flat)[2], p.only("UpperChest")[: p.body.w.shape[1]], 0.7)
        finery.sheet(p, grid, w, (0.15 * s, 0.1, 1.0), thick=0.0035, front=look, rim=dict(material="silk", color="#c8e0f0"), rim_size=0.0028)


def waist(p, trousers):
    """The crimson sash, over it the wide golden belt, and a chain."""
    first = len(p.pieces)
    under = finery.Over(p.limb_body("", "torso_legs"), trousers)
    cloth = dict(material="silk", color=crimson, contrast=0.9, bump=0.5)
    line = lambda a: p.y("hip+0.058") - 0.030 * math.sin(math.radians(a) + 0.2)
    path, out, w, angles = finery.sash(p, line, wide=0.080, lift=0.003, thick=0.011, pleats=3, twist=2.5, rows=14, count=90, seed=2, body=under, folds=0.6, **cloth)
    finery.only_front(p, p.pieces[first:], 60)
    first = len(p.pieces)
    hips = p.only("Hips")
    k = int(np.argmin(np.abs(angles - 50)))
    knot, away = path[k] + out[k] * 0.012, out[k]
    side = unit(np.cross((0, 1, 0), away))
    ball = catmull(np.array([knot + side * -0.030 + np.array([0, 0.012, 0]), knot + side * -0.010 + away * 0.018 + np.array([0, 0.006, 0]), knot + side * 0.012 + away * 0.018 - np.array([0, 0.004, 0]), knot + side * 0.032 - np.array([0, 0.014, 0])]), 10)
    p.add(sweep(ball, surface.circle(10, 1.0, 0.8), away, scale=0.024 * (0.12 + 0.98 * np.sin(np.linspace(0.06, 3.08, 10)) ** 0.7), weights=np.tile(hips, (10, 1)), folds=0.6, **cloth))
    for name, drift, long, wide, seed in (("SashA", 0.10, 0.56, 0.11, 3), ("SashB", -0.02, 0.40, 0.085, 7)):
        spots = []
        for t in np.linspace(0, 1, 6):
            q = knot + side * (drift * t) - np.array([0, 0.012 + long * t, 0]) + away * 0.008
            hit = under.outer(q - away * 0.18, away, 0.5)
            spots.append(q if hit is None else q + away * max(hit - 0.18 + 0.02 + 0.02 * smoothstep(0, 0.4, t), 0))
        g.flap(p, spots, wide, bone="Hips", name=name, chain_joints=4, tail=0.7, columns=9, folds=0.013, torn=0.04, up=away, seed=seed, **cloth)
    # The belt.
    d = finery.filigree("lucian_belt", "#2c1a12", gold, 2048, 256, size=0.27, step=0.8, line=0.055, border=0.05, seed=4)
    over = finery.Over(p.limb_body("", "torso"), trousers)
    b = g.belt(p, p.y("hip+0.128"), width=0.078, thick=0.010, lift=0.016, count=96, body=over, material="leather", wear=0.6)
    from cast.selvira import belt_fit
    belt_fit(b, d.save(), 3)
    for edge in (-1, 1):
        p.add(sweep(b.path + np.array([0, 0.039 * edge, 0]), surface.circle(6, 0.0052), b.out, closed=True, weights=b.path_w, material="gold", color=gold))
    finery.only_front(p, p.pieces[-3:], 47)
    turn = np.degrees(np.arctan2(b.path[:, 0], b.path[:, 2]))
    at = lambda a: int(np.argmin(np.abs(turn - a)))
    k = at(4)
    big = [g.disc(0.056, 0.016, ((1.0, 0.35), (0.92, 0.75), (0.80, 0.70), (0.74, 0.35), (0.50, 0.40), (0.42, 0.85), (0.22, 1.0), (0.0, 1.05)), 32, material="gold", color=gold)]
    for i in range(12):
        a = i / 12 * 2 * math.pi
        big.append(surface.ball(0.0072, 5, 8, material="gold", color="#e0ac40").moved(offset=(0.0345 * math.cos(a), 0.0345 * math.sin(a), 0.0065)))
        big.append(surface.ball(0.0058, 4, 7, material="gold", color=gold).moved(offset=(0.057 * math.cos(a + 0.26), 0.057 * math.sin(a + 0.26), 0.004)))
    for piece in big:
        p.place(piece, b.path[k], out=b.out[k], snap=False, w=hips, lift=0.004)
    # A chain hangs from it at his right.
    a, c = b.path[at(-16)] + b.out[at(-16)] * 0.014 - (0, 0.040, 0), b.path[at(-50)] + b.out[at(-50)] * 0.012 - (0, 0.040, 0)
    for drop in (0.075, 0.125):
        q = catmull(np.array([a, lerp(a, c, 0.25) - (0, drop * 0.75, -0.012), lerp(a, c, 0.5) - (0, drop, -0.016), lerp(a, c, 0.75) - (0, drop * 0.75, -0.010), c]), 24)
        for i, x in enumerate(q):
            d = unit((x - p.spine(x[1])) * (1, 0, 1))
            r = under.outer(p.spine(x[1]), d, 0.4) or 0.0
            q[i] = x + d * max(r + 0.024 - np.linalg.norm((x - p.spine(x[1])) * (1, 0, 1)), 0)
        finery.chain(p, q, np.tile(hips, (24, 1)), link=0.0078, wire=0.0017, color=gold)
    p.place(finery.coin(0.022, 0.005), q[12] - (0, 0.024, 0), out=unit(q[12] * (1, 0, 1)), snap=False, w=hips)
    p.place(g.stud(0.011, material="gold", color=gold), a + (0, 0.004, 0), out=b.out[at(-16)], snap=False, w=hips)
    p.place(g.stud(0.011, material="gold", color=gold), c + (0, 0.004, 0), out=b.out[at(-50)], snap=False, w=hips)


def cloth(name=None, **more):
    look = dict(material="cloth", color=blue, contrast=0.7, folds=0.5, bump=0.4, wear=0.15, dirt=0.3)
    if name:
        look.pop("color")
        look["decal"] = name
    return {**look, **more}


def half(p, y):
    """How far the edges of the coat stand from the middle."""
    return np.interp(y, [p.y("hip+0.10"), p.y("waist"), p.y("bust"), p.y("shoulder"), p.y("neck")], [0.112, 0.108, 0.100, 0.082, 0.070])


def coat(p):
    line = p.y("hip+0.118")

    def opening(q):
        v = q.v
        front = v[:, 2] > q.spine(q.y("bust"))[2]
        return np.where(front & (np.abs(v[:, 0]) < 0.16) & (v[:, 1] < q.y("neck+0.03")), half(q, v[:, 1]) - np.abs(v[:, 0]), -1.0)

    top = soldier.shirt(p, blue, bag=0.012, neck=[(0, "neck-0.05"), (30, "neck-0.018"), (80, "neck+0.004"), (180, "neck+0.012")], sleeve=0.80, tuck="hip+0.110", wrinkle=0.011, slit=False, hem=opening, cloth="cloth", contrast=0.7, folds=0.5, bump=0.4, wear=0.15, dirt=0.3)
    # It lies over the shirt, and stands away from the belt.
    for side in ("Left", "Right"):
        a, b = p.joint[side + "LowerArm"], p.joint[side + "Hand"]
        far = (top.v - a) @ (b - a) / ((b - a) @ (b - a))
        inside = np.abs(top.v[:, 0]) > np.abs(a[0]) * 0.9
        top.f = top.f[~((far > 0.86) & inside)[np.where(top.f < 0, top.f[:, :1], top.f)].any(1)]
    n = top.normals()
    slim = np.interp(top.v[:, 1], [line, p.y("waist"), p.y("bust")], [0.036, 0.030, 0.007])
    top.v = top.v + n * slim[:, None]
    outside = surface.Body(top.v, top.f, p.pad(top.w))
    for loop in top.loops:
        loop["p"] = loop["p"] + loop["n"] * np.interp(loop["p"][:, 1], [line, p.y("waist"), p.y("bust")], [0.036, 0.030, 0.007])[:, None]
    lapels(p, outside)
    collar(p)
    shoulders(p, outside)
    sleeves(p)
    skirt(p, outside, line)


def lapels(p, outside):
    """Broad embroidered bands along both edges."""
    d = Decal("lucian_lapel", "#152a74", 512, 1536)
    scrolls(d, [(0.5 + 0.10 * (1 if i % 2 else -1), 0.05 + i * 0.093, 90 + (30 if i % 2 else -30)) for i in range(10)], 0.20, 0.028)
    d.line([(0.5 + 0.16 * math.sin(y * 34), y) for y in np.linspace(0, 1, 80)], gold, 0.022, metal=True)
    name = d.save()
    rows, columns = 24, 9
    ys = np.linspace(p.y("neck-0.090"), p.y("hip+0.112"), rows)
    wide = np.interp(ys[::-1], [p.y("hip+0.11"), p.y("waist+0.05"), p.y("bust-0.02"), p.y("pit+0.01"), p.y("pit+0.03"), p.y("neck")], [0.030, 0.040, 0.066, 0.092, 0.074, 0.055])[::-1]
    for s in (1, -1):
        grid = np.zeros((rows, columns, 3))
        w = np.zeros((rows, columns, outside.w.shape[1]))
        for i, y in enumerate(ys):
            start = half(p, y) - 0.007
            c = p.spine(y)
            for k, t in enumerate(np.linspace(0, 1, columns)):
                x = start + wide[i] * t
                q = np.array([x * s, y, c[2] + 0.3])
                hit = outside.outer(np.array([x * s, y, c[2] - 0.02]), (0, 0, 1), 0.5)
                body = p.body.outer(np.array([x * s, y, c[2] - 0.02]), (0, 0, 1), 0.5) or 0.08
                q[2] = c[2] - 0.02 + max(hit or 0, body + 0.022) + 0.009 + 0.004 * math.sin(t * math.pi)
                grid[i, k] = q
        least = grid[:, :, 2].copy()
        for _ in range(6):
            grid[1:-1, :, 2] = (grid[:-2, :, 2] + grid[2:, :, 2] + 2 * grid[1:-1, :, 2]) / 4
            grid[:, 1:-1, 2] = (grid[:, :-2, 2] + grid[:, 2:, 2] + 2 * grid[:, 1:-1, 2]) / 4
            grid[:, :, 2] = np.maximum(grid[:, :, 2], least)
        w = p.body.nearest(grid.reshape(-1, 3))[2]
        fit = np.stack([np.tile(np.linspace(0, 1, columns), rows), np.repeat(np.linspace(1, 0, rows), columns)], 1)
        finery.sheet(p, grid, w, (0, 0, 1), thick=0.005, front=cloth(name, folds=0.1), back=cloth(color=crimson), rim=dict(material="gold", color=gold), rim_size=0.0045, fit=fit)
        # Gold frogs below the lapel.
        for y in (p.y("hip+0.215"), p.y("hip+0.165")):
            i = int(np.argmin(np.abs(ys - y)))
            q = grid[i, -1] + np.array([-0.004 * s, 0, 0.005])
            for r, shift in ((0.0095, 0.0), (0.0065, 0.017), (0.0065, -0.017)):
                p.place(g.stud(r, material="gold", color=gold), q + np.array([0, shift, 0]), out=(0.35 * s, 0, 1), snap=False, w=w.reshape(rows, columns, -1)[i, -1])


def collar(p):
    """The tall collar of the coat, open in front, its corners bent outward."""
    base = p.y("neck+0.0")
    neck = p.limb_body("", "head")
    middle = p.spine(base) + np.array([0, 0, 0.002])
    rows, columns = 8, 48
    grid = np.zeros((rows, columns, 3))
    for c, a in enumerate(np.radians(np.linspace(72, 288, columns))):
        d = np.array([math.sin(a), 0, math.cos(a)])
        r = min(neck.outer(middle, d, 0.3) or 0.06, 0.084)
        fore = smoothstep(0.0, 0.72, math.cos(a))
        foot = middle + d * (r + 0.026 + 0.022 * fore) - np.array([0, 0.026 + 0.040 * fore, 0])
        high = foot + np.array([0, 0.098 + 0.020 * fore, 0]) + d * (0.034 + 0.040 * fore)
        bend = lerp(foot, high, 0.5) + d * -0.006
        grid[:, c] = catmull(np.stack([foot, bend, high]), rows)
    flat = grid.reshape(-1, 3)
    w = lerp(p.body.nearest(flat)[2], p.only("UpperChest")[: p.body.w.shape[1]], 0.75)
    d = Decal("lucian_collar", blue, 2048, 256)
    scrolls(d, [(0.03 + i * 0.049, 0.5 + 0.12 * (1 if i % 2 else -1), 90 if i % 2 else -90) for i in range(20)], 0.24, 0.05)
    finery.sheet(p, grid, w, ("from", middle), thick=0.005, front=cloth(d.save(), folds=0.0), back=cloth(color="#16286a"), rim=dict(material="gold", color=gold), rim_size=0.0046)


def shoulders(p, outside):
    """Stiff wings over the seams of the sleeves."""
    for side, s in g.sides:
        joint = p.joint[side + "UpperArm"]
        rows, columns = 6, 25
        grid = np.zeros((rows, columns, 3))
        for c, a in enumerate(np.radians(np.linspace(-82, 82, columns))):
            d = np.array([0, math.cos(a), math.sin(a)])
            o = joint + np.array([0.012 * s, 0, 0])
            r = outside.outer(o, d, 0.3) or 0.07
            foot = o + d * (r - 0.002)
            point = math.cos(a) ** 1.5
            tip = foot + np.array([(0.030 + 0.042 * point) * s, 0, 0]) + d * (0.014 + 0.026 * point)
            grid[:, c] = catmull(np.stack([foot, lerp(foot, tip, 0.5) + d * 0.004, tip]), rows)
        w = np.tile(p.only(side + "UpperArm") * 0.55 + p.only(side + "Shoulder") * 0.45, (rows * columns, 1))
        finery.sheet(p, grid, w, (0.0, 1, 0), thick=0.005, front=cloth(folds=0.0), back=cloth(color=crimson), rim=dict(material="gold", color=gold), rim_size=0.004)


def sleeves(p):
    """Wide cuffs turned up over the sleeves, and frills over the hands."""
    d = finery.filigree("lucian_cuff", blue, gold, 1024, 384, size=0.34, step=0.55, line=0.035, border=0.05, seed=3)
    name = d.save()
    for side, s in g.sides:
        limb = p.limb_body(side, "arm")
        a, b = p.joint[side + "LowerArm"], p.joint[side + "Hand"]
        axis = unit(b - a)
        rows, columns = 6, 32
        path, front, across, angle, r = p.rings(limb, np.array([lerp(a, b, t) for t in (0.80, 0.82, 0.84)]), (0, 0, 1), columns, 0.026)
        out = front[1] * np.cos(angle)[:, None] + across[1] * np.sin(angle)[:, None]
        ring = np.convolve(np.concatenate([r[1][-4:], r[1], r[1][:4]]), np.ones(9) / 9, "valid")
        # It reaches highest at the outside of the arm, in a point.
        long = 0.105 + 0.045 * np.maximum(np.cos(angle - math.radians(-100 * s)), 0) ** 3
        grid = np.array([path[1] + out * (ring + 0.004 + 0.036 * math.sin(v * math.pi * 0.55))[:, None] - axis * (long * v)[:, None] for v in np.linspace(0, 1, rows)])
        w = np.tile(p.only(side + "LowerArm"), (rows * (columns + 1), 1))
        close = lambda x: np.concatenate([x, x[:, :1]], 1)
        fit = np.stack([np.tile(np.linspace(0, 1, columns + 1), rows), np.repeat(np.linspace(0, 1, rows), columns + 1)], 1)
        finery.sheet(p, close(grid), w, ("from", lerp(a, b, 0.75)), thick=0.005, front=cloth(name, folds=0.1), back=cloth(color=crimson), rim=dict(material="gold", color=gold), rim_size=0.0042, fit=fit)
        # The end of the sleeve below the cuff.
        g.cuff_ring(p, side, "LowerArm", 0.835, width=0.018, thick=0.010, lift=0.020, material="gold", color=gold)
        white = dict(material="linen", color="#dfe6f0", contrast=0.6, bump=0.2, wear=0.0, dirt=0.4)
        finery.ruffle(p, side, "LowerArm", 0.80, 1.08, flare=0.040, rows=6, columns=56, waves=8, depth=0.014, offset=0.011, seed=1 + s, **white)
        finery.ruffle(p, side, "LowerArm", 0.80, 1.00, flare=0.052, rows=6, columns=60, waves=9, depth=0.015, offset=0.016, seed=4 + s, **white)


def skirt(p, outside, line):
    """The long skirts of the coat: blue and gold without, crimson within."""
    d = Decal("lucian_coat", blue, 2048, 1024)
    scrolls(d, [(0.040, 0.16 + i * 0.080, 90 + (35 if i % 2 else -35)) for i in range(10)], 0.060, 0.0095)
    scrolls(d, [(0.960, 0.16 + i * 0.080, 90 + (-35 if i % 2 else 35)) for i in range(10)], 0.060, 0.0095)
    scrolls(d, [(0.10 + i * 0.0335, 0.085, (35 if i % 2 else 145)) for i in range(25)], 0.062, 0.0095)
    for x, turn in ((0.055, 60), (0.945, 120)):
        d.scroll((x, 0.10), 0.13, gold, turn=1 if x < 0.5 else -1, angle=math.radians(turn), width=0.014)
        d.scroll((x + (0.03 if x < 0.5 else -0.03), 0.20), 0.10, gold, turn=-1 if x < 0.5 else 1, angle=math.radians(turn), width=0.012)
    for x in (0.018, 0.075, 0.925, 0.982):
        d.line([(x, 0.03), (x, 1.0)], gold, 0.007, metal=True)
    d.line([(0.0, 0.028), (1.0, 0.028)], gold, 0.010, metal=True)
    name = d.save()
    under = finery.Over(p.limb_body("", "torso"), surface.Piece(outside.v, outside.f, outside.w))
    ring = finery.round_body(p, line + 0.014, 120, 0.002, under)
    open_ = math.degrees(math.atan2(0.112, 0.105))

    def length(u):
        edge = np.abs(2 * u - 1)
        return (0.79 + 0.085 * smoothstep(0.70, 1.0, edge)) * p.grown

    finery.long_skirt(p, "Coat", ring, (open_, 360 - open_), length, flare=lambda u: 0.17 + 0.05 * np.cos((2 * u - 1) * math.pi), folds=5.5, fold_depth=0.030, chains=12, joints=5, rows=19, columns=84, aside=44, yoke=0.22,
                      front=cloth(name, folds=0.2, contrast=0.6), back=dict(material="silk", color=crimson, contrast=0.7, bump=0.3), rim=dict(material="gold", color=gold), rim_size=0.0048, seed=1)
    # A gold cord covers the seam.
    path, out, w, at = ring
    keep = np.abs(at) > open_ + 1
    order = np.argsort(at[keep] % 360)
    q, o, b = path[keep][order] - np.array([0, 0.010, 0]) + out[keep][order] * 0.005, out[keep][order], w[keep][order]
    p.add(sweep(q, surface.circle(6, 0.0055), o, weights=b, material="gold", color=gold))
    for a in (165, 195):
        k = int(np.argmin(np.abs(at % 360 - a)))
        p.place(g.stud(0.013, material="gold", color=gold), path[k] - np.array([0, 0.010, 0]), out=out[k], snap=False, w=w[k], lift=0.008)


def boots(p):
    """Tall boots with cuffs as wide as buckets."""
    look = dict(color="#1d1210", material="gloss", rough=0.3, wear=0.6, bump=0.3, folds=0.9)
    shafts = g.boots(p, top=0.90, offset=0.012, rows=40, columns=28, wrinkle=0.015, sole=0.014, heel=0.034, heel_size=0.034, heel_tip=0.9, bulk=0.003, toe=1.3, point=0.2, sole_color="#140e0c", **look)
    for side, shaft in zip(("Left", "Right"), shafts):
        ball = p.joint[side + "Toes"]
        finery.calm(shaft, np.exp(-((shaft.v[:, 2] - ball[2] + 0.004) / 0.048) ** 2) * (shaft.v[:, 1] > ball[1] - 0.004) * (shaft.v[:, 1] < p.joint[side + "Foot"][1] + 0.02), 26)
        # The toes are cut off square.
        ahead = unit((ball - p.joint[side + "Foot"]) * (1, 0, 1))
        far = shaft.v @ ahead
        shaft.v = shaft.v - ahead * (np.maximum(far - far.max() + 0.014, 0) * 0.8)[:, None]
    for side, sign in g.sides:
        g.fold_over(p, side, "LowerLeg", 0.055, 0.150, flare=0.050, offset=0.020, columns=40, wave=0.005, dip=0.035, rows=9, thick=0.008, **{**look, "color": "#261712"})


def hair(p):
    """Silver hair swept back from the brow in waves, long enough to curl over the collar."""
    h = hairs.Hair(p, "#a6abb9", tip="#c6cbd8", root="#6c7180", seed=7, vary=0.08, line=((0, 20, 38, 55, 70, 80, 92, 105, 130, 180), (41, 43, 38, 24, 3, -12, 4, -14, -34, -40)))
    h.cap(shade=0.7)
    r = h.random
    scale = h.scale

    def comb(q, n):
        a, e = h.angles(q)
        side = np.sign(q[:, 0] + 0.012 * scale)
        front, behind = smoothstep(75, 25, a), smoothstep(100, 150, a)
        d = np.stack([side * (0.55 * front + 0.12) * (1 - behind), 0.10 * front - 0.42 * (1 - front) - 0.5 * behind, -1.0 * (1 - 0.75 * behind)], 1)
        return unit(d - n * (d * n).sum(1, keepdims=True))

    # Each tuft is a few locks that start apart and end together.
    for count, low, long, high, wide, lift, shade, each, apart in ((92, None, 0.145, 0.010, 0.040, 0.35, 0.80, 2, 0.014), (84, 3, 0.195, 0.022, 0.028, 0.7, 0.97, 3, 0.015), (30, 26, 0.215, 0.036, 0.022, 1.0, 1.05, 3, 0.014)):
        roots = h.roots(count, low=low, jitter=0.5, margin=1.5)
        az, el = h.angles(roots)
        start = lambda q, n: comb(q, n) + n * lift * (1 + 0.8 * smoothstep(60, 20, h.angles(q)[0]))[:, None] + r.normal(size=q.shape) * 0.14
        size = long * scale * r.uniform(0.85, 1.15, len(roots)) * np.where(el < -8, 0.65, 1.0)
        clear = (high * (0.5 + 0.7 * smoothstep(-10, 60, el)) * r.uniform(0.8, 1.2, len(roots)) + 0.003) * scale
        done = []
        for q, a in zip(h.grow(roots, size, start, comb, gravity=0.26, clearance=clear, stiff=0.8, step=0.008, face=True, spread=0.35), az):
            s = np.linspace(0, 1, len(q))
            spots, normals, _ = p.body.nearest(q)
            away = ((q - spots) * normals).sum(1)
            q = q - normals * (np.maximum(away - (high + 0.012) * scale, 0) * smoothstep(0.15, 0.6, s))[:, None]
            q[1:-1] = (q[:-2] + q[2:] + 2 * q[1:-1]) / 4
            out = unit((q - h.center) * (1, 0.1, 1))
            along = unit(np.gradient(q, axis=0))
            across = unit(np.cross(along, out))
            low_end = smoothstep(h.eye[1] + 0.02 * scale, h.eye[1] - 0.06 * scale, q[-1, 1])
            # Neighbours wave together, and the ends flick up and away.
            phase = 2.2 * math.sin(math.radians(a) * 1.5) + r.normal() * 0.7
            wave = np.sin(s * 2 * math.pi * 1.35 + phase) * 0.011 * smoothstep(0.1, 0.6, s)
            lifted = np.sin(s * 2 * math.pi * 1.2 + phase + 1.2) * 0.005 * smoothstep(0.1, 0.6, s)
            flick = smoothstep(0.6, 1.0, s) ** 1.5
            q = q + across * wave[:, None] + out * (lifted + 0.004 * s + flick * low_end * r.uniform(0.010, 0.036))[:, None] + np.array([0, 1.0, 0]) * (flick * low_end * r.uniform(0.004, 0.034))[:, None] + across * (flick * r.normal() * 0.012)[:, None]
            for i in range(each):
                shift = (i - (each - 1) / 2) / max(each - 1, 1) * 2
                near = across[0] * shift * apart + along[0] * r.normal() * 0.004
                root, normal, _ = p.body.nearest((q[0] + near)[None])
                near = root[0] + normal[0] * 0.002 - q[0]
                part = (1 - 0.80 * s ** 0.8)[:, None]
                split = across * (smoothstep(0.65, 1.0, s) * r.normal() * 0.007)[:, None] + out * (np.sin(s * math.pi) * r.uniform(-0.003, 0.005))[:, None]
                strand = q + near * part + split
                strand = strand[: max(5, int(len(q) * r.uniform(0.82, 1.0)))]
                # The collar stands behind the neck.
                strand = strand[strand[:, 1] > p.y("neck+0.066") + r.uniform(0, 0.022)]
                if len(strand) > 4:
                    done.append(strand)
        h.locks(done, wide, flat=0.5, segments=7, sides=5, wave=0.0015, waves=1.0, taper=(0.35, 0.35), shade=shade)
    # A few strands have come loose over the brow and before the ears.
    for (a, e), points in (((-16, 54), ((-22, 50, 0.030), (-34, 38, 0.036), (-44, 20, 0.026), (-41, 6, 0.030), (-47, -4, 0.044))), ((-26, 52), ((-36, 44, 0.026), (-50, 28, 0.030), (-54, 8, 0.024), (-60, -6, 0.040))), ((18, 54), ((26, 50, 0.032), (40, 38, 0.038), (51, 20, 0.026), (49, 4, 0.032), (56, -8, 0.050))),
                               ((58, 28), ((66, 14, 0.018), (70, -6, 0.026), (63, -24, 0.026), (68, -38, 0.044))), ((-58, 28), ((-66, 14, 0.018), (-70, -8, 0.028), (-62, -26, 0.026), (-67, -40, 0.046))), ((6, 54), ((2, 60, 0.040), (-14, 62, 0.052), (-34, 52, 0.050), (-50, 36, 0.036)))):
        path = catmull(np.array([h.spot(a, e)] + [h.spot(x, y) + unit(h.spot(x, y) - h.center) * z for x, y, z in points]), 16)
        for _ in range(3):
            h.lock(path + (r.normal(size=(1, 3)) * 0.004 + r.normal(size=(1, 3)) * 0.004 * np.linspace(-1, 1, 16)[:, None]), 0.013, flat=0.5, segments=11, sides=4, taper=(0.4, 0.3), shade=1.05)
    h.add()


def rapier(p):
    """A long thin blade; around the hand rings and bars form a golden cage."""
    look = dict(material="gold", color=gold)
    long, top = 0.98, 0.085
    w = 0.0095
    outline = [(-w, top), (-w * 0.75, top + long * 0.5), (-w * 0.45, top + long * 0.9), (0, top + long), (w * 0.45, top + long * 0.9), (w * 0.75, top + long * 0.5), (w, top)]
    pieces = [g.turned(surface.blade(outline, 0.0095, 0.0085, material="steel", color="#b4b8c0", wear=0.7))]
    pieces.append(surface.lathe([(0.0, 0.076), (0.012, 0.078), (0.016, 0.086), (0.011, 0.098), (0.013, 0.104), (0.006, 0.122)], 12, **look))
    center, radius = np.array([0, 0.012, 0.010]), 0.074
    # Rings around the blade, wider toward the hand.
    for high, thick in ((0.93, 0.0036), (0.70, 0.0040), (0.32, 0.0046)):
        r = radius * math.sqrt(1 - high ** 2)
        a = np.linspace(0, 2 * math.pi, 28, endpoint=False)
        ring = center + np.stack([np.cos(a) * r, a * 0 + radius * high, np.sin(a) * r], 1)
        pieces.append(sweep(ring, surface.circle(6, thick), (0, 1, 0), closed=True, **look))
    for k in range(8):
        a = k / 8 * 2 * math.pi + 0.39
        t = np.radians(np.linspace(6, 74, 9))
        bar = center + np.stack([np.cos(a) * np.sin(t) * radius, np.cos(t) * radius, np.sin(a) * np.sin(t) * radius], 1)
        pieces.append(surface.tube(bar, 0.0034, 6, (0.1, 0.2, 1), **look))
    # The knuckle guard runs down to the pommel, two arms before and behind.
    for bend, x in ((0.074, 0.0), (0.066, 0.030), (0.066, -0.030)):
        bar = catmull(np.array([(x * 1.2, 0.046, bend * 0.92), (x * 1.3, 0.010, bend + 0.012), (x, -0.040, bend * 0.86), (x * 0.3, -0.076, 0.018), (0, -0.086, 0.006)]), 16)
        pieces.append(surface.tube(bar, 0.0036, 6, (1, 0, 0), **look))
    for s in (1, -1):
        arm = catmull(np.array([(0, 0.080, 0), (0, 0.086, 0.045 * s), (0, 0.078, 0.092 * s), (0, 0.094, 0.122 * s)]), 12)
        pieces.append(surface.tube(arm, np.interp(np.linspace(0, 1, 12), [0, 1], [0.0052, 0.0038]), 7, (1, 0, 0), **look))
        pieces.append(surface.ball(0.0078, 6, 9, **look).moved(offset=(0, 0.096, 0.125 * s)))
    pieces += g.handle(-0.062, 0.076, 0.0125, "#2a1812", turns=11)
    pieces.append(surface.lathe([(0.0, -0.112), (0.008, -0.111), (0.017, -0.102), (0.0195, -0.090), (0.015, -0.078), (0.010, -0.072), (0.013, -0.064)], 14, **look))
    g.hold(p, pieces)


beats = {"Strike": (0.80, 1.04, 1.28, 1.70), "Cheer": 0.66}
faces = {"Strike": ((0.15, 0.62, "Haughty", 0.8), (0.68, 1.4, "Anger", 0.35), (1.55, 2.1, "Anger", 0.6), (2.1, 2.45, "Smirk", 0.5)), "Charm": ((0.2, 0.9, "Haughty", 0.6), (1.62, 2.05, "Wink", 1.0), (1.4, 2.9, "Smirk", 0.6)), "Greet": ((0.3, 1.1, "Haughty", 0.7), (1.0, 2.0, "Smirk", 0.6)), "Talk": ((1.5, 2.6, "Haughty", 0.9), (3.2, 4.4, "Smirk", 0.7)), "Cheer": ((0.4, 2.0, "Smirk", 0.8), (0.5, 1.2, "Laugh", 0.4))}


def acts(p, libraries):
    """How he moves: upright and unhurried, every gesture a little larger than it needs to be, and very fast when it counts."""
    from act import Clips, Keys, breathe, change
    from gestures import hand, stepping
    from moves import firm, fist, strut, wave

    c = Clips(p, libraries)
    who = firm(c.actor)
    rest = who.rest_pose()
    long = lambda clip: who.library_of(clip).length(clip)
    lean, tall = math.sin(math.radians(aslant)), math.cos(math.radians(aslant))

    def blade(at, along, edge, pole=(-0.7, -0.6, -0.5), on="chest", **more):
        """Where the fist is, where the point of the rapier shows and which way the knuckles look."""
        b = unit(np.asarray(along, float))
        e = np.asarray(edge, float)
        e = unit(e - b * (e @ b))
        return fist(who, "Right", at, b * tall - e * lean, b * lean + e * tall, pole=pole, on=on, **more)

    left = lambda at, fingers, palm, pole=(0.7, -0.9, -0.3), grip=0.14, **k: hand("Left", at, fingers, palm, pole, grip, **k)
    world = lambda *a, **k: blade(*a, on="world", **k)
    free = lambda *a, **k: left(*a, on="world", **k)

    # The point is held out at whoever comes near, the other hand asks what they want.
    stand = change(rest, hips=(0.006, -0.027, -0.010), turn=(8, 0, -3), spine=(2, -8, 5), look=(-4, -9, -3), shoulders=(4, 2),
                   right=blade((-0.225, 0.672, 0.222), (-0.42, -0.34, 0.84), (-0.15, -0.94, -0.30)), left=left((0.272, 0.735, 0.120), (0.45, 0.62, 0.55), (-0.45, 0.75, -0.35)),
                   left_foot=dict(at=(0.142, -0.045), yaw=36, pitch=0, lift=0), right_foot=dict(at=(-0.098, 0.075), yaw=-10, pitch=0, lift=0))

    def idle(t, q):
        q = breathe(q, t, 5, 1.0, 0.5)
        l, h = q["look"], q["hips"]
        x, y, z = q["left"]["at"]
        u, v, w = q["right"]["at"]
        d = q["right"]["thumb"]
        a = wave(t, 5, 0.1)
        return change(q, hips=(h[0] + 0.006 * a, h[1], h[2]), look=(l[0] + 9 * wave(t, 5, 0.35), l[1] + 1.5 * wave(t, 5, 0.1, 2), l[2] + 2.5 * wave(t, 5, 0.2)),
                      left=dict(at=(x + 0.008 * wave(t, 5, 0.2), y + 0.010 * wave(t, 5, 0.05, 2), z + 0.006 * wave(t, 5, 0.3)), grip=0.16 + 0.12 * wave(t, 5, 0.0, 2)),
                      right=dict(at=(u, v + 0.006 * wave(t, 5, 0.3, 2), w), thumb=(d[0] + 0.05 * wave(t, 5, 0.0, 2), d[1] + 0.05 * wave(t, 5, 0.25, 2), d[2])))

    c.add("Idle", 5, stand, tune=idle)
    # On guard: side on, the point at the enemy's throat, the other hand high behind him.
    ready = change(rest, hips=(0, -0.066, -0.006), turn=(54, 0, 0), spine=(6, -2, -1), look=(2, -3, 2), shoulders=(4, 2),
                   right=world((-0.052, 0.690, 0.318), (0.05, 0.16, 0.98), (-0.05, -0.98, 0.16), (-0.75, -0.9, 0.0)), left=free((0.120, 0.930, -0.225), (-0.15, 0.55, 0.82), (0.0, -0.82, 0.55), (0.35, 0.05, -1.0), 0.25),
                   left_foot=dict(at=(0.050, -0.145), yaw=80, pitch=0, lift=0), right_foot=dict(at=(-0.022, 0.150), yaw=2, pitch=0, lift=0))

    def ready_tune(t, q):
        q = breathe(q, t, 2.4, 1.2, 0.4)
        h = q["hips"]
        x, y, z = q["right"]["at"]
        d = q["right"]["thumb"]
        u, v, w = q["left"]["at"]
        return change(q, hips=(h[0], h[1] - 0.006 * wave(t, 2.4, 0, 2), h[2] + 0.008 * wave(t, 2.4, 0.2)), right=dict(at=(x, y + 0.004 * wave(t, 2.4, 0.1), z + 0.006 * wave(t, 2.4, 0.2)), thumb=(d[0] + 0.07 * wave(t, 2.4, 0.0, 2), d[1] + 0.07 * wave(t, 2.4, 0.25, 2), d[2])),
                      left=dict(at=(u, v + 0.006 * wave(t, 2.4, 0.2), w + 0.006 * wave(t, 2.4, 0.2))))

    c.add("Ready", 2.4, ready, tune=ready_tune)

    def swing(length, far, lift):
        def more(t, q):
            a = -wave(t, length, 0.75)
            x, y, z = q["right"]["at"]
            return change(q, right=dict(at=(x, y + lift * a * a, z + far * a)))
        return more

    walk = dict(hips=(0, 0, 0), turn=(0, -2, 0), spine=(0, -4, 0), look=(0, -5, 0), right=blade((-0.205, 0.488, 0.030), (-0.24, -0.46, 0.86), (-0.10, -0.87, -0.47), (-0.5, 0.0, -1.0)))
    c.add("Walk", 1.1, walk, base="Walk_Formal_Loop", base_time=lambda t: t * long("Walk_Formal_Loop") / 1.1, tune=strut(1.1, 6, 2.5, 4, 0.006, line=0.6, more=swing(1.1, 0.070, 0.010)))
    run = dict(hips=(0, 0, 0), turn=(0, -3, 0), spine=(4, -4, 0), look=(0, 0, 0), right=blade((-0.205, 0.572, 0.055), (-0.26, -0.10, 0.96), (-0.12, -0.98, -0.12), (-0.7, 0.0, -1.0)))
    c.add("Run", 0.7, run, base="Jog_Fwd_Loop", base_time=lambda t: t * long("Jog_Fwd_Loop") / 0.7, tune=strut(0.7, 5, 1.5, 3, 0.004, line=0.75, more=swing(0.7, 0.10, 0.020)))

    # While he talks the point hangs down and the left hand does the work; between two sentences he looks at his nails.
    low = blade((-0.218, 0.500, 0.075), (-0.26, -0.70, 0.66), (-0.10, -0.68, -0.72), (-0.6, 0.0, -1.0))
    tale = change(stand, turn=(4, 0, -2), spine=(0, -5, 3), look=(4, -6, 4), right=low, left=left((0.235, 0.690, 0.165), (0.40, 0.25, 0.88), (-0.25, 0.95, -0.15)))
    lifted = change(tale, spine=(-4, -7, 3), look=(-2, -9, 6), left=left((0.262, 0.780, 0.130), (0.45, 0.75, 0.45), (-0.40, 0.55, -0.55), grip=0.22))
    nails = change(tale, spine=(4, -3, 5), look=(16, 9, 5), left=left((0.150, 0.790, 0.185), (-0.15, 0.85, 0.45), (0.25, -0.45, 0.85), (0.85, -0.8, -0.1), 0.42))
    flick = change(tale, spine=(6, -4, 1), look=(8, -9, 0), left=left((0.285, 0.735, 0.120), (0.85, 0.25, 0.45), (-0.10, -0.75, 0.55), grip=0.08))
    heart = change(tale, spine=(-2, -9, 4), look=(-4, -11, 6), left=left((0.102, 0.715, 0.135), (-0.88, 0.35, 0.05), (0.0, 0.1, -1.0), grip=0.16))
    c.add("Talk", 5.4, Keys([(0, tale, "flow"), (0.65, lifted, "flow"), (1.05, change(lifted, look=(2, -7, 4), left=dict(at=(0.258, 0.760, 0.140))), "flow"), (1.7, nails, "flow"), (2.05, change(nails, look=(17, 11, 7), left=dict(grip=0.30)), "flow"), (2.4, change(nails, look=(15, 9, 5), left=dict(grip=0.46)), "flow"), (2.9, flick, "flow"),
                             (3.2, change(flick, look=(2, -7, 2), left=dict(at=(0.280, 0.715, 0.130))), "flow"), (3.9, heart, "flow"), (4.45, change(heart, look=(4, -8, 3)), "flow"), (5.4, tale, "flow")], loop=True), tune=lambda t, q: breathe(q, t, 2.7, 0.6, 0.4))

    # The salute: the guard goes to the lips, then the blade is swept aside.
    middle = blade((-0.170, 0.735, 0.250), (-0.05, 0.72, 0.68), (0.25, -0.66, 0.72), (-0.8, -0.8, -0.1))
    kiss = change(stand, hips=(0.002, -0.034, -0.008), turn=(4, 0, -1), spine=(0, -2, 1), look=(0, 1, -2), right=blade((-0.034, 0.802, 0.178), (-0.03, 1.0, 0.06), (0.92, 0.0, 0.35), (-0.95, -0.7, 0.1)), left=left((0.200, 0.560, 0.080), (0.20, -0.80, 0.55), (-0.90, -0.10, 0.20), grip=0.3))
    aside = change(stand, hips=(0.004, -0.046, 0.0), spine=(-6, 6, 2), look=(-2, 5, -5), right=blade((-0.305, 0.560, 0.120), (-0.62, -0.48, 0.62), (-0.30, -0.80, -0.50), (-0.6, -0.1, -1.0)), left=left((0.225, 0.640, 0.140), (0.35, 0.20, 0.90), (-0.30, 0.95, -0.1)))
    c.add("Greet", 2.2, Keys([(0, stand), (0.28, change(stand, look=(-2, -6, -3), right=middle, left=left((0.250, 0.650, 0.110), (0.45, 0.10, 0.85), (-0.5, 0.8, -0.1))), "flow"), (0.58, kiss, "flow"), (0.86, change(kiss, look=(0, -4, -3)), "flow"), (1.06, change(aside, spine=(-2, 1, 2), look=(0, 1, -4), right=middle), "flow"), (1.32, aside, "flow"), (1.55, change(aside, look=(-2, 7, -6), spine=(-6, 8, 2)), "flow"), (2.2, stand)]))

    # A bow of the old school: a circle of the hand, a foot drawn back, down he goes, and from below comes the look.
    away = blade((-0.300, 0.625, 0.060), (-0.80, -0.12, 0.45), (-0.25, -0.92, -0.40), (-0.5, -0.1, -1.0))
    high = change(stand, hips=(0.004, -0.030, -0.014), turn=(4, -2, 0), spine=(-4, -9, 2), look=(-2, -12, 3), right=away, left=left((0.255, 0.945, 0.085), (0.25, 0.92, 0.30), (-0.55, 0.05, 0.80), (0.95, -0.4, 0.0), 0.18))
    over = change(high, hips=(0.0, -0.050, -0.030), turn=(2, 8, 0), spine=(-2, 6, 0), look=(0, 0, 0), left=left((0.120, 0.905, 0.215), (-0.55, 0.60, 0.60), (-0.45, -0.60, 0.35), (0.95, -0.4, 0.0), 0.15))
    down = change(high, hips=(0.0, -0.088, -0.062), turn=(0, 28, 0), spine=(0, 30, 0), look=(0, 44, 0), right=blade((-0.315, 0.735, 0.000), (-0.86, 0.10, -0.35), (-0.20, -0.95, 0.20), (-0.5, -0.1, -1.0)), left=left((0.040, 0.640, 0.180), (-0.80, -0.30, 0.45), (-0.10, 0.45, -0.85), (0.9, -0.5, -0.2), 0.15))
    glance = change(down, spine=(0, 26, 0), look=(2, 6, 9), left=dict(at=(0.045, 0.645, 0.185)))
    offer = change(glance, hips=(0.0, -0.080, -0.055), turn=(0, 22, 0), spine=(0, 20, 2), look=(0, 4, 10), left=left((0.170, 0.730, 0.265), (0.25, 0.35, 0.90), (-0.20, 0.92, -0.35), (0.9, -0.5, -0.2), 0.12))
    risen = change(stand, turn=(4, 2, 0), spine=(-2, 0, 2), look=(-2, -4, 2), left=left((0.225, 0.830, 0.150), (0.20, 0.90, 0.35), (-0.50, 0.25, 0.65), grip=0.25))
    c.add("Charm", 3.4, Keys([(0, stand), (0.45, high, "flow"), (0.75, over, "flow"), (1.15, down, "flow"), (1.35, change(down, look=(0, 46, 0)), "flow"), (1.68, glance, "flow"), (2.05, change(glance, look=(2, 4, 12)), "flow"), (2.40, offer, "flow"), (2.85, risen, "flow"), (3.4, stand)]),
          tune=stepping(None, [("left_foot", 0.55, 0.95, (0.142, -0.045), (0.080, -0.170), 36, 42), ("left_foot", 2.45, 2.85, (0.080, -0.170), (0.142, -0.045), 42, 36)]))

    # A salute, three thrusts as quick as stings, and a lunge that covers half the room.
    behind = lambda at, grip=0.2: free(at, (-0.10, 0.50, 0.86), (0.0, -0.86, 0.50), (0.35, 0.05, -1.0), grip)
    salute = change(ready, hips=(0, -0.022, -0.014), turn=(48, -2, 0), spine=(2, -3, 0), look=(0, -6, 0), right=world((-0.030, 0.800, 0.232), (-0.02, 1.0, 0.05), (0.75, 0.0, 0.66), (-0.9, -0.8, 0.2)), left=behind((0.130, 0.900, -0.215)))
    guard = change(ready, hips=(0, -0.074, -0.020), right=world((-0.060, 0.710, 0.262), (0.04, 0.14, 0.99), (0.0, -0.99, 0.14), (-0.8, -0.8, -0.1)))
    thrust = change(ready, hips=(0, -0.082, 0.028), turn=(62, 0, -3), spine=(12, 0, -5), look=(0, 0, 0), shoulders=(4, 10), right=world((-0.030, 0.790, 0.440), (0.03, 0.02, 1.0), (0.0, -1.0, 0.02), (-0.7, -0.9, 0.0)), left=behind((0.110, 0.905, -0.205)))
    upper = change(thrust, hips=(0, -0.070, 0.034), look=(0, -3, 0), right=world((-0.045, 0.850, 0.428), (0.05, 0.12, 0.99), (0.0, -0.99, 0.12), (-0.8, -0.8, 0.0)))
    lower = change(thrust, hips=(0, -0.104, 0.036), spine=(12, 2, -8), look=(0, 5, 0), right=world((-0.015, 0.690, 0.440), (0.0, -0.12, 0.99), (0.0, -0.99, -0.12), (-0.7, -0.9, 0.0)))
    drawn = change(guard, hips=(0, -0.070, 0.004), turn=(58, 0, -1), spine=(8, 0, -2), right=dict(at=tuple(np.array(guard["right"]["at"]) + (0.0, 0.020, 0.030))))
    coil = change(guard, hips=(0, -0.090, -0.050), turn=(66, 0, 2), spine=(14, -2, 4), look=(0, -1, 2), right=world((-0.075, 0.745, 0.150), (0.05, 0.06, 1.0), (0.0, -1.0, 0.06), (-0.8, -0.5, -0.5)), left=behind((0.120, 0.940, -0.285), 0.35))
    trail = free((0.090, 0.655, -0.150), (0.05, -0.15, -1.0), (0.10, 0.98, -0.15), (0.6, -0.6, -0.3), 0.08)
    lunge = change(thrust, hips=(0, -0.158, 0.140), turn=(66, 0, -8), spine=(12, 0, -9), look=(0, 0, 0), shoulders=(0, 14), right=world((-0.020, 0.690, 0.610), (0.02, 0.03, 1.0), (0.0, -1.0, 0.03), (-0.7, -0.9, 0.0)), left=trail)
    deep = change(lunge, hips=(0, -0.168, 0.150), right=dict(at=tuple(np.array(lunge["right"]["at"]) + (0.0, -0.006, 0.012))))
    c.add("Strike", 2.5, Keys([(0, ready), (0.34, salute, "flow"), (0.50, change(salute, look=(0, -8, 0)), "flow"), (0.68, guard, "flow"), (0.80, thrust, "snap"), (0.92, drawn, "flow"), (1.04, upper, "snap"), (1.16, drawn, "flow"), (1.28, lower, "snap"), (1.52, coil, "flow"), (1.70, lunge, "snap"), (1.94, deep), (2.20, change(ready, hips=(0, -0.080, 0.010)), "flow"), (2.5, ready)]),
          tune=stepping(None, [("right_foot", 1.50, 1.70, (-0.022, 0.150), (-0.022, 0.370), 2, 0), ("right_foot", 1.96, 2.24, (-0.022, 0.370), (-0.022, 0.150), 0, 2)]))

    # The rapier cuts a circle and shows to the sky, the other hand takes the applause.
    dip = change(stand, hips=(0.004, -0.066, 0.0), spine=(-4, 7, 2), look=(0, 3, 0), right=blade((-0.190, 0.640, 0.215), (-0.10, 0.60, 0.80), (0.0, -0.80, 0.60), (-0.8, -0.7, -0.3)), left=left((0.180, 0.640, 0.170), (-0.20, 0.10, 0.95), (-0.40, 0.90, 0.0)))
    rise = change(dip, hips=(0.004, -0.030, 0.0), spine=(-2, 0, 0), look=(0, -6, 0), right=blade((-0.170, 0.800, 0.220), (0.02, 0.97, 0.10), (0.05, -0.08, 1.0), (-1.0, -0.4, 0.0)), left=left((0.240, 0.780, 0.150), (0.35, 0.80, 0.45), (-0.55, 0.50, 0.30)))
    up = change(stand, hips=(0.004, -0.016, -0.004), turn=(2, -3, 0), spine=(4, -10, -2), look=(-6, -18, 0), shoulders=(8, 18), right=blade((-0.185, 1.050, 0.075), (-0.10, 0.99, 0.08), (0.35, -0.05, 0.93), (-1.0, -0.3, 0.1)), left=left((0.310, 0.800, 0.060), (0.75, 0.45, 0.45), (-0.35, 0.90, 0.10), (0.6, -0.8, -0.5), 0.1))
    proud = change(up, look=(8, -13, 5), spine=(2, -8, 2), right=dict(at=(-0.205, 1.015, 0.085)), left=left((0.290, 0.755, 0.110), (0.65, 0.40, 0.65), (-0.40, 0.90, 0.0), (0.6, -0.8, -0.5), 0.16))
    c.add("Cheer", 2.4, Keys([(0, stand), (0.30, dip, "flow"), (0.48, rise, "flow"), (0.66, up, "flow"), (1.0, proud, "flow"), (1.45, change(proud, look=(-10, -14, 3), right=dict(at=(-0.195, 1.030, 0.080))), "flow"), (1.80, change(rise, look=(-4, -8, 0)), "flow"), (2.4, stand)]))
    p.clips = c
