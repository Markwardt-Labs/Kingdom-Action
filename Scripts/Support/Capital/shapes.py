"""The things of the capital: houses, walls, towers, trees, beasts and soldiers, each with few triangles, since all are seen from far away.

Vertex color: the paint (rgb, as it is meant to look on the screen), and in A what it is made of, for Shaders/CapitalTown.gdshader:
0 wall with windows, 0.25 plain wall, 0.5 roof, 0.75 wood and earth, 1 glows by itself. UV is in units, across and up."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Vault"))
from vault_core import Mesh, harden, merge, ngon, prism, soup

HOUSE, PLAIN, ROOF, WOOD, GLOW = 0.0, 0.25, 0.5, 0.75, 1.0
STONE, PALE, TILE, SLATE = (0.86, 0.78, 0.66), (0.93, 0.86, 0.74), (0.74, 0.30, 0.17), (0.62, 0.27, 0.18)
TIMBER, IRON, SKIN = (0.36, 0.25, 0.17), (0.22, 0.20, 0.22), (0.34, 0.38, 0.30)


def paint(m, rgb, kind=PLAIN):
    m.c = np.tile(np.array([*rgb, kind], np.float32), (len(m.v), 1))
    side = np.abs(m.n[:, 0]) > np.abs(m.n[:, 2])
    m.uv = np.stack([np.where(side, m.v[:, 2], m.v[:, 0]), m.v[:, 1]], 1).astype(np.float32)
    return m


def block(x0, x1, y0, y1, z0, z1, rgb=STONE, kind=PLAIN):
    """A box without its underside."""
    p = lambda x, y, z: (x, y, z)
    return paint(soup([
        [p(x0, y1, z1), p(x1, y1, z1), p(x1, y1, z0), p(x0, y1, z0)], [p(x0, y0, z1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1)],
        [p(x1, y0, z0), p(x0, y0, z0), p(x0, y1, z0), p(x1, y1, z0)], [p(x1, y0, z1), p(x1, y0, z0), p(x1, y1, z0), p(x1, y1, z1)],
        [p(x0, y0, z0), p(x0, y0, z1), p(x0, y1, z1), p(x0, y1, z0)]]), rgb, kind)


def gable(w, d, y, h, rgb=TILE, over=0.16, wall=PALE):
    """A roof along X that stands out a little over the walls, with the ends of the house under it."""
    a, b = w / 2 + over, d / 2 + over
    low = y - over * h / (d / 2)
    roof = paint(soup([[(-a, low, b), (a, low, b), (a, y + h, 0), (-a, y + h, 0)], [(a, low, -b), (-a, low, -b), (-a, y + h, 0), (a, y + h, 0)]]), rgb, ROOF)
    slope = math.hypot(b, y + h - low)
    roof.uv = np.stack([roof.v[:, 0], np.where(np.abs(roof.v[:, 2]) > 0.01, 0, slope)], 1).astype(np.float32)
    ends = paint(soup([[(w / 2, y, d / 2), (w / 2, y, -d / 2), (w / 2, y + h * 0.97, 0)], [(-w / 2, y, -d / 2), (-w / 2, y, d / 2), (-w / 2, y + h * 0.97, 0)]]), wall, HOUSE)
    under = roof.copy()
    under.f = under.f[:, ::-1]
    under.n = -under.n
    under.c[:, :3] *= 0.4
    return [roof, ends, under]


def house(w, d, h, pitch=0.62, wall=PALE, roof=TILE, chimney=0.3):
    out = [block(-w / 2, w / 2, -2.2, h, -d / 2, d / 2, wall, HOUSE)] + gable(w, d, h, d * pitch, roof, wall=wall)
    if chimney:
        out.append(block(w * chimney - 0.16, w * chimney + 0.16, h, h + d * pitch + 0.45, -0.42, -0.1, (0.62, 0.52, 0.44)))
    return out


def turned(parts, yaw=0.0, x=0.0, y=0.0, z=0.0):
    return [m.copy().rot(yaw).move(x, y, z) for m in parts]


def cone(r, y, h, n=10, rgb=TILE, kind=ROOF, flare=0.0):
    """A pointed roof, with a foot that swings out when it has a flare."""
    rings = [(r * (1 + flare), y - flare * r), (r * 0.72, y + h * 0.24), (0.02, y + h)] if flare else [(r, y), (0.02, y + h)]
    a = np.linspace(0, 2 * np.pi, n + 1) + np.pi / n
    v, uv, f = [], [], []
    for radius, high in rings:
        v += [(radius * math.cos(p), high, radius * math.sin(p)) for p in a]
        uv += [(p * r, high - y) for p in a]
    for k in range(len(rings) - 1):
        for i in range(n):
            q = k * (n + 1) + i
            f += [(q, q + n + 1, q + n + 2), (q, q + n + 2, q + 1)]
    m = Mesh(np.array(v), np.array(f))
    m.c = np.tile(np.array([*rgb, kind], np.float32), (len(m.v), 1))
    m.uv = np.array(uv, np.float32)
    return m


def drum(r, y0, y1, n=10, rgb=STONE, kind=PLAIN, top=True, taper=1.0):
    """A round tower without its underside."""
    a = np.linspace(0, 2 * np.pi, n + 1) + np.pi / n
    v = [(r * math.cos(p), y0, r * math.sin(p)) for p in a] + [(r * taper * math.cos(p), y1, r * taper * math.sin(p)) for p in a]
    f = [g for i in range(n) for g in ((i, i + n + 1, i + n + 2), (i, i + n + 2, i + 1))]
    m = Mesh(np.array(v), np.array(f))
    m.uv = np.array([(p * r, y) for y in (y0, y1) for p in a], np.float32)
    m.c = np.tile(np.array([*rgb, kind], np.float32), (len(m.v), 1))
    out = [m]
    if top:
        ring = [(r * taper * math.cos(p), y1, r * taper * math.sin(p)) for p in a[:-1]][::-1]
        out.append(paint(soup([ring]), rgb, PLAIN))
    return out


def teeth(points, y, wide=0.55, tall=0.75, deep=0.35, gap=0.5, rgb=STONE):
    """Battlements along a line of (x, z), or (x, z, height above y)."""
    out = []
    for a, b in zip(points[:-1], points[1:]):
        a, b = np.array((*a, 0)[:3], float), np.array((*b, 0)[:3], float)
        d = b - a
        long = math.hypot(d[0], d[1])
        count = max(1, int(long / (wide + gap)))
        for i in range(count):
            p = a + d * (i + 0.5) / count
            out += turned([block(-wide / 2, wide / 2, -0.4, tall, -deep / 2, deep / 2, rgb)], -math.degrees(math.atan2(d[1], d[0])), p[0], y + p[2], p[1])
    return out


def crowned(r, y, n=10, rgb=STONE):
    """The top of a tower that soldiers stand on."""
    a = np.linspace(0, 2 * np.pi, n + 1) + np.pi / n
    out = drum(r * 1.0, y - 0.9, y - 0.2, n, rgb, PLAIN, False, 1.2) + drum(r * 1.2, y - 0.2, y + 0.4, n, rgb)
    return out + teeth([(r * 1.12 * math.cos(p), r * 1.12 * math.sin(p)) for p in a], y + 0.6, r * 0.42, 0.6, 0.3, r * 0.3, rgb)


def spire(r, base, h, tall, n=10, rgb=STONE, roof=SLATE, kind=HOUSE, deep=6.0):
    """A slender tower of the castle: shaft, a wider gallery, a high pointed roof with a pole on it."""
    out = drum(r, base - deep, base + h, n, rgb, kind, False)
    out += drum(r, base + h - r * 0.5, base + h, n, rgb, PLAIN, False, 1.28) + drum(r * 1.28, base + h, base + h + r * 0.9, n, rgb, HOUSE)
    out.append(cone(r * 1.42, base + h + r * 0.9, tall, n, roof, ROOF, 0.08))
    out += drum(0.06, base + h + r * 0.9 + tall * 0.97, base + h + r * 0.9 + tall + 1.6, 4, IRON, WOOD, False)
    return out


def blob(rx, ry, rz, seed, rows=5, cols=8, rough=0.16):
    """A lump, such as the crown of a tree."""
    r = np.random.default_rng(seed)
    v, f = [(0, -ry, 0)], []
    for i in range(1, rows):
        a = math.pi * i / rows - math.pi / 2
        for j in range(cols):
            b = 2 * math.pi * (j + 0.5 * (i % 2)) / cols
            k = 1 + r.uniform(-rough, rough)
            v.append((rx * k * math.cos(a) * math.cos(b), ry * k * math.sin(a), rz * k * math.cos(a) * math.sin(b)))
    v.append((0, ry, 0))
    last = len(v) - 1
    at = lambda i, j: 1 + (i - 1) * cols + j % cols
    for j in range(cols):
        f += [(0, at(1, j), at(1, j + 1)), (last, at(rows - 1, j + 1), at(rows - 1, j))]
        for i in range(1, rows - 1):
            o = i % 2
            if o:
                f += [(at(i, j), at(i + 1, j), at(i + 1, j + 1)), (at(i, j), at(i + 1, j + 1), at(i, j + 1))]
            else:
                f += [(at(i, j), at(i + 1, j), at(i, j + 1)), (at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))]
    m = Mesh(np.array(v), np.array(f))
    if np.einsum("ij,ij->i", m.n, m.v).mean() < 0:
        m = Mesh(m.v, m.f[:, ::-1])
    return m


def leaves(m, rgb, y0, y1):
    """Paint for crowns: darker below. A is how freely it moves."""
    k = np.clip((m.v[:, 1] - y0) / (y1 - y0), 0, 1)[:, None]
    m.c = np.concatenate([np.array(rgb) * (0.42 + 0.68 * k), 0.2 + 0.8 * k], 1).astype(np.float32)
    return m


def bark(parts, rgb=(0.34, 0.25, 0.18)):
    m = merge(parts)
    m.c = np.tile(np.array([*rgb, 0.0], np.float32), (len(m.v), 1))
    return m


def stick(a, b, r0, r1, n=5):
    """A tapered bar between two places."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
    s /= np.linalg.norm(s)
    t = np.cross(d, s)
    ang = np.linspace(0, 2 * np.pi, n + 1)[:-1]
    v = [p + r * (math.cos(q) * s + math.sin(q) * t) for p, r in ((a, r0), (b, r1)) for q in ang] + [b]
    f = [g for i in range(n) for g in ((i, (i + 1) % n, n + (i + 1) % n), (i, n + (i + 1) % n, n + i), (n + i, n + (i + 1) % n, 2 * n))]
    m = Mesh(np.array(v), np.array(f))
    if np.einsum("ij,ij->i", m.n[:n], m.v[:n] - a).mean() < 0:
        m = Mesh(m.v, m.f[:, ::-1])
    return m


