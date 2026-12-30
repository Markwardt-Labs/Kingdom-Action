"""The hero after the relic: a mountain of muscle in the rags of his shirt and trousers, with long wild hair."""
import math

import numpy as np

import falls
import finery
import garments as g
import groom
import men
import rig
import surface
import tresses
from cast import soldier
from surface import Noise, Piece, catmull, lerp, smoothstep, unit

linen = dict(material="linen", color="#b59d7b", color2="#866a4c", fade=(0.5, 0.0), wear=0.35, dirt=0.8, light=0.28, shade=(0.48, 0.36, 0.30))
brown = dict(material="linen", color="#61412a", color2="#8a6540", fade=(0.45, 0.0), wear=0.5, worn=(2.0, 1.85, 1.6), dirt=0.8, light=0.25, shade=(0.40, 0.30, 0.26))


# The body.

def broaden(p, aim):
    """Builds the frame of a man of this weight: shoulders three heads wide, so that the arms hang beside the ribs and not in them, and then the muscles, each where it lies on a body."""
    men.widen(p, aim, 0.062, p.y("waist+0.08"), p.y("pit"), lift=0.022)
    h = p.h
    v = h.v
    move = np.zeros_like(v)

    def limb(bone, source, stops, lumps=(), inner=1.0):
        for side, s in g.sides:
            share = h.weight(f"{source}_{side[0].lower()}")
            a, b = p.joint[side + bone], p.joint[rig.aims[side + bone]]
            axis = b - a
            t = (v - a) @ axis / (axis @ axis)
            out = v - a - t[:, None] * axis
            angle = np.degrees(np.arctan2(out[:, 0] * s, out[:, 2]))
            grow = np.interp(t, *stops) - 1
            if inner < 1:
                # Between the legs there is no room to grow.
                grow = grow * lerp(inner, 1.0, smoothstep(-0.75, 0.1, np.sin(np.radians(angle))))
            step = out * grow[:, None]
            for at, turn, long, wide, high in lumps:
                away = (angle - turn + 180) % 360 - 180
                step += unit(out) * (high * np.exp(-((t - at) / long) ** 2 - (away / wide) ** 2))[:, None]
            move[:] += step * share[:, None]

    # Where along the limb and at which angle (0 in front, 90 outside, 180 behind) a muscle is thickest, how long and wide it is, and how high.
    limb("UpperArm", "upperarm", ([-0.3, 0.0, 0.3, 0.6, 0.85, 1.05], [1.10, 1.13, 1.12, 1.18, 1.14, 1.10]),
         ((0.12, 85, 0.24, 75, 0.039), (0.10, 20, 0.18, 40, 0.014), (0.12, 155, 0.18, 40, 0.014),  # The three heads of the shoulder.
          (0.62, 0, 0.20, 48, 0.024), (0.48, 140, 0.20, 42, 0.017), (0.54, -165, 0.24, 45, 0.018)))  # Biceps, and the two heads behind.
    limb("LowerArm", "lowerarm", ([-0.1, 0.1, 0.3, 0.6, 0.85, 1.0], [1.14, 1.22, 1.24, 1.18, 1.12, 1.08]),
         ((0.12, 50, 0.20, 50, 0.014), (0.24, -100, 0.20, 60, 0.012), (0.24, 130, 0.18, 45, 0.008)))
    limb("UpperLeg", "thigh", ([-0.2, 0.05, 0.3, 0.6, 0.85, 1.05], [0.98, 1.03, 1.12, 1.17, 1.16, 1.12]),
         ((0.46, 65, 0.22, 50, 0.012), (0.45, 10, 0.26, 40, 0.014), (0.78, -35, 0.13, 36, 0.013), (0.72, 60, 0.15, 36, 0.009), (0.45, 175, 0.26, 50, 0.012)), inner=0.25)
    limb("LowerLeg", "calf", ([-0.05, 0.2, 0.5, 0.8, 1.0], [1.14, 1.12, 1.10, 1.14, 1.18]), ((0.24, 150, 0.15, 45, 0.013), (0.27, -145, 0.16, 45, 0.015)))
    trunk = np.clip(sum(h.weight(b) for b in ("pelvis", "spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r")), 0, 1)
    line = [p.joint[b] for b in ("Hips", "Spine", "Chest", "UpperChest", "Neck")]
    middle = np.interp(v[:, 1], [q[1] for q in line], [q[2] for q in line])
    # Deep ribs over a waist as thick as his weight asks for, and hips no wider than it.
    heights = [p.y(m) for m in ("hip", "waist+0.08", "under-0.04", "bust", "pit", "shoulder", "neck")]
    move[:, 0] += v[:, 0] * (np.interp(v[:, 1], heights, [0.99, 1.13, 1.06, 1.04, 1.02, 1.0, 1.0]) - 1) * trunk
    move[:, 2] += (v[:, 2] - middle) * (np.interp(v[:, 1], heights, [1.0, 1.06, 1.08, 1.12, 1.12, 1.08, 1.0]) - 1) * trunk
    front, reach = p.apex[2], p.joint["LeftUpperArm"][0]
    whole = np.clip(trunk + h.weight("neck_01"), 0, 1)
    for s in (1, -1):
        lump = lambda *at, **more: (men.lump(v, *at, **more) * whole)[:, None]
        # The breast: a broad plate that runs up into the shoulder and ends in an edge below.
        move += lump((s * 0.120, p.y("bust-0.005"), front), (0.105, 0.070, 0.12), turn=s * 14) * (0, 0, 0.020)
        move += lump((s * 0.215, p.y("pit+0.015"), front - 0.05), (0.075, 0.070, 0.10)) * (s * 0.006, 0, 0.014)
        # The wings of the back, widest just below the armpits.
        wing = lump((s * (reach - 0.045), p.y("under+0.015"), middle.mean() - 0.045), (0.090, 0.125, 0.10))
        move += wing * (s * 0.022, 0, -0.010)
        # The slope from the neck to the shoulders, and what lies behind it.
        move += lump((s * 0.115, p.y("neck-0.045"), -0.005), (0.090, 0.060, 0.075)) * (0, 0.034, 0)
        move += lump((s * 0.085, p.y("shoulder-0.03"), -0.110), (0.085, 0.120, 0.070)) * (0, 0, -0.018)
    h.v += move
    p.prepare()


def sunlit(painter):
    """A layer for the skin: rags swing, so only a little of their shadow stays on arms, legs and chest."""
    source = painter.c.source
    weight = lambda *bones: sum(painter.c.of(source.weights[:, source.bones.index(b)]) for b in bones)
    limbs = weight(*(f"{b}_{s}" for b in ("upperarm", "lowerarm", "hand", "thigh", "calf") for s in "lr"))
    trunk = weight("pelvis", "spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r")
    o = painter.occlusion
    if o is not None:
        painter.occlusion = lerp(lerp(o, np.maximum(o, 0.74), smoothstep(0.2, 0.8, limbs)), np.maximum(o, 0.60), smoothstep(0.3, 0.9, trunk) * 0.8)


# Lines as (degrees around the arm, share of the way down).
vein_lines = {
    "upperarm": [[(26, 0.52), (18, 0.66), (24, 0.82), (12, 1.0)]],
    "lowerarm": [[(10, 0.0), (28, 0.2), (18, 0.42), (40, 0.62), (52, 0.95)], [(-20, 0.05), (-8, 0.25), (18, 0.42)], [(75, 0.12), (62, 0.32), (72, 0.5), (52, 0.72)], [(-35, 0.2), (-42, 0.45), (-20, 0.68), (-12, 0.95)],
                 [(120, 0.25), (108, 0.45), (72, 0.5)]],
}


def veins(amount=1.0):
    """A layer for the skin: veins on the arms, raised and lit but in the color of the skin."""
    from skin import curve_distance, limb_joints, rgb, source_joint, spline

    def paint(painter):
        source = painter.c.source
        weight = lambda b: painter.c.of(source.weights[:, source.bones.index(b)])
        ridge, side = np.zeros_like(painter.x), np.zeros_like(painter.x)
        wobble = 0.05 * painter.noise(painter.c.p, 3.1)
        for limb, lines in vein_lines.items():
            a, b = (source_joint(source, f"joint-l-{j}") for j in limb_joints[limb])
            axis = b - a
            length = np.linalg.norm(axis)
            q = np.stack([painter.ax, painter.y, painter.z], 1) - a
            along = q @ axis / length ** 2
            outward = np.array([-axis[1], axis[0], 0.0]) / np.hypot(axis[0], axis[1])
            rest = q - along[:, None] * axis
            angle = np.arctan2(rest @ outward, rest[:, 2])
            own = weight(f"{limb}_l") + weight(f"{limb}_r")
            size = np.average(np.linalg.norm(rest, axis=1), weights=own + 1e-9)
            own = own * smoothstep(0.1, 0.5, own)
            for line in lines:
                turn = (angle + math.pi) % (2 * math.pi) - math.pi
                d, t = curve_distance(turn * size + wobble, along * length + wobble, spline([(math.radians(x) * size, y * length) for x, y in line], 30))
                fade = own * (1 - smoothstep(0.7, 1.0, np.abs(t * 2 - 1)))
                ridge = np.maximum(ridge, np.exp(-(d / 0.030) ** 2) * fade)
                side = np.maximum(side, np.exp(-((d - 0.055) / 0.028) ** 2) * fade)
        painter.height += ridge * 0.0016 * amount
        painter.tint(side * 0.30 * amount, painter.look.get("shade", "#8a4a30"))
        painter.tint(ridge * 0.34 * amount, np.minimum(rgb(painter.look["skin"]) * 1.25 + 0.04, 1))
    return paint


# Torn cloth.

def gash(q, bone, stops, seed=0, rough=0.010):
    """A long tear on a limb as a field that is positive inside. Stops are (share of the way down, first and last angle), with 0 in front and 90 on the outer side."""
    a, t, r = q.polar(bone)
    length = np.linalg.norm(q.joint[bone] - q.joint[rig.aims[bone]])
    ts = [s[0] for s in stops]
    low, high = np.interp(t, ts, [s[1] for s in stops]), np.interp(t, ts, [s[2] for s in stops])
    middle = (low + high) / 2
    turn = np.radians((a - middle + 180) % 360 - 180) * np.maximum(r, 0.05)
    field = np.radians((high - low) / 2) * np.maximum(r, 0.05) - np.abs(turn)
    field = np.minimum(field, np.minimum(t - ts[0], ts[-1] - t) * length)
    noise = Noise(seed + 60)
    field += (noise(np.stack([a * 0.03, t * length * 26, t * 0 + seed], 1)) + 0.7 * noise(np.stack([a * 0.07, t * length * 60, t * 0 + seed + 5], 1))) * rough
    return np.where(q.limb(bone, -0.5, 1.5) < 0.19, field, -1.0)


guards = {"Thigh": ("UpperLeg", "LowerLeg", 0.092), "Shin": ("LowerLeg", "Foot", 0.066), "Waist": ("Hips", "Chest", 0.125), "Breast": ("Chest", "Neck", 0.13), "Arm": ("UpperArm", "LowerArm", 0.052)}


def guarded(p, spots, out, names, margin=0.032):
    """Moves the joints of a chain outward until they lie clear of the capsules with which the game keeps cloth and hair off the body (SwingRig). A joint inside one would throw its chain up."""
    size = p.joint["Head"][1] / 1.6
    spots = np.array(spots, float)
    for name in names:
        first, last, radius = guards[name]
        for side in ("Left", "Right") if name in ("Thigh", "Shin", "Arm") else ("",):
            a, b = p.joint[side + first], p.joint[side + last]
            way = unit(b - a)
            a, b = a + way * radius * size * 0.3, b - way * radius * size * 0.3
            for i, q in enumerate(spots):
                for _ in range(80):
                    near = a + (b - a) * np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
                    if np.linalg.norm(q - near) > radius * size + margin:
                        break
                    q = q + unit(out) * 0.004
                spots[i] = q
    return spots


def swinging(p, name, parent, spots):
    """A chain of bones that the game lets swing."""
    names, last = [], parent
    for j, q in enumerate(spots):
        bone = f"Cloth_{name}_{j}"
        p.sk.add(bone, last, q)
        last = bone
        names.append(p.sk.names.index(bone))
    return names


