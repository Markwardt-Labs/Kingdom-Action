"""Undercroft: stair, U1, C1, the cistern U2, C2, the ossuary U3, C3 and the stair to the relic chamber."""
from vault_rooms import *
from vault_layout import *

NAME = "Undercroft"
Y = -34.0


def room(a, x0, x1, z0, z1, top, doors, bottom=-35.2, t=1.0):
    """Closed walls and ceiling around a room; doors are (side, from, to, height of the opening)."""
    a.solid_box("Walls", x0 - t, x1 + t, top, top + 1, z0 - t, z1 + t)
    for side in "NSWE":
        lo, hi = (x0 - t, x1 + t) if side in "NS" else (z0, z1)
        cuts = sorted((d[1], d[2], d[3]) for d in doors if d[0] == side)
        at = lo
        spans = []
        for c0, c1, h in cuts:
            spans += [(at, c0, bottom, top), (c0, c1, h, top)]
            at = c1
        spans.append((at, hi, bottom, top))
        for s0, s1, y0, y1 in spans:
            if s1 - s0 < 1e-6 or y1 - y0 < 1e-6:
                continue
            if side == "N":
                a.solid_box("Walls", s0, s1, y0, y1, z0 - t, z0)
            elif side == "S":
                a.solid_box("Walls", s0, s1, y0, y1, z1, z1 + t)
            elif side == "W":
                a.solid_box("Walls", x0 - t, x0, y0, y1, s0, s1)
            else:
                a.solid_box("Walls", x1, x1 + t, y0, y1, s0, s1)