def trees():
    """Name to mesh. All are about one unit tall per unit of scale, roots at the origin."""
    out = {}
    crowns = {"Oak": [(0, 1.35, 0, 0.95, 0.72, 0.92), (0.55, 1.1, 0.25, 0.6, 0.48, 0.58), (-0.5, 1.15, -0.2, 0.62, 0.5, 0.6), (0.1, 1.75, -0.1, 0.62, 0.5, 0.6)], "Elm": [(0, 1.5, 0, 0.72, 0.92, 0.7), (0.3, 1.05, -0.3, 0.52, 0.45, 0.5), (-0.28, 1.95, 0.12, 0.48, 0.5, 0.46)]}
    for i, (name, lumps) in enumerate(crowns.items()):
        parts = [leaves(blob(a, b, c, 10 * i + k).move(x, y, z), (0.36, 0.47, 0.17), 0.6, 2.2) for k, (x, y, z, a, b, c) in enumerate(lumps)]
        out[name] = merge(parts + [bark([stick((0, -0.4, 0), (0, 1.0, 0), 0.13, 0.09)])])
    out["Poplar"] = leaves(blob(0.36, 1.55, 0.36, 41, 7, 7, 0.10).move(0, 1.6, 0), (0.22, 0.36, 0.17), 0.1, 3.0)
    fir = [leaves(cone(w, y, h, 7), (0.17, 0.30, 0.20), 0.0, 2.6) for w, y, h in ((0.62, 0.25, 1.2), (0.48, 0.85, 1.05), (0.32, 1.4, 1.1))]
    out["Fir"] = merge(fir + [bark([stick((0, -0.4, 0), (0, 0.5, 0), 0.08, 0.07)])])
    out["Bush"] = leaves(blob(0.6, 0.45, 0.6, 51, 4, 7, 0.2).move(0, 0.3, 0), (0.38, 0.47, 0.19), -0.1, 0.8)
    limbs = [stick((0, -0.4, 0), (0.05, 1.0, 0), 0.14, 0.09), stick((0.05, 0.9, 0), (0.62, 1.8, 0.2), 0.08, 0.02), stick((0.05, 1.0, 0), (-0.5, 1.75, -0.25), 0.08, 0.02),
             stick((0.03, 0.95, 0), (0.0, 2.1, 0.1), 0.07, 0.02), stick((0.38, 1.4, 0.1), (0.95, 1.5, -0.15), 0.035, 0.012), stick((-0.28, 1.4, -0.15), (-0.75, 1.35, 0.25), 0.035, 0.012)]
    out["Snag"] = bark(limbs, (0.12, 0.09, 0.08))
    return out