def tatter(p, name, top, out, length, points=3, seed=0, bone="Hips", chains=1, joints=2, rows=8, body=None, clear=0.02, drop=(0, -1, 0), lean=0.03, folds=0.010, uneven=0.6, fine=4, drift=0.03, sharp=1.15, weights=None, hold=0.35, guard=(), **looks):
    """A torn piece of cloth that hangs from a line and ends in long uneven points. It swings on bones of its own."""
    r = np.random.default_rng(seed)
    body = body or p.body
    columns = points * fine + 1
    u = np.linspace(0, 1, columns)
    pick = lambda x: np.stack([np.interp(u, np.linspace(0, 1, len(x)), np.asarray(x, float)[:, k]) for k in range(np.shape(x)[1])], 1)
    top, out = catmull(top, columns), unit(pick(np.broadcast_to(out, np.shape(top))))
    drop = unit(np.asarray(drop, float))
    # The points lie on columns, so that they end sharp.
    peak = np.clip(np.round((np.arange(points) + 0.5 + r.uniform(-0.25, 0.25, points)) * fine), 1, columns - 2) / (columns - 1)
    high = r.uniform(1 - uneven, 1.0, points)
    high[r.integers(points)] = 1.0
    # Two points as long as each other on neighboring columns would make one blunt end.
    for i in range(1, points):
        if peak[i] - peak[i - 1] < 2.5 / (columns - 1):
            high[i if high[i] < high[i - 1] else i - 1] *= 0.55
    reach = np.abs(u[:, None] - peak) * points / r.uniform(0.95, 1.5, points)
    spikes = high * np.clip(1 - reach, 0, 1) ** sharp
    notch = np.interp(u, np.linspace(0, 1, points + 2), r.uniform(0.10, 0.28, points + 2))
    long = length * np.maximum(spikes.max(1), notch)
    nearest = np.abs(u[:, None] - peak).argmin(1)
    aside = r.uniform(-1, 1, points)[nearest] * drift + (peak[nearest] - u) * np.linalg.norm(np.diff(top, axis=0), axis=1).sum() * 0.35
    s = np.linspace(0, 1, rows)[:, None]
    across = unit(np.gradient(top, axis=0))
    wave = np.sin(u * points * math.pi * 1.7 + seed) + 0.5 * np.sin(u * points * math.pi * 3.1 + seed * 2.3)
    share = long / length
    grid = top[None] + drop * (long * s)[..., None] + out * (lean * s * share + folds * wave * np.minimum(s * 1.6, 1))[..., None] + across * (aside * s ** 1.7)[..., None]
    flat = grid.reshape(-1, 3)
    for _ in range(2):
        spots, normals, near = body.nearest(flat)
        away = ((flat - spots) * normals).sum(1)
        want = clear * np.repeat(np.minimum(np.linspace(0, 1, rows) * 3 + hold, 1), columns)
        flat = flat + (normals + np.tile(out, (rows, 1))) * 0.5 * np.maximum(want - away, 0)[:, None] * 1.3
    grid = flat.reshape(rows, columns, 3)
    far = (long * s / length).reshape(-1)
    U = np.tile(u, rows)
    made = []
    for c in range(chains):
        k = (c + 0.5) / chains * (columns - 1)
        i = int(round(k))
        spots = [lerp(top[i], top[i] + (grid[-1, i] - top[i]) / max(share[i], 0.3) * 0.85, j / joints) for j in range(joints)]
        made.append(swinging(p, f"{name}_{c}", bone, guarded(p, spots, out[i] * (1, 0, 1), guard)))
    w = np.zeros((len(flat), len(p.sk.names)))
    fixed = p.pad(np.tile(near[:columns] if weights is None else pick(weights), (rows, 1)))
    cs = np.clip(U * chains - 0.5, 0, chains - 1)
    c0 = np.floor(cs).astype(int)
    js = far * joints * 1.15 - 0.25
    j0 = np.floor(js).astype(int)
    index = np.array(made)
    for c, part in ((c0, 1 - (cs - c0)), (np.minimum(c0 + 1, chains - 1), cs - c0)):
        for j, x in ((j0, 1 - (js - j0)), (j0 + 1, js - j0)):
            amount = part * x
            w += fixed * (amount * (j < 0))[:, None]
            np.add.at(w, (np.arange(len(flat)), index[c, np.clip(j, 0, joints - 1)]), amount * (j >= 0))
    width = np.linalg.norm(np.diff(top, axis=0), axis=1).sum()
    fit = np.stack([U, 1 - far], 1)
    piece = Piece(flat, surface.grid_faces(rows, columns), w, surface.grid_uv(rows, columns) * (width, length), fit, surface="Cloth", **looks)
    if (piece.normals() * np.tile(out, (rows, 1))).sum() < 0:
        piece.flip()
    return p.add(piece)


def frayed(p, edges, wide=(0.03, 0.08), long=(0.03, 0.11), fall=0.9, lift=0.006, seed=0, body=None, keep=0.55, threads=0.35, rows=6, **looks):
    """Torn points and loose threads along the edges of cloth that follow the limb below them. An edge is a dict of places, normals and weights; where the cloth ends to is reckoned from its direction, or given as out."""
    r = np.random.default_rng(seed)
    body = body or p.body
    made = []

    def point(edge, along, out, a, b, high, power):
        q, n, w = edge["p"], edge["n"], p.pad(edge["w"])
        pick = lambda x, at: np.array([np.interp(at, along, x[:, k]) for k in range(x.shape[1])])
        first, last, m = pick(q, a), pick(q, b), (a + b) / 2
        way, normal, hold = unit(pick(out, m)), unit(pick(n, m)), pick(w, m)
        d = unit(way * 0.7 + np.array([0, -fall, 0]) + unit(last - first) * r.uniform(-0.3, 0.3))
        x = np.linspace(0, 1, rows)[:, None]
        root = lerp(first, last, r.uniform(0.3, 0.7))
        base = np.stack([first, root, last]) - way * 0.005 + normal * 0.0012
        spine = root + d * high * x + unit(last - first) * (r.uniform(-0.2, 0.2) * high * np.sin(x * math.pi * 0.8))
        # Hollow sides, as a torn thread leaves them.
        grid = spine[:, None] + (base - root)[None] * ((1 - x) ** power)[..., None]
        flat = grid.reshape(-1, 3)
        spots, normals, near = body.nearest(flat)
        away = ((flat - spots) * normals).sum(1)
        share = np.repeat(x[:, 0], 3)
        want = np.where(away < 0.05, lerp(np.maximum(away, lift), lift + r.uniform(0, 0.014), share), away)
        flat = flat + normals * (want - away)[:, None]
        weights = hold * (1 - share * 0.8)[:, None] + p.pad(near) * (share * 0.8)[:, None]
        piece = Piece(flat, surface.grid_faces(rows, 3), weights, surface.grid_uv(rows, 3) * (b - a, high), np.stack([np.tile([0, 0.5, 1.0], rows), 1 - share * 0.9], 1), surface="Cloth", **looks)
        if (piece.normals() @ normal).sum() < 0:
            piece.flip()
        made.append(piece)

    for edge in edges:
        q = edge["p"]
        out = edge.get("out", None)
        out = unit(np.cross(unit(np.gradient(q, axis=0)), edge["n"])) if out is None else out
        along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        s = r.uniform(0, 0.03)
        while s < along[-1] - 0.02:
            size = r.uniform(*wide)
            a, b = s, min(s + size, along[-1])
            s += size * r.uniform(0.7, 1.5)
            rise = np.interp((a + b) / 2, along, out[:, 1])
            # Upper edges have nothing that could hang from them.
            if rise > 0.35:
                continue
            if r.uniform() < keep:
                point(edge, along, out, a, b, r.uniform(*long) * lerp(0.6, 1.0, smoothstep(0.3, -0.6, rise)), r.uniform(1.2, 1.9))
            if r.uniform() < threads:
                c = r.uniform(a, b)
                point(edge, along, out, c, min(c + 0.007, along[-1]), r.uniform(0.03, 0.09), 0.5)
    if made:
        return p.add(surface.join(made))


def ribbon(p, points, width, lift=0.007, body=None, closed=False, seed=0, uneven=0.35, columns=6, every=0.014, crease=0.003, taper=0.0, **looks):
    """A strip of cloth that lies on the body along a line, with uneven edges. Returns it and its two edges for frayed."""
    body = body or p.body
    size = np.linalg.norm(np.diff(np.asarray(points, float), axis=0), axis=1).sum()
    line = catmull(points, max(int(size / every), 8), closed)
    spots, normals, _ = body.nearest(line)
    line = spots + normals * lift
    turn = (lambda x: (np.roll(x, 1, 0) + np.roll(x, -1, 0) + 2 * x) / 4) if closed else (lambda x: np.concatenate([x[:1], (x[:-2] + x[2:] + 2 * x[1:-1]) / 4, x[-1:]]))
    for _ in range(4):
        line, normals = turn(line), turn(normals)
    normals = unit(normals)
    t = unit(np.roll(line, -1, 0) - np.roll(line, 1, 0)) if closed else unit(np.gradient(line, axis=0))
    side = unit(np.cross(t, normals))
    r = np.random.default_rng(seed)
    count = len(line)
    s = np.linspace(0, 1, count, endpoint=not closed)
    knots = max(int(size / 0.045), 4)
    ragged = lambda: np.interp(s, np.linspace(0, 1, knots + 1), np.append(x := r.uniform(-1, 1, knots), x[0]))
    ends = np.ones(count) if closed or not taper else np.minimum(1, 0.15 + np.minimum(s, 1 - s) / taper)
    left, right = (width / 2 * (1 + uneven * ragged()) * ends for _ in range(2))
    x = np.linspace(0, 1, columns)
    across = lerp(-left[:, None], right[:, None], x[None])
    grid = line[:, None] + side[:, None] * across[..., None]
    flat = grid.reshape(-1, 3)
    spots, near_normals, w = body.nearest(flat)
    height = lift + crease * (np.sin(np.tile(x, count) * 11 + np.repeat(np.sin(s * 2 * math.pi * 3 + seed) * 2, columns)) + 1)
    away = ((flat - spots) * near_normals).sum(1)
    flat = flat + near_normals * np.maximum(height - away, 0)[:, None]
    grid = flat.reshape(count, columns, 3)
    f = surface.grid_faces(count, columns)
    uv = surface.grid_uv(count, columns) * (width, size)
    if closed:
        a = np.arange(columns - 1)
        f = np.concatenate([f, np.stack([a + (count - 1) * columns, a + 1 + (count - 1) * columns, a + 1, a], 1)])
        uv = np.concatenate([uv, uv[: columns - 1]])
    piece = Piece(flat, f, w, uv, np.stack([np.tile(x, count), np.ones(count * columns)], 1), surface="Cloth", **looks)
    if (piece.normals() * near_normals).sum() < 0:
        piece.flip()
    p.add(piece)
    w = w.reshape(count, columns, -1)
    edges = [dict(p=grid[:, k], n=normals, w=w[:, k], out=side * way) for k, way in ((0, -1), (-1, 1))]
    return piece, edges


# What he wears.

