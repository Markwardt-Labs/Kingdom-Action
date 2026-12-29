"""Core of the Founder's Vault builder: meshes as numpy arrays, areas with states, collision, markers, .glb writer.

Everything is in Godot coordinates (meters, X right, Y up, -Z into the temple), which are the glTF coordinates too,
so nothing has to be converted on the way out. Blender is only used for ambient occlusion and for sculpting.

Vertex color channels (read by Shaders/Level.gdshader):
  R ambient occlusion (baked), G edge wear, B mask (gold, wetness or growth, by material), A random tone of the piece.
"""
import json
import math
import os
import struct

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
VAULT = os.path.join(ROOT, "Assets", "Vault")
PROPS = os.path.join(ROOT, "Assets", "Props")
SCRATCH = os.path.join(ROOT, ".tools", "vault")
CHUNK = 15.0
STATES = ("Always", "Before", "After")


def rng(seed):
    return np.random.default_rng(abs(int(seed)))


class Mesh:
    """Triangles with one normal, uv and color per vertex. Vertices are split where the surface has a hard edge."""

    __slots__ = ("v", "n", "uv", "c", "f")

    def __init__(self, v, f, n=None, uv=None, c=None):
        self.v = np.asarray(v, dtype=np.float32).reshape(-1, 3)
        self.f = np.asarray(f, dtype=np.int64).reshape(-1, 3)
        self.n = None if n is None else np.asarray(n, dtype=np.float32).reshape(-1, 3)
        self.uv = np.zeros((len(self.v), 2), np.float32) if uv is None else np.asarray(uv, dtype=np.float32).reshape(-1, 2)
        if c is None:
            c = np.zeros((len(self.v), 4), np.float32)
            c[:, 0] = 1.0
            c[:, 3] = 0.5
        self.c = np.asarray(c, dtype=np.float32).reshape(-1, 4)
        if self.n is None:
            self.n = smooth_normals(self.v, self.f)

    def copy(self):
        return Mesh(self.v.copy(), self.f.copy(), self.n.copy(), self.uv.copy(), self.c.copy())

    @property
    def tris(self):
        return len(self.f)

    def bounds(self):
        return self.v.min(0), self.v.max(0)

    def tone(self, value):
        self.c[:, 3] = value
        return self

    def mask(self, value):
        self.c[:, 2] = value
        return self

    def wear(self, value):
        self.c[:, 1] = value
        return self

    def move(self, x=0.0, y=0.0, z=0.0):
        self.v = self.v + np.array([x, y, z], np.float32)
        return self

    def scale(self, x, y=None, z=None):
        y = x if y is None else y
        z = x if z is None else z
        s = np.array([x, y, z], np.float32)
        self.v = self.v * s
        n = self.n / s
        self.n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        if x * y * z < 0:
            self.f = self.f[:, ::-1]
        return self

    def rotate(self, m):
        m = np.asarray(m, np.float32)
        self.v = self.v @ m.T
        self.n = self.n @ m.T
        return self

    def rot(self, yaw=0.0, pitch=0.0, roll=0.0):
        """Degrees, applied roll (Z), pitch (X), yaw (Y), as Godot does it."""
        return self.rotate(basis(yaw, pitch, roll))

    def uvs(self, scale=1.0, offset=(0.0, 0.0)):
        self.uv = self.uv * scale + np.asarray(offset, np.float32)
        return self


def basis(yaw=0.0, pitch=0.0, roll=0.0):
    a, b, c = math.radians(yaw), math.radians(pitch), math.radians(roll)
    ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return ry @ rx @ rz


def frame(forward, up=(0, 1, 0)):
    """Rotation matrix whose local +Z looks along forward."""
    z = np.asarray(forward, float)
    z = z / np.linalg.norm(z)
    x = np.cross(np.asarray(up, float), z)
    if np.linalg.norm(x) < 1e-6:
        x = np.cross(np.array([1.0, 0, 0]), z)
    x = x / np.linalg.norm(x)
    return np.stack([x, np.cross(z, x), z], axis=1)


