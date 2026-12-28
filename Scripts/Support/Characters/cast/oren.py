"""Oren, the ranger chieftain: long brown hair and green war paint, a fur mantle with the skull of a stag, a ragged green cloak and kilt, and a longbow as tall as himself."""
import math

import numpy as np

import garments as g
import surface
import tresses
from cast import soldier
from cast.aurelia import briefs
from cast.hadric import beard, guards
from decals import Decal
from fitting import fluff, follow, fringe, thinned, tuck
from skin import curve_distance, source_joint
from surface import catmull, lerp, smoothstep, sweep, unit

hide, dark, tan, rust = "#59301b", "#341d0f", "#67391e", "#6a3019"
moss, straw, brass, paint = "#35452a", "#645f2d", "#bf8e38", "#3f6d3a"


# The skin.

def short_beard(painter):
    """The roots of the beard, painted as fine strokes: thick on lip and chin, thin on the jaw."""
    x, y, z, eye = painter.ax, painter.y, painter.z, painter.eye
    n = painter.noise
    source = painter.c.source
    upper, lower = (source.vertices[source.vertices_of(f"helper-{k}-teeth"), 1] for k in ("upper", "lower"))
    line = (upper.min() + lower.max()) / 2
    grain = np.abs(np.sin(x * 88 + 3.0 * np.sin(y * 21) + 2.0 * n(np.stack([x * 6, y * 6, z * 6], 1))))
    lip = smoothstep(0.36, 0.26, x) * smoothstep(line + 0.075, line + 0.125, y + 0.10 * x) * smoothstep(line + 0.29, line + 0.21, y + 0.20 * x)
    beside = smoothstep(0.075, 0.03, np.abs(x - 0.335)) * smoothstep(line - 0.42, line - 0.28, y) * smoothstep(line + 0.18, line + 0.08, y)
    chin = smoothstep(0.40, 0.26, x) * smoothstep(line - 0.13, line - 0.21, y)
    thick = np.maximum(np.maximum(lip, beside), chin) * painter.front
    painter.tint(thick * (0.62 + 0.38 * grain), "#2a1a11")


def war_paint(painter):
    """A green stroke under each eye and two bands around each upper arm, laid on with the fingers."""
    n = painter.noise
    x, y, eye = painter.ax, painter.y, painter.eye
    d, along = curve_distance(x, y, [(eye[0] - 0.07, eye[1] - 0.21), (eye[0] + 0.12, eye[1] - 0.38), (eye[0] + 0.27, eye[1] - 0.66)])
    streaks = n(np.stack([x * 26 + y * 13, x * 5 - y * 9, painter.z * 2], 1))
    wide = 0.105 * lerp(1.0, 0.72, along) + 0.022 * streaks
    stroke = smoothstep(0.02, -0.02, d - wide) * (0.80 + 0.2 * smoothstep(-0.5, 0.3, streaks)) * smoothstep(1.02, 0.86, along + 0.10 * streaks)
    painter.tint(stroke * painter.front * 0.92, paint)
    a, b = (source_joint(painter.c.source, f"joint-l-{k}") for k in ("shoulder", "elbow"))
    q = np.stack([x, y, painter.z], 1) - a
    axis = b - a
    t = q @ axis / (axis @ axis)
    source = painter.c.source
    arm = sum(painter.c.of(source.weights[:, source.bones.index(k)]) for k in ("upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r"))
    off = q - t[:, None] * axis
    slant = 0.05 * off[:, 2]
    ragged = 0.014 * n(np.stack([x * 14, y * 14, painter.z * 14], 1)) + 0.008 * n(np.stack([x * 40, y * 40, painter.z * 40], 1))
    for low, high in ((0.50, 0.615), (0.735, 0.85)):
        s = t + slant + ragged
        band = smoothstep(low - 0.008, low + 0.008, s) * smoothstep(high + 0.008, high - 0.008, s)
        painter.tint(band * smoothstep(0.5, 0.9, arm) * 0.88, paint)


def make(source, aim):
    p = soldier.body(source, aim, "oren",
                     dict(muscle=0.80, weight=0.46, height=0.56, proportions=0.95, age=0.34, details={
                         "torso/torso-vshape": 0.45, "torso/torso-scale-horiz": 0.35, "torso/torso-scale-depth": 0.15, "torso/measure-shoulder-dist": 0.35, "arms/upperarm-muscle": 0.7, "arms/upperarm-shoulder-muscle": 0.5, "arms/lowerarm-muscle": 0.7,
                         "hands/hand-scale": 0.25, "chin/chin-jaw-drop": 0.25, "chin/chin-width": 0.35, "chin/chin-prominent": 0.2, "head/head-square": 0.2, "neck/neck-scale-horiz": 0.35, "nose/nose-width2": 0.1, "nose/nose-hump": 0.12, "nose/nose-scale-vert": 0.15, "nose/nose-point-width": 0.2,
                         "cheek/cheek-bones": 0.55, "cheek/cheek-volume": -0.25, "eyes/eye-scale": 0.95, "eyes/eye-height2": 0.45, "eyes/eye-eyefold-angle": 0.2, "eyebrows/eyebrows-trans": -0.1, "eyebrows/eyebrows-angle": -0.35, "mouth/mouth-scale-horiz": 0.15}),
                     dict(skin="#c58c60", muscle=0.85, muscle_parts=("limbs", "collar", "chest"), cavity=0.75, roughness=0.56, shade="#84492b", stubble=1.0, stubble_color="#43291b", blush=0.2, nose=0.25, lips="#ad6a52", lips_amount=0.5,
                          brow=dict(color="#2b1810", width=0.20, line=[(-0.66, 0.52), (-0.2, 0.68), (0.35, 0.80), (0.98, 0.56)]), layers=[short_beard, war_paint]),
                     eyes="#6b4526", head=1.12, hands=1.12, feet=1.05, sole=0.022, seed=8, tall=1.88)
    p.own_expressions = {"Wink": {"eye-left-closure": 1.12, "mouth-corner-puller": 0.7}}
    p.eye_bones()
    p.weapon_bones()
    thinned(p, briefs(p, dark, front=0.07, side=0.09, back=0.11, material="leather"), 0.3)
    worn = jerkin(p)
    kilt(p)
    boots(p)
    guards(p, start=0.42, end=0.93, color=hide, edge=dark, cord="#8a5a30", offset=0.010, rows=6, angles=(20, 58))
    for side, sign in g.sides:
        for t, high, seed in ((0.34, 0.066, 1), (0.95, 0.042, 2)):
            ring, out, w = ring_of(p, side, "LowerArm", t, 0.012)
            axis = unit(p.joint[side + "Hand"] - p.joint[side + "LowerArm"])
            fluff(p, ring, out, w, height=high, core=0.016, length=0.044, width=0.0110, step=0.0125, rows=4, soft=0.45, color="#84694a", tip="#d2bd93", root="#42301d", seed=seed + (sign > 0) * 4, up=-axis, sag=0.45, wild=0.34, sides=3)
    belt(p)
    baldric(p, worn)
    cloak(p)
    mantle(p)
    stag(p)
    quiver(p)
    p.loose_below = p.y("chin")
    mane(p)
    beard(p, count=205, region=whiskers, tones=("#26170f", "#38220f", "#4c2f1d"), below=None, size=0.52, seed=5, sides=3, width=0.62, rise=0.45)
    bow(p)
    return p


def whiskers(x, y):
    """Where the beard is long enough to be seen as hair: on the lip, beside the mouth and on the chin."""
    lip = 0.002 < y < 0.022 and x < 0.040
    beside = 0.028 < x < 0.044 and -0.030 < y <= 0.004
    chin = y < -0.013 and x < 0.036 + 0.35 * max(-y - 0.02, 0)
    return lip or beside or chin


def ring_of(p, side, bone, t, lift, columns=30):
    """A ring around a limb: its places, outward directions and weights."""
    import rig
    body = p.limb_body(side, "arm" if "Arm" in bone else "leg")
    a, b = p.joint[side + bone], p.joint[rig.aims[side + bone]]
    path, front, across, angle, r = p.rings(body, np.stack([lerp(a, b, t - 0.02), lerp(a, b, t), lerp(a, b, t + 0.02)]), (0, 0, 1), columns, lift)
    out = front[1] * np.cos(angle)[:, None] + across[1] * np.sin(angle)[:, None]
    ring = path[1] + out * r[1][:, None]
    return ring, out, body.nearest(ring)[2]


# The clothes.

