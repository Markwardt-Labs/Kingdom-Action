"""Furnishings of the vault: torches, braziers, banners, chains, bones. Used by the areas and as single models."""
from vault_kit import *


# Single leaves and twigs in Leaves.png: left, top, right, bottom.
LEAVES = ((0.682, 0.011, 0.797, 0.136), (0.275, 0.013, 0.409, 0.085), (0.031, 0.014, 0.297, 0.251), (0.438, 0.014, 0.499, 0.079),
          (0.691, 0.015, 0.966, 0.226), (0.514, 0.019, 0.683, 0.134), (0.289, 0.081, 0.504, 0.238), (0.553, 0.135, 0.686, 0.257),
          (0.837, 0.173, 0.957, 0.296), (0.451, 0.174, 0.575, 0.374), (0.663, 0.203, 0.793, 0.351), (0.045, 0.244, 0.282, 0.348),
          (0.332, 0.261, 0.445, 0.353), (0.813, 0.264, 0.983, 0.435), (0.171, 0.306, 0.382, 0.445), (0.523, 0.332, 0.633, 0.41),
          (0.015, 0.346, 0.114, 0.463), (0.648, 0.347, 0.876, 0.552), (0.079, 0.375, 0.198, 0.49), (0.337, 0.388, 0.55, 0.486),
          (0.523, 0.451, 0.661, 0.555), (0.877, 0.466, 0.951, 0.514), (0.137, 0.468, 0.379, 0.61), (0.018, 0.482, 0.225, 0.667),
          (0.381, 0.496, 0.54, 0.599), (0.729, 0.505, 0.96, 0.631), (0.593, 0.523, 0.722, 0.618), (0.562, 0.548, 0.667, 0.75),
          (0.877, 0.57, 0.985, 0.732), (0.022, 0.604, 0.162, 0.838), (0.45, 0.611, 0.552, 0.687), (0.667, 0.612, 0.778, 0.729),
          (0.227, 0.613, 0.504, 0.845), (0.158, 0.641, 0.228, 0.73), (0.777, 0.653, 0.912, 0.763), (0.626, 0.729, 0.879, 0.989),
          (0.453, 0.73, 0.638, 0.835), (0.856, 0.758, 0.985, 0.844), (0.18, 0.759, 0.266, 0.903), (0.014, 0.803, 0.105, 0.867),
          (0.879, 0.813, 0.985, 0.987), (0.512, 0.842, 0.637, 0.917), (0.349, 0.858, 0.504, 0.987), (0.014, 0.872, 0.211, 0.971),
          (0.178, 0.874, 0.349, 0.982), (0.534, 0.929, 0.688, 0.982))


def torch(reach=0.5, seed=0):
    """Origin at the flame, the wall is at z -reach (behind it)."""
    r = reach
    iron = [stone(-0.13, 0.13, -0.98, -0.30, -r - 0.05, -r + 0.05, 0.03, seed=seed, uv="plain", scale=1.2),
            tube([(0, -0.88, -r), (0, -0.95, -r * 0.55), (0, -0.80, -r * 0.18), (0, -0.62, 0)], [0.035, 0.035, 0.035, 0.03], 8),
            tube([(0, -0.42, -r), (0, -0.36, -r * 0.5), (0, -0.40, -0.09)], 0.026, 8)]
    for y in (-0.40, -0.62):
        a = np.linspace(0, 2 * np.pi, 15)[:-1]
        iron.append(tube(np.stack([0.095 * np.cos(a), np.full(14, y), 0.095 * np.sin(a)], 1), 0.022, 6, closed=True))
    # crown of spikes around the burning head
    for i in range(5):
        a = i * 2 * np.pi / 5 + 0.3
        c, s = math.cos(a), math.sin(a)
        iron.append(tube([(0.085 * c, -0.40, 0.085 * s), (0.155 * c, -0.22, 0.155 * s), (0.15 * c, -0.10, 0.15 * s), (0.175 * c, 0.02, 0.175 * s)], [0.018, 0.02, 0.015, 0.002], 6))
    for y in (-0.86, -0.42):
        iron.append(boulder(0.09, 0.09, 0.09, 3, 14).move(0, y, -r + 0.06))
    wood = tube([(0, -0.98, 0), (0, -0.6, 0), (0, -0.28, 0)], [0.045, 0.058, 0.07], 9, scale=0.8)
    head = tube([(0, -0.30, 0), (0, -0.26, 0), (0, -0.14, 0), (0, -0.03, 0), (0, 0.02, 0)], [0.07, 0.115, 0.125, 0.10, 0.03], 10)
    return [("Iron", merge(iron)), ("Wood", wood), ("Coal", head)]