def layout(a):
    # Stair from the far gate, 4 wide.
    a.solid("Floor", prism([(-2, -190), (2, -190), (2, -198), (-2, -198)], [-30, -30, -34, -34], [-31.2, -31.2, -35.2, -35.2]))
    for x0, x1 in ((-3, -2), (2, 3)):
        a.solid("Walls", prism([(x0, -191.4), (x1, -191.4), (x1, -198), (x0, -198)], [-24.4, -24.4, -28, -28], -35.2))
    a.solid("Walls", prism([(-3, -191.4), (3, -191.4), (3, -198), (-3, -198)], [-23.4, -23.4, -27, -27], [-24.4, -24.4, -28, -28]))
    # U1
    a.solid_box("Floor", -6, 6, -35.2, Y, -208, -198)
    room(a, -6, 6, -208, -198, -25, [("S", -2, 2, -28.0), ("N", -2.5, 2.5, -28.0)])
    # C1, the corridor over the pit
    a.solid("Walls", box(-3.5, -2.5, -46, -27.5, -224, -209), box(2.5, 3.5, -46, -27.5, -224, -209), box(-3.5, 3.5, -27.5, -26.5, -224, -209))
    a.solid_box("Walls", -3.5, 3.5, -46, -35.2, -209, -208)
    a.solid_box("Walls", -3.5, 3.5, -46, -35.2, -225, -224)
    a.solid_box("Floor", -2.5, 2.5, -46.5, -46, -224, -209)
    # U2, the cistern
    room(a, -13, 13, -246, -224, -25, [("S", -2.5, 2.5, -28.0), ("E", -237.5, -232.5, -28.0)], bottom=-45)
    a.solid_box("Floor", -13, 13, -45.5, -45, -246, -224)
    # C2 and U3
    a.solid_box("Floor", 13, 27, -35.2, Y, -237.5, -232.5)
    a.solid("Walls", box(14, 26, -35.2, -27.5, -238.5, -237.5), box(14, 26, -35.2, -27.5, -232.5, -231.5), box(14, 26, -27.5, -26.5, -238.5, -231.5))
    a.solid_box("Floor", 27, 41, -35.2, Y, -242, -228)
    room(a, 27, 41, -242, -228, -25, [("W", -237.5, -232.5, -28.0), ("N", 31.5, 36.5, -28.0)])
    # C3, the stair, and the way into the chamber
    a.solid_box("Floor", 31.5, 36.5, -35.2, Y, -262, -242)
    a.solid("Walls", box(30.5, 31.5, -37.5, -27.5, -268, -243), box(36.5, 37.5, -37.5, -27.5, -268, -243))
    a.solid_box("Walls", 30.5, 37.5, -27.5, -26.5, -268, -243)
    a.solid("Floor", prism([(31.5, -262), (36.5, -262), (36.5, -268), (31.5, -268)], [-34, -34, -36, -36], [-35.2, -35.2, -37.2, -37.2]))
    a.solid_box("Floor", 32, 36, -37.2, -36, -270.6, -268)
    a.solid("Walls", box(30.5, 32, -37.5, -27.5, -270.2, -268), box(36, 37.5, -37.5, -27.5, -270.2, -268), box(32, 36, -30.8, -27.5, -270.2, -268))
    broken = [(-3.2, -229.5), (3.2, -240.5), (-9.0, -229.5), (-9.0, -240.5), (-3.2, -240.5)]
    vaulting(a)
    for p in CISTERN_PILLARS:
        a.solid_box("Columns", p[0] - 1.12, p[0] + 1.12, Y + CAP - 0.6, -25, p[1] - 1.12, p[1] + 1.12)
        a.solid("Columns", prism(ngon(*p, 0.9), Y + CAP - 0.6, Y + CAP - 1.8))
        if p not in broken:
            a.solid("Columns", prism(ngon(*p, 0.9), -25, -45))
    with a.at("Before"):
        for p in broken:
            a.solid("Columns", prism(ngon(*p, 0.9), -25, -45))
        a.solid_box("Floor", -2.5, 2.5, -35.2, Y, -224, -208)
        a.solid_box("Floor", -13, 13, -35.2, Y, -246, -224)
    with a.at("After"):
        for i, (n, x, y, z, hx, hz) in enumerate(CISTERN_ROUTE):
            low = -35.6 if "ledge" in n else -45
            a.solid_box("Route", x - hx, x + hx, low, y, z - hz, z + hz)
        for i, p in enumerate(C1_SLABS):
            a.marker(f"Crumble_Corridor_{i + 1}", p)
        for i, x in enumerate(C2_BLADES_X):
            a.marker(f"Blade_{i + 1}", (x, Y + BLADE_DROP, -235.0), 90)
        for i, z in enumerate(C3_DARTS_Z):
            a.marker(f"Dart_{i * 2 + 1}", (31.5, Y + 1.2, z), -90)
            a.marker(f"Dart_{i * 2 + 2}", (36.5, Y + 1.2, z), 90)
        a.marks("Fall", [(-3.0, -25.6, -203.0), (0.8, -28.0, -216.0), (-7.0, -25.6, -236.5), (5.0, -25.6, -230.0), (33.0, -25.6, -236.0), (34.6, -28.0, -255.5)], 51)
    a.marks("Torch", [(-1.55, -28.7, -194.0), (-5.45, -30.8, -203.0), (5.45, -30.8, -203.0), (-2.05, -30.8, -212.0), (2.05, -30.8, -219.5),
                      (-12.45, -30.8, -235.0), (-6.1, -30.8, -245.45), (6.1, -30.8, -245.45), (12.45, -30.8, -229.0), (-6.1, -30.8, -224.55), (20.0, -30.8, -237.05),
                      (27.55, -30.8, -230.2), (40.45, -30.8, -235.0), (32.05, -30.8, -250.5), (35.95, -30.8, -255.5), (32.05, -31.4, -264.0)], 51)
    a.marks("Brazier", [(29.2, -32.55, -240.0), (38.8, -32.55, -230.2)], 51)
    a.marks("Drip", [(-6.0, -25.4, -233.0), (4.0, -25.4, -238.0), (10.0, -25.4, -231.0), (-10.5, -25.4, -243.0), (1.2, -27.9, -214.0)], 51)