def jerkin(p):
    """A sleeveless jerkin of dark leather with a small collar, laced over chest and belly, wide above the belt."""
    v = p.v
    low, deep = p.y("hip+0.055"), p.y("pit-0.075")
    noise = surface.Noise(3)
    field = p.torso([(0, "neck-0.075"), (10, "neck-0.072"), (30, "neck-0.045"), (80, "neck-0.004"), (140, "neck+0.010"), (180, "neck+0.008"), (180, low), (0, low)])
    field = np.where(p.torso_share > 0.1, field, 1.0)
    sleeve = np.minimum(p.limb("LeftUpperArm", -0.7, 0.075, 0.05), p.limb("RightUpperArm", -0.7, 0.075, 0.05)) + noise(v * 30) * 0.006
    field = np.where(v[:, 1] > p.y("pit-0.03"), np.minimum(np.where(p.torso_share > 0.5, field, 1.0), np.where(v[:, 1] < p.y("neck-0.012"), sleeve, 1.0)), field)
    gap = lambda y: 0.040 * smoothstep(deep, p.y("neck-0.05"), y)
    field = np.maximum(field, np.where((v[:, 2] > p.joint["UpperChest"][2]) & (v[:, 1] > deep), gap(v[:, 1]) - np.abs(v[:, 0]), -1))
    fold = g.creases(p, 1.0, 7)

    def loose(q, n):
        y = q[:, 1]
        bag = np.interp(y, [low, low + 0.035, low + 0.065, low + 0.12, p.y("pit-0.12"), p.y("pit"), p.y("neck")], [0.1, 0.25, 1.0, 0.85, 0.35, 0.18, 0.08])
        return 0.009 + 0.026 * bag + fold(q, (0.8, 1.7, 0.9), 9) * np.interp(y, [low, low + 0.06, p.y("pit-0.10"), p.y("neck")], [0.008, 0.011, 0.006, 0.002])

    s = p.shell(field, offset=loose, smooth=4, least=0.005, material="leather", color=hide, wear=0.4, dirt=1.0, contrast=0.9, rough=0.62)
    tuck(p, field, 0.008)
    for loop in s.loops:
        if np.abs(loop["p"][:, 0]).mean() > 0.13:
            fringe(p, loop, length=0.013, every=0.006, width=0.004, seed=int(loop["p"][0, 0] > 0), material="leather", color=hide)
    p.trim(s, width=0.010, thick=0.007, every=0.012, select=lambda l: np.abs(l["p"][:, 0]).mean() < 0.12 and l["p"][:, 1].mean() > deep, material="leather", color=dark, wear=0.8)
    body = surface.Body(s.v, s.f, s.w)

    def ahead(x, y, lift=0.002):
        far = body.outer((x, y, p.spine(y)[2]), (0, 0, 1), 0.5)
        far = far if far is not None else p.body.outer((x, y, p.spine(y)[2]), (0, 0, 1), 0.5) + 0.01
        return np.array([x, y, p.spine(y)[2] + far + lift])

    # The two halves meet in a seam below the opening.
    seam = np.array([ahead(0.0, y, 0.0) for y in np.linspace(deep, low + 0.05, 26)])
    p.add(sweep(seam, surface.circle(5, 0.5) * (0.008, 0.006), (0, 0, 1), weights=body.nearest(seam)[2], material="leather", color="#241309", wear=0.2))
    for rows, half, size in ((np.linspace(p.y("neck-0.105"), deep + 0.004, 4), lambda y: gap(y) + 0.013, 0.05), (np.linspace(p.y("pit-0.175"), p.y("hip+0.165"), 5), lambda y: 0.019, 0.045)):
        left = np.array([ahead(half(y), y, 0.001) for y in rows])
        right = np.array([ahead(-half(y), y, 0.001) for y in rows])
        g.lacing(p, left, right, radius=0.0026, lift=0.003, color="#9a6636", tails=size, eyelets=dict(material="gold", color=brass))
    collar(p, body)
    thinned(p, s, 0.30)
    return body


def collar(p, below):
    """The collar, turned down, with two short points in front."""
    angles = np.radians(np.linspace(13, 347, 58))
    side = np.abs(np.degrees(np.where(angles > math.pi, angles - 2 * math.pi, angles)))
    ys = np.interp(side, [13, 30, 80, 140, 180], [p.y("neck-0.066"), p.y("neck-0.040"), p.y("neck+0.002"), p.y("neck+0.016"), p.y("neck+0.014")])
    out = np.stack([np.sin(angles), angles * 0, np.cos(angles)], 1)
    base = []
    for d, y in zip(out, ys):
        c = p.spine(y)
        base.append(c + d * ((p.body.outer(c, d, 0.4) or 0.07) + 0.010))
    base = np.array(base)
    base[1:-1] = (base[:-2] + base[2:] + 2 * base[1:-1]) / 4
    point = smoothstep(48, 14, side)
    rows = [base - out * 0.004, base + (0, 0.018, 0) + out * 0.003, base + (0, 0.025, 0) + out * 0.011, base + (0, 0.014, 0) + out * 0.022, base + np.outer(-0.006 - 0.012 * point, (0, 1, 0)) + out * 0.030, base + np.outer(-0.022 - 0.030 * point, (0, 1, 0)) + out * 0.036]
    grid = np.array(rows)
    for k in range(3, 6):
        spot, normal, _ = below.nearest(grid[k])
        short = np.maximum((0.008, 0.007, 0.006)[k - 3] - ((grid[k] - spot) * normal).sum(1), 0)
        grid[k] += normal * short[:, None]
    points = grid.reshape(-1, 3)
    count = len(angles)
    weights = np.tile(p.body.nearest(base)[2], (len(rows), 1))
    fit = np.stack([np.tile(np.linspace(0, 1, count), len(rows)), np.repeat(np.linspace(0, 1, len(rows)), count)], 1)
    piece = surface.Piece(points, surface.grid_faces(len(rows), count), weights, surface.grid_uv(len(rows), count) * (0.6, 0.08), fit, surface="Cloth", material="leather", color="#5d3620", wear=0.9)
    if (piece.normals()[4 * count:5 * count] * out).sum() < 0:
        piece.flip()
    p.add(piece)
    p.add(sweep(grid[-1], surface.circle(5, 0.5) * (0.007, 0.006), unit(out + (0, 0.6, 0)), weights=weights[:count], material="leather", color=dark, wear=0.9))


def tatters(depth, strips, seed, shape=None):
    """A hem torn into strips of uneven length, each cut off at a slant. Gives how much shorter it is for each place from 0 to 1."""
    r = np.random.default_rng(seed)
    edges = np.concatenate([[-0.01], (np.arange(1, strips) + r.uniform(-0.32, 0.32, strips - 1)) / strips, [1.01]])
    ends = depth * r.uniform(0.0, 0.62, strips)
    ends[1::2] *= 0.45
    slants = depth * r.uniform(0.25, 0.60, strips) * r.choice((-1, 1), strips)
    noise = surface.Noise(seed)

    def hem(u):
        u = np.asarray(u, float)
        k = np.clip(np.searchsorted(edges, u, "right") - 1, 0, strips - 1)
        x = (u - edges[k]) / (edges[k + 1] - edges[k])
        slant = np.where(slants[k] > 0, x, 1 - x) * np.abs(slants[k])
        nicks = np.abs(noise(np.stack([u * 61, u * 0, u * 0 + 2], 1))) * depth * 0.16
        return ends[k] + slant + nicks + (shape(u) if shape else 0)
    return hem


def kilt(p):
    """Four overlapping lengths of torn green cloth, and a pointed flap of red leather in front."""
    y = p.y("hip+0.078")
    body = p.limb_body("", "torso_legs")
    looks = dict(material="cloth", color=straw, color2=moss, fade=(0.0, 0.17), contrast=0.8, image="leather", span=0.45, wear=0.5, dirt=0.9)
    long = 0.47 * p.grown
    made = []
    for k, (name, angles, lift, seed) in enumerate((("KiltBR", (172, 283), 0.014, 5), ("KiltBL", (78, 188), 0.017, 6), ("KiltR", (-96, -4), 0.021, 11), ("KiltL", (4, 97), 0.021, 8))):
        path = g.around(p, y, lift, 96, body)
        made.append(g.panel(p, name, angles, y, long * (1.04 if k > 1 else 1.08), flare=1.34, columns=41, rows=13, chains=2, joints=3, folds=3.6, fold_depth=0.021, clear=0.036, out=0.06, hem=tatters(0.22, 6, seed), path=path, body=body, seed=seed, **looks))
    for piece in made:
        follow(p, piece, 0.74, (-0.05, 0.36))
    path = g.around(p, y, 0.030, 96, body)
    front = surface.join([surface.Piece(q.v, q.f, p.pad(q.w)) for q in made])
    front = surface.Body(front.v, front.f, front.w)
    flap = g.panel(p, "Flap", (-23, 23), y, 0.50 * p.grown, flare=1.0, columns=31, rows=16, chains=1, joints=4, folds=1.0, fold_depth=0.007, clear=0.010, out=0.03, path=path, body=front, seed=3,
                   hem=lambda u: 0.29 * np.abs(2 * u - 1) ** 0.85 + g.ragged(u, 0.085, 7, 4, 0.9), material="suede", color=rust, wear=0.6, dirt=0.9, contrast=0.9)
    follow(p, flap, 0.66, (-0.05, 0.42))


def boots(p):
    """High boots, deeply wrinkled at the ankles, laced in front, with cuffs of thick fur below the knees."""
    g.boots(p, top=0.80, offset=0.014, rows=34, columns=30, wrinkle=0.021, color="#4c2b18", material="leather", sole=0.022, heel_size=0.037, heel_tip=1.0, bulk=0.006, sole_color="#2b1a10", wear=0.9)
    shafts = [q for q in p.pieces if q.looks.get("color") == "#4c2b18"][-2:]
    for (side, sign), shaft in zip(g.sides, shafts):
        body = surface.Body(shaft.v, shaft.f, shaft.w)
        knee, ankle, ball = (p.joint[side + k] for k in ("LowerLeg", "Foot", "Toes"))
        ahead = unit((ball - ankle) * (1, 0, 1))
        across = np.cross((0, 1, 0), ahead)
        lines = {1: [], -1: []}
        for t in np.linspace(0.30, 0.90, 7):
            for s in (1, -1):
                d = unit(ahead + across * s * 0.42)
                c = lerp(knee, ankle, t)
                lines[s].append((c + d * (body.outer(c, d, 0.3) + 0.002), d))
        for t, up in ((0.18, 0.065), (0.42, 0.045)):
            for s in (1, -1):
                c = lerp(ankle, ball, t) + (0, -0.01, 0)
                d = unit(np.array([0, 1.0, 0]) + ahead * 0.55 + across * s * 0.42)
                lines[s].append((c + d * ((body.outer(c, d, 0.3) or up) + 0.002), d))
        cord(p, body, [q for q, _ in lines[1]], [q for q, _ in lines[-1]], "#a06c3c")
        for s in (1, -1):
            for q, d in lines[s]:
                spot, normal, w = (x[0] for x in body.nearest(q[None]))
                p.place(g.stud(0.0055, sides=6, material="gold", color=brass), spot, out=normal, snap=False, lift=0.0005, w=w)
        for t, high, seed, size in ((0.285, 0.085, 3, 0.062), (0.225, 0.070, 5, 0.050)):
            ring, out, w = ring_of(p, side, "LowerLeg", t, 0.019, 34)
            fluff(p, ring, out, w, height=high, core=0.024, length=size, width=0.0140, step=0.0142, rows=4, soft=0.45, color="#84694a", tip="#d6c299", root="#42301d", seed=seed + (sign > 0) * 4, sag=0.75, wild=0.34, sides=3)


def cord(p, body, left, right, color, radius=0.0029):
    """A cord laced crosswise between two rows of places on a piece."""
    pairs = [(left[0], right[0])]
    for i in range(len(left) - 1):
        pairs += [(left[i], right[i + 1]), (right[i], left[i + 1])]
    for k, (a, b) in enumerate(pairs):
        line = np.array([lerp(a, b, t) for t in np.linspace(0, 1, 7)])
        spots, normals, weights = body.nearest(line)
        high = radius * (0.9 + 1.4 * (k % 2) * np.sin(np.linspace(0, math.pi, 7)))
        line = spots + normals * np.maximum(((line - spots) * normals).sum(1), high)[:, None]
        p.add(surface.tube(line, radius, 6, normals[3], weights=weights, material="leather", color=color, wear=0.6))


