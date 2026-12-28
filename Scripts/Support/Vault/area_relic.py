"""Relic chamber: round, center (34, -36, -290), radius 20, dome up to -10."""
from vault_rooms import *
from vault_layout import *
from vault_sculpt import founder

NAME = "RelicChamber"
MATERIALS = {"WallBlocks": "RelicBlocks", "Stone": "RelicStone"}
SIDES = 96
WALL_TOP = -24.0
PASSAGE_TOP = -31.0


def ring_sector(r0, r1, a0, a1, y0, y1, n):
    out = []
    for i in range(n):
        b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        out.append(prism([compass(b0, r0), compass(b1, r0), compass(b1, r1), compass(b0, r1)], y1, y0))
    return out


def layout(a):
    cx, cy, cz = RELIC
    a.solid("Floor", prism(ngon(cx, cz, 20.6, 48), cy, cy - 1.2))
    # Dais: three round steps, 5 m radius at the top, a cone in the collision.
    n = 32
    low = [compass(360 * i / n, 6.8) for i in range(n)]
    high = [compass(360 * i / n, 5.0) for i in range(n)]
    polys = [[(p[0], cy + 1, p[1]) for p in high[::-1]]]
    for i in range(n):
        j = (i + 1) % n
        polys.append([(low[j][0], cy, low[j][1]), (low[i][0], cy, low[i][1]), (high[i][0], cy + 1, high[i][1]), (high[j][0], cy + 1, high[j][1])])
    polys.append([(p[0], cy - 0.2, p[1]) for p in low])
    m = soup(polys)
    if m.n[0][1] < 0:
        m.f = m.f[:, ::-1]
    a.solid("Dais", m)
    a.solid_box("Dais", cx - 1.1, cx + 1.1, cy + 0.8, cy + 2.0, cz - 0.7, cz + 0.7)
    # Wall ring with the entrance (180) and the four passages open.
    half = math.degrees(math.asin(2.0 / 20.0))
    openings = sorted([(ang, half) for _, ang in ALCOVES] + [(180.0, half)])
    at = openings[-1][0] + half - 360
    for ang, h in openings:
        a.solid("Walls", *ring_sector(20.0, 21.4, at, ang - h, cy - 1.2, WALL_TOP, max(2, int((ang - h - at) / 4))))
        a.solid("Walls", *ring_sector(20.0, 21.4, ang - h, ang + h, PASSAGE_TOP if ang != 180 else -30.8, WALL_TOP, 3))
        at = ang + h
    # The dome.
    steps = [(20.0, WALL_TOP), (19.0, -19.5), (16.0, -15.2), (11.0, -12.0), (5.5, -10.4)]
    for (r0, y0), (r1, y1) in zip(steps[:-1], steps[1:]):
        for i in range(32):
            b0, b1 = 360 * i / 32, 360 * (i + 1) / 32
            p, q = compass(b0, r0), compass(b1, r0)
            u, w = compass(b0, r1), compass(b1, r1)
            P, Q = compass(b0, r0 + 1.4), compass(b1, r0 + 1.4)
            U, V = compass(b0, r1 + 1.0), compass(b1, r1 + 1.0)
            a.solid("Walls", soup([[(p[0], y0, p[1]), (u[0], y1, u[1]), (w[0], y1, w[1]), (q[0], y0, q[1])][::-1],
                                   [(P[0], y0, P[1]), (U[0], y1 + 1, U[1]), (V[0], y1 + 1, V[1]), (Q[0], y0, Q[1])]]))
    a.solid("Walls", prism(ngon(cx, cz, 6.5, 24), -9.4, -10.4))
    # Statue of the founder on his plinth at the north wall.
    x, z = compass(0, 16.6)
    a.solid("Statue", box(x - 3.4, x + 3.4, cy, cy + 1.6, z - 2.6, z + 2.6), prism(ngon(x, z, 2.3), cy + 12.5, cy + 1.6))
    # The passages: 4 wide, 6 deep, dark at the end.
    for i, (name, ang) in enumerate(ALCOVES):
        d = np.array([math.sin(math.radians(ang)), -math.cos(math.radians(ang))])
        s = np.array([-d[1], d[0]])
        c = np.array([cx, cz])

        def P(r, w):
            p = c + d * r + s * w
            return (p[0], p[1])

        a.solid("Floor", prism([P(19.8, -2), P(19.8, 2), P(26, 2), P(26, -2)], cy, cy - 1.2))
        a.solid("Walls", prism([P(20.2, 2), P(20.2, 3), P(27, 3), P(27, 2)], PASSAGE_TOP, cy - 1.2), prism([P(20.2, -2), P(20.2, -3), P(27, -3), P(27, -2)], PASSAGE_TOP, cy - 1.2),
                prism([P(26, -3), P(26, 3), P(27, 3), P(27, -3)], PASSAGE_TOP, cy - 1.2), prism([P(20.2, -3), P(20.2, 3), P(27, 3), P(27, -3)], PASSAGE_TOP + 1, PASSAGE_TOP))
        p = P(20.45, 0)
        a.marker(f"Grate_{i + 1}", (p[0], cy, p[1]), -ang)   # local +Z looks into the chamber
    a.marker("Wellstone", (cx, cy + 2.62, cz))
    torches = []
    for ang in (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5):
        x, z = compass(ang, 19.45)
        torches.append((x, cy + 3.6, z))
    a.marks("Torch", torches, 71)
    a.marks("Brazier", [(*(lambda p: (p[0], cy + 1.45, p[1]))(compass(ang, 17.6)),) for ang in (135.0, 225.0)] +
            [(*(lambda p: (p[0], cy + 1.45, p[1]))(compass(ang, 15.5)),) for ang in (18.0, 342.0)], 71)
    with a.at("After"):
        a.marks("Fall", [(cx + 4, -11.6, cz + 9), (cx - 9, -13.0, cz + 2), (cx + 9, -13.0, cz - 5), (cx - 3, -11.0, cz - 8)], 71)