def bowl(r, y, h, seed=0, coals=22, chainband=True, thick=0.07):
    """Round fire bowl with coals; the rim is at y, the bottom h lower."""
    outer = [(r - thick, 0.0), (r + 0.05, 0.0), (r + 0.07, -0.03), (r + 0.05, -0.09)] + [(r * math.cos(t) * 0.98, -0.09 - (h - 0.09) * math.sin(t)) for t in np.linspace(0.12, 1.42, 7)] + [(0.02, -h)]
    out = [("Iron", lathe(outer, 28, repeat=1.5, vscale=1.5, y=y))]
    inner = [(0.02, -0.16)] + [(r * t, -0.16 + 0.02 * t) for t in (0.4, 0.8)] + [(r - thick, -0.08), (r - thick, 0.0)]
    out.append(("Coal", lathe(inner, 20, repeat=1.0, vscale=1.0, y=y)))
    if chainband:
        out.append(("Trim", lathe_trim([(r * 0.985, -h * 0.18), (r * 0.94, -h * 0.42)], "chain", 28, y=y)))
    rn = rng(seed)
    lumps = []
    for i in range(coals):
        a, q = rn.uniform(0, 6.28), math.sqrt(rn.random()) * (r - thick - 0.06)
        s = rn.uniform(0.09, 0.17) * (0.7 + r)
        lumps.append(boulder(s, s * 0.8, s, seed + i, 9, 24).rot(rn.uniform(0, 360)).move(q * math.cos(a), y - 0.10 + rn.uniform(0, 0.05) + 0.08 * (1 - q / r), q * math.sin(a)))
    coal = merge(lumps)
    coal.c[:, 2] = np.repeat(rn.uniform(0.3, 1.0, coals), [m.v.shape[0] for m in lumps])
    out.append(("Coal", coal))
    return out


def brazier(seed=0):
    """Standing iron brazier, 1.2 m high, origin on the floor. The flame starts at 1.2."""
    out = bowl(0.46, 1.2, 0.34, seed)
    iron = []
    for i in range(3):
        a = i * 2 * np.pi / 3 + 0.4
        c, s = math.cos(a), math.sin(a)
        p = [(0.40 * c, 1.10, 0.40 * s), (0.36 * c, 0.86, 0.36 * s), (0.16 * c, 0.52, 0.16 * s), (0.22 * c, 0.24, 0.22 * s), (0.44 * c, 0.05, 0.44 * s), (0.52 * c, 0.05, 0.52 * s)]
        iron.append(tube(smooth_path(p, 3), 0.036, 8))
        iron.append(boulder(0.13, 0.10, 0.13, 5 + i, 12).move(0.50 * c, 0.05, 0.50 * s))
        iron.append(tube([(0.47 * c, 1.12, 0.47 * s), (0.56 * c, 1.28, 0.56 * s), (0.54 * c, 1.46, 0.54 * s)], [0.035, 0.03, 0.002], 7))
    a = np.linspace(0, 2 * np.pi, 19)[:-1]
    iron.append(tube(np.stack([0.17 * np.cos(a), np.full(18, 0.52), 0.17 * np.sin(a)], 1), 0.03, 6, closed=True))
    iron.append(lathe([(0.0, -0.12), (0.06, -0.12), (0.08, -0.17), (0.05, -0.24), (0.0, -0.30)][::1], 12, repeat=0.5, y=0.98))
    return out + [("Iron", merge(iron))]