def tree(name):
    """The sign of his people as a picture: a tree with wide branches and roots, in brass on a dark ground."""
    d = Decal(f"oren_{name}", "#5a3b16", 512, 512)
    r = np.random.default_rng(4)

    def branch(x, y, angle, size, width, level):
        a = math.radians(angle)
        q = [(x, y), (x + math.sin(a) * size * 0.5 + 0.012 * r.normal(), y + math.cos(a) * size * 0.5), (x + math.sin(a) * size, y + math.cos(a) * size)]
        d.line(q, "#e3b657", width, metal=True)
        if level == 0:
            d.disc(q[-1], 0.024, "#edc569", metal=True)
            return
        for turn in (-34, 4, 36)[:: 1 if r.uniform() < 0.5 else -1][: 3 if level > 1 else 2]:
            branch(*q[-1], angle + turn + r.normal() * 7, size * 0.72, width * 0.66, level - 1)
        branch(*q[1], angle + (48 if angle < 0 else -48), size * 0.55, width * 0.5, 0)

    d.disc((0.5, 0.5), 0.47, None, outline=("#e3b657", True, 0.05))
    d.disc((0.5, 0.5), 0.42, "#4b3012")
    d.line([(0.5, 0.18), (0.49, 0.32), (0.5, 0.48)], "#e3b657", 0.085, metal=True)
    for angle in (-62, -30, 0, 30, 62):
        branch(0.5, 0.43 + 0.02 * (angle == 0), angle, 0.15, 0.042, 2)
    for x in (-0.24, -0.13, 0.13, 0.24):
        d.line([(0.5 + x * 0.1, 0.27), (0.5 + x * 0.6, 0.20), (0.5 + x, 0.17 + abs(x) * 0.15)], "#e3b657", 0.030, metal=True)
    return d.save()


def medallion(radius, picture, high=0.009):
    """A round brass plate with a raised rim and the tree."""
    from fitting import bump, relief

    def height(x, y):
        r = np.hypot(x, y)
        rim = np.exp(-((r - 0.93) / 0.055) ** 2)
        trunk = bump(x, y + 0.25, 0, 0, 0.13, 0.34) * 0.55
        crown = np.exp(-((np.hypot(x, (y - 0.22) * 1.15) - 0.32) / 0.26) ** 2) * 0.30
        return high * (0.35 + 0.65 * rim + (trunk + crown) * (r < 0.86))
    piece = relief(height, radius, rings=13, sides=36, rim=0.006, material="gold", color=brass, decal=picture, wear=0.25)
    piece.fit = np.clip(piece.v[:, :2] / radius * 0.5 + 0.5, 0, 1)
    return piece


def feather(length, width, seed=0, pale="#e2d3b4", brown="#6e4a30", bend=0.02):
    """A banded feather that hangs down from its quill; it looks along Z."""
    r = np.random.default_rng(seed)
    pieces = []
    s = np.array([0.16, 0.30, 0.42, 0.53, 0.64, 0.74, 0.84, 1.0])
    half = lambda t: width * np.sqrt(np.clip(np.sin(np.pi * np.clip((t - 0.14) / 0.88, 0, 1) ** 0.75), 0, 1)) * 0.5
    curve = lambda t: bend * np.sin(t * 2.2)
    for k in range(len(s) - 1):
        ts = np.linspace(s[k], s[k + 1], 4)
        color = pale if k % 2 == 0 else brown
        for side in (1, -1):
            edge = half(ts) * (1 + 0.10 * r.normal(size=4))
            down = 0.030 * width / 0.03
            v = np.concatenate([np.stack([curve(ts), -ts * length, ts * 0], 1), np.stack([curve(ts) + side * edge * 0.55, -ts * length - down * 0.35, -edge * 0.12], 1), np.stack([curve(ts) + side * edge, -ts * length - down * 0.75 * (ts < 0.97), -edge * 0.35], 1)])
            f = surface.grid_faces(3, 4)
            piece = surface.Piece(v, f, None, None, np.stack([np.tile(ts, 3), np.repeat([0, 0.5, 1], 4)], 1), surface="Cloth", material="cloth", color=color, contrast=0.6, wear=0.0)
            if piece.normals()[:, 2].sum() < 0:
                piece.flip()
            pieces.append(piece)
    t = np.linspace(0, 0.96, 8)
    pieces.append(sweep(np.stack([curve(t), -t * length, t * 0 + 0.0015], 1), surface.circle(5, 0.0022), (0, 0, 1), scale=lerp(1.0, 0.35, t), material="bone", color="#d9c49a"))
    return pieces


def pinned(p, pieces, matrix, at, w):
    """Adds things made around the origin to a place of the costume."""
    for piece in pieces:
        q = piece.moved(matrix, at)
        q.w = np.tile(w, (len(q.v), 1))
        p.add(q)


def hung(out, roll=0.0):
    """Axes for something that hangs: Z looks out, Y goes up, turned by some degrees."""
    z = unit(np.asarray(out, float))
    x = unit(np.cross((0, 1, 0), z))
    y = np.cross(z, x)
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    return np.stack([x * c + y * s, y * c - x * s, z], 1)


def belt(p):
    """A broad belt with studs and the great brass tree, and what hangs from it: a knife, a pouch, two feathers."""
    y = p.y("hip+0.090")
    around = surface.join([surface.Piece(q.v, q.f, p.pad(q.w)) for q in p.pieces if q.surface in ("Outfit", "Cloth") and len(q.v) > 400 and q.v[:, 1].max() < p.y("neck") and q.v[:, 1].min() > 0.5])
    around = surface.Body(around.v, around.f, around.w)
    b = g.belt(p, y, width=0.066, thick=0.010, lift=0.004, body=around, count=96, material="leather", color="#54301a", wear=1.0)
    hips = p.only("Hips")
    for s in (-1, 1):
        edge = b.path + (0, 0.029 * s, 0) - b.out * 0.001
        p.add(sweep(edge, surface.circle(4, 0.0040), b.out, closed=True, weights=b.path_w, material="leather", color=dark, wear=1.0))
    at = lambda degrees: int(np.argmax(b.out @ np.array([math.sin(math.radians(degrees)), 0, math.cos(math.radians(degrees))])))
    for a in (-88, -66, -46, -28, 28, 46, 66, 88, 112, 136, 160, 184, 208, 232, 254):
        i = at(a)
        p.place(g.stud(0.0095, sides=7, material="gold", color=brass), b.path[i], out=b.out[i], snap=False, w=b.path_w[i])
    i = at(0)
    p.place(medallion(0.063, tree("large"), 0.013), b.path[i] * (0, 1, 1) + (0, 0.002, 0.004), out=(0, 0.04, 1), snap=False, w=hips)
    # The knife in its sheath, handle up, leaning forward.
    i = at(-72)
    o, frame = b.path[i] + b.out[i] * 0.020 + (0, 0.012, 0), hung(b.out[i] + (0, 0.12, 0), 12)
    flat = lambda ys, wide, thick, **looks: sweep(np.stack([np.zeros(len(ys)), ys, np.zeros(len(ys))], 1), surface.circle(10, 1.0, 1.0, 2.6), (0, 0, 1), scale=np.stack([wide, thick], 1), **looks)
    things = [flat(np.array([-0.245, -0.235, -0.13, 0.0, 0.018]), np.array([0.006, 0.012, 0.0205, 0.023, 0.0235]), np.array([0.005, 0.008, 0.011, 0.012, 0.012]), material="leather", color="#3f2413", wear=1.0),
              flat(np.array([0.004, 0.007, 0.026, 0.029]), np.array([0.0235, 0.027, 0.027, 0.0235]), np.array([0.012, 0.0155, 0.0155, 0.012]), material="leather", color=tan, wear=1.0),
              flat(np.array([-0.248, -0.246, -0.214, -0.212]), np.array([0.005, 0.0145, 0.0175, 0.013]), np.array([0.004, 0.0105, 0.0115, 0.009]), material="gold", color=brass),
              flat(np.array([0.028, 0.030, 0.042, 0.044]), np.array([0.018, 0.030, 0.030, 0.018]), np.array([0.010, 0.0135, 0.0135, 0.010]), material="gold", color=brass),
              flat(np.array([0.043, 0.06, 0.09, 0.12, 0.128]), np.array([0.0125, 0.0145, 0.0135, 0.016, 0.0145]), np.array([0.011, 0.0125, 0.012, 0.0135, 0.012]), material="wood", color="#7b4d2a"),
              flat(np.array([0.126, 0.129, 0.140, 0.146]), np.array([0.013, 0.0195, 0.0185, 0.009]), np.array([0.011, 0.016, 0.015, 0.008]), material="gold", color=brass)]
    pinned(p, things, frame, o, hips)
    # Two pouches of stiff leather on the other side.
    for a, size, drop, tilt in ((70, (0.088, 0.100, 0.044), 0.075, -4), (102, (0.070, 0.082, 0.040), 0.066, 4)):
        i = at(a)
        o, frame = b.path[i] + b.out[i] * 0.016 - (0, drop, 0), hung(b.out[i], tilt)
        x, h, z = size
        box = surface.box((x, h, z), 0.35, material="leather", color="#4d2a17", wear=1.0)
        lid = surface.box((x * 1.08, h * 0.50, z * 1.16), 0.40, material="leather", color=tan, wear=1.0).moved(offset=(0, h * 0.29, 0.002))
        strap = surface.box((0.018, h * 0.62, 0.006), 0.4, material="leather", color=dark, wear=1.0).moved(offset=(0, h * 0.14, z * 0.60))
        loops = [surface.box((0.016, h * 0.7, 0.007), 0.3, material="leather", color=dark, wear=1.0).moved(offset=(s * x * 0.30, h * 0.72, z * 0.15)) for s in (1, -1)]
        pinned(p, [box, lid, strap, *loops, g.stud(0.0065, material="gold", color=brass).moved(offset=(0, -h * 0.06, z * 0.62))], frame, o, hips)
    # Feathers and cords from a knot beside the flap.
    i = at(-34)
    o = b.path[i] + b.out[i] * 0.013 - (0, 0.012, 0)
    w = hips * 0.75 + p.only("RightUpperLeg") * 0.25
    pinned(p, [surface.ball(0.011, 5, 8, material="leather", color=tan)], np.eye(3), o, hips)
    for k, (size, roll, seed) in enumerate(((0.185, -13, 1), (0.170, 6, 2))):
        frame = hung(b.out[i] + (0, 0.10, 0), roll)
        string = np.array([(0, 0, 0), (0.002, -0.03, 0.006), (0, -0.062, 0.010)])
        pinned(p, [surface.tube(catmull(string, 6), 0.0024, 5, (0, 0, 1), material="leather", color=tan)] + [q.moved(offset=(0, -0.045, 0.012 + 0.004 * k)) for q in feather(size, 0.036, seed)] + [sweep(np.array([(0, -0.052, 0.011 + 0.004 * k), (0, -0.074, 0.013 + 0.004 * k)]), surface.circle(7, 0.0048), (0, 0, 1), material="leather", color="#8a3f22")], frame, o, w)
    for roll, size in ((14, 0.17), (20, 0.13)):
        line = np.array([(0, 0, 0.004), (0.004, -size * 0.5, 0.014), (0, -size, 0.012)])
        pinned(p, [surface.tube(catmull(line, 8), 0.0026, 5, (0, 0, 1), material="leather", color=tan), surface.ball(0.0055, 5, 7, material="wood", color="#9a5a2c").moved(offset=(0, -size, 0.012))], hung(b.out[i], roll), o, w)


