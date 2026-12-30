"""The hero after the relic: a mountain of muscle in the rags of his shirt and trousers, with long wild hair."""
import math

import numpy as np
from PIL import Image, ImageFilter

import cobbler
import faces
import flesh
import garments as g
import mane
import men
import muscles
import rig
import surface
from cast import soldier
from skin import curve_distance, spline
from surface import Noise, Piece, catmull, lerp, smoothstep, unit

linen = dict(material="linen", color="#c0ae8e", color2="#8a7454", fade=(0.5, 0.0), wear=0.35, dirt=0.75, light=0.30, shade=(0.50, 0.40, 0.35))
brown = dict(material="linen", color="#6a472c", color2="#8f6942", fade=(0.45, 0.0), wear=0.5, worn=(2.0, 1.85, 1.6), dirt=0.6, light=0.30, shade=(0.42, 0.31, 0.26))


# The body.

def sunlit(painter):
    """A layer for the skin: rags swing, so only a little of their shadow stays on arms, legs and chest."""
    source = painter.c.source
    weight = lambda *bones: sum(painter.c.of(source.weights[:, source.bones.index(b)]) for b in bones)
    limbs = weight(*(f"{b}_{s}" for b in ("upperarm", "lowerarm", "hand", "thigh", "calf") for s in "lr"))
    trunk = weight("pelvis", "spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r")
    o = painter.occlusion
    if o is not None:
        painter.occlusion = lerp(lerp(o, np.maximum(o, 0.74), smoothstep(0.2, 0.8, limbs)), np.maximum(o, 0.60), smoothstep(0.3, 0.9, trunk) * 0.8)


def lids(painter):
    """A layer for the skin: what an upper lid shows only while it is closed has the color of the skin around it, with a dark line along its edge. It lies folded away when the light is baked, and would be a dark hole at every blink."""
    source = painter.c.source
    share, far = np.zeros(len(source.vertices)), np.full(len(source.vertices), 9.0)
    for side in ("left", "right"):
        moved, by = source.target(f"expression/units/caucasian/eye-{side}-closure")
        share[moved] = np.maximum(share[moved], np.linalg.norm(by, axis=1))
        # Lashes grow from the edge.
        for lash in source.vertices[source.vertices_of(f"helper-{side[0]}-eyelashes-2")]:
            far[moved] = np.minimum(far[moved], np.linalg.norm(source.vertices[moved] - lash, axis=1))
    closing = painter.c.of(share)
    lid = smoothstep(0.08, 0.40, closing / closing.max())
    painter.tint(lid * 0.85, "#b2734f")
    painter.tint(smoothstep(0.35, 0.90, painter.c.of((far < 0.007).astype(float))) * 0.75, "#3a1c12")
    if painter.occlusion is not None:
        painter.occlusion = lerp(painter.occlusion, np.maximum(painter.occlusion, 0.85), lid)