def rocks():
    out = {}
    for i in range(3):
        m = harden(blob(1.0, 0.75, 0.85, 60 + i, 4, 6, 0.3), 20)
        k = np.clip(m.n[:, 1:2] * 0.5 + 0.5, 0, 1)
        m.c = np.concatenate([np.array((0.72, 0.65, 0.56)) * (0.62 + 0.45 * k), 0 * k], 1).astype(np.float32)
        out[f"Rock{i + 1}"] = m
    return out


def sheep():
    body = blob(0.24, 0.17, 0.16, 71, 4, 6, 0.12).move(0, 0.28, 0)
    body.c = np.tile(np.array([0.97, 0.93, 0.84, 0.0], np.float32), (len(body.v), 1))
    head = blob(0.08, 0.08, 0.06, 72, 3, 5, 0.05).move(0.26, 0.27, 0)
    return merge([body, bark([head] + [stick((x, 0, z), (x, 0.2, z), 0.022, 0.03, 3) for x in (-0.13, 0.13) for z in (-0.08, 0.08)], (0.24, 0.20, 0.18))])


def boat():
    """A river barge with one square sail."""
    hull = [np.array([(-1.5, 0.45, 0), (-1.0, 0.3, 0.42), (0.9, 0.3, 0.42), (1.6, 0.6, 0), (0.9, 0.3, -0.42), (-1.0, 0.3, -0.42)]), np.array([(-1.1, -0.25, 0), (-0.8, -0.25, 0.25), (0.8, -0.25, 0.25), (1.2, -0.25, 0), (0.8, -0.25, -0.25), (-0.8, -0.25, -0.25)])]
    polys = [[hull[0][i], hull[0][(i + 1) % 6], hull[1][(i + 1) % 6], hull[1][i]][::-1] for i in range(6)] + [list(hull[0])]
    wood = paint(soup(polys), (0.42, 0.28, 0.17), WOOD)
    mast = bark([stick((0.1, 0, 0), (0.1, 2.9, 0), 0.05, 0.03, 4)])
    mast.c[:, 3] = WOOD
    v, f = [], []
    for i in range(5):
        for j in range(5):
            u, w = i / 4 * 2 - 1, j / 4
            v.append((0.12 + 0.42 * (1 - u * u) * math.sin(math.pi * min(1, w + 0.12)), 0.85 + 1.85 * w, u * (0.98 - 0.12 * w)))
    f = [g for i in range(4) for j in range(4) for q in [i * 5 + j] for g in ((q, q + 1, q + 6), (q, q + 6, q + 5))]
    sail = Mesh(np.array(v), np.array(f))
    sail.c = np.array([(*((0.22, 0.36, 0.62) if i in (1, 3) else (0.95, 0.90, 0.80)), PLAIN) for i in range(5) for _ in range(5)], np.float32)
    back = Mesh(sail.v, sail.f[:, ::-1], -sail.n, None, sail.c)
    return merge([wood, mast, sail, back])