def trousers(p):
    """Burst over the thighs, open at the knees, in shreds down to the boots."""
    tears = [("RightUpperLeg", [(0.12, 50, 66), (0.19, 10, 96), (0.36, -22, 108), (0.62, -28, 112), (0.86, -26, 104), (1.02, -36, 92)], 1),
             ("RightLowerLeg", [(-0.10, -28, 92), (0.03, -40, 88), (0.10, -26, 60), (0.16, 0, 20)], 2),
             ("RightLowerLeg", [(0.30, 100, 112), (0.42, 78, 128), (0.58, 84, 122), (0.66, 98, 110)], 3),
             ("RightUpperLeg", [(0.50, 172, 178), (0.64, 160, 190), (0.80, 166, 186), (0.88, 176, 180)], 4),
             ("LeftUpperLeg", [(0.13, 74, 86), (0.23, 22, 102), (0.42, 4, 112), (0.70, -6, 106), (0.88, -14, 96), (1.02, -26, 80)], 5),
             ("LeftLowerLeg", [(-0.10, -20, 80), (0.02, -34, 74), (0.09, -12, 44), (0.14, 10, 20)], 6),
             ("LeftLowerLeg", [(0.26, 40, 52), (0.36, 26, 78), (0.54, 18, 86), (0.72, 24, 80)], 7),
             ("RightLowerLeg", [(0.34, -70, -60), (0.42, -92, -44), (0.52, -86, -50), (0.58, -72, -62)], 9),
             ("LeftLowerLeg", [(0.30, -160, -148), (0.40, -176, -128), (0.50, -168, -136), (0.56, -156, -146)], 10),
             ("LeftUpperLeg", [(0.70, -172, -166), (0.82, 172, 204), (0.95, 168, 206), (1.02, 182, 190)], 8)]
    noise = Noise(8)

    def torn(q):
        field = np.full(len(q.v), -1.0)
        for bone, stops, seed in tears:
            field = np.maximum(field, gash(q, bone, stops, seed))
        # Whatever happens to the legs, groin and seat stay covered.
        safe = q.v[:, 1] - (q.y("crotch") - 0.045)
        inner = q.y("crotch") - 0.10 - q.v[:, 1]
        field = np.where((np.abs(q.v[:, 0]) < 0.10) & (inner < 0), -1.0, field)
        behind = (np.abs(q.angle) > 100) & (safe > -0.05)
        field = np.where(behind, np.minimum(field, -0.01), field)
        low = np.maximum(q.polar("LeftLowerLeg")[1] * (q.v[:, 0] > 0), q.polar("RightLowerLeg")[1] * (q.v[:, 0] < 0))
        hem = np.where(q.v[:, 1] < q.joint["LeftLowerLeg"][1] - 0.05, (low - 0.60) * 0.49, -1.0) + noise(q.v * 24 + 3) * 0.028 + noise(q.v * 60 + 9) * 0.012
        return np.maximum(field, np.where(q.v[:, 1] < q.joint["LeftLowerLeg"][1] - 0.05, hem, -1.0))

    fold = g.creases(p, 1.0, 9)
    high = p.y("hip+0.09")
    knee, ankle, hip = p.joint["LeftLowerLeg"][1], p.joint["LeftFoot"][1], p.joint["LeftUpperLeg"][1]
    legs = np.minimum.reduce([p.limb(f"{s}{b}", -0.6, 1.3) for s in ("Left", "Right") for b in ("UpperLeg", "LowerLeg")])
    whole = np.maximum(np.minimum(legs, np.where(p.torso_share > 0.5, p.v[:, 1] - high, 1.0)), p.v[:, 1] - high)
    tears_field = torn(p)

    def offset(v, n):
        # Tight over the thighs that burst it, wide below the knees, where it falls over the boots.
        y = v[:, 1]
        room = np.clip(np.abs(v[:, 0]) / 0.05, 0.12, 1)
        loose = np.interp(y, [lerp(ankle, knee, 0.3), lerp(ankle, knee, 0.55), lerp(ankle, knee, 0.75), knee, lerp(knee, hip, 0.5), hip, high], [0.040, 0.034, 0.018, 0.015, 0.014, 0.014, 0.009])
        deep = np.interp(y, [lerp(ankle, knee, 0.4), knee, lerp(knee, hip, 0.4), hip, high], [0.014, 0.013, 0.008, 0.008, 0.005])
        return 0.004 + (loose + fold(v, (0.8, 1.9, 0.8), 8.5) * deep) * room

    piece = p.shell(np.maximum(whole, tears_field), offset=offset, smooth=4, least=0.005, surface="Cloth", rim=False, hide=False, **{k: v for k, v in brown.items() if k not in ("color2", "fade")})
    frayed(p, piece.loops, seed=4, **brown)
    # The skin deep below the cloth is left out.
    inside = np.maximum(np.minimum(legs, np.where(p.torso_share > 0.5, p.v[:, 1] - p.y("hip+0.05"), 1.0)), tears_field)
    p.hide(np.where(p.v[:, 1] < knee - 0.05, 1.0, inside), 0.05)
    # Strips that are still wound around knees and shins.
    for side, t, tilt, wide, seed in (("Right", 0.22, 0.045, 0.040, 1), ("Right", 0.50, -0.040, 0.034, 2), ("Left", 0.30, -0.045, 0.036, 3), ("Left", 0.53, 0.035, 0.040, 4)):
        limb = p.limb_body(side, "leg")
        a, b = p.joint[side + "LowerLeg"], p.joint[side + "Foot"]
        turn = np.linspace(0, 2 * math.pi, 24, endpoint=False)
        ring = []
        for x in turn:
            d = np.array([math.sin(x), 0, math.cos(x)])
            c = lerp(a, b, t) + (0, tilt * math.sin(x + seed), 0)
            ring.append(c + d * (limb.outer(c, d, 0.3) or 0.08))
        _, edges = ribbon(p, ring, wide, float(np.interp(t, [0.2, 0.4, 0.6], [0.030, 0.040, 0.048])), limb, True, seed + 50, uneven=0.5, **brown)
        frayed(p, edges, seed=seed + 60, long=(0.03, 0.08), body=limb, lift=0.03, **brown)
    # Shreds that swing, each from the edge of a tear: the bone, where along it, between which angles, and whether from below or above a tear.
    spots = [("RightUpperLeg", (0.25, 0.60), (-44, 4), 1, 0.25, 2), ("RightUpperLeg", (0.80, 1.0), (150, 200), 0, 0.17, 2), ("RightLowerLeg", (0.0, 0.25), (-34, 40), 0, 0.22, 3), ("RightLowerLeg", (0.0, 0.25), (40, 100), 0, 0.27, 2), ("RightLowerLeg", (0.45, 0.8), (-60, 40), 1, 0.17, 3), ("RightLowerLeg", (0.45, 0.8), (100, 200), 1, 0.17, 3),
             ("LeftUpperLeg", (0.25, 0.60), (-22, 24), 1, 0.24, 2), ("LeftUpperLeg", (0.85, 1.1), (160, 208), 0, 0.20, 2), ("LeftLowerLeg", (0.0, 0.25), (-26, 70), 0, 0.23, 3), ("LeftLowerLeg", (0.45, 0.8), (-120, -10), 1, 0.17, 3), ("LeftLowerLeg", (0.45, 0.8), (90, 180), 1, 0.18, 3)]
    for k, (bone, reach, angles, below, long, points) in enumerate(spots):
        side = "Left" if bone.startswith("Left") else "Right"
        found = torn_edge(p, piece, bone, reach, angles, below)
        if found is None:
            print("no edge for", bone, reach, angles)
            continue
        top, out, w = found
        tatter(p, f"Leg{side}{k}", top + out * 0.002, out, long, points, seed=k + 3, bone=bone, body=p.limb_body(side, "leg"), clear=0.030 if "Upper" in bone else 0.050, lean=0.022, folds=0.007, weights=w, guard=("Thigh", "Shin"), **brown)


def torn_edge(p, piece, bone, reach, angles, below, count=9):
    """The part of a tear's edge on one limb between two angles: places, directions away from the limb and weights. Below picks the edges that cloth ends at downward, otherwise those it ends at upward."""
    s = 1 if bone.startswith("Left") else -1
    a, b = p.joint[bone], p.joint[rig.aims[bone]]
    axis = b - a
    q, n, w = (np.concatenate([l[k] for l in piece.loops]) for k in ("p", "n", "w"))
    out = np.concatenate([np.cross(unit(np.gradient(l["p"], axis=0)), l["n"]) for l in piece.loops])
    t = (q - a) @ axis / (axis @ axis)
    d = q - a - t[:, None] * axis
    middle = sum(angles) / 2
    turn = (np.degrees(np.arctan2(d[:, 0] * s, d[:, 2])) - middle + 180) % 360 - 180
    ok = (t > reach[0]) & (t < reach[1]) & (np.abs(turn) < (angles[1] - angles[0]) / 2) & (q[:, 0] * s > 0) & ((out[:, 1] < 0.1) if below else (out[:, 1] > -0.1))
    if ok.sum() < 4:
        return None
    turn, q, d, w = turn[ok], q[ok], d[ok], w[ok]
    at = np.linspace(turn.min(), turn.max(), count)
    near = np.exp(-((at[:, None] - turn) / ((turn.max() - turn.min()) / count + 2.0)) ** 2)
    near /= near.sum(1, keepdims=True)
    return near @ q, unit(unit(near @ d) * (1, 0.2, 1)), near @ w


def shirt(p):
    """What is left of the shirt: open to the belt, without sleeves, hanging from what remains over the shoulders."""
    v = p.v
    low = p.y("hip+0.098")
    noise = Noise(5)
    tear = lambda k, a, b: noise(v * k + a) * b + noise(v * k * 2.6 + a) * b * 0.6
    front = v[:, 2] > p.spine(1.5)[2] + 0.02
    open_front = np.interp(v[:, 1], [low - 0.05, low, low + 0.05, low + 0.13, p.y("under"), p.y("bust"), p.y("shoulder+0.02"), p.y("neck")], [0.050, 0.034, 0.056, 0.115, 0.172, 0.178, 0.150, 0.100])
    cut = np.where(front, open_front - np.abs(v[:, 0]), -1.0) + tear(17, 1, 0.014)
    collar = np.where(front, -1.0, v[:, 1] - p.y("neck-0.035") - 0.02 * smoothstep(0.02, 0.10, np.abs(v[:, 0]))) + tear(20, 4, 0.010)
    arm = sum(p.vw[:, rig.index[f"{s}{b}"]] for s in ("Left", "Right") for b in ("UpperArm", "LowerArm"))
    joint = p.joint["LeftUpperArm"]
    hole = 0.120 - np.hypot(np.abs(v[:, 0]) - joint[0] - 0.040, (v[:, 1] - joint[1]) * 0.86) + tear(19, 7, 0.013)
    hole = np.where(arm > 0.45, 0.03, hole)
    trunk = np.where(p.torso_share + sum(p.vw[:, rig.index[f"{s}Shoulder"]] for s in ("Left", "Right")) > 0.3, v[:, 1] - p.y("neck"), 1.0)
    # In front it is still tucked in, at the sides and behind it hangs over the belt.
    bottom = low - 0.085 * smoothstep(24, 60, np.abs(p.angle)) + (tear(11, 12, 0.036) + tear(30, 2, 0.012)) * smoothstep(20, 50, np.abs(p.angle))
    field = np.maximum.reduce([trunk, cut, collar, hole, bottom - v[:, 1]])
    # Tears across the back.
    behind = ~front
    for x, y, wide, high, slant, seed in ((-0.085, p.y("bust-0.035"), 0.030, 0.105, 0.5, 1), (0.105, p.y("under-0.07"), 0.026, 0.085, -0.45, 2), (-0.030, low - 0.02, 0.026, 0.120, 0.10, 3), (0.15, low + 0.075, 0.02, 0.07, 0.2, 4)):
        dx, dy = v[:, 0] - x - (v[:, 1] - y) * slant, v[:, 1] - y
        ragged = noise(v * 30 + seed * 3) * 0.4 + noise(v * 70 + seed) * 0.25
        field = np.maximum(field, np.where(behind, (1 - np.hypot(dx / wide, dy / high) + ragged) * wide, -1.0))
    fold = g.creases(p, 1.0, 5)

    def loose(q, n):
        y = q[:, 1]
        angle = np.abs(np.degrees(np.arctan2(q[:, 0], q[:, 2] - p.spine(1.25)[2])))
        over = smoothstep(18, 45, angle)
        # It has grown too small for him: tight over ribs and back, and only over the belt a little loose.
        tucked = np.interp(y, [low - 0.02, low, low + 0.03, low + 0.08], [0.010, 0.013, 0.015, 0.009])
        hanging = np.interp(y, [low - 0.10, low - 0.03, low, low + 0.03, low + 0.08], [0.029, 0.028, 0.029, 0.019, 0.010])
        close = np.interp(y, [low + 0.08, low + 0.16, p.y("neck")], [0.0, -0.003, -0.004])
        return lerp(tucked, hanging, over) + close + fold(q, (1.6, 0.6, 1.6), 9) * np.interp(y, [low - 0.08, low + 0.05, low + 0.2, p.y("neck")], [0.011, 0.010, 0.0055, 0.003]) + 0.002

    piece = p.shell(field, offset=loose, smooth=3, least=0.004, hide=False, rim=False, surface="Cloth", **{k: x for k, x in linen.items() if k not in ("color2", "fade")})
    upper = [l for l in piece.loops if len(l["p"]) > 8]
    frayed(p, upper, seed=6, **linen)
    hem(p, low)
    return piece


