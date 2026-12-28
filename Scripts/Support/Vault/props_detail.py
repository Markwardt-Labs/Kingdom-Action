"""The finished single models of the vault. Runs inside of Blender: blender -b -P props.py -- [names ...]

Node names, origins and collision are the same as in the grey versions of props.py; nothing here may change them."""
import bpy
import props
import vault_bake
from vault_rooms import *
from vault_sculpt import ball, limb, remesh

# Materials whose weathering sticks to the thing instead of the place, because these things move.
OWN = ("WallBlocks", "Stone", "Trim", "Wood", "Iron", "Gold", "Bronze", "Bones", "Bone", "Rubble", "TempleFloor", "Steel", "Bark")


def own(parts):
    return [(m + "Prop" if m in OWN else m, g) for m, g in parts]


def heights(name):
    """Height channel of a texture as rows from the top."""
    image = bpy.data.images.load(os.path.join(VAULT, "Textures", name + "_m.png"), check_existing=True)
    image.colorspace_settings.name = "Non-Color"
    a = np.array(image.pixels[:], np.float32).reshape(image.size[1], image.size[0], -1)[::-1, :, 1]
    bpy.data.images.remove(image)
    return a


def sample(a, u, v):
    y = np.clip(v * a.shape[0], 1, a.shape[0] - 2).astype(int)
    x = np.clip(u * a.shape[1], 1, a.shape[1] - 2).astype(int)
    return (a[y, x] * 2 + a[y - 1, x] + a[y + 1, x] + a[y, x - 1] + a[y, x + 1]) / 6


def rivet(x, y, z, r=0.05, side=1):
    m = lathe([(r * math.cos(t), r * 0.7 * math.sin(t)) for t in np.linspace(math.pi / 2, 0, 4)], 8, repeat=0.5, vscale=0.5)
    m.c[:, 1] = 1.0
    return m.rot(0, 90 * side).move(x, y, z)


def both(parts):
    """The same on the back: turned around the vertical axis through the middle of the thickness."""
    return parts + [(m, g.copy().rot(180)) for m, g in parts]


# ------------------------------------------------------------------------------------------------- doors and beams

PANELS = [(0.105, 0.055, 0.465, 0.290), (0.545, 0.055, 0.895, 0.290), (0.105, 0.345, 0.465, 0.590), (0.545, 0.345, 0.895, 0.590), (0.105, 0.655, 0.465, 0.890), (0.545, 0.655, 0.895, 0.890)]


def door_great():
    a = heights("Bronze")
    a = blur_(a, 3)
    r = rng(1)
    parts = [("Bronze", box(0.02, 2.98, 0.02, 7.98, -0.07, 0.07))]
    parts[0][1].uv = np.stack([0.02 + parts[0][1].v[:, 0] * 0.02, 0.5 + parts[0][1].v[:, 1] * 0.01], 1).astype(np.float32)
    front = []
    ys = np.linspace(0.42, 7.72, 6)
    order = [(1, 0), (3, 2), (0, 4), (5, 3), (4, 1)]
    for row in range(5):
        for col in range(2):
            x0, x1 = (0.26, 1.42) if col == 0 else (1.58, 2.74)
            y0, y1 = ys[row] + 0.07, ys[row + 1] - 0.07
            u0, v0, u1, v1 = PANELS[order[row][col]]
            n = 26
            s, t = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1))
            u, v = u0 + (u1 - u0) * s, v1 + (v0 - v1) * t
            rim = np.clip(np.minimum(np.minimum(s, 1 - s), np.minimum(t, 1 - t)) * 14, 0, 1)
            z = 0.085 + np.clip(sample(a, u, v) - 0.12, 0, 1) * 0.17 * rim
            p = np.stack([x0 + (x1 - x0) * s, y0 + (y1 - y0) * t, z], -1).reshape(-1, 3)
            i = (np.arange(n)[:, None] * (n + 1) + np.arange(n)[None]).reshape(-1)
            f = np.concatenate([np.stack([i, i + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + n + 1], 1)])
            m = Mesh(p, f, uv=np.stack([u, v], -1).reshape(-1, 2))
            m.n = _half(m.n)
            m.c[:, 1] = np.clip((z.reshape(-1) - 0.14) * 9, 0, 1)
            m.c[:, 3] = r.uniform(0.3, 0.7)
            front.append(("Bronze", m))
    # the frame: stiles and rails with a raised rib and rivets
    bars = [corners_of(0.0, 0.26, 0.0, 8.0, 0.08, 0.215), corners_of(2.74, 3.0, 0.0, 8.0, 0.08, 0.215), corners_of(1.42, 1.58, 0.42, 7.72, 0.08, 0.20)]
    bars += [corners_of(0.26, 2.74, 0.0, 0.42, 0.08, 0.21), corners_of(0.26, 2.74, 7.72, 8.0, 0.08, 0.21)]
    bars += [corners_of(0.26, 2.74, y - 0.07, y + 0.07, 0.08, 0.195) for y in ys[1:-1]]
    m = hexas(np.array(bars), 0.03, 2, skip=(BACK,), uv="plain", scale=2.0, tone=0.55, wear=1.0)
    m.uv = np.stack([0.03 + (m.v[:, 0] * 0.31 + m.v[:, 1] * 0.13) % 0.045, m.v[:, 1] / 8.2], 1).astype(np.float32)
    front.append(("Bronze", m))
    studs = [rivet(x, y, z, 0.055) for x, z in ((0.13, 0.213), (2.87, 0.213)) for y in np.linspace(0.22, 7.8, 17)]
    studs += [rivet(x, y, 0.193, 0.04) for y in ys[1:-1] for x in (0.5, 0.84, 1.18, 1.5, 1.82, 2.16, 2.5)]
    front.append(("Gold", merge(studs)))
    # great straps of iron at the hinge side; from here on the back is a mirror image, so that they stay there
    plain = len(front)
    for y in (1.1, 4.07, 6.9):
        pts = [(0.0, y - 0.17), (1.05, y - 0.11), (1.42, y), (1.05, y + 0.11), (0.0, y + 0.17)]
        poly = np.array([(x, h) for x, h in pts])
        strap = Plates(int(y * 10))
        strap.add(poly, 0.245, 0.08, 0.02, tone=0.5, wear=1.0, uv="plain", scale=1.4)
        front.append(("Iron", strap.mesh()))
        front.append(("Iron", merge([rivet(x, y, 0.245, 0.045) for x in (0.18, 0.55, 0.95)])))
    # the ring one would pull, held by the mouth of a boss
    a0 = np.linspace(0, 2 * np.pi, 25)[:-1]
    front.append(("Gold", tube(np.stack([2.52 + 0.20 * np.cos(a0), 3.42 + 0.20 * np.sin(a0), np.full(24, 0.30) + 0.02 * np.sin(a0)], 1), 0.034, 8, closed=True)))
    front.append(("Gold", lathe([(0.12 * math.cos(t), 0.10 * math.sin(t)) for t in np.linspace(math.pi / 2, 0, 5)], 16, repeat=1, vscale=1).rot(0, 90).move(2.52, 3.66, 0.20)))
    back = [(m, g.copy().move(-1.5, 0, 0).rot(180).move(1.5, 0, 0)) for m, g in front[:plain]]
    back += [(m, mirrored(g)) for m, g in front[plain:]]
    hinge = [("Iron", tube([(0.02, y - 0.34, 0), (0.02, y, 0), (0.02, y + 0.34, 0)], 0.15, 12, scale=0.8)) for y in (1.1, 4.07, 6.9)]
    return parts + front + back + hinge