def mill():
    """The tower of a windmill; its sails are a thing of their own."""
    return merge(drum(1.15, -1.5, 3.4, 10, PALE, HOUSE, False, 0.72) + [cone(1.0, 3.3, 1.2, 10, TILE, ROOF, 0.05), paint(stick((0, 3.6, 0.5), (0, 3.6, 1.25), 0.09, 0.07), TIMBER, WOOD)])


def sails():
    out = []
    for k in range(4):
        parts = [paint(stick((0, 0, 0), (0, 2.9, 0), 0.05, 0.03, 4), TIMBER, WOOD)]
        for flip in (False, True):
            q = [(0.06, 0.6, 0.02), (0.62, 0.6, 0.02), (0.55, 2.85, 0.02), (0.06, 2.85, 0.02)]
            parts.append(paint(soup([q[::-1] if flip else q]), (0.94, 0.89, 0.78), PLAIN))
        out += [m.rot(0, 0, 90 * k) for m in parts]
    return merge(out)


# ------------------------------------------------------------------------------------------------------- the dark army

def soldier(kind):
    """A minion of a few bars and lumps. A of the color is how much a part moves with the arms."""
    r = 80 + kind
    big = (1.0, 1.28, 0.92)[kind]
    dress = ((0.30, 0.22, 0.16), (0.27, 0.27, 0.30), (0.33, 0.17, 0.13))[kind]
    parts = []

    def add(m, rgb, arm=0.0):
        m.c = np.tile(np.array([*rgb, arm], np.float32), (len(m.v), 1))
        parts.append(m)
    add(stick((-0.06, 0, 0.02), (-0.05, 0.26, 0), 0.035, 0.055, 4), dress)
    add(stick((0.06, 0, -0.03), (0.05, 0.26, 0), 0.035, 0.055, 4), dress)
    add(blob(0.115, 0.15, 0.085, r, 4, 6, 0.05).move(0, 0.37, 0.01), dress)
    add(blob(0.055, 0.06, 0.06, r + 5, 3, 5, 0.05).move(0, 0.55, 0.05), SKIN)
    if kind == 1:
        for s in (-1, 1):
            add(stick((0.04 * s, 0.58, 0.04), (0.13 * s, 0.67, 0.05), 0.02, 0.004, 3), (0.80, 0.74, 0.62))
    add(stick((0.12, 0.46, 0), (0.17, 0.34, 0.14), 0.035, 0.028, 4), SKIN, 1.0)
    add(stick((-0.12, 0.46, 0), (-0.16, 0.36, 0.13), 0.035, 0.028, 4), SKIN, 0.4)
    if kind == 0:
        add(stick((0.17, 0.05, 0.16), (0.17, 0.98, 0.13), 0.012, 0.010, 3), TIMBER, 1.0)
        add(stick((0.17, 0.96, 0.13), (0.17, 1.10, 0.13), 0.028, 0.002, 3), (0.62, 0.60, 0.60), 1.0)
    elif kind == 1:
        add(stick((0.17, 0.28, 0.16), (0.17, 0.80, 0.22), 0.016, 0.016, 3), TIMBER, 1.0)
        add(paint(soup([[(0.17, 0.62, 0.24), (0.17, 0.60, 0.38), (0.17, 0.86, 0.40), (0.17, 0.80, 0.24)], [(0.17, 0.80, 0.24), (0.17, 0.86, 0.40), (0.17, 0.60, 0.38), (0.17, 0.62, 0.24)]]), IRON), (0.58, 0.56, 0.58), 1.0)
    else:
        q = [(-0.30, 0.18, 0.17), (-0.03, 0.18, 0.19), (-0.03, 0.56, 0.19), (-0.30, 0.56, 0.17)]
        add(soup([q, q[::-1]]), (0.44, 0.29, 0.17), 0.3)
    return merge(parts).scale(big)