CX, CY, CZ = RELIC
ROUND = 2 * math.pi * RELIC_RADIUS          # length of the wall when it is laid flat
AT = lambda angle: angle / 360.0 * ROUND    # compass angle -> place along the flat wall
CENTER = (CX, CY, CZ)


def dome_point(angle, t, inset=0.0):
    """Inside of the dome: t 0 at the wall, 1 at the crown."""
    g = t * math.pi / 2
    r = 20.0 * math.cos(g) ** 0.92
    y = WALL_TOP + 13.4 * math.sin(g) ** 0.95
    n = np.array([math.cos(g) * 0.8, math.sin(g)])
    n /= np.linalg.norm(n)
    r, y = r - inset * n[0], y - inset * n[1]
    x, z = compass(angle, r)
    return x, y, z


def dome_height(x, z):
    """How high the dome is over places on the floor, in the middle of its stones."""
    far = np.minimum(np.hypot(x - CX, z - CZ) / 20.2, 1.0)
    return WALL_TOP + 0.15 + 13.4 * np.sin(np.arccos(far ** (1 / 0.92))) ** 0.95


def dome(a):
    r = rng(500)
    rows = 11
    ts = [0.0] + [((i + 1) / rows) ** 0.98 * 0.90 for i in range(rows)]
    holes = DOME_HOLES
    for i in range(rows):
        t0, t1 = ts[i], ts[i + 1]
        radius = 20.0 * math.cos((t0 + t1) / 2 * math.pi / 2)
        n = max(16, int(round(2 * math.pi * radius / 2.3 / 8)) * 8)
        turn = 0.5 if i % 2 else 0.0
        whole, loose = [], []
        for k in range(n):
            b0, b1 = 360 * (k + turn) / n + 0.05, 360 * (k + 1 + turn) / n - 0.05
            c = []
            j = r.uniform(-0.03, 0.05)
            for q in range(8):
                ang = b1 if q & 1 else b0
                t = t1 - 0.0004 if q & 2 else t0 + 0.0004
                c.append(dome_point(ang, t, j if q & 4 else -0.6))
            mid = (b0 + b1) / 2 % 360
            gone = any(abs((mid - h[0] + 180) % 360 - 180) * math.cos((t0 + t1) / 2 * 1.57) < 7.5 and abs((t0 + t1) / 2 - h[1]) < 0.09 for h in holes)
            (loose if gone else whole).append(c)
        a.add("WallBlocks", hexas(np.array(whole), 0.07, 510 + i, skip=(BACK,)))
        if loose:
            with a.at("Before"):
                a.add("WallBlocks", hexas(np.array(loose), 0.07, 530 + i, skip=(BACK,)))
    with a.at("After"):
        for i, (ang, t) in enumerate(holes):
            a.put(chimney(*dome_point(ang, t, -0.3), 4.0, 5.5, 550 + i, dome_height))
    # Eight ribs from the piers to the crown, with gold on them.
    for k in range(8):
        ang = 22.5 + 45 * k
        cs = []
        m = 13
        for i in range(m):
            t0, t1 = 0.91 * i / m, 0.91 * (i + 1) / m
            c = []
            for q in range(8):
                t = t1 - 0.0008 if q & 2 else t0 + 0.0008
                r0 = 20.0 * math.cos(t * 1.57) ** 0.92
                half = 0.85 * (1 - 0.35 * t)
                b = ang + math.degrees(half / max(r0, 2.0)) * (1 if q & 1 else -1)
                c.append(dome_point(b, t, 0.55 if q & 4 else -0.2))
            cs.append(c)
        a.add("WallBlocks", hexas(np.array(cs), 0.08, 560 + k, skip=(BACK,)))
        ts2 = np.linspace(0.005, 0.90, 26)
        path = np.array([dome_point(ang, t, 0.56) for t in ts2])
        rad = math.radians(ang)
        out = np.array([dome_point(ang, t, 0.8) for t in ts2]) - path
        out /= np.linalg.norm(out, axis=1, keepdims=True)
        side = np.tile([math.cos(rad), 0, math.sin(rad)], (26, 1))
        v0, v1, aspect = TRIM["chain"]
        ups = side
        a.add("Trim", sweep([(0.03, 0.34), (0.03, 0.17), (0.03, 0.0), (0.03, -0.17), (0.03, -0.34)], path, out, ups, v=(v0, v1), repeat=0.68 * aspect))
    # Bands of ornament around the dome, and golden stars between them.
    for t, h, name in ((0.235, 0.75, "knot"), (0.56, 0.62, "chain")):
        ring = np.array([dome_point(360 * i / 96, t, 0.06) for i in range(97)])
        out = np.array([dome_point(360 * i / 96, t, 0.5) for i in range(97)]) - ring
        out /= np.linalg.norm(out, axis=1, keepdims=True)
        up = np.array([dome_point(360 * i / 96, t + 0.02, 0.06) for i in range(97)]) - ring
        up /= np.linalg.norm(up, axis=1, keepdims=True)
        v0, v1, aspect = TRIM[name]
        whole = np.linalg.norm(np.diff(ring, axis=0), axis=1).sum()
        a.add("Trim", sweep([(0.0, h / 2), (0.16, h / 2 - 0.05), (0.16, 0.0), (0.16, -h / 2 + 0.05), (0.0, -h / 2)], ring, out, up, v=(v0, v1), repeat=whole / round(whole / (h * aspect))))
    for row, (t, n, s) in enumerate(((0.10, 40, 0.34), (0.17, 40, 0.24), (0.32, 32, 0.36), (0.41, 32, 0.24), (0.48, 24, 0.32), (0.65, 16, 0.32), (0.75, 16, 0.24))):
        for k in range(n):
            ang = 360 * (k + (0.5 if row % 2 else 0.25) + 0.12 * r.uniform(-1, 1)) / n
            if abs((ang - 22.5 + 22.5) % 45 - 22.5) * math.cos(t * 1.57) < 4.5:
                continue                                      # the ribs run there
            p, q = np.array(dome_point(ang, t, 0.02)), np.array(dome_point(ang, t, 0.6))
            n_ = (q - p) / np.linalg.norm(q - p)
            star = project(soup([np.array(f) for f in star_faces(s)]).rotate(frame(n_)), 1.0).mask(1.0).move(*p)
            # They fall with the stones that carry them.
            if any(abs((ang - h[0] + 180) % 360 - 180) * math.cos(t * 1.57) < 11 and abs(t - h[1]) < 0.15 for h in DOME_HOLES):
                with a.at("Before"):
                    a.add("Star", star)
            else:
                a.add("Star", star)
    # The crown: rings of stone and a golden sun.
    y = dome_point(0, 0.90)[1]
    rr = 20.0 * math.cos(0.90 * 1.57) ** 0.92
    a.add("Trim", lathe_trim([(rr + 0.5, 0.35), (rr + 0.2, -0.15), (rr - 0.35, -0.25), (rr - 0.7, 0.1)], "chain", 48, x=CX, z=CZ, y=y))
    under = disc(CX, CZ, rr, 0.0, 5, 32, 4.0)
    under.v[:, 1] = -(y + 0.55)
    a.add("Stone", under.scale(1, -1, 1))
    rays = []
    for k in range(16):
        g = k * math.pi / 8
        long = rr * (0.92 if k % 2 == 0 else 0.62)
        rays.append(soup(polyhedron([((0, 0, 1), long), ((0, 0, -1), -0.5), ((1, 0, 0.13 * (1 if k % 2 else 0.8)), 0.16 + 0.05), ((-1, 0, 0.13), 0.21), ((0.7, -1, 0), 0.16), ((-0.7, -1, 0), 0.16), ((0, 1, 0), 0.1)], 4)).rot(math.degrees(g)))
    sun = merge(rays + [ball_mesh(0.95, 0.42)])
    sun = project(harden(sun, 35), 2.0)
    a.add("Star", sun.mask(0.6).move(CX, y + 0.35, CZ))


