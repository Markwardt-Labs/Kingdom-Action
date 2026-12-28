"""Hall of Carvings: x -9..9, z -34..-80, floor -6, vault up to 7."""
from vault_rooms import *
from vault_layout import *
from vault_sculpt import relief

NAME = "Carvings"
MATERIALS = {"WallBlocks": "HallBlocks", "Stone": "HallStone"}


def layout(a):
    edges = [-34.0]
    for near, far in HALL_PITS:
        edges += [near, far]
    edges.append(-80.0)
    for i in range(0, len(edges), 2):
        a.solid_box("Floor", -9, 9, -12, -6, edges[i + 1], edges[i])
    a.solid_box("Floor", -2, 2, -7.2, -6, -82.0, -80.0)
    a.solid_box("Walls", -10.4, -9, -12, 7, -82, -33)
    a.solid_box("Walls", 9, 10.4, -12, 7, -82, -33)
    a.solid_box("Walls", -10.4, 10.4, 7, 8, -82, -33)
    a.solid_box("Walls", -10.4, -2.5, -7.2, 7, -34, -33)
    a.solid_box("Walls", 2.5, 10.4, -7.2, 7, -34, -33)
    a.solid_box("Walls", -2.5, 2.5, 0.6, 7, -34, -33)
    a.solid_box("Walls", -10.4, -2, -7.2, 7, -82, -80)
    a.solid_box("Walls", 2, 10.4, -7.2, 7, -82, -80)
    a.solid_box("Walls", -2, 2, -0.6, 7, -82, -80)
    for z in HALL_BLADES_Z:  # stone ties across the hall that carry the blades
        a.solid_box("Ties", -9, 9, -0.25, 0.75, z - 0.5, z + 0.5)
    pillars = [(sx * 5.5, z) for z in HALL_PILLARS_Z for sx in (-1, 1)]
    for p in pillars:
        if p not in HALL_STUMPS:
            a.solid("Columns", prism(ngon(*p, 0.85), 7, -6))
    with a.at("Before"):
        for near, far in HALL_PITS:
            a.solid_box("Floor", -9, 9, -7, -6, far, near)
        for p in HALL_STUMPS:
            a.solid("Columns", prism(ngon(*p, 0.85), 7, -6))
    with a.at("After"):
        for near, far in HALL_PITS:
            a.solid_box("Pits", -9, 9, -12, -11, far, near)
        for p, h in zip(HALL_STUMPS, (-3.4, -4.2, -2.8)):
            a.solid("Columns", prism(ngon(*p, 0.85), h, -6))
        # Rubble closes the side aisles beside the blades, so that the way leads through them.
        for z in HALL_BLADES_Z:
            for side in (-1, 1):
                x0, x1 = sorted((side * 5.0, side * 9.0))
                a.solid("Rubble", prism([(x0, z - 1.5), (x1, z - 1.5), (x1, z + 1.5), (x0, z + 1.5)],
                                        [-2.4, -1.4, -1.4, -2.4] if side > 0 else [-1.4, -2.4, -2.4, -1.4], -6))
        for i, z in enumerate(HALL_BLADES_Z):
            a.marker(f"Blade_{i + 3}", (0, -6 + BLADE_DROP, z))
        a.marks("Fall", [(-3.4, 5.6, -76.0), (2.6, 6.0, -63.0), (-2.0, 6.2, -55.0), (6.5, 5.0, -48.0), (0.5, 6.2, -37.5), (-6.8, 5.0, -68.0)], 21)
        # Openings in the vault through which the burning sky shines (centers, for light shafts).
        a.marks("Shaft", [(2.6, 6.6, -47.0), (-2.8, 6.6, -62.0), (1.8, 6.6, -72.0)], 21)
    torches = []
    for i, z in enumerate((-46.75, -54.25, -61.75, -69.25)):
        side = 1 if i % 2 else -1
        torches.append((side * 8.45, -2.6, z))
    torches += [(-4.2, -2.6, -34.55), (4.2, -2.6, -34.55), (-3.4, -2.6, -79.45), (3.4, -2.6, -79.45)]
    a.marks("Torch", torches, 21)
    a.marks("Brazier", [(8.1 * (1 if i % 2 == 0 else -1), -4.55, z) for i, z in enumerate(HALL_BAYS_Z)], 21)


FLOOR, CAP, TOP = -6.0, 2.6, 7.0
WEST = (-9.0, FLOOR, -34.0, 90)      # local x runs into the temple
EAST = (9.0, FLOOR, -80.0, -90)      # local x runs out of it
LENGTH = 46.0