def speck(kind):
    """The same minion for where he is only a few points of the screen tall."""
    dress = ((0.30, 0.22, 0.16), (0.27, 0.27, 0.30), (0.33, 0.17, 0.13))[kind]
    body = stick((0, 0, 0), (0, 0.50, 0), 0.10, 0.13, 4)
    head = stick((0, 0.50, 0.02), (0, 0.62, 0.05), 0.055, 0.03, 3)
    parts = [(body, dress, 0.0), (head, SKIN, 0.0)]
    if kind < 2:
        parts.append((stick((0.17, 0.1, 0.14), (0.17, (1.08, 0.86)[kind], 0.14), 0.02, 0.012, 3), TIMBER, 1.0))
    else:
        q = [(-0.30, 0.18, 0.17), (-0.03, 0.18, 0.19), (-0.03, 0.56, 0.19), (-0.30, 0.56, 0.17)]
        parts.append((soup([q, q[::-1]]), (0.44, 0.29, 0.17), 0.3))
    for m, rgb, arm in parts:
        m.c = np.tile(np.array([*rgb, arm], np.float32), (len(m.v), 1))
    return merge([m for m, _, _ in parts]).scale((1.0, 1.28, 0.92)[kind])


def siege_tower():
    """A tower on wheels, clad with hides, with a bridge on top."""
    out = [block(-1.3 + 0.22 * k, 1.3 - 0.22 * k, 0.6 + 2.2 * k, 2.8 + 2.2 * k, -1.3 + 0.22 * k, 1.3 - 0.22 * k, ((0.30, 0.21, 0.15), (0.36, 0.25, 0.17))[k % 2], WOOD) for k in range(4)]
    out += [paint(stick((s * 1.42, 0.0 if t else 9.4, z), (s * (0.5 if t else 0.72), 9.4 if t else 9.9, z * 0.5), 0.12, 0.09, 4), TIMBER, WOOD) for s in (-1, 1) for z in (-1.4, 1.4) for t in (0, 1)]
    out += teeth([(-0.75, 0.7), (0.75, 0.7)], 9.4, 0.4, 0.7, 0.12, 0.12, TIMBER) + [block(-0.6, 0.6, 9.1, 9.25, 0.6, 2.4, TIMBER, WOOD)]
    for s in (-1, 1):
        for z in (-0.85, 0.85):
            out += [m.rot(0, 0, 90).move(s * 1.42 + 0.12, 0.62, z) for m in drum(0.62, -0.12, 0.12, 10, (0.26, 0.19, 0.14), WOOD)]
    return merge(out)