def baldric(p, worn):
    """The strap across the chest with studs, two medallions of the tree and two feathers."""
    body = worn
    path = [(-0.105, p.y("neck-0.015"), 0.01), (-0.088, p.y("neck-0.055"), 0.12), (-0.045, p.y("pit-0.02"), 0.2), (0.045, p.y("pit-0.125"), 0.2), (0.120, p.y("hip+0.225"), 0.16), (0.175, p.y("hip+0.150"), 0.02), (0.130, p.y("hip+0.190"), -0.14), (0.02, p.y("pit-0.13"), -0.2), (-0.085, p.y("pit+0.01"), -0.2), (-0.110, p.y("neck-0.02"), -0.06)]
    strap = p.strap(path, width=0.056, thick=0.009, body=body, closed=True, every=0.018, lift=0.005, relax=4, material="leather", color="#6a3c20", wear=1.0)
    rows = len(strap.v) // 6
    ring = strap.v.reshape(rows, 6, 3)
    middle, out = ring[:, 3:5].mean(1), unit(ring[:, 3:5].mean(1) - ring[:, :2].mean(1))
    weights = strap.w.reshape(rows, 6, -1)[:, 0]
    for k in (2, 5):
        p.add(sweep(ring[:, k], surface.circle(4, 0.0038), out, closed=True, weights=weights, material="leather", color=dark, wear=1.0))
    front = (middle[:, 2] > p.spine(p.y("pit"))[2]) & (middle[:, 1] < p.y("neck-0.05"))
    near = lambda x: int(np.argmin(np.abs(middle[:, 0] - x) + np.where(front, 0, 9)))
    order = np.arange(rows)[front]
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(middle, axis=0), axis=1))])
    plates = [(near(-0.066), 0.041, 0.010), (near(0.048), 0.035, 0.009)]
    picture = tree("small")
    for i, radius, high in plates:
        p.place(medallion(radius, picture, high), middle[i], out=unit(out[i] + (0, 0.1, 0.4)), lift=0.002, snap=False, w=weights[i])
    last = -1.0
    for i in order:
        if along[i] - last > 0.034 and all(np.linalg.norm(middle[i] - middle[k]) > r + 0.012 for k, r, _ in plates):
            last = along[i]
            p.place(g.stud(0.0062, sides=6, material="gold", color=brass), middle[i], out=out[i], snap=False, w=weights[i])
    i = plates[0][0]
    o = middle[i] + out[i] * 0.010
    for k, (x, size, roll, seed) in enumerate(((-0.019, 0.165, -7, 4), (0.014, 0.170, 5, 7))):
        frame = hung(out[i] * (0.6, 0, 1) + (0, 0.02, 0), roll)
        string = np.array([(x, -0.030, 0.000), (x * 1.1, -0.052, 0.006), (x * 1.1, -0.078, 0.008)])
        things = [surface.tube(catmull(string, 6), 0.0023, 5, (0, 0, 1), material="leather", color=tan), surface.ball(0.0062, 5, 8, material="gold", color=brass).moved(offset=(x * 1.1, -0.052, 0.006)), sweep(np.array([(x * 1.1, -0.064, 0.007), (x * 1.1, -0.088, 0.008)]), surface.circle(7, 0.0048), (0, 0, 1), material="leather", color="#8a3f22")]
        pinned(p, things + [q.moved(offset=(x * 1.1, -0.060, 0.010 + 0.003 * k)) for q in feather(size, 0.038, seed)], frame, o, weights[i])


# Fur, bone and the cloak.

def cloak(p):
    """A long torn cloak that hangs from the mantle, behind him and to his right."""
    y = p.y("pit+0.035")
    body = p.limb_body("", "torso_legs")
    path = g.around(p, y, 0.030, 96, p.limb_body("", "torso"))
    steps = lambda u: 0.30 * smoothstep(0.80, 1.0, np.asarray(u)) + 0.10 * smoothstep(0.25, 0.0, np.asarray(u))
    g.panel(p, "Cloak", (150, 264), y, 1.23 * p.grown, flare=2.25, columns=61, rows=24, chains=4, joints=6, folds=4.6, fold_depth=0.046, clear=0.035, out=0.15, hem=tatters(0.42, 11, 9, steps), path=path, parent="UpperChest", body=body, seed=4,
            material="cloth", image="leather", span=0.5, color=straw, color2=moss, fade=(0.0, 0.11), contrast=0.8, wear=0.6, dirt=0.9)


def mantle_line(p, height, azimuths, count=30, lift=0.012):
    """A line around the right shoulder, seen from its middle: 0 degrees is ahead, 90 to his right, 180 behind."""
    c = np.array([-0.118, p.y("shoulder") - 0.030, p.joint["RightUpperArm"][2]])
    points, outs = [], []
    for a in np.linspace(*azimuths, count):
        e = math.radians(height(a) if callable(height) else height)
        d = np.array([-math.sin(math.radians(a)) * math.cos(e), math.sin(e), math.cos(math.radians(a)) * math.cos(e)])
        r = p.body.outer(c, d, 0.34) or 0.13
        points.append(c + d * (r + lift))
        outs.append(d)
    points = np.array(points)
    for _ in range(4):
        points[1:-1] = (points[:-2] + points[2:] + 2 * points[1:-1]) / 4
    spots, normals, w = p.body.nearest(points)
    points += normals * np.maximum(lift - ((points - spots) * normals).sum(1), 0)[:, None]
    return points, unit(np.array(outs) + normals * 0.6), p.pad(w)


def mantle(p):
    """Thick dark fur with pale tips over the right shoulder, from the middle of the chest around the arm to the back."""
    shoulder, chest = p.only("RightShoulder"), p.only("UpperChest")
    tiers = ((lambda a: -34 + 10 * smoothstep(60, 20, a), (18, 176), 0.110, 0.090, 3), (lambda a: -9, (2, 192), 0.105, 0.080, 5), (lambda a: 17 - 12 * smoothstep(20, -20, a), (-20, 206), 0.100, 0.075, 6), (lambda a: 44 - 30 * smoothstep(30, -25, a) - 22 * smoothstep(165, 215, a), (-34, 214), 0.085, 0.068, 5))
    for k, (height, span, high, length, seed) in enumerate(tiers):
        points, out, w = mantle_line(p, height, span, 34, 0.016 + 0.004 * k)
        w = 0.62 * w + 0.26 * shoulder + 0.12 * chest
        fluff(p, points, out, w, height=high, core=0.028, length=length, width=0.0130, step=0.0122, rows=5, soft=0.45, color="#50351f", tip="#b89d72", root="#24150a", closed=False, seed=seed, wild=0.40, sag=0.9, sides=3)
    # A cord holds the fur at the chest.
    points, out, w = mantle_line(p, lambda a: 30, (-30, 60), 16, 0.050)
    p.add(sweep(points, surface.circle(6, 0.0042), out, weights=0.7 * w + 0.3 * shoulder, material="leather", color="#8a5a30", wear=0.8))


