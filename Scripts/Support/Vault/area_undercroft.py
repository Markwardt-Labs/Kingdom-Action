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
    # C1
    a.solid("Walls", box(-3.5, -2.5, -35.2, -27.5, -223, -209), box(2.5, 3.5, -35.2, -27.5, -223, -209), box(-3.5, 3.5, -27.5, -26.5, -223, -209))
    a.solid_box("Floor", -2.5, 2.5, -35.2, Y, -224, -208)
    # U2, the cistern
    room(a, -13, 13, -246, -224, -25, [("S", -2.5, 2.5, -28.0), ("E", -237.5, -232.5, -28.0)])
    a.solid_box("Floor", -13, 13, -35.2, Y, -246, -224)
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
    vaulting(a)
    for p in CISTERN_PILLARS:
        a.solid_box("Columns", p[0] - 1.12, p[0] + 1.12, Y + CAP - 0.6, -25, p[1] - 1.12, p[1] + 1.12)
        a.solid("Columns", prism(ngon(*p, 0.9), Y + CAP - 0.6, Y))
    with a.at("Before"):
        for z in SHORES_Z:
            a.solid_box("Shores", SHORES_X - 0.3, SHORES_X + 0.3, Y, Y + 7.0, z - 0.3, z + 0.3)
        a.solid_box("Shores", 9.4, 13, Y + 7.0, -25, -238.6, -231.4)
    with a.at("After"):
        # The heap: from the room it rises to over the crown of the doorway, in the corridor it falls off steeply.
        line = HEAP_LINE
        for (x0, h0), (x1, h1) in zip(line[:-1], line[1:]):
            half = 2.5 if x0 >= 13 else 3.9
            a.solid("Rubble", prism([(x0, -235 - half), (x1, -235 - half), (x1, -235 + half), (x0, -235 + half)], [Y + h0, Y + h1, Y + h1, Y + h0], Y - 0.1))
    a.marks("Torch", [(-1.55, -28.7, -194.0), (-5.45, -30.8, -203.0), (5.45, -30.8, -203.0), (-2.05, -30.8, -212.0), (2.05, -30.8, -219.5),
                      (-12.45, -30.8, -235.0), (-6.1, -30.8, -245.45), (6.1, -30.8, -245.45), (12.45, -30.8, -229.0), (-6.1, -30.8, -224.55), (20.0, -30.8, -237.05),
                      (27.55, -30.8, -231.0), (40.45, -30.8, -236.22), (32.05, -30.8, -250.5), (35.95, -30.8, -255.5), (32.05, -31.4, -264.0), (17.0, -30.8, -232.95)], 51)
    a.marks("Brazier", [(29.2, -32.55, -240.0), (38.8, -32.55, -230.2)], 51)
    a.marks("Drip", [(-6.0, -25.4, -233.0), (4.0, -25.4, -238.0), (10.0, -25.4, -231.0), (-10.5, -25.4, -243.0), (1.2, -27.9, -214.0)], 51)


WET = {"WallBlocks": "WetBlocks", "Stone": "WetStone", "TempleFloor": "WetFloor", "Rock": "WetRock"}
CAP = 5.3                       # cistern: where the arches begin, over the floor
RECESS = 0.18                   # how far the walls of the corridors stand back behind the jambs
SHORES_X, SHORES_Z = 11.0, (-237.6, -232.4)      # the timbers that hold the ceiling before the mouth of C2
HEAP_LINE = [(8.2, 0.0), (9.4, 1.6), (11.2, 4.4), (12.6, 6.9), (14.2, 6.9), (14.9, 4.6), (15.8, 0.0)]     # x, height of the heap after it has come down


