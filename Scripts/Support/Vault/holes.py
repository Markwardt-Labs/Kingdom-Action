"""Looks for holes in the art: from eye height along every way and every jump of check.py, in both states, a few
thousand rays each. A ray that meets nothing is a hole; one that passes the back of a face first sees through it.

blender -b -P Scripts/Support/Vault/holes.py -- [Before|After] [rays]
Only the open portal, and the sky seen from outside, may let a ray go. Props are not there, so the great doors are open
and the places of the slabs are empty."""
import json
import math
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import check
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from vault_core import VAULT
from vault_layout import RELIC, compass

SKIP = {"Mist", "SkyGlow", "VistaBlaze", "VistaSmoke", "VistaMist", "Grass", "Leaves", "Banner"}
BOTH = {"Water", "DeepWater"}
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RAYS = int(args[1]) if len(args) > 1 else 1500


# The openings of the vaults after the wreck: center and radius. Rays may leave there.
OPEN = {"Before": [], "After": [((2.6, 7.0, -47.0), 2.6), ((-2.8, 7.0, -62.0), 2.6), ((1.8, 7.0, -72.0), 2.6)]}
for angle, r, y in ((38, 14.6, -15.2), (212, 12.0, -13.6), (300, 15.8, -16.4)):
    x, z = compass(angle, r)
    OPEN["After"].append(((x, y, z), 4.0))


def art(path, state):
    with open(path, "rb") as file:
        data = file.read()
    size = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20 + size])
    blob = data[20 + size + 8:]

    def get(i, kind, width):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        return np.frombuffer(blob, kind, a["count"] * width, view["byteOffset"]).reshape(-1, width)

    for top in doc["scenes"][0]["nodes"]:
        if doc["nodes"][top]["name"] not in ("Always", state):
            continue
        for child in doc["nodes"][top].get("children", []):
            node = doc["nodes"][child]
            if "mesh" not in node or node["name"].endswith("-colonly"):
                continue
            for p in doc["meshes"][node["mesh"]]["primitives"]:
                name = doc["materials"][p["material"]]["name"]
                if name not in SKIP:
                    kind = {5125: "<u4", 5123: "<u2"}[doc["accessors"][p["indices"]]["componentType"]]
                    yield name, get(p["attributes"]["POSITION"], "<f4", 3), get(p["indices"], kind, 1).reshape(-1, 3).astype(np.int64)


def scene(state):
    vs, fs, names, o = [], [], [], 0
    for file in check.FILES + ["Vista"]:
        for name, v, f in art(os.path.join(VAULT, file + ".glb"), state):
            vs.append(v)
            fs.append(f + o)
            names += [file + " " + name] * len(f)
            o += len(v)
    v, f = np.concatenate(vs), np.concatenate(fs)
    return BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True), names


def hull(state):
    """The closed collision tells where a lost ray left the building."""
    vs, fs, names, o = [], [], [], 0
    for file in check.FILES:
        for st, node, kind, data in check.read_glb(os.path.join(VAULT, file + ".glb")):
            if kind == "mesh" and node.endswith("-colonly") and st in ("Always", state):
                vs.append(data[0])
                fs.append(data[1] + o)
                names += [file + " " + node[:-8]] * len(data[1])
                o += len(data[0])
    return BVHTree.FromPolygons(np.concatenate(vs).tolist(), np.concatenate(fs).tolist(), all_triangles=True), names


def ways():
    """The places a player stands on, taken from the checker itself."""
    out = {"Before": [], "After": []}
    now = [None]

    def load(state):
        now[0] = state
        return ([],)

    def walk(_, name, points, **__):
        for a, b in zip(points[:-1], points[1:]):
            a, b = np.array(a, float), np.array(b, float)
            n = max(1, int(np.linalg.norm(b - a) / 2.5))
            out[now[0]] += [(name, a + (b - a) * k / n) for k in range(n + 1)]

    def jumps(_, name, platforms, slabs=()):
        for p, q in zip(platforms[:-1], platforms[1:]):
            a, b = np.array(p[1:4], float), np.array(q[1:4], float)
            out[now[0]] += [(name, a), (name, (a + b) / 2 + [0, 1, 0])]

    check.load, check.walk, check.jumps = load, walk, jumps
    check.main()
    return out


def main():
    k = np.arange(RAYS) + 0.5
    y = 1 - 2 * k / RAYS
    a = math.pi * (1 + 5 ** 0.5) * k
    r = np.sqrt(1 - y * y)
    rays = [Vector(d) for d in np.stack([r * np.cos(a), y, r * np.sin(a)], 1)]
    places = ways()
    for state in [args[0]] if args else ["Before", "After"]:
        tree, names = scene(state)
        shell, parts = hull(state)
        holes, backs, inside = {}, {}, 0
        for name, p in places[state]:
            for lift in (0.5, 1.8, 3.4):
                eye = Vector(p + [0, lift, 0])
                lost, thin = [], []
                for d in rays:
                    o, seen = eye, None
                    while True:
                        at, n, i, dist = tree.ray_cast(o, d)
                        if at is None:
                            break
                        if n.dot(d) < 0 or names[i].split()[1] in BOTH:
                            break
                        if seen is None:
                            seen = (at, names[i])
                        o = at + d * 0.002
                    if at is None:
                        lost.append((d, seen))
                    elif seen and (at - seen[0]).length > 0.6:
                        thin.append((d, seen, at, names[i]))
                if len(thin) + sum(1 for d, s in lost if s) > RAYS * 0.25:
                    inside += 1                      # the eye is within a stone
                    continue
                for d, seen in lost:
                    if eye.z > -1.3 and d.y > -0.03:
                        continue
                    if eye.z <= -1.2 and d.z > 0:
                        q = eye + d * ((-0.6 - eye.z) / d.z)
                        if abs(q.x) < 3.2 and -0.1 < q.y < 8.2:
                            continue
                    at, _, i, _ = shell.ray_cast(eye, d)
                    if at and any((at - Vector(c)).length < size for c, size in OPEN[state]):
                        continue
                    key = parts[i] if at else "beyond everything"
                    holes.setdefault(key, []).append((eye, d, at or eye + d * 100))
                for d, seen, at, what in thin:
                    backs.setdefault((name, seen[1], what), []).append((eye, d, seen[0]))
        print(f"== {state}: {len(places[state]) * 3} eyes, {inside} within stone, {sum(map(len, holes.values()))} holes, {sum(map(len, backs.values()))} see through")
        for key, found in sorted(holes.items(), key=lambda e: -len(e[1])):
            cells = {}
            for eye, d, at in found:
                cells.setdefault(tuple(int(math.floor(c / 4)) * 4 for c in at), []).append((eye, d, at))
            print("HOLE", key, len(found))
            for cell, got in sorted(cells.items(), key=lambda e: -len(e[1]))[:14]:
                q = np.array([list(g[2]) for g in got])
                print("    ", len(got), "at", np.round(q.min(0), 1).tolist(), "..", np.round(q.max(0), 1).tolist(), "from", [round(c, 1) for c in got[0][0]])
        for key, found in sorted(backs.items(), key=lambda e: -len(e[1]))[:40]:
            q = np.array([list(f[2]) for f in found])
            print("BACK", len(found), *key, "at", np.round(q.min(0), 1).tolist(), "..", np.round(q.max(0), 1).tolist(), "from", [round(c, 1) for c in found[0][0]])


main()
