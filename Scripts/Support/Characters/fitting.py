"""Helps to fit costumes: skin tucked in below cloth, cups that span the bust in even curves, rows of things along a garment.

Supports build.py and is not run directly.
"""
import math

import numpy as np
from mathutils import Vector

import surface
from surface import lerp, smoothstep, unit


def tuck(p, field, depth=0.006, ramp=0.016):
    """Draws the skin in below a garment, given by the field it was cut with. The skin of the game is coarser than the body clothes are fitted to and would poke through where it curves."""
    count = len(p.body_vertices)
    amount = depth * smoothstep(0.002, -ramp, field[:count])
    p.h.v[p.body_vertices] -= p.soft[:count] * amount[:, None]


def tuck_below(p, piece, depth=0.006, reach=0.03, ramp=0.012):
    """The same for something that lies on the skin without having been cut from it, such as a belt or a cuff."""
    count = len(p.body_vertices)
    v, n = p.v[:count], p.soft[:count]
    body = surface.Body(piece.v, piece.f, np.ones((len(piece.v), 1)))
    low, high = piece.v.min(0) - reach, piece.v.max(0) + reach
    for i in np.nonzero(((v > low) & (v < high)).all(1))[0]:
        spot, _, _ = body.nearest(v[i] + n[i] * 0.004)
        far = np.linalg.norm(spot[0] - v[i])
        p.h.v[p.body_vertices[i]] -= n[i] * depth * smoothstep(reach, reach - ramp, far)


def soften(p, piece, center, radius=0.04, rounds=40, lift=0.0, hold=None):
    """Evens a garment out around a place on both sides of the body, so that small forms below it do not show. What lies close to a point of hold stays where it is, or the evening would draw an edge back."""
    c = np.asarray(center, float)
    side = np.where(piece.v[:, :1] < 0, -1.0, 1.0)
    near = smoothstep(radius, radius * 0.35, np.linalg.norm(piece.v * np.concatenate([side, np.ones((len(side), 2))], 1) - c, axis=1))
    if hold is not None:
        near *= smoothstep(0.009, 0.016, np.linalg.norm(piece.v[:, None] - hold[None], axis=2).min(1))
    before = piece.v.copy()
    piece.smooth(rounds, 0.5, near)
    # What the evening took away in height is given back.
    n = piece.normals()
    lost = ((before - piece.v) * n).sum(1)
    if near.max() > 0.5:
        piece.v += n * (max(float(lost[near > 0.5].mean()), 0.0) + lift) * near[:, None]
    return piece


def coarsen(piece, centers, radius, least, hold):
    """Merges the corners of a garment that lie closer together than least around some places. A mesh so fine gets no texel of its own there, which shows as black specks. What lies close to a point of hold stays."""
    v = piece.v
    near = np.any([np.linalg.norm(v - c, axis=1) < radius for c in centers], axis=0) & (np.linalg.norm(v[:, None] - hold[None], axis=2).min(1) > 0.012)
    into = np.arange(len(v))
    free = near.copy()
    for i in np.nonzero(near)[0]:
        if free[i]:
            close = np.nonzero(free & (np.linalg.norm(v - v[i], axis=1) < least))[0]
            into[close], free[close] = i, False
            v[i] = v[close].mean(0)
    faces = []
    for face in piece.f:
        corners = list(dict.fromkeys(into[k] for k in face if k >= 0))
        if len(corners) > 2:
            faces.append(corners + [-1] * (4 - len(corners)))
    piece.f = np.array(faces)


def bust_tips(p):
    """Where the two tips of the bust are. The vertices that shape a nipple tell it, which is not the foremost point of a bust that points outward."""
    moved, by = p.source.target("breast/nipple-point-decr")
    share = np.linalg.norm(by, axis=1)
    return [(p.h.v[moved] * (share * (p.h.v[moved, 0] * side > 0))[:, None]).sum(0) / share[p.h.v[moved, 0] * side > 0].sum() for side in (-1.0, 1.0)]