def chamber(a, x0, x1, z0, z1, high, doors, seed, holes=None, frieze=7.2, base=True):
    """Four walls with their doors: doors {side: [(center, width, spring, rise, depth)]} in world coordinates."""
    holes = holes or {}
    for n, (side, (put, (p, q), local)) in enumerate(frames(x0, x1, z0, z1, Y).items()):
        ds = doors.get(side, [])
        cuts = [door_hole(local(c), w, s, r) for c, w, s, r, _ in ds]
        more = [Hole(local(h[0]), *h[1:]) for h in holes.get(side, [])]
        a.put(wall(p, q, 0, high, seed + n, holes=cuts + more, course=0.82), *put)
        for c, w, s, r, depth in ds:
            for m, g, at in door_arch(put, local(c), w, s, r, depth, seed + 10 + n):
                a.put([(m, g)], *at)
        if frieze:
            a.put([("Trim", band([(p, 0.0), (q, 0.0)], frieze, 0.5, "chain", seed=n))], *put)
        if base:
            ends = [p] + sorted(e for c, w, *_ in ds for e in (local(c) - door_reach(w), local(c) + door_reach(w))) + [q]
            for u, v in zip(ends[::2], ends[1::2]):
                a.put([("Trim", run([(u, 0.0), (v, 0.0)], 0, p_base(0.6), "roll", seed=n, caps=True))], *put)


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
    chamber(a, x0, x1, z0, z1, 9, {"S": [(0, 5.0, 3.6, 2.35, 1.05)], "E": [(-235.0, 5.0, 3.6, 2.35, 1.05)]}, 200, frieze=None, base=False)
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
                if i == 4 and k == 1:
                    continue                                  # the ceiling before the mouth of C2 is another one
                a.put(coffer(lo, hi, za, zb, Y + 8.55, 260 + 7 * i + k + 3 * h, 0.5, 0.45))
    for i, p in enumerate(CISTERN_PILLARS):
        a.put(column(*p, Y, Y + CAP, 0.66, 280 + i, ornament="knot"))
    a.add("TempleFloor", floor(-13, 13, -246, -224, Y))
    a.add("Trim", ring_border(0, -235, 3.4, Y, 0.55, "chain", 40))
    a.add("Water", quad_plane((-13, Y + 0.12, -246), (26, 0, 0), (0, 0, 22), 13, 11, (0, 1, 0)), chunked=False)
    a.put([("Stone", sill(5.3, 0.13, -0.55, 298, 0.15, 1.3))], 0, Y, -224, 180)     # sills that hold the water
    a.put([("Stone", sill(5.3, 0.13, -0.55, 299, 0.15, 1.3))], 13, Y, -235, -90)
    weak_ceiling(a)


def slabs_of(seed):
    """Stones of the ceiling before C2, side by side along z: (from, to, how far they hang down)."""
    r = rng(seed)
    cuts = np.linspace(-240.08, -229.92, 11)
    cuts[1:-1] += r.uniform(-0.12, 0.12, 9)
    out = []
    for z0, z1 in zip(cuts[:-1], cuts[1:]):
        d = abs((z0 + z1) / 2 + 235.0)
        out.append((z0, z1, float(np.interp(d, [0, 1.6, 3.2, 4.0, 4.6], [1.28, 1.16, 1.0, 0.34, 0.0]))))
    return out