def stag(p):
    """The skull of a stag with its antlers, tied onto the fur in front of the right shoulder."""
    rows, columns = 34, 30
    ys = np.linspace(0.030, -0.232, rows)
    stops = [0.030, 0.018, -0.010, -0.045, -0.075, -0.100, -0.135, -0.175, -0.205, -0.222, -0.232]
    wide = np.interp(ys, stops[::-1], [0.024, 0.042, 0.049, 0.054, 0.058, 0.047, 0.034, 0.028, 0.025, 0.019, 0.007][::-1])
    deep = np.interp(ys, stops[::-1], [0.020, 0.036, 0.043, 0.046, 0.046, 0.040, 0.032, 0.026, 0.021, 0.015, 0.006][::-1])
    middle = np.interp(ys, stops[::-1], [-0.020, -0.008, 0.0, 0.002, 0.0, -0.004, -0.008, -0.012, -0.016, -0.020, -0.022][::-1])
    for a in (wide, deep, middle):
        a[1:-1] = (a[:-2] + a[2:] + 2 * a[1:-1]) / 4
    profile = surface.circle(columns, 1.0, 1.0, 2.35)
    v = np.stack([profile[None, :, 0] * wide[:, None], np.repeat(ys[:, None], columns, 1), profile[None, :, 1] * deep[:, None] + middle[:, None]], -1)
    x, y, z = v[..., 0], v[..., 1], v[..., 2]
    near = lambda cx, cy, cz, r: np.exp(-(((np.abs(x) - cx) ** 2 + (y - cy) ** 2 * 0.8 + (z - cz) ** 2) / r ** 2) ** 1.5)
    socket, brow = near(0.050, -0.072, 0.012, 0.023), near(0.045, -0.047, 0.026, 0.020)
    v = v + np.stack([np.sign(x) * (0.010 * brow - 0.030 * socket), 0.004 * brow, 0.008 * brow - 0.010 * socket - 0.006 * np.exp(-(x / 0.010) ** 2 - ((y + 0.03) / 0.05) ** 2)], -1)
    cheek = np.exp(-((y + 0.105) / 0.022) ** 2) * np.exp(-((z + 0.004) / 0.016) ** 2)
    v[..., 0] += np.sign(x) * 0.006 * cheek
    nose = np.exp(-(x / 0.0095) ** 4 - ((y + 0.196) / 0.024) ** 4) * (z > middle[:, None])
    v[..., 2] -= 0.017 * nose
    fit = np.stack([np.tile(np.linspace(0, 1, columns, endpoint=False), rows), np.repeat(np.linspace(0, 1, rows), columns)], 1)
    skull = surface.Piece(v.reshape(-1, 3), surface.grid_faces(rows, columns, True), None, None, fit, material="bone", color="#dccba4", wear=0.5, dirt=1.0, contrast=1.0)
    if (skull.normals() * (skull.v - np.stack([0 * skull.v[:, 0], skull.v[:, 1], np.repeat(middle, columns)], 1))).sum() < 0:
        skull.flip()
    pieces = [skull]
    for s in (1, -1):
        eye = surface.ball(0.0185, 7, 12, material="plain", color="#1c120b", wear=0.0)
        eye.v = eye.v * (0.42, 1.12, 0.95) + (0.0315 * s, -0.073, 0.014)
        pieces.append(eye)
        # The two bones at the tip of the snout, and the lower jaw below.
        pieces.append(sweep(catmull(np.array([(0.011 * s, -0.200, 0.004), (0.012 * s, -0.226, -0.006), (0.007 * s, -0.250, -0.016)]), 6), surface.circle(6, 0.0065, 0.8), (0, 0, 1), scale=np.array([1.1, 1.1, 1.0, 0.9, 0.7, 0.35]), material="bone", color="#d3c096", wear=0.4))
        pieces.append(sweep(catmull(np.array([(0.040 * s, -0.050, -0.030), (0.040 * s, -0.090, -0.050), (0.026 * s, -0.150, -0.046), (0.014 * s, -0.205, -0.042), (0.009 * s, -0.236, -0.034)]), 14), surface.circle(7, 1.0, 1.0, 2.4) * (0.006, 0.012), (0, 0, 1), scale=np.interp(np.linspace(0, 1, 14), [0, 0.25, 1], [1.2, 1.25, 0.55]), material="bone", color="#cbb78c", wear=0.4))
        for k in range(5):
            pieces.append(surface.box((0.007, 0.011, 0.012), 0.5, material="bone", color="#e6d9b8").moved(offset=((0.0285 - 0.0022 * k) * s, -0.112 - 0.0135 * k, -0.034 - 0.0004 * k)))
    hole = surface.ball(0.012, 6, 10, material="plain", color="#1c120b", wear=0.0)
    hole.v = hole.v * (0.72, 1.9, 0.5) + (0, -0.194, 0.0045)
    pieces.append(hole)
    for s in (1, -1):
        root = np.array([0.030 * s, 0.012, 0.008])
        beam = root + np.array([(0, 0, 0), (0.014 * s, 0.030, 0.002), (0.058 * s, 0.080, -0.012), (0.092 * s, 0.150, -0.020), (0.090 * s, 0.225, -0.010), (0.062 * s, 0.300, 0.010)])
        line = catmull(beam, 22)
        horn = dict(material="bone", color="#5f4128", color2="#cbab78", fade=(0.55, 1.0), contrast=1.2, wear=0.7, dirt=1.0)
        thick = np.interp(np.linspace(0, 1, 22), [0, 0.05, 0.12, 0.5, 0.85, 1], [0.0165, 0.0175, 0.0135, 0.0120, 0.0080, 0.0018])
        pieces.append(surface.tube(line, thick, 9, (0, 0, 1), **horn))
        pieces.append(sweep(np.array([root + (0.002 * s, 0.006, 0), root + (0.008 * s, 0.019, 0.001)]), surface.circle(12, 0.0205, 1.0), (0, 0, 1), scale=np.array([1.0, 0.9]), material="bone", color="#6e4d2f", contrast=1.2, wear=0.8))
        for at, way, size, width in ((0.13, (0.75 * s, 0.10, 0.66), 0.105, 0.0088), (0.36, (0.98 * s, 0.32, 0.18), 0.120, 0.0088), (0.60, (0.90 * s, 0.68, -0.10), 0.105, 0.0080), (0.72, (-0.55 * s, 0.80, 0.30), 0.085, 0.0068)):
            i = int(at * 21)
            d = unit(np.array(way))
            tine = np.array([line[i] - d * 0.004, line[i] + d * size * 0.40, line[i] + d * size * 0.74 + (0, size * 0.10, 0), line[i] + d * size + (0, size * 0.32, 0)])
            pieces.append(surface.tube(catmull(tine, 9), np.interp(np.linspace(0, 1, 9), [0, 0.6, 1], [1.0, 0.72, 0.16]) * width, 7, (0, 0, 1), **horn))
        # Cords around the roots of the antlers.
        for k in range(3):
            a = np.linspace(0, 2 * math.pi, 14, endpoint=False)
            c = lerp(line[1], line[2], 0.3 + 0.45 * k)
            t = unit(line[2] - line[1])
            x1 = unit(np.cross(t, (0, 0, 1)))
            ring = c + (np.outer(np.cos(a), x1) + np.outer(np.sin(a), np.cross(t, x1))) * 0.0165
            pieces.append(sweep(ring, surface.circle(5, 0.0028), ring - c, closed=True, material="leather", color="#8a5a30", wear=0.8))
    shoulder = p.joint["RightUpperArm"]
    out = unit(np.array([-0.42, 0.34, 1.0]))
    at = np.array([shoulder[0] - 0.045, p.y("shoulder+0.050"), shoulder[2] + 0.155])
    w = p.only("RightShoulder") * 0.7 + p.only("RightUpperArm") * 0.3
    pinned(p, [q.moved(np.eye(3) * 1.12) for q in pieces], hung(out, 10), at, w)
    # Tied down across the brow.
    for y, lift in ((-0.008, 0.0), (0.004, 0.0)):
        line = np.array([(x, y - 0.10 * abs(x), 0.050 - 9.0 * x * x) for x in np.linspace(-0.085, 0.085, 13)])
        pinned(p, [sweep(line, surface.circle(5, 0.0036), (0, 0, 1), material="leather", color="#8a5a30", wear=0.8)], hung(out, 10), at, w)


def quiver(p):
    """The quiver on his back, its mouth over the left shoulder, with seven arrows."""
    low, high = np.array([-0.015, p.y("hip+0.200"), -0.215]), np.array([0.172, p.y("neck+0.035"), -0.165])
    axis = unit(high - low)
    length = np.linalg.norm(high - low)
    x = unit(np.cross(axis, (0, 0, -1.0)))
    frame = np.stack([x, axis, np.cross(x, axis)], 1)
    w = p.only("UpperChest")
    looks = dict(material="leather", wear=1.0)
    tube = surface.lathe([(0.0, 0.0), (0.040, 0.0), (0.047, 0.010), (0.055, length * 0.5), (0.061, length), (0.056, length + 0.002), (0.052, length - 0.05), (0.0, length - 0.06)], 20, color="#4a2917", **looks)
    pieces = [tube]
    for y, r, wide, color in ((0.018, 0.0495, 0.030, tan), (length * 0.33, 0.0535, 0.026, tan), (length * 0.66, 0.0575, 0.026, tan), (length - 0.030, 0.0625, 0.062, tan)):
        pieces.append(surface.lathe([(r - 0.002, y - wide / 2), (r + 0.003, y - wide / 2 + 0.002), (r + 0.0045, y + wide / 2 - 0.002), (r - 0.002, y + wide / 2)], 20, color=color, **looks))
        for e in (-1, 1):
            a = np.linspace(0, 2 * math.pi, 20, endpoint=False)
            ring = np.stack([np.sin(a), a * 0, np.cos(a)], 1)
            pieces.append(sweep(ring * (r + 0.004) + (0, y + e * wide / 2, 0), surface.circle(4, 0.0037), ring, closed=True, color=dark, **looks))
    for a in np.linspace(0, 2 * math.pi, 12, endpoint=False):
        d = np.array([math.sin(a), 0, math.cos(a)])
        side = np.cross((0, 1, 0), d)
        pieces.append(g.stud(0.0052, sides=6, material="gold", color=brass).moved(np.stack([side, (0, 1.0, 0), d], 1), d * 0.0668 + (0, length - 0.030, 0)))
    r = np.random.default_rng(3)
    for k in range(7):
        a = 2 * math.pi * k / 6 + 0.3
        c = np.array([math.sin(a) * 0.031, 0, math.cos(a) * 0.031]) if k < 6 else np.zeros(3)
        lean = unit(np.array([c[0] * 1.6, 1.0, c[2] * 1.6]))
        side = unit(np.cross(lean, (0, 0, 1.0)))
        turn = np.stack([side, lean, np.cross(side, lean)], 1)
        spin = np.radians(r.uniform(0, 120))
        turn = turn @ np.array([[math.cos(spin), 0, math.sin(spin)], [0, 1, 0], [-math.sin(spin), 0, math.cos(spin)]])
        pieces += [q.moved(turn, c + (0, length + 0.165 + r.uniform(-0.02, 0.025), 0)) for q in arrow(0.30, head=False)]
    pinned(p, pieces, frame, low, w)
    # Two short straps tie it to the baldric.
    for t in (0.30, 0.62):
        q = low + axis * length * t
        line = np.array([q + x * s * 0.066 + (0, 0, z) for s, z in ((-1.0, 0.06), (-0.85, -0.030), (0.0, -0.068), (0.85, -0.030), (1.0, 0.06))])
        p.add(sweep(catmull(line, 14), surface.strap_profile(0.022, 0.005), np.array([(0.0, 0.0, -1.0)]) + (catmull(line, 14) - q) * 6, weights=np.tile(w, (14, 1)), color=dark, **looks))