def star_faces(s):
    """Eight pointed star as a flat pyramid that looks along +Z."""
    rim = [(s * (1.0 if k % 2 == 0 else 0.40) * math.cos(k * math.pi / 8), s * (1.0 if k % 2 == 0 else 0.40) * math.sin(k * math.pi / 8), 0.0) for k in range(16)]
    return [[rim[k], rim[(k + 1) % 16], (0.0, 0.0, s * 0.30)] for k in range(16)]


def ball_mesh(r, h):
    a = np.linspace(90, -90, 9)
    return lathe([(max(r * math.cos(math.radians(t)), 0.001), h * math.sin(math.radians(t))) for t in a], 28)


def ring_wall(a):
    """The wall, laid flat and bent: eight bays with piers between them."""
    bend_to = lambda parts: bend(parts, RELIC_RADIUS, CENTER)
    high = WALL_TOP - CY
    doors = {ang: (4.0, 3.2, 1.8) for _, ang in ALCOVES}
    doors[180.0] = (4.0, 3.4, 1.8)
    holes = [Hole(AT(ang), w, s, 0, True, 0.28, r) for ang, (w, s, r) in sorted(doors.items())]
    holes += [Hole(AT(ang), 4.4, 5.2, 1.0, True, 0.3) for ang in (135.0, 225.0)]
    a.put(bend_to(wall(0, ROUND, 0, high, 10, holes=holes, course=0.92, width=(1.2, 2.1), back=False)))
    a.put(bend_to([("WallBlocks", backing_ring(high, holes))]))
    for i, (ang, (w, s, r)) in enumerate(sorted(doors.items())):
        x = AT(ang)
        a.put(bend_to([("WallBlocks", arch(w, s, 0.75, 1.45, 0, 20 + i, out=0.22, rise=r).move(x, 0, 0)),
                       ("Trim", archivolt(w + 1.62, s, 0.5, "chain", 0.08, 0.10, base=0.0, rise=r + 0.81).move(x, 0, 0))]))
        # over every way in a gold sun in a frame
        a.put(bend_to([("Trim", rosette_wall(x, 8.05, 0.06, 1.5)), ("Trim", frame_rect(x - 0.85, x + 0.85, 7.2, 8.9, 0.24, "knot", 0.03, 0.08, 0.5))]))
    for i, ang in enumerate((135.0, 225.0)):
        x = AT(ang)
        r = 2.2
        back = wall(x - r - 0.05, x + r + 0.05, 1.0, 7.5, 40 + i, 0.8, depth=0.05, back=False)
        a.put(bend_to([("WallBlocks", arch(4.4, 5.2, 0.65, 1.1, 1.0, 42 + i, out=0.18).move(x, 0, 0)), *[(m, g.move(0, 0, -0.75)) for m, g in back],
                       ("WallBlocks", blocks_along(5.2, 0.62, 1.0, -0.8, 0.32, 0, 1.5, 44 + i).move(x - 2.6, 0, 0))]))
        p = compass(ang, 19.62)
        a.put(banner(2.7, 5.0, 46 + i), p[0], CY + 6.9, p[1], -ang)
    for k in range(8):
        x = AT(22.5 + 45 * k)
        a.put(bend_to(pilaster(x, 0, high - 0.2, 1.7, 0.2, 50 + k)))
    full = [(x, 0.0) for x in np.linspace(0, ROUND, 91)]
    a.put(bend_to([("Trim", band(full, 9.4, 0.75, "chain", seed=1)), ("Trim", cornice(full, high - 0.65, 1.1, seed=2))]))
    # the base runs between the openings
    ends = []
    for ang, (w, *_) in sorted(doors.items()):
        ends += [AT(ang) - w / 2 - 0.8, AT(ang) + w / 2 + 0.8]
    ends = [0.0] + ends + [ROUND]
    for u, v in zip(ends[::2], ends[1::2]):
        n = max(2, int((v - u) / 1.2))
        a.put(bend_to([("Trim", run([(x, 0.0) for x in np.linspace(u, v, n)], 0, p_base(0.7), "roll", seed=3))]))