WET = {"WallBlocks": "WetBlocks", "Stone": "WetStone", "TempleFloor": "WetFloor", "Rock": "WetRock"}
CAP = 5.3                       # cistern: where the arches begin, over the floor
BROKEN = [(-3.2, -229.5), (3.2, -240.5), (-9.0, -229.5), (-9.0, -240.5), (-3.2, -240.5)]


def chamber(a, x0, x1, z0, z1, high, doors, seed, holes=None, frieze=6.6, base=True, low=0.0):
    """Four walls with their doors: doors {side: [(center, width, spring, rise, depth)]} in world coordinates."""
    holes = holes or {}
    for n, (side, (put, (p, q), local)) in enumerate(frames(x0, x1, z0, z1, Y).items()):
        ds = doors.get(side, [])
        cut = [Hole(local(c), w, s, 0, True, 0.26, r) for c, w, s, r, _ in ds]
        more = [Hole(local(h[0]), *h[1:]) for h in holes.get(side, [])]
        a.put(wall(p, q, 0, high, seed + n, holes=cut + more, course=0.82), *put)
        if low:
            with a.at("After"):
                a.put([(m, g.move(0, -low, 0)) for m, g in wall(p, q, 0, low, seed + 40 + n, course=0.95)], *put)
        for c, w, s, r, depth in ds:
            for m, g, at in door_arch(put, local(c), w, s, r, depth, seed + 10 + n):
                a.put([(m, g)], *at)
        if frieze:
            a.put([("Trim", band([(p, 0.0), (q, 0.0)], frieze, 0.5, "chain", seed=n))], *put)
        if base:
            ends = [p] + sorted(e for c, w, *_ in ds for e in (local(c) - w / 2 - 0.62, local(c) + w / 2 + 0.62)) + [q]
            for u, v in zip(ends[::2], ends[1::2]):
                a.put([("Trim", run([(u, 0.0), (v, 0.0)], 0, p_base(0.6), "roll", seed=n))], *put)


def bays(x0, x1, z0, z1):
    """The arches between the columns of the cistern: along x or z, at which place, from where to where, and how high they rise."""
    xs, zs = [x0, -9.0, -3.2, 3.2, 9.0, x1], [z1, -229.5, -240.5, z0]
    out = []
    for z in zs[1:3]:
        for p, q in zip(xs[:-1], xs[1:]):
            lo, hi = p + (0.62 if p != x0 else 0.2), q - (0.62 if q != x1 else 0.2)
            out.append(("x", z, lo, hi, min(0.46 * (hi - lo), 2.6)))
    for x in xs[1:5]:
        for p, q in zip(zs[:-1], zs[1:]):
            hi, lo = p - (0.62 if p != z1 else 0.2), q + (0.62 if q != z0 else 0.2)
            out.append(("z", x, lo, hi, min(0.42 * (hi - lo), 2.6)))
    return out


def vaulting(a):
    """What is above the arches, in steps, so that neither the hero nor the camera goes through it."""
    for way, at, lo, hi, rise in bays(-13, 13, -246, -224):
        steps = 9
        edges = [lo - 0.62] + [lo + (hi - lo) * i / steps for i in range(steps + 1)] + [hi + 0.62]
        for i, (p, q) in enumerate(zip(edges[:-1], edges[1:])):
            t = 1.0 if i in (0, steps + 1) else abs((p + q) / 2 - (lo + hi) / 2) / ((hi - lo) / 2)
            low = Y + CAP + rise * math.sqrt(max(0.0, 1 - t * t))
            a.solid_box("Vaults", *((p, q, low, -25, at - 0.5, at + 0.5) if way == "x" else (at - 0.5, at + 0.5, low, -25, p, q)))