def smooth_normals(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    fn = np.cross(b - a, c - a)
    n = np.zeros_like(v)
    for i in range(3):
        np.add.at(n, f[:, i], fn)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def weld_normals(v, f, angle=40.0, digits=4):
    """Splits a triangle soup so that edges sharper than the angle are hard. Returns v, f, n and the source index."""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    fn = np.cross(b - a, c - a)
    area = np.linalg.norm(fn, axis=1, keepdims=True)
    un = fn / np.maximum(area, 1e-12)
    corners = f.reshape(-1)
    cn = np.repeat(un, 3, axis=0)
    ca = np.repeat(fn, 3, axis=0)
    _, group = np.unique(np.round(v[corners], digits), axis=0, return_inverse=True)
    group = group.reshape(-1)
    order = np.argsort(group, kind="stable")
    starts = np.flatnonzero(np.r_[True, np.diff(group[order]) > 0])
    ends = np.r_[starts[1:], len(order)]
    limit = math.cos(math.radians(angle))
    out = np.empty_like(cn)
    sizes = ends - starts
    for size in np.unique(sizes):
        rows = starts[sizes == size][:, None] + np.arange(size)[None]
        idx = order[rows]
        for part in np.array_split(idx, max(1, len(idx) * size * size // 4_000_000 + 1)):
            nn = cn[part]
            aa = ca[part]
            near = (np.einsum("gik,gjk->gij", nn, nn) > limit).astype(np.float32)
            out[part] = np.einsum("gij,gjk->gik", near, aa)
    out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)
    key = np.concatenate([corners[:, None].astype(np.float64), np.round(out, 2)], axis=1)
    _, first, inverse = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return v[corners[first]], inverse.reshape(-1, 3), out[first], corners[first]


def harden(mesh, angle=40.0):
    v, f, n, src = weld_normals(mesh.v, mesh.f, angle)
    return Mesh(v, f, n, mesh.uv[src], mesh.c[src])


def merge(meshes):
    meshes = [m for m in meshes if m is not None and len(m.f)]
    if not meshes:
        return Mesh(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3)))
    base = np.cumsum([0] + [len(m.v) for m in meshes[:-1]])
    return Mesh(np.concatenate([m.v for m in meshes]), np.concatenate([m.f + o for m, o in zip(meshes, base)]),
                np.concatenate([m.n for m in meshes]), np.concatenate([m.uv for m in meshes]),
                np.concatenate([m.c for m in meshes]))


def soup(polys):
    """Mesh out of convex polygons (lists of points, counter clockwise seen from outside), flat shaded."""
    v, f = [], []
    for p in polys:
        o = len(v)
        v.extend(p)
        f.extend([o, o + i, o + i + 1] for i in range(1, len(p) - 1))
    return Mesh(np.array(v, np.float32), np.array(f, np.int64))


# ------------------------------------------------------------------------------------------------- collision solids

def signed_area(pts):
    p = np.asarray(pts, float)
    q = np.roll(p, -1, axis=0)
    return 0.5 * float(np.sum(p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]))


def prism(pts, top, bottom):
    """Closed convex column over the (x, z) polygon. top and bottom are heights, one for all or one per corner."""
    pts = [tuple(map(float, p)) for p in pts]
    n = len(pts)
    top = [float(top)] * n if np.isscalar(top) else [float(t) for t in top]
    bottom = [float(bottom)] * n if np.isscalar(bottom) else [float(t) for t in bottom]
    if signed_area(pts) > 0:  # seen from above (+Y) x to the right and z down: turn it so that the top looks up
        pts, top, bottom = pts[::-1], top[::-1], bottom[::-1]
    up = [(p[0], t, p[1]) for p, t in zip(pts, top)]
    down = [(p[0], b, p[1]) for p, b in zip(pts, bottom)]
    polys = [up, down[::-1]]
    for i in range(n):
        j = (i + 1) % n
        polys.append([down[i], down[j], up[j], up[i]])
    return soup(polys)


