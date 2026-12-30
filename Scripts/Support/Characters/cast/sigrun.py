"""Sigrun, tamer of beasts: a pale thick braid over the shoulder, leather trimmed with white fur, studs and silver discs, and the horn that calls her tiger."""
import math

import numpy as np

import finery
import garments as g
import hair as hairs
import surface
import tresses
from fitting import both_sides, fluff, jiggle_bones, lips, relief, soften, thinned, tuck
from surface import catmull, lerp, smoothstep, sweep, unit
from women import dressed, face, figure, hairline, makeup, shape_of_face, small_cloth, thong, woman

leather, dark, light, silver = "#5f3622", "#3f2418", "#764a30", "#b9bbc0"
fur = dict(color="#c9b48c", tip="#d9c8a4", root="#ab9268", soft=0.9, sides=3, blunt=0.30)


def make(source, aim):
    p = woman(source, aim, "sigrun",
              dict(cup=1.0, firmness=1.0, weight=0.42, muscle=0.58, height=0.64, details={
                  **figure, "stomach/stomach-tone": 0.55, "legs/measure-thigh-circ": 0.05,
                  **face, "head/head-invertedtriangular": 0.12, "cheek/cheek-volume": 0.16, "chin/chin-width": -0.42, "nose/nose-point": 0.25, "nose/nose-curve": -0.25, "nose/nose-scale-vert": -0.12, "eyes/eye-corner2": 0.08, "eyes/eye-scale": 0.92, "eyebrows/eyebrows-angle": 0.1,
                  "mouth/mouth-scale-horiz": 0.15, "mouth/mouth-angles": 0.0, "mouth/mouth-lowerlip-volume": 0.5, "mouth/mouth-upperlip-volume": 0.4}),
              dict(skin="#e2a683", brow=dict(color="#74502a", width=0.088, amount=0.92, grain=0.005, tail=0.3, line=((-0.64, 0.7), (-0.22, 0.8), (0.32, 0.86), (0.92, 0.68))), lips="#bd5a56", lips_amount=0.8, lips_rough=0.5, blush=0.2, nose=0.22, eyeshadow="#6a4638", eyeshadow_amount=0.32, liner=1.0,
                   lower_liner=0.55, side_teeth=0.2, socket=0.05, face_shine=0.2, face_cavity=0.35, freckles=0.1, freckle_color="#b0603a", layers=[makeup(lid="#4a3028", brow_bone="#7c5644", below="#5c4034", lip="#76302e", lip_edge="#8a3c3a", smoke=0.6, wing=0.55, cheeks=1.4), finery.bare_thighs()]),
              eyes=dict(iris="#3f86cc", radius=0.6, sclera="#ddd4d0"), head=1.02, heel=0.050, sole=0.016, tall=1.80, seed=15, mood={"Smile": 0.36}, sculpt={**shape_of_face, "unfold": 14})
    p.own_expressions = {"Wink": {"eye-left-closure": 1.12, "mouth-corner-puller": 0.7}, "Blow": {"mouth-pursing": 0.8, "cheek-left-balloon": 0.9, "cheek-right-balloon": 0.9} if has(p, "cheek-left-balloon") else {"mouth-pursing": 1.0}}
    p.mouth = lips(p)
    p.eye_bones()
    p.weapon_bones()
    dressed(p)
    top(p)
    necklace(p)
    b = belt(p)
    panels(p, b)
    for side, sign in g.sides:
        bracer(p, side)
    boots(p)
    p.loose_below = p.y("chin")
    mane(p)
    horn(p)
    jiggle_bones(p)
    return p


def has(p, name):
    """Whether the base mesh knows a movement of the face."""
    try:
        p.source.target(f"expression/units/caucasian/{name}")
        return True
    except (KeyError, FileNotFoundError, IndexError, ValueError):
        return False


# What she wears.

def top(p):
    """Two cups of brown leather edged with white fur, held by cords around neck and back and laced in the middle."""
    shape = [(9.5, "under+0.014"), (11.5, "bust-0.004"), (19, "bust+0.044"), (27, "bust+0.076"), (33, "bust+0.088"), (42, "bust+0.068"), (58, "bust+0.026"), (77, "bust-0.016"), (87, "under+0.014"), (66, "under-0.006"), (30, "under-0.008")]
    field = p.torso(shape)
    s = p.shell(field, offset=0.0072, smooth=12, least=0.004, material="leather", color=leather, wear=0.35, dirt=0.7, contrast=0.55, rough=0.5)
    tuck(p, field, 0.008)
    soften(p, s, p.apex, 0.036, 150)
    # A seam runs over each cup.
    body = surface.Body(s.v, s.f, s.w)
    for loop in s.loops:
        q, n, w = loop["p"], loop["n"], loop["w"]
        along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([q, q[:1]]), axis=0), axis=1))])
        want = np.linspace(0, along[-1], 73)[:-1]
        pick = lambda a: np.stack([np.interp(want, along, np.concatenate([a, a[:1]])[:, k]) for k in range(a.shape[1])], 1)
        path, normal, weights = pick(q), unit(pick(n)), pick(w)
        for _ in range(4):
            path = (np.roll(path, 1, 0) + np.roll(path, -1, 0) + 2 * path) / 4
            normal = unit(np.roll(normal, 1, 0) + np.roll(normal, -1, 0) + normal)
        inward = np.cross(unit(np.roll(path, -1, 0) - np.roll(path, 1, 0)), normal)
        middle = path.mean(0)
        inward = unit(inward * np.sign((inward * (middle - path)).sum(1, keepdims=True)))
        sign = np.sign(middle[0])
        # Thick along the upper edges, thin below.
        fluff(p, path + inward * 0.003, normal, weights, height=0.024, core=0.0100, length=0.018, width=0.0125, step=0.0092, rows=4, up=inward, sag=0.20, wild=0.26, seed=3 + (sign > 0), begin=60, end=-70, **fur)
    thinned(p, s, 0.45)
    # Cords from the tips of the cups around the neck, and around the back.
    look = dict(material="leather", color=dark, wear=0.6)
    for sign in (1, -1):
        a = math.radians(33) * sign
        tip = p.spine(p.y("bust+0.084"))
        tip = tip + np.array([math.sin(a), 0, math.cos(a)]) * p.body.outer(tip, (math.sin(a), 0, math.cos(a)), 0.4)
        for k, (start, end) in enumerate(((-0.006, 0.0), (0.007, 0.012))):
            shoulder = np.array([(0.070 + end) * sign, p.y("neck-0.003"), 0.010 - end])
            nape = p.spine(p.y("neck+0.012") + end * 0.5) + np.array([0, 0, -0.2])
            cord = [tip + (start * sign, 0.004, 0), lerp(tip, shoulder, 0.5) + (start * sign * 0.5, 0.012, 0.05), shoulder, np.array([0.05 * sign, p.y("neck+0.022") + end * 0.5, -0.05]), nape * (0, 1, 1)]
            p.strap(cord, lift=0.0015, every=0.024, profile=surface.circle(6, 0.0030) + (0, 0.0022), **look)
        for high in (0.012, -0.002):
            path, out = g.around(p, lambda d: p.y("under+0.004") + high + 0.012 * smoothstep(75, 100, np.abs(d)), 0.0028, 96)
            turn = np.degrees(np.arctan2(path[:, 0], path[:, 2])) * sign
            keep = np.argsort(turn)
            keep = keep[(turn[keep] > 82) & (turn[keep] < 179.9)]
            line = np.concatenate([path[keep], [path[keep][-1] * (0, 1, 1)]])
            p.add(sweep(line, surface.circle(6, 0.0032), np.concatenate([out[keep], [(0, 0, -1.0)]]), weights=p.body.nearest(line)[2], **look))
    # The lacing between the cups.
    left = []
    for y in ("bust+0.012", "under+0.030"):
        a = math.radians(13)
        c = p.spine(p.y(y))
        d = np.array([math.sin(a), 0, math.cos(a)])
        left.append(c + d * (p.body.outer(c, d, 0.4) + 0.013))
    left = np.array(left)
    right = left * (-1, 1, 1)
    weights = both_sides(p.body.nearest(left[1:2])[2][0])
    for a, b, high in ((left[0], right[1], 0), (right[0], left[1], 1), (left[1], right[1], 0)):
        for shift in (0.0, 0.0075):
            middle = (a + b) / 2 + (0, shift, 0.004 + 0.005 * high)
            p.add(surface.tube(catmull([a + (0, shift * 0.5, 0), middle, b + (0, shift * 0.5, 0)], 9), 0.0025, 6, (0, 0, 1), weights=np.tile(weights, (9, 1)), **look))
    for q in np.concatenate([left, right]):
        p.place(g.stand(surface.lathe([(0.003, 0), (0.0072, 0.0006), (0.0072, 0.0030), (0.003, 0.0030)], 12, material="steel", color=silver)), q, out=(q[0] * 0.8, 0, 1), snap=False, w=weights)
    return body