def weak_ceiling(a):
    """The last bay before C2: its long ceiling stones have cracked and sunk, and somebody has shored them up with timber, long ago."""
    x0, x1, top = 9.42, 13.05, Y + 8.55
    r = rng(350)
    seat = Y + 7.1                                             # under the stones, on the heads of the shores
    lines = []
    for i, (z0, z1, sag) in enumerate(slabs_of(351)):
        fallen = sag > 0.2
        split = 11.2 + r.uniform(-0.7, 0.7)
        cs = []
        for u, v, side in ((x0, split - 0.05, -1), (split + 0.05, x1, 1)):
            mx, mz = (u + v) / 2, (z0 + z1) / 2
            y = top - sag - (r.uniform(-0.05, 0.16) if fallen else 0)
            fold, lean = (-side * r.uniform(0.07, 0.13), r.uniform(-0.10, 0.10)) if fallen else (0.0, 0.0)
            under = lambda x, z, y=y, mx=mx, mz=mz, fold=fold, lean=lean: y + (x - mx) * fold + (z - mz) * lean
            c = corners_of(u, v, y, y + 1.0, z0 + 0.012, z1 - 0.012)
            c[:, 1] += (c[:, 0] - mx) * fold + (c[:, 2] - mz) * lean
            edge = np.abs(c[:, 0] - (v if side < 0 else u)) < 1e-4
            c[edge, 0] += r.uniform(-0.10, 0.10, 8)[edge]
            cs.append(c)
            if fallen:
                strips = crack(r, lambda x, z, f=under: (x, f(x, np.clip(z, z0 + 0.03, z1 - 0.03)) - 0.012, np.clip(z, z0 + 0.03, z1 - 0.03)), (split - 0.12 if side < 0 else split + 0.12), mz + r.uniform(-0.25, 0.25), math.pi if side < 0 else 0.0, min(v - u - 0.2, 1.7), 0.11, 1)
                lines += [p for p in strips if all(u + 0.05 < q[0] < v - 0.05 for q in p) and np.ptp([q[2] for q in p]) > 0.01]
        with a.at("Before" if fallen else "Always"):
            a.add("WallBlocks", hexas(np.array(cs), 0.05, 352 + i))
    with a.at("Before"):
        for k, z in enumerate(SHORES_Z):
            shore(a, z, seat, 370 + 10 * k)
        # The cracks go on down the wall beside the doorway.
        wall_face = lambda u, v: (12.945, Y + v, u)
        for z, y, head in ((-238.6, 8.2, -1.75), (-231.4, 8.3, -1.4), (-235.6, 8.4, -1.3)):
            lines += [p for p in crack(r, wall_face, z, y, head, 4.2 if abs(z + 235) > 2 else 1.3, 0.13) if abs(p[0][2] + 235) > 3.7 or p[0][1] > Y + 7.05]
        a.add("WallBlocks", crack_mesh(lines, (5.0, Y + 1.7, -235.0)), chunked=False)
        # A beam from shore to shore, bent under its load.
        p = [(SHORES_X, seat - 0.70 - 0.10 * math.sin(math.pi * t), SHORES_Z[0] - 0.5 + (SHORES_Z[1] - SHORES_Z[0] + 1.0) * t) for t in np.linspace(0, 1, 4)]
        a.add("Wood", *[beam(u, v, 0.36, 0.40, 391 + i) for i, (u, v) in enumerate(zip(p[:-1], p[1:]))])
        for i, z in enumerate((-236.0, -235.1, -234.0)):     # blocks between the beam and the stones
            a.add("Wood", beam((SHORES_X - 0.45, seat - 0.46, z), (SHORES_X + 0.45, seat - 0.44, z), 0.30, 0.22, 395 + i))
        a.add(*debris(9.6, 12.7, -237.2, -232.8, Y, 26, 398, (0.07, 0.22)))
    with a.at("After"):
        fall(a)


def shore(a, z, seat, seed):
    """One timber prop: a post on a sole plate, a head with braces under the stones, wedges driven in between."""
    x = SHORES_X
    out = z < -235
    r = rng(seed)
    a.add("Wood", beam((x - 0.95, Y + 0.13, z), (x + 0.95, Y + 0.13, z), 0.55, 0.26, seed),
          beam((x, Y + 0.24, z), (x + 0.03, seat - 0.86, z), 0.46, 0.46, seed + 1),
          beam((x - 1.45, seat - 0.30, z), (x + 1.5, seat - 0.24, z), 0.44, 0.36, seed + 2))
    for s in (-1, 1):                                         # braces from the post to the head, wedges beside the post
        a.add("Wood", beam((x + s * 0.16, seat - 1.95, z), (x + s * 1.18, seat - 0.44, z), 0.24, 0.26, seed + 4 + s),
              beam((x + s * 0.10, seat - 0.07 + 0.05 * s, z - 0.3), (x + s * 0.72, seat - 0.02, z + 0.32), 0.24, 0.13, seed + 7 + s))
    # A raking strut that keeps the whole from falling into the room.
    end = -1 if out else 1
    a.add("Wood", beam((x - 0.1, Y + 0.12, z + end * 1.35), (x, Y + 4.3, z + end * 0.2), 0.26, 0.28, seed + 10))
    iron = []
    for y in (Y + 1.2, Y + 4.9):                              # iron hoops around the cracked post
        iron.append(tube([(x - 0.26, y, z - 0.26), (x + 0.26, y, z - 0.26), (x + 0.26, y, z + 0.26), (x - 0.26, y, z + 0.26)], 0.035, 5, closed=True))
    a.add("Iron", *iron)
    a.add("WallBlocks", fragment(0.8, 0.45, 0.6, seed + 11, 2).rot(r.uniform(0, 360)).move(x + 0.75, Y + 0.12, z + end * 0.75))