def backing_ring(high, holes):
    """Mortar behind the bent wall, in narrow strips so that it follows the curve."""
    out = []
    n = 84
    for i in range(n):
        x0, x1 = ROUND * i / n, ROUND * (i + 1) / n
        out.append(backing(x0, x1, 0, high, -0.27, [h for h in holes if h.x - h.w < x1 and h.x + h.w > x0]))
    return merge(out)


def floor_art(a):
    a.add("TempleFloor", disc(CX, CZ, 20.3, CY))
    a.add("Trim", ring_border(CX, CZ, 19.5, CY, 0.9, "chain", 120), ring_border(CX, CZ, 13.4, CY, 0.6, "knot", 90), ring_border(CX, CZ, 8.3, CY, 0.7, "rosette", 64))
    # Gold lines from the piers and the ways in to the altar.
    for k in range(16):
        ang = k * 22.5
        wide = 0.16 if k % 2 else 0.24
        far = 18.55
        c = [compass(ang, q) for q in np.linspace(7.65, far, 12)]
        rad = math.radians(ang)
        s = np.array([math.cos(rad), 0, math.sin(rad)]) * wide / 2
        v = []
        for x, z in c:
            v += [np.array([x, CY + 0.016, z]) - s, np.array([x, CY + 0.016, z]) + s]
        f = []
        for i in range(11):
            f += [(2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1)]
        m = Mesh(np.array(v), np.array(f), np.tile([0, 1, 0], (24, 1)), np.array([[j % 2 * 0.1 + 0.37 * k, i * 0.4] for i in range(12) for j in range(2)]))
        t = m.v[m.f[0]]
        if np.cross(t[1] - t[0], t[2] - t[0])[1] < 0:
            m.f = m.f[:, ::-1]
        a.add("Gold", m)
        x, z = compass(ang, 10.85)
        if k % 2 == 0:
            a.add("Gold", ring_flat(x, z, 0.72, 0.52, CY + 0.018))