def mirrored(g):
    """The same thing on the other side of the leaf."""
    g = g.copy()
    g.v = g.v * np.array([1, 1, -1], np.float32)
    g.n = g.n * np.array([1, 1, -1], np.float32)
    g.f = g.f[:, ::-1].copy()
    return g


def blur_(a, k):
    for _ in range(k):
        p = np.pad(a, 1, mode="edge")
        a = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4 * p[1:-1, 1:-1]) / 8
    return a


def _half(n):
    """The picture carries its own shade: half of the slopes is enough."""
    n = n * [0.6, 0.6, 1]
    return (n / np.linalg.norm(n, axis=1, keepdims=True)).astype(np.float32)


def door_beam():
    parts = [("Wood", beam((-3.5, 0.0, 0.0), (3.5, 0.0, 0.0), 0.46, 0.56, 3))]
    for i, x in enumerate((-3.2, -1.7, 0.0, 1.7, 3.2)):
        w = 0.17 if i % 2 else 0.24
        parts.append(("Iron", stone(x - w / 2, x + w / 2, -0.315, 0.315, -0.265, 0.265, 0.03, 0.0, 4 + i, uv="plain", scale=1.2)))
        parts.append(("Iron", merge([rivet(x, y, 0.262, 0.042) for y in (-0.18, 0.18)] + [rivet(-x, y, 0.262, 0.042).rot(180) for y in (-0.18, 0.18)])))
    v0, v1, aspect = TRIM["links"]
    for s in (1, -1):
        parts.append(("Trim", sweep(p_plain(0.26, 0.012), [(x, -0.13, s * 0.236) for x in np.linspace(-1.55, -0.14, 4)][::s], (0, 0, s), v=(v0, v1), repeat=0.26 * aspect)))
        parts.append(("Trim", sweep(p_plain(0.26, 0.012), [(x, -0.13, s * 0.236) for x in np.linspace(0.14, 1.55, 4)][::s], (0, 0, s), v=(v0, v1), repeat=0.26 * aspect)))
    return parts


# ------------------------------------------------------------------------------------------------- traps