def lift_bust(p, rise=0.03):
    """Carries the bust higher on the chest, as a supporting bodice holds it. Call before anything is cut from the body."""
    tips = bust_tips(p)

    def lifted(v):
        share = np.max([smoothstep(0.125, 0.03, np.hypot(v[:, 0] - t[0], v[:, 1] - t[1])) * smoothstep(t[2] - 0.12, t[2] - 0.05, v[:, 2]) for t in tips], axis=0)
        return v + np.array([0.0, rise, 0.0]) * share[:, None]

    body = p.h.v[p.body_vertices]
    p.h.v[p.body_vertices], p.v = lifted(body), lifted(p.v)
    p.body = surface.Body(p.v, p.quads, p.vw)
    p.n = p.body.n
    p.apex = p.apex + np.array([0.0, rise, 0.0])
    p.marks["bust"] += rise
    p.marks["under"] += rise * 0.6


def round_bust(p, radius=0.038):
    """Rounds the tips of the bust off the body, before anything is cut from it, so that cloth lies on them as on one smooth form. Each becomes part of the ball that fits best around it."""
    tips = bust_tips(p)

    def rounded(v):
        out = v.copy()
        for spot in tips:
            away = np.linalg.norm(v - spot, axis=1)
            ring = p.v[(np.linalg.norm(p.v - spot, axis=1) > radius) & (np.linalg.norm(p.v - spot, axis=1) < radius * 1.7)]
            solved = np.linalg.lstsq(np.c_[2 * ring, np.ones(len(ring))], (ring ** 2).sum(1), rcond=None)[0]
            middle = solved[:3]
            size = math.sqrt(solved[3] + middle @ middle)
            way = v - middle
            far = np.linalg.norm(way, axis=1)
            out += way / far[:, None] * ((size - far) * smoothstep(radius * 1.25, radius * 0.75, away))[:, None]
        return out

    body = p.h.v[p.body_vertices]
    p.h.v[p.body_vertices], p.v = rounded(body), rounded(p.v)
    p.body = surface.Body(p.v, p.quads, p.vw)
    p.n = p.body.n


def jiggle_bones(p, bust=0.9, seat=0.7):
    """Gives each breast and each side of the seat a bone of its own, which the game lets bounce. Call it last: it hands a share of the weights of the skin, and of all that lies on it, to those bones."""
    trunk = ("Hips", "Spine", "Chest", "UpperChest", "LeftShoulder", "RightShoulder")
    pelvis = ("Hips", "Spine", "LeftUpperLeg", "RightUpperLeg")
    parts = []
    for side, name in ((1, "Left"), (-1, "Right")):
        tip = next(t for t in bust_tips(p) if t[0] * side > 0)
        behind = (p.v[:, 0] * side > 0.05) & (p.v[:, 0] * side < 0.12) & (p.v[:, 1] > p.y("crotch")) & (p.v[:, 1] < p.y("hip+0.03"))
        rear = p.v[behind][np.argmin(p.v[behind, 2])]
        chest = lambda v, t=tip: bust * smoothstep(0.115, 0.035, np.hypot(v[:, 0] - t[0], v[:, 1] - t[1])) * smoothstep(t[2] - 0.13, t[2] - 0.055, v[:, 2]) * smoothstep(0.012, 0.065, np.abs(v[:, 0]))
        cheek = lambda v, r=rear: seat * smoothstep(0.11, 0.03, np.hypot(v[:, 0] - r[0], v[:, 1] - r[1])) * smoothstep(r[2] + 0.11, r[2] + 0.035, v[:, 2])
        parts.append((f"Jiggle_Bust{name}", "UpperChest", tip - (0, 0, 0.08), trunk, chest))
        parts.append((f"Jiggle_Seat{name}", "Hips", rear + (0, 0, 0.07), pelvis, cheek))
    for bone, parent, spot, _, _ in parts:
        p.sk.add(bone, parent, spot)

    def handed(v, w, spots):
        w = p.pad(w).copy()
        before = w.copy()
        for bone, _, _, carriers, field in parts:
            columns = [p.sk.names.index(b) for b in carriers]
            share = np.minimum(field(spots), 1.0)
            given = before[:, columns] * share[:, None]
            given = np.minimum(given, w[:, columns])
            w[:, columns] -= given
            w[:, p.sk.names.index(bone)] += given.sum(1)
        return w

    p.w = handed(p.h.v, p.w, p.h.v)
    for piece in p.pieces:
        if piece.surface in ("Outfit", "Cloth"):
            # What lies on the skin bounces as the skin below it does, or that would come through.
            spots = p.body.nearest(piece.v)[0]
            close = np.linalg.norm(piece.v - spots, axis=1) < 0.03
            piece.w = handed(piece.v, piece.w, np.where(close[:, None], spots, piece.v))