def thrower():
    """An engine that hurls burning stones."""
    bar = lambda a, b, r=0.12: paint(stick(a, b, r, r, 4), TIMBER, WOOD)
    out = [bar((s, 0.3, -1.6), (s, 0.3, 1.6), 0.16) for s in (-0.8, 0.8)] + [bar((s, 0.3, z), (s * 0.7, 2.5, 0)) for s in (-0.8, 0.8) for z in (-0.9, 0.9)]
    out += [bar((-0.75, 2.4, 0), (0.75, 2.4, 0)), bar((0, 1.3, -1.7), (0, 4.6, 1.3), 0.1), block(-0.5, 0.5, 0.7, 1.7, -2.2, -1.3, (0.34, 0.30, 0.28))]
    return merge(out)


def tent():
    a = np.linspace(0, 2 * np.pi, 9)
    m = cone(1.1, 0, 1.7, 8, (0.42, 0.20, 0.15), WOOD)
    m.c[::2, :3] *= 0.7
    return merge([m, paint(stick((0, 1.5, 0), (0, 2.3, 0), 0.03, 0.02, 3), TIMBER, WOOD)])


def cloth(wide, tall, rows=6, cols=5, along=True):
    """A flag beside its pole, or a banner that hangs. UV across and down, A how freely it moves."""
    v, uv, c = [], [], []
    for i in range(rows):
        for j in range(cols):
            a, b = j / (cols - 1), i / (rows - 1)
            v.append((a * wide, -b * tall, 0) if along else ((a - 0.5) * wide, -b * tall, 0))
            uv.append((a, b))
            c.append((1, 1, 1, a if along else b))
    f = [g for i in range(rows - 1) for j in range(cols - 1) for q in [i * cols + j] for g in ((q, q + cols, q + cols + 1), (q, q + cols + 1, q + 1))]
    return Mesh(np.array(v), np.array(f), np.tile([0, 0, 1.0], (len(v), 1)), np.array(uv), np.array(c))


def card(rows=2):
    """An upright card with its foot at the origin; the shaders turn it to the eye."""
    v, uv = [], []
    for i in range(rows):
        for x in (-0.5, 0.5):
            v.append((x, i / (rows - 1), 0))
            uv.append((x + 0.5, i / (rows - 1)))
    f = [g for i in range(rows - 1) for q in [2 * i] for g in ((q, q + 1, q + 3), (q, q + 3, q + 2))]
    return Mesh(np.array(v), np.array(f), np.tile([0, 0, 1.0], (len(v), 1)), np.array(uv))


def bird():
    m = Mesh(np.array([(0, 0, 0.22), (0, 0, -0.2), (-0.55, 0, -0.05), (0.55, 0, -0.05)]), np.array([(0, 1, 2), (0, 3, 1)]))
    m.c = np.array([(1, 1, 1, 0), (1, 1, 1, 0), (1, 1, 1, 1), (1, 1, 1, 1)], np.float32)
    return m


# -------------------------------------------------------------------------------------------------------------- giants