def blade():
    """Origin at the pivot. A crescent of steel on an iron arm; it swings in the XY plane."""
    parts = [("Iron", tube([(0, 0, -0.52), (0, 0, -0.45), (0, 0, 0.45), (0, 0, 0.52)], [0.10, 0.15, 0.15, 0.10], 14, scale=0.7)),
             ("Iron", lathe([(0.0, 0.17), (0.24, 0.17), (0.30, 0.12), (0.30, -0.12), (0.24, -0.17), (0.0, -0.17)], 18, repeat=1.2, vscale=1.2).rot(0, 90)),
             ("Gold", merge([ring3((0, 0, z), 0.20, 0.028) for z in (0.20, -0.20)]))]
    cs = []
    for y0, y1, w0, w1, d in ((-0.2, -1.5, 0.15, 0.12, 0.10), (-1.5, -2.9, 0.12, 0.13, 0.09), (-2.9, -3.75, 0.13, 0.24, 0.10)):
        c = corners_of(-1, 1, y1, y0, -d, d)
        c[:, 0] *= np.where(np.arange(8) & 2, w0, w1)
        cs.append(c)
    parts.append(("Iron", hexas(np.array(cs), 0.03, 5, uv="plain", scale=1.4, tone=0.5, wear=1.0)))
    for y, w in ((-1.5, 0.19), (-2.9, 0.20), (-0.55, 0.21)):
        parts.append(("Bronze", _plain_bronze(stone(-w, w, y - 0.09, y + 0.09, -0.15, 0.15, 0.03, 0, 6))))
    # a chain wound around the arm
    t = np.linspace(0, 1, 60)
    parts.append(("Iron", chain(np.stack([0.17 * np.cos(t * 19), -0.75 - 2.0 * t, 0.15 * np.sin(t * 19)], 1), 0.20, 0.13, 0.022, 5, 4)))
    # the crescent: rows of points from the back over the ridge to the edge
    n = 34
    k = np.linspace(-1, 1, n + 1)
    outer = np.stack([2.12 * np.sin(k * 1.5) / math.sin(1.5), -4.02 - 1.48 * np.sqrt(np.clip(1 - np.abs(k) ** 2.3, 0, 1))], 1)
    outer[:, 1] += 0.35 * np.abs(k) ** 6
    inner = np.stack([1.86 * k, -4.42 + 0.88 * np.abs(k) ** 1.9], 1)
    inner[0], inner[-1] = outer[0], outer[-1]
    mid = inner + (outer - inner) * 0.56
    rows = [(inner, 0.0), (inner + (outer - inner) * 0.03, 0.075), (mid, 0.085), (mid + (outer - inner) * 0.02, 0.062), (outer, 0.0)]
    v, w, uv = [], [], []
    for j, (q, thick) in enumerate(rows):
        fade = np.clip((1 - np.abs(k)) * 9, 0, 1)
        v.append(np.stack([q[:, 0], q[:, 1], thick * fade + 0.002], 1))
        w.append(np.full(n + 1, (0.6, 0.8, 0.3, 0.12, 1.0)[j]))
    face = []
    for j in range(4):
        i = np.arange(n) + j * (n + 1)
        face += [np.stack([i, i + n + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + 1], 1)]
    m = Mesh(np.concatenate(v), np.concatenate(face))
    if np.cross(m.v[m.f[0]][1] - m.v[m.f[0]][0], m.v[m.f[0]][2] - m.v[m.f[0]][0])[2] < 0:
        m.f = m.f[:, ::-1]
    m.c[:, 1] = np.concatenate(w)
    body, edge = m.copy(), m.copy()
    body.f, edge.f = m.f[:4 * n], m.f[4 * n:]
    body, edge = (project(harden(drop_unused(g), 24), 1.8) for g in (body, edge))
    parts += both([("Iron", body), ("Steel", edge)])
    # inlay along the blade
    c = inner + (outer - inner) * 0.30
    keep = np.abs(k) < 0.80
    v0, v1, aspect = TRIM["chain"]
    path = np.stack([c[:, 0], c[:, 1], np.full(n + 1, 0.090)], 1)[keep]
    up = (inner - outer)[keep]
    up = np.concatenate([up / np.linalg.norm(up, axis=1, keepdims=True), np.zeros((keep.sum(), 1))], 1)
    parts += both([("Trim", sweep([(0.0, 0.14), (0.012, 0.13), (0.012, 0.0), (0.012, -0.13), (0.0, -0.14)], path, (0, 0, 1), up, v=(v0, v1), repeat=0.28 * aspect))])
    # claws that hold the blade
    for s in (-1, 1):
        parts.append(("Iron", tube(smooth_path([(s * 0.10, -3.55, 0), (s * 0.42, -3.86, 0), (s * 0.78, -4.00, 0), (s * 1.10, -4.12, 0)], 3), np.linspace(0.10, 0.045, 10), 8, scale=0.8)))
    parts.append(("Bronze", _plain_bronze(stone(-0.30, 0.30, -4.62, -3.70, -0.14, 0.14, 0.05, 0, 7))))
    parts += both([("Gold", lathe([(0.17 * math.cos(t), 0.09 * math.sin(t)) for t in np.linspace(math.pi / 2, 0, 5)], 14, repeat=1, vscale=1).rot(0, 90).move(0, -4.12, 0.14))])
    return parts


def _plain_bronze(m):
    m.uv = np.stack([0.02 + (m.v[:, 0] + m.v[:, 2]) * 0.05 % 0.05, 0.93 + m.v[:, 1] * 0.03 % 0.05], 1).astype(np.float32)
    return m


def ring3(center, r, bar, n=20):
    a = np.linspace(0, 2 * np.pi, n + 1)[:-1]
    return tube(np.stack([center[0] + r * np.cos(a), center[1] + r * np.sin(a), np.full(n, center[2])], 1), bar, 7, closed=True)


def dart():
    """A lion of stone with an open mouth, in the face of a wall. The darts leave it along -Z."""
    head = [ball((0, 0.06, 0.02), (0.31, 0.33, 0.24), 20), ball((0, 0.02, 0.20), (0.20, 0.13, 0.20), 18), ball((0, 0.05, 0.36), (0.12, 0.08, 0.07), 14)]
    head += [ball((s * 0.09, -0.01, 0.30), (0.10, 0.09, 0.10), 14) for s in (-1, 1)]                       # the lips
    head += [*limb([(-0.23, 0.21, 0.14), (-0.10, 0.20, 0.25), (0.0, 0.13, 0.28)], [0.05, 0.075, 0.05], 10), *limb([(0.23, 0.21, 0.14), (0.10, 0.20, 0.25), (0.0, 0.13, 0.28)], [0.05, 0.075, 0.05], 10)]
    head += limb([(-0.20, -0.10, 0.10), (-0.15, -0.27, 0.22), (0, -0.30, 0.27), (0.15, -0.27, 0.22), (0.20, -0.10, 0.10)], [0.09, 0.075, 0.07, 0.075, 0.09], 12)
    head += [ball((s * 0.26, 0.02, 0.06), (0.11, 0.17, 0.14), 14) for s in (-1, 1)]
    for i in range(15):                                         # the mane
        g = math.radians(-60 + i * 300 / 14)
        c, q = math.cos(g), math.sin(g)
        sway = 0.10 * math.sin(i * 2.4)
        head += limb([(0.27 * c, 0.04 + 0.27 * q, 0.02), (0.37 * c - sway * q, 0.04 + 0.36 * q + sway * c, 0.05), (0.45 * c - sway * 2 * q, 0.03 + 0.44 * q + sway * 1.4 * c, -0.03)], [0.10, 0.075, 0.02], 8)
    beast = remesh(head, 0.0155, 9000, 3)
    beast.v[:, 0] = np.clip(beast.v[:, 0], -0.47, 0.47)
    beast.v[:, 1] = np.clip(beast.v[:, 1], -0.47, 0.47)
    beast = harden(Mesh(beast.v, beast.f), 60)
    beast.c[:, 1] = 0.25
    parts = [("StatueProp", beast), ("Coal", _cold(ball((0, -0.12, 0.14), (0.15, 0.10, 0.13), 12)))]
    parts.append(("Iron", merge([lathe([(0.075, 0.0), (0.085, 0.02), (0.085, 0.16), (0.055, 0.17), (0.05, 0.02)], 14, repeat=0.5, vscale=0.5).rot(0, 90).move(0, -0.12, 0.12)])))
    parts += [("Gold", ball((s * 0.115, 0.105, 0.225), (0.042, 0.036, 0.034), 10)) for s in (-1, 1)]
    for s in (-1, 1):                                           # fangs
        parts.append(("Bone", tube([(s * 0.095, -0.04, 0.34), (s * 0.092, -0.10, 0.35), (s * 0.075, -0.155, 0.335)], [0.028, 0.020, 0.003], 7, scale=0.6)))
        parts.append(("Bone", tube([(s * 0.10, -0.245, 0.285), (s * 0.095, -0.20, 0.29), (s * 0.09, -0.155, 0.285)], [0.024, 0.017, 0.003], 7, scale=0.6)))
    parts.append(("WallBlocks", stone(-0.45, 0.45, -0.45, 0.45, -0.32, -0.02, 0.04, 0, 9)))
    parts.append(("Trim", frame_rect(-0.40, 0.40, -0.40, 0.40, 0.10, "fillet", -0.025, 0.03, 0.4)))
    return [(m, g.rot(180)) for m, g in parts]