def hem(p, low):
    """The torn tail of the shirt, that hangs over belt and hips in long points."""
    path, out = g.around(p, low - 0.030, 0.026, 120)
    degrees = np.degrees(np.arctan2(out[:, 0], out[:, 2]))
    order = np.argsort(degrees)
    degrees, path, out = degrees[order], path[order], out[order]
    pick = lambda x, at: np.stack([np.interp(at, np.concatenate([degrees - 360, degrees, degrees + 360]), np.tile(x[:, k], 3)) for k in range(3)], 1)
    body = p.limb_body("", "torso_legs")
    parts = (("Front0", 24, 60, 0.17, 2), ("Side0", 50, 106, 0.33, 3), ("Back0", 96, 152, 0.26, 3), ("Tail", 140, 208, 0.33, 3), ("Back1", 200, 260, 0.30, 3), ("Side1", 250, 310, 0.38, 3), ("Front1", 300, 336, 0.19, 2))
    for k, (name, first, last, long, points) in enumerate(parts):
        at = np.linspace(first, last, 12)
        d = pick(out, at)
        tatter(p, f"Hem{name}", pick(path, at) + d * 0.002 * (k % 2), d, long, points, seed=k + 11, bone="Hips", body=body, clear=0.034, hold=0.85, guard=("Waist", "Thigh"), lean=0.014, folds=0.009, rows=10, chains=1, uneven=0.62, **linen)


def sleeves(p):
    """The rest of the sleeves: slings around the bare arms, from which shreds hang: long ones behind the arm, and on its outer side short ones that end above the elbow, or they would run through it."""
    bands = (("Right", "UpperArm", 0.50, 0.038, 0.050, 1, ((58, 112, 0.17, 3), (150, 196, 0.36, 2))),
             ("Left", "UpperArm", 0.36, 0.028, -0.035, 3, ((100, 150, 0.17, 2),)), ("Left", "UpperArm", 0.80, 0.042, 0.040, 4, ((52, 106, 0.13, 3), (142, 190, 0.35, 2))))
    for side, bone, t, wide, tilt, seed, shreds in bands:
        s = 1 if side == "Left" else -1
        limb = p.limb_body(side, "arm")
        a, b = p.joint[side + bone], p.joint[rig.aims[side + bone]]
        axis = unit(b - a)
        front = unit(np.array([0, 0, 1.0]) - axis * axis[2])
        flank = unit(np.cross(axis, front))
        flank = flank * np.sign(flank @ np.array([s, 0.6, 0]))
        turn = np.linspace(0, 2 * math.pi, 28, endpoint=False)
        out = front * np.cos(turn)[:, None] + flank * np.sin(turn)[:, None]
        center = lerp(a, b, t)
        ring = np.array([center + axis * tilt * math.sin(x + seed) + d * ((limb.outer(center + axis * tilt * math.sin(x + seed), d, 0.3) or 0.08) + 0.01) for x, d in zip(turn, out)])
        _, edges = ribbon(p, ring, wide, 0.007, limb, True, seed, **linen)
        frayed(p, edges, seed=seed + 20, long=(0.02, 0.07), body=limb, **linen)
        for k, (first, last, long, points) in enumerate(shreds):
            at = np.radians(np.linspace(first, last, 9))
            d = front * np.cos(at)[:, None] + flank * np.sin(at)[:, None]
            place = lambda x: center + axis * (tilt * math.sin(x + seed) + wide * 0.10)
            top = np.array([place(x) + y * ((limb.outer(place(x), y, 0.3) or 0.08) + 0.010) for x, y in zip(at, d)])
            tatter(p, f"Sleeve{side}{seed}{k}", top, d, long, points, seed=seed * 7 + k, bone=side + bone, body=limb, clear=0.020, lean=0.055, folds=0.009, rows=10, guard=("Arm",), **linen)
    # What still ties them to the shoulders.
    for s, line, wide, seed in ((-1, ((0.175, "shoulder+0.035", 0.09), (0.290, "shoulder+0.01", 0.13), (0.400, "shoulder-0.07", 0.10), (0.458, "shoulder-0.15", 0.02)), 0.040, 5), (-1, ((0.175, "shoulder+0.05", -0.07), (0.295, "shoulder+0.02", -0.10), (0.405, "shoulder-0.09", -0.08), (0.455, "shoulder-0.16", -0.02)), 0.045, 6),
                                (1, ((0.175, "shoulder+0.05", -0.07), (0.295, "shoulder+0.02", -0.10), (0.395, "shoulder-0.08", -0.08), (0.442, "shoulder-0.13", -0.01)), 0.045, 7)):
        points = np.array([(s * x, p.y(y), z) for x, y, z in line])
        _, edges = ribbon(p, points, wide, 0.009, None, False, seed, taper=0.12, **linen)
        frayed(p, edges, seed=seed + 30, long=(0.02, 0.06), **linen)


def boots(p):
    """Big old boots that have slid down around the ankles in deep folds."""
    before = len(p.pieces)
    top = 0.60
    made = g.boots(p, top=top, offset=0.017, rows=58, columns=36, wrinkle=0.007, color="#5e3823", sole_color="#2b1a12", sole=0.024, heel_size=0, bulk=0.008, wear=0.7, dirt=0.9, folds=0.8, light=0.28)
    for piece in p.pieces[before:]:
        # Tips and ends of swept parts come without a layout of their own and would be painted black.
        if piece.uv is not None:
            bare = np.abs(piece.uv).sum((1, 2)) == 0
            corner = piece.v[np.where(piece.f < 0, piece.f[:, :1], piece.f)]
            flat = np.abs(np.cross(corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0]))[:, 1:2] > 1e-6
            piece.uv[bare] = np.where(flat[:, None], corner[..., [0, 2]], corner[..., [0, 1]])[bare] + 0.5
    noise = Noise(21)
    for boot in made:
        # The sole lies below the leather everywhere.
        boot.v[:, 1] = np.maximum(boot.v[:, 1], 0.012)
    for (side, s), boot in zip(g.sides, made):
        ankle, knee = p.joint[side + "Foot"], p.joint[side + "LowerLeg"]
        v = boot.v
        t = np.clip((v[:, 1] - ankle[1]) / (knee[1] - ankle[1]), 0, 1)
        middle = lerp(ankle, knee, t[:, None])
        out = (v - middle) * (1, 0, 1)
        angle = np.arctan2(out[:, 0] * s, out[:, 2])
        rise = v[:, 1] - ankle[1]
        high = rise + 0.020 * np.sin(angle + 0.8 * s + rise * 14) + 0.012 * noise(np.stack([np.cos(angle) * 2, np.sin(angle) * 2, rise * 6], 1))
        ridge = 1 - np.abs(np.sin(math.pi * high / 0.044)) ** 0.8
        amount = np.interp(rise, [-0.03, 0.01, 0.06, 0.16, 0.25, 0.33], [0.0, 0.5, 1.0, 0.95, 0.4, 0.15])
        v += unit(out) * ((ridge * 0.021 - 0.004) * amount)[:, None]
        # The rings that cross each other where the foot bends are laid out anew between the instep and the toes.
        rows = len(g.foot_path(p, side, top, 58)[0])
        grid = v[: rows * 36].reshape(rows, 36, 3)
        first, last = rows - 8 - 5, rows - 8 + 2
        for i in range(first + 1, last):
            grid[i] = lerp(grid[first], grid[last], (i - first) / (last - first))
        ball = p.joint[side + "Toes"]
        ahead = unit((ball - ankle) * (1, 0, 1))
        flank = np.cross((0, 1, 0), ahead)
        # A broad high cap over the toes.
        near = smoothstep(-0.13, 0.02, (v - ball) @ ahead)[:, None]
        v += flank * ((v - ball) @ flank)[:, None] * 0.16 * near + (0, 1, 0) * np.clip(v[:, 1:2] - 0.02, 0, 1) * 0.26 * near
        v[:, 1] = np.maximum(v[:, 1], 0.012)
        finery.calm(boot, smoothstep(-0.10, -0.05, (v - ball) @ ahead) * smoothstep(0.016, 0.03, v[:, 1]), 6)
        v = boot.v
        # The cap that closes the tip has corners of its own, which have to stay on the last ring.
        v[-37:-1] = v[(rows - 1) * 36 : rows * 36]
        v[-1] = v[-37:-1].mean(0) + ahead * 0.004
        far, across = (v - ball) @ ahead, (v - ball) @ flank
        for at, deep in ((-0.010, 0.006), (-0.040, 0.007), (-0.066, 0.005)):
            v[:, 1] -= deep * np.exp(-((far - at + 0.3 * across * s) / 0.009) ** 2) * smoothstep(0.045, 0.07, v[:, 1])
    for boot, piece in zip(made, [x for x in p.pieces[before:] if x.looks.get("color") == "#2b1a12"]):
        piece.looks.update(wear=0.15, rough=0.7, bump=0.15)
        relaid(piece, boot)
    return made


def relaid(sole, boot):
    """Lays a sole anew as one slab along the edge of the leather, round at the heel and at the toes and closed all around."""
    rim = sole.v.reshape(18, 6, 3)
    low = boot.v[boot.v[:, 1] < 0.056]
    back, front = low[:, 2].min() + 0.002, low[:, 2].max() + 0.001
    z = back + (front - back) * (1 - np.cos(np.linspace(0, math.pi, 18))) / 2
    edges = np.array([[f(low[np.abs(low[:, 2] - at) < 0.018, 0]) for f in (np.min, np.max)] for at in z])
    edges[1:-1] = (edges[:-2] + edges[2:] + 2 * edges[1:-1]) / 4
    middle, half = edges.mean(1), (edges[:, 1] - edges[:, 0]) / 2
    for end, deep in ((back, 0.050), (front, 0.075)):
        near = np.clip(1 - np.abs(z - end) / deep, 0, 1)
        half = np.minimum(half, np.interp(end + np.sign((back + front) / 2 - end) * deep, z, half) * np.sqrt(1 - (near * 0.95) ** 2.4))
    top = np.interp(z, [back, back + 0.10, front - 0.05, front], [0.032, 0.021, 0.021, 0.034])
    for column, (across, inset, high) in enumerate(((-1, 0, 1), (1, 0, 1), (1, 0, 0), (1, 0.004, 0), (-1, 0.004, 0), (-1, 0, 0))):
        rim[:, column] = np.stack([middle + across * np.maximum(half - inset, 0.003), top if high else np.full(18, 0.0 if inset else 0.003), z], 1)
    ends = np.array([[0, 1, 2, 5], [2, 3, 4, 5]])
    ends = np.concatenate([ends, ends + 17 * 6])
    sole.f = np.concatenate([sole.f[:-4], ends, ends[:, ::-1]])


tones = ("#585858", "#b4b4b4", "#eeeeee")