def arrow(length=0.72, head=True, pale="#e6d8ba", brown="#7a4a30"):
    """An arrow along Y that points down: the nock at the origin, striped feathers below it."""
    y = np.array([0.0, -0.02, -length * 0.5, -length])
    pieces = [sweep(np.stack([y * 0, y, y * 0], 1), surface.circle(6, 0.0042), (0, 0, 1), scale=np.array([1.15, 1.0, 1.0, 1.0]), material="wood", color="#a9784a"), surface.ball(0.0062, 4, 6, material="wood", color="#7b2f1c")]
    for k in range(3):
        a = 2 * math.pi * k / 3
        d = np.array([math.sin(a), 0, math.cos(a)])
        s = np.linspace(0, 1, 6)
        for i in range(5):
            wide = lambda t: 0.0035 + 0.0165 * math.sin(min(t * 1.15, 1) * math.pi * 0.5) ** 0.7 * (1 - 0.6 * smoothstep(0.7, 1.0, t))
            up, down = -0.018 - 0.105 * s[i], -0.018 - 0.105 * s[i + 1]
            a0, a1 = wide(1 - s[i]), wide(1 - s[i + 1])
            v = np.array([(0, up, 0), (0, down, 0), d * a1 + (0, down + 0.016, 0), d * a0 + (0, up + 0.016, 0)])
            v[:2] += d * 0.003
            pieces.append(surface.Piece(v, [[0, 1, 2, 3]], None, None, np.zeros((4, 2)), surface="Cloth", material="cloth", color=pale if i % 2 else brown, contrast=0.5, wear=0.0))
    if head:
        pieces.append(surface.blade([(-0.010, -length - 0.002), (0, -length + 0.012), (0.010, -length - 0.002), (0, -length - 0.045)], 0.007, 0.006, material="steel", color="#9a9ca4"))
    return pieces


def mane(p):
    """Long brown hair in loose waves, held by a braided headband."""
    t = tresses.Tresses(p, "#54301d", tip="#7d4d2c", root="#341b0e", seed=14, cap=0.75, vary=0.09, line=((0, 25, 45, 60, 72, 80, 92, 105, 130, 180), (36, 35, 29, 16, 2, -8, 4, -14, -36, -42)))
    t.grown(42, 0.375, tresses.parted(side=0.8, back=0.60, down=0.2), lift=0.42, volume=0.032, gravity=0.55, front=2, layers=0.38, messy=0.5, spread=0.3)
    for s in (1, -1):
        for a, start, out, end in ((5, 76, 0.014, 0.32), (8, 58, 0.019, 0.30), (13, 46, 0.020, 0.26), (22, 38, 0.016, 0.22)):
            path = t.on_head([(s * a, start, 0.0), (s * (a + 18), start - 2, out + 0.010), (s * (a + 42), start - 20, out + 0.017), (s * (a + 58), start - 44, out + 0.018), (s * (a + 66), start - 66, out + 0.018)])
            last = path[-1]
            t.guide(np.concatenate([path, [last + (s * 0.016, -0.07, -0.008), last + (s * 0.040, -0.07 - end * 0.4, -0.018), last + (s * 0.058, -0.07 - end * 0.7, -0.018)]]), size=0.8, start=0.45)
    t.swing((180, 130, -130, 75, -75), joints=4, least=0.2)
    t.clumps(children=(1, 2, 1), widths=(0.074, 0.040, 0.015), spread=0.033, wave=0.028, wave_length=0.125, segments=(12, 13, 12), sides=(5, 4, 3), shades=(0.78, 1.0, 1.14), loose=0.016)
    t.add()
    # Three strands of leather, plaited, below the hair and across the forehead.
    eye = p.h.joint("joint-l-eye")
    y = eye[1] + 0.066 * p.grown
    path, out = g.around(p, lambda a: y + 0.020 * smoothstep(20, 130, np.abs(a)), 0.0045, 100, p.limb_body("", "head"), center=(0, y, eye[2] - 0.09))
    along = np.linspace(0, 2 * math.pi, 100, endpoint=False)
    for k in range(3):
        a = along * 11 + 2 * math.pi * k / 3
        line = path + (0, 1, 0) * np.sin(a)[:, None] * 0.0062 + out * (0.0022 * np.sin(2 * a) + 0.001)[:, None]
        p.add(sweep(line, surface.circle(5, 0.0064, 0.62), out, closed=True, weights=np.tile(p.only("Head"), (100, 1)), material="leather", color=("#7d4a26", "#8f5a30", "#6b3c1e")[k], wear=0.7))


# The bow. It is made along Y with the fist at the origin; the string is behind (-Z). His fist holds it a little above its middle, as in a tall eastern bow.

middle, nock, brace = -0.16, 0.84, -0.165
joints = {"Up": (0.07, 0.36), "Down": (-0.37, -0.68)}
curve = np.array([(-0.945, -0.118), (-0.915, -0.142), (-0.86, -0.168), (-0.80, -0.158), (-0.68, -0.118), (-0.50, -0.052), (-0.30, -0.008), (-0.12, 0.0), (0.12, 0.0), (0.30, -0.008), (0.50, -0.052), (0.68, -0.118), (0.80, -0.158), (0.86, -0.168), (0.915, -0.142), (0.945, -0.118)])


def stave(count=70):
    """The line of the bow at rest, from its lower tip to its upper one."""
    q = catmull(np.c_[np.zeros(len(curve)), curve[:, 0] + middle, curve[:, 1]], count)
    return q


def nock_of(side):
    return np.array([middle + nock * (1 if side == "Up" else -1), brace])


def bow(p):
    """The longbow with bones in its limbs and its string, and an arrow that lies along it until it is needed."""
    hand = p.sk.names.index("WeaponL")
    rest, r, o = p.sk.rest[hand], p.sk.shaped_rotation(hand), p.sk.shaped[hand]
    line = stave()
    z_at = lambda y: np.interp(y, line[:, 1], line[:, 2])
    p.moving = []
    for side in ("Up", "Down"):
        last = "WeaponL"
        for k, y in enumerate(joints[side]):
            bone = f"Bow{side}{k}"
            p.sk.add(bone, last, o + r @ np.array([0, y, z_at(y)]), rest)
            p.moving.append(bone)
            last = bone
        p.sk.add(f"String{side}", last, o + r @ np.array([0, *nock_of(side)]), rest)
        p.moving.append(f"String{side}")
    p.sk.add("Arrow", "WeaponL", o + r @ pivot_of_arrow, rest)
    p.moving.append("Arrow")

    def share(y):
        """Which bones of the bow a place along it belongs to."""
        w = np.zeros((len(y), len(p.sk.names)))
        up, low = joints["Up"], joints["Down"]
        soft = 0.10
        for side, sign, (a, b) in (("Up", 1, up), ("Down", -1, low)):
            first = smoothstep(-soft * 0.5, soft, (y - a) * sign)
            second = smoothstep(-soft, soft, (y - b) * sign)
            w[:, p.sk.names.index(f"Bow{side}0")] += first * (1 - second)
            w[:, p.sk.names.index(f"Bow{side}1")] += first * second
        w[:, hand] = 1 - w.sum(1)
        return w

    def add(piece, weights=None):
        new = p.in_bone(piece, "WeaponL", surface="Weapon")
        local = piece.v[:, 1]
        new.w = share(local) if weights is None else np.tile(weights, (len(local), 1))
        return new

    s = line[:, 1] - middle
    wide = np.interp(np.abs(s), [0, 0.12, 0.2, 0.5, 0.8, 0.90, 0.945], [0.0150, 0.0150, 0.0185, 0.0165, 0.0115, 0.0090, 0.0075])
    thick = np.interp(np.abs(s), [0, 0.12, 0.2, 0.5, 0.8, 0.90, 0.945], [0.0185, 0.0185, 0.0165, 0.0130, 0.0100, 0.0090, 0.0060])
    add(sweep(line, surface.circle(12, 1.0, 1.0, 2.5), (0, 0, 1), scale=np.stack([wide, thick], 1), material="wood", color="#9a5f30", wear=0.7, contrast=1.0))
    size = lambda y: (np.interp(y, line[:, 1], wide), np.interp(y, line[:, 1], thick))

    def wound(low, high, color, step=0.0085, radius=0.0036):
        """Cord wound around the stave."""
        turns = max(int((high - low) / step), 2)
        a = np.linspace(0, turns * 2 * math.pi, turns * 9 + 1)
        y = np.linspace(low, high, len(a))
        x, z = size(y)
        coil = np.stack([np.cos(a) * (x + radius * 0.4), y, np.sin(a) * (z + radius * 0.4) + z_at(y)], 1)
        add(sweep(coil, surface.circle(5, radius), np.stack([np.cos(a), a * 0, np.sin(a)], 1), material="leather", color=color, wear=0.8))

    wound(-0.050, 0.052, "#4a2917")
    wound(middle - 0.085, middle + 0.045, "#6b3b1f")
    for y in (0.105, middle - 0.20, 0.40, middle * 2 - 0.40):
        wound(y - 0.016, y + 0.016, "#7d4a26")
    for sign in (1, -1):
        y = middle + sign * 0.845
        wound(y - 0.030, y + 0.022, "#7d4a26", 0.0066, 0.0030)
        n = np.array([0, y, brace])
        add(surface.tube(np.array([n + (0, 0.012 * sign, 0.010), n + (0, 0.004 * sign, -0.004), n + (0, -0.03 * sign, -0.0005)]), 0.0032, 5, (1, 0, 0), material="rope", color="#d8c8a0"))
    for side, sign in (("Up", 1), ("Down", -1)):
        end = nock_of(side)
        y = np.linspace(end[0], pinch, 5)
        string = sweep(np.stack([y * 0, y, y * 0 + brace], 1), surface.circle(5, 0.0021), (0, 0, 1), material="rope", color="#e2d6b4", contrast=0.3)
        add(string, p.only(f"String{side}"))
        if side == "Up":
            serving = sweep(np.array([(0, pinch + 0.045, brace), (0, pinch, brace)]), surface.circle(6, 0.0031), (0, 0, 1), material="rope", color="#8a5a30")
        else:
            serving = sweep(np.array([(0, pinch, brace), (0, pinch - 0.045, brace)]), surface.circle(6, 0.0031), (0, 0, 1), material="rope", color="#8a5a30")
        add(serving, p.only(f"String{side}"))
    reach = 0.625
    for q in arrow(0.72):
        new = p.in_bone(flipped(q, reach), "WeaponL", np.eye(3), pivot_of_arrow, surface="Weapon")
        new.w = np.tile(p.only("Arrow"), (len(new.v), 1))