def _cold(m):
    m.c[:, 2] = 0
    return m


def dart_bolt():
    """Flies along -Z; the origin is its middle."""
    parts = [("Wood", tube([(0, 0, 0.42), (0, 0, 0.1), (0, 0, -0.24)], 0.018, 7, scale=0.5)),
             ("Steel", soup(polyhedron([((0, 1, -0.28), 0.128), ((0, -1, -0.28), 0.128), ((1, 0, -0.18), 0.083), ((-1, 0, -0.18), 0.083), ((0.7, 0.7, 0.8), -0.115), ((-0.7, 0.7, 0.8), -0.115), ((0.7, -0.7, 0.8), -0.115), ((-0.7, -0.7, 0.8), -0.115)], 1))),
             ("Iron", merge([ring3((0, 0, z), 0.022, 0.009, 10) for z in (-0.22, -0.18, 0.40)]))]
    project(parts[1][1], 0.5)
    for i in range(3):
        fin = box(-0.004, 0.004, 0.015, 0.075, 0.20, 0.40)
        fin.v[:, 1] -= np.where((fin.v[:, 2] < 0.25) & (fin.v[:, 1] > 0.05), 0.045, 0)
        fin.uv = fin.v[:, [2, 1]] * 2
        parts.append(("Gold", harden(fin, 30).rot(0, 0, i * 120)))
    return parts


def fracture(half=1.5, count=10, seed=3):
    """Cells of a square slab: convex polygons (x, z)."""
    r = rng(seed)
    pts = []
    while len(pts) < count:
        p = r.uniform(-half, half, 2)
        if all(np.hypot(*(p - q)) > half * 0.58 for q in pts):
            pts.append(p)
    out = []
    for i, p in enumerate(pts):
        poly = [np.array(c, float) for c in ((-half, -half), (half, -half), (half, half), (-half, half))]
        for j, q in enumerate(pts):
            if i != j:
                poly = clip(poly, (p + q) / 2, p - q)
        out.append(np.array(poly))
    return out


def chunk(poly, seed, gap=0.018, thick=0.5):
    """One piece of the slab, top at y 0, worn at the edges, torn off below."""
    r = rng(seed)
    c = poly.mean(0)
    if signed_area(poly) < 0:
        poly = poly[::-1]
    inset = lambda d: np.array([q + (c - q) / np.linalg.norm(c - q) * d for q in poly])
    drop = r.uniform(-0.010, 0.0)
    rings = [(inset(gap + 0.035), 0.0 + drop), (inset(gap), -0.030 + drop), (inset(gap + 0.01), -0.20), (inset(0.07) + r.uniform(-0.03, 0.03, poly.shape), -0.36), (inset(0.24) + r.uniform(-0.06, 0.06, poly.shape), -thick * 1.02)]
    polys, wear = [], []
    n = len(poly)
    up = lambda ring, y: np.stack([ring[:, 0], np.full(len(ring), y), ring[:, 1]], 1)
    layers = [up(q, y) for q, y in rings]
    layers[-1][:, 1] += r.uniform(-0.02, 0.07, n)
    polys.append(layers[0][::-1])
    for a, b in zip(layers[:-1], layers[1:]):
        for i in range(n):
            j = (i + 1) % n
            polys.append(np.array([a[i], b[i], b[j], a[j]])[::-1])
    polys.append(layers[-1])
    m = soup(polys)
    t = m.v[m.f]
    out = (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * (t.mean(1) - np.array([c[0], -0.22, c[1]]))).sum(1)
    m.f = np.where((out < 0)[:, None], m.f[:, ::-1], m.f)
    m = harden(Mesh(m.v, m.f), 30)
    m.c[:, 3] = r.uniform(0.25, 0.75)
    m.c[:, 1] = np.where(m.v[:, 1] > -0.05, 1.0, 0.4)
    return project(m, 3.0)


def slab_pieces():
    cells_ = fracture()
    out = []
    for i, poly in enumerate(cells_):
        m = chunk(poly, 40 + i)
        out.append((poly.mean(0), [("Stone", m)]))
    return out


def crumble_slab():
    parts = [p for _, ps in slab_pieces() for p in ps]
    return parts


def crumble_broken():
    out = []
    for i, (c, ps) in enumerate(slab_pieces()):
        at = (float(c[0]), -0.25, float(c[1]))
        out.append((f"Chunk_{i + 1}", at, [(m, g.move(-at[0], -at[1], -at[2])) for m, g in ps]))
    return out


# ------------------------------------------------------------------------------------------------- hanging and burning