def both_sides(w):
    """Weights shared evenly by the left and the right side of the body, for things in the middle."""
    import rig
    swap = [rig.index[n.replace("Left", "#").replace("Right", "Left").replace("#", "Right")] for n in rig.names]
    out = np.asarray(w, float).copy()
    out[..., :len(swap)] = (out[..., :len(swap)] + out[..., swap]) / 2
    return out / np.maximum(out.sum(-1, keepdims=True), 1e-9)


def ear(p, side=1):
    """The lobe of an ear, where a ring hangs."""
    share = p.vw[:, p.sk.names.index("Head")]
    eye = p.h.joint("joint-l-eye")
    near = (share > 0.6) & (p.v[:, 0] * side > 0) & (np.abs(p.v[:, 1] - eye[1] + 0.02) < 0.06) & (p.v[:, 2] < eye[2] - 0.05)
    v = p.v[near]
    out = v[np.abs(v[:, 0]) > np.abs(v[:, 0]).max() - 0.016]
    low = out[np.argsort(out[:, 1])[:6]].mean(0)
    return low


def hoop(p, side=1, radius=0.028, wire=0.0034, drop=0.004, sides=8, **looks):
    """An earring."""
    a = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    c = ear(p, side) + np.array([0.003 * side, 0.006 - drop, 0.0])
    ring = c + np.stack([np.sin(a) * radius * 0.25 * side, -radius + np.cos(a) * radius, np.sin(a) * radius * 0.97], 1)
    size = 0.8 + 0.5 * smoothstep(0.2, -1.0, np.cos(a))
    return p.add(surface.sweep(ring, surface.circle(sides, wire), (side, 0, 0.0), scale=size, closed=True, weights=np.tile(p.only("Head"), (len(ring), 1)), **{**dict(material="gold", color="#d9a13a"), **looks}))


def scale(width, height, bulge=0.004, thick=0.003, round=False, **looks):
    """One scale of armor, hanging from its top: a small shield with a raised middle, or with round the tongue of a fish scale."""
    o = np.array([(-0.5, 0.42), (-0.53, 0.05), (-0.42, -0.28), (-0.2, -0.52), (0, -0.64), (0.2, -0.52), (0.42, -0.28), (0.53, 0.05), (0.5, 0.42)]) * (width, height)
    if round:
        o = np.array([(-0.42, 0.42), (-0.52, 0.02), (-0.45, -0.24), (-0.26, -0.49), (0, -0.62), (0.26, -0.49), (0.45, -0.24), (0.52, 0.02), (0.42, 0.42)]) * (width, height)
    n = len(o)
    z = np.zeros(n)
    middle = np.array([(0, 0.2 * height, bulge * 0.7), (0, -0.25 * height, bulge)])
    v = np.concatenate([np.c_[o, z], np.c_[o, z - thick], middle])
    f = [(i, i + 1, 2 * n + 1, -1) for i in range(1, 7)] + [(0, 1, 2 * n + 1, 2 * n), (7, 8, 2 * n, 2 * n + 1), (8, 0, 2 * n, -1)]
    f += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    piece = surface.Piece(v, np.array(f), **looks)
    piece.sharp = 0.9
    if piece.normals()[2 * n + 1, 2] < 0:
        piece.flip()
    return piece