def ring_flat(x, z, r, inner, y, n=28):
    m = disc(x, z, r, y, 1, n, 1.5, inner)
    return m


def dais(a):
    for i, (r1, r0, y) in enumerate(((6.5, 5.2, 0.333), (5.9, 4.6, 0.667), (5.3, 4.25, 1.0))):
        a.add("Stone", ring_blocks(CX, CZ, r0, r1, CY - 0.1, CY + y, 28 - 3 * i, 70 + i, 0.06))
        a.add("Gold", tube([(CX + (r1 + 0.012) * math.cos(t), CY + y - 0.13, CZ + (r1 + 0.012) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 73)[:-1]], 0.032, 5, closed=True))
    a.add("TempleFloor", disc(CX, CZ, 3.54, CY + 1.0, 6, 48), disc(CX, CZ, 4.3, CY + 1.0, 1, 48, inner=3.54))
    a.add("Trim", ring_border(CX, CZ, 4.15, CY + 1.0, 0.6, "chain", 56))
    # The altar, waist high.
    y = CY + 1.0
    a.add("WallBlocks", stone(CX - 1.1, CX + 1.1, y - 0.05, y + 0.18, CZ - 0.7, CZ + 0.7, 0.05, 0, 80))
    box_ = lambda hx, hz: [(CX - hx, CZ + hz), (CX + hx, CZ + hz), (CX + hx, CZ - hz), (CX - hx, CZ - hz)]
    a.add("Trim", run(box_(0.88, 0.5), y + 0.18, [(0.0, 0.62), (0.0, 0.42), (0.0, 0.2), (0.0, 0.0)], "chain", height=0.62, closed=True))
    a.add("Trim", run(box_(0.88, 0.5), y + 0.16, [(0.0, 0.12), (0.05, 0.11), (0.12, 0.04), (0.14, 0.0), (0, 0)], "fillet", closed=True), run(box_(0.88, 0.5), y + 0.70, [(0.0, 0.12), (0.16, 0.12), (0.12, 0.05), (0.03, 0.0), (0, 0)], "fillet", closed=True))
    a.add("Stone", stone(CX - 1.1, CX + 1.1, y + 0.80, y + 1.0, CZ - 0.7, CZ + 0.7, 0.045, 0, 81, uv="plain", scale=3.0))
    cs = [corners_of(CX + sx * 0.92 - 0.12, CX + sx * 0.92 + 0.12, y + 0.15, y + 0.82, CZ + sz * 0.53 - 0.12, CZ + sz * 0.53 + 0.12) for sx in (-1, 1) for sz in (-1, 1)]
    a.add("Stone", hexas(np.array(cs), 0.04, 82, uv="plain", scale=2.0))
    # Golden claws that hold the stone (its middle is 0.62 over the altar).
    top = y + 1.0
    a.add("Gold", lathe([(0.02, 0.10), (0.30, 0.08), (0.36, 0.04), (0.40, 0.0)], 28, repeat=1.0, x=CX, y=top, z=CZ),
          lathe([(0.10, 0.34), (0.13, 0.30), (0.09, 0.22), (0.14, 0.12), (0.22, 0.05)], 20, repeat=0.8, x=CX, y=top, z=CZ))
    for k in range(5):
        g = k * 2 * math.pi / 5 + 0.3
        p = [(0.10, 0.22), (0.24, 0.30), (0.27, 0.46), (0.215, 0.60), (0.19, 0.66)]
        a.add("Gold", tube(smooth_path([(CX + q * math.cos(g), top + h, CZ + q * math.sin(g)) for q, h in p], 3), np.linspace(0.042, 0.010, 13), 7))