def cistern(a):
    x0, x1, z0, z1 = -13, 13, -246, -224
    chamber(a, x0, x1, z0, z1, 9, {"S": [(0, 5.0, 3.6, 2.35, 1.05)], "E": [(-235.0, 5.0, 3.6, 2.35, 1.05)]}, 200, frieze=None, base=False, low=11.0)
    # Vaults on two rows of columns.
    xs, zs = [-13, -9.0, -3.2, 3.2, 9.0, 13], [-224, -229.5, -240.5, -246]
    for z in zs[1:3]:
        holes = []
        for p, q in zip(xs[:-1], xs[1:]):
            lo, hi = p + (0.62 if p != -13 else 0.2), q - (0.62 if q != 13 else 0.2)
            holes.append(Hole((lo + hi) / 2, hi - lo, CAP, CAP, True, 0.2, min(0.46 * (hi - lo), 2.6)))
        a.put(diaphragm(-13, 13, CAP, 9, holes, 0.85, 220 + int(-z)), 0, Y, z)
    for x in xs[1:5]:
        holes = []
        for p, q in zip(zs[:-1], zs[1:]):
            hi, lo = p - (0.62 if p != -224 else 0.2), q + (0.62 if q != -246 else 0.2)
            holes.append(Hole(-224 - (lo + hi) / 2, hi - lo, CAP, CAP, True, 0.2, min(0.42 * (hi - lo), 2.6)))
        a.put(diaphragm(0, 22, CAP, 9, holes, 0.85, 240 + int(x)), x, Y, -224, 90)
    for i, (p, q) in enumerate(zip(xs[:-1], xs[1:])):
        for k, (t, b) in enumerate(zip(zs[:-1], zs[1:])):
            lo, hi = p + (0.42 if p != -13 else 0), q - (0.42 if q != 13 else 0)
            zl, zh = b + (0.42 if b != -246 else 0), t - (0.42 if t != -224 else 0)
            for h in range(2 if k == 1 else 1):
                m = (zl + zh) / 2
                za, zb = (zl, zh) if k != 1 else ((zl, m) if h == 0 else (m, zh))
                a.put(coffer(lo, hi, za, zb, Y + 8.55, 260 + 7 * i + k + 3 * h, 0.5, 0.45))
    for i, p in enumerate(CISTERN_PILLARS):
        if p not in BROKEN:
            a.put(column(*p, Y, Y + CAP, 0.66, 280 + i, ornament="knot"))
            with a.at("After"):
                a.put(pier(*p, 0.92, 0.92, Y - 0.02, -45.2, 285 + i))
    with a.at("Before"):
        for i, p in enumerate(BROKEN):
            a.put(column(*p, Y, Y + CAP, 0.66, 290 + i, ornament="knot"))
        a.add("TempleFloor", floor(-13, 13, -246, -224, Y))
        a.add("Trim", ring_border(0, -235, 3.4, Y, 0.55, "chain", 40))
        a.add("Water", quad_plane((-13, Y + 0.12, -246), (26, 0, 0), (0, 0, 22), 13, 11, (0, 1, 0)), chunked=False)
        for q in ((-2.5, 2.5, -224.12, -223.7), (12.88, 13.3, -237.5, -232.5)):    # sills that hold the water
            a.add("WallBlocks", stone(q[0], q[1], Y - 0.2, Y + 0.14, q[2], q[3], 0.05, 0, 299))
    with a.at("After"):
        for i, p in enumerate(BROKEN):
            a.put(hanging(*p, Y + (3.55, 3.75, 3.65, 3.8, 3.5)[i], Y + CAP, 0.66, 300 + i))
        a.add("DeepWater", quad_plane((-13, -38, -246), (26, 0, 0), (0, 0, 22), 13, 11, (0, 1, 0)), chunked=False)
        a.add("WetRock", quad_plane((-13, -45, -246), (26, 0, 0), (0, 0, 22), 13, 11, (0, 1, 0)))
        for i, (n, x, y, z, hx, hz) in enumerate(CISTERN_ROUTE):
            if "ledge" in n:
                a.put(platform(x, y, z, hx, hz, -35.7, 310 + i, rows=2))
                for k in (-1.3, 1.3):
                    if i:
                        a.put(corbel(x + k, -35.6, -224.0, 180, 1.5, 0.9, 1.5, 320 + i))
                    else:
                        a.put(corbel(13.0, -35.6, z + k, -90, 1.4, 0.9, 1.5, 322))
            elif "Pillar" in n:
                a.put(platform(x, y, z, hx, hz, y - 1.0, 310 + i, rows=1, trim="chain" if "grab" in n else "knot"))
                a.add("Stone", shaft(x, z, -45.2, y - 0.95, min(hx, hz) * 0.88, 330 + i, 14))
                a.add("Trim", lathe_trim([(hx * 0.98, 0.24), (hx * 1.0, 0.1), (hx * 0.95, -0.1), (hx * 0.88, -0.28)], "roll", 32, x=x, y=y - 1.12, z=z))
            else:
                a.put(platform(x, y, z, hx, hz, -45.2, 310 + i, taper=0.05, rows=8))
        # pieces of the floor that stand out of the water at the walls
        r = rng(340)
        for i, (x, z) in enumerate(((-11.6, -245), (10.6, -244.4), (11.4, -226), (4.6, -225.4), (6.6, -241.2), (-12.2, -236.8), (0.4, -236.2), (9.4, -231.5))):
            s = r.uniform(1.5, 2.6)
            a.add("WallBlocks", fragment(s * 1.5, 0.55, s * 1.2, 341 + i, 2, 0.07).rot(r.uniform(0, 360), r.uniform(18, 38), r.uniform(-25, 25)).move(x, -38.1, z))