def hair(p, worn):
    """A mane: a ragged fringe down to the brows, thick locks beside the face that cover the ears, and long wild waves that fall over neck and shoulders onto the back, where they rest."""
    t = tresses.Tresses(p, tones[1], tip=tones[2], root=tones[0], seed=11, cap=0.6, vary=0.12, line=((0, 25, 45, 60, 72, 80, 92, 105, 130, 180), (41, 40, 34, 22, 6, -6, 4, -14, -36, -42)))
    h, r = t.h, t.r
    f = falls.Falls(p, h, t.cover, worn)
    h.body = f.ground
    size, eye = f.size, h.eye
    p.loose_below = p.y("chin")
    shoulder, neck = p.joint["LeftUpperArm"][1], p.joint["Neck"][1]
    jaw, low, reach = eye[1] - 1.7 * size, shoulder - 0.15, abs(p.joint["LeftUpperArm"][0])

    def drift(ahead, wide=1.0):
        """Straight down, and where the shoulders carry it to the front or to the back of them."""
        def to(q, n):
            s, x = np.sign(q[:, 0] + 1e-6), np.abs(q[:, 0])
            carried = smoothstep(0.10, 0.60, n[:, 1]) * smoothstep(eye[1] - 2.5 * size, neck, q[:, 1])
            # Nothing slides off the shoulder onto the arm.
            aside = lerp(0.24, 0.30, carried) * wide * smoothstep(0.0, 0.09, x)
            aside = lerp(aside, -0.35, smoothstep(0.52, 0.80, x / reach))
            return np.stack([s * aside, -1.0 + 0 * x, ahead * lerp(0.10, 1.9, carried)], 1)
        return to

    def hang(path, ahead, end, lift, wide=1.0, wild=0.030, **more):
        """Ends the way over the head at the jaw, lets the lock fall from there, and turns its tip up a little."""
        below = path[:, 1] < jaw
        path = path[: max(int(np.argmax(below)) if below.any() else len(path), 3)]
        path = f.settle(path, drift(ahead, wide), end, lift)
        # Beside the head nothing stands off farther than a thick head of hair does.
        spots, normals, _ = h.head.nearest(path)
        far = ((path - spots) * normals).sum(1) - 0.044
        path = tresses.even(path - normals * (np.maximum(far, 0) * smoothstep(neck - 0.02, jaw, path[:, 1]))[:, None], 3)
        s = np.linspace(0, 1, len(path))[:, None]
        _, normals, _ = f.ground.nearest(path)
        flick = smoothstep(0.78, 1.0, s) * r.uniform(0.2, 1.0) * wild
        t.guide(path + normals * flick + np.array([np.sign(path[-1, 0]) * 0.8, 0.3, 0]) * flick, **more)

    # The body of the hair, in two coats.
    comb = tresses.parted(part=0.006, side=0.55, back=0.85, down=0.2)
    for count, volume, lift, more in ((78, 0.020, 0.014, dict(front=48)), (30, 0.032, 0.030, dict(front=30, low=30))):
        kept = len(t.guides)
        t.grown(count, 0.50, comb, lift=0.45, volume=volume, gravity=0.42, layers=0.0, margin=9, messy=0.3, spread=0.35, **more)
        grown, t.guides = t.guides[kept:], t.guides[:kept]
        for path, looks in grown:
            # Above and behind the ears the locks from the crown lie over everything, and roots below them would only stick out.
            around, up = h.angles(path[0])
            if around < 140 and up < 42:
                continue
            # Longest in the middle of the back.
            hang(path, -1.1, low + r.uniform(-0.08, 0.11) + 0.09 * smoothstep(0.03, 0.15, abs(path[-1, 0])), lift + r.uniform(0, 0.012), 0.3, start=looks["start"] * 0.4, pinch=0.5)
    # Over the middle some go straight back, one to the left and one to the right, so that no parting opens there.
    for a, start, out, x in ((-1.5, 62, 0.022, 12), (2.5, 62, 0.030, -10), (8, 60, 0.026, 26), (-8, 60, 0.030, -28), (0.5, 60, 0.034, 4), (-4.5, 61, 0.028, -18), (5, 61, 0.027, 34)):
        x += r.uniform(-4, 4)
        path = t.on_head([(a, start + 5, -0.009), (a * 1.8 + x * 0.3, 77, out * 0.9), (a * 2 + x * 0.6, 84, out), (180 - x * 1.6, 76, out), (180 - x * 1.4, 56, out * 0.95), (180 - x * 1.5, 30, out * 0.9), (180 - x * 1.6, 2, out * 0.9), (180 - x * 1.7, -26, out)])
        hang(surface.catmull(path, 30), -0.8, low + r.uniform(-0.05, 0.05), 0.022 + r.uniform(0, 0.012), size=0.7, start=0.14, pinch=0.7, children=(0, 3, 2))
    # From the crown the sides come forward over the temples and fall in front of the ears, thickest beside the jaw. The first ones end where they touch the shoulders, the others lie behind them.
    for s in (1, -1):
        for a, start, side, out, ahead, end, big in ((14, 68, 71, 0.017, 0.0, 0.055, 0.60), (24, 66, 75, 0.029, 0.0, 0.020, 0.70), (32, 60, 79, 0.022, 0.0, 0.040, 0.75), (42, 62, 82, 0.040, 0.0, 0.000, 0.85), (52, 52, 87, 0.027, -0.6, 0.015, 0.85), (60, 58, 92, 0.044, -0.9, -0.020, 0.90),
                                                     (72, 46, 97, 0.030, -1.0, -0.030, 0.90), (82, 54, 103, 0.044, -1.1, -0.060, 0.95), (92, 40, 109, 0.030, -1.1, -0.090, 0.95), (104, 48, 116, 0.042, -0.9, -0.140, 0.95), (116, 38, 124, 0.030, -0.9, -0.170, 0.95)):
            a, start, side, out = a + r.uniform(-1.5, 1.5), start + r.uniform(-2, 2), side + r.uniform(-1.5, 1.5), out * r.uniform(0.9, 1.15)
            path = t.on_head([(s * a, start, -0.009), (s * lerp(a, side, 0.35), lerp(start, 30, 0.35), out * 0.9), (s * lerp(a, side, 0.72), lerp(start, 12, 0.72), out * 1.1), (s * side, 4, out), (s * (side + 1), -16, out + 0.002), (s * (side + 3), -36, out + 0.006)])
            hang(surface.catmull(path, 26), ahead, neck + end, 0.014 + r.uniform(0, 0.012), 0.2, 0.055 if ahead == 0 else 0.035, size=big, start=0.10, pinch=0.6, children=(1, 4, 3))
    chains = h.groups([q for q, _ in t.guides if np.ptp(q[:, 1]) > 0.18], (180, 145, -145, 60, -60), 3, shoulder + 0.01, parent="UpperChest")
    t.clumps(children=(1, 3, 2), widths=(0.056, 0.031, 0.012), spread=0.037, wave=0.034, wave_length=0.150, segments=(28, 34, 26), sides=(4, 4, 3), shades=(0.76, 1.0, 1.15), loose=0.012, least=0.008, swell=0.2, near=0.75, crowd=1.4)
    crosses = lambda q: ((np.abs(q[:, 0]) < 1.55 * size) & (q[:, 1] < eye[1] + 1.4 * size) & (q[:, 1] > eye[1] - 3.6 * size) & (q[:, 2] > eye[2] - 0.030)).any()
    h.pieces = [x for x in h.pieces if not crosses(x.v)]
    fringe(t)
    f.bind(chains, eye[1] - 1.8 * size, neck + 0.005, shoulder + 0.02, 0.10, 0.7)
    groom.rounded(p, h.pieces, 0.6)


def fringe(t):
    """Broad pointed locks that come forward from the crown and fall over the forehead, each to another height, the middle ones just above the brows. Three coats, so that no skin shows at their roots."""
    h, r = t.h, t.r
    for first, last, count, root, out, width, tip in ((-48, 48, 10, 68, 0.012, 0.034, 15), (-42, 42, 8, 74, 0.021, 0.034, 10), (-50, 50, 11, 71, 0.028, 0.017, 7)):
        for k in range(count):
            a = lerp(first, last, k / (count - 1)) + r.uniform(-2, 2)
            # All of it leans to one side a little, and the outer locks fall away along the temples.
            lean, far = 5 + 5 * math.sin(a * 0.19 + root), smoothstep(16, 44, abs(a))
            low = tip + r.uniform(-6, 7) - 14 * far
            b = a + lean + np.sign(a) * 5 * far
            path = t.on_head([(a * 0.7, root, -0.007), (a * 0.8, root - 8, out * 0.75), (a * 0.92, 48, out * 1.05), (lerp(a, b, 0.4), 34, out), (lerp(a, b, 0.75), lerp(34, low, 0.55), out * 0.82), (b, low, out * 0.55 + 0.003)])
            h.lock(surface.catmull(path, 24), width * r.uniform(0.85, 1.15), flat=0.34, segments=18, sides=5, taper=(0.25, 0.25), wave=0.0025, waves=1.2, shade=r.uniform(0.86, 1.08))


def make(source, aim):
    details = {"torso/torso-vshape": 1.0, "torso/torso-muscle-pectoral": 1.0, "torso/torso-muscle-dorsi": 1.0, "arms/upperarm-muscle": 0.75, "arms/upperarm-shoulder-muscle": 0.8, "arms/lowerarm-muscle": 0.6, "legs/upperleg-muscle": 0.9, "legs/lowerleg-muscle": 0.8,
               "stomach/stomach-tone": 0.9, "hands/hand-scale": 0.35, "hands/hand-fingers-diameter": 0.6, "neck/neck-scale-horiz": 0.9, "neck/neck-scale-depth": 0.6,
               "chin/chin-jaw-drop": 0.45, "chin/chin-width": 0.85, "chin/chin-prominent": 0.45, "chin/chin-bones": 0.6, "chin/chin-cleft": 0.6, "chin/chin-height": 0.15, "head/head-square": 0.65, "head/head-rectangular": 0.1,
               "cheek/cheek-bones": 0.45, "cheek/cheek-volume": -0.15, "nose/nose-scale-horiz": 0.10, "nose/nose-hump": 0.18, "nose/nose-width1": 0.25, "nose/nose-point": 0.05, "nose/nose-scale-vert": -0.15,
               "eyes/eye-scale": 0.25, "eyes/eye-height2": -0.10, "eyes/eye-corner2": 0.05, "eyebrows/eyebrows-trans": -0.35, "forehead/forehead-scale-vert": -0.25, "mouth/mouth-scale-horiz": 0.30, "mouth/mouth-upperlip-volume": -0.25, "mouth/mouth-angles": -0.15}
    look = dict(skin="#cf9068", muscle=1.0, limb_muscle=1.7, face_shine=0.45, cavity=0.65, face_cavity=0.9, shine=0.40, stubble=0.62, stubble_color="#43342b", stubble_grain=0.22, roughness=0.5, shade="#8f5030", flush=0.12, blush=0.08, nose=0.10, liner=0.14, lower_liner=0.1, socket=0.30, lips="#a8644e", lips_amount=0.32,
                brow={**soldier.male_brow("#2e1c10", 0.145, 0.08), "grain": 0.024, "tail": 0.35}, layers=[veins(0.75), sunlit, men.face_paint()])
    p = soldier.body(source, aim, "champion", dict(muscle=1.12, weight=0.60, height=0.7, proportions=1.0, details=details), look, head=1.10, hands=1.24, feet=1.22, sole=0.024, seed=2, tall=2.0, lashes="",
                     mood={"eyebrows-left-down": 0.30, "eyebrows-right-down": 0.30, "eye-left-slit": 0.12, "eye-right-slit": 0.12})
    broaden(p, aim)
    men.harden(p, jaw=0.65, cheeks=0.45, head=1.03)
    p.eye_bones()
    p.weapon_bones()
    trousers(p)
    worn = shirt(p)
    b = g.belt(p, p.y("hip+0.09"), width=0.048, thick=0.009, lift=0.016, material="leather", color="#5a3018", wear=0.8)
    front = b.path[np.argmax(b.path[:, 2])]
    p.place(g.buckle(0.058, 0.052, 0.006, color="#a8977c"), front, snap=False, out=(0, 0, 1), w=b.path_w[0])
    sleeves(p)
    boots(p)
    hair(p, [worn])
    g.hold(p, g.sword(0.74, 0.056, 0.19, 0.125, 0.022))
    return p


beats = {"Heavy1": 0.45, "Heavy2": 0.6, "AirLight": 0.18, "PlungeLand": 0.07, "BlockHit": 0.05, "Roar": (0.13, 1.35), "Hands": 2.1, "Heave": (0.7, 3.0), "Plant": 0.64, "DoorSmash": 0.62, "LeapOut": 0.34, "HeroLand": 0.05, "PatDown": (0.42, 0.76, 1.13, 1.36), "SetStone": (0.95, 1.55)}