def throne(a):
    """Orvane on his plinth, and the steps before him."""
    x, z = compass(0, 16.6)
    a.put(platform(x, CY + 1.6, z, 3.4, 2.6, CY - 0.1, 90, rows=1, trim="chain"))
    a.add("WallBlocks", blocks_along(7.3, -0.1, 0.42, -0.2, 0.28, 0, 1.5, 91).move(x - 3.65, CY, z + 2.6))
    a.add("Trim", rosette_wall(x, CY + 0.72, z + 2.67, 0.7))
    a.put([(m, g.scale(1.03)) for m, g in founder()], x, CY + 1.55, z - 0.3)
    # Broken chain across the plinth.
    a.add("Iron", chain(smooth_path([(x - 3.0, CY + 1.72, z + 2.2), (x - 1.8, CY + 1.72, z + 2.4), (x - 1.2, CY + 1.70, z + 2.6), (x - 1.0, CY + 1.0, z + 2.85), (x - 0.9, CY + 0.52, z + 2.95)], 5), 0.44, 0.28, 0.055))
    a.add("Iron", chain(smooth_path([(x + 2.9, CY + 1.72, z + 2.1), (x + 1.9, CY + 1.72, z + 2.45), (x + 1.4, CY + 1.0, z + 2.85), (x + 1.7, CY + 0.52, z + 2.95), (x + 2.6, CY + 0.06, z + 3.6)], 5), 0.44, 0.28, 0.055))


DOME_HOLES = ((38, 0.42), (212, 0.55), (300, 0.36))       # compass angle, height on the curve of the dome