def box(x0, x1, y0, y1, z0, z1):
    x0, x1 = min(x0, x1), max(x0, x1)
    z0, z1 = min(z0, z1), max(z0, z1)
    return prism([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], max(y0, y1), min(y0, y1))


def ngon(x, z, r, n=8, turn=None):
    turn = math.pi / n if turn is None else turn
    return [(x + r * math.cos(turn + 2 * math.pi * i / n), z + r * math.sin(turn + 2 * math.pi * i / n)) for i in range(n)]


def quat(yaw=0.0, pitch=0.0, roll=0.0):
    m = basis(yaw, pitch, roll)
    t = m[0, 0] + m[1, 1] + m[2, 2]
    if t > 0:
        s = math.sqrt(t + 1) * 2
        return [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]
    i = int(np.argmax([m[0, 0], m[1, 1], m[2, 2]]))
    j, k = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(1 + m[i, i] - m[j, j] - m[k, k]) * 2
    q = [0.0] * 4
    q[i] = s / 4
    q[j] = (m[j, i] + m[i, j]) / s
    q[k] = (m[k, i] + m[i, k]) / s
    q[3] = (m[k, j] - m[j, k]) / s
    return q


# ------------------------------------------------------------------------------------------------- area and writer

class Area:
    """One .glb: visible pieces, collision and markers under Always, Before and After."""

    def __init__(self, name):
        self.name = name
        self.state = "Always"
        self.parts = []      # (state, material, Mesh, chunked)
        self.solids = {}     # (state, group) -> [Mesh]
        self.markers = []    # (state, name, position, (yaw, pitch, roll))
        self.kinds = {}      # name -> (material, Mesh)
        self.sown = []       # (name of the kind, rows: x, y, z, turn, size, rise along x, rise along z, light, chance, height)

    def at(self, state):
        return _State(self, state)

    def put(self, parts, *where):
        """Adds a list of (material, mesh); where moves them: a function, or x, y, z, yaw."""
        for material, m in parts:
            if m is None:
                continue
            if where:
                m = where[0](m) if callable(where[0]) else m.rot(where[3] if len(where) > 3 else 0.0).move(*where[:3])
            self.add(material, m)

    def add(self, material, *meshes, chunked=True):
        for m in meshes:
            if isinstance(m, (list, tuple)):
                self.add(material, *m, chunked=chunked)
            elif m is not None and len(m.f):
                self.parts.append((self.state, material, m, chunked))

    def sow(self, kind, material, mesh, rows):
        """Many small plants of one kind in one place. The model holds the kind once, and a point for every plant."""
        self.kinds[kind] = (material, mesh)
        if len(rows):
            self.sown.append((kind, np.asarray(rows, float)))

    def rename(self, names):
        """Other materials for the whole area: {"WallBlocks": "HallBlocks"}."""
        self.parts = [(state, names.get(material, material), m, chunked) for state, material, m, chunked in self.parts]

    def solid(self, group, *meshes):
        self.solids.setdefault((self.state, group), []).extend(meshes)

    def solid_box(self, group, x0, x1, y0, y1, z0, z1):
        self.solid(group, box(x0, x1, y0, y1, z0, z1))

    def marker(self, name, pos, yaw=0.0, pitch=0.0, roll=0.0):
        if any(m[1] == name for m in self.markers):
            raise ValueError("marker twice: " + name)
        self.markers.append((self.state, name, tuple(float(p) for p in pos), (yaw, pitch, roll)))

    def marks(self, prefix, points, start=1):
        for i, p in enumerate(points):
            self.marker(f"{prefix}_{i + start}", p[:3], *(p[3:]))

    def grey(self):
        """Visible pieces made from the collision, for the first playable version."""
        for (state, group), meshes in self.solids.items():
            for m in meshes:
                n = m.copy()
                a = np.abs(n.n)
                axis = np.argmax(a, axis=1)
                n.uv = np.where((axis == 0)[:, None], n.v[:, [2, 1]], np.where((axis == 1)[:, None], n.v[:, [0, 2]], n.v[:, [0, 1]])) * 0.25
                self.parts.append((state, "Grey", n, True))

    def triangles(self):
        t = {s: 0 for s in STATES}
        for state, _, m, _ in self.parts:
            t[state] += m.tris
        return t

    def write(self, path):
        out = Glb()
        tops = {}
        for state in STATES:
            tops[state] = out.node(state)
        cells = {}
        for state, material, m, chunked in self.parts:
            if chunked:
                c = (m.v.min(0) + m.v.max(0)) / 2
                key = tuple(int(math.floor(x / CHUNK)) for x in c)
            else:
                key = "Whole"
            cells.setdefault((state, key), {}).setdefault(material, []).append(m)
        for i, ((state, key), materials) in enumerate(sorted(cells.items(), key=str)):
            prims = [(name, merge(meshes)) for name, meshes in sorted(materials.items())]
            out.mesh_node(f"{state}_Mesh_{i:03d}", prims, parent=tops[state])
        for (state, group), meshes in sorted(self.solids.items()):
            out.mesh_node(f"{state}_{group}-colonly", [(None, merge(meshes))], parent=tops[state], plain=True)
        for name, (material, m) in sorted(self.kinds.items()):
            out.mesh_node(f"Kind_{name}", [(material, m)], parent=tops["Always"])
        for i, (name, rows) in enumerate(self.sown):
            attributes = {"POSITION": out._data(rows[:, :3].astype("<f4"), 34962, "VEC3", 5126, limits=True), "TEXCOORD_0": out._data(rows[:, 3:5].astype("<f4"), 34962, "VEC2", 5126),
                          "TEXCOORD_1": out._data(rows[:, 5:7].astype("<f4"), 34962, "VEC2", 5126),
                          "COLOR_0": out._data(np.round(np.clip(np.c_[rows[:, 7:10], np.ones(len(rows))], 0, 1) * 255).astype(np.uint8), 34962, "VEC4", 5121, normalized=True)}
            out.meshes.append({"name": f"Sown_{i:03d}_{name}", "primitives": [{"attributes": attributes, "mode": 0}]})
            out.node(f"Sown_{i:03d}_{name}", tops["Always"], mesh=len(out.meshes) - 1)
        for state, name, pos, angles in self.markers:
            out.node(name, parent=tops[state], pos=pos, rot=quat(*angles) if any(angles) else None)
        return out.write(path)