def fire_stand(seed=0, h=1.2, r=0.55):
    """Stone pedestal with a fire bowl: the noble brazier of the vault. The rim is at h."""
    p = 0.46
    out = [("WallBlocks", hexas(np.array([corners_of(-p, p, -0.05, 0.22, -p, p)]), 0.05, seed, skip=(BOTTOM,), tone=0.5))]
    q = 0.33
    out.append(("Trim", run(square(0, 0, q + 0.02), 0.22, [(0.0, 0.12), (0.04, 0.12), (0.09, 0.04), (0.09, 0.0), (0, 0)], "fillet", closed=True)))
    out.append(("Trim", run(square(0, 0, q - 0.03), 0.30, [(0.0, h - 0.30 - 0.32), (0.0, 0.0)], "rosette", height=h - 0.62, closed=True)))
    out.append(("WallBlocks", hexas(np.array([corners_of(-q - 0.06, q + 0.06, h - 0.34, h - 0.20, -q - 0.06, q + 0.06)]), 0.04, seed + 1, tone=0.6)))
    return out + bowl(r, h, 0.26, seed)


def smooth_path(points, n=3):
    """Catmull-Rom curve through the points."""
    p = np.asarray(points, float)
    q = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    out = []
    for i in range(1, len(q) - 2):
        for t in np.linspace(0, 1, n + 1)[:-1]:
            a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(q[-2])
    return np.array(out)


def banner(w=1.7, h=3.6, seed=0, pole=True, wave=0.10):
    """Torn royal banner hanging down from the origin, looking along +Z. The cloth is a card with an alpha picture."""
    nu, nv = 10, 18
    s, t = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1))
    r = rng(seed)
    f1, f2 = r.uniform(0, 6.28, 2)
    z = wave * (0.35 + 0.9 * t) * np.sin(s * 7.5 + f1 + t * 1.3) + 0.05 * np.sin(t * 6 + f2)
    v = np.stack([(s - 0.5) * w * (1 - 0.07 * t), -t * h, z], -1).reshape(-1, 3)
    uv = np.stack([0.02 + 0.96 * s, t], -1).reshape(-1, 2)
    i = (np.arange(nv)[:, None] * (nu + 1) + np.arange(nu)[None]).reshape(-1)
    f = np.concatenate([np.stack([i, i + nu + 1, i + nu + 2], 1), np.stack([i, i + nu + 2, i + 1], 1)])
    cloth = Mesh(v, f, uv=uv)
    cloth.c[:, 2] = t.reshape(-1)      # how freely it moves in the wind
    out = [("Banner", cloth)]
    if pole:
        iron = [tube([(-w * 0.58, 0.02, 0), (w * 0.58, 0.02, 0)], 0.035, 8)]
        for side in (-1, 1):
            iron.append(tube([(side * w * 0.58, 0.02, 0), (side * w * 0.66, 0.02, 0), (side * w * 0.74, 0.02, 0)], [0.05, 0.065, 0.004], 8))
            iron.append(tube([(side * w * 0.42, 0.02, 0), (side * w * 0.42, 0.10, -0.12), (side * w * 0.42, 0.06, -0.32)], 0.025, 6))
        out.append(("Iron", merge(iron)))
    return out


def skull(s=0.24, seed=0):
    """A small skull looking along +Z, resting on its jaw at the origin."""
    r = rng(seed)
    n, k = 14, 11
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, n + 1), np.linspace(0.02, np.pi - 0.02, k))
    x, y, z = np.sin(v) * np.sin(u), np.cos(v), np.sin(v) * np.cos(u)
    front = np.clip(z, 0, 1)
    radius = 1 + 0.10 * np.clip(-z, 0, 1)
    radius -= 0.20 * front * np.clip(-y, 0, 1)
    p = np.stack([x * 0.82 * radius, y * 0.92 * radius + 0.12, z * radius], -1)
    for sx in (-1, 1):                       # eye holes
        d = np.sqrt((p[..., 0] - sx * 0.33) ** 2 + (p[..., 1] - 0.02) ** 2)
        p[..., 2] -= np.where(p[..., 2] > 0, 0.55 * np.clip(1 - d / 0.30, 0, 1) ** 0.6, 0)
    d = np.sqrt((p[..., 0] * 1.6) ** 2 + (p[..., 1] + 0.32) ** 2)
    p[..., 2] -= np.where(p[..., 2] > 0, 0.30 * np.clip(1 - d / 0.17, 0, 1), 0)
    jaw = p[..., 1] < -0.45
    p[..., 2] = np.where(jaw & (p[..., 2] > 0), p[..., 2] * 0.9 + 0.12, p[..., 2])
    p[..., 1] = np.maximum(p[..., 1], -0.82)
    i = (np.arange(k - 1)[:, None] * (n + 1) + np.arange(n)[None]).reshape(-1)
    f = np.concatenate([np.stack([i, i + n + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + 1], 1)])
    m = Mesh(p.reshape(-1, 3) * s * 0.5, f)
    hollow = np.zeros(p.shape[:2])
    for sx in (-1, 1):
        hollow = np.maximum(hollow, np.clip(1.3 - np.sqrt((p[..., 0] - sx * 0.33) ** 2 + (p[..., 1] - 0.02) ** 2) / 0.24, 0, 1) * (z > 0))
    hollow = np.maximum(hollow, np.clip(1.3 - d / 0.13, 0, 1) * (z > 0))
    m.c[:, 2] = hollow.reshape(-1)
    m.c[:, 3] = r.uniform(0.2, 0.9)
    m.c[:, 1] = 0.3
    m = harden(m, 60)
    m.uv = (m.v[:, [0, 1]] / s * 0.35 + r.random(2)).astype(np.float32)
    return m.move(0, s * 0.41, 0)