def side(a, east, seed):
    """One long wall: three relief panels or two of them, between pilasters; niches with banners and fires opposite of the panels."""
    put = EAST if east else WEST
    where = (lambda z: z + 80.0) if east else (lambda z: -34.0 - z)
    bays = [(i, z, where(z)) for i, z in enumerate(HALL_BAYS_Z)]
    panels = [(i, x) for i, z, x in bays if (i % 2 == 1) == east]
    niches = [(i, x) for i, z, x in bays if (i % 2 == 1) != east]
    holes = [Hole(x, 5.6, 5.95, 1.95, False, 0.12) for _, x in panels] + [Hole(x, 2.6, 4.5, 0.95, True, 0.2) for _, x in niches]
    a.put(wall(0, LENGTH, 0, 10.6, seed, holes=holes, course=0.9, width=(1.2, 2.3)), *put)
    for z in HALL_PILLARS_Z:
        a.put(pilaster(where(z), 0, 8.6, 1.15, 0.2, seed + int(-z)), *put)
    for i, x in panels:
        a.put(relief(f"Relief{i + 1}", 6.0, 4.0, 0.62, 6), *on(put, x, 3.95, -0.32))
        a.put([("Trim", frame_rect(x - 2.86, x + 2.86, 2.09, 5.81, 0.42, "chain", 0.02))], *put)
        # a sill with a gold inlay under the panel, a small roof over it
        a.put([("WallBlocks", stone(x - 3.3, x + 3.3, 1.15, 1.5, -0.2, 0.34, 0.07, 0.0, seed + i)),
               ("Trim", band([(x - 3.0, 0.0), (x + 3.0, 0.0)], 0.62, 0.40, "knot", seed=i, out=0.14)),
               ("Trim", cornice([(x - 3.45, 0.0), (x + 3.45, 0.0)], 6.45, 0.55, seed=i))], *put)
    for i, x in niches:
        a.put([("WallBlocks", arch(2.6, 4.5, 0.55, 1.0, 0.95, seed + 40 + i, out=0.12).move(x, 0, 0))], *put)
        r = 1.3
        a.put([(m, g.move(0, 0, -0.75)) for m, g in wall(x - r - 0.05, x + r + 0.05, 0.95, 5.85, seed + 60 + i, 0.6, (0.6, 1.2), depth=0.05, back=False)], *put)
        a.put([("WallBlocks", stone(x - r - 0.3, x + r + 0.3, 0.62, 0.95, -0.75, 0.26, 0.06, 0.0, seed + 70 + i))], *put)
        a.put(banner(1.9, 3.7, seed + i), *on(put, x, 5.2, -0.42))
    a.put([("Trim", band([(0, 0.0), (LENGTH, 0.0)], 7.35, 0.6, "chain", seed=seed))], *put)
    a.put([("WallBlocks", hexas(np.array([corners_of(x, x + 1.84 - 0.012, 0.0, 0.42, -0.2, 0.16) for x in np.arange(0, LENGTH, 1.84)]), 0.06, seed + 5, skip=(BACK, BOTTOM)))], *put)


def end_wall(a, z, yaw, w, spring, rise, seed, depth):
    a.put(wall(-9, 9, 0, 13, seed, holes=[Hole(0, w, spring, 0, True, 0.3, rise)], course=0.9, width=(1.2, 2.2)), 0, FLOOR, z, yaw)
    a.put([("WallBlocks", arch(w, spring, 0.75, depth, 0, seed + 1, out=0.15, rise=rise)),
           ("Trim", archivolt(w + 1.62, spring, 0.5, "chain", 0.02, 0.10, base=0.0, rise=rise + 0.81))], 0, FLOOR, z, yaw)
    for x in (-7.6, 7.6):
        a.put(pilaster(x, 0, 8.6, 1.3, 0.3, seed + int(x)), 0, FLOOR, z, yaw)
    a.put([("Trim", band([(-9, 0), (9, 0)], 7.35, 0.6, "chain", seed=seed))], 0, FLOOR, z, yaw)