def carve(solid, low, high, count):
    """The skin of a solid that is given as a function of places, below zero inside (naive surface nets)."""
    low, high = np.array(low, float), np.array(high, float)
    size = (high - low).max() / count
    n = np.ceil((high - low) / size).astype(int) + 1
    axes = [low[k] + size * np.arange(n[k]) for k in range(3)]
    d = solid(np.stack(np.meshgrid(*axes, indexing="ij"), -1))
    inside = d < 0
    corner = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    part = lambda q, a, b, c: q[a:n[0] - 1 + a, b:n[1] - 1 + b, c:n[2] - 1 + c]
    total = sum(part(inside, *k).astype(int) for k in corner)
    active = (total > 0) & (total < 8)
    place, hits = np.zeros((*active.shape, 3)), np.zeros(active.shape)
    for p in corner:
        for axis in range(3):
            if p[axis]:
                continue
            q = tuple(1 if k == axis else p[k] for k in range(3))
            a, b = part(d, *p), part(d, *q)
            cross = (a < 0) != (b < 0)
            t = np.where(cross, a / np.where(cross, a - b, 1), 0)
            for k in range(3):
                place[..., k] += np.where(cross, p[k] + (t if k == axis else 0), 0)
            hits += cross
    index = np.full(active.shape, -1)
    index[active] = np.arange(active.sum())
    cells = np.argwhere(active)
    v = low + size * (cells + place[active] / hits[active][:, None])
    f = []
    for axis in range(3):
        u, w = (axis + 1) % 3, (axis + 2) % 3
        a = inside[tuple(slice(0, -1) if k == axis else slice(None) for k in range(3))]
        b = inside[tuple(slice(1, None) if k == axis else slice(None) for k in range(3))]
        for out in (True, False):
            for e in np.argwhere(a & ~b if out else ~a & b):
                if min(e[u], e[w]) < 1 or e[u] >= n[u] - 1 or e[w] >= n[w] - 1:
                    continue
                quad = []
                for du, dw in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    c = e.copy()
                    c[u] -= 1 - du
                    c[w] -= 1 - dw
                    quad.append(index[tuple(c)])
                quad = quad if out else quad[::-1]
                f += [(quad[0], quad[1], quad[2]), (quad[0], quad[2], quad[3])]
    return Mesh(v, np.array(f))