class _State:
    def __init__(self, area, state):
        self.area, self.next = area, state

    def __enter__(self):
        self.last, self.area.state = self.area.state, self.next
        return self.area

    def __exit__(self, *_):
        self.area.state = self.last


class Glb:
    """A small writer of binary glTF: nodes, meshes with several materials, no textures (Godot adds the materials)."""

    def __init__(self):
        self.blob = bytearray()
        self.views, self.accessors, self.meshes, self.nodes, self.materials, self.roots = [], [], [], [], [], []

    def _data(self, array, target, kind, component, normalized=False, limits=False):
        raw = array.tobytes()
        while len(self.blob) % 4:
            self.blob.append(0)
        self.views.append({"buffer": 0, "byteOffset": len(self.blob), "byteLength": len(raw), "target": target})
        self.blob += raw
        entry = {"bufferView": len(self.views) - 1, "componentType": component, "count": len(array), "type": kind}
        if normalized:
            entry["normalized"] = True
        if limits:
            entry["min"] = [float(x) for x in array.min(0)]
            entry["max"] = [float(x) for x in array.max(0)]
        self.accessors.append(entry)
        return len(self.accessors) - 1

    def material(self, name):
        for i, m in enumerate(self.materials):
            if m["name"] == name:
                return i
        self.materials.append({"name": name, "pbrMetallicRoughness": {"baseColorFactor": [0.6, 0.6, 0.65, 1], "metallicFactor": 0.0, "roughnessFactor": 0.9}})
        return len(self.materials) - 1

    def node(self, name, parent=None, pos=None, rot=None, mesh=None):
        entry = {"name": name}
        if pos is not None:
            entry["translation"] = [round(float(p), 5) for p in pos]
        if rot is not None:
            entry["rotation"] = [float(q) for q in rot]
        if mesh is not None:
            entry["mesh"] = mesh
        self.nodes.append(entry)
        index = len(self.nodes) - 1
        if parent is None:
            self.roots.append(index)
        else:
            self.nodes[parent].setdefault("children", []).append(index)
        return index

    def mesh_node(self, name, prims, parent=None, pos=None, rot=None, plain=False):
        out = []
        for material, m in prims:
            if not len(m.f):
                continue
            attributes = {"POSITION": self._data(m.v.astype("<f4"), 34962, "VEC3", 5126, limits=True)}
            if not plain:
                attributes["NORMAL"] = self._data(m.n.astype("<f4"), 34962, "VEC3", 5126)
                attributes["TEXCOORD_0"] = self._data(m.uv.astype("<f4"), 34962, "VEC2", 5126)
                attributes["COLOR_0"] = self._data(np.round(np.clip(m.c, 0, 1) * 255).astype(np.uint8), 34962, "VEC4", 5121, normalized=True)
            small = len(m.v) < 65535
            entry = {"attributes": attributes,
                     "indices": self._data(m.f.reshape(-1).astype("<u2" if small else "<u4"), 34963, "SCALAR", 5123 if small else 5125)}
            if material:
                entry["material"] = self.material(material)
            out.append(entry)
        self.meshes.append({"name": name.replace("-colonly", ""), "primitives": out})
        return self.node(name, parent, pos, rot, len(self.meshes) - 1)

    def write(self, path):
        while len(self.blob) % 4:
            self.blob.append(0)
        doc = {"asset": {"version": "2.0", "generator": "Vault builder"}, "scene": 0, "scenes": [{"nodes": self.roots}],
               "nodes": self.nodes, "meshes": self.meshes, "accessors": self.accessors, "bufferViews": self.views,
               "buffers": [{"byteLength": len(self.blob)}]}
        if self.materials:
            doc["materials"] = self.materials
        text = json.dumps(doc, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        os.makedirs(os.path.join(SCRATCH, "out"), exist_ok=True)
        temp = os.path.join(SCRATCH, "out", os.path.basename(path))
        with open(temp, "wb") as file:
            file.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(text) + 8 + len(self.blob)))
            file.write(struct.pack("<II", len(text), 0x4E4F534A))
            file.write(text)
            file.write(struct.pack("<II", len(self.blob), 0x004E4942))
            file.write(self.blob)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        os.replace(temp, path)  # same disk, so readers never see half a file
        return os.path.getsize(path)