def chandelier():
    """Walkable top at the origin, radius 2.5; chains up to 24 m."""
    parts = []
    # deck of planks
    r = rng(8)
    x, planks = -2.16, []
    while x < 2.12:
        w = r.uniform(0.30, 0.42)
        x1 = min(x + w, 2.16)
        far = lambda q: math.sqrt(max(0.05, 2.22 ** 2 - q * q))
        poly = [(x + 0.008, -far(x)), (x1 - 0.008, -far(x1)), (x1 - 0.008, far(x1)), (x + 0.008, far(x))]
        m = harden(prism(poly, -0.012 + r.uniform(-0.008, 0.0), -0.09), 30)
        m.uv = np.stack([m.v[:, 0] / 1.9 + (m.v[:, 1] * 2), m.v[:, 2] / 3.2 + r.random()], 1).astype(np.float32)
        m.c[:, 3] = r.uniform(0.2, 0.8)
        m.c[:, 1] = 0.5
        planks.append(m)
        x = x1
    parts.append(("Wood", merge(planks)))
    rim = [(2.16, 0.0), (2.46, 0.0), (2.50, -0.03), (2.50, -0.07), (2.47, -0.10)]
    parts.append(("Iron", lathe(rim, 48, repeat=1.6, vscale=1.6)))
    parts.append(("Trim", lathe_trim([(2.47, -0.10), (2.47, -0.26), (2.47, -0.42)], "chain", 48)))
    parts.append(("Iron", lathe([(2.47, -0.42), (2.52, -0.45), (2.52, -0.50), (2.40, -0.54), (2.16, -0.54), (2.16, -0.09)], 48, repeat=1.6, vscale=1.6)))
    parts.append(("Iron", merge([beam((0, -0.17, 0), (2.3 * math.cos(g), -0.17, 2.3 * math.sin(g)), 0.13, 0.15, 11) for g in np.arange(8) * math.pi / 4 + 0.2])))
    parts.append(("Gold", merge([ball((2.5 * math.cos(g), -0.26, 2.5 * math.sin(g)), (0.075, 0.075, 0.075), 10) for g in np.arange(12) * math.pi / 6 + math.pi / 12])))
    # below: straps that run together in a golden drop
    for k in range(8):
        g = k * math.pi / 4 + 0.2
        c, s = math.cos(g), math.sin(g)
        parts.append(("Iron", tube(smooth_path([(2.35 * c, -0.50, 2.35 * s), (1.7 * c, -0.86, 1.7 * s), (0.8 * c, -0.98, 0.8 * s), (0.22 * c, -1.10, 0.22 * s)], 3), 0.036, 6, scale=0.8)))
    parts.append(("Gold", lathe([(0.0, 0.34), (0.16, 0.30), (0.26, 0.16), (0.29, 0.0), (0.22, -0.18), (0.10, -0.30), (0.06, -0.42), (0.0, -0.52)], 18, repeat=1, vscale=1).move(0, -1.14, 0)))
    parts.append(("Iron", lathe([(1.30, -0.80), (1.34, -0.86), (1.34, -0.93), (1.24, -0.95), (1.24, -0.84)], 32, repeat=1.2, vscale=1.2)))
    # twelve arms with fire bowls around it
    for k in range(12):
        g = k * math.pi / 6
        arm = tube(smooth_path([(2.46, -0.36, 0), (2.70, -0.48, 0), (2.92, -0.34, 0), (2.94, -0.12, 0)], 3), 0.032, 6, scale=0.8)
        cup = [(m, q.move(2.94, -0.10, 0)) for m, q in bowl(0.17, 0.12, 0.16, 20 + k, 7, False, 0.03)]
        parts += [("Iron", arm.rot(-math.degrees(g)))] + [(m, q.rot(-math.degrees(g))) for m, q in cup]
    # four chains to a ring, one great chain to the ceiling
    top = 6.4
    for k in range(4):
        g = k * math.pi / 2 + math.pi / 4
        c, s = math.cos(g), math.sin(g)
        parts.append(("Iron", chain([(2.30 * c + (0.16 * c - 2.30 * c) * t, 0.06 + (top - 0.06) * t, 2.30 * s + (0.16 * s - 2.30 * s) * t) for t in np.linspace(0, 1, 12)], 0.34, 0.21, 0.034, 5, 4)))
        parts.append(("Iron", ball((2.30 * c, 0.02, 2.30 * s), (0.10, 0.08, 0.10), 10)))
    parts.append(("Iron", ring3((0, 0, 0), 0.24, 0.05, 18).rot(0, 90).move(0, top + 0.02, 0)))
    parts.append(("Iron", lathe([(0.0, 0.30), (0.12, 0.26), (0.20, 0.08), (0.14, -0.10), (0.0, -0.14)], 12, repeat=1, vscale=1).move(0, top + 0.18, 0)))
    parts.append(("Iron", chain([(0, y, 0) for y in np.linspace(top + 0.40, 24, 30)], 0.50, 0.30, 0.052, 5, 4)))
    return parts


CANDLES = [(2.94 * math.cos(k * math.pi / 6), 0.16, 2.94 * math.sin(k * math.pi / 6)) for k in range(12)]


def egg(seed=5, count=64):
    """The Wellstone: an egg with cut faces, heart sized, 0.45 high; the origin is its middle."""
    r = rng(seed)
    planes = []
    k = np.arange(count) + 0.5
    phi, theta = np.arccos(1 - 2 * k / count), np.pi * (1 + 5 ** 0.5) * k
    n = np.stack([np.sin(phi) * np.cos(theta), np.cos(phi), np.sin(phi) * np.sin(theta)], 1) + r.normal(0, 0.09, (count, 3))
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    for q in n:
        half = np.array([0.150, 0.225, 0.150])
        reach = np.linalg.norm(q * half)                         # the plane touches an ellipsoid
        planes.append((q, reach * (1.0 - 0.10 * max(q[1], 0) * (1 - abs(q[1]))) * r.uniform(0.965, 1.0)))
    m = soup(polyhedron(planes, 1))
    m.v[:, [0, 2]] *= (1.05 - 0.55 * np.clip(m.v[:, 1:2], 0, 1) - 0.12 * np.clip(-m.v[:, 1:2], 0, 1) * 2)
    m = harden(Mesh(m.v, m.f), 8)
    m.uv = np.stack([np.arctan2(m.v[:, 0], m.v[:, 2]) / 6.2832 + 0.5, m.v[:, 1] / 0.45 + 0.5], 1).astype(np.float32)
    m.c[:, 1] = 1.0
    return m