def heap_height(x, z):
    """Height of the heap over the floor."""
    line = np.array(HEAP_LINE)
    h = np.interp(x, line[:, 0], line[:, 1])
    side = np.maximum(np.abs(z + 235.0) - 2.7, 0)
    return h * np.clip(1 - side / 2.3, 0, 1) ** 0.8


def fall(a):
    """The bay has come down together with its shores and closes the mouth of C2 from both sides."""
    r = rng(400)
    xs, zs = np.meshgrid(np.linspace(7.9, 15.9, 33), np.linspace(-240.2, -229.8, 40))
    p = np.stack([xs, np.zeros_like(xs), zs], -1).reshape(-1, 3)
    h = heap_height(p[:, 0], p[:, 2]) - 0.35 + 0.35 * fbm(p * 1.3, 3, 401)
    v = np.stack([p[:, 0], Y - 0.15 + np.maximum(h, 0), p[:, 2]], 1)
    i = (np.arange(39)[:, None] * 33 + np.arange(32)[None]).reshape(-1)
    f = np.concatenate([np.stack([i, i + 33, i + 34], 1), np.stack([i, i + 34, i + 1], 1)])
    a.add("Rubble", project(Mesh(v, f), 3.0))
    for i in range(170):
        s = float(r.uniform(0.55, 1.15)) if i > 34 else float(r.uniform(1.1, 1.9))
        x, z = r.uniform(8.6, 15.5), r.uniform(-239.0, -231.0) if i % 3 else r.uniform(-237.6, -232.4)
        if i >= 120:                                          # the side of the corridor
            x, z = r.uniform(13.6, 15.4), r.uniform(-238.6, -231.4)
        if x > 13:
            z = -235 + (z + 235) * 0.62
        top = float(heap_height(np.array(x), np.array(z)))
        if top < 0.25:
            continue
        if x > 14.2:
            x = min(x, 15.6 - s * 0.5)
        m = fragment(s * r.uniform(1.0, 1.6), s * r.uniform(0.55, 0.85), s * r.uniform(0.7, 1.1), 402 + i, int(r.integers(1, 4)))
        m.rot(r.uniform(0, 360), r.uniform(-32, 32), r.uniform(-32, 32))
        a.add("WallBlocks", m.move(x, Y + max(top - s * 0.28, 0.05), z))
    # What is left of the shores sticks out of it.
    for k, (p, q, w) in enumerate((((9.5, 0.3, -238.4), (11.7, 4.9, -236.7), 0.42), ((8.3, 0.25, -233.6), (11.1, 3.6, -232.6), 0.40), ((9.0, 2.0, -235.8), (12.2, 5.9, -234.2), 0.34),
                                   ((7.6, 0.2, -236.9), (9.9, 0.9, -235.2), 0.30), ((14.2, 5.0, -236.2), (15.7, 0.8, -234.6), 0.30))):
        a.add("Wood", beam((p[0], Y + p[1], p[2]), (q[0], Y + q[1], q[2]), w, w, 540 + k, roll=17 * k))
    # The wall above the doorway and the edge of the ceiling have lost their skin; dark rock shows in the hole.
    for i in range(9):
        s = r.uniform(0.5, 1.0)
        a.add("WallBlocks", fragment(s * 1.5, s * 0.8, s, 560 + i, 2).rot(r.uniform(0, 360), r.uniform(-25, 25), r.uniform(-25, 25)).move(r.uniform(9.7, 12.8), Y + 9.0 + r.uniform(-0.1, 0.3), -235 + r.uniform(-3.8, 3.8)))