def read_glb(path):
    """Reads back what Glb wrote (and what the checker needs): [(state, node name, kind, Mesh or position)]."""
    with open(path, "rb") as file:
        data = file.read()
    size = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20 + size])
    blob = data[20 + size + 8:]
    kinds = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}
    width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

    def get(i):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        return np.frombuffer(blob, kinds[a["componentType"]], a["count"] * width[a["type"]], view["byteOffset"]).reshape(a["count"], -1)

    out = []
    for top in doc["scenes"][0]["nodes"]:
        state = doc["nodes"][top]["name"]
        for child in doc["nodes"][top].get("children", []):
            node = doc["nodes"][child]
            if node["name"].startswith(("Kind_", "Sown_")):
                continue
            if "mesh" in node:
                vs, fs, o = [], [], 0
                for p in doc["meshes"][node["mesh"]]["primitives"]:
                    v = get(p["attributes"]["POSITION"])
                    vs.append(v)
                    fs.append(get(p["indices"]).reshape(-1, 3).astype(np.int64) + o)
                    o += len(v)
                out.append((state, node["name"], "mesh", (np.concatenate(vs), np.concatenate(fs))))
            else:
                out.append((state, node["name"], "marker", (node.get("translation", [0, 0, 0]), node.get("rotation", [0, 0, 0, 1]))))
    return out