def vault(a):
    """Arches from pillar to pillar, coffers over the aisles, the round vault over the nave with its holes on the way out."""
    zs = [-34.0, *HALL_PILLARS_Z, -80.0]
    for z in HALL_PILLARS_Z:
        holes = [Hole(0, 9.4, CAP, CAP, True, 0.2, 3.5)] + [Hole(s * 7.25, 2.1, CAP, CAP, True, 0.2, 1.25) for s in (-1, 1)]
        a.put(diaphragm(-9, 9, CAP, TOP, holes, 0.9, 300 + int(-z)), 0, 0, z)
    for x in (-5.5, 5.5):
        holes = []
        for z0, z1 in zip(zs[:-1], zs[1:]):
            lo, hi = z1 + (0.8 if z1 != -80 else 0.25), z0 - (0.8 if z0 != -34 else 0.25)
            holes.append(Hole(-34.0 - (lo + hi) / 2, hi - lo, CAP, CAP, True, 0.2, min((hi - lo) * 0.42, 2.0)))
        a.put(diaphragm(0, LENGTH, CAP, TOP - 0.2, holes, 0.9, 400 + int(x)), x, 0, -34, 90)
    for i, (z0, z1) in enumerate(zip(zs[:-1], zs[1:])):
        lo, hi = z1 + (0.45 if z1 != -80 else 0), z0 - (0.45 if z0 != -34 else 0)
        for s in (-1, 1):
            x0, x1 = sorted((s * 5.95, s * 9.0))
            a.put(coffer(x0, x1, lo, hi, 4.55, 500 + i * 2 + s, frame=0.42))
    holes = [p for s, n, p, _ in a.markers if n.startswith("Shaft")]
    count = 46
    for i in range(count):
        z = -34.0 - i - 0.5
        rise, spring = 3.35, 3.35
        near = [h for h in holes if abs(h[2] - z) < 1.75]
        make = lambda gone=(): arch(10.1, spring, 0.35, 0.995, seed=700 + i, out=0.5, jambs=False, rise=rise, bevel=0.05, n=17, broken=gone, skip=(TOP_,), proud=0).move(0, 0, z)
        if not near:
            a.add("WallBlocks", make())
            continue
        gone = set()
        for h in near:
            for k in range(17):
                x = 5.05 * math.cos(math.pi * (k + 0.5) / 17)
                if math.hypot((x - h[0]) / 1.55, (z - h[2]) / 1.65) < 1:
                    gone.add(k)
        with a.at("Before"):
            a.add("WallBlocks", make())
        with a.at("After"):
            a.add("WallBlocks", make(tuple(gone)))
    with a.at("After"):
        for i, h in enumerate(holes):
            a.put(chimney(h[0], 6.45, h[2], 1.55, 2.8, 800 + i))


TOP_ = 4     # the upper side of a voussoir is never seen


def tie(a, z, seed):
    """Beam of stone across the hall that hides a blade."""
    r = rng(seed)
    n = 11
    xs = np.linspace(-9, 9, n + 1)
    a.add("WallBlocks", hexas(np.array([corners_of(p + 0.006, q - 0.006, -0.28, 0.72 + r.uniform(-0.02, 0.02), z - 0.46, z + 0.46) for p, q in zip(xs[:-1], xs[1:])]), 0.06, seed))
    for s in (1, -1):
        line = [(-9, z + 0.44), (9, z + 0.44)] if s > 0 else [(9, z - 0.44), (-9, z - 0.44)]
        a.add("Trim", band(line, 0.0, 0.42, "chain", seed=seed + s, out=0.05))
    for s in (-1, 1):
        for k, (d, y0, y1) in enumerate(((0.95, -0.72, -0.28), (0.55, -1.2, -0.72))):
            x0, x1 = sorted((s * 9.05, s * (9.0 - d)))
            a.add("WallBlocks", stone(x0, x1, y0, y1, z - 0.42, z + 0.42, 0.07, 0.0, seed + 5 + k))
    a.put(blade_slot(seed + 9), 0, 0, z)