def hidden(a):
    """Dark stone behind wall, dome and passages, so that no joint lets the sky in; open where the dome has its holes."""
    back = 0.9
    r = 20.0 + back * 1.0
    ways = [ang for _, ang in ALCOVES] + [180.0]
    always, before = [], []
    n = 120
    around = [360 * i / n for i in range(n + 1)]
    ts = np.linspace(0, 0.97, 23)
    at = [np.array(dome_point(ang, t, -0.35)) for ang, t in DOME_HOLES]
    for b0, b1 in zip(around[:-1], around[1:]):
        mid = (b0 + b1) / 2
        low = [(CY - 1.4, -30.1), (-30.1, dome_point(0, 0, -back)[1])]
        if any(abs((mid - w + 180) % 360 - 180) < 6.5 for w in ways):
            low = low[1:]
        p, q = compass(b0, r), compass(b1, r)
        for y0, y1 in low:
            always.append([(p[0], y0, p[1]), (p[0], y1, p[1]), (q[0], y1, q[1]), (q[0], y0, q[1])])
        for t0, t1 in zip(ts[:-1], ts[1:]):
            c = np.array([dome_point(b0, t0, -back), dome_point(b0, t1, -back), dome_point(b1, t1, -back), dome_point(b1, t0, -back)])
            near = min(np.linalg.norm(c.mean(0) - h) for h in at) < 2.9
            (before if near else always).append(c)
    top = [dome_point(b, 0.965, -back) for b in around[:-1]]
    always.append(top)
    always.append([(x, CY - 1.4, z) for x, z in (compass(b, r) for b in around[:-1])][::-1])
    for state, polys in (("Always", always), ("Before", before)):
        m = soup(polys)
        look = np.array([CX, CY + 5, CZ]) - m.v[m.f].mean(1)
        t = m.v[m.f]
        flip = (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * look).sum(1) < 0
        m.f[flip] = m.f[flip][:, ::-1]
        wrong = (m.n[m.f[:, 0]] * look).sum(1) < 0
        m.n[np.unique(m.f[wrong])] *= -1
        m = project(m, 4.0)
        if state == "Always":
            a.add("Rock", m)
        else:
            with a.at(state):
                a.add("Rock", m)
    for _, ang in ALCOVES:
        a.put(dark_box(-2.75, 2.75, -0.9, 5.9, -27.0, -20.6, S=[]), CX, CY, CZ, -ang)


def passages(a):
    for i, (name, ang) in enumerate(ALCOVES):
        x, z = compass(ang, 21.2)
        at = (x, CY, z, -ang)
        for side in (-1, 1):
            a.put(wall(0, 5.2, 0, 3.4, 100 + 4 * i + side, course=0.8), *on(at, side * 2.0, 0, 0.0 if side < 0 else -5.2, 90 if side < 0 else -90))
        a.put(barrel(4.0, 5.2, 3.2, 1.8, 120 + i, 0.4, 0.0, 1.0), *at)
        x, z = compass(ang, 20.0)
        m = floor(-2, 2, -6.6, 0.4, 0)
        a.put([("TempleFloor", m)], x, CY, z, -ang)

        def p(s, t):
            return np.stack([-2.6 + 5.2 * s, -0.4 + 6 * t, np.full_like(s, -5.0)], 1)
        x, z = compass(ang, 21.2)
        rock = rock_sheet(p, 9, 10, lambda s, t: np.tile([0, 0, 1], (len(s), 1)), 0.9, 1.8, 130 + i)
        a.put([("Rock", rock)], x, CY, z, -ang)


def build(a):
    hidden(a)
    floor_art(a)
    ring_wall(a)
    dome(a)
    dais(a)
    throne(a)
    passages(a)

    def facing(p):
        ang = math.degrees(math.atan2(p[0] - CX, -(p[2] - CZ)))
        return (-ang, 0.35)

    fires(a, facing)
    with a.at("After"):
        r = rng(200)
        keep = lambda x, z: math.hypot(x - CX, z - CZ) > 19 or math.hypot(x - CX, z - CZ) < 7.2
        a.add(*debris(CX - 18, CX + 18, CZ - 18, CZ + 18, CY, 150, 201, (0.08, 0.26), free=keep))
        for i, ang in enumerate((65, 112, 248, 157)):       # what fell from the dome lies at the piers
            x, z = compass(ang, 18.9)
            a.add("WallBlocks", *rubble(x - 1.0, x + 1.0, z - 1.0, z + 1.0, CY, CY + 0.8, 210 + i, 8, (0.45, 1.0)))
            a.add("Rubble", mound(x - 1.5, x + 1.5, z - 1.5, z + 1.5, CY, 0.4, 215 + i, 10))