def scales(p, shell, field, step=9.0, row=0.019, tall=1.75, wide=1.12, tilt=0.16, lift=0.002, margin=0.004, high=0.16, low=0.12, center=None, sides=(1, -1), vary=0.06, seed=1, middle=None, bulge=0.0045, **looks):
    """Rows of overlapping scales on a cut piece. Field is a function of angle (degrees) and height, negative where scales belong."""
    r = np.random.default_rng(seed)
    body = surface.Body(shell.v, shell.f, shell.w)
    top = p.apex[1] if middle is None else middle
    made = []
    for side in sides:
        for k in range(-2, int(200 / step) + 2):
            angle = k * step / 2
            a = np.radians(angle)
            d = np.array([np.sin(a) * side, 0, np.cos(a)])
            line = []
            for y in np.linspace(top + high, top - low, 90):
                c = p.spine(y) if center is None else np.array([center[0], y, center[1]])
                hit = body.outer(c, d, 0.45)
                if hit is not None:
                    line.append(c + d * hit)
            if len(line) < 8:
                continue
            line = np.array(line)
            along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
            along -= np.interp(-top, -line[:, 1], along)
            for i in range(int(np.floor(along[0] / row)), int(np.ceil(along[-1] / row)) + 1):
                if (i + k) % 2 or not along[0] <= i * row <= along[-1]:
                    continue
                o = np.array([np.interp(i * row, along, line[:, j]) for j in range(3)])
                if field(angle, o[1]) > -margin:
                    continue
                spot, normal, weight = (x[0] for x in body.nearest(o[None]))
                down = np.array([np.interp(i * row + 0.004, along, line[:, j]) for j in range(3)]) - o
                down = unit(down - normal * (down @ normal))
                n = unit(normal - down * tilt)
                x = unit(np.cross(-down, n))
                y = np.cross(n, x)
                size = np.hypot(*(o - p.spine(o[1]))[[0, 2]]) * np.radians(step) * wide
                one = scale(size, row * tall, bulge=bulge, **looks).moved(np.stack([x, y, n], 1), o + normal * (lift + row * tall * 0.55 * tilt))
                one.v += r.normal(size=3) * 0.0004
                one.w = np.tile(weight, (len(one.v), 1))
                made.append(one)
    return p.add(surface.join(made))


def hanging(p, name, starts, outs, lengths, width=0.034, thick=0.006, joints=3, parent="Hips", point=0.03, flare=0.0, clear=0.012, rows=12, studs=None, body=None, taper=1.0, spread=0.0, **looks):
    """Stiff straps that hang side by side from a belt, each swinging on bones of its own. Studs is a dictionary of looks with a count for each strap."""
    import garments as g
    body = body or p.limb_body("", "torso_legs")
    made = []
    for c, (start, out, length) in enumerate(zip(starts, outs, lengths)):
        out = unit(np.asarray(out, float) * (1, 0, 1))
        s = np.linspace(0, 1, rows)
        across = unit(np.cross((0, 1, 0), out))
        path = np.asarray(start, float) + np.outer(s * length, (0, -1.0, 0)) + np.outer(s * length * flare, out) + np.outer(s * length * spread, across * np.sign((np.asarray(start) @ across) or 1.0))
        far = path @ out
        for i in range(rows):
            probe = path[i] - out * (path[i] @ out)
            for shift in (-0.4, 0, 0.4):
                r = body.outer(probe + across * shift * width, out, 0.4)
                if r is not None:
                    far[i] = max(far[i], r + clear)
        for _ in range(4):
            far[1:-1] = np.maximum(far[1:-1], (far[:-2] + far[2:]) / 2)
        far = np.maximum.accumulate(far) if (np.diff(far) < -0.02).any() else far
        path += np.outer(far - path @ out, out)
        chain, last = [], parent
        for j in range(joints):
            q = path[int(round(j / joints * (rows - 1)))]
            bone = f"Cloth_{name}_{c}_{j}"
            p.sk.add(bone, last, q)
            chain.append(p.sk.names.index(bone))
            last = bone
        root = p.sk.names.index(parent)

        def weights(share):
            w = np.zeros((len(share), len(p.sk.names)))
            js = np.asarray(share) * joints - 0.5
            j0 = np.floor(js).astype(int)
            for j, part in ((j0, 1 - (js - j0)), (j0 + 1, js - j0)):
                np.add.at(w, (np.arange(len(share)), np.where(j < 0, root, np.array(chain)[np.clip(j, 0, joints - 1)])), part)
            return w

        # The end of a strap is cut to a point.
        size = surface.lerp(1.0, taper, s)
        tip = 1 - point / length
        grid = np.interp(s, [0, 1], [0, tip])
        q = np.stack([np.interp(grid, s, path[:, k]) for k in range(3)], 1)
        end = path[-1]
        line = np.concatenate([q, [end]])
        widths = np.concatenate([size, [0.06]])
        share = np.concatenate([grid, [1.0]])
        strap = p.add(surface.sweep(line, surface.strap_profile(width, thick), out, scale=np.stack([widths, np.ones(len(widths))], 1), weights=weights(share), **looks))
        made.append(strap)
        if studs:
            k = dict(studs)
            count = k.pop("count", 4)
            count = count[c] if np.ndim(count) else count
            radius = k.pop("radius", 0.008)
            pieces = []
            for i in range(count):
                t = (i + 0.55) / count * tip * 1.0
                o = np.array([np.interp(t, s, path[:, j]) for j in range(3)]) + out * thick
                one = g.stud(radius, **k).moved(np.stack([unit(np.cross((0, 1, 0), out)), (0, 1.0, 0), out], 1), o)
                one.w = np.tile(weights(np.array([t])), (len(one.v), 1))
                pieces.append(one)
            p.add(surface.join(pieces))
    return made