def bones(a, x0, x1, z0, z1):
    """Ossuary: walls full of niches, in every niche a wall of bones and a row of skulls."""
    doors = {"W": [(-235.0, 5.0, 3.6, 2.35, 1.05)], "N": [(34.0, 5.0, 3.6, 2.35, 1.05)]}
    spots = {"N": [28.6, 39.4], "S": [28.9, 31.45, 34.0, 36.55, 39.1], "W": [-240.4, -229.6], "E": [-239.9, -237.45, -235.0, -232.55, -230.1]}
    rows = (0.75, 2.5, 4.25)
    holes = {k: [(c, 1.75, y + 1.15, y, False, 0.08) for c in v for y in rows] for k, v in spots.items()}
    chamber(a, x0, x1, z0, z1, 9, doors, 400, holes=holes, base=False)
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
            a.put(pilaster(x, 0, 7.05, 0.9, 0.28, 420 + int(x)), *put)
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
    after_bake(a, lambda a: blacken_cracks(a, "Before"))
    a.put(dark_tube(-2.75, 2.75, [(-190.9, -31.8, -22.9), (-197.7, -35.8, -26.9)]))
    a.put(dark_box(-7, 7, -35.6, -24, -208.35, -197.65, S=[(-2.75, 2.75, -35.6, -26.6)], N=[(-3.35, 3.35, -34.6, -26.7)]))
    a.put(dark_box(-3.35, 3.35, -34.6, -26.7, -223.65, -208.35, S=[], N=[]))
    a.put(dark_box(-14.1, 13.35, -35.6, -23.9, -247, -223.65, S=[(-3.35, 3.35, -34.6, -26.7)], E=[(-238.35, -231.65, -34.6, -26.7)]))
    a.put(dark_box(13.35, 26.2, -34.6, -26.7, -238.35, -231.65, W=[], E=[]))
    a.put(dark_box(26.2, 42.2, -35.6, -23.9, -243, -227, W=[(-238.35, -231.65, -34.6, -26.7)], N=[(30.6, 37.4, -35.6, -26.7)]))
    a.put(dark_box(30.6, 37.4, -37.6, -26.7, -268.4, -243, S=[], N=[(31.3, 36.7, -37.6, -30.0)]))
    a.put(dark_tube(31.3, 36.7, [(-268.4, -37.7, -30.0), (-269.5, -37.7, -30.0)]))
    # Stair from the far gate, whose ring reaches to z -190.85.
    a.add("Stone", steps(4.0, 22, 8.0 / 22, 4.0 / 22, 10, side=0.15).rot(180).move(0, -30, -190))
    descent(a, (0, -30.425, -190.85), 0, 4.0, 6.3, 3.15, (6.13, 2.7), 1.7, 11, rail=1.05)
    # U1
    chamber(a, -6, 6, -208, -198, 9, {"S": [(0, 4.0, 3.9, 1.95, 1.0)], "N": [(0, 5.0, 3.6, 2.35, 1.05)]}, 20)
    a.add("TempleFloor", floor(-6, 6, -208, -198, Y))
    a.add("Trim", border(-6, 6, -208, -198, Y, 0.45, "chain", 0.5), ring_border(0, -203, 2.4, Y, 0.45, "knot", 36))
    for i, (put, x) in enumerate((((-6, Y, -198, 90), 5.0), ((6, Y, -208, -90), 5.0))):
        for k in (-3.6, 3.6):
            a.put(pilaster(x + k, 0, 7.05, 0.9, 0.3, 30 + i), *put)
    for i in range(2):
        for k in range(2):
            a.put(coffer(-6 + 6 * i, 6 * i, -208 + 5 * k, -203 + 5 * k, Y + 8.5, 35 + 2 * i + k, 0.5, 0.55))
    # C1, from ring to ring.
    corridor(a, (0, Y, -208.91), 0, 5.0, 14.18, 3.9, 2.25, 50, recess=RECESS)
    a.put([("Stone", sill(5.3, 0.0, -0.9, 51))], 0, Y, -208)
    a.add("TempleFloor", floor(-2.75, 2.75, -223.45, -208.9, Y))
    a.add("Trim", border(-2.5, 2.5, -223.3, -209.1, Y, 0.4, "knot", 0.35))
    cistern(a)
    # C2 runs along X.
    corridor(a, (13.91, Y, -235), -90, 5.0, 12.18, 3.9, 2.25, 80, recess=RECESS)
    a.put([("Stone", sill(5.3, 0.0, -0.9, 81))], 27, Y, -235, 90)
    a.add("TempleFloor", floor(13.55, 26.1, -237.75, -232.25, Y))
    a.add("Trim", border(13.7, 26.0, -237.5, -232.5, Y, 0.4, "knot", 0.35))
    a.add("TempleFloor", floor(27, 41, -242, -228, Y))
    a.add("Trim", border(27, 41, -242, -228, Y, 0.5, "chain", 0.9), ring_border(34, -235, 3.0, Y, 0.5, "rosette", 40))
    bones(a, 27, 41, -242, -228)
    # C3, the stair and the way into the chamber.
    corridor(a, (34, Y, -242.91), 0, 5.0, 19.09, 3.9, 2.25, 100, recess=RECESS)
    a.put([("Stone", sill(5.3, 0.0, -0.9, 101))], 34, Y, -242)
    a.add("TempleFloor", floor(31.25, 36.75, -262, -242.9, Y))
    a.add("Trim", border(31.5, 36.5, -261.6, -243.2, Y, 0.4, "knot", 0.35))
    # The edge of the floor above the first step, which lies lower.
    a.add("Stone", stone(31.4, 36.6, Y - 0.34, Y - 0.006, -262.0, -261.6, 0.02, 0, 135), steps(5.0, 11, 6.0 / 11, 2.0 / 11, 130, side=0.2).rot(180).move(34, Y, -262))
    descent(a, (34, Y, -262), 0, 5.0, 6.0, 2.0, (6.33, 6.33), 2.43, 120, recess=RECESS, rail=1.0)
    end = (34, Y - 2, -268, 0)
    a.put(wall(-2.72, 2.72, 0, 8.7, 131, holes=[door_hole(0, 4.0, 3.4, 1.8, 0.55)]), *end)
    a.put(doorway(4.0, 3.4, 1.8, 0.9, 132, 0.55, trim=0), *end)
    a.put([("WallBlocks", reveal(4.0, 3.4, 1.8, -0.75, -1.5, 133))], *end)
    a.add("TempleFloor", floor(31.85, 36.15, -269.2, -268, Y - 2))
    a.put([("Stone", sill(4.25, -1.05, -2.0, 134))], *end)

    def facing(p):
        x, _, z = p
        if z > -198:
            return (90, 0.59)
        for edge, yaw in ((x > 40, -90), (abs(x - 27.55) < 0.1, 90), (abs(x - 32.05) < 0.1, 90), (abs(x - 35.95) < 0.1, -90), (abs(z + 237.05) < 0.1, 0), (abs(z + 245.45) < 0.1, 0),
                          (abs(z + 224.55) < 0.1, 180), (abs(z + 232.95) < 0.1, 180), (abs(x + 12.45) < 0.1, 90), (abs(x - 12.45) < 0.1, -90), (x < 0, 90)):
            if edge:
                return (yaw, 0.45 + RECESS if (x > 31 and z < -243) or z in (-237.05, -232.95) or abs(x) == 2.05 else 0.55)
        return (-90, 0.45 + RECESS)

    fires(a, facing, 0.5)
    a.parts = [(state, WET.get(name, name), m, chunked) for state, name, m, chunked in a.parts]