def shards(seed=6):
    """Small crystals of the cluster it once was, still growing from its foot."""
    r = rng(seed)
    out = []
    for i in range(9):
        g = i * 2 * math.pi / 9 + r.uniform(-0.2, 0.2)
        h, w = r.uniform(0.07, 0.13), r.uniform(0.016, 0.026)
        m = soup(polyhedron([((math.cos(a), 0, math.sin(a)), w) for a in np.arange(6) * math.pi / 3] + [((math.cos(a), 0.9, math.sin(a)), h * 0.75) for a in np.arange(6) * math.pi / 3] + [((0, -1, 0), 0.03)], 1))
        m = harden(Mesh(m.v, m.f), 8)
        tilt = r.uniform(34, 62)
        m.rot(0, tilt, 0).rot(math.degrees(g))
        out.append(m.move(0.088 * math.sin(g), -0.165, 0.088 * math.cos(g)))
    return out


def wellstone(material):
    return [(material, merge([egg(), *shards()]))]


# ------------------------------------------------------------------------------------------------- grates

def arch_top(x):
    return 3.2 + 1.8 * math.sqrt(max(0.0, 1 - (x / 2.0) ** 2))


COLS, ROWS = (-2.0, -1.0, 0.0, 1.0, 2.0), (0.0, 1.7, 3.3, 5.0)


def cell_of(x, y):
    return min(3, max(0, int(x + 2.0))) + 4 * min(2, max(0, int(np.searchsorted(ROWS[1:], y))))


def grate_parts(broken=False):
    """cell -> parts. Whole and broken grate are made of the same pieces."""
    out = {i: [] for i in range(12)}
    r = rng(12)

    def add(x, y, material, m):
        out[cell_of(x, y)].append((material, m))

    # upright bars, cut where the pieces part
    for x in np.linspace(-1.72, 1.72, 9):
        x = float(x) + 1e-3
        top = arch_top(x) - 0.12
        ys = [0.18, *[y for y in ROWS[1:-1] if y < top - 0.3], top]
        for a, b in zip(ys[:-1], ys[1:]):
            bent = r.uniform(-0.07, 0.07, 2) if broken else (0, 0)
            mid = (a + b) / 2
            add(x, mid, "Iron", tube([(x, a, 0), (x, a + (b - a) * 0.3, 0), (x, a + (b - a) * 0.7, 0), (x + bent[0], b, bent[1])], 0.052, 8, scale=0.7))
        add(x, top - 0.1, "Iron", lathe([(0.0, 0.20), (0.05, 0.07), (0.075, 0.0), (0.05, -0.05), (0.052, -0.10)], 8, repeat=0.5, vscale=0.5, flat=True).move(x, top - 0.02, 0))
        for y in (0.95, 2.55):
            add(x, y, "Iron", lathe([(0.052, 0.09), (0.085, 0.05), (0.085, -0.05), (0.052, -0.09)], 10, repeat=0.5, vscale=0.5).move(x, y, 0))
    # flat bands across, on both faces
    for y in (0.30, 1.62, 3.38, 4.25):
        for c0, c1 in zip(COLS[:-1], COLS[1:]):
            lim = 1.96 if y < 3.2 else 2.0 * math.sqrt(max(0, 1 - ((y - 3.2) / 1.8) ** 2)) - 0.10
            a, b = max(c0, -lim), min(c1, lim)
            if b - a > 0.15:
                add((a + b) / 2, y, "Iron", stone(a + 0.004, b - 0.004, y - 0.085, y + 0.085, -0.085, 0.085, 0.018, 0, int(y * 10 + c0), uv="plain", scale=1.2))
                for x in np.arange(math.ceil(a / 0.43), b / 0.43) * 0.43:
                    add((a + b) / 2, y, "Gold", merge([rivet(float(x), y, 0.083, 0.036), rivet(-float(x), y, 0.083, 0.036).rot(180)]))
    # the rim: stones of the foot and of the arch
    for i, (x0, x1) in enumerate(((-2.0, -1.0), (-1.0, 0.0), (0.0, 1.0), (1.0, 2.0))):
        add((x0 + x1) / 2, 0.1, "Stone", stone(x0 + 0.006, x1 - 0.006, 0.0, 0.20, -0.22, 0.22, 0.035, 0.006, 60 + i, uv="plain", scale=2.4))
    n = 14
    for i in range(n):
        g0, g1 = math.pi * i / n, math.pi * (i + 1) / n
        c = []
        for q in range(8):
            g = g1 - 0.004 if q & 1 else g0 + 0.004
            k = 0.86 if not q & 2 else 1.0
            c.append((-math.cos(g) * 2.0 * k - 0.0, 3.2 + math.sin(g) * 1.8 * k, 0.20 if q & 4 else -0.20))
        m = hexas(np.array([c]), 0.03, 80 + i, uv="plain", scale=2.4, tone=r.uniform(0.3, 0.7))
        gm = (g0 + g1) / 2
        add(-math.cos(gm) * 1.9, 3.2 + math.sin(gm) * 1.7, "Stone", m)
    for s in (-1, 1):
        for a, b in ((0.2, 1.0), (1.0, 1.7), (1.7, 2.45), (2.45, 3.2)):
            add(s * 1.9, (a + b) / 2, "Stone", stone(min(s * 1.76, s * 2.0), max(s * 1.76, s * 2.0), a + 0.005, b - 0.005, -0.20, 0.20, 0.03, 0.005, int(90 + a * 9 + s), uv="plain", scale=2.4))
    # the seal in the middle: the broken chain of the Founder around a sun, in four quarters
    for quarter in range(4):
        g0 = quarter * math.pi / 2
        a = np.linspace(g0, g0 + math.pi / 2, 9)
        cx, cy = 0.0, 2.48
        v0, v1, aspect = TRIM["chain"]
        mx, my = cx + 0.6 * math.cos(g0 + math.pi / 4), cy + 0.6 * math.sin(g0 + math.pi / 4)
        for s in (1, -1):
            path = np.stack([cx + 0.80 * np.cos(a), cy + 0.80 * np.sin(a), np.full(9, s * 0.13)], 1)
            up = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
            add(mx, my, "Trim", sweep([(-0.24, 0.20), (0.02, 0.19), (0.03, 0.0), (0.02, -0.19), (-0.24, -0.20)], path if s > 0 else path[::-1], (0, 0, s), up if s > 0 else up[::-1], v=(v0, v1), repeat=0.38 * aspect, caps=False))
        for k in range(3):
            g = g0 + (k + 0.5) * math.pi / 6
            ray = soup(polyhedron([((1, 0, 0), 0.62), ((-1, 0, 0), -0.20), ((0.16, 1, 0), 0.12), ((0.16, -1, 0), 0.12), ((0, 0.6, 1), 0.09), ((0, -0.6, 1), 0.09), ((0, 0.6, -1), 0.09), ((0, -0.6, -1), 0.09)], 2))
            add(mx, my, "Gold", project(harden(ray, 30), 1.0).rot(0, 0, math.degrees(g)).move(cx, cy, 0))
        if quarter == 0:
            add(mx, my, "Gold", ball((cx, cy, 0), (0.27, 0.27, 0.15), 18))
    return out