def bone(length=0.5, thick=0.035, seed=0):
    r = rng(seed)
    p = [(-length / 2, 0, 0), (-length * 0.42, 0, 0), (-length * 0.2, 0.01, 0), (length * 0.2, 0.01, 0), (length * 0.42, 0, 0), (length / 2, 0, 0)]
    m = [tube(p, [thick * 0.9, thick * 1.5, thick * 0.85, thick * 0.85, thick * 1.5, thick * 0.9], 7)]
    for e in (-1, 1):
        for s in (-1, 1):
            m.append(boulder(thick * 2.6, thick * 2.4, thick * 2.6, seed + e + 2 * s, 18, 60).move(e * length * 0.49, 0, s * thick * 0.95))
    m = merge(m)
    m.c[:, 3] = r.uniform(0.2, 0.9)
    m.uv = (m.v[:, [0, 2]] / 0.9 + r.random(2)).astype(np.float32)
    return m


def spikes(x0, x1, z0, z1, y0, top, seed=0, pitch=0.62):
    """Field of iron spikes."""
    r = rng(seed)
    out = []
    nx, nz = max(1, int((x1 - x0) / pitch)), max(1, int((z1 - z0) / pitch))
    for i in range(nx):
        for j in range(nz):
            x = x0 + (i + 0.5 + (0.25 if j % 2 else -0.25)) * (x1 - x0) / nx + r.uniform(-0.08, 0.08)
            z = z0 + (j + 0.5) * (z1 - z0) / nz + r.uniform(-0.08, 0.08)
            h = (top - y0) * r.uniform(0.75, 1.0)
            lean = r.uniform(-0.10, 0.10, 2)
            a = r.uniform(0, 1.5)
            w = r.uniform(0.07, 0.10)
            c, s = math.cos(a) * w, math.sin(a) * w
            m = lathe([(0.0, h), (w * 0.62, h * 0.62), (w, h * 0.42), (w * 0.8, h * 0.36), (w * 0.9, 0)], 5, repeat=0.6, vscale=0.8, flat=True, turn=a, tone=r.random(), wear=0.9)
            m.v[:, 0] += m.v[:, 1] * lean[0]
            m.v[:, 2] += m.v[:, 1] * lean[1]
            out.append(m.move(x, y0, z))
    return merge(out)


def beam(a, b, w=0.35, h=0.4, seed=0, roll=0.0):
    """Squared timber between two points."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    length = float(np.linalg.norm(b - a))
    m = stone(-w / 2, w / 2, -h / 2, h / 2, 0, length, 0.03, 0.012, seed, uv="plain", scale=1.6)
    m.uv = m.uv[:, ::-1].copy() if seed % 2 else m.uv
    # grain runs along the timber: v of the wood picture goes with the length
    along = m.v[:, 2] / 3.2
    across = np.where(np.abs(m.n[:, 0]) > 0.7, m.v[:, 1], m.v[:, 0]) / 1.9 + rng(seed).random()
    m.uv = np.stack([across, along], 1).astype(np.float32)
    f = frame(b - a)
    if roll:
        m.rot(0, 0, roll)
    return m.rotate(f).move(*a)