def acts(p, libraries):
    """How he moves since the change: heavy, sure and strong, with a sword that weighs nothing."""
    from act import breathe, change, rotation
    from fights import Fighter, gait, lifted, nudge, shake, tremble
    from gestures import bump, hand
    from limbs import Limbs
    from moves import wave
    from surface import smoothstep
    import feats
    import squad

    f = Fighter(p, libraries, 0.795)
    rest = f.rest

    # Weight on the right leg, the chest up. The arms rest on the wings of his back, so they stand off below and the elbows stay bent; the sword beside him, the left fist half closed.
    stand = change(rest, slant=squad.aslant, hips=(-0.020, -0.012, 0.0), turn=(8, 0, 4), spine=(-3, -5, -5), look=(2, 6, 0), shoulders=(-2, -3),
                   left_foot=dict(at=(0.135, 0.045), yaw=26), right_foot=dict(at=(-0.098, -0.03), yaw=-18))
    stand["shaft"] = squad.stood_easy(f, stand, out=14.0, ahead=7.0, bend=27.0, pole=(-0.9, 0.0, -1))
    stand["left"] = squad.hanging_hand(f, stand, out=15.0, ahead=6.0, bend=30.0, grip=0.6, pole=(0.9, 0.0, -1))

    def idle(t, q):
        q = breathe(q, t, 4.6 / 2, 1.5, 0.0)
        a = wave(t, 4.6)
        q = nudge(q, hips=(0.005 * a, 0, 0), turn=(1.5 * a, 0, -1.0 * a), look=(9 * wave(t, 4.6, 0.12) + 4 * wave(t, 4.6, 0.3, 2), 1.5 * a, 0), left=(0, 0.004 * wave(t, 4.6, 0.1, 2), 0))
        # Now and then the loose fist lets the blade swing.
        return change(q, weapon_r=(0, 10 * bump(t, 2.0, 3.6) * wave(t, 0.8), 0))
    f.loop("Idle", 4.6, stand, tune=idle)
    stand = f.settled(stand)

    # He talks with the empty hand: wide open first, then as a loose fist before the chest.
    offered = lambda x, y, z=0.215: hand("Left", (x, y, z), (0.42, 0.10, 0.90), (-0.35, 0.93, 0.05), pole=(0.9, -0.7, -0.3), grip=0.12)
    meant = lambda y: hand("Left", (0.150, y, 0.225), (-0.55, 0.45, 0.70), (-0.25, 0.20, -0.95), pole=(1.0, -0.6, 0.0), grip=0.75)
    squad.talking(f, "Talk", 4.0, stand, [(0.45, dict(left=offered(0.235, 0.610), look=(5, 0, 3), spine=(2, -5, -4)), "flow"), (0.90, dict(left=offered(0.285, 0.585), look=(8, 4, 5), spine=(4, -3, -3)), "hold"), (1.45, dict(left=offered(0.225, 0.620), look=(-3, 0, 0), spine=(0, -5, -5)), "flow"),
                                          (1.90, dict(left=meant(0.640), look=(-7, 5, -2), spine=(-5, -2, -5)), "flow"), (2.15, dict(left=meant(0.610), look=(-7, 9, -2), spine=(-5, 0, -5)), "snap"), (2.55, dict(left=meant(0.630), look=(-4, 2, -1), spine=(-4, -4, -5)), "hold"),
                                          (3.10, dict(left=offered(0.250, 0.560, 0.180), look=(4, 3, 4), spine=(1, -4, -4)), "flow")],
                  tune=lambda t, q: nudge(breathe(q, t, 2.0, 1.5), hips=(0.005 * wave(t, 4.0), 0, 0)))

    # Left foot ahead, knees bent, the blade up beside him, the left hand open before the chest.
    ready = change(rest, hips=(0.0, -0.055, 0.0), turn=(-30, 6, 0), spine=(-4, 10, 0), look=(0, 3, 0),
                   shaft=dict(at=(-0.175, 0.585, 0.165), along=(0.30, 0.72, 0.62), edge=(0.1, -0.65, 0.75), on="chest", right_pole=(-0.9, -0.6, -0.4)),
                   left=hand("Left", (0.17, 0.60, 0.20), (0.05, 0.55, 0.85), (-0.45, -0.5, 0.6), pole=(0.9, -0.7, -0.2), grip=0.45),
                   left_foot=dict(at=(0.095, 0.125), yaw=2), right_foot=dict(at=(-0.115, -0.105), yaw=-48))
    ready = f.settled(ready)

    def threat(t, q):
        q = breathe(q, t, 2.0, 1.8)
        a, b = wave(t, 2.0, 0.05), wave(t, 2.0, 0.3)
        return nudge(q, hips=(0.004 * b, 0.005 * a, 0.004 * b), shaft=(0, 0.006 * a, 0.004 * b), left=(0.004 * b, 0.008 * wave(t, 2.0, 0.55), 0), turn=(1.2 * b, 0, 0))
    f.add("Ready", 2.0, ready, tune=threat)

    side_fist = dict(at=(0.225, 0.485, 0.055), pole=(0.9, 0.15, -0.9), fingers=(-0.10, -0.9, 0.45), thumb=(-0.5, 0.35, 0.8), grip=0.8, on="chest")
    walk = dict(hips=(0, -0.006, 0), turn=(0, 2, 0), spine=(0, -9, 0), look=(0, 0, 0), shoulders=(0, 0), left=side_fist,
                shaft=dict(at=(-0.235, 0.462, 0.045), along=(-0.22, -0.34, 0.92), edge=(0, -0.92, -0.38), on="chest", right_pole=(-0.9, 0.15, -0.8)))
    f.loop("Walk", 1.1, walk, base="Walk_Loop", base_time=lambda t: t * 1.33333 / 1.1, tune=gait(1.1, 5, 11, 3, 0.006, line=1.25, right=0.055, left=0.06))
    run = dict(hips=(0, 0, 0), turn=(0, 3, 0), spine=(0, -11, 0), look=(0, 2, 0),
               left=dict(at=(0.215, 0.555, 0.09), pole=(0.8, 0.1, -1), fingers=(-0.35, 0.1, 0.95), thumb=(-0.2, 0.95, 0.1), grip=1.0, on="chest"),
               shaft=dict(at=(-0.245, 0.515, 0.045), along=(-0.55, 0.22, 0.8), edge=(0, -0.95, 0.3), on="chest", right_pole=(-0.8, 0.1, -1)))
    f.loop("Run", 0.7, run, base="Jog_Fwd_Loop", base_time=lambda t: t * 0.93333 / 0.7, tune=gait(0.7, 5, 9, 3, 0.004, phase=0.37, line=1.15, right=0.07, left=0.11))

    # The overhead blow: up onto the back leg with both hands behind the head, then the whole body falls into the cut.
    ready = change(ready, shaft=dict(left=-0.085, left_pole=(0.9, -0.4, 0.1)), clasp=0.0)
    raised = change(ready, clasp=1.0, hips=(-0.012, -0.030, -0.045), turn=(-34, -8, 0), spine=(-10, -20, 0), look=(4, 4, 0), shoulders=(8, 8),
                    shaft=dict(at=(-0.035, 1.00, -0.02), along=(0.15, 0.10, -1), edge=(0, 1, 0.1), right_pole=(-0.9, 0.2, 0.5), left_pole=(0.9, 0.2, 0.5)), left_foot=dict(at=(0.095, 0.115), lift=0.085, pitch=-6))
    high = change(raised, hips=(-0.004, -0.018, 0.0), turn=(-20, -2, 0), spine=(-4, -14, 0), shaft=dict(at=(-0.025, 1.04, 0.10), along=(0.08, 0.92, -0.35), edge=(0, 0.35, 0.92)), left_foot=dict(at=(0.095, 0.17), lift=0.06, pitch=-14))
    cut = change(raised, hips=(0.0, -0.105, 0.055), turn=(-6, 18, 0), spine=(2, 26, 0), look=(0, 8, 0), shoulders=(0, 0),
                 shaft=dict(at=(-0.010, 0.665, 0.285), along=(0.0, 0.50, 0.86), edge=(0, -0.86, 0.5), right_pole=(-0.9, -0.5, 0.0), left_pole=(0.9, -0.5, 0.0)), left_foot=dict(at=(0.095, 0.175), lift=0.0, pitch=0), right_foot=dict(pitch=22))
    deep = change(cut, hips=(0.0, -0.130, 0.060), turn=(-4, 22, 0), spine=(4, 32, 0), look=(0, 2, 0), shaft=dict(at=(0.0, 0.565, 0.275), along=(0.03, 0.17, 0.98), edge=(0, -1, 0.05)))
    back = change(ready, hips=(0.0, -0.075, 0.02), clasp=0.25, turn=(-18, 10, 0), spine=(0, 16, 0), shaft=dict(at=(-0.13, 0.55, 0.235), along=(0.18, 0.25, 0.95), edge=(0, -0.95, 0.25)), left_foot=dict(at=(0.095, 0.15), lift=0.03))
    lift = change(raised, hips=(-0.010, -0.055, -0.03), turn=(-38, 2, 0), spine=(-12, -4, 0), clasp=0.75, shaft=dict(at=(-0.10, 0.79, 0.255), along=(0.25, 0.95, -0.1), edge=(0, 0.1, 1), right_pole=(-0.9, -0.3, 0.0), left_pole=(0.8, -0.6, 0.0)), left_foot=dict(at=(0.095, 0.12), lift=0.03, pitch=4))
    f.blow("Heavy1", [(0, ready), (0.14, lift, "flow"), (0.26, raised, "flow"), (0.355, high, "flow"), (0.45, cut, "snap"), (0.51, deep), (0.66, change(deep, hips=(0.0, -0.122, 0.058), look=(0, -2, 0))), (0.84, back, "flow"), (1.0, ready)],
           tune=lambda t, q: nudge(q, spine=(0, shake(t, 0.47, 2.0), 0), shaft=(0, 0.004 * shake(t, 0.47), 0)))

    # The finisher: wound up over the right leg, once around with the arm stretched out, and through whoever stands in front.
    wound = change(ready, hips=(-0.02, -0.095, -0.03), turn=(-66, 10, 0), spine=(-30, 6, 0), look=(-14, 4, 0), shaft=dict(at=(-0.255, 0.655, -0.02), along=(-0.55, 0.25, -0.8), edge=(-0.8, -0.1, 0.55), right_pole=(-0.7, -0.4, -0.7)),
                   left=dict(at=(0.02, 0.64, 0.24), fingers=(-0.8, 0.1, 0.5), thumb=(0.1, 1, 0), grip=0.7))
    around = change(wound, hips=(0.01, -0.035, 0.0), turn=(95, 6, 0), spine=(-28, 0, 0), look=(120, 4, 0), shaft=dict(at=(-0.365, 0.715, 0.10), along=(-0.92, 0.05, -0.35), edge=(-0.35, 0, 0.92), right_pole=(-0.4, -0.6, -0.7)),
                    left=dict(at=(0.20, 0.66, 0.10), fingers=(0.2, -0.2, 0.9), thumb=(0.2, 1, 0), grip=0.9), left_foot=dict(at=(0.085, 0.115), yaw=95, pitch=16), right_foot=dict(at=(-0.045, 0.165), yaw=75, lift=0.06, pitch=20))
    behind = change(around, hips=(0.01, -0.055, 0.0), turn=(232, 8, 0), spine=(-24, 2, 0), look=(300, 6, 0), left_foot=dict(at=(0.05, 0.215), yaw=215, lift=0.06, pitch=22), right_foot=dict(at=(0.0, 0.055), yaw=215, lift=0.0, pitch=18))
    struck = change(around, hips=(0.02, -0.125, 0.05), turn=(342, 13, 0), spine=(2, 10, 0), look=(360, 6, 0), shaft=dict(at=(-0.185, 0.655, 0.29), along=(-0.42, 0.36, 0.86), edge=(0.9, 0, 0.42), right_pole=(-0.8, -0.6, -0.2)),
                    left=dict(at=(0.27, 0.60, -0.02), fingers=(0.5, -0.5, 0.3), thumb=(0.3, 0.8, 0.5), grip=0.9), left_foot=dict(at=(0.115, 0.205), yaw=368, lift=0.0, pitch=0), right_foot=dict(at=(-0.125, -0.135), yaw=306, pitch=24))
    through = change(struck, hips=(0.03, -0.135, 0.055), turn=(376, 14, 0), spine=(30, 12, 0), look=(364, 4, 0), shaft=dict(at=(0.115, 0.625, 0.275), along=(0.90, 0.16, 0.42), edge=(0.42, 0, -0.9), right_pole=(-0.6, -0.8, 0.1)))
    past = change(through, turn=(382, 13, 0), spine=(36, 10, 0), shaft=dict(at=(0.14, 0.60, 0.245), along=(0.97, -0.15, 0.10), edge=(0.10, 0, -0.97)))
    turned = change(ready, turn=(ready["turn"][0] + 360, 6, 0), look=(360, 3, 0), left_foot=dict(yaw=362), right_foot=dict(yaw=312))
    f.blow("Heavy2", [(0, ready), (0.17, wound, "flow"), (0.24, change(wound, turn=(-58, 10, 0), hips=(-0.01, -0.10, -0.02), left_foot=dict(yaw=12, pitch=8))), (0.38, around, "flow"), (0.49, behind, "flow"), (0.60, struck, "flow"), (0.69, through, "flow"), (0.84, past),
                      (1.02, change(turned, hips=(0.0, -0.08, 0.01), turn=(348, 9, 0), shaft=dict(at=(-0.03, 0.56, 0.27), along=(0.45, 0.35, 0.8), edge=(0.2, -0.8, 0.3)), left_foot=dict(at=(0.105, 0.165), yaw=364), right_foot=dict(at=(-0.12, -0.12), yaw=309, lift=0.02)), "flow"), (1.2, turned)], hips=0.03, spine=0.02, look=0.0)

    # In the air: one wide cut with the legs drawn up.
    tucked = dict(left_foot=dict(at=(0.085, 0.035), lift=0.225, yaw=12, pitch=28), right_foot=dict(at=(-0.075, -0.13), lift=0.175, yaw=-14, pitch=58), hips=(0, 0.0, 0))
    air = change(ready, turn=(-34, 8, 0), spine=(-26, -8, 0), look=(0, 10, 0), shaft=dict(at=(-0.19, 0.935, 0.02), along=(-0.35, 0.75, -0.6), edge=(-0.2, 0.55, 0.8), right_pole=(-0.9, 0.1, -0.2)),
                 left=dict(at=(0.16, 0.70, 0.22), fingers=(-0.1, 0.4, 0.9), thumb=(-0.4, 0.85, 0), grip=0.35), **tucked)
    air_cut = change(air, turn=(8, 16, 0), spine=(14, 14, 0), look=(0, 14, 0), shaft=dict(at=(-0.03, 0.70, 0.315), along=(0.05, 0.15, 1), edge=(0.6, -0.8, 0.1), right_pole=(-0.8, -0.7, 0)), left=dict(at=(0.29, 0.585, -0.05), pole=(0.3, 0.1, -1), fingers=(0.8, -0.5, 0.2), thumb=(0.1, 0.4, 1), grip=0.7),
                     left_foot=dict(at=(0.085, 0.02), lift=0.20), right_foot=dict(at=(-0.075, -0.10), lift=0.20))
    air_past = change(air_cut, turn=(26, 18, 0), spine=(30, 14, 0), shaft=dict(at=(0.13, 0.655, 0.265), along=(0.95, 0.12, 0.28), edge=(0.28, -0.3, -0.9), right_pole=(-0.6, -0.8, 0.2)))
    f.blow("AirLight", [(0, air), (0.05, nudge(air, spine=(-6, -3, 0), shaft=(0, 0.01, -0.02))), (0.18, air_cut, "flow"), (0.29, air_past), (0.36, nudge(air_past, spine=(2, 0, 0))), (0.5, change(air, turn=(-14, 8, 0), spine=(-6, 2, 0), shaft=dict(at=(-0.21, 0.60, 0.17), along=(0.0, 0.35, 0.9), edge=(0, -0.9, 0.35)), left=dict(at=(0.22, 0.62, 0.12), pole=(0.9, -0.5, -0.4), fingers=(0.3, 0.1, 0.9))))], hips=0.02, spine=0.015, look=0)

    # Down with the blade first. The sword is turned round in the fist, so that along points to the pommel.
    flipped = (0, 180, 0)
    down = change(ready, clasp=1.0, hips=(0, 0, 0), turn=(0, 14, 0), spine=(0, 16, 0), look=(0, 34, 0), shoulders=(6, 6), weapon_r=flipped, shaft=dict(at=(-0.004, 0.60, 0.215), along=(0, 0.99, -0.12), edge=(1, 0, 0), on="world", left=0.085, right_pole=(-1, 0.15, 0.1), left_pole=(1, 0.25, 0.1)),
                  left_foot=dict(at=(0.085, -0.10), lift=0.235, yaw=14, pitch=50, pole=(0.45, 0, 1)), right_foot=dict(at=(-0.085, -0.17), lift=0.20, yaw=-14, pitch=62, pole=(-0.45, 0, 1)))
    down = f.settled(down)

    def fall(t, q):
        a = wave(t, 0.6)
        l, r = q["left_foot"], q["right_foot"]
        return change(nudge(q, hips=(0, 0.004 * a, 0), spine=(0.6 * wave(t, 0.6, 0.2, 2), 1.0 * a, 0), shaft=(0.001 * wave(t, 0.6, 0.1, 3), 0.003 * wave(t, 0.6, 0.2), 0)), left_foot=dict(lift=l["lift"] + 0.008 * wave(t, 0.6, 0.3)), right_foot=dict(lift=r["lift"] + 0.008 * wave(t, 0.6, 0.6)))
    f.add("Plunge", 0.6, down, tune=fall)
    deep_in = f.sword - 0.022
    stuck = dict(at=(-0.004, deep_in, 0.215), along=(0, 1, -0.02), edge=(1, 0, 0), on="world")
    one_knee = dict(left_foot=dict(at=(0.105, 0.135), lift=0.0, yaw=14, pitch=0, pole=(0.25, 0, 1)), right_foot=dict(at=(-0.095, -0.255), lift=0.0, yaw=-8, pitch=66, pole=(-0.2, -0.4, 1)))
    knelt = change(down, hips=(0.0, -0.252, -0.035), turn=(-6, 22, 0), spine=(4, 24, 0), look=(0, 24, 0), shoulders=(2, 2), shaft={**stuck, "right_pole": (-1, 0.0, -0.2), "left_pole": (1, 0.1, -0.2)}, **one_knee)
    ready_world = change(f.over(ready), clasp=0.0)
    ready_world = change(ready_world, shaft=dict(left=0.085), left=ready["left"])
    drawn = change(ready_world, clasp=0.15, hips=(0.0, -0.10, 0.0), turn=(-20, 14, 0), spine=(-2, 12, 0), weapon_r=(0, 60, 0), shaft=dict(at=(-0.12, 0.60, 0.25), along=(0.0, 0.9, 0.35), edge=(0.7, -0.35, 0.6), right_pole=(-0.9, -0.3, -0.2)), left_foot=dict(at=(0.10, 0.13), yaw=8), right_foot=dict(at=(-0.105, -0.15), yaw=-36, lift=0.02, pitch=14))
    f.blow("PlungeLand", [(0, change(down, hips=(0, -0.03, 0), shaft=dict(at=(-0.004, 0.50, 0.215)))), (0.07, change(knelt, hips=(0, -0.235, -0.03)), "snap"), (0.13, change(knelt, hips=(0, -0.268, -0.035), spine=(4, 32, 0), look=(0, 34, 0))), (0.38, knelt), (0.52, change(knelt, hips=(0, -0.17, -0.02), turn=(-12, 20, 0), spine=(0, 18, 0), look=(0, 10, 0), shaft=dict(at=(-0.02, deep_in + 0.10, 0.225)), right_foot=dict(at=(-0.10, -0.20), yaw=-24, pitch=40)), "flow"), (0.64, drawn, "flow"), (0.8, ready_world)], hips=0.02, spine=0.0, look=0.0,
           tune=lambda t, q: nudge(q, spine=(0, shake(t, 0.08, 3.0), 0)))

    # The guard: the blade across before the face, the left hand flat behind it.
    guard = change(ready, clasp=0.0, hips=(0, -0.075, -0.01), turn=(-22, 6, 0), spine=(10, 8, 0), look=(0, 6, 0), shaft=dict(at=(-0.165, 0.735, 0.265), along=(0.93, 0.36, 0.02), edge=(-0.36, 0.93, 0.25), right_pole=(-0.9, -0.7, -0.1)),
                   left=hand("Left", (0.088, 0.745, 0.235), (-0.25, 0.95, 0.12), (-0.1, 0.0, 1), pole=(0.9, -0.7, -0.1), grip=0.12))
    guard = f.settled(guard)
    f.add("Block", 1.6, guard, tune=lambda t, q: nudge(breathe(q, t, 1.6, 1.4), hips=(0.002 * wave(t, 1.6, 0.2), 0.003 * wave(t, 1.6), 0)))
    thrown = change(guard, hips=(0, -0.10, -0.055), turn=(-28, -4, 0), spine=(4, -8, 0), look=(0, 2, 0), shaft=dict(at=(-0.150, 0.745, 0.205), along=(0.93, 0.34, -0.06)), left=dict(at=(0.092, 0.75, 0.175)), left_foot=dict(pitch=-12))
    f.blow("BlockHit", [(0, guard), (0.055, thrown, "snap"), (0.12, change(thrown, hips=(0, -0.105, -0.06))), (0.35, guard)], hips=0, spine=0, look=0, tune=lambda t, q: nudge(q, shaft=(0, 0.006 * shake(t, 0.055), 0), left=(0, 0.006 * shake(t, 0.055), 0)))

    # From a ledge 2.35 m up and 0.35 m ahead, the sword lying on it under the right hand.
    ledge, ahead = 2.35 / f.tall, 0.35 / f.tall
    hang = change(rest, hips=(0.0, 0.012, 0.012), turn=(0, 3, 0), spine=(0, -4, 0), look=(0, -34, 0), shoulders=(16, 16),
                  shaft=dict(at=(-0.150, ledge + 0.006, ahead + 0.004), along=(-0.97, 0.03, 0.22), edge=(0.2, 0.2, 0.95), on="world", right_pole=(-0.8, -0.5, 0.1)),
                  left=hand("Left", (0.150, ledge - 0.006, ahead - 0.052), (0.02, 0.30, 0.95), (0, -0.95, 0.30), pole=(0.8, -0.5, 0.1), grip=0.62, on="world"),
                  left_foot=dict(at=(0.075, 0.075), lift=0.10, yaw=8, pitch=26, pole=(0.3, 0, 1)), right_foot=dict(at=(-0.075, 0.075), lift=0.20, yaw=-8, pitch=18, pole=(-0.35, 0, 1)))

    def dangle(t, q):
        a, b = wave(t, 2.4), wave(t, 2.4, 0.2)
        l, r = q["left_foot"], q["right_foot"]
        return change(nudge(q, hips=(0.008 * a, 0.004 * wave(t, 2.4, 0.1, 2), 0), turn=(2 * a, 1.2 * b, -2.0 * a), spine=(-1.5 * a, -1.2 * wave(t, 2.4, 0, 2), 1.5 * a)), left_foot=dict(at=(l["at"][0] + 0.010 * b, l["at"][1]), lift=l["lift"] + 0.006 * b), right_foot=dict(at=(r["at"][0] + 0.005 * b, r["at"][1])))
    f.loop("Hang", 2.4, hang, tune=dangle)

    # The picture on the cover: the sword planted before him, both hands on it, the chin up.
    top = f.sword - 0.003
    vigil = change(rest, weapon_r=(0, 90, 90), hips=(0, -0.076, -0.030), turn=(0, 5, 0), spine=(0, 14, 0), look=(12, -9, 0), shoulders=(-13, -13),
                   right=hand("Right", (-0.049, top + 0.0238, 0.105 - 0.043), (0.75, 0, 0.66), (0, -1, 0), pole=(-1, 0.1, -0.25), grip=0.42, on="world"),
                   left=hand("Left", (0.056, top + 0.050, 0.085), (-0.85, -0.12, 0.5), (-0.1, -1, -0.1), pole=(1, 0.1, -0.25), grip=0.42, on="world"),
                   left_foot=dict(at=(0.265, -0.01), yaw=36, pole=(0.5, 0, 1)), right_foot=dict(at=(-0.265, -0.01), yaw=-36, pole=(-0.5, 0, 1)))

    def watch(t, q):
        q = breathe(q, t, 3.0, 1.7)
        return nudge(q, look=(5 * wave(t, 6.0, 0.05), 1.5 * wave(t, 6.0, 0.3), 1.0 * wave(t, 6.0)), hips=(0.004 * wave(t, 6.0), 0, 0))
    f.loop("Vigil", 6.0, vigil, tune=watch)
    lifted(f)

    # Out of the air into a crouch, one fist on the floor; then up, wider and wider, and a roar at the ceiling.
    crouch = change(ready, clasp=0.0, hips=(0.0, -0.315, -0.03), turn=(-10, 34, 0), spine=(-4, 28, 0), look=(0, 48, 0), shoulders=(4, 4), shaft=dict(at=(-0.325, 0.36, -0.10), along=(-0.65, 0.05, -0.75), edge=(-0.6, -0.4, 0.5), on="world", right_pole=(-0.5, 0.6, -0.6)),
                    left=dict(at=(0.085, 0.072, 0.235), pole=(0.8, 0.2, -0.3), fingers=(-0.05, -1, 0.05), thumb=(-0.9, 0.05, 0.3), grip=1.0, on="world"), left_foot=dict(at=(0.165, 0.055), yaw=24, pole=(0.5, 0, 1)), right_foot=dict(at=(-0.135, -0.165), yaw=-22, pitch=48, pole=(-0.5, 0, 1)))
    drop = change(crouch, hips=(0.0, -0.10, -0.02), turn=(-10, 18, 0), spine=(-4, 10, 0), look=(0, 40, 0), shaft=dict(at=(-0.33, 0.70, -0.04), along=(-0.5, 0.6, -0.6)), left=dict(at=(0.17, 0.42, 0.20)), left_foot=dict(lift=0.10, pitch=20), right_foot=dict(lift=0.10))
    glare = change(crouch, hips=(0.0, -0.300, -0.03), spine=(-4, 20, 0), look=(4, 6, 0))
    wide = dict(left_foot=dict(at=(0.165, 0.055), yaw=26, pitch=0), right_foot=dict(at=(-0.150, -0.06), yaw=-34, pitch=0))
    swell = change(crouch, hips=(0.0, -0.13, -0.005), turn=(-6, 16, 0), spine=(-2, 20, 0), look=(2, 14, 0), shaft=dict(at=(-0.20, 0.46, 0.13), along=(-0.45, -0.35, 0.8), edge=(0, -0.9, -0.4), right_pole=(-0.9, 0.2, -0.4)), left=dict(at=(0.185, 0.46, 0.14), pole=(0.9, 0.2, -0.4), fingers=(-0.3, -0.8, 0.5), thumb=(-0.6, 0.4, 0.6)), **wide)
    roar = change(swell, hips=(0.0, -0.045, 0.012), turn=(-3, -8, 0), spine=(0, -24, 0), look=(0, -44, 0), shoulders=(10, 10), shaft=dict(at=(-0.335, 0.655, 0.035), along=(-0.72, 0.35, 0.60), edge=(0.2, -0.75, 0.6), right_pole=(-0.5, -0.9, -0.5)), left=dict(at=(0.305, 0.625, 0.035), pole=(0.6, -0.9, -0.5), fingers=(0.35, 0.75, 0.55), thumb=(0.75, -0.2, -0.3)))
    roar_more = change(roar, hips=(0.0, -0.035, 0.02), spine=(0, -31, 0), look=(0, -52, 0), shaft=dict(at=(-0.345, 0.685, 0.015)), left=dict(at=(0.315, 0.655, 0.015)))

    def rage(t, q):
        k = bump(t, 1.25, 2.55, 0.12)
        s = [k * tremble(t, 3.0, 1.0, n + 1) for n in range(4)]
        return nudge(q, spine=(1.2 * s[0], shake(t, 0.13, 3.0) + 1.2 * s[1], 0), look=(2.0 * s[2], 1.5 * s[3], 0), shaft=(0, 0.004 * s[0], 0.004 * s[1]), left=(0, 0.004 * s[2], 0.004 * s[3]))
    f.blow("Roar", [(0, drop), (0.13, crouch, "snap"), (0.19, change(crouch, hips=(0.0, -0.330, -0.03))), (0.48, crouch), (0.72, glare), (1.08, swell, "flow"), (1.36, roar, "flow"), (1.9, roar_more), (2.4, roar), (3.0, change(ready_world, left=f.over(ready)["left"]))], hips=0.03, spine=0.0, look=0.0, tune=rage)

    # Whose hands are these?
    stand_two = change(stand, clasp=0.0)
    look_left = change(stand_two, hips=(-0.012, -0.014, 0), turn=(4, 0, 2), spine=(0, 8, -2), look=(16, 30, 4), left=hand("Left", (0.105, 0.625, 0.215), (-0.32, 0.55, 0.78), (0.05, 0.8, -0.65), pole=(0.8, -0.9, -0.2), grip=0.16),
                       shaft=dict(at=(-0.185, 0.555, 0.19), along=(-0.50, -0.1, 0.86), edge=(0.3, -0.9, 0), right_pole=(-0.8, -0.7, -0.4)))
    turn_left = change(look_left, look=(18, 31, 6), left=hand("Left", (0.125, 0.635, 0.215), (-0.25, 0.62, 0.74), (-0.75, -0.35, 0.3), pole=(0.9, -0.7, -0.2), grip=0.10))
    look_right = change(look_left, spine=(-4, 9, 2), look=(-19, 32, -4), left=dict(at=(0.135, 0.585, 0.20), grip=0.22), shaft=dict(at=(-0.105, 0.665, 0.225), along=(-0.72, 0.62, 0.30), edge=(0.3, 0.0, 0.9), right_pole=(-0.8, -0.8, -0.2)))
    fist_up = change(look_left, hips=(-0.012, -0.006, 0), spine=(4, 2, 0), look=(12, 16, 3), shoulders=(4, 0), left=dict(at=(0.135, 0.705, 0.205), pole=(0.8, -0.9, 0.0), fingers=(-0.35, 0.92, 0.1), thumb=(0.9, 0.35, -0.1), grip=1.0), shaft=dict(at=(-0.20, 0.50, 0.13), along=(-0.35, -0.3, 0.88)))
    f.blow("Hands", [(0, stand_two), (0.55, look_left, "flow"), (0.95, turn_left, "flow"), (1.35, look_right, "flow"), (1.65, change(look_right, look=(-21, 33, -5), shaft=dict(at=(-0.110, 0.68, 0.225), along=(-0.6, 0.75, 0.22)))), (2.05, change(fist_up, left=dict(grip=0.35)), "flow"), (2.2, fist_up), (2.5, change(fist_up, left=dict(at=(0.135, 0.70, 0.20)))), (3.0, stand_two)], hips=0.0, spine=0.06, look=0.10,
           tune=lambda t, q: nudge(q, left=(0, 0.003 * tremble(t, 3.0, bump(t, 2.1, 2.7), 2), 0.002 * tremble(t, 3.0, bump(t, 2.1, 2.7), 3))))

    # A beam across his chest: under it, up with it, and away to the left.
    stand_world = change(f.over(stand), clasp=0.0)
    palms = lambda y, z, x=0.0, wide=0.17, up=(0, 1, 0.1): dict(left=hand("Left", (wide + x, y, z), (0.35, 0.15, 1), up, pole=(0.7, -1, 0.1), grip=0.4, on="world"), shaft=dict(at=(-wide + x, y + 0.03, z + 0.052), along=(-1, 0.03, 0.06), edge=(0, 0.1, 1), right_pole=(-0.7, -1, 0.1)))
    beam_feet = dict(left_foot=dict(at=(0.135, 0.075), yaw=18, pole=(0.4, 0, 1)), right_foot=dict(at=(-0.135, -0.055), yaw=-26, pole=(-0.4, 0, 1)))
    under = change(stand_world, hips=(0.0, -0.215, -0.02), turn=(-4, 14, 0), spine=(0, 6, 0), look=(0, 6, 0), shoulders=(6, 6), **palms(0.700, 0.150), **beam_feet)
    strain_up = change(under, hips=(0.0, -0.185, -0.008), turn=(-4, 10, 0), spine=(0, -2, 0), look=(0, -16, 0), shoulders=(10, 10), **palms(0.735, 0.150))
    risen = change(under, hips=(0.0, -0.035, 0.0), turn=(-2, 0, 0), spine=(0, -8, 0), look=(0, -20, 0), shoulders=(12, 12), **palms(0.985, 0.115))
    top = change(risen, hips=(-0.03, -0.010, 0.0), turn=(-8, -4, -4), spine=(-6, -12, -6), look=(10, -14, 0), shoulders=(16, 16), **palms(1.075, 0.075, -0.05))
    cast_off = change(risen, hips=(0.045, -0.055, 0.02), turn=(26, 4, 8), spine=(26, 4, 10), look=(48, 0, 4), shoulders=(8, 12), left=hand("Left", (0.375, 0.93, 0.15), (0.95, 0.3, 0.3), (0.6, -0.1, 0.6), pole=(0.3, -1, 0), grip=0.1, on="world"), shaft=dict(at=(0.155, 0.97, 0.255), along=(-0.55, 0.65, 0.55), edge=(0.7, 0.2, 0.6), right_pole=(-0.5, -1, 0.2)), right_foot=dict(pitch=22))
    away = change(cast_off, hips=(0.045, -0.065, 0.02), turn=(34, 8, 8), spine=(32, 10, 8), look=(58, 14, 4), left=dict(at=(0.365, 0.74, 0.12), fingers=(0.95, -0.3, 0.3)), shaft=dict(at=(0.165, 0.70, 0.29), along=(0.0, 0.35, 0.95), edge=(0.6, -0.7, 0.2)))

    def effort(t, q):
        k = bump(t, 0.6, 2.55, 0.25)
        s = [k * tremble(t, 4.0, 1.0, n) for n in range(4)]
        return nudge(q, hips=(0, 0.0018 * s[0], 0), spine=(0.8 * s[1], 0.8 * s[2], 0), look=(1.5 * s[3], 0, 0), shaft=(0, 0.0022 * s[1], 0), left=(0, 0.0022 * s[2], 0))
    f.blow("Heave", [(0, stand_world), (0.35, change(under, hips=(0, -0.13, -0.02), left=dict(at=(0.18, 0.58, 0.16)), shaft=dict(at=(-0.185, 0.60, 0.19), along=(-0.9, -0.2, 0.4))), "flow"), (0.7, under), (1.2, change(under, hips=(0, -0.205, -0.015), look=(0, -8, 0))), (1.8, strain_up, "flow"), (2.45, risen, "flow"), (2.75, top), (3.0, cast_off, "snap"), (3.2, away), (3.42, away), (4.0, stand_world)], hips=0.05, spine=0.02, look=0.0, tune=effort)

    # The sword turned round in the fist and driven into the ground.
    turned_up = change(stand_world, clasp=0.2, weapon_r=(0, 110, 0), hips=(-0.01, -0.01, -0.01), turn=(0, -2, 0), spine=(-6, -6, 0), look=(0, 12, 0), shaft=dict(at=(-0.13, 0.66, 0.21), along=(0.05, 0.95, 0.3), edge=(0.7, -0.3, 0.6), left=0.085, right_pole=(-0.9, -0.6, -0.2), left_pole=(0.9, -0.4, 0)), left=dict(at=(0.12, 0.66, 0.20), fingers=(-0.6, 0.3, 0.7), thumb=(0.1, 0.95, -0.2), grip=0.4), left_foot=dict(at=(0.115, 0.075), lift=0.02, yaw=20))
    aloft = change(knelt, hips=(0.0, 0.0, 0.01), turn=(-4, -4, 0), spine=(0, -14, 0), look=(0, 14, 0), shoulders=(8, 8), shaft=dict(at=(-0.004, 0.935, 0.205), along=(0, 1, 0.05), edge=(1, 0, 0), right_pole=(-1, -0.1, 0.2), left_pole=(1, 0.0, 0.2)), left_foot=dict(at=(0.105, 0.135), yaw=14, lift=0.05), right_foot=dict(at=(-0.09, -0.06), yaw=-14, pitch=12))
    driven = change(knelt, hips=(0.0, -0.255, -0.035), spine=(2, 20, 0), look=(0, 22, 0))
    f.blow("Plant", [(0, change(stand_world, shaft=dict(left=0.085))), (0.24, turned_up, "flow"), (0.46, aloft), (0.64, driven, "snap"), (0.72, change(driven, hips=(0, -0.266, -0.035), spine=(2, 27, 0), look=(0, 30, 0))), (1.6, change(driven, look=(0, 30, 0), spine=(2, 22, 0)))], hips=0.0, spine=0.0, look=0.0, tune=lambda t, q: nudge(q, spine=(0, shake(t, 0.65, 2.5), 0)))

    # By the fire, on a log, the sword leaning in his hand.
    seat = 0.42 / f.tall
    sit = change(rest, hips=(0.0, -0.30, -0.13), turn=(0, 8, 0), spine=(0, 34, 0), look=(0, 14, 0), shoulders=(-2, -2),
                 left=dict(at=(0.045, 0.262, 0.215), pole=(1, -0.1, -0.5), fingers=(-0.35, -0.75, 0.55), thumb=(-0.4, 0.4, 0.75), grip=0.4, on="world"),
                 shaft=dict(at=(-0.055, 0.300, 0.235), along=(-0.10, -0.76, 0.64), edge=(0, -0.64, -0.76), on="world", right_pole=(-1, -0.1, -0.5)),
                 left_foot=dict(at=(0.115, 0.125), yaw=16, pole=(0.45, 0, 1)), right_foot=dict(at=(-0.12, 0.085), yaw=-18, pole=(-0.45, 0, 1)))
    sit = f.settled(f.lying(sit, seat, ("seat",)))

    def by_fire(t, q):
        q = breathe(q, t, 4.0, 1.6)
        return nudge(q, look=(5 * wave(t, 8.0, 0.1), 3 * wave(t, 8.0, 0.35), 2 * wave(t, 8.0)), spine=(1.0 * wave(t, 8.0), 0, 0), left=(0, 0.003 * wave(t, 8.0, 0.2, 2), 0))
    f.add("Rest", 8.0, sit, tune=by_fire)
    feats.perform(f, Limbs(f), f.settled({**ready, "clasp": 0.0}), stand)
    p.clips = f.clips