def grate():
    return [p for ps in grate_parts().values() for p in ps]


def grate_broken():
    out = []
    for i, ps in grate_parts(True).items():
        at = (-1.5 + i % 4, 0.8 + 1.65 * (i // 4), 0.0)
        out.append((f"Chunk_{i + 1}", at, [(m, g.move(-at[0], -at[1], 0)) for m, g in ps]))
    return out


# ------------------------------------------------------------------------------------------------- small things

def campfire():
    r = rng(14)
    parts = []
    for i in range(10):
        g = i * 2 * math.pi / 10 + r.uniform(-0.08, 0.08)
        s = r.uniform(0.26, 0.36)
        m = boulder(s * 1.15, s * 0.85, s, 30 + i, 16, 26)
        parts.append(("Stone", m.rot(r.uniform(0, 360)).move(0.64 * math.cos(g), 0.09, 0.64 * math.sin(g))))
    ash = disc(0, 0, 0.56, 0.0, 4, 20, 1.2)
    ash.v[:, 1] = 0.02 + 0.09 * np.clip(1 - np.hypot(ash.v[:, 0], ash.v[:, 2]) / 0.56, 0, 1) + r.uniform(0, 0.012, len(ash.v))
    ash = Mesh(ash.v, ash.f, uv=ash.uv)
    ash.c[:, 2] = np.clip(1.1 - np.hypot(ash.v[:, 0], ash.v[:, 2]) / 0.34, 0, 1) * 0.6
    parts.append(("Coal", ash))
    for i in range(6):                                           # logs that lean against each other
        g = i * math.pi / 3 + r.uniform(-0.2, 0.2)
        c, s = math.cos(g), math.sin(g)
        foot, tip = (0.44 * c, 0.05, 0.44 * s), (-0.05 * c + r.uniform(-0.03, 0.03), 0.42 + r.uniform(0, 0.09), -0.05 * s)
        w = r.uniform(0.045, 0.062)
        mid = tuple((np.array(foot) + tip) / 2)
        parts.append(("Bark", tube([foot, mid], [w * 1.1, w], 8, scale=0.5)))
        burnt = tube([mid, tip], [w, w * 0.6], 8)
        burnt.c[:, 2] = np.clip((burnt.v[:, 1] - 0.15) * 1.2, 0, 0.7)
        parts.append(("Coal", burnt))
    for i in range(12):
        s = r.uniform(0.05, 0.10)
        m = boulder(s, s * 0.7, s, 60 + i, 9)
        m.c[:, 2] = r.uniform(0.2, 1.0)
        g, q = r.uniform(0, 6.28), r.uniform(0.05, 0.34)
        parts.append(("Coal", m.move(q * math.cos(g), 0.09, q * math.sin(g))))
    return parts


def log():
    """A trunk to sit on, 2.2 long, its flat top at 0.45."""
    r = rng(15)
    n, k = 16, 14
    x = np.linspace(-1.08, 1.08, k)
    a = np.linspace(0, 2 * np.pi, n + 1)
    v, uv = [], []
    for i, px in enumerate(x):
        q = 0.262 * (1 + 0.05 * math.sin(px * 3.1) + 0.03 * math.sin(px * 7 + 1))
        rad = q * (1 + 0.05 * np.sin(a * 3 + px) + 0.03 * np.sin(a * 7 + px * 2))
        y, z = 0.225 + rad * np.cos(a), rad * np.sin(a)
        v.append(np.stack([np.full(n + 1, px), np.minimum(y, 0.437 + 0.006 * np.sin(px * 9 + z * 12)), z], 1))
        uv.append(np.stack([a / 6.2832 * 2, np.full(n + 1, px / 1.1)], 1))
    v, uv = np.concatenate(v), np.concatenate(uv)
    i = (np.arange(k - 1)[:, None] * (n + 1) + np.arange(n)[None]).reshape(-1)
    f = np.concatenate([np.stack([i, i + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + n + 1], 1)])
    m = Mesh(v, f, uv=uv)
    t = m.v[m.f]
    if (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * (t.mean(1) - [0, 0.22, 0]) * [0, 1, 1]).sum() < 0:
        m.f = m.f[:, ::-1]
    m = Mesh(m.v, m.f, uv=m.uv)
    flat = m.v[m.f][:, :, 1].min(1) > 0.424
    bark, seat = m.copy(), m.copy()
    bark.f, seat.f = m.f[~flat], m.f[flat]
    bark, seat = harden(drop_unused(bark), 50), harden(drop_unused(seat), 50)
    bark.uv = np.stack([np.arctan2(bark.v[:, 2], bark.v[:, 1] - 0.22) / 6.2832 * 2, bark.v[:, 0] / 1.1], 1).astype(np.float32)
    seat.uv = np.stack([seat.v[:, 2] / 1.9 + 0.31, seat.v[:, 0] / 3.2], 1).astype(np.float32)
    seat.c[:, 1] = 1.0
    parts = [("Bark", bark), ("Wood", seat)]
    for s in (-1, 1):
        ring = v[:n + 1] if s < 0 else v[-(n + 1):]
        c = np.array([s * 1.075, 0.22, 0.0])
        cap = soup([np.array([c, ring[j], ring[j + 1]]) if s > 0 else np.array([c, ring[j + 1], ring[j]]) for j in range(n)])
        t = cap.v[cap.f]
        if (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 0] * s).sum() < 0:
            cap.f = cap.f[:, ::-1]
        cap = Mesh(cap.v, cap.f)
        cap.uv = (cap.v[:, [2, 1]] / 2.2 + 0.4).astype(np.float32)
        parts.append(("Wood", cap))
    parts.append(("Bark", tube([(0.62, 0.30, 0.20), (0.70, 0.36, 0.38), (0.73, 0.42, 0.47)], [0.055, 0.045, 0.035], 7, scale=0.5)))
    parts.append(("Bark", tube([(-0.5, 0.25, -0.22), (-0.55, 0.24, -0.36)], [0.06, 0.05], 7, scale=0.5)))
    return parts


def rubble_heap(i):
    s = (0.8, 1.3, 1.9)[i]
    k = s * 0.78
    parts = [("Rubble", mound(-s * 1.05, s * 1.05, -s * 1.05, s * 1.05, 0.0, s * 0.34, 70 + i, 10)),
             ("WallBlocks", merge(rubble(-k, k, -k, k, -0.05, s * 0.80, 71 + i, (8, 13, 20)[i], (0.32 + 0.12 * i, 0.62 + 0.28 * i))))]
    r = rng(72 + i)
    g, q = r.uniform(0, 6.28, 16), s * r.uniform(0.75, 1.15, 16)
    parts.append(("WallBlocks", merge(scatter([(d * math.cos(a), 0.0, d * math.sin(a)) for a, d in zip(g, q)], 73 + i, (0.07, 0.2)))))
    if i > 0:                                                    # a piece of a carved cornice among the stones
        m = stone(-0.42, 0.42, -0.16, 0.16, -0.18, 0.18, 0.05, 0.02, 75 + i)
        v0, v1, aspect = TRIM["chain"]
        band_ = sweep(p_plain(0.26, 0.012), [(x, -0.13, 0.185) for x in (-0.38, 0.0, 0.38)], (0, 0, 1), v=(v0, v1), repeat=0.26 * aspect)
        for mat, g_ in (("WallBlocks", m), ("Trim", band_)):
            parts.append((mat, g_.rot(24, -22, 14).move(0.15 * s, s * 0.52, s * 0.62)))
    return parts


def skulls():
    r = rng(16)
    parts = []
    for i, (x, y, z, yaw, s) in enumerate(((-0.20, 0.0, 0.10, 18, 0.25), (0.14, 0.0, 0.18, -14, 0.24), (0.30, 0.0, -0.08, -52, 0.25), (-0.05, 0.0, -0.18, 160, 0.24), (0.02, 0.15, 0.03, 6, 0.25), (-0.34, 0.0, -0.12, 70, 0.23))):
        parts.append(("Bone", skull(s, 80 + i).rot(yaw, r.uniform(-10, 10), r.uniform(-12, 12)).move(x, y, z)))
    for i in range(9):
        g, q = r.uniform(0, 6.28), r.uniform(0.18, 0.46)
        parts.append(("Bone", bone(r.uniform(0.28, 0.42), 0.022, 90 + i).rot(r.uniform(0, 360), 0, r.uniform(-10, 10)).move(q * math.cos(g), 0.035 + 0.03 * (i % 3), q * math.sin(g))))
    return parts


# ------------------------------------------------------------------------------------------------- all of them

def make(names=()):
    one = {
        "DoorGreat": door_great, "DoorBeam": door_beam, "Blade": blade, "Dart": dart, "DartBolt": dart_bolt, "CrumbleSlab": crumble_slab, "Chandelier": chandelier,
        "Wellstone": lambda: wellstone("Wellstone"), "WellstoneDrained": lambda: wellstone("WellstoneDrained"), "Grate": grate, "Campfire": campfire, "Log": log,
        "Torch": lambda: torch(0.5, 3), "Brazier": lambda: brazier(4), "Rubble_1": lambda: rubble_heap(0), "Rubble_2": lambda: rubble_heap(1), "Rubble_3": lambda: rubble_heap(2),
        "Banner": lambda: banner(1.7, 3.6, 5), "Skulls": skulls}
    many = {"CrumbleSlabBroken": crumble_broken, "GrateBroken": grate_broken}
    grey = props.grey_props()
    out = {}
    for name in names or [*one, *many]:
        if name in one:
            nodes = [(name, None, own(one[name]()))]
        else:
            nodes = [(n, p, own(ps)) for n, p, ps in many[name]()]
        shade(nodes)
        out[name] = [(n, p, gather(ps), grey[name][0][3] if name in one else []) for n, p, ps in nodes]
        if name == "Chandelier":
            out[name] += [(f"Candle_{i + 1}", p, [], []) for i, p in enumerate(CANDLES)]
    return out


def shade(nodes):
    """Baked occlusion, every node by itself."""
    for _, _, ps in nodes:
        solid = [g for m, g in ps if m not in ("Wellstone", "Banner")]
        if not solid:
            continue
        m = merge(solid)
        ao = vault_bake.bake_ao(m, [], 32, 1.2)
        at = 0
        for g in solid:
            g.c[:, 0] = 0.25 + 0.75 * ao[at:at + len(g.v)]
            at += len(g.v)


def gather(parts):
    """One mesh per material."""
    by = {}
    for m, g in parts:
        by.setdefault(m, []).append(g)
    return [(m, merge(gs)) for m, gs in sorted(by.items())]