def relief(height, radius=0.05, rings=22, sides=56, rim=0.006, **looks):
    """A round medallion with a picture in relief: height gives meters above the ground for x and y from -1 to 1."""
    r = np.linspace(0, 1, rings) ** 0.9
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    x, y = r[1:, None] * np.cos(a), r[1:, None] * np.sin(a)
    z = height(x, y)
    middle = np.array([[0, 0, float(height(np.zeros(1), np.zeros(1))[0])]])
    v = np.concatenate([middle, np.stack([x * radius, y * radius, z], -1).reshape(-1, 3)])
    last = 1 + (rings - 2) * sides
    edge = np.stack([np.cos(a) * radius * 1.02, np.sin(a) * radius * 1.02, np.full(sides, -rim)], 1)
    v = np.concatenate([v, edge])
    i = np.arange(sides)
    j = (i + 1) % sides
    f = [np.stack([np.zeros(sides, int), 1 + i, 1 + j, -np.ones(sides, int)], 1)]
    for k in range(rings - 1):
        b = 1 + k * sides
        f.append(np.stack([b + i, b + sides + i, b + sides + j, b + j], 1))
    piece = surface.Piece(v, np.concatenate(f), **looks)
    if piece.normals()[0, 2] < 0:
        piece.flip()
    return piece


def bump(x, y, cx, cy, sx, sy=None, turn=0.0, power=2.0):
    """A soft hill for reliefs."""
    c, s = np.cos(turn), np.sin(turn)
    u, v = (x - cx) * c + (y - cy) * s, (y - cy) * c - (x - cx) * s
    return np.exp(-(np.abs(u / sx) ** power + np.abs(v / (sy or sx)) ** power))


def buckled(p, side, bone, t, width=0.026, thick=0.006, lift=0.008, turn=0.0, tilt=0.0, buckle=(0.036, 0.034, 0.004), leather="#5a3018", metal="#c8963c", tail=0.0, columns=30, studs=None, **looks):
    """A strap around a limb with its buckle in front. Turn moves the buckle around the limb, in degrees toward the outer side."""
    import garments as g
    import rig
    sign = 1 if side == "Left" else -1
    kind = "arm" if "Arm" in bone else "leg"
    body = p.limb_body(side, kind)
    a, b = p.joint[side + bone], p.joint[rig.aims[side + bone]]
    axis = unit(b - a)
    path, front, across, angle, r = p.rings(body, np.stack([surface.lerp(a, b, t - 0.02), surface.lerp(a, b, t), surface.lerp(a, b, t + 0.02)]), (0, 0, 1), columns, lift)
    round_it = front[1] * np.cos(angle)[:, None] + across[1] * np.sin(angle)[:, None]
    ring = path[1] + round_it * r[1][:, None] + axis * (np.cos(angle - np.radians(turn) * sign) * tilt)[:, None]
    w = body.nearest(ring)[2]
    p.add(surface.sweep(ring, surface.strap_profile(width, thick), round_it, closed=True, weights=w, **{**dict(material="leather", color=leather, wear=0.7), **looks}))
    facing = front[1] * np.cos(np.radians(turn)) + unit(np.array([sign, 0, 0.0])) * np.sin(np.radians(turn))
    i = int(np.argmax(round_it @ unit(facing)))
    if buckle:
        p.place(g.buckle(*buckle, material="gold", color=metal), ring[i] + round_it[i] * thick * 0.8, up=-axis, out=round_it[i], snap=False, w=w[i])
    if studs:
        k = dict(studs)
        every, radius = k.pop("every", 0.03), k.pop("radius", 0.005)
        g.studs(p, ring + round_it * thick, round_it, w, radius=radius, every=every, closed=True, **k)
    return ring, round_it, w


