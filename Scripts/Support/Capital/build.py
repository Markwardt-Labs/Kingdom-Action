"""Builds Highcrown as it is seen from far away, in peace and under siege: python3 build.py [model | imports]     needs numpy and pillow

Writes Assets/Capital/: the model, the pictures its ground is painted with, and the materials. "model" leaves out the
pictures, which take longest. "imports" sets the import options once Godot has seen the files. The model has these nodes:
  Always, Peace, Siege   what stands there in both states or in one of them
  .../Set_<state>_<thing>  points, each of them a place for one more of a thing: UV is (turn in radians, size), the color is four
                         numbers for the shader of the thing. Source/World/Capital.cs makes one MultiMesh of each
  Kit/<thing>            the things"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "Vault")]
sys.dont_write_bytecode = True
import land
import setup
import shapes as s
from land import BRIDGE, CITY, GATE, GATEWAY, KEEP, LEVEL, MIDDLE, RIVER, ROADS, SPAN, ring, rise, rng, step
from vault_core import Glb, Mesh, ROOT, merge, soup

OUT = os.path.join(ROOT, "Assets", "Capital")
STATES = ("Always", "Peace", "Siege", "Kit")


class Scene:
    def __init__(self):
        self.pieces = {}    # (state, name) -> [(material, mesh)]
        self.sets = {}      # (state, thing) -> [(x, y, z, turn, size, a, b, c, d)]
        self.kit = {}       # thing -> (material, mesh)

    def add(self, state, name, material, *meshes):
        self.pieces.setdefault((state, name), []).append((material, merge(list(meshes))))

    def put(self, state, thing, place, turn=0.0, size=1.0, more=(0, 0, 0, 0)):
        self.sets.setdefault((state, thing), []).append((*place, turn, size, *more))

    def write(self, path):
        out = Glb()
        tops = {state: out.node(state) for state in STATES}
        for (state, name), parts in sorted(self.pieces.items()):
            names = sorted({m for m, _ in parts})
            out.mesh_node(name, [(m, merge([mesh for n, mesh in parts if n == m])) for m in names], parent=tops[state])
        for thing, (material, mesh) in sorted(self.kit.items()):
            out.mesh_node(thing, [(material, mesh)], parent=tops["Kit"])
        for (state, thing), rows in sorted(self.sets.items()):
            assert thing in self.kit, thing
            a = np.array(rows, float)
            attributes = {"POSITION": out._data(a[:, :3].astype("<f4"), 34962, "VEC3", 5126, limits=True), "TEXCOORD_0": out._data(a[:, 3:5].astype("<f4"), 34962, "VEC2", 5126),
                          "COLOR_0": out._data(np.round(np.clip(a[:, 5:9], 0, 1) * 255).astype(np.uint8), 34962, "VEC4", 5121, normalized=True)}
            out.meshes.append({"name": f"{state}_{thing}", "primitives": [{"attributes": attributes, "mode": 0}]})
            out.node(f"Set_{state}_{thing}", tops[state], mesh=len(out.meshes) - 1)
        return out.write(path)


def ground(x, z):
    return float(land.height(np.array([float(x)]), np.array([float(z)]))[0])


def grounds(x, z):
    return land.height(np.asarray(x, float), np.asarray(z, float))


# --------------------------------------------------------------------------------------------------------------- ground

def terrain(scene):
    """One disc around the middle, finer near it. What lies behind the eye is left out."""
    around = 720
    r = np.concatenate([np.linspace(0, 480, 236)[1:], 480 * (2700 / 480) ** (np.linspace(0, 1, 105)[1:])])
    a = np.linspace(0, 2 * np.pi, around + 1)
    A, R = np.meshgrid(a, r)
    x, z = MIDDLE[0] + R * np.cos(A), MIDDLE[1] + R * np.sin(A)
    y = grounds(x, z)
    v = np.stack([x, y, z], -1).reshape(-1, 3)
    n = around + 1
    i = (np.arange(len(r) - 1)[:, None] * n + np.arange(around)[None]).reshape(-1)
    f = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1)])
    m = Mesh(v, f)
    if m.n[:, 1].mean() < 0:
        m = Mesh(v, f[:, ::-1])

    # Beyond what the picture covers: woods, meadows, rock and snow.
    px, pz, h, up = v[:, 0], v[:, 2], v[:, 1], m.n[:, 1]
    woods = step(-0.1, 0.35, land.noise(px, pz, 120, 51, 4))[:, None]
    c = np.array((0.47, 0.56, 0.27)) * (1 - woods) + np.array((0.24, 0.36, 0.20)) * woods
    c = c * (1 + 0.12 * land.noise(px, pz, 40, 52, 3))[:, None]
    bare = np.clip((h - 62 + 26 * land.noise(px, pz, 90, 53, 3)) / 60 + (0.80 - up) * 2.5, 0, 1)[:, None]
    c = c * (1 - bare) + np.array((0.50, 0.47, 0.48)) * bare
    snow = (step(112, 160, h + 34 * land.noise(px, pz, 70, 54, 3)) * step(0.42, 0.62, up))[:, None]
    c = c * (1 - snow) + np.array((0.97, 0.97, 1.0)) * snow
    m.c = np.concatenate([np.clip(c, 0, 1), bare], 1).astype(np.float32)

    middle = m.v[m.f].mean(1)
    seen = middle[:, 2] < 470
    far = np.hypot(middle[:, 0] - MIDDLE[0], middle[:, 2] - MIDDLE[1])
    part = np.floor(np.degrees(np.arctan2(middle[:, 2] - MIDDLE[1], middle[:, 0] - MIDDLE[0])) / 45).astype(int)
    for k in range(-4, 4):
        for name, use in (("Near", far < 480), ("Far", far >= 480)):
            f = m.f[seen & (part == k) & use]
            if len(f):
                used, back = np.unique(f, return_inverse=True)
                scene.add("Always", f"{name}_{k + 4}", "Land", Mesh(m.v[used], back.reshape(-1, 3), m.n[used], None, m.c[used]))


def water(scene):
    line = RIVER
    d = np.gradient(line[:, :2], axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    side = np.stack([-d[:, 1], d[:, 0]], 1)
    across = np.linspace(-1, 1, 7)
    v = np.array([[*(p[:2] + n * w * (p[2] + 5)), 0] for p, n in zip(line, side) for w in across])
    v = np.stack([v[:, 0], np.full(len(v), LEVEL), v[:, 1]], 1)
    f = [g for i in range(len(line) - 1) for j in range(6) for q in [i * 7 + j] for g in ((q, q + 1, q + 8), (q, q + 8, q + 7))]
    m = Mesh(v, np.array(f))
    if m.n[:, 1].mean() < 0:
        m = Mesh(v, np.array(f)[:, ::-1])
    m.uv = np.array([(i * 4.0, w) for i in range(len(line)) for w in across], np.float32)
    scene.add("Always", "River", "Water", m)


# ----------------------------------------------------------------------------------------------------------------- city

def walls(scene):
    """The ring of walls with its towers and the gate. One stretch has been broken down in the siege."""
    count = 32
    turn = 2 * np.pi / count
    corners = [ring(1.0, GATE + turn * (k + 0.5)) for k in range(count)]
    tall, thick = 6.6, 0.9
    broken = {28, 29}

    def segment(a, b, full=True):
        d = (b - a) / np.linalg.norm(b - a)
        n = np.array([-d[1], d[0]]) * thick
        if n @ (a - KEEP) < 0:
            n = -n
        ya, yb = ground(*(a - n * 2)), ground(*(b - n * 2))
        q = [a + n, b + n, b - n, a - n]
        top = [ya + tall, yb + tall, yb + tall, ya + tall]
        polys = [[(q[i][0], (ya, yb, yb, ya)[i] - 9, q[i][1]), (q[(i + 1) % 4][0], (ya, yb, yb, ya)[(i + 1) % 4] - 9, q[(i + 1) % 4][1]), (q[(i + 1) % 4][0], top[(i + 1) % 4], q[(i + 1) % 4][1]), (q[i][0], top[i], q[i][1])] for i in (0, 2)]
        polys.append([(q[i][0], top[i], q[i][1]) for i in range(4)])
        m = soup(polys)
        for k in range(0, len(m.v), 4):         # every side looks outward
            out = (m.v[k:k + 4].mean(0) - np.array([(a[0] + b[0]) / 2, (ya + yb) / 2, (a[1] + b[1]) / 2]))
            if m.n[k] @ out < 0:
                rows = (m.f >= k).all(1) & (m.f < k + 4).all(1)
                m.f[rows] = m.f[rows][:, ::-1]
                m.n[k:k + 4] *= -1
        outer = [(*(a + n * 0.8), 0), (*(b + n * 0.8), yb - ya)]
        return [s.paint(m, s.STONE)] + s.teeth(outer, ya + tall, 0.8, 0.95, 0.4, 0.6)

    for k in range(count):
        a, b = corners[k - 1], corners[k]
        if k == 0:
            continue                             # here is the gate
        state = "Peace" if k in broken else "Always"
        scene.add(state, "Walls", "Town", *segment(a, b))
        if k in broken:
            r = rng(300 + k)
            for i in range(34):
                p = a + (b - a) * r.random() + r.normal(0, 1.9, 2)
                scene.put("Siege", f"Rock{r.integers(1, 4)}", (p[0], ground(*p) + 0.2, p[1]), r.uniform(0, 6), r.uniform(0.5, 1.5), (0.6, 0, 0, r.random()))
            stub = a + (b - a) * (0.22 if k == 28 else 0.75)
            scene.add("Siege", "Walls", "Town", *(segment(a, stub) if k == 28 else segment(stub, b)))
    for k, p in enumerate(corners):
        y = ground(*(KEEP + (p - KEEP) * 0.985))
        r, h = 2.15, 9.6
        shaft = s.turned(s.drum(r, -9, h, 12, s.STONE, s.HOUSE, False), 0, p[0], y, p[1])
        if k == 28:
            scene.add("Siege", "Walls", "Town", *s.turned(s.drum(r, -9, 4.5, 12, s.STONE, s.HOUSE), 0, p[0], y, p[1]))
        state = "Peace" if k == 28 else "Always"
        scene.add(state, "Walls", "Town", *shaft, *s.turned(s.crowned(r, h, 12), 0, p[0], y, p[1]))
        if k % 3 != 1:
            scene.add("Peace" if k % 4 == 0 or k == 28 else "Always", "Walls", "Town", s.cone(r * 0.98, h + 0.5, 4.2, 12, s.TILE, s.ROOF, 0.06).move(p[0], y, p[1]))
        state = "Peace" if k == 28 or (k % 4 == 0 and k % 3 != 1) else "Always"
        scene.put(state, "Flag", (p[0], y + h + (6.4 if k % 3 != 1 else 3.2), p[1]), 0.0, 1.0 if k % 2 else 0.8, (0.0, 0.5, 0, (k * 0.37) % 1))
        scene.add(state, "Walls", "Town", *s.turned(s.drum(0.05, h, h + (6.5 if k % 3 != 1 else 3.3), 4, s.IRON, s.WOOD, False), 0, p[0], y, p[1]))

    # The gate: two great towers, and between them the arch with its dark passage.
    a, b = corners[-1], corners[0]
    middle, way = (a + b) / 2, (b - a) / np.linalg.norm(b - a)
    yaw = math.degrees(math.atan2(-way[1], way[0]))
    if (np.array([math.sin(math.radians(yaw)), math.cos(math.radians(yaw))]) @ (middle - KEEP)) < 0:
        yaw += 180
    y = ground(*GATEWAY) - 0.3
    half = np.linalg.norm(b - a) / 2
    gate = []
    for side in (-1, 1):
        gate += [m.move(side * 4.6, 0, 0.4) for m in s.drum(2.7, -8, 13.5, 14, s.STONE, s.HOUSE, False) + s.crowned(2.7, 13.5, 14)]
        gate += [s.cone(2.5, 14.0, 5.0, 14, s.TILE, s.ROOF, 0.06).move(side * 4.6, 0, 0.4)]
        gate.append(s.block(min(side * 6.4, side * half), max(side * 6.4, side * half), -8, tall, -thick, thick))
        gate += s.teeth([(min(side * 6.4, side * half), thick * 0.8), (max(side * 6.4, side * half), thick * 0.8)], tall, 0.8, 0.95, 0.4, 0.6)
        gate.append(s.block(min(side * 1.9, side * 3.2), max(side * 1.9, side * 3.2), -8, 10.5, -1.6, 1.7))
    gate += [s.block(-1.9, 1.9, 5.6, 10.5, -1.6, 1.7)] + s.teeth([(-3, 1.4), (3, 1.4)], 10.5, 0.7, 0.9, 0.4, 0.5)
    arch = [(1.9 * math.cos(q), 3.7 + 1.9 * math.sin(q)) for q in np.linspace(0, np.pi, 9)]
    for (x0, y0), (x1, y1) in zip(arch[:-1], arch[1:]):
        gate.append(s.paint(soup([[(x1, y1, 1.7), (x0, y0, 1.7), (x0, 5.7, 1.7), (x1, 5.7, 1.7)]]), s.STONE))
    gate.append(s.paint(soup([[(-1.9, -2, -0.6), (1.9, -2, -0.6), (1.9, 5.7, -0.6), (-1.9, 5.7, -0.6)]]), (0.10, 0.07, 0.06)))
    scene.add("Always", "Walls", "Town", *s.turned(gate, yaw, middle[0], y, middle[1]))
    for side in (-1, 1):
        q = Mesh(np.array([[side * 4.6, 11.4, 3.25]]), np.zeros((0, 3))).rot(yaw).move(middle[0], y, middle[1]).v[0]
        scene.put("Always", "Banner", q, math.radians(yaw), 1.0, (0, 0.2, 0, side * 0.3 + 0.5))
        q = Mesh(np.array([[side * 4.6, 20.6, 0.4]]), np.zeros((0, 3))).rot(yaw).move(middle[0], y, middle[1]).v[0]
        scene.put("Always", "Flag", q, 0.0, 1.3, (0, 0.5, 0, side * 0.2 + 0.5))


def castle(scene):
    """The Crownhold: a ring wall, halls, and a crowd of slender towers around the highest one."""
    y = land.CROWN + 1.0
    cx, cz = KEEP
    out, high = [], []
    r = rng(400)
    outer = [(cx + 17.5 * math.cos(q), cz + 14.5 * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 11)[:-1] + 0.35]
    for i, (a, b) in enumerate(zip(outer, outer[1:] + outer[:1])):
        long = math.hypot(b[0] - a[0], b[1] - a[1])
        turn = -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        out += s.turned([s.block(-long / 2, long / 2, -9, 7.0, -0.8, 0.8, s.PALE)] + s.teeth([(-long / 2, 0.55), (long / 2, 0.55)], 7.0, 0.7, 0.85, 0.35, 0.5, s.PALE) + s.teeth([(-long / 2, -0.55), (long / 2, -0.55)], 7.0, 0.7, 0.85, 0.35, 0.5, s.PALE), turn, (a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2)
        tall = (11, 13, 10)[i % 3]
        high.append((a[0], a[1], 1.55, tall, 6.5 + i % 2))
    # x, z from the middle, radius, height of the shaft, height of the roof
    high += [(cx + x, cz + z, w, h, p) for x, z, w, h, p in ((0.5, -1.0, 3.1, 33, 13.5), (-7.5, 1.5, 1.9, 24, 10), (7.8, -2.5, 2.0, 25, 10.5), (4.2, 5.6, 1.5, 19, 8.5), (-3.6, 5.4, 1.4, 17, 8), (-9.8, -5.0, 1.6, 17, 8), (10.5, 3.6, 1.5, 15, 7.5), (2.5, -8.0, 1.7, 22, 9))]
    for i, (x, z, w, h, p) in enumerate(high):
        out += s.turned(s.spire(w, 0, h, p, 12, s.PALE), 0, x, y, z)
        scene.put("Always", "Flag", (x, y + h + w * 0.9 + p + 1.5, z), 0.0, 1.0 + (0.9 if h > 30 else 0.3 if h > 20 else 0), (0, 0.5, 0, r.random()))
    out += s.turned(s.house(17, 6.5, 13, 0.75, s.PALE, s.SLATE, 0), 8, cx - 1, y, cz + 3.4) + s.turned(s.house(11, 6.0, 16.5, 0.8, s.PALE, s.SLATE, 0), 98, cx + 1.0, y, cz - 3.2)
    out += s.turned(s.house(9, 5, 9, 0.7, s.PALE, s.SLATE, 0.3), -30, cx + 9.5, y, cz + 1) + s.turned(s.house(8, 5, 9, 0.7, s.PALE, s.SLATE, 0.3), 35, cx - 9.5, y, cz - 1)
    for x in (-6.2, 6.2):
        out.append(s.block(cx + x - 0.5, cx + x + 0.5, y, y + 11.5, cz + 6.4, cz + 7.6, s.PALE))
    scene.add("Always", "Castle", "Town", *out)
    front = [p for p in outer if p[1] > cz + 8]
    for a, b in zip(front[:-1], front[1:]):
        p = ((a[0] + b[0]) / 2, y + 6.4, (a[1] + b[1]) / 2)
        way = np.array([p[0] - cx, (p[2] - cz) * 1.5])
        way /= np.linalg.norm(way)
        scene.put("Always", "Banner", (p[0] + way[0] * 1.0, p[1], p[2] + way[1] * 1.0), math.atan2(way[0], way[1]), 0.85, (0, 0.2, 0, r.random()))


HOUSES = ((2.7, 2.0, 1.9), (3.5, 2.1, 2.7), (2.1, 2.3, 3.3), (4.3, 2.2, 2.3))
WALLS = ((0.94, 0.87, 0.75), (0.92, 0.82, 0.66), (0.88, 0.83, 0.76), (0.96, 0.90, 0.80))


def town(scene):
    """Rows of houses along streets that go around the hill, avenues between them, churches, halls and gardens. Returns where the houses are."""
    for i, (w, d, h) in enumerate(HOUSES):
        scene.kit[f"House{i + 1}"] = ("Town", merge(s.house(w, d, h, 0.62 + 0.05 * (i % 2), WALLS[i], s.TILE, (0.3, -0.28, 0.2, 0.33)[i])))
    r = rng(500)
    homes, marks = [], []
    avenues = [(GATE, 1.7), (GATE + 1.35, 1.1), (GATE - 1.25, 1.1), (GATE + 2.75, 1.0), (GATE - 2.6, 1.0)]
    # What is larger than a house, by its ring and angle.
    large = [(0.60, GATE + 0.42, "church"), (0.78, GATE - 0.62, "church"), (0.70, GATE + 1.9, "church"), (0.55, GATE - 0.95, "tower"), (0.82, GATE + 0.85, "tower"), (0.45, GATE + 0.95, "tower"), (0.86, GATE - 0.22, "tower"), (0.66, GATE - 1.65, "tower"), (0.72, GATE + 0.12, "hall"), (0.42, GATE - 0.35, "hall"), (0.84, GATE - 1.0, "hall"), (0.62, GATE + 2.6, "tower")]
    for i, (t, q, what) in enumerate(large):
        x, z = ring(t, q)
        y = ground(x, z)
        turn = -math.degrees(q) + 90
        if what == "church":
            parts = s.house(8.5, 3.8, 5.0, 0.9, s.PALE, s.SLATE, 0) + s.turned(s.spire(1.25, 0, 10.5, 6.5, 8, s.PALE), 0, -4.4)
        elif what == "tower":
            parts = s.spire(1.15, 0, 8.5 + i % 3, 5.0, 8, s.STONE, s.TILE)
        else:
            parts = s.house(8.0, 4.2, 4.6, 0.7, s.PALE, s.TILE, 0.3) + s.turned(s.house(3.4, 3.0, 5.6, 0.8, s.PALE, s.TILE, 0), 90)
        scene.add("Always", "Castle", "Town", *s.turned(parts, turn, x, y, z))
        marks.append((x, z, 5.5 if what != "tower" else 2.6))
    marks = np.array(marks)
    t = 0.265
    while t < 0.955:
        q = r.uniform(0, 1)
        end = q + 2 * np.pi
        while q < end:
            kind = r.choice(4, p=(0.42, 0.24, 0.22, 0.12))
            w, d, h = HOUSES[kind]
            size = r.uniform(0.86, 1.16)
            speed = np.linalg.norm(ring(t, q + 0.01) - ring(t, q)) / 0.01
            own = q + w * size * 0.5 / speed
            q += (w * size + (0.12 if r.random() < 0.72 else r.uniform(0.7, 2.2))) / speed
            p = ring(t, own) + r.normal(0, 0.13, 2)
            off = [abs((own - a + np.pi) % (2 * np.pi) - np.pi) * speed - wide for a, wide in avenues]
            if min(off) < w * 0.5 or (np.hypot(marks[:, 0] - p[0], marks[:, 1] - p[1]) < marks[:, 2] + 0.8).any():
                continue
            ahead = ring(t, own + 0.01) - ring(t, own)
            turn = math.atan2(-ahead[1], ahead[0]) + r.normal(0, 0.05) + (np.pi if r.random() < 0.5 else 0)
            homes.append((p[0], ground(*p), p[1], turn, size, kind, t, own))
        # Rows stand back to back in pairs, with a street before each pair.
        t += (3.0 if round((t - 0.265) * 1000) % 2 else 2.55) / 84 + 0.010
    return homes


def bridge(scene):
    """Three arches over the river."""
    a, b = BRIDGE
    a, b = a - (b - a) * 0.10, b + (b - a) * 0.10
    long = np.linalg.norm(b - a)
    way = (b - a) / long
    ya, yb = ground(*a) + 0.25, ground(*b) + 0.25
    n = 72
    u = np.linspace(0, 1, n + 1)
    top = ya + (yb - ya) * u + 2.6 * np.sin(np.pi * u) ** 1.2 + 0.4
    low = np.full(n + 1, -6.0)
    for k in range(3):
        c, w = 0.5 + (k - 1) * 0.235, 0.098
        inside = np.abs(u - c) < w
        low[inside] = np.maximum(low[inside], LEVEL - 0.6 + (top[inside] - LEVEL - 0.2) * np.sqrt(1 - ((u[inside] - c) / w) ** 2) ** 0.8)
    low = np.minimum(low, top - 0.7)
    half = 1.75
    p3 = lambda k, y, side: (*(a + way * long * u[k] + side * np.array([-way[1], way[0]])).tolist(), y)
    v = lambda k, y, side: (lambda q: (q[0], q[2], q[1]))(p3(k, y, side))
    polys = []
    for k in range(n):
        polys += [[v(k, low[k], half), v(k, top[k] + 0.6, half), v(k + 1, top[k + 1] + 0.6, half), v(k + 1, low[k + 1], half)], [v(k + 1, low[k + 1], -half), v(k + 1, top[k + 1] + 0.6, -half), v(k, top[k] + 0.6, -half), v(k, low[k], -half)],
                  [v(k, top[k], -half), v(k + 1, top[k + 1], -half), v(k + 1, top[k + 1], half), v(k, top[k], half)], [v(k, low[k], half), v(k + 1, low[k + 1], half), v(k + 1, low[k + 1], -half), v(k, low[k], -half)]]
    m = s.paint(soup(polys), s.PALE)
    back = m.copy()
    back.f, back.n = back.f[:, ::-1], -back.n
    out = [m, back]
    for c in (0.5 - 0.1175, 0.5 + 0.1175, 0.5 - 0.3525, 0.5 + 0.3525):
        k = int(round(c * n))
        for side in (-1, 1):
            q = v(k, 0, side * (half + 0.1))
            out += s.turned(s.drum(0.85, -6, top[k] + 0.6, 8, s.PALE), 0, q[0], 0, q[2]) + s.turned(s.drum(0.4, top[k] + 0.5, top[k] + 2.1, 6, s.PALE, taper=0.7), 0, q[0], 0, q[2])
    scene.add("Always", "Castle", "Town", *out)
    return a, way, long, u, top


# ------------------------------------------------------------------------------------------------------------- country

def country(scene):
    """Farms, mills, woods, hedges, sheep, boats and birds."""
    r = rng(700)
    farms = []
    for x, z in ((-104, 84), (-168, 108), (-235, 60), (-60, 236), (-150, 262), (118, 208), (190, 196), (96, 268), (258, 120), (236, 10), (-250, -70), (-60, 318), (160, 300), (300, 210), (-270, 200)):
        near = min(land.near(np.array([float(x)]), np.array([float(z)]), line)[0][0] for line, _ in ROADS)
        if land.bank(np.array([float(x)]), np.array([float(z)]))[0] < 8 or near < 5:
            x += 9
        farms.append((x, z))
        turn = r.uniform(0, np.pi)
        for k in range(r.integers(3, 6)):
            q = turn + k * 1.35 + r.normal(0, 0.15)
            px, pz = x + 4.6 * math.cos(q), z + 4.6 * math.sin(q)
            scene.put("Always", f"House{(1, 4, 2, 1, 4)[k]}", (px, ground(px, pz), pz), -q + np.pi / 2, r.uniform(0.95, 1.2), (r.random(), 0, 1.0 if r.random() < 0.7 else 0, r.random()))
    for i, (x, z, turn) in enumerate(((-122, 206, 0.5), (150, 236, -0.35), (-205, 128, 0.7))):
        y = ground(x, z)
        scene.put("Always", "Mill", (x, y, z), turn, 1.5, (r.random(), 0, 0.8, r.random()))
        q = np.array([math.sin(turn), math.cos(turn)]) * 1.25 * 1.5
        scene.put("Always", "Sails", (x + q[0], y + 3.6 * 1.5, z + q[1]), turn, 1.5, (0.3 + 0.2 * i, 0, 0.8, r.random()))

    n = 60000
    x, z = r.uniform(-470, 470, n) + MIDDLE[0], r.uniform(-470, 465, n) + MIDDLE[1]
    edge, t, y = land.bank(x, z), rise(x, z), grounds(x, z)
    _, border, _, sure = land.farmland(x, z, edge, t)
    road = np.min([land.near(x, z, line)[0] - width for line, width in ROADS], 0)
    wood = land.noise(x, z, 60, 34, 3) + 0.25 * land.noise(x, z, 150, 61, 2)
    farm = np.min([np.hypot(x - a, z - b) for a, b in farms], 0)
    free = (edge > 2.2) & (road > 1.4) & (t > 1.10) & (farm > 7.5) & (y < 90)
    chance = r.random(n)
    slope = step(1.55, 1.2, t)
    dense = free & (chance < np.where(sure > 0.4, 0.75 * (border < 0.7), np.clip((wood - 0.16) * 2.6, 0.022, 0.85)) + 0.11 * slope + 0.10 * step(7, 2.5, edge))
    kinds = r.random(n)
    for i in np.flatnonzero(dense)[:11500]:
        far = math.hypot(x[i] - MIDDLE[0], z[i] - MIDDLE[1])
        if sure[i] > 0.4 or edge[i] < 5:
            kind = "Bush" if kinds[i] < 0.55 else "Poplar" if kinds[i] < 0.64 else "Oak" if kinds[i] < 0.82 else "Elm"
        else:
            kind = "Fir" if (y[i] > 26 or kinds[i] < 0.12) and t[i] > 1.6 else "Oak" if kinds[i] < 0.5 else "Elm" if kinds[i] < 0.82 else "Bush" if kinds[i] < 0.93 else "Poplar"
        size = r.uniform(1.35, 2.35) * (0.72 if kind == "Bush" else 1.2 if kind == "Fir" else 1)
        burnt = r.random() < 0.55 and kind in ("Oak", "Elm") and far < 330
        scene.put("Peace" if burnt else "Always", kind, (x[i], y[i] - 0.1, z[i]), r.uniform(0, 6.28), size, (r.random(), r.random(), 0.0, r.random()))
        if burnt:
            scene.put("Siege", "Snag", (x[i], y[i] - 0.1, z[i]), r.uniform(0, 6.28), size * 1.05, (r.random(), 0, 0, r.random()))
    # Rows of poplars along the ways.
    for (line, width), (low, high) in zip(ROADS[1:], ((0.20, 0.62), (0.18, 0.9), (0.2, 0.85), (0.2, 0.9))):
        for k in range(int(low * len(line)), int(high * len(line)), 2):
            d = line[k + 1] - line[k - 1]
            d /= np.linalg.norm(d)
            for side in (-1, 1):
                p = line[k] + np.array([-d[1], d[0]]) * side * (width + 1.5)
                if land.bank(p[:1], p[1:])[0] > 3 and r.random() < 0.6:
                    scene.put("Peace" if k % 3 else "Always", "Poplar", (p[0], ground(*p) - 0.1, p[1]), r.uniform(0, 6), r.uniform(1.1, 1.6), (r.random(), r.random(), 0, r.random()))
    # Gardens within the walls.
    for _ in range(420):
        q, w = r.uniform(0, 2 * np.pi), r.uniform(0.17, 0.97)
        p = ring(w, q)
        scene.put("Always", ("Oak", "Poplar", "Elm", "Bush")[r.integers(0, 4)], (p[0], ground(*p) - 0.1, p[1]), r.uniform(0, 6), r.uniform(0.8, 1.35), (r.random(), r.random(), 0.0, r.random()))
    i = np.flatnonzero((land.steepness(x, z) > 0.5) & (t > 1.03) & (t < 1.5) & (edge > 2))[:420]
    for k in i:
        scene.put("Always", f"Rock{r.integers(1, 4)}", (x[k], y[k] - 0.2, z[k]), r.uniform(0, 6), r.uniform(0.7, 2.6), (0.3, 0, 0, r.random()))
    for cx, cz, many in ((34, 232, 16), (70, 214, 14), (-22, 258, 18), (-20, 200, 12), (-100, 215, 12), (52, 262, 16)):
        for _ in range(many):
            p = np.array([cx, cz]) + r.normal(0, 6.5, 2)
            if min(land.near(p[:1], p[1:], line)[0][0] for line, _ in ROADS) > 2.5:
                scene.put("Peace", "Sheep", (p[0], ground(*p), p[1]), r.uniform(0, 6.28), r.uniform(1.5, 1.9), (r.random(), 0, 0, r.random()))
    for k, (at, turn, back) in enumerate(((0.62, 0, 1.5), (0.70, 0, -3.0), (0.77, 1, 4.0), (0.47, 0, 0.5), (0.86, 1, -2.0))):
        i = int(at * len(RIVER))
        d = RIVER[i + 1, :2] - RIVER[i - 1, :2]
        d /= np.linalg.norm(d)
        p = RIVER[i, :2] + np.array([-d[1], d[0]]) * back * 1.5
        d = -d if turn else d
        scene.put("Peace", "Boat", (p[0], LEVEL + 0.05, p[1]), math.atan2(-d[1], d[0]), 1.25, (0.5, 0, 0, k * 0.21))
    for k in range(60):
        # Birds circle around a middle: the size is how far out, the numbers how high they go and how fast.
        c = ((-30, 40, 70), (60, 62, 20), (-90, 34, 150))[k % 3]
        scene.put("Peace", "Bird", (c[0] + r.normal(0, 4), c[1] + r.normal(0, 4), c[2] + r.normal(0, 4)), r.uniform(0, 6.28), r.uniform(9, 26), (r.random(), r.random(), 0.0, r.random()))


# -------------------------------------------------------------------------------------------------------------- the war

def war(scene, homes, over):
    """Fires, smoke, and the army of the Overlords. Returns how light the fires make the ground, and how burnt it is."""
    r = rng(900)
    flames = []         # x, y, z, size

    def blaze(x, y, z, size, thick=1):
        for _ in range(thick):
            flames.append((x + r.normal(0, size * 0.16), y, z + r.normal(0, size * 0.16), size * r.uniform(0.75, 1.15)))

    # Whole streets burn, most of them behind the breach and at the front.
    p = np.array([(h[0], h[2]) for h in homes])
    breach = ring(0.86, GATE + 2 * np.pi / 32 * 28.5)
    hearts = np.array([breach, ring(0.75, GATE + 0.3), ring(0.62, GATE - 0.75), ring(0.5, GATE + 1.0), ring(0.85, GATE + 1.15), ring(0.36, GATE - 0.1), ring(0.88, GATE - 0.35)])
    reach = np.array([17, 11, 11, 9, 11, 8, 8])
    heat = np.max(np.exp(-(np.hypot(p[:, None, 0] - hearts[None, :, 0], p[:, None, 1] - hearts[None, :, 1]) / reach) ** 2), 1)
    burnt = np.clip(heat * 1.5 + r.normal(0, 0.16, len(p)), 0, 1)
    for h, b, hot in zip(homes, burnt, heat):
        x, y, z, turn, size, kind, t, q = h
        light = 1.0 if r.random() < 0.55 else 0.0
        scene.put("Always", f"House{kind + 1}", (x, y, z), turn, size, (r.random(), b, light, r.random()))
        if r.random() < 0.07 + 0.42 * hot:
            blaze(x, y + HOUSES[kind][2] * size * 0.75, z, r.uniform(3.4, 6.0) * (0.7 + 0.6 * hot), 2)
    y = land.CROWN + 1
    for x, z, high, size in ((-9.5, -1, 6, 6), (9.5, 1, 6, 7), (-2, 4, 9, 6), (-7.5, 1.5, 24, 4.5), (10.5, 3.6, 15, 4), (2.5, -8, 23, 4)):
        blaze(KEEP[0] + x, y + high, KEEP[1] + z, size, 3)
    for k in (1, 3, 6, 25, 27, 30, 31, 22, 10):
        c = ring(1.0, GATE + 2 * np.pi / 32 * (k + 0.5))
        blaze(c[0], ground(*c) + 9.5, c[1], r.uniform(3.5, 5), 2)
    for _ in range(46):                         # what burns outside the walls
        q, w = GATE + r.normal(0, 1.0), r.uniform(1.12, 2.1)
        c = ring(w, q)
        if land.bank(c[:1], c[1:])[0] > 2:
            blaze(c[0], ground(*c) - 0.1, c[1], r.uniform(1.6, 3.4), 1)
    for x, z in ((-104, 84), (-168, 108), (118, 208), (190, 196), (96, 268), (-60, 236), (258, 120), (-235, 60)):
        for _ in range(4):
            a, b = x + r.normal(0, 3.4), z + r.normal(0, 3.4)
            blaze(a, ground(a, b) + 1.4, b, r.uniform(2.6, 4.6), 1)
    for _ in range(70):                         # stubble
        a, b = r.uniform(-230, 250), r.uniform(165, 330)
        if land.bank(np.array([a]), np.array([b]))[0] > 3:
            blaze(a, ground(a, b) - 0.1, b, r.uniform(0.9, 1.9), 1)
    for x, y, z, size in flames:
        scene.put("Siege", "Blaze", (x, y - size * 0.06, z), 0.0, size, (r.random(), 0.0, 0.0, r.random()))

    # x, z, size, height
    columns = [(*hearts[0], 18, 200), (*hearts[1], 10, 75), (*hearts[2], 17, 180), (*hearts[3], 9, 80), (*hearts[4], 16, 170), (KEEP[0] + 7, KEEP[1] - 15, 13, 170), (-168, 108, 11, 110), (258, 120, 13, 120), (-235, 60, 13, 130)]
    for i, (x, z, size, tall) in enumerate(columns):
        base = ground(x, z) + (9 if math.hypot(x - KEEP[0], z - KEEP[1]) < 20 else 2)
        scene.put("Siege", "Smoke", (x, base, z), tall / size / 20, size, (1.0, 0.9, min(1, size / 20), r.random()))
    lit = [h for h in homes if r.random() < 0.05]
    for h in lit[:70]:
        scene.put("Peace", "Smoke", (h[0], h[1] + HOUSES[h[5]][2] * h[4] + 1.0, h[2]), r.uniform(0.35, 0.6), r.uniform(0.9, 1.4), (0.0, 0.0, 0.42, r.random()))

    # The host. It stands thick before the walls, in blocks, and comes over the bridge in columns.
    n = 110000
    x, z = r.uniform(-300, 300, n), r.uniform(-120, 300, n)
    edge, t = land.bank(x, z), rise(x, z)
    q = np.arctan2(z - KEEP[1], x - KEEP[0])
    front = step(-0.45, 0.25, z / 90)
    blocks = land.noise(x, z, 17, 91, 2)
    thick = step(1.17, 1.24, t) * step(2.45, 1.75, t) * front * step(-0.30, 0.05, blocks)
    south = step(6, 12, edge) * step(135, 160, z) * step(300, 235, z) * step(-0.02, 0.22, land.noise(x, z, 34, 92, 2)) * step(235, 150, np.abs(x)) * 0.55
    road = np.min([land.near(x, z, line)[0] - width for line, width in ROADS[:2]], 0)
    steep = land.steepness(x, z)
    chance = np.maximum(thick * (edge > 1.4), south) * (steep < 0.85) * (road > 0.5)
    y = grounds(x, z)
    chosen = np.flatnonzero(r.random(n) < chance * 0.9)[:13000]
    eye = np.array([10.0, 330.0])
    for i in chosen:
        way = np.array([KEEP[0] - x[i], KEEP[1] - z[i]])
        turn = math.atan2(way[0], way[1]) + r.normal(0, 0.22)
        kind = r.choice(3, p=(0.5, 0.2, 0.3))
        near = math.hypot(x[i] - eye[0], z[i] - eye[1]) < 150
        scene.put("Siege", f"Minion{kind + 1}" if near else f"Far{kind + 1}", (x[i], y[i], z[i]), turn, r.uniform(1.45, 1.95), (r.random(), 0.0, 0.5, r.random()))
        if r.random() < 0.15:
            scene.put("Siege", "Torch", (x[i] + 0.2, y[i] + 1.9, z[i]), 0.0, r.uniform(0.9, 1.4), (r.random(), 1.0, 0, r.random()))
        if r.random() < 0.012:
            scene.put("Siege", "Standard", (x[i], y[i], z[i]), r.normal(0, 0.4), r.uniform(1.3, 1.9), (1.0, 0.5, 0, r.random()))

    # Marching: everybody walks on by one gap and starts again, which nobody can tell from walking on for good.
    gap = 1.5
    start, way, long, u, top = over
    path = [(ROADS[1][0], lambda p, k: ground(*p)), (np.array([start + way * long * f for f in np.linspace(0.02, 0.98, 60)]), None), (ROADS[0][0], lambda p, k: ground(*p))]
    for index, (line, high) in enumerate(path):
        d = np.linalg.norm(np.diff(line, axis=0), axis=1)
        far = np.r_[0, np.cumsum(d)]
        for m in np.arange(0, min(far[-1], 190), gap):
            p = np.array([np.interp(m, far, line[:, k]) for k in (0, 1)])
            e = np.array([np.interp(m + 0.5, far, line[:, k]) for k in (0, 1)]) - np.array([np.interp(m - 0.5, far, line[:, k]) for k in (0, 1)])
            e /= max(np.linalg.norm(e), 1e-6)
            e = -e                               # all ways are drawn from the gate or along the bridge toward the south
            deck = np.interp((p - start) @ way / long, u, top) if index == 1 else None
            for lane in (-0.75, 0, 0.75):
                a = p + np.array([-e[1], e[0]]) * lane
                h = deck if deck is not None else ground(*a)
                kind = r.integers(0, 3)
                scene.put("Siege", f"Minion{kind + 1}", (a[0], h, a[1]), math.atan2(e[0], e[1]), 1.55, (r.random(), 1.0, 0.5, r.random()))
                if r.random() < 0.10:
                    scene.put("Siege", "Torch", (a[0], h + 1.8, a[1]), 0.0, 1.1, (r.random(), 1.0, 0, r.random()))

    # Towers at the walls, engines behind them, tents behind those.
    for k, w in ((2, 1.13), (4, 1.15), (6, 1.17), (30, 1.12), (26, 1.13), (24, 1.16), (8, 1.18), (22, 1.2)):
        q = GATE + 2 * np.pi / 32 * k + r.normal(0, 0.03)
        c = ring(w, q)
        d = ring(1.0, q) - c
        scene.put("Siege", "Tower", (c[0], ground(*c) - 0.2, c[1]), math.atan2(d[0], d[1]), r.uniform(0.95, 1.1), (r.random(), 0, 0, r.random()))
    for k in range(11):
        q = GATE + (k - 5) * 0.25 + r.normal(0, 0.04)
        c = ring(r.uniform(1.52, 1.68), q)
        if land.bank(c[:1], c[1:])[0] < 3:
            c = ring(1.36, q)
        goal = ring(r.uniform(0.35, 0.9), q + r.normal(0, 0.2))
        d = goal - c
        y0, y1 = ground(*c), ground(*goal)
        scene.put("Siege", "Engine", (c[0], y0, c[1]), math.atan2(d[0], d[1]), 1.0, (r.random(), 0, 0, r.random()))
        phase = r.random()
        for lag in range(16):
            # A burning stone and its tail: the size is how far it flies, the numbers how much higher it lands, how far behind it is, and when it starts.
            scene.put("Siege", "Shot", (c[0], y0 + 4.5, c[1]), math.atan2(d[0], d[1]), np.linalg.norm(d), ((y1 - y0) / 60, lag / 16, 0, phase))
    for _ in range(64):
        a = np.array([r.uniform(-210, 215), r.uniform(150, 300)])
        if land.bank(a[:1], a[1:])[0] > 6 and min(land.near(a[:1], a[1:], line)[0][0] for line, _ in ROADS) > 4:
            scene.put("Siege", "Tent", (a[0], ground(*a), a[1]), r.uniform(0, 6), r.uniform(1.0, 1.7), (r.random(), 0, 0, r.random()))
    # x, z, size, which one
    for x, z, size, kind in ((-128, 58, 27, 1), (146, 34, 30, 2), (-62, 112, 17, 1), (92, 88, 19, 2), (-215, 10, 34, 2), (-20, -118, 30, 1)):
        way = KEEP - np.array([x, z])
        scene.put("Siege", f"Giant{kind}", (x, ground(x, z) - 0.4, z), math.atan2(way[0], way[1]) + (0.35 if x < 0 else -0.35), size, (0.0, 0, 0, r.random()))
    return np.array(flames), columns


def war_map(flames, x, z, size):
    """R how scorched the ground is, G how much light of fires falls on it, B how much of that is out in the open."""
    light = np.zeros(x.shape)
    for fx, _, fz, big in flames:
        reach = big * 3.4
        k = np.ceil(reach * 3 / size).astype(int)
        i, j = int((fz - z[0, 0]) / size), int((fx - x[0, 0]) / size)
        a, b, c, d = max(0, i - k), max(0, j - k), min(len(x), i + k + 1), min(len(x), j + k + 1)
        if a < c and b < d:
            far = ((x[a:c, b:d] - fx) ** 2 + (z[a:c, b:d] - fz) ** 2) / reach ** 2
            light[a:c, b:d] += 0.42 * np.exp(-far * 2.2) + 0.15 * np.exp(-far * 0.6)
    t, edge = rise(x, z), land.bank(x, z)
    scorch = 0.55 + 0.35 * land.noise(x, z, 26, 95, 3) + 0.35 * step(2.4, 1.4, t) + 0.5 * light
    r = np.hypot(x - MIDDLE[0], z - MIDDLE[1])
    scorch = np.clip(scorch, 0, 1) * step(470, 340, r)
    trod = step(1.15, 1.25, t) * step(2.5, 1.9, t) * step(-60, 10, z) * step(1, 4, edge)
    return np.stack([scorch, 1 - np.exp(-light * 1.15), trod], -1)


def picture(name, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name))


def points(n):
    a = (np.arange(n) + 0.5) / n * SPAN - SPAN / 2
    return (*np.meshgrid(a + MIDDLE[0], a + MIDDLE[1]), SPAN / n)


def things(scene):
    """The kit of everything that stands there more than once."""
    kit = scene.kit
    for name, m in s.trees().items():
        kit[name] = ("Growth", m)
    for name, m in s.rocks().items():
        kit[name] = ("Growth", m)
    kit["Sheep"] = ("Growth", s.sheep())
    kit["Boat"] = ("Vessel", s.boat())
    kit["Mill"], kit["Sails"] = ("Town", s.mill()), ("Sails", s.sails())
    kit["Bird"] = ("Bird", s.bird())
    kit["Flag"], kit["Banner"] = ("Flag", s.cloth(2.4, 1.0)), ("Flag", s.cloth(2.6, 6.2, 8, 4, False))
    kit["Standard"] = ("Flag", s.cloth(1.0, 1.5, 6, 4).move(0, 2.7, 0))
    for k in range(3):
        kit[f"Minion{k + 1}"] = ("Host", s.soldier(k))
        kit[f"Far{k + 1}"] = ("Host", s.speck(k))
    kit["Giant1"], kit["Giant2"] = ("Giant", s.giant(0)), ("Giant", s.giant(1))
    kit["Tower"], kit["Engine"], kit["Tent"] = ("Town", s.siege_tower()), ("Town", s.thrower()), ("Town", s.tent())
    kit["Blaze"], kit["Torch"], kit["Shot"] = ("Blaze", s.card(5)), ("Torch", s.card()), ("Shot", s.card())
    kit["Smoke"] = ("Smoke", s.card(24))


def main():
    os.makedirs(OUT, exist_ok=True)
    scene = Scene()
    things(scene)
    terrain(scene)
    water(scene)
    walls(scene)
    castle(scene)
    homes = town(scene)
    over = bridge(scene)
    country(scene)
    flames, _ = war(scene, homes, over)
    dome = s.blob(1, 1, 1, 1, 20, 40, 0).scale(2850)
    scene.add("Always", "Heaven", "Heaven", dome)
    size = scene.write(os.path.join(OUT, "Highcrown.glb"))
    if "model" not in sys.argv:
        picture("Land.png", land.paint(*points(2048)))
        picture("War.png", war_map(flames, *points(1024)))
    count = sum(len(rows) for rows in scene.sets.values())
    tris = {state: sum(m.tris for (at, _), parts in scene.pieces.items() if at == state for _, m in parts) + sum(len(rows) * scene.kit[thing][1].tris for (at, thing), rows in scene.sets.items() if at == state) for state in STATES[:3]}
    print(f"{len(homes)} houses, {count} things, {size / 1e6:.1f} MB, triangles {tris}")
    for (state, thing), rows in sorted(scene.sets.items()):
        print(" ", state, thing, len(rows))


if __name__ == "__main__":
    if "imports" in sys.argv:
        setup.imports()
    else:
        setup.materials()
        main()