def bones(a, x0, x1, z0, z1):
    """Ossuary: walls full of niches, in every niche a wall of bones and a row of skulls."""
    doors = {"W": [(-235.0, 5.0, 3.6, 2.35, 1.05)], "N": [(34.0, 5.0, 3.6, 2.35, 1.05)]}
    spots = {"N": [28.6, 39.4], "S": [28.9, 31.45, 34.0, 36.55, 39.1], "W": [-240.4, -229.6], "E": [-239.9, -237.45, -235.0, -232.55, -230.1]}
    rows = (0.75, 2.5, 4.25)
    holes = {k: [(c, 1.75, y + 1.15, y, False, 0.08) for c in v for y in rows] for k, v in spots.items()}
    chamber(a, x0, x1, z0, z1, 9, doors, 400, holes=holes, frieze=6.55, base=False)
    r = rng(410)
    for side, (put, _, local) in frames(x0, x1, z0, z1, Y).items():
        for c in spots[side]:
            for j, y in enumerate(rows):
                x = local(c)
                w, h = 1.75, 1.15
                back = quad_plane((x - w / 2 - 0.1, y - 0.1, -0.62), (w + 0.2, 0, 0), (0, h + 0.2, 0), 5, 4, (0, 0, 1), 1.7, r.random(2))
                back.uv = (back.v[:, [0, 1]] * [1, -1] / 1.7 + r.random(2)).astype(np.float32)
                a.put([("Bones", back)], *put)
                box_ = [stone(x - w / 2 - 0.12, x + w / 2 + 0.12, y - 0.22, y, -0.7, 0.10, 0.04, 0, int(x * 10 + y * 7) + 9),
                        stone(x - w / 2 - 0.12, x + w / 2 + 0.12, y + h, y + h + 0.16, -0.7, 0.02, 0.04, 0, int(x * 10 + y * 7) + 19)]
                box_ += [stone(x + s * (w / 2 + 0.06) - 0.07, x + s * (w / 2 + 0.06) + 0.07, y, y + h, -0.7, 0.03, 0.04, 0, int(x * 10 + y * 7) + 29 + s) for s in (-1, 1)]
                a.put([("WallBlocks", merge(box_))], *put)
                heads = []
                for i in range(int(r.integers(4, 7))):
                    s = r.uniform(0.27, 0.33)
                    heads.append(skull(s, int(r.integers(0, 999))).rot(r.uniform(-35, 35), r.uniform(-6, 10)).move(x - w / 2 + 0.2 + i * (w - 0.4) / 5 + r.uniform(-0.04, 0.04), y, r.uniform(-0.32, -0.14)))
                for i in range(4):
                    heads.append(bone(r.uniform(0.5, 0.8), 0.032, i).rot(r.uniform(-30, 30), 0, r.uniform(-8, 8)).move(x + r.uniform(-0.4, 0.4), y + 0.32 + 0.12 * i, -0.45))
                a.put([("Bone", merge(heads))], *put)
        # carved frame: pilasters in the corners
        p, q = (x0, x1) if side in "NS" else (0, z1 - z0)
        if side == "S":
            p, q = -x1, -x0
        for x in (p + 0.45, q - 0.45):
            a.put(pilaster(x, 0, 6.4, 0.9, 0.28, 420 + int(x)), *put)
    # Heaps of bones in the corners, a lamp of bones under the roof.
    for i, (x, z, s) in enumerate(((28.1, -229.1, 1.0), (40.0, -241.0, 1.1), (39.9, -229.0, 0.8))):
        a.add("Bones", mound(x - 1.2 * s, x + 1.2 * s, z - 1.1 * s, z + 1.1 * s, Y, 0.55 * s, 430 + i, 12, 1.6))
        a.add("Bone", merge([skull(r.uniform(0.24, 0.31), k).rot(r.uniform(0, 360), r.uniform(-20, 20), r.uniform(-30, 30)).move(x + r.uniform(-0.8, 0.8) * s, Y + 0.22 * s + r.uniform(-0.05, 0.2), z + r.uniform(-0.8, 0.8) * s) for k in range(9)]))
        a.add("Bone", merge([bone(r.uniform(0.4, 0.7), 0.035, k).rot(r.uniform(0, 360), r.uniform(-15, 15)).move(x + r.uniform(-1.2, 1.2) * s, Y + r.uniform(0.05, 0.4) * s, z + r.uniform(-1.1, 1.1) * s) for k in range(12)]))
    cx, cz, top = (x0 + x1) / 2, (z0 + z1) / 2, Y + 8.6
    a.add("Iron", chain([(cx, top, cz), (cx, top - 2.4, cz)], 0.34, 0.21, 0.04))
    lamp = []
    t = np.linspace(0, 2 * np.pi, 31)[:-1]
    a.add("Iron", tube(np.stack([cx + 1.5 * np.cos(t), np.full(30, top - 3.5), cz + 1.5 * np.sin(t)], 1), 0.05, 6, closed=True))
    for i in range(10):
        g = i * 2 * math.pi / 10
        c, s = math.cos(g), math.sin(g)
        lamp.append(skull(0.30, 50 + i).rot(90 - math.degrees(g)).move(cx + 1.52 * c, top - 3.47, cz + 1.52 * s))
        lamp.append(bone(1.5, 0.04, 60 + i).rot(-math.degrees(g), 0, 24).move(cx + 0.8 * c, top - 3.1, cz + 0.8 * s))
    a.add("Bone", merge(lamp))
    for i in range(5):
        g = i * 2 * math.pi / 5
        a.add("Iron", chain([(cx, top - 2.4, cz), (cx + 1.5 * math.cos(g), top - 3.45, cz + 1.5 * math.sin(g))], 0.2, 0.12, 0.022))
    n = 2
    for i in range(n):
        for k in range(n):
            s = (x1 - x0) / n
            a.put(coffer(x0 + i * s, x0 + (i + 1) * s, z0 + k * s, z0 + (k + 1) * s, Y + 8.55, 440 + 2 * i + k, 0.45, 0.7))