def giant(kind):
    """A horned beast that towers over the walls, about one unit tall. It looks along +Z. A is how much of a part belongs to the raised arm."""
    def pole(p, a, b, r0, r1):
        a, b = np.array(a, float), np.array(b, float)
        t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        return np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1) - (r0 + (r1 - r0) * t)

    def egg(p, c, r):
        r = np.array(r, float)
        q = (p - np.array(c)) / r
        return (np.linalg.norm(q, axis=-1) - 1) * r.min()

    def join(a, b, k):
        h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
        return b + (a - b) * h - k * h * (1 - h)

    axe = kind == 1
    hand = np.array((0.36, 0.76, 0.20)) if axe else np.array((0.37, 0.52, 0.26))
    head = np.array((0.0, 0.80, 0.19))

    def flesh(p):
        d = egg(p, (0, 0.62, 0.02), (0.23, 0.17, 0.16))
        d = join(d, egg(p, (0, 0.45, 0.03), (0.17, 0.14, 0.145)), 0.07)
        d = join(d, egg(p, (0, 0.72, -0.05), (0.19, 0.11, 0.12)), 0.06)
        for s in (-1, 1):
            d = join(d, pole(p, (0.10 * s, 0.38, 0), (0.15 * s, 0.20, 0.05), 0.095, 0.070), 0.05)
            d = join(d, pole(p, (0.15 * s, 0.20, 0.05), (0.15 * s, 0.03, -0.01), 0.068, 0.055), 0.03)
            d = join(d, egg(p, (0.15 * s, 0.02, 0.05), (0.065, 0.035, 0.10)), 0.03)
        d = join(d, egg(p, head, (0.085, 0.085, 0.095)), 0.05)
        d = join(d, egg(p, head + (0, -0.045, 0.075), (0.055, 0.045, 0.055)), 0.03)
        d = join(d, pole(p, (-0.22, 0.68, 0), (-0.33, 0.46, 0.06), 0.085, 0.060), 0.05)
        d = join(d, pole(p, (-0.33, 0.46, 0.06), (-0.30, 0.28, 0.17), 0.062, 0.050), 0.03)
        d = join(d, egg(p, (-0.29, 0.24, 0.19), (0.055, 0.065, 0.055)), 0.03)
        elbow = (0.40, 0.58, 0.02) if axe else (0.36, 0.50, 0.04)
        d = join(d, pole(p, (0.22, 0.69, 0), elbow, 0.088, 0.062), 0.05)
        d = join(d, pole(p, elbow, hand, 0.064, 0.050), 0.03)
        return join(d, egg(p, hand, (0.058, 0.058, 0.058)), 0.02)

    def horns(p):
        d = np.full(p.shape[:-1], 9.0)
        for s in (-1, 1):
            points = [head + (0.06 * s, 0.05, -0.01), head + (0.15 * s, 0.09, 0.0), head + (0.19 * s, 0.17, 0.05), head + (0.15 * s, 0.25, 0.09)]
            for k, (a, b) in enumerate(zip(points[:-1], points[1:])):
                d = np.minimum(d, pole(p, a, b, 0.034 - 0.010 * k, 0.024 - 0.010 * k))
        return d

    def iron_(p):
        d = np.full(p.shape[:-1], 9.0)
        for s in (-1, 1):
            d = np.minimum(d, np.maximum(egg(p, (0.225 * s, 0.735, 0), (0.125, 0.10, 0.125)), 0.70 - p[..., 1]))
            for x, y, z in ((0.27, 0.90, 0.0), (0.33, 0.84, 0.05), (0.31, 0.85, -0.08)):
                d = np.minimum(d, pole(p, (0.24 * s, 0.76, z * 0.6), (x * s, y, z), 0.030, 0.004))
        return np.minimum(d, np.maximum(np.abs(p[..., 1] - 0.415) - 0.026, egg(p, (0, 0.42, 0.03), (0.185, 0.3, 0.16))))

    def arms_(p):
        way = np.array((0.10, 0.80, 0.30) if axe else (0.16, 0.42, 0.86))
        way = way / np.linalg.norm(way)
        d = pole(p, hand - way * 0.22, hand + way * 0.48, 0.018, 0.020)
        tip = hand + way * 0.44
        if axe:
            q = p - tip
            out = q @ np.array((0, -way[2], way[1]))
            along = q @ way
            blade = np.maximum(np.maximum(np.abs(q[..., 0]) - 0.016 * (1.2 - np.abs(out) * 4), np.abs(along) - (0.045 + np.abs(out) * 0.55)), np.abs(out) - 0.19)
            return np.minimum(d, blade)
        d = np.minimum(d, egg(p, tip, (0.085, 0.085, 0.085)))
        for a in range(3):
            for s in (-1, 1):
                e = np.zeros(3)
                e[a] = s
                d = np.minimum(d, pole(p, tip, tip + e * 0.15, 0.030, 0.003))
        return d

    parts = []
    for solid, rgb, count in ((flesh, (0.36, 0.25, 0.20), 46), (horns, (0.82, 0.74, 0.58), 34), (iron_, (0.22, 0.21, 0.24), 44), (arms_, (0.26, 0.24, 0.25), 54)):
        low, high = {horns: ((-0.26, 0.76, 0.08), (0.26, 1.12, 0.36)), arms_: ((0.12, 0.2, -0.2), (0.72, 1.42, 1.0))}.get(solid, ((-0.52, -0.04, -0.30), (0.52, 1.0, 0.42)))
        m = carve(solid, low, high, count)
        m.c = np.tile(np.array([*rgb, 0], np.float32), (len(m.v), 1))
        arm = np.ones(len(m.v)) if solid is arms_ else np.clip((m.v[:, 0] - 0.20) / 0.07, 0, 1) if solid in (flesh, iron_) else np.zeros(len(m.v))
        m.c[:, 3] = arm
        if solid is flesh:
            dark = (m.v[:, 1] < 0.40) & (m.v[:, 1] > 0.17)
            m.c[dark, :3] = (0.20, 0.13, 0.10)
            eye = np.min([np.linalg.norm(m.v - (head + (0.035 * s, 0.018, 0.088)), axis=1) for s in (-1, 1)], 0)
            m.c[eye < 0.019, :3] = (1.0, 0.45, 0.10)
        parts.append(m)
    return merge(parts)