def fluff(p, path, out, weights, height=0.09, core=0.028, length=0.05, width=0.02, step=0.017, rows=9, color="#c4a878", tip="#e6d6b0", root="#8a6c44", closed=True, seed=1, wild=0.16, up=(0, 1, 0), begin=80, end=-75, sag=0.6, sides=4, soft=0.0, blunt=0.12):
    """A thick roll of soft fur along a line: overlapping locks that part at the top and hang over the lower edge. Begin and end are the angles around the roll between which locks grow. Soft (0 to 1) lets the light fall on them as if they were one round surface. Up may be one direction for each point of the line. Blunt is the breadth of the tips."""
    from skin import rgb
    r = np.random.default_rng(seed)
    q, out = np.asarray(path, float), unit(out)
    ups = unit(np.broadcast_to(np.asarray(up, float), q.shape))
    color, tip, root = rgb(color), rgb(tip), rgb(root)
    p.add(surface.sweep(q, surface.circle(8, 1.0, 1.0) * (height * 0.46, core * 0.85), out, closed=closed, weights=weights, surface="Fur", material="fur", colors=color * 0.72))
    if closed:
        q, out, weights, ups = (np.concatenate([x, x[:1]]) for x in (q, out, weights, ups))
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    pieces, round_it = [], []
    for row in range(rows):
        a = math.radians(lerp(begin, end, row / max(rows - 1, 1)))
        count = max(int(along[-1] / step), 3)
        for s in (np.arange(count) + row * 0.5 + r.uniform(-0.3, 0.3, count)) / count * along[-1]:
            s = s % along[-1] if closed else np.clip(s, 0, along[-1])
            o, n, w, up = (np.array([np.interp(s, along, x[:, k]) for k in range(x.shape[1])]) for x in (q, out, weights, ups))
            n = unit(n)
            tangent = unit(np.cross(up, n))
            start = o + n * core * math.cos(a) * 0.85 + up * height * 0.45 * math.sin(a)
            flow = unit(n * math.sin(a) * core * 1.6 - up * math.cos(a) * height * 0.5 + n * 0.012 + tangent * r.normal() * wild * 0.05)
            size = length * r.uniform(0.75, 1.2)
            far = unit(flow - up * sag + tangent * r.normal() * wild)
            line = np.stack([start - flow * size * 0.12, start + flow * size * 0.38 + n * size * 0.07, start + flow * size * 0.6 + far * size * 0.4])
            tuft = surface.sweep(line, surface.circle(sides, 0.5, 0.34 if sides > 3 else 0.6), n * math.cos(a) + up * math.sin(a), scale=np.array([0.95, 1.0, blunt]) * width * r.uniform(0.8, 1.25), caps=False)
            shade = r.uniform(0.84, 1.08)
            tuft.looks["colors"] = np.minimum(np.concatenate([np.tile(c * shade, (sides, 1)) for c in (root, color, tip)]), 1)
            tuft.w = np.tile(w, (len(tuft.v), 1))
            round_it.append(np.tile(unit(n * math.cos(a) + up * math.sin(a) + 0.25 * up), (len(tuft.v), 1)))
            pieces.append(tuft)
    whole = surface.join(pieces)
    whole.surface, whole.material = "Fur", "fur"
    whole.looks = dict(colors=np.concatenate([x.looks["colors"] for x in pieces]))
    if soft:
        shaded = unit(lerp(whole.normals(), np.concatenate(round_it), soft))
        whole.normals = lambda: shaded
    return p.add(whole)