def folds(painter):
    """A layer for the skin: where it is folded, no light from behind is caught. The joints of a raised arm turn what lies between arm and chest so far that it would shine all over, in a roar the mouth would glint inside, in its corners and along the folds beside it, and the edges of the lids would be bright lines around the eyes."""
    far = lambda x, y, z: np.sqrt((painter.ax - x) ** 2 + (painter.y - y) ** 2 + (painter.z - z) ** 2)
    painter.bare *= 1 - smoothstep(1.25, 0.75, far(1.48, 4.60, 0.30)) * smoothstep(0.55, 0.15, painter.lit)
    corner = smoothstep(0.10, 0.05, far(0.26, 6.615, 1.43))
    painter.bare *= 1 - corner
    # The corners of the mouth never close quite. As dark as the rest of its inside they would be two holes.
    painter.tint(corner * 0.85, "#a4644b")
    if painter.occlusion is not None:
        painter.occlusion = lerp(painter.occlusion, np.maximum(painter.occlusion, 0.72), corner)
    inside = Image.fromarray((painter.c.sheet(painter.mask("inside-mouth")) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(painter.c.size / 500))
    painter.bare *= 1 - np.maximum(smoothstep(0.05, 0.35, np.array(inside)[painter.c.filled] / 255), painter.mask("eyelids"))
    # A throat that shines looks wet.
    source = painter.c.source
    painter.bare *= 1 - 0.65 * smoothstep(0.35, 0.85, painter.c.of(source.weights[:, source.bones.index("neck_01")])) * smoothstep(-0.2, 0.3, painter.z)
    beside, _ = curve_distance(painter.ax / painter.eye[0], painter.v, spline([(0.52, -1.35), (0.82, -1.78), (1.02, -2.25), (1.04, -2.70)]))
    painter.bare *= 1 - smoothstep(0.34, 0.14, beside) * painter.front


def nipples(painter):
    """A layer for the skin: a little more color where the nipples are."""
    moved, by = painter.c.source.target("breast/nipple-point-decr")
    share = np.linalg.norm(by, axis=1)
    tip = share @ np.abs(painter.c.source.vertices[moved]) / share.sum()
    far = np.sqrt((painter.ax - tip[0]) ** 2 + (painter.y - tip[1]) ** 2 + (painter.z - tip[2]) ** 2)
    painter.tint(smoothstep(0.15, 0.09, far) * 0.42, "#a05a40")


# Lines as (degrees around the arm, share of the way down).
vein_lines = {
    "upperarm": [[(44, 0.24), (33, 0.36), (38, 0.47), (22, 0.62), (27, 0.80), (12, 1.0)]],
    "thigh": [[(-30, 0.16), (-14, 0.28), (-20, 0.38), (-34, 0.47), (-26, 0.58), (-30, 0.68)]],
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

guards = {"Thigh": ("UpperLeg", "LowerLeg", 0.092), "Shin": ("LowerLeg", "Foot", 0.066), "Waist": ("Hips", "Chest", 0.125), "Arm": ("UpperArm", "LowerArm", 0.068)}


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
    piece = Piece(flat, surface.grid_faces(rows, columns), w, surface.grid_uv(rows, columns) * (width, length), fit, surface="Cloth", sways=True, **looks)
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
    # It is pulled tight, so it runs nearly straight from edge to edge, as far out as the highest place below it. Edges that curl would shine in every light from behind.
    straight = lerp(grid[:, :1], grid[:, -1:], x[None, :, None])
    rise = ((grid - straight) * normals[:, None]).sum(2, keepdims=True).max(1, keepdims=True)
    grid = lerp(grid, straight + normals[:, None] * rise, 0.65)
    flat = grid.reshape(-1, 3)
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
    """Burst by his thighs and torn off there: ragged shorts that reach lower behind and inside than in front, a strip that still hangs down the back of each leg, and what is left below the knees, bound around the calves."""
    noise = Noise(8)
    high, crotch = p.y("hip+0.09"), p.y("crotch")
    knee, ankle, hip = p.joint["LeftLowerLeg"][1], p.joint["LeftFoot"][1], p.joint["LeftUpperLeg"][1]
    around = (-180, -135, -90, -50, -15, 20, 60, 95, 130, 180)
    # How far down the thigh the cloth reaches at each of these angles, then where the strip hangs and half its breadth.
    legs = {"Right": ((0.46, 0.45, 0.40, 0.33, 0.29, 0.24, 0.19, 0.22, 0.34, 0.46), -146, 0.024, 1), "Left": ((0.44, 0.46, 0.43, 0.37, 0.34, 0.30, 0.23, 0.20, 0.30, 0.44), 158, 0.028, 5)}

    def torn(q):
        """Where there is no cloth, as a field that is positive there."""
        field = np.full(len(q.v), -1.0)
        for side, (ends, strip, half, seed) in legs.items():
            own = q.limb(side + "UpperLeg", -0.6, 9) < 0.19
            a, t, r = q.polar(side + "UpperLeg")
            below, down, thin = q.polar(side + "LowerLeg")
            long, shin = (np.linalg.norm(q.joint[side + b] - q.joint[rig.aims[side + b]]) for b in ("UpperLeg", "LowerLeg"))
            rough = lambda x: 0.030 * noise(np.stack([x / 17, x * 0, x * 0 + seed], 1)) + 0.016 * noise(np.stack([x / 6.5, x * 0, x * 0 + seed + 4], 1))
            thigh = (t - np.interp(a, around, ends)) * long + rough(a)
            calf = (0.185 + 0.035 * np.sin(np.radians(below) + seed) - down) * shin + rough(below + 200) * 0.7
            on = np.where(t < 1, a, below)
            off = np.abs(np.radians((on - strip - 10 * np.sin(t * 7 + seed) + 180) % 360 - 180)) * np.where(t < 1, r, thin) - half * lerp(1.7, 0.8, smoothstep(0.4, 0.9, t)) + 0.35 * rough(t * 140 + seed * 9)
            field = np.where(own, np.minimum(np.minimum(thigh, calf), off), field)
            hem = (down - 0.60) * shin + noise(q.v * 24 + 3) * 0.028 + noise(q.v * 60 + 9) * 0.012
            field = np.where(own & (q.v[:, 1] < knee - 0.05), np.maximum(field, hem), field)
        # Whatever happens to the legs, groin and seat stay covered.
        field = np.where((np.abs(q.v[:, 0]) < 0.10) & (q.v[:, 1] > crotch - 0.10), -1.0, field)
        return np.where((np.abs(q.angle) > 100) & (q.v[:, 1] > crotch - 0.05), np.minimum(field, -0.01), field)

    fold = g.creases(p, 1.0, 9)
    limbs = np.minimum.reduce([p.limb(f"{s}{b}", -0.6, 1.3) for s in ("Left", "Right") for b in ("UpperLeg", "LowerLeg")])
    whole = np.maximum(np.minimum(limbs, np.where(p.torso_share > 0.5, p.v[:, 1] - high, 1.0)), p.v[:, 1] - high)
    tears = torn(p)

    def offset(v, n):
        # Gathered below the belt and standing off the thighs at their torn edge; baggy again around the calves.
        y = v[:, 1]
        room = np.clip(np.abs(v[:, 0]) / 0.05, 0.12, 1)
        loose = np.interp(y, [lerp(ankle, knee, 0.3), lerp(ankle, knee, 0.55), lerp(ankle, knee, 0.8), knee, lerp(knee, hip, 0.45), lerp(knee, hip, 0.7), hip, high], [0.030, 0.026, 0.016, 0.010, 0.020, 0.019, 0.014, 0.009])
        bunched = fold(v, (0.8, 1.9, 0.8), 8.5) * np.interp(y, [lerp(ankle, knee, 0.4), knee, lerp(knee, hip, 0.3)], [0.014, 0.010, 0.0])
        hanging = fold(v + 3, (1.7, 0.45, 1.7), 8.0) * np.interp(y, [knee, lerp(knee, hip, 0.35), hip, high], [0.0, 0.013, 0.011, 0.006])
        return 0.004 + (loose + bunched + hanging) * room

    def spanned(q, n, skin):
        """Cloth spans the seat and does not follow it into its middle."""
        behind = (q[:, 2] < p.joint["Hips"][2]) & (np.abs(q[:, 0]) < 0.12) & (q[:, 1] > crotch - 0.03)
        heights = np.linspace(crotch, high, 24)
        ridge = [q[behind & (np.abs(q[:, 1] - h) < 0.014) & (np.abs(q[:, 0]) > 0.05), 2].min() for h in heights]
        want = np.interp(q[:, 1], heights, ridge) + 0.012 * (1 - (q[:, 0] / 0.09) ** 2) + 0.05 * smoothstep(0.075, 0.11, np.abs(q[:, 0]))
        q[:, 2] = np.where(behind, lerp(q[:, 2], np.minimum(q[:, 2], want), smoothstep(crotch, crotch + 0.07, q[:, 1])), q[:, 2])
        return q

    piece = p.shell(np.maximum(whole, tears), offset=offset, smooth=4, least=0.005, shape=spanned, surface="Cloth", rim=False, hide=False, **{k: v for k, v in brown.items() if k not in ("color2", "fade")})
    frayed(p, piece.loops, seed=4, long=(0.03, 0.09), **brown)
    # The skin deep below the cloth is left out.
    inside = np.maximum(np.minimum(limbs, np.where(p.torso_share > 0.5, p.v[:, 1] - p.y("hip+0.05"), 1.0)), tears)
    p.hide(np.where(p.v[:, 1] < knee + 0.10, 1.0, inside), 0.09)
    # Strips that are wound around the calves and hold the rest there.
    for side, t, tilt, wide, seed in (("Right", 0.235, 0.022, 0.036, 1), ("Right", 0.40, -0.040, 0.030, 2), ("Right", 0.52, 0.036, 0.034, 6), ("Left", 0.245, -0.024, 0.036, 3), ("Left", 0.39, 0.040, 0.032, 5), ("Left", 0.53, -0.032, 0.036, 4)):
        limb = p.limb_body(side, "leg")
        a, b = p.joint[side + "LowerLeg"], p.joint[side + "Foot"]
        turn = np.linspace(0, 2 * math.pi, 24, endpoint=False)
        ring = []
        for x in turn:
            d = np.array([math.sin(x), 0, math.cos(x)])
            c = lerp(a, b, t) + (0, tilt * math.sin(x + seed), 0)
            ring.append(c + d * (limb.outer(c, d, 0.3) or 0.08))
        _, edges = ribbon(p, ring, wide, float(np.interp(t, [0.2, 0.4, 0.6], [0.025, 0.033, 0.038])), limb, True, seed + 50, uneven=0.5, **brown)
        frayed(p, edges, seed=seed + 60, long=(0.03, 0.08), body=limb, lift=0.03, **brown)
    # Shreds that swing, each from the edge of the cloth: the bone, where along it, between which angles, how long and with how many points.
    spots = [("RightUpperLeg", (0.10, 0.60), (-70, -22), 0.12, 2), ("RightUpperLeg", (0.10, 0.60), (-14, 34), 0.15, 2), ("RightUpperLeg", (0.05, 0.50), (44, 92), 0.20, 2), ("RightUpperLeg", (0.05, 0.60), (100, 160), 0.17, 3),
             ("LeftUpperLeg", (0.10, 0.60), (-64, -14), 0.16, 2), ("LeftUpperLeg", (0.10, 0.60), (-4, 44), 0.11, 2), ("LeftUpperLeg", (0.05, 0.50), (52, 104), 0.19, 3), ("LeftUpperLeg", (0.05, 0.60), (-160, -100), 0.14, 2),
             ("RightLowerLeg", (0.45, 0.8), (-60, 40), 0.12, 3), ("RightLowerLeg", (0.45, 0.8), (100, 200), 0.17, 3), ("LeftLowerLeg", (0.45, 0.8), (-120, -10), 0.12, 3), ("LeftLowerLeg", (0.45, 0.8), (90, 180), 0.18, 3)]
    for k, (bone, reach, angles, long, points) in enumerate(spots):
        side = "Left" if bone.startswith("Left") else "Right"
        found = torn_edge(p, piece, bone, reach, angles)
        if found is None:
            print("no edge for", bone, reach, angles)
            continue
        top, out, w = found
        # It comes out from under the edge.
        tatter(p, f"Leg{side}{k}", top - out * 0.007 + (0, 0.003, 0), out, long, points, seed=k + 3, bone=bone, body=p.limb_body(side, "leg"), clear=0.016 if "Upper" in bone else 0.040, lean=0.008 if "Upper" in bone else 0.018, folds=0.007, weights=w, guard=("Thigh", "Shin"), **brown)


def torn_edge(p, piece, bone, reach, angles, count=9):
    """The part of the edge that cloth ends at downward on one limb between two angles: places, directions away from the limb and weights."""
    s = 1 if bone.startswith("Left") else -1
    a, b = p.joint[bone], p.joint[rig.aims[bone]]
    axis = b - a
    q, n, w = (np.concatenate([l[k] for l in piece.loops]) for k in ("p", "n", "w"))
    out = np.concatenate([np.cross(unit(np.gradient(l["p"], axis=0)), l["n"]) for l in piece.loops])
    t = (q - a) @ axis / (axis @ axis)
    d = q - a - t[:, None] * axis
    middle = sum(angles) / 2
    turn = (np.degrees(np.arctan2(d[:, 0] * s, d[:, 2])) - middle + 180) % 360 - 180
    ok = (t > reach[0]) & (t < reach[1]) & (np.abs(turn) < (angles[1] - angles[0]) / 2) & (q[:, 0] * s > 0) & (out[:, 1] < 0.1)
    if ok.sum() < 4:
        return None
    turn, q, d, w = turn[ok], q[ok], d[ok], w[ok]
    at = np.linspace(turn.min(), turn.max(), count)
    near = np.exp(-((at[:, None] - turn) / ((turn.max() - turn.min()) / count + 2.0)) ** 2)
    near /= near.sum(1, keepdims=True)
    return near @ q, unit(unit(near @ d) * (1, 0.2, 1)), near @ w


def shirt(p):
    """What is left of the shirt but for its sleeves: it has burst over his chest and hangs around his waist, a ragged edge above the belt and the tails below it. Chest, shoulders, flanks and back are bare."""
    v = p.v
    low = p.y("hip+0.128")
    noise = Noise(5)
    # It ends in points, highest at the sides.
    turn = np.abs(p.angle)
    rest = np.interp(turn, [0, 22, 45, 80, 120, 150, 180], [0.010, 0.014, 0.036, 0.048, 0.034, 0.046, 0.030]) * (1 + 1.1 * noise(np.stack([p.angle / 13, p.angle * 0, p.angle * 0 + 4], 1)))
    tear = sum(noise(v * k + 12) * much for k, much in ((24, 0.006), (62, 0.0036), (144, 0.0015)))
    field = np.where(p.torso_share > 0.5, np.maximum(v[:, 1] - low - rest, low - 0.05 - v[:, 1]), 1.0) + tear
    fold = g.creases(p, 1.0, 5)

    def bagged(q, n):
        return 0.0045 + np.interp(q[:, 1], [low - 0.02, low + 0.01, low + 0.05, low + 0.12], [0.006, 0.015, 0.010, 0.0]) + np.maximum(fold(q, (1.8, 0.7, 1.8), 11), -0.4) * 0.006

    piece = p.shell(field, offset=bagged, smooth=2, least=0.003, hide=False, rim=False, surface="Cloth", **{k: x for k, x in linen.items() if k not in ("color2", "fade")})
    frayed(p, [l for l in piece.loops if len(l["p"]) > 8], wide=(0.025, 0.075), long=(0.015, 0.05), seed=6, keep=0.55, threads=0.08, **linen)
    tails(p, low)
    return piece


def tails(p, low):
    """The torn tails of the shirt, that hang from the belt over hips and seat, no two alike."""
    path, out = g.around(p, low - 0.058, 0.024, 120, taut=400)
    degrees = np.degrees(np.arctan2(out[:, 0], out[:, 2]))
    order = np.argsort(degrees)
    degrees, path, out = degrees[order], path[order], out[order]
    pick = lambda x, at: np.stack([np.interp(at, np.concatenate([degrees - 360, degrees, degrees + 360]), np.tile(x[:, k], 3)) for k in range(3)], 1)
    body = p.limb_body("", "torso_legs")
    for k, (first, last, long, points, seed) in enumerate(((24, 62, 0.20, 3, 11), (50, 94, 0.27, 3, 25), (84, 124, 0.19, 3, 13), (112, 166, 0.30, 4, 14), (158, 196, 0.21, 3, 31), (188, 246, 0.32, 4, 16), (236, 276, 0.22, 3, 17), (264, 306, 0.31, 3, 40), (296, 336, 0.21, 3, 19))):
        at = np.linspace(first, last, 12)
        d = pick(out, at)
        tatter(p, f"Tail{k}", pick(path, at) + d * 0.004 * (k % 2), d, long, points, seed=seed, bone="Hips", body=body, clear=0.034, hold=0.85, guard=("Waist", "Thigh"), lean=0.014, folds=0.010, rows=10, uneven=0.5, sharp=0.95, **{**linen, "dirt": 0.45})


def sleeves(p):
    """The rest of the sleeves: a rag knotted around each upper arm below the shoulder, with short shreds that end above the elbow on the outer side, or they would run through it, and a longer one behind the arm."""
    # On the inner side they lie lower, or they would run into the armpit.
    bands = (("Right", 0.48, 0.044, 0.018, 330, 1, ((62, 118, 0.12, 3), (150, 192, 0.21, 2))), ("Left", 0.43, 0.034, 0.022, 285, 3, ((96, 146, 0.12, 2), (160, 200, 0.18, 2))), ("Left", 0.54, 0.028, 0.016, 215, 4, ((40, 84, 0.08, 2),)))
    for side, t, wide, tilt, lowest, seed, shreds in bands:
        s = 1 if side == "Left" else -1
        limb = p.limb_body(side, "arm")
        a, b = p.joint[side + "UpperArm"], p.joint[side + "LowerArm"]
        axis = unit(b - a)
        front = unit(np.array([0, 0, 1.0]) - axis * axis[2])
        flank = unit(np.cross(axis, front))
        flank = flank * np.sign(flank @ np.array([s, 0.6, 0]))
        turn = np.linspace(0, 2 * math.pi, 28, endpoint=False)
        out = front * np.cos(turn)[:, None] + flank * np.sin(turn)[:, None]
        center = lerp(a, b, t)
        along = lambda x: center + axis * tilt * math.cos(x - math.radians(lowest))
        ring = np.array([along(x) + d * ((limb.outer(along(x), d, 0.3) or 0.08) + 0.01) for x, d in zip(turn, out)])
        _, edges = ribbon(p, ring, wide, 0.007, limb, True, seed, **linen)
        frayed(p, edges, seed=seed + 20, long=(0.02, 0.06), body=limb, **linen)
        for k, (first, last, long, points) in enumerate(shreds):
            at = np.radians(np.linspace(first, last, 9))
            d = front * np.cos(at)[:, None] + flank * np.sin(at)[:, None]
            place = lambda x: along(x) + axis * wide * 0.10
            top = np.array([place(x) + y * ((limb.outer(place(x), y, 0.3) or 0.08) + 0.010) for x, y in zip(at, d)])
            tatter(p, f"Sleeve{side}{seed}{k}", top, d, long, points, seed=seed * 7 + k, bone=side + "UpperArm", body=limb, clear=0.016, lean=0.030, folds=0.008, rows=9, guard=("Arm",), **linen)


def cuffs(p):
    """The cuffs of the shirt, still buttoned around his wrists and torn off below the elbow, with a strip of the sleeve wound over each of them."""
    noise = Noise(15)
    ends = [np.where(p.limb(side + "LowerArm", -0.2, 1.15) < 0.19, (t0 + 0.05 * np.sin(np.radians(p.polar(side + "LowerArm")[0]) + seed) + 0.055 * noise(np.stack([p.polar(side + "LowerArm")[0] / 26, p.v[:, 0] * 0, p.v[:, 0] * 0 + seed], 1)) - p.polar(side + "LowerArm")[1]) * 0.29, 9.0) for side, t0, seed in (("Left", 0.50, 2), ("Right", 0.60, 6))]
    wrist = np.minimum(*(np.where(p.limb(side + "LowerArm", -0.2, 1.15) < 0.19, (p.polar(side + "LowerArm")[1] - 0.955) * 0.29, 9.0) for side in ("Left", "Right")))
    fold = g.creases(p, 1.0, 21)
    down = np.where(p.v[:, 0] > 0, p.polar("LeftLowerArm")[1], p.polar("RightLowerArm")[1])

    def bunched(q, n):
        t = np.where(q[:, 0] > 0, *((q - p.joint[s + "LowerArm"]) @ (p.joint[s + "Hand"] - p.joint[s + "LowerArm"]) / ((p.joint[s + "Hand"] - p.joint[s + "LowerArm"]) ** 2).sum() for s in ("Left", "Right")))
        return 0.0055 + 0.004 * smoothstep(0.5, 0.9, t) + np.maximum(fold(q, (2.2, 0.7, 0.7), 13), -0.5) * 0.0045

    piece = p.shell(np.maximum(np.minimum(*ends), np.where(down > 0.3, wrist, 9.0)), offset=bunched, smooth=1, least=0.003, hide=False, surface="Cloth", **{k: x for k, x in linen.items() if k not in ("color2", "fade")})
    frayed(p, [l for l in piece.loops if len(l["p"]) > 8], wide=(0.015, 0.04), long=(0.015, 0.05), seed=9, keep=0.7, **linen)
    for side, first, last, wide, seed in (("Left", 0.60, 0.88, 0.026, 3), ("Left", 0.86, 0.66, 0.022, 7), ("Right", 0.72, 0.90, 0.024, 5)):
        limb = p.limb_body(side, "arm")
        a, b = p.joint[side + "LowerArm"], p.joint[side + "Hand"]
        axis = unit(b - a)
        front = unit(np.array([0, 0, 1.0]) - axis * axis[2])
        flank = np.cross(axis, front)
        points = []
        for x in np.linspace(0, 1, 26):
            d = front * math.cos(x * 9.5 + seed) + flank * math.sin(x * 9.5 + seed)
            c = lerp(a, b, lerp(first, last, x))
            points.append(c + d * (limb.outer(c, d, 0.2) or 0.05))
        ribbon(p, points, wide, 0.013, limb, False, seed, taper=0.08, uneven=0.25, **linen)


def boots(p):
    """Big old boots that have slid down around the ankles in deep folds."""
    return cobbler.boots(p, top=0.60, wide=1.08, room=0.015, rolls=0.015, folds=0.8, color="#5e3823", sole_color="#2b1a12", wear=0.7, dirt=0.9, light=0.28)


tones = ("#585858", "#b4b4b4", "#eeeeee")


def hair(p, worn):
    """A heavy mane down to the shoulders, parted a little to his left: smooth over the crown, broad from the ears down, and in front pointed locks that fall over the forehead to both sides. As if a wind came from his right, it curves in to the collarbone there and is swept outward and back on the left."""
    m = mane.Mane(p, tones, ((0, 25, 45, 60, 72, 80, 92, 105, 130, 180), (44, 43, 36, 23, 6, -6, 4, -14, -36, -42)), worn, seed=11)
    r = m.r
    p.loose_below = p.y("chin")
    shoulder, neck = p.joint["LeftUpperArm"][1], p.joint["Neck"][1]
    front, crown = mane.direction(9, 50), mane.direction(172, 62)
    along = math.acos(front @ crown)

    def parting(u):
        """A place on the parting, from the forehead (0) to the crown (1), in degrees."""
        d = (math.sin((1 - u) * along) * front + math.sin(u * along) * crown) / math.sin(along)
        return math.degrees(math.atan2(d[0], d[2])), math.degrees(math.asin(d[1]))

    def backward(to):
        """How far a lock behind the ear is drawn to the nape, or it would lie on the shoulder like a roll (in degrees)."""
        return lerp(22, 0, smoothstep(90, 150, to))

    def over(s, u, to, up):
        """The way from the parting over one side of the head to below the ear. It begins on the other side of the parting, so that both sides are woven into each other there."""
        a, e = parting(u)
        turn = (s * to - a + 180) % 360 - 180
        return m.over([(a - s * 9, e - 2, -0.004), (a, e, 0.008 + up * 0.15), (a + turn * 0.45, lerp(e, 34, 0.45) + 6, 0.008 + up * 0.28), (a + turn * 0.95, 32, 0.007 + up * 0.22), (s * to, 6, 0.004 + up * 0.38), (s * (to + backward(to) * 0.4), -14, up * 1.25)])

    def before(s, u, to, up, short=0.0):
        """Down before the shoulder. The foremost of it lies close to temple, cheekbone and jaw and covers the ears, so that it frames the face, and further back it stands off more and more."""
        a, e = parting(u)
        turn, x = (s * to - a + 180) % 360 - 180, np.clip((to - 52) / 34, 0, 1)
        off = up * lerp(0.10, 1.0, smoothstep(0.0, 0.8, x))
        path = m.over([(a - s * 9, e - 2, -0.004), (a, e, 0.008 + up * 0.15), (a + turn * 0.45, lerp(e, 34, 0.45) + 6, 0.008 + up * 0.28), (a + turn * 0.95, 32, 0.007 + lerp(off, up, 0.6) * 0.22), (s * to, 6, 0.004 + off * 0.42), (s * (to + 4), -16, 0.004 + off * 1.15), (s * (to + 9), -36, 0.004 + off * 1.6)])
        beside, end, inward = (lerp(0.056, 0.160, x), lerp(0.136, 0.100, x), lerp(0.034, 0.010, x)) if s < 0 else (lerp(0.100, 0.158, x), lerp(0.124, 0.104, x), lerp(-0.018, -0.030, x))
        return m.before(path, beside, neck - end + short, 0.008 + up * 0.6, 0.004 + off, inward=inward, flick=0.004)

    def upon(s, u, to, up, short=0.0):
        """Down over the ear and onto the shoulder, where it spreads to the front and to the back."""
        x = np.clip((to - 72) / 40, 0, 1)
        high, ahead, aside = (lerp(0.035, 0.020, x), lerp(0.7, -0.9, x), 0.85) if s > 0 else (lerp(0.060, 0.055, x), lerp(1.0, -0.9, x), -0.25)
        return m.fall(over(s, u, to, up * 0.5), shoulder + high + short, ahead, aside=aside, lift=0.008 + up * 0.6, wide=0.105 if s > 0 else 0.062, flick=0.006, lying=0.045)

    def behind(s, u, to, up, short=0.0):
        """Down behind it and over the back."""
        path = np.concatenate([over(s, u, to, up), m.over([(s * (to + backward(to) * 0.4), -14, up * 1.25), (s * (to + backward(to)), -34, up * 1.50 + 0.004)])[1:]])
        low = shoulder - np.interp(to, [92, 110, 140, 180], [0.000, 0.035, 0.080, 0.100])
        # Those behind the ear drift outward most, or they would run across the next ones.
        x = smoothstep(84, 128, to) if s > 0 else smoothstep(84, 145, to)
        return m.fall(path, low + short, -1.0, aside=lerp(0.95, 0.10, x) if s > 0 else lerp(0.55, -0.15, x), lift=0.008 + up * 0.6, wide=0.085, flick=0.012)

    # Close to the neck, so that nothing shows below the rest.
    for a in (-168, -146, -124, 124, 146, 168):
        path = m.over([(a, -8, -0.006), (a, -20, 0.006), (a, -34, 0.010)])
        m.lock(m.fall(path, shoulder + 0.07 + r.uniform(-0.02, 0.02), -0.8, lift=0.007), 0.060, shade=0.72)
    # Over the ears, where the hair before the shoulder and the hair behind it part.
    for a in (-104, -90, 90, 104):
        path = m.over([(a * 0.96, 40, -0.004), (a, 16, 0.014), (a * 1.03, -6, 0.014), (a * 1.10, -24, 0.012), (a * 1.18, -38, 0.012)])
        m.lock(m.fall(path, shoulder + 0.09 + r.uniform(-0.02, 0.02), -0.8, lift=0.008), 0.052, shade=0.72)
    # Two coats on each side, in front of the shoulder and behind it.
    for up, thick, clump, shade, short, detail in ((0.014, 0.016, 0.060, 0.86, 0.025, dict(strand=0.020, rows=28)), (0.040, 0.028, 0.072, 1.0, 0.0, dict(strand=0.014, rows=36))):
        for s in (1, -1):
            ways = [before(s, u, to, up, short) for u, to in ((0.0, 52), (0.07, 58), (0.15, 66), (0.24, 75), (0.34, 85))]
            m.hanging += ways[1::2]
            m.sheet(ways, clump * 0.85, thick, wave=0.016, length=0.26, phase=s * 0.6 + up * 60, turn=1.2, split=0.64, point=0.36, ragged=0.18, flick=0.004, calm=0.05, blunt=1.4, shade=shade, **detail)
            ways = [upon(s, u, to, up * 0.75, short) for u, to in ((0.20, 72), (0.28, 82), (0.36, 92), (0.44, 102), (0.52, 112))]
            m.hanging += ways[2:3]
            m.sheet(ways, clump, thick * 0.8, wave=0.014, length=0.27, phase=s * 0.4 + up * 60, turn=1.6, split=0.64, point=0.32, ragged=0.16, flick=0.006, blunt=1.6, shade=shade * 0.94, **detail)
            ways = [behind(s, u, to, up, short) for u, to in ((0.31, 83), (0.47, 105), (0.63, 125), (0.78, 144), (0.90, 163), (1.0, 181 if s > 0 else 184))]
            m.hanging += ways[1::2]
            m.sheet(ways, clump, thick, wave=0.018, length=0.28, phase=s * 0.9 + up * 60, turn=3.0, split=0.58, point=0.34, ragged=0.22, flick=0.012, blunt=1.7, shade=shade, **detail)
    bangs(m)
    m.add((180, 145, -145, 60, -60), 3, shoulder + 0.01, soft=0.2)


def bangs(m):
    """Broad pointed locks that come forward from the parting and part over the forehead: to his right they sweep all across it down to the brow, to his left they are fewer and fall to the temple."""
    sides = (((0.010, 0.86, ((-47, -60, -20), (-34, -48, -10), (-20, -33, -4), (-7, -18, 2), (7, 1, 8))), (0.023, 1.0, ((-52, -68, -38), (-40, -58, -24), (-26, -45, -12), (-11, -30, -5), (5, -10, 2)))),
             ((0.010, 0.86, ((4, 3, 4), (13, 15, 2), (24, 32, -4), (36, 49, -13), (48, 61, -22))), (0.023, 1.0, ((3, 1, 9), (12, 12, 3), (22, 28, -4), (35, 47, -18), (50, 66, -38)))))
    # Its own chance, so that the forehead stays as it is whatever is changed about the rest.
    m.r = np.random.default_rng(1)
    for side, coats in zip((-1, 1), sides):
        for up, shade, places in coats:
            ways = [m.over([(lerp(first, 9, 0.75) - side * 14, 74, -0.004), (lerp(first, 9, 0.55), 66, 0.010 + up * 0.4), (first, 47, up + 0.007), (lerp(first, tip, 0.5), 31, up + 0.002), (tip, low, 0.006)], step=5) for first, tip, low in places]
            m.sheet(ways, 0.027, 0.012, strand=0.008, rows=24, split=0.36, point=0.50, ragged=0.42, wave=0.008, length=0.16, phase=up * 90 + side, loose=0.30, hook=0.014, first=0.5, shade=shade)


def shaped(source, aim):
    """His body with all of its muscles, before anything is worn."""
    details = {"torso/torso-vshape": 0.1, "torso/measure-waisttohip-dist": 0.3, "legs/upperlegs-height": 0.1, "legs/lowerlegs-height": -1.2, "arms/measure-lowerarm-length": -1.0,
               "chin/chin-height": 0.42, "chin/chin-width": -0.65, "chin/chin-bones": 0.25, "chin/chin-prominent": 0.3, "chin/chin-cleft": 0.35, "chin/chin-jaw-drop": 0.1, "cheek/cheek-bones": 0.25, "cheek/cheek-volume": -0.15,
               "eyebrows/eyebrows-trans": -0.7, "eyebrows/eyebrows-angle": -0.28, "nose/nose-width1": 0.7, "nose/nose-width2": 0.2, "nose/nose-point": 0.9, "nose/nose-greek": 0.8, "nose/nose-scale-vert": -0.6, "nose/nose-width3": 0.45, "nose/nose-scale-depth": -0.2, "nose/nose-trans": 0.3,
               "mouth/mouth-scale-horiz": 0.15, "mouth/mouth-angles": -0.75, "mouth/mouth-upperlip-middle": 0.45, "mouth/mouth-lowerlip-middle": 0.1, "mouth/mouth-laugh-lines": 0.5, "mouth/mouth-lowerlip-volume": 0.9, "mouth/mouth-lowerlip-height": 0.6, "mouth/mouth-upperlip-volume": -0.15, "mouth/mouth-upperlip-height": 0.15, "mouth/mouth-trans": 1.2, "eyes/eye-height2": -0.3, "eyes/eye-scale": -0.05}
    look = dict(skin="#cf9068", face_shine=0.45, cavity=0.8, face_cavity=0.45, shine=0.18, matte=0.9, sun=28, hollow=0.5, form=1.8, face_form=0.50, form_shade="#7a5648", stubble=0.26, stubble_color="#4a352a", stubble_grain=0.30, roughness=0.48, shade="#7c4128", flush=0.12, blush=0.08, nose=0.10, liner=0.42, lower_liner=0.05, socket=0.50, lips="#a8644e", lips_amount=0.24, side_teeth=0.1,
                brow=dict(color="#2e1c10", width=0.150, line=[(-0.63, 0.46), (-0.15, 0.53), (0.45, 0.62), (0.94, 0.55)], slant=-0.9, grain=0.050, tufts=11, head=0.70, tail=0.50, fade=1.0, amount=0.90), layers=[veins(0.75), nipples, lids, folds, sunlit])
    p = soldier.body(source, aim, "champion", dict(muscle=1.15, weight=0.45, height=0.5, proportions=0.65, details=details), look, head=0.96, hands=1.28, feet=1.1, sole=0.024, seed=2, tall=2.0, lashes="", eyes=dict(iris="#50331f", sclera="#a8998c"),
                     mood={"mouth-compression": 0.35, "eyebrows-left-down": 0.15, "eyebrows-right-down": 0.15})
    p.mouth = faces.Mouth(source, p.h.v, ahead=0.0070)
    # Shoulders that slope and do not reach too far out, then all of his muscles.
    men.widen(p, aim, -0.012, p.y("waist"), p.y("bust"), lift=-0.024)
    # His shoulders are so heavy that they would shrink when he raises his arms.
    for side in ("Left", "Right"):
        p.sk.halve(f"{side}UpperArm")
    p.rise = 36.0
    skin = flesh.Flesh(p)
    muscles.strong(skin)
    skin.done()
    p.eye_bones()
    p.weapon_bones()
    return p


def belt(p):
    """A plain broad belt with an iron buckle."""
    b = g.belt(p, p.y("hip+0.104"), width=0.086, thick=0.010, lift=0.014, taut=200, material="leather", color="#5a3018", wear=0.8)
    p.place(g.buckle(0.092, 0.098, 0.010, color="#a8977c"), b.path[np.argmax(b.path[:, 2])], snap=False, out=(0, 0, 1), w=b.path_w[0])


def make(source, aim):
    p = shaped(source, aim)
    trousers(p)
    worn = shirt(p)
    belt(p)
    sleeves(p)
    cuffs(p)
    boots(p)
    hair(p, [worn])
    sword = g.sword(0.74, 0.056, 0.19, 0.125, 0.022)
    for piece in sword:
        # He does not always hold it the way he is made with it, so it leaves no shade in his palm.
        piece.looks["sways"] = True
    g.hold(p, sword)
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

    # The right foot ahead, his weight on it, hips and shoulders leaning against each other and the chest out. The sword is held low before him in a bent arm, palm up, so that all of the arm shows its strength; the other arm stands off his side with the hand half open.
    low = 55.0
    stand = change(rest, slant=low, hips=(-0.012, -0.026, 0.032), turn=(14, 0, 5), spine=(-10, -6, -8), look=(-12, 5, 1), shoulders=(-6, -3),
                   left_foot=dict(at=(0.060, -0.080), yaw=27), right_foot=dict(at=(-0.052, 0.095), yaw=-20))
    stand["shaft"] = squad.low_guard(f, stand, upper=(12, 4), lower=(-20, 62), drop=36.0, roll=66.0, slant=low)
    stand["left"] = squad.resting_hand(f, stand, upper=(38, -17), lower=(13, 10), turned=24.0)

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
    look_left = change(stand_two, slant=squad.aslant, hips=(-0.012, -0.014, 0), turn=(4, 0, 2), spine=(0, 8, -2), look=(16, 30, 4), left=hand("Left", (0.105, 0.625, 0.215), (-0.32, 0.55, 0.78), (0.05, 0.8, -0.65), pole=(0.8, -0.9, -0.2), grip=0.16),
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
    under = change(stand_world, slant=squad.aslant, hips=(0.0, -0.215, -0.02), turn=(-4, 14, 0), spine=(0, 6, 0), look=(0, 6, 0), shoulders=(6, 6), **palms(0.700, 0.150), **beam_feet)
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
    turned_up = change(stand_world, slant=squad.aslant, clasp=0.2, weapon_r=(0, 110, 0), hips=(-0.01, -0.01, -0.01), turn=(0, -2, 0), spine=(-6, -6, 0), look=(0, 12, 0), shaft=dict(at=(-0.13, 0.66, 0.21), along=(0.05, 0.95, 0.3), edge=(0.7, -0.3, 0.6), left=0.085, right_pole=(-0.9, -0.6, -0.2), left_pole=(0.9, -0.4, 0)), left=dict(at=(0.12, 0.66, 0.20), fingers=(-0.6, 0.3, 0.7), thumb=(0.1, 0.95, -0.2), grip=0.4), left_foot=dict(at=(0.115, 0.075), lift=0.02, yaw=20))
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
    # Where he spreads or raises his arms the edge of the chest would stand before them like the rim of a breastplate.
    fold = (0.165, 1.600, 0.090)
    p.bends = {"Spread": p.flesh.relaxed(*p.clips.moment("Lifted", 2.0), fold, (0.215, 1.480, 0.070), 0.04, 0.11, 60),
               "Raised": p.flesh.relaxed(*p.clips.moment("LeapOut", 0.4), fold, (0.225, 1.470, 0.020), 0.06, 0.14, 120)}