def build(a):
    a.put(dark_tube(-2.75, 2.75, [(-190.4, -31.8, -23.8), (-198.2, -35.8, -27.0)]))
    a.put(dark_box(-7, 7, -35.6, -24, -208.7, -197.3, S=[(-2.75, 2.75, -35.6, -26.6)], N=[(-3.35, 3.35, -34.4, -26.7)]))
    a.put(dark_box(-3.35, 3.35, -46.6, -26.7, -225, -208.4, S=[(-3.35, 3.35, -34.4, -26.7)], N=[(-3.35, 3.35, -34.4, -26.7)]))
    a.put(dark_box(-14.1, 14.1, -46.5, -23.9, -247, -223.1, S=[(-3.35, 3.35, -34.4, -26.7)], E=[(-238.4, -231.6, -34.4, -26.7)]))
    a.put(dark_box(13.4, 27.6, -35.4, -26.7, -238.4, -231.6, W=[], E=[]))
    a.put(dark_box(26.2, 42.2, -35.6, -23.9, -243, -227, W=[(-238.4, -231.6, -35.6, -26.7)], N=[(30.6, 37.4, -35.6, -26.7)]))
    a.put(dark_tube(31.4, 36.6, [(-268.2, -37.7, -30.0), (-270.1, -37.7, -30.0)]))
    a.put(dark_box(30.6, 37.4, -37.6, -26.7, -269.3, -242.2, S=[], N=[(31.5, 36.5, -37.6, -30.2)]))
    # Stair from the far gate.
    a.add("Stone", steps(4.0, 22, 8.0 / 22, 4.0 / 22, 10).rot(180).move(0, -30, -190))
    for side in (-1, 1):
        put = (-2.0, -30, -190, 90) if side < 0 else (2.0, -30, -198, -90)
        depth = (lambda x: x) if side < 0 else (lambda x: 8 - x)
        a.put(wall(0, 8, -4.4, 5.8, 11 + side, course=0.8, inside=lambda x, y: -depth(x) * 0.5 - 0.5 < y < 5.0 - depth(x) * 0.5), *put)
    a.put(barrel(4.0, 6.6, 3.55, 1.55, 14, 0.45, 0.5, 1.0, ribs=3), 0, -30.7, -191.4)
    # U1
    chamber(a, -6, 6, -208, -198, 9, {"S": [(0, 4.0, 3.9, 1.95, 1.0)], "N": [(0, 5.0, 3.6, 2.35, 1.05)]}, 20, frieze=6.5)
    a.add("TempleFloor", floor(-6, 6, -208, -198, Y))
    a.add("Trim", border(-6, 6, -208, -198, Y, 0.45, "chain", 0.5), ring_border(0, -203, 2.4, Y, 0.45, "knot", 36))
    for i, (put, x) in enumerate((((-6, Y, -198, 90), 5.0), ((6, Y, -208, -90), 5.0))):
        for k in (-3.6, 3.6):
            a.put(pilaster(x + k, 0, 6.4, 0.9, 0.3, 30 + i), *put)
    for i in range(2):
        for k in range(2):
            a.put(coffer(-6 + 6 * i, 6 * i, -208 + 5 * k, -203 + 5 * k, Y + 8.5, 35 + 2 * i + k, 0.5, 0.55))
    # C1
    corridor(a, (0, Y, -209), 0, 5.0, 14.0, 3.9, 2.25, 50)
    with a.at("Before"):
        a.add("TempleFloor", floor(-2.5, 2.5, -224, -208, Y))
        a.add("Trim", border(-2.5, 2.5, -224, -208, Y, 0.4, "knot", 0.35))
    with a.at("After"):
        a.put(pit(-2.5, 2.5, -224, -209, Y, -46.0, 60))
        a.add("WallBlocks", curb((2.5, -208.0), (-2.5, -208.0), Y, 65, high=1.1), blocks_along(5.0, -1.6, -1.2, -0.02, 1.0, 0, 1.4, 66).move(-2.5, Y, -209))
    cistern(a)
    # C2 runs along X with the two blades.
    a.add("TempleFloor", floor(13, 27, -237.5, -232.5, Y))
    a.add("Trim", border(13.4, 26.6, -237.5, -232.5, Y, 0.4, "knot", 0.35))
    corridor(a, (14, Y, -235), -90, 5.0, 12.0, 3.9, 2.25, 80)
    for i, x in enumerate(C2_BLADES_X):
        a.put(blade_slot(90 + i, 0.6), x, Y + BLADE_DROP + 0.32, -235, 90)
    a.add("TempleFloor", floor(27, 41, -242, -228, Y))
    a.add("Trim", border(27, 41, -242, -228, Y, 0.5, "chain", 0.9), ring_border(34, -235, 3.0, Y, 0.5, "rosette", 40))
    bones(a, 27, 41, -242, -228)
    # C3 with the mouths of the darts, the stair and the way into the chamber.
    a.add("TempleFloor", floor(31.5, 36.5, -262, -242, Y), floor(32, 36, -270.2, -268, Y - 2))
    a.add("Trim", border(31.5, 36.5, -261.6, -243, Y, 0.4, "knot", 0.35))
    corridor(a, (34, Y, -243), 0, 5.0, 19.0, 3.9, 2.25, 100, low=0.0)
    corridor(a, (34, Y, -262), 0, 5.0, 6.0, 3.9, 2.25, 120, low=-2.2)
    for z in C3_DARTS_Z:
        for s in (-1, 1):
            at = (34 + s * 2.5, Y + 1.2, z, 90 if s < 0 else -90)
            a.put([("WallBlocks", stone(-0.62, 0.62, -0.62, 0.62, -0.2, 0.07, 0.06, 0, int(-z))), ("Trim", frame_rect(-0.42, 0.42, -0.42, 0.42, 0.14, "knot", 0.075, 0.03, 0.4)),
                   ("Trim", rosette_wall(0, 0, 0.07, 0.8))], *at)
    a.add("Stone", steps(5.0, 11, 6.0 / 11, 2.0 / 11, 130).rot(180).move(34, Y, -262))
    put = (34, Y - 2, -268, 0)
    a.put(wall(-2.6, 2.6, 0, 8.6, 131, holes=[Hole(0, 4.0, 3.4, 0, True, 0.26, 1.8)]), *put)
    a.put([("WallBlocks", arch(4.0, 3.4, 0.55, 2.3, 0, 132, out=0.14, rise=1.8)), ("Trim", archivolt(5.2, 3.4, 0.4, "chain", 0.02, 0.08, base=0.0, rise=2.4))], *put)

    def facing(p):
        x, _, z = p
        if z > -198:
            return (90, 0.45)
        for edge, yaw in ((x > 40, -90), (abs(x - 27.55) < 0.1, 90), (abs(x - 32.05) < 0.1, 90), (abs(x - 35.95) < 0.1, -90), (abs(z + 237.05) < 0.1, 0), (abs(z + 245.45) < 0.1, 0),
                          (abs(z + 224.55) < 0.1, 180), (abs(x + 12.45) < 0.1, 90), (abs(x - 12.45) < 0.1, -90), (x < 0, 90)):
            if edge:
                return (yaw, 0.55 if abs(x) > 5.4 or abs(z + 235) > 8 else 0.45)
        return (-90, 0.45)

    fires(a, facing, 0.5)
    with a.at("After"):
        a.add(*debris(-5.6, 5.6, -207.6, -198.4, Y, 50, 140), debris(27.6, 40.4, -241.6, -228.4, Y, 60, 141)[1], debris(31.8, 36.2, -261.5, -242.5, Y, 50, 142)[1], debris(13.4, 26.6, -237.2, -232.8, Y, 40, 143)[1])
        for i, (x0, x1, z0, z1, top) in enumerate(((-5.9, -4.6, -207.8, -206.0, 0.7), (4.4, 5.9, -199.9, -198.2, 0.8))):
            a.add("WallBlocks", *rubble(x0, x1, z0, z1, Y, Y + top, 150 + i, 7, (0.4, 0.9)))
    a.parts = [(state, WET.get(name, name), m, chunked) for state, name, m, chunked in a.parts]


def pier(x, z, hx, hz, top, low, seed):
    """Square pillar of single stones from top to low."""
    r = rng(seed)
    cs, y = [], top
    while y > low:
        h = r.uniform(0.9, 1.3)
        c = corners_of(-hx, hx, y - h + 0.006, y - 0.006, -hz, hz)
        cs.append(c + r.uniform(-0.03, 0.03, c.shape))
        y -= h
    return [("WallBlocks", hexas(np.array(cs), 0.08, seed).move(x, 0, z))]