def studded(p, path, out, weights, rows, radius, every, axis, closed=True, **looks):
    """Rows of round studs on a band; every second row is shifted."""
    for k, high in enumerate(rows):
        g.studs(p, path + axis * high, out, weights, radius=radius, every=every, start=0.25 + 0.5 * (k % 2), closed=closed, **{**dict(material="steel", color=silver, wear=0.4), **looks})


def necklace(p):
    """The studded collar, and below it five fangs on a cord."""
    neck = p.limb_body("", "head")
    y = p.y("neck+0.034")
    path, out = g.around(p, y, 0.0025, 64, neck, center=p.spine(y))
    tilt = np.array([0, 0.010, 0]) * (path[:, 2:] - path[:, 2:].mean()) / np.ptp(path[:, 2]) * -2.0
    path = path + tilt
    w = np.tile(p.only("Neck"), (64, 1))
    p.add(sweep(path, surface.strap_profile(0.041, 0.006), out, closed=True, weights=w, material="leather", color=leather, wear=0.7))
    for e in (1, -1):
        p.add(sweep(path + (0, 0.0202 * e, 0) + out * 0.002, surface.circle(5, 0.0036), out, closed=True, weights=w, material="leather", color=dark, wear=0.6))
    studded(p, path + out * 0.0055, out, w, (0.0088, -0.0088), 0.0060, 0.0245, np.array([0, 1.0, 0]))
    # The cord lies on the collar bones.
    front = [(0.066, p.y("neck+0.004"), 0.02), (0.068, p.y("neck-0.016"), 0.10), (0.060, p.y("neck-0.036"), 0.15), (0.034, p.y("neck-0.056"), 0.2), (0.0, p.y("neck-0.063"), 0.2)]
    line = np.array(front + [(-x, y, z) for x, y, z in front[-2::-1]])
    cord = p.strap(line, lift=0.0015, every=0.014, profile=surface.circle(6, 0.0026) + (0, 0.002), material="leather", color="#2c1810", wear=0.4)
    ring = cord.v[: len(cord.v) // 6 * 6].reshape(-1, 6, 3).mean(1)
    for x, size in ((0.0, 0.052), (0.021, 0.046), (-0.021, 0.046), (0.041, 0.040), (-0.041, 0.040)):
        i = int(np.argmin(np.abs(ring[:, 0] - x)))
        spot, normal, weight = (q[0] for q in p.body.nearest(ring[i][None]))
        s = np.linspace(0, 1, 9)
        bend = 0.16 * size * (np.sin(s * 2.4) + 0) * (np.sign(x) if x else 1)
        curve = np.stack([bend, 0.004 - s * size, 0.004 + 0.10 * size * np.sin(s * math.pi)], 1)
        fang = sweep(curve, surface.circle(8, 0.0072, 0.8), (0, 0, 1), scale=np.interp(s, [0, 0.15, 0.5, 1], [0.85, 1.0, 0.75, 0.08]), material="bone", color="#ece0c0", wear=0.3, dirt=0.6)
        cap = surface.lathe([(0.0045, 0.010), (0.0082, 0.007), (0.0088, -0.004), (0.0070, -0.007)], 10, material="leather", color="#2c1810")
        lean = unit(normal * (0.6, 0.25, 1))
        for piece in (fang, cap):
            p.place(piece, ring[i], out=lean, lift=0.0035, snap=False, w=weight)


def runes(x, y):
    """A shield boss: rings, a wheel of spokes and a band of notches."""
    r, a = np.hypot(x, y), np.arctan2(y, x)
    ring = lambda at, wide: np.exp(-((r - at) / wide) ** 2)
    notches = (r > 0.60) * (r < 0.82) * (0.5 + 0.5 * np.sign(np.sin(a * 9) + 0.55 * np.sin(a * 5 + 1))) * smoothstep(0.60, 0.65, r) * smoothstep(0.82, 0.77, r)
    petals = smoothstep(0.48, 0.42, r) * smoothstep(0.18, 0.24, r) * (0.5 + 0.5 * np.cos(a * 8)) ** 2
    boss = smoothstep(0.17, 0.0, r) ** 0.6
    return (0.25 + 0.9 * ring(0.93, 0.05) + 0.7 * ring(0.53, 0.035) + 0.45 * notches + 0.5 * petals + 1.0 * boss + 0.25 * (1 - r ** 2)) * 0.0075


def laced(d):
    """Pale crossed stitches down the middle of the leather, like the lacing of her boots."""
    for y in np.arange(0.06, 0.96, 0.1):
        for way in (1, -1):
            d.line([(0.5 - 0.11 * way, y), (0.5 + 0.11 * way, y + 0.08)], "#d9c8a4", 0.02)


def belt(p):
    """A broad belt low on the hips, with three silver discs in front and studs all around."""
    top = lambda a: p.y("hip+0.072") - 0.040 * np.cos(np.radians(a)) ** 3 * (np.abs(a) < 90) + 0.012 * smoothstep(60, 100, np.abs(a))
    thong(p, top, small_cloth("sigrun_thong", leather, fur["color"], dark, metal=False, patterned=laced), dict(material="leather", color=light), material="leather", contrast=0.8)
    b = g.belt(p, top, width=0.060, thick=0.009, lift=0.006, count=96, material="leather", color=leather, wear=0.7)
    for e in (1, -1):
        p.add(sweep(b.path + (0, 0.0285 * e, 0) - b.out * 0.001, surface.circle(5, 0.0042), b.out, closed=True, weights=b.path_w, material="leather", color=dark, wear=0.7))
    at = lambda d: int(np.argmax(b.out @ np.array([math.sin(math.radians(d)), 0, math.cos(math.radians(d))])))
    for d, radius in ((0, 0.049), (47, 0.041), (-47, 0.041)):
        i = at(d)
        p.place(relief(runes, radius, rings=16, sides=40, rim=0.009, material="steel", color="#a9abb1", wear=0.5, dirt=1.0, contrast=0.8), b.path[i], out=b.out[i] + (0, 0.06, 0), lift=0.003, snap=False, w=p.only("Hips"))
    for d in (*range(80, 281, 20), 24, -24):
        i = at(d)
        p.place(g.stud(0.0112, sides=10, material="steel", color=silver), b.path[i], out=b.out[i], snap=False, w=b.path_w[i])
    # The straps the horn hangs from when she does not carry it.
    for d, size, seed in ((58, 0.135, 0), (70, 0.115, 1)):
        i = at(d)
        out = b.out[i]
        w = p.only("Hips") * 0.7 + p.only("LeftUpperLeg") * 0.3
        start = b.path[i] - (0, 0.024, 0) + out * 0.004
        s = np.linspace(0, 1, 9)
        legs = p.limb_body("", "torso_legs")
        path = np.array([start - (0, t * size, 0) for t in s])
        for k, q in enumerate(path):
            c = p.spine(q[1]) * (0, 1, 1)
            far = legs.outer(c, out, 0.4)
            if far is not None:
                need = c + out * (far + 0.010)
                path[k] += out * max((need - q) @ out, 0)
        for _ in range(3):
            path[1:-1] = np.maximum(path[1:-1] @ out, (path[:-2] @ out + path[2:] @ out) / 2)[:, None] * out + path[1:-1] - np.outer(path[1:-1] @ out, out)
        p.add(sweep(path, surface.strap_profile(0.022, 0.005), out, weights=np.tile(w, (9, 1)), material="leather", color=light, wear=0.9))
        for t in (2, 5):
            p.place(g.stud(0.0062, material="steel", color=silver), path[t] + out * 0.005, out=out, snap=False, w=w)
        for end in (path[0] + (0, 0.004, 0) + out * 0.004, path[-1] - (0, 0.010, 0) + out * 0.002):
            a = np.linspace(0, 2 * math.pi, 16, endpoint=False)
            across = unit(np.cross((0, 1, 0), out))
            ring = end + np.outer(np.cos(a), across) * 0.0145 + np.outer(np.sin(a), (0, 1.0, 0)) * 0.0145
            p.add(sweep(ring, surface.circle(6, 0.0029), out, closed=True, weights=np.tile(w, (16, 1)), material="steel", color=silver))
    return b


def panels(p, b):
    """The long pointed panels in front and behind: leather edged with fur, a row of studs down the middle."""
    path = (b.path - (0, 0.010, 0) - b.out * 0.004, b.out)
    for name, angles, long, tip, flare, studs, seed in (("Front", (-28, 28), 0.48, 0.17, 0.82, 10, 1), ("Back", (139, 221), 0.63, 0.18, 0.80, 0, 2)):
        columns, rows = 19, 26
        q = g.panel(p, name, angles, None, long * p.grown, flare=flare, columns=columns, rows=rows, chains=2, joints=5, folds=0.8, fold_depth=0.006, clear=0.016, out=0.02, lift=0.0, hem=lambda u: tip * np.abs(2 * u - 1) ** 1.35, path=path, seed=seed, material="leather", color=leather, wear=0.6, dirt=0.8, contrast=0.8)
        grid = q.grid
        n = q.normals().reshape(rows, columns, 3)
        w = q.w.reshape(rows, columns, -1)
        i = np.concatenate([np.arange(1, rows) * columns, (rows - 1) * columns + np.arange(1, columns - 1), np.arange(1, rows)[::-1] * columns + columns - 1])
        rim, out, weights = grid.reshape(-1, 3)[i], n.reshape(-1, 3)[i], w.reshape(-1, w.shape[-1])[i]
        along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(rim, axis=0), axis=1))])
        want = np.linspace(0, along[-1], int(along[-1] / 0.016))
        pick = lambda a: np.stack([np.interp(want, along, a[:, k]) for k in range(a.shape[1])], 1)
        rim, out, weights = pick(rim), unit(pick(out)), pick(weights)
        rim[1:-1] = (rim[:-2] + rim[2:] + 2 * rim[1:-1]) / 4
        inward = np.cross(unit(np.gradient(rim, axis=0)), out)
        middle = grid[:, columns // 2].mean(0)
        inward = unit(inward * np.sign((inward * (middle - rim)).sum(1).sum()))
        for face in (1, -1) if name == "Back" else (1,):
            fluff(p, rim + inward * 0.012, out * face, weights, height=0.030, core=0.0110, length=0.020, width=0.0155, step=0.0118 if face > 0 else 0.017, rows=4 if face > 0 else 3, up=inward, sag=0.20, wild=0.26, closed=False, seed=seed + 5 + 4 * face, begin=62, end=-68, **fur)
        if studs:
            for t in np.linspace(0.075, 0.86, studs):
                r = t * (rows - 1)
                k = int(r)
                at, normal, weight = (lerp(x[k, columns // 2], x[min(k + 1, rows - 1), columns // 2], r - k) for x in (grid, n, w))
                p.place(g.stud(0.0088, sides=9, material="steel", color=silver), at, out=normal, lift=0.0005, snap=False, w=weight)


def bracer(p, side):
    """A long cuff of leather covered with rows of round studs."""
    g.bracer(p, side, 0.40, 0.95, offset=0.0065, flare=0.008, rows=12, trim=dict(width=0.010, thick=0.010, material="leather", color=dark), material="leather", color=leather, wear=0.6)
    body = p.limb_body(side, "arm")
    a, e = p.joint[side + "LowerArm"], p.joint[side + "Hand"]
    for k, t in enumerate(np.linspace(0.475, 0.885, 4)):
        path, front, across, angle, r = p.rings(body, np.stack([lerp(a, e, t - 0.02), lerp(a, e, t), lerp(a, e, t + 0.02)]), (0, 0, 1), 28, 0.0085)
        out = front[1] * np.cos(angle)[:, None] + across[1] * np.sin(angle)[:, None]
        ring = path[1] + out * r[1][:, None]
        size = np.linalg.norm(np.roll(ring, -1, 0) - ring, axis=1).sum()
        g.studs(p, ring, out, body.nearest(ring)[2], radius=0.0088, every=size / 8, start=0.5 * (k % 2) + 0.25, closed=True, sides=9, material="steel", color=silver, wear=0.4)


def boots(p):
    """Boots to below the knee with a firm heel, crossed studded straps, and thick cuffs of white fur."""
    shafts = g.boots(p, top=0.80, offset=0.011, rows=34, columns=28, wrinkle=0.013, color="#583220", material="leather", sole=0.014, heel=0.050, heel_size=0.026, heel_tip=0.92, point=0.35, sole_color="#24140c", wear=0.6)
    for (side, sign), shaft in zip(g.sides, shafts):
        body = surface.Body(shaft.v, shaft.f, shaft.w)
        knee, ankle = p.joint[side + "LowerLeg"], p.joint[side + "Foot"]
        axis = unit(ankle - knee)
        front = unit(np.array([0, 0, 1.0]) - axis * axis[2])
        across = np.cross(front, axis)
        for way, lift in ((1, 0.0005), (-1, 0.0035)):
            t = np.linspace(0.26, 0.84, 64)
            turn = math.pi * 0.72 + way * np.linspace(0, 1, 64) * 2 * math.pi * 1.5 + (0 if way > 0 else math.pi * 0.56)
            path, outs = [], []
            for k, a in zip(t, turn):
                c = lerp(knee, ankle, k)
                d = front * math.cos(a) + across * math.sin(a)
                path.append(c + d * ((body.outer(c, d, 0.3) or 0.06) + lift))
                outs.append(d)
            path, outs = np.array(path), np.array(outs)
            for _ in range(2):
                path[1:-1] = (path[:-2] + path[2:] + 2 * path[1:-1]) / 4
            w = body.nearest(path)[2]
            p.add(sweep(path, surface.strap_profile(0.029, 0.005), outs, weights=w, material="leather", color=light, wear=0.8))
            g.studs(p, path + outs * 0.005, outs, w, radius=0.0088, every=0.041, start=0.25 if way > 0 else 0.75, sides=6, material="steel", color=silver, wear=0.4)
        leg = p.limb_body(side, "leg")
        for t, high, seed, size in ((0.245, 0.078, 3, 0.048), (0.185, 0.066, 5, 0.040)):
            path, fronts, sides, angle, r = p.rings(leg, np.stack([lerp(knee, ankle, t - 0.03), lerp(knee, ankle, t), lerp(knee, ankle, t + 0.03)]), (0, 0, 1), 32, 0.017)
            out = fronts[1] * np.cos(angle)[:, None] + sides[1] * np.sin(angle)[:, None]
            ring = path[1] + out * r[1][:, None]
            fluff(p, ring, out, leg.nearest(ring)[2], height=high, core=0.025, length=size * 0.8, width=0.0200, step=0.0150, rows=6, sag=0.5, wild=0.24, seed=seed + (sign > 0) * 4, **fur)


# Hair.

def mane(p):
    """Pale hair drawn back in loose waves into one great braid that falls over the right shoulder to the hip; curls stay out at the temples and at the neck."""
    t = tresses.Tresses(p, "#d6a350", tip="#f0cf86", root="#94642e", seed=31, cap=0, vary=0.06, line=((0, 8, 25, 45, 60, 72, 80, 92, 105, 130, 180), (44, 40, 38, 32, 19, 3, -9, 3, -15, -38, -44)))
    h, r = t.h, t.r
    # The arms, which are stretched out while she is made, are left out of what the hair lies on.
    h.body = finery.Bodies(p.limb_body("", "torso"), p.limb_body("", "head"))
    cap = h.cap(shade=1.0)
    cap.looks["colors"] = np.broadcast_to(cap.looks["colors"], (len(cap.v), 3))[:1].mean(0)
    thinned(p, cap, 0.3)
    # Where the braid begins: below the right ear.
    knot = t.on_head([(-112, -33, 0.030)])[0]
    tied = [knot + (0.0, 0.004, 0.004), knot + (-0.006, -0.050, 0.004)]
    loose = []
    for q in h.roots(64, jitter=0.3, margin=2):
        az, el = (float(x[0]) for x in h.angles(q[None]))
        right = q[0] < 0.004
        if not right and az < 84 and el > -5:
            loose.append((az, el))
            continue
        # Hair of the left side goes around the back of the head, that of the right side straight down.
        az, goal = (-az, -112.0) if right else (az, 248.0)
        puff = 0.010 + 0.005 * smoothstep(5, 60, el) * r.uniform(0.7, 1.15)
        stops = [(az, el, -0.002)]
        for s in (0.10, 0.28, 0.52, 0.76):
            dip = lerp(el, -33, s ** 1.35) + 12 * math.sin(s * math.pi) * smoothstep(30, -10, el)
            stops.append((lerp(az, goal, s ** 0.9), min(dip, 86), puff))
        path = np.concatenate([t.on_head(stops), [tied[0] + r.normal(size=3) * 0.006, tied[1] + r.normal(size=3) * 0.006]])
        t.guide(path, start=lerp(0.25, 0.3, smoothstep(60, 20, el)), spread=0.026, close=0.6)
    # From the parting it falls over the temple and the ear.
    for el, push in ((45, 0.000), (52, 0.002), (60, 0.004), (70, 0.004), (80, 0.004)):
        high = (el - 44) * 0.35
        t.guide(np.concatenate([t.on_head([(-1, el, -0.003), (-14, lerp(el, 47, 0.3) + 3, 0.009 + push), (-32, 38 + high, 0.011 + push), (-56, 21 + high, 0.012 + push), (-80, -4 + high, 0.013 + push), (-100, -22 + high * 0.5, 0.020 + push)]), tied]), start=0.14, spread=0.026, close=0.6)
    hairline(t, dict(wave=0.007, wave_length=0.14))
    t.clumps(children=(1, 2, 2), widths=(0.05, 0.030, 0.012), wave=0.007, wave_length=0.14, sides=(6, 5, 4), segments=(18, 17, 16), flat=(0.32, 0.42, 0.55), taper=(0.3, 0.5), loose=0.005, pinch=0.4, near=0.6, crowd=1.15, shades=(0.92, 1.02, 1.12))
    braid(p, h, knot)
    # The left side stays open: waves that leave the parting, follow the temple, cover the ear and end below the shoulder.
    t.guides = []

    def fallen(path, drop, **more):
        """Goes on from the head in a soft bow, in front of the shoulder or behind it but never onto it."""
        last = path[-1]
        way = np.array([-0.022, 0, 0.085]) if last[2] > h.center[2] - 0.055 else np.array([-0.030, 0, -0.035])
        way = way * (np.sign(last[0]), 1, 1)
        t.guide(np.concatenate([path, [last + way * 0.4 - (0, drop * 0.33, 0), last + way * 0.85 - (0, drop * 0.68, 0), last + way - (0, drop, 0)]]), **more)

    for az, el in loose:
        aim = lerp(80, 106, smoothstep(0, 80, az)) + r.normal() * 5
        fallen(t.on_head([(az, el, -0.002), (lerp(az, aim, 0.15), el + 1, 0.009), (lerp(az, aim, 0.45), lerp(el, 12, 0.22), 0.012), (lerp(az, aim, 0.80), lerp(el, 4, 0.62), 0.013), (aim, min(-6, el - 18), 0.014), (aim + 3, -34, 0.018)]), r.uniform(0.16, 0.30), start=0.2)
    for el, push, drop in ((45, 0.000, 0.24), (52, 0.002, 0.28), (60, 0.004, 0.32), (70, 0.004, 0.30), (80, 0.004, 0.28)):
        high = (el - 44) * 0.35
        fallen(t.on_head([(1, el, -0.003), (14, lerp(el, 47, 0.3) + 3, 0.009 + push), (32, 38 + high, 0.011 + push), (54, 20 + high, 0.012 + push), (74, -6 + high, 0.014 + push), (88, -32 + high * 0.6, 0.018 + push)]), drop, start=0.14)
    # Shorter waves at the nape, and one beside each temple that has come loose.
    for a, el, over, drop, size in ((112, -14, 4, 0.14, 0.9), (134, -28, 3, 0.12, 0.9), (158, -34, 2, 0.11, 0.8), (-46, 32, -26, 0.24, 0.55), (-54, 25, -14, 0.18, 0.45), (48, 31, 14, 0.20, 0.45)):
        fallen(t.on_head([(a, el, -0.002), (a + over * 0.3, el + 1, 0.010), (a + over * 0.75, el - 16, 0.014), (a + over, el - 40, 0.018)]), drop, size=size, start=0.25)
    t.swing((48, 135, 165, -48), joints=4, least=0.22, below=h.eye[1] - 0.15 * h.scale)
    t.clumps(children=(1, 2, 2), widths=(0.044, 0.027, 0.012), spread=0.030, wave=0.017, wave_length=0.15, swell=0.2, segments=(22, 20, 18), sides=(6, 5, 4), flat=(0.32, 0.42, 0.55), taper=(0.3, 0.12), loose=0.010, pinch=0.3, near=0.45, crowd=1.15, shades=(0.93, 1.03, 1.13))
    combed = [q for q in h.pieces if getattr(q, "braided", False)]
    hang = h.hang(t.chains)
    near = h.hang([p.braid_chain], blend=0.09)
    head = p.only("Head")
    size = len(p.sk.names)
    fixed = np.concatenate([head, np.zeros(size - len(head))]) if len(head) < size else head
    plaited = [id(q) for q in combed]
    below = h.eye[1] - 0.06

    def bind(piece):
        if id(piece) in plaited:
            return near(piece)
        if piece.v[:, 1].min() > below:
            return np.tile(fixed, (len(piece.v), 1))
        return hang(piece)

    h.add(bind)
    h.chains = [*t.chains, p.braid_chain]


def braid(p, h, knot):
    """Three thick strands laid over each other, down over shoulder and breast to the hip, held by a carved clasp above a loose tassel."""
    shoulder, body = p.joint["RightUpperArm"], p.body
    ways = [knot + (0.004, 0.022, -0.002), knot + (-0.008, -0.045, 0.012), (-0.122, p.y("neck-0.030"), 0.004), (-0.136, p.y("neck-0.075"), 0.085), (-0.142, p.y("bust+0.075"), 0.170), (-0.156, p.y("bust-0.02"), 0.195), (-0.160, p.y("under-0.05"), 0.185), (-0.164, p.y("waist+0.035"), 0.172), (-0.168, p.y("waist-0.022"), 0.170)]
    line = catmull(np.array(ways), 60)
    half = 0.044
    for _ in range(3):
        spots, normals, _ = body.nearest(line)
        short = half * 0.86 + 0.004 - ((line - spots) * normals).sum(1)
        keep = smoothstep(5, 12, np.arange(60))
        line = line + normals * (np.maximum(short, 0) * keep)[:, None]
        line[1:-1] = (line[:-2] + line[2:] + 2 * line[1:-1]) / 4
    line = catmull(line, 150)
    s = np.linspace(0, 1, 150)
    t = unit(np.gradient(line, axis=0))
    spots, normals, _ = body.nearest(line)
    # The braid is broad where one sees it: its back lies on the body.
    away = unit(line - p.spine(p.y("bust")) * (0, 0, 1) - np.stack([line[:, 0] * 0.55, line[:, 1], line[:, 1] * 0], 1))
    out = unit(lerp(away, normals, 0.35 * smoothstep(0.25, 0.4, s)[:, None]))
    for _ in range(12):
        out[1:-1] = out[:-2] + out[2:] + out[1:-1]
        out = unit(out)
    side = unit(np.cross(t, out))
    up = np.cross(side, t)
    wide = half * np.interp(s, [0, 0.06, 0.2, 0.8, 1.0], [0.80, 0.98, 1.08, 0.88, 0.62])
    turns = 4.6
    chain = h.chain("Braid", catmull(line[8:], 9))
    p.braid_chain = chain
    r = h.random
    for k in range(3):
        a = 2 * math.pi * (s * turns + k / 3)
        x, y = np.sin(a), np.sin(2 * a)
        center = line + side * (x * wide * 0.60)[:, None] + up * (y * wide * 0.30)[:, None]
        way = unit(np.gradient(center, axis=0))
        across = unit(np.cross(way, up))
        lift = np.cross(across, way)
        # Each strand is a body with finer locks on its back.
        for i, (shift, high, size, shade) in enumerate(((0.0, 0.0, 1.0, 0.86), (-0.42, 0.26, 0.40, 1.04), (0.0, 0.36, 0.44, 1.12), (0.42, 0.26, 0.40, 1.0))):
            sag = shift * wide * 0.72
            q = center + across * sag[:, None] + lift * (high * wide * 0.62)[:, None]
            q[1:-1] += r.normal(size=(148, 3)) * 0.0006
            lock = h.lock(q, 1.0, flat=0.62 if i == 0 else 0.55, segments=74 if i == 0 else 66, sides=6 if i == 0 else 4, taper=(1.0, 0.01), tip=1.0, shade=shade, out=None, grow=0.01)
            h.pieces.remove(lock)
            c = surface.catmull(q, (74 if i == 0 else 66) + 1)
            ss = np.linspace(0, 1, len(c))
            tt = unit(np.gradient(c, axis=0))
            uu = np.stack([np.interp(ss, s, lift[:, j]) for j in range(3)], 1)
            ww = np.interp(ss, s, wide) * 1.06 * size
            sides = 6 if i == 0 else 4
            piece = sweep(c, surface.circle(sides, 0.5, 0.66), uu, scale=ww * (1 if i == 0 else 1.0), material="plain", surface="Hair")
            aa = np.interp(ss, s, a)
            # Dark where a strand dives below the others, bright on its back.
            top = 0.5 + 0.5 * np.cos(2 * aa - math.pi / 2)
            tone = lerp(h.root, h.color, (0.25 + 0.75 * top)[:, None])
            tone = lerp(tone, h.tip, (0.55 * top ** 2)[:, None]) * shade * (1 + 0.05 * r.normal())
            around = np.tile(0.84 + 0.28 * np.maximum(np.sin(np.arange(sides) / sides * 2 * math.pi), 0), len(c))
            piece.looks["colors"] = np.clip(np.concatenate([np.repeat(tone, sides, 0) * around[:, None], tone[:1], tone[-1:]]), 0, 1)
            piece.path, piece.braided = c, True
            h.pieces.append(piece)
    # The clasp and the tassel.
    end, way, n, x = line[-1], t[-1], up[-1], side[-1]
    frame = np.stack([x, -way, np.cross(x, -way)], 1)
    w = h.hang([chain], blend=0.09)
    size = wide[-1]
    clasp = surface.lathe([(size * 0.80, 0.022), (size * 1.0, 0.020), (size * 1.0, 0.014), (size * 0.88, 0.010), (size * 0.90, -0.010), (size * 1.0, -0.014), (size * 1.0, -0.020), (size * 0.80, -0.022)], 20, material="gold", color="#a87c48", wear=0.7, dirt=1.0)
    knobs = [g.stud(0.0042, sides=6, material="gold", color="#c79a5c").moved(np.stack([np.cross((0, 1.0, 0), d), (0, 1.0, 0), d], 1), d * size * 0.9) for d in (np.array([math.sin(a), 0, math.cos(a)]) for a in np.linspace(0, 2 * math.pi, 9, endpoint=False))]
    for piece in (clasp, *knobs):
        q = piece.moved(frame, end)
        q.w = w(q)
        p.add(q)
    for k in range(26):
        a, far = r.uniform(0, 2 * math.pi), math.sqrt(r.uniform(0.05, 1)) * size * 0.75
        d = x * math.cos(a) + n * math.sin(a)
        long = r.uniform(0.12, 0.18)
        fall = unit(way * 0.3 + (0, -1.0, 0.10))
        q = np.array([end - way * 0.012 + d * far, end + fall * long * 0.25 + d * far * 1.35, end + fall * long * 0.6 + d * far * 1.6, end + fall * long + d * far * 1.0])
        lock = h.lock(q, r.uniform(0.012, 0.020), flat=0.55, segments=9, sides=4, wave=0.004, waves=1.4, taper=(0.7, 0.2), shade=r.uniform(0.85, 1.15))
        lock.braided = True


# The horn. It is made with the mouthpiece toward +Y and both ends curving toward +Z; the fist holds its middle.

horn_line = np.array([(-0.205, 0.128), (-0.165, 0.070), (-0.105, 0.022), (-0.030, 0.0), (0.045, 0.003), (0.115, 0.024), (0.180, 0.060)])


def horn(p):
    """A war horn: pale streaked horn, a wide mouth and a mouthpiece mounted in engraved silver, and a strap to hang it from."""
    line = catmull(np.c_[np.zeros(len(horn_line)), horn_line], 34)
    s = np.linspace(0, 1, 34)
    size = np.interp(s, [0, 0.12, 0.3, 0.5, 0.75, 1.0], [0.054, 0.044, 0.034, 0.027, 0.0185, 0.0120])
    pieces = [sweep(line, surface.circle(18, 1.0), (1, 0, 0), scale=size, caps=False, material="bone", color="#8a7350", color2="#dfcda2", fade=(0.95, 0.25), contrast=1.1, wear=0.5, dirt=0.8)]
    t = unit(np.gradient(line, axis=0))

    def ring(at, profile, sides=20, **looks):
        """Something turned around the horn at a place along it. The profile is (radius, meters toward the mouthpiece)."""
        o = np.array([np.interp(at, s, line[:, k]) for k in range(3)])
        d = unit(np.array([np.interp(at, s, t[:, k]) for k in range(3)]))
        x = np.array([1.0, 0, 0])
        pieces.append(surface.lathe(profile, sides, **looks).moved(np.stack([x, d, np.cross(x, d)], 1), o))
        return o, d

    metal = dict(material="steel", color="#aeb0b6", wear=0.6, dirt=1.0)
    # The mouth: a broad silver band outside, dark inside.
    ring(0.0, [(0.0575, 0.052), (0.0585, 0.048), (0.0560, 0.044), (0.0590, 0.012), (0.0625, 0.008), (0.0635, -0.002), (0.0600, -0.006), (0.0540, -0.002)], 26, **metal)
    ring(0.0, [(0.0545, -0.004), (0.0480, 0.030), (0.0320, 0.075), (0.0, 0.082)], 20, material="bone", color="#5a432a", dirt=1.0)
    pieces[-1].flip()
    for k in range(9):
        a = 2 * math.pi * k / 9
        o, d = line[0], t[0]
        x = np.array([1.0, 0, 0])
        z = np.cross(x, d)
        out = x * math.sin(a) + z * math.cos(a)
        side = np.cross(d, out)
        curl = np.array([o + d * (0.028 + 0.013 * math.sin(b)) + unit(out + side * 0.30 * math.cos(b) * 0.7) * 0.0590 for b in np.linspace(0, 2 * math.pi, 12, endpoint=False)])
        pieces.append(sweep(curl, surface.circle(5, 0.0022), out, closed=True, material="steel", color="#d0d2d8", wear=0.4))
    ring(0.90, [(0.0145, -0.026), (0.0175, -0.024), (0.0175, -0.020), (0.0155, -0.016), (0.0150, 0.010), (0.0170, 0.014), (0.0150, 0.020), (0.0125, 0.024)], 16, **metal)
    ring(1.0, [(0.0115, -0.012), (0.0105, 0.004), (0.0150, 0.014), (0.0165, 0.020), (0.0140, 0.023), (0.0060, 0.018), (0.0, 0.012)], 16, **metal)
    straps = []
    for at, r in ((0.27, 0.0365), (0.74, 0.0195)):
        o, d = ring(at, [(r - 0.003, -0.012), (r + 0.004, -0.011), (r + 0.0045, 0.011), (r - 0.003, 0.012)], 18, material="leather", color=light, wear=0.9)
        straps.append((o, r))
        for a in (0.7, 2.1, 4.2, 5.6):
            x = np.array([1.0, 0, 0])
            out = x * math.sin(a) + np.cross(x, d) * math.cos(a)
            pieces.append(g.stud(0.0042, sides=6, material="steel", color=silver).moved(np.stack([np.cross(d, out), d, out], 1), o + out * (r + 0.004)))
    g.hold(p, pieces)
    # The strap hangs from both bands on bones of its own.
    i = p.sk.names.index("WeaponR")
    turn, place = p.sk.shaped_rotation(i), p.sk.shaped[i]
    (a, ra), (b, rb) = straps
    low = lambda o, r: o + np.array([0, 0, -r - 0.004])
    way = catmull(np.array([low(a, ra), lerp(low(a, ra), low(b, rb), 0.18) + (0, 0, -0.062), lerp(low(a, ra), low(b, rb), 0.5) + (0, 0, -0.105), lerp(low(a, ra), low(b, rb), 0.82) + (0, 0, -0.066), low(b, rb)]), 26)
    band = sweep(way, surface.strap_profile(0.016, 0.004), unit(way - way.mean(0) + (0, 0, 0.02)), material="leather", color=dark, wear=0.8)
    p.in_bone(band, "WeaponR", surface="Weapon")


beats = {"Strike": 1.30, "Cheer": 0.70}
# Expressions that belong to a clip: from, to (seconds), name, amount.
faces = {"Strike": ((0.42, 1.0, "Blow", 1.0), (1.15, 1.9, "Anger", 0.6), (1.2, 1.7, "Open", 0.7)), "Charm": ((0.2, 1.3, "Smile", 0.6), (1.45, 1.95, "Round", 0.9), (2.05, 2.45, "Wink", 1.0), (2.0, 3.0, "Smile", 0.7)), "Greet": ((0.2, 1.8, "Smile", 0.8),), "Cheer": ((0.35, 0.95, "Blow", 1.0), (1.1, 2.1, "Smile", 0.9)), "Talk": ((2.7, 3.9, "Smile", 0.7),), "Pet": ((0.3, 2.8, "Smile", 0.7),)}


def acts(p, libraries):
    """How she moves: long relaxed strides, a hand always near her tiger, and quick as an animal when it counts."""
    from act import Clips, I, Keys, breathe, change
    from moves import firm, fist, pivot, respace, strut, turn_about, wave

    c = Clips(p, libraries)
    who = firm(c.actor)
    H = who.tall
    rest = who.rest_pose()
    # The mouthpiece in the space of the fist, and the way it looks.
    end = catmull(np.c_[np.zeros(len(horn_line)), horn_line], 34)[-2:]
    tip_way = unit(end[1] - end[0])
    tip = end[1] + tip_way * 0.021

    def to_lips(pose, rise=-0.15, roll=16.0, away=0.0, pole=(-0.75, -0.7, 0.25)):
        """The horn at her mouth in a pose: the fist that holds it is placed so that the mouthpiece lies on the lips and the mouth of the horn turns up. Rise says how far it points above (or below) the horizon."""
        D, root = who.solve(pose)
        head = I["Head"]
        mouth = who.spots(D, root)[head] + D[head] @ (p.mouth - p.sk.shaped[head])
        ahead = unit(unit((D[head] @ np.array([0, 0, 1.0])) * (1, 0, 1)) + (0, rise, 0))
        up = turn_about(ahead, roll) @ unit(np.array([0, 1.0, 0]) - ahead * ahead[1])
        along = -tip_way[1] * ahead - tip_way[2] * up
        edge = -tip_way[2] * ahead + tip_way[1] * up
        frame = np.stack([np.cross(along, edge), along, edge], 1)
        spot = mouth + ahead * (away - 0.008) - frame @ tip
        return change({k: v for k, v in pose.items() if k != "right"}, right=fist(who, "Right", spot / H, along, edge, pole=pole, on="world"), weapon_r=(0, 0, 0))

    hip = dict(at=(0.123, 0.572, -0.022), pole=(1, 0.12, -0.45), fingers=(-0.42, -0.5, 0.76), thumb=(-0.75, 0.3, -0.45), grip=0.22, thumb_grip=0.4, on="hips")
    low_horn = dict(at=(-0.178, 0.487, 0.020), pole=(-0.6, 0.1, -1), fingers=(-0.10, -1, 0.12), thumb=(0.22, 0.12, 1), grip=1.0, on="chest")
    stand = change(rest, hips=(0.014, -0.010, 0), turn=(-7, -1, -4), spine=(4, -4, 6), look=(1, -2, -7), shoulders=(4, 1), left=hip, right=low_horn, weapon_r=(150, 0, 0),
                   left_foot=dict(at=(0.092, -0.008), yaw=16), right_foot=dict(at=(-0.098, 0.034), yaw=-24))

    def idle(t, q):
        q = breathe(q, t, 5, 1.4, 0.8)
        a = wave(t, 5)
        look, hips, turn, spine = q["look"], q["hips"], q["turn"], q["spine"]
        return change(q, hips=(hips[0] + 0.009 * a, hips[1], hips[2]), turn=(turn[0], turn[1], turn[2] - 1.4 * a), spine=(spine[0], spine[1], spine[2] + 1.6 * a), look=(look[0] + 9 * wave(t, 5, 0.3), look[1] + 2.5 * wave(t, 5, 0.55), look[2] - 2 * a))

    c.add("Idle", 5, stand, tune=idle)

    # Low like a cat about to leap: the horn ready before the chest, the other hand holds the tiger back.
    ready = change(rest, hips=(0.0, -0.075, 0.005), turn=(-24, 10, 0), spine=(-8, 12, 0), look=(2, 2, -2), shoulders=(4, 4),
                   right=dict(at=(-0.105, 0.640, 0.185), pole=(-0.9, -0.7, -0.2), fingers=(0.55, 0.55, 0.62), thumb=(0.35, 0.40, -0.65), grip=1.0, on="chest"), weapon_r=(0, 0, 0),
                   left=dict(at=(0.225, 0.560, 0.185), pole=(0.9, -0.3, -0.6), fingers=(0.35, 0.10, 0.93), thumb=(-0.80, 0.25, 0.35), grip=0.12, on="chest"),
                   left_foot=dict(at=(0.090, 0.140), yaw=4, pitch=0, lift=0.0), right_foot=dict(at=(-0.085, -0.120), yaw=-46, pitch=8, lift=0.0))
    c.add("Ready", 2.4, ready, tune=lambda t, q: change(breathe(q, t, 2.4, 1.8, 0.9), left=dict(at=(0.225 + 0.006 * wave(t, 2.4, 0.1), 0.560 + 0.010 * wave(t, 2.4), 0.185))))

    swing = lambda length: lambda t, q: change(q, weapon_r=(150, 6 * wave(t, length, 0.1), 0))
    walk = dict(hips=(0, 0, 0), turn=(0, 0, 0), spine=(0, -4, 0), look=(0, -2, 0), shoulders=(0, 0))
    c.add("Walk", 32 / 30, walk, base="Walk_Loop", base_time=lambda t: t * 1.3333 / (32 / 30), tune=strut(32 / 30, 8, 6, 6, 0.014, line=0.45, more=swing(32 / 30)))
    pace = 21 / 30
    run = dict(hips=(0, 0, 0), turn=(0, 0, 0), spine=(0, -3, 0), look=(0, -3, 0), shoulders=(0, 0))
    c.add("Run", pace, run, base="Jog_Fwd_Loop", base_time=lambda t: t * 0.9333 / pace, tune=strut(pace, 6, 4, 5, 0.007, line=0.6, more=swing(pace)))

    # She talks with the free hand; now and then it strokes the braid or points with the horn.
    loose = change(stand, left=respace(who, stand, "Left", "chest", point=0.0), right=dict(point=0.0))
    offer = change(loose, spine=(0, -3, 5), look=(4, 0, -6), left=dict(at=(0.185, 0.605, 0.180), pole=(0.8, -0.9, -0.3), fingers=(0.30, 0.05, 0.95), thumb=(0.85, 0.45, -0.3), grip=0.18))
    turned = change(offer, spine=(-4, -3, 6), look=(8, -1, -9), left=dict(at=(0.215, 0.640, 0.155), fingers=(0.50, 0.25, 0.80), thumb=(0.75, 0.55, -0.55)))
    beast = change(loose, hips=(0.018, -0.014, 0.004), spine=(-6, 2, 7), look=(-26, 9, -6), left=dict(at=(0.205, 0.660, 0.165), pole=(0.8, -0.8, -0.3), fingers=(0.10, 0.75, 0.65), thumb=(-0.75, 0.35, -0.30), grip=0.45),
                   right=dict(at=(-0.225, 0.555, 0.075), pole=(-0.8, -0.1, -0.8), fingers=(-0.30, -0.75, 0.55), thumb=(0.25, 0.55, 0.80)))
    claws = change(beast, look=(-12, 4, -8), left=dict(at=(0.185, 0.625, 0.215), fingers=(0.0, 0.45, 0.90), thumb=(-0.80, 0.30, -0.20), grip=0.62))
    laugh = change(loose, hips=(0.016, -0.014, 0.0), spine=(4, -9, 6), look=(5, -10, -10), shoulders=(5, 4), left=dict(at=(0.110, 0.690, 0.150), pole=(1, -0.7, 0.0), fingers=(-0.85, 0.35, -0.1), thumb=(0.30, 0.90, 0.15), grip=0.25))
    shake = change(laugh, spine=(4, -6, 6), look=(4, -7, -9))
    talk = Keys([(0, offer, "flow"), (0.6, turned, "flow"), (1.1, offer, "flow"), (1.7, beast, "flow"), (2.1, claws, "flow"), (2.45, change(claws, left=dict(at=(0.185, 0.605, 0.225))), "flow"), (3.05, laugh, "flow"), (3.3, shake, "flow"), (3.55, laugh, "flow"), (3.8, shake, "flow"), (5, offer, "flow")], loop=True)
    c.add("Talk", 5, talk, tune=lambda t, q: breathe(q, t, 2.5, 0.7, 0.3))

    # A wide wave with the open hand.
    raised = change(loose, hips=(0.016, -0.008, 0.002), spine=(2, -5, 8), look=(3, -3, -10), left=dict(at=(0.225, 0.900, 0.085), pole=(1, -0.6, -0.1), fingers=(0.05, 1, 0.08), thumb=(-1, 0.05, 0.10), grip=0.08))
    away = change(raised, spine=(2, -5, 5), left=dict(at=(0.262, 0.885, 0.080), fingers=(0.42, 0.90, 0.08), thumb=(-0.9, 0.42, 0.10)))
    rising = change(loose, left=dict(at=(0.215, 0.690, 0.165), pole=(0.9, -0.7, -0.3), fingers=(0.10, 0.45, 0.88), thumb=(-0.80, 0.45, -0.20), grip=0.2))
    c.add("Greet", 2.1, Keys([(0, loose), (0.24, rising, "flow"), (0.50, raised, "flow"), (0.70, away, "flow"), (0.92, raised, "flow"), (1.14, away, "flow"), (1.36, raised, "flow"), (1.68, rising, "flow"), (2.1, loose)]))

    # Her hand glides down the braid, then a kiss is blown from the palm, and a wink goes after it.
    sway = change(loose, hips=(0.026, -0.016, 0.0), turn=(-10, 0, -6), spine=(4, 0, 9))
    grasp = change(sway, look=(-10, 7, -12), left=dict(at=(-0.012, 0.748, 0.158), pole=(0.9, -0.8, 0.2), fingers=(-0.92, 0.30, -0.10), thumb=(0.20, 0.80, 0.30), grip=0.55))
    glide = change(grasp, look=(-12, 12, -13), left=dict(at=(-0.008, 0.640, 0.182), fingers=(-0.95, -0.05, 0.05), thumb=(0.05, 0.95, 0.25)))
    kiss = change(sway, look=(2, 2, -9), left=dict(at=(0.058, 0.806, 0.132), pole=(0.9, -1, 0.15), fingers=(-0.55, 0.82, -0.12), thumb=(0.82, 0.55, 0.05), grip=0.22, thumb_grip=0.3))
    palm = change(sway, hips=(0.022, -0.014, 0.010), spine=(2, 4, 7), look=(1, 1, -8), left=dict(at=(0.085, 0.770, 0.215), pole=(0.9, -1, 0.0), fingers=(-0.15, 0.15, 0.97), thumb=(0.95, 0.10, 0.10), grip=0.05))
    sent = change(palm, spine=(0, 1, 7), look=(0, -2, -11), left=dict(at=(0.150, 0.765, 0.265), fingers=(0.10, 0.20, 0.97), thumb=(0.95, 0.15, -0.05)))
    c.add("Charm", 3.2, Keys([(0, loose), (0.42, grasp, "flow"), (0.90, glide, "flow"), (1.38, kiss, "flow"), (1.58, change(kiss, left=dict(at=(0.056, 0.803, 0.126))), "flow"), (1.88, palm, "flow"), (2.14, sent, "flow"), (2.50, change(sent, look=(0, -1, -13)), "flow"), (3.2, loose)]))

    # The horn sounds, then the arm flies out: there. The tiger knows.
    draw = to_lips(change(ready, hips=(-0.004, -0.050, -0.014), turn=(-18, 0, 0), spine=(-4, -4, 0), look=(-2, -4, 0), left=dict(at=(0.215, 0.510, 0.060), pole=(0.9, 0.0, -1), fingers=(0.2, -0.9, 0.3), thumb=(-0.6, 0.0, 0.8), grip=0.5)))
    sound = to_lips(change(ready, hips=(-0.002, -0.030, 0.0), turn=(-12, -6, 0), spine=(-2, -10, 0), look=(0, -8, 0), shoulders=(6, 8), left=dict(at=(0.240, 0.500, -0.005), pole=(0.7, 0.2, -1), fingers=(0.35, -0.9, -0.1), thumb=(-0.5, 0.0, 0.85), grip=0.9)))
    swell = to_lips(change(sound, hips=(-0.002, -0.022, 0.004), spine=(-2, -13, 0), look=(0, -10, 0)))
    leave = change(ready, hips=(-0.004, -0.050, -0.020), turn=(-32, 0, 0), spine=(-16, 2, 0), look=(0, 0, 0), right=dict(at=(-0.130, 0.700, 0.165), pole=(-0.9, -0.8, -0.1), fingers=(0.35, 0.60, 0.70), thumb=(0.50, 0.45, -0.60)),
                   left=dict(at=(0.170, 0.760, 0.030), pole=(1, 0.1, -0.6), fingers=(-0.20, 0.75, 0.55), thumb=(-0.85, -0.05, 0.10), grip=0.6, point=0.0))
    there = change(ready, hips=(0.004, -0.080, 0.050), turn=(-42, 8, 0), spine=(-18, 8, 0), look=(0, 0, 0), shoulders=(8, 0),
                   left=dict(at=(0.012, 0.815, 0.425), pole=(0.9, -0.5, 0.1), fingers=(0.0, 0.03, 1), thumb=(-0.75, 0.65, 0.0), grip=0.85, point=1.0, on="world"),
                   right=dict(at=(-0.215, 0.520, -0.045), pole=(-0.6, 0.2, -1), fingers=(-0.20, -0.85, -0.10), thumb=(0.30, -0.05, 0.95)), weapon_r=(120, 0, 0), left_foot=dict(at=(0.092, 0.205), yaw=2, pitch=0, lift=0.0), right_foot=pivot(who, "Right", ready["right_foot"], -36, pitch=24))
    stay = change(there, hips=(0.004, -0.076, 0.044), left=dict(at=(0.014, 0.808, 0.417)))
    leave["left"] = respace(who, leave, "Left", "world", point=0.4)
    there["left"] = {**there["left"]}
    stay["left"] = {**stay["left"]}
    step = change(there, hips=(0.0, -0.062, 0.015), turn=(-36, 5, 0), left=dict(at=(0.075, 0.830, 0.300), pole=(1, -0.2, -0.2), fingers=(-0.05, 0.25, 0.97), thumb=(-0.85, 0.45, 0.0), grip=0.7, point=0.8), left_foot=dict(at=(0.091, 0.175), pitch=-6, lift=0.030), right_foot=pivot(who, "Right", ready["right_foot"], -40, pitch=16))
    world = lambda q: {**q, "left": respace(who, q, "Left", "world", point=q["left"].get("point", 0.0)), "right": respace(who, q, "Right", "world")}
    begin = {**world(ready), "weapon_r": (0, 0, 0)}
    back = change(world(change(ready, hips=(0.002, -0.070, 0.020))), left_foot=dict(at=(0.091, 0.170), lift=0.024))
    c.add("Strike", 2.3, Keys([(0, begin), (0.34, world(draw), "flow"), (0.52, world(sound), "flow"), (0.90, world(swell), "flow"), (1.08, world(leave), "flow"), (1.20, world(step), "flow"), (1.30, world(there), "snap"), (1.42, world(stay), "flow"), (1.72, change(world(stay), hips=(0.004, -0.078, 0.046))), (2.02, back, "flow"), (2.3, begin)]))

    # The horn once more, for joy, then both arms up.
    call = to_lips(change(loose, hips=(0.0, -0.006, 0.0), turn=(0, -4, 0), spine=(0, -8, 0), look=(0, -8, 0), left=dict(at=(0.215, 0.520, 0.040), pole=(0.8, 0.0, -1), fingers=(0.2, -0.95, 0.1), thumb=(-0.5, 0.0, 0.85), grip=0.9)))
    call_long = to_lips(change(call, spine=(0, -11, 0), look=(0, -10, 0)))
    up = change(loose, hips=(0.0, 0.008, 0.004), turn=(0, -3, 0), spine=(0, -9, 0), look=(0, -11, 0), shoulders=(10, 10), left=dict(at=(0.215, 0.980, 0.050), pole=(1, -0.3, 0.1), fingers=(0.05, 1, 0.05), thumb=(-1, 0.0, 0.1), grip=0.9),
                right=dict(at=(-0.215, 0.975, 0.050), pole=(-1, -0.3, 0.1), fingers=(-0.05, 1, 0.05), thumb=(1, 0.05, -0.1)), weapon_r=(40, 0, 0), left_foot=dict(pitch=12), right_foot=dict(pitch=12))
    dip = change(up, hips=(0.0, -0.022, 0.0), spine=(0, -4, 0), left=dict(at=(0.225, 0.900, 0.070)), right=dict(at=(-0.225, 0.895, 0.070)), left_foot=dict(pitch=0), right_foot=dict(pitch=0))
    chest = lambda q: {**q, "right": respace(who, q, "Right", "chest")}
    plain = change(loose, left_foot=dict(pitch=0), right_foot=dict(pitch=0))
    lift = change(plain, right=dict(at=(-0.165, 0.590, 0.175), pole=(-0.8, -0.5, -0.6), fingers=(0.20, -0.10, 0.97), thumb=(0.29, 0.92, 0.03)), weapon_r=(75, 0, 0), left=respace(who, plain, "Left", "chest"))
    c.add("Cheer", 2.4, Keys([(0, plain), (0.18, lift, "flow"), (0.38, chest(call), "flow"), (0.50, chest(call_long), "flow"), (0.86, chest(call_long), "flow"), (1.16, up, "flow"), (1.38, dip, "flow"), (1.60, up, "flow"), (2.0, change(dip, left=rising["left"], right=dict(at=(-0.200, 0.680, 0.150), fingers=(-0.05, 0.35, 0.93), thumb=(0.80, 0.55, -0.1))), "flow"), (2.4, plain)]))

    # A hand on the head of the tiger, which stands at her left and is as high as her hips.
    calm = change(loose, hips=(0.010, -0.014, 0.0), turn=(8, 2, 0), spine=(8, 5, -5), look=(30, 14, 0), left=dict(at=(0.255, 0.560, 0.130), pole=(0.8, 0.2, -0.9), fingers=(0.10, -0.28, 0.95), thumb=(-0.95, 0.0, 0.10), grip=0.14, on="world"))
    c.add("Pet", 3, calm, tune=lambda t, q: change(breathe(q, t, 3, 1.0, 0.5), look=(30 + 3 * wave(t, 3, 0.2), 14 + 2 * wave(t, 3), 0), left=dict(at=(0.255 + 0.006 * wave(t, 3, 0.25, 2), 0.560 + 0.008 * wave(t, 3, 0.0, 2), 0.130 + 0.040 * wave(t, 3, 0.25, 2)))))
    p.clips = c