def sheet(p, below, low, high, wide, rows=20, columns=21, gap=0.006, wrinkle=None, **looks):
    """A smooth piece of leather or cloth in front of the torso, laid over what is worn below it (a Body). Wide gives half its breadth in degrees for each height."""
    ys = np.linspace(low, high, rows)
    u = np.linspace(-1, 1, columns)
    grid, out, r = np.zeros((rows, columns, 3)), np.zeros((rows, columns, 3)), np.zeros((rows, columns))
    angles = np.array([u * float(wide(y)) for y in ys])
    for i, y in enumerate(ys):
        for k in range(columns):
            a = math.radians(angles[i, k])
            out[i, k] = (math.sin(a), 0, math.cos(a))
            r[i, k] = below.outer(p.spine(y), out[i, k], 0.6) or np.nan
    r = np.where(np.isnan(r), np.nanmean(r), r)
    # It spans the hollows and rests on the heights.
    least = r.copy()
    for _ in range(10):
        m = np.pad(r, 1, "edge")
        r = np.maximum(least, (m[:-2, 1:-1] + m[2:, 1:-1] + m[1:-1, :-2] + m[1:-1, 2:]) / 4)
    for _ in range(2):
        m = np.pad(r, 1, "edge")
        r = np.maximum(least, (m[:-2, 1:-1] + m[2:, 1:-1] + m[1:-1, :-2] + m[1:-1, 2:] + 4 * r) / 8 + 0.0008)
    r = r + gap
    if wrinkle is not None:
        r = r + np.maximum(wrinkle(angles, np.repeat(ys[:, None], columns, 1)), -gap * 0.4)
    for i, y in enumerate(ys):
        grid[i] = p.spine(y) + out[i] * r[i][:, None]
    points = grid.reshape(-1, 3)
    fit = np.stack([np.tile((u + 1) / 2, rows), np.repeat(np.linspace(0, 1, rows), columns)], 1)
    size = (np.linalg.norm(np.diff(grid[rows // 2], axis=0), axis=1).sum(), high - low)
    piece = surface.Piece(points, surface.grid_faces(rows, columns), p.body.nearest(points)[2], surface.grid_uv(rows, columns) * size, fit, surface="Cloth", **looks)
    if (piece.normals() * out.reshape(-1, 3)).sum() < 0:
        piece.flip()
    piece.grid, piece.out = grid, out
    return p.add(piece)


def fringe(p, loop, length=0.03, every=0.008, width=0.004, seed=0, droop=0.5, **looks):
    """Loose threads along the edge of a cut piece (one of its loops)."""
    r = np.random.default_rng(seed)
    q, n, w = loop["p"], loop["n"], loop["w"]
    middle = q.mean(0)
    tangent = unit(np.roll(q, -1, 0) - np.roll(q, 1, 0)) if loop["closed"] else unit(np.gradient(q, axis=0))
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    axis = np.cross(tangent, n).mean(0)
    if axis @ (middle - p.spine(middle[1])) < 0:
        axis = -axis
    pieces = []
    for s in np.arange(0, along[-1], every) + r.uniform(-0.3, 0.3, len(np.arange(0, along[-1], every))) * every:
        i = int(np.clip(np.searchsorted(along, s), 0, len(q) - 1))
        away = np.cross(tangent[i], n[i])
        away = unit(away * np.sign(away @ axis) + r.normal(size=3) * 0.3)
        size = length * r.uniform(0.4, 1.3)
        a = q[i] - away * 0.004 - n[i] * 0.001
        path = np.stack([a, a + away * size * 0.5 + n[i] * 0.002, a + unit(away - np.array([0, droop, 0])) * size])
        one = surface.sweep(path, surface.circle(3, 0.5, 0.6) * width * r.uniform(0.7, 1.6), n[i], scale=np.array([1.2, 0.9, 0.25]), caps=False, **looks)
        one.w = np.tile(w[i], (len(one.v), 1))
        pieces.append(one)
    return p.add(surface.join(pieces))


def follow(p, piece, share=0.35, parts=(0.05, 0.6), middle=0.05):
    """Lets a skirt or an apron go along with the thighs a little, before the game swings it. Parts are the heights (0 at the top) between which this sets in, middle is how far beside the middle it goes with one leg only."""
    v = piece.v
    down = smoothstep(*parts, (v[:, 1].max() - v[:, 1]) / np.ptp(v[:, 1])) * share
    left = smoothstep(-middle, middle, v[:, 0])
    w = p.pad(piece.w).copy() * (1 - down)[:, None]
    w[:, p.sk.names.index("LeftUpperLeg")] += down * left
    w[:, p.sk.names.index("RightUpperLeg")] += down * (1 - left)
    piece.w = w
    return piece


def press(p, piece, covers, gap=0.005, reach=0.035, least=0.0015, rounds=4):
    """Presses a garment in below what is worn over it, such as a sleeve below a bracer or trousers below the cuff of a boot, so that it never comes through. Gap is the room left between them."""
    cover = surface.join([surface.Piece(q.v, q.f) for q in covers])
    body = surface.Body(cover.v, cover.f, np.ones((len(cover.v), 1)))
    low, high = cover.v.min(0) - reach, cover.v.max(0) + reach
    near = np.nonzero(((piece.v > low) & (piece.v < high)).all(1))[0]
    if not len(near):
        return piece
    skin, out, _ = p.body.nearest(piece.v[near])
    # Seen from the skin the garment ends before whatever lies over it.
    pushed = np.zeros(len(piece.v))
    away = ((piece.v[near] - skin) * out).sum(1)
    for i, k in enumerate(near):
        hits = [h for shift in ((0, 0, 0), (0, 0.004, 0), (0, -0.004, 0)) if (h := body.tree.ray_cast(Vector(skin[i] + np.asarray(shift) - out[i] * 0.004), Vector(out[i]), max(away[i], 0) + gap + 0.012)[3]) is not None]
        if hits:
            pushed[k] = max(away[i] - max(min(hits) - 0.004 - gap, least), 0)
    # The cloth beside the edge gives way with it.
    e = np.unique(np.sort(piece.edges(), 1), axis=0)
    e = e[(e >= 0).all(1)]
    spread = pushed.copy()
    for _ in range(rounds):
        more = spread.copy()
        np.maximum.at(more, e[:, 0], spread[e[:, 1]] * 0.72)
        np.maximum.at(more, e[:, 1], spread[e[:, 0]] * 0.72)
        spread = more
    move = np.nonzero(spread > 1e-5)[0]
    spots, normals, _ = p.body.nearest(piece.v[move])
    free = np.maximum(((piece.v[move] - spots) * normals).sum(1) - least, 0)
    piece.v[move] -= normals * np.minimum(spread[move], free)[:, None]
    return piece


def rigid(piece, bone):
    """Lets hard armor on the chest stay as it is when the arms move: what the arms would carry goes with one bone of the trunk instead."""
    import rig
    arms = [i for i, n in enumerate(rig.names) if any(x in n for x in ("Shoulder", "Arm", "Hand", "Neck"))]
    given = piece.w[:, arms].sum(1)
    piece.w = piece.w.copy()
    piece.w[:, arms] = 0
    piece.w[:, rig.index[bone]] += given
    for loop in piece.loops:
        given = loop["w"][:, arms].sum(1)
        loop["w"] = loop["w"].copy()
        loop["w"][:, arms] = 0
        loop["w"][:, rig.index[bone]] += given
    return piece


def lips(p):
    """The place where the lips meet, on the skin. The joint called mouth lies far behind and above it."""
    upper, lower = (p.h.v[p.source.vertices_of(f"helper-{k}-teeth")] for k in ("upper", "lower"))
    y = (upper[:, 1].min() + lower[:, 1].max()) / 2
    c = np.array([0, y, upper[:, 2].mean() - 0.02])
    return c + (0, 0, p.limb_body("", "head").outer(c + (0, 0.004, 0), (0, 0, 1), 0.2))


def thinned(p, piece, share):
    """The same piece with fewer triangles (a share of them), which come away where it is flat. Call it once trims and other things that need its edges are done."""
    import bake
    import bpy
    old = surface.Body(piece.v, piece.f, np.concatenate([p.pad(piece.w), piece.fit], 1))
    o = bake.add_object("Thinned", piece.v, piece.f)
    m = o.modifiers.new("Fewer", "DECIMATE")
    m.ratio = share
    done = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = done.to_mesh()
    mesh.calc_loop_triangles()
    v = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", v)
    f = np.empty(len(mesh.loop_triangles) * 3, np.int32)
    mesh.loop_triangles.foreach_get("vertices", f)
    done.to_mesh_clear()
    bpy.data.objects.remove(o)
    v = v.reshape(-1, 3).astype(float)
    # Blender's Z looks up.
    piece.v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
    piece.f = np.c_[f.reshape(-1, 3), -np.ones(len(f) // 3, int)]
    carried = old.nearest(piece.v)[2]
    piece.w, piece.fit, piece.uv = carried[:, :-2], carried[:, -2:], None
    return piece


def fine_lashes(p, share=0.6):
    """Draws the tips of the lashes in toward their roots, which leaves a finer line along the lids."""
    faces = np.concatenate([p.source.faces_of(f"helper-{s}-eyelashes-{k}") for s in "lr" for k in p.lashes])
    index = np.unique(p.source.faces[faces])
    v = p.h.v[index]
    spots, _, _ = p.body.nearest(v)
    # What lies on the skin is a root; everything else is pulled toward the nearest one.
    roots = v[np.linalg.norm(v - spots, axis=1) < 0.0006]
    near = roots[np.linalg.norm(v[:, None] - roots[None], axis=2).argmin(1)]
    p.h.v[index] = near + (v - near) * share