def build(a):
    a.put([p for p in dark_box(-10.2, 10.2, -12.4, 7.7, -81.7, -33.4, S=[(-3.2, 3.2, -6.7, 1.5)], N=[(-2.5, 2.5, -6.7, -0.1)], T=[])])
    lids = [(x - 1.75, x + 1.75, z - 1.75, z + 1.75) for s, n, (x, y, z), _ in a.markers if n.startswith("Shaft")]
    for state, gone in (("Before", []), ("After", lids)):
        with a.at(state):
            a.put([("Rock", holed_plane((0, 7.7, 0), (1, 0, 0), (0, 0, 1), (-10.2, 10.2), (-81.7, -33.4), gone))])
    edges = [-34.0]
    for near, far in HALL_PITS:
        edges += [near, far]
    edges.append(-80.0)
    for i in range(0, len(edges), 2):
        z1, z0 = edges[i], edges[i + 1]
        a.add("TempleFloor", floor(-9, 9, z0, z1, FLOOR))
        a.add("Trim", border(-3.9, 3.9, z0 + 0.5, z1 - 0.5, FLOOR, 0.42, "knot"))
    a.add("TempleFloor", floor(-2, 2, -82, -80, FLOOR))
    for i, z in enumerate(HALL_PILLARS_Z):
        for s in (-1, 1):
            p = (s * 5.5, z)
            if p not in HALL_STUMPS:
                a.put(column(*p, FLOOR, CAP, 0.70, 20 + 2 * i + s))
    side(a, False, 100)
    side(a, True, 200)
    end_wall(a, -34.0, 180, 5.0, 4.0, 2.3, 30, 1.2)
    end_wall(a, -80.0, 0, 4.0, 3.4, 1.95, 33, 2.15)
    vault(a)
    for i, z in enumerate(HALL_BLADES_Z):
        tie(a, z, 60 + i * 7)

    def facing(p):
        if abs(p[0]) > 8.3:
            return (90 if p[0] < 0 else -90, 0.35)
        return 180 if p[2] > -40 else 0

    fires(a, facing)
    with a.at("Before"):
        for i, (near, far) in enumerate(HALL_PITS):
            a.add("TempleFloor", floor(-9, 9, far, near, FLOOR))
            # A wide band of gold shows where the floor is hollow.
            a.add("Trim", border(-3.9, 3.9, far - 0.5, near + 0.5, FLOOR, 0.42, "chain", up=0.016))
        for i, p in enumerate(HALL_STUMPS):
            a.put(column(*p, FLOOR, CAP, 0.70, 50 + i))
    with a.at("After"):
        for i, (near, far) in enumerate(HALL_PITS):
            a.put(pit(-9, 9, far, near, FLOOR, -11.0, 80 + 10 * i, spiked=-10.0))
        for i, (p, h) in enumerate(zip(HALL_STUMPS, (-3.4, -4.2, -2.8))):
            a.put(column(*p, FLOOR, CAP, 0.70, 50 + i, broken=h))
            a.put(hanging(*p, (0.2, -0.4, 0.5)[i], CAP, 0.70, 55 + i))
        for i, z in enumerate(HALL_BLADES_Z):
            for s in (-1, 1):
                x0, x1 = sorted((s * 4.9, s * 9.1))
                high = lambda x, zz: 1.2 + 2.6 * (abs(x) - 5.0) / 4.0
                a.add("WallBlocks", *rubble(x0, x1, z - 1.6, z + 1.6, FLOOR, -2.0, 900 + 10 * i + s, 15, (0.7, 1.5), slope=high))
                a.add("Rubble", slope_heap(x0, x1, z - 2.1, z + 2.1, FLOOR, 3.5, s, 950 + 10 * i + s))
                if (s + i) % 2 == 0:       # a drum of a fallen pillar on the heap
                    m = shaft(0, 0, -0.9, 0.9, 0.70, 980 + i, torn=False).rot(0, 90).rot(20 * s, 14 * s, 0)
                    a.add("Stone", m.move(s * 6.5, FLOOR + 2.35, z))
        a.add(*debris(-8, 8, -79, -35, FLOOR, 170, 41, free=lambda x, z: abs(x) < 2.0 or any(far - 0.3 < z < near + 0.3 for near, far in HALL_PITS)))


def slope_heap(x0, x1, z0, z1, y, top, s, seed):
    """Rubble that has come down along a wall: high at the wall (on the side s), running out into the hall."""
    n, k = 12, 10
    u, t = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(-1, 1, k + 1))
    out = u if s > 0 else 1 - u
    x, z = x0 + u * (x1 - x0), (z0 + z1) / 2 + t * (z1 - z0) / 2
    p = np.stack([x, np.zeros_like(x), z], -1).reshape(-1, 3)
    wob = 1 + 0.4 * fbm(p * 1.0 + seed, 3, seed).reshape(x.shape)
    h = y - 0.05 + top * np.clip(out * 0.95 + 0.12, 0, 1) * np.clip(1 - np.abs(t) ** 3, 0, 1) * wob
    i = (np.arange(k)[:, None] * (n + 1) + np.arange(n)[None]).reshape(-1)
    f = np.concatenate([np.stack([i, i + n + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + 1], 1)])
    v = np.stack([x, h, z], -1).reshape(-1, 3)
    return Mesh(v, f, uv=v[:, [0, 2]] / 3.0 + rng(seed).random(2))