pinch = 0.030
pivot_of_arrow = np.array([0.0215, 0.052, 0.004])


def flipped(piece, reach):
    """The arrow with its head up, the nock so far below the place where it lies on the fist."""
    q = piece.moved(np.diag([1.0, -1.0, -1.0]))
    q.v = q.v - (0, reach, 0)
    return q


def spin(q, degrees):
    """A place (y, z) turned about the X axis."""
    a = math.radians(degrees)
    return np.array([q[0] * math.cos(a) - q[1] * math.sin(a), q[0] * math.sin(a) + q[1] * math.cos(a)])


def bent(hold, arrow_out=0.0):
    """The turns of the bones of the bow when its string is held at a place (y, z) in the space of the fist: both halves of the string keep their length, the limbs give way."""
    out = {}
    line = stave()
    for side, sign in (("Up", 1), ("Down", -1)):
        a, b = (np.array([y, np.interp(y, line[:, 1], line[:, 2])]) for y in joints[side])
        n = nock_of(side)
        length = abs(n[0] - pinch)

        def at(turn):
            first = turn * 0.55
            place = a + spin(b - a + spin(n - b, turn - first), first)
            return place, first, turn - first
        low, high = (-4.0, 55.0)
        for _ in range(26):
            t = (low + high) / 2
            place, _, _ = at(-sign * t)
            if np.linalg.norm(place - hold) > length:
                low = t
            else:
                high = t
        t = -sign * (low + high) / 2
        place, first, second = at(t)
        way = hold - place
        plain = np.array([-sign, 0.0])
        turn = math.degrees(math.atan2(plain[0] * way[1] - plain[1] * way[0], plain @ way))
        out[f"Bow{side}0"], out[f"Bow{side}1"], out[f"String{side}"] = (0, first, 0), (0, second, 0), (0, turn - first - second, 0)
    # Lying along the lower limb the arrow leans with it, nocked it points from the hand past the fist.
    way = hold - pivot_of_arrow[1:]
    nocked = math.degrees(math.atan2(-way[1], -way[0]))
    out["Arrow"] = (0, lerp(5.0, nocked, arrow_out), 0)
    return out


beats = {"Strike": (0.80, 1.27, 1.73), "Cheer": (0.62, 1.12)}
# Expressions that belong to a clip: from, to (seconds), name, amount.
faces = {"Strike": ((0.3, 2.0, "Anger", 0.7),), "Charm": ((0.4, 2.8, "Smile", 0.5), (1.6, 2.1, "Wink", 1.0)), "Greet": ((0.3, 1.8, "Smile", 0.4),), "Cheer": ((0.3, 1.8, "Open", 0.7), (0.3, 1.9, "Teeth", 0.5)), "Talk": ((2.9, 4.3, "Smile", 0.4),)}


def acts(p, libraries):
    """How he moves: still and upright, never a needless gesture; when he shoots it is over before one sees it."""
    from act import Clips, I, Keys, breathe, change
    from moves import firm, fist, fist_offset, pivot, respace, strut, turn_about, wave

    c = Clips(p, libraries)
    who = firm(c.actor)
    H = who.tall
    left_bone = p.sk.names.index("WeaponL")

    def with_bow(tune=None, string=lambda t: 0.0, ready=lambda t: 0.0, shiver=lambda t: 0.0):
        """Works out both hands of a pose with a shot in it, and the bones of the bow. String says when the right hand holds the string, ready when an arrow lies on it."""
        from act import rotation

        def run(time, pose):
            if tune:
                pose = tune(time, pose) or pose
            k = pose.get("shot")
            if k:
                aim, up = unit(np.array(k["aim"], float)), np.array(k["up"], float)
                up = unit(up - aim * (up @ aim))
                side = np.cross(up, aim)
                wrist = k.get("wrist", 14.0)
                fingers = turn_about(up, -wrist) @ aim
                grip = np.array(k["at"], float)
                back = grip - aim * k["draw"] + up * (pinch / H) - side * k.get("beside", 0.0)
                hook = turn_about(aim, k.get("roll", 0.0)) @ up
                pose = change(pose, left=fist(who, "Left", grip, up, fingers, pole=k.get("left_pole", (0.7, -0.8, 0.0)), on=k.get("on", "world")),
                              right=fist(who, "Right", back, hook, turn_about(up, k.get("hand", 6.0)) @ aim, pole=k.get("right_pole", (-0.7, 0.1, -1.0)), on=k.get("on", "world"), grip=k.get("grip", 0.85), thumb_grip=0.7), weapon_l=(wrist, 0, 0))
            held = float(string(time))
            hold = np.array([pinch, brace + shiver(time)])
            if held > 0:
                D, root = who.solve(pose)
                spots = who.spots(D, root)
                hand = {s: spots[I[f"{s}Hand"]] + D[I[f"{s}Hand"]] @ fist_offset(who.sk, s) for s in ("Left", "Right")}
                axes = D[I["LeftHand"]] @ who.sk.rest[left_bone] @ rotation(*pose.get("weapon_l", (0, 0, 0)))
                real = axes.T @ (hand["Right"] - hand["Left"])
                hold = lerp(hold, np.array([real[1], min(real[2], brace)]), held)
            return change(pose, moving=bent(hold, float(ready(time))))
        return run

    rest = who.rest_pose()
    low = (stave()[0][1] - 0.012) / H
    # The bow stands on the ground beside him, the other hand is a loose fist.
    staff = lambda x, z, thumb=(0.0, 1, 0.0), fingers=(0.5, 0, 0.86): fist(who, "Left", (x, -low, z), thumb, fingers, pole=(0.9, -0.7, -0.6), on="world")
    stand = change(rest, hips=(-0.008, -0.010, 0), turn=(6, -2, 2), spine=(-2, -2, -3), look=(3, -5, 1), shoulders=(3, 2), left=staff(0.232, 0.095), weapon_l=(62, 0, 0),
                   right=fist(who, "Right", (-0.172, 0.462, 0.045), (0.25, 0.05, 1), (0.05, -1, 0.1), pole=(-0.8, 0.1, -1), on="chest", grip=0.85),
                   left_foot=dict(at=(0.112, 0.030), yaw=22), right_foot=dict(at=(-0.098, -0.010), yaw=-20))

    def idle(t, q):
        q = breathe(q, t, 5, 1.6, 0.6)
        a = wave(t, 5)
        look, hips = q["look"], q["hips"]
        return change(q, hips=(hips[0] + 0.006 * a, hips[1], hips[2]), look=(look[0] + 11 * wave(t, 5, 0.1), look[1] + 2 * wave(t, 5, 0.35, 2), look[2] + 1.5 * a))

    c.add("Idle", 5, stand, tune=with_bow(idle))

    # The bow half raised, the string between his fingers.
    ready = change(rest, hips=(0.0, -0.035, 0.0), turn=(-42, 3, 0), spine=(-14, 5, 0), look=(0, 2, 0), shoulders=(2, 4),
                   shot=dict(at=(0.035, 0.665, 0.300), aim=(0.22, -0.30, 0.93), up=(0.34, 0.94, 0.0), draw=(0.215 / H), on="world", wrist=16.0, hand=10.0, roll=0.0, left_pole=(0.8, -0.8, -0.1), right_pole=(-0.8, -0.6, -0.6)),
                   left_foot=dict(at=(0.062, 0.115), yaw=-12, pitch=0, lift=0.0), right_foot=dict(at=(-0.070, -0.110), yaw=-72, pitch=0, lift=0.0))
    del ready["left"], ready["right"]
    always = lambda t: 1.0
    c.add("Ready", 2.6, ready, tune=with_bow(lambda t, q: change(breathe(q, t, 2.6, 2.0, 0.6), shot=dict(at=(q["shot"]["at"][0], q["shot"]["at"][1] + 0.004 * wave(t, 2.6), q["shot"]["at"][2]))), string=always, ready=always))

    # On the way he carries the bow level at his side.
    def carried(length, swing, high=0.0):
        def more(t, q):
            a = wave(t, length, 0.25)
            return change(q, left=fist(who, "Left", (0.198, 0.500 + high + 0.004 * wave(t, length, 0.1, 2), 0.055 + swing * a), (-0.10, 0.10 + 0.05 * a, 1), (0.10, -1, 0.05), pole=(0.8, 0.1, -1), on="chest"), weapon_l=(-70, 0, 0))
        return more

    walk = dict(hips=(0, 0, 0), turn=(0, 0, 0), spine=(0, -3, 0), look=(0, -1, 0), shoulders=(0, 0))
    c.add("Walk", 1.1, walk, base="Walk_Loop", base_time=lambda t: t * 1.3333 / 1.1, tune=with_bow(strut(1.1, 4, 3, 5, 0.008, line=1.0, more=carried(1.1, 0.030))))
    pace = 21 / 30
    run = dict(hips=(0, 0, 0), turn=(0, 0, 0), spine=(0, -2, 0), look=(0, -2, 0), shoulders=(0, 0))
    c.add("Run", pace, run, base="Jog_Fwd_Loop", base_time=lambda t: t * 0.9333 / pace, tune=with_bow(strut(pace, 3, 3, 4, 0.006, line=0.9, more=carried(pace, 0.045, 0.045))))

    # He speaks with few words: an open hand, a look into the distance, a fist on the heart.
    loose = change(stand, right=respace(who, stand, "Right", "chest", point=0.0))
    offer = change(loose, spine=(2, 2, -2), look=(-4, 1, 2), right=dict(at=(-0.180, 0.590, 0.190), pole=(-0.8, -0.9, -0.3), fingers=(-0.15, 0.1, 1), thumb=(-0.9, 0.3, 0.0), grip=0.25))
    offer_low = change(offer, look=(-4, 3, 2), right=dict(at=(-0.182, 0.570, 0.188)))
    far = change(loose, spine=(-10, -2, -2), look=(-34, -3, 0), right=dict(at=(-0.262, 0.735, 0.150), pole=(-0.7, -1, -0.3), fingers=(-0.70, 0.15, 0.7), thumb=(0.1, 1, -0.1), grip=0.35, point=1.0))
    far_out = change(far, look=(-40, -4, 0), right=dict(at=(-0.285, 0.745, 0.135), fingers=(-0.80, 0.12, 0.6)))
    heart = change(loose, spine=(2, 1, 0), look=(6, 5, 2), right=dict(at=(0.012, 0.705, 0.135), pole=(-1, -0.6, 0.0), fingers=(0.93, 0.32, -0.12), thumb=(-0.25, 0.92, 0.1), grip=0.85))
    heart_low = change(heart, look=(6, 7, 2), right=dict(at=(0.010, 0.700, 0.140)))
    talk = Keys([(0, offer, "flow"), (0.45, offer_low, "flow"), (0.9, offer, "flow"), (1.55, far, "flow"), (2.0, far_out, "flow"), (2.35, far, "flow"), (3.05, heart, "flow"), (3.4, heart_low, "flow"), (3.75, heart, "flow"), (4.25, change(offer, look=(3, 2, 0)), "flow"), (5, offer, "flow")], loop=True)
    c.add("Talk", 5, talk, tune=with_bow(lambda t, q: breathe(q, t, 2.5, 0.7, 0.3)))

    # The greeting of the hunters: fist to the heart, then the open hand held out to the side, and a nod.
    beat = change(heart, look=(2, 3, 0))
    opened = change(loose, spine=(-4, -1, -2), look=(0, 0, 0), right=dict(at=(-0.215, 0.700, 0.200), pole=(-0.8, -1, -0.2), fingers=(-0.25, 0.55, 0.8), thumb=(-0.85, 0.35, -0.4), grip=0.10))
    nod = change(opened, spine=(-3, 6, -2), look=(0, 11, 0), right=dict(at=(-0.210, 0.680, 0.205)))
    c.add("Greet", 2.2, Keys([(0, loose), (0.42, beat, "flow"), (0.62, change(beat, right=dict(at=(0.014, 0.702, 0.128))), "flow"), (1.05, opened, "flow"), (1.4, nod, "flow"), (1.62, opened, "flow"), (2.2, loose)]), tune=with_bow())

    # He pushes a strand from his face, holds your eyes over the bow, winks and touches his brow in parting.
    leaning = change(loose, hips=(0.022, -0.014, 0.004), turn=(10, 0, -3), spine=(2, 0, -5))
    comb = change(leaning, look=(-3, 7, 9), right=dict(at=(-0.085, 0.935, 0.085), pole=(-1, -0.2, 0.2), fingers=(0.30, 0.55, -0.75), thumb=(-0.25, -0.75, -0.5), grip=0.30))
    combed = change(leaning, look=(2, -2, 8), right=dict(at=(-0.100, 0.925, -0.005), pole=(-1, -0.1, 0.1), fingers=(0.35, 0.10, -0.95), thumb=(-0.10, -0.95, -0.15), grip=0.35))
    raising = change(leaning, look=(-1, 4, 5), right=dict(at=(-0.150, 0.700, 0.195), pole=(-0.95, -0.6, 0.0), fingers=(0.10, 0.55, 0.83), thumb=(-0.45, 0.72, -0.42), grip=0.3))
    down = change(leaning, look=(3, 3, 7), right=dict(at=(-0.165, 0.680, 0.190), pole=(-0.95, -0.6, 0.0), fingers=(0.10, 0.60, 0.80), thumb=(-0.50, 0.70, -0.42), grip=0.4))
    salute = change(leaning, look=(1, 4, 5), right=dict(at=(-0.110, 0.910, 0.105), pole=(-1, -0.8, 0.1), fingers=(0.55, 0.80, 0.0), thumb=(0.45, -0.35, -0.8), grip=0.25, thumb_grip=0.8))
    away = change(leaning, look=(0, -1, 4), right=dict(at=(-0.180, 0.880, 0.205), pole=(-0.9, -0.9, 0.0), fingers=(0.05, 0.85, 0.55), thumb=(0.8, 0.0, -0.45), grip=0.15))
    c.add("Charm", 3.2, Keys([(0, loose), (0.24, raising, "flow"), (0.50, comb, "flow"), (0.84, combed, "flow"), (1.22, down, "flow"), (1.70, salute, "flow"), (1.95, change(salute, look=(1, 5, 6)), "flow"), (2.22, away, "flow"), (2.45, change(away, look=(0, -2, 4)), "flow"), (3.2, loose)]), tune=with_bow())

    # Three arrows in one breath.
    full = change(ready, hips=(-0.004, -0.030, -0.012), turn=(-58, 0, -2), spine=(-20, -4, -2), look=(0, 0, -3), shoulders=(6, 8),
                  shot=dict(at=(-0.002, 0.832, 0.405), aim=(0.065, 0.0, 1.0), up=(0.10, 1.0, 0.0), draw=0.342, wrist=13.0, hand=0.0, roll=14.0, left_pole=(0.9, -0.5, 0.1), right_pole=(-0.9, 0.42, -0.9)), left_foot=dict(at=(0.058, 0.150), yaw=-16), right_foot=pivot(who, "Right", ready["right_foot"], -82))
    lift = change(full, hips=(-0.010, -0.050, -0.022), turn=(-50, 4, -3), spine=(-14, 2, -3), look=(0, 2, 0), shoulders=(3, 4), shot=dict(at=(0.030, 0.700, 0.330), aim=(0.10, -0.18, 1.0), up=(0.25, 1.0, 0.0), draw=0.150, roll=6.0, right_pole=(-0.9, 0.0, -0.8)), left_foot=dict(at=(0.060, 0.132), pitch=0, lift=0.012))
    half = change(full, shoulders=(6, 6), shot=dict(at=(0.002, 0.815, 0.395), draw=0.20, right_pole=(-0.9, 0.25, -0.9)))
    loosed = change(full, hips=(0.000, -0.032, 0.006), spine=(-23, -3, -2), shot=dict(at=(0.000, 0.836, 0.412), draw=0.385, beside=0.022, right_pole=(-0.9, 0.35, -1.0), grip=0.25))
    again = change(full, spine=(-15, -3, -2), shoulders=(6, 5), shot=dict(at=(0.000, 0.831, 0.408), draw=0.105, beside=0.0, right_pole=(-0.9, 0.15, -0.7), grip=0.8))
    stay = change(loosed, look=(0, 1, -2), shot=dict(at=(0.002, 0.822, 0.410), draw=0.375, beside=0.030, grip=0.30))
    lower = change(ready, spine=(-16, 5, 0), shot=dict(at=(0.032, 0.690, 0.315), draw=0.135, beside=0.004))
    frame = 1 / 30
    shots = [round(b / frame) * frame for b in beats["Strike"]]
    keys = [(0, ready), (0.27, lift, "flow"), (0.47, half, "flow"), (0.66, full, "flow"), (shots[0], change(full, hips=(-0.005, -0.030, -0.015), shot=dict(draw=0.347)))]
    for k, shot in enumerate(shots):
        keys.append((shot + 2 * frame, loosed, "flow"))
        if k < 2:
            keys += [(shot + 0.20, again, "flow"), (shot + 0.38, full, "flow"), (shots[k + 1], change(full, hips=(-0.005, -0.030, -0.014), shot=dict(draw=0.346)))]
    keys += [(shots[2] + 0.26, stay), (shots[2] + 0.50, lower, "flow"), (2.5, ready)]
    taken = lambda t: 1.0 if t <= shots[0] + 1e-4 or any(a + 0.195 <= t <= b + 1e-4 for a, b in zip(shots, shots[1:])) or t >= shots[2] + 0.48 else 0.0
    hum = lambda t: sum(0.020 * math.exp(-(t - s) * 16) * math.cos((t - s) * 75) for s in shots if s + 1e-4 < t < s + 0.19)
    nocked = lambda t: 1.0 if t <= shots[0] + 1e-4 else max([0.0] + [smoothstep(a + 0.20, a + 0.33, t) * (t <= b + 1e-4) for a, b in zip(shots, shots[1:])] + [smoothstep(shots[2] + 0.50, 2.48, t)])
    c.add("Strike", 2.5, Keys(keys), tune=with_bow(string=taken, ready=nocked, shiver=hum))

    # The bow goes up over his head, twice, and the fist with it.
    crouch = change(loose, hips=(0.0, -0.040, 0.0), turn=(0, 4, 0), spine=(0, 8, 0), look=(0, 6, 0), left=fist(who, "Left", (0.200, 0.600, 0.150), (0.05, 1, 0.1), (0.4, 0, 0.9), pole=(0.9, -0.7, -0.5), on="world"), right=dict(at=(-0.150, 0.640, 0.165), pole=(-0.9, -0.7, -0.3), fingers=(0.35, 0.8, 0.45), thumb=(0.65, 0.2, -0.75), grip=1.0))
    high = change(loose, hips=(0.0, 0.004, 0.012), turn=(0, -3, 0), spine=(-4, -9, 0), look=(0, -13, 0), shoulders=(10, 8), left=fist(who, "Left", (0.170, 1.130, 0.060), (-0.22, 1, -0.40), (0.4, 0.05, 0.9), pole=(1, -0.2, 0.3), on="world"),
                  right=dict(at=(-0.215, 0.905, 0.100), pole=(-0.9, -0.8, 0.0), fingers=(0.05, 1, 0.12), thumb=(0.85, 0.0, -0.4), grip=1.0))
    dip = change(high, hips=(0.0, -0.018, 0.008), spine=(-2, -4, 0), look=(0, -9, 0), left=fist(who, "Left", (0.185, 1.050, 0.075), (-0.14, 1, -0.32), (0.4, 0.05, 0.9), pole=(1, -0.3, 0.2), on="world"), right=dict(at=(-0.205, 0.845, 0.125)))
    sinking = change(loose, hips=(0.0, -0.012, 0.0), look=(0, -4, 0), left=fist(who, "Left", (0.215, 0.800, 0.110), (-0.05, 1, -0.10), (0.45, 0.0, 0.9), pole=(1, -0.5, -0.1), on="world"), right=dict(at=(-0.200, 0.690, 0.175), pole=(-0.9, -0.8, -0.2), fingers=(0.10, 0.35, 0.93), thumb=(0.30, 0.88, -0.35), grip=1.0))
    c.add("Cheer", 2.3, Keys([(0, loose), (0.30, crouch, "flow"), (0.62, high, "flow"), (0.86, dip, "flow"), (1.12, high, "flow"), (1.38, change(high, look=(0, -12, 0)), "flow"), (1.64, sinking, "flow"), (1.95, change(loose, left=staff(0.225, 0.10)), "flow"), (2.3, loose)]), tune=with_bow())
    p.clips = c
