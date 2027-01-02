"""Relic chamber: round, center (34, -36, -290), radius 20, dome up to -10. Five shafts open into the dome, and beside the
founder a workmen's door leads out of the back of the temple."""
from vault_rooms import *
from vault_layout import *
from vault_kit import _unit
from vault_sculpt import founder

NAME = "RelicChamber"
MATERIALS = {"WallBlocks": "RelicBlocks", "Stone": "RelicStone"}
SIDES = 96
WALL_TOP = -24.0
PASSAGE_TOP = -31.0
DOOR = (3.0, 3.0, 0.9)          # the workmen's door: width, jambs, rise of its flat arch
# What the shaking has brought down: places in the dome, and the heaps below them (compass angle, distance).
LOOSE = (75.0, 104.0, 151.0, 211.0, 256.0, 333.0)
HEAPS = ((67.5, 18.2), (112.5, 18.0), (155.0, 17.6), (205.0, 17.6), (248.0, 18.2), (337.0, 17.9))


def ring_sector(r0, r1, a0, a1, y0, y1, n):
    out = []
    for i in range(n):
        b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        out.append(prism([compass(b0, r0), compass(b1, r0), compass(b1, r1), compass(b0, r1)], y1, y0))
    return out


def rotated(angle, r0, r1, w0, w1, y0, y1):
    """Upright block at a compass angle: from r0 to r1 away from the middle, w0 to w1 across (to the east of north)."""
    t = math.radians(angle)
    d, s = np.array([math.sin(t), -math.cos(t)]), np.array([math.cos(t), math.sin(t)])
    return prism([tuple(np.array([CX, CZ]) + d * r + s * w) for r, w in ((r0, w0), (r0, w1), (r1, w1), (r1, w0))], y1, y0)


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
    openings = sorted([(ang, half, PASSAGE_TOP) for _, ang in ALCOVES] + [(180.0, half, -30.8), (MASONS_DOOR, math.degrees(math.asin(1.5 / 20.0)), cy + 3.9)])
    at = openings[-1][0] + openings[-1][1] - 360
    for ang, h, top in openings:
        a.solid("Walls", *ring_sector(20.0, 21.4, at, ang - h, cy - 1.2, WALL_TOP, max(2, int((ang - h - at) / 4))))
        a.solid("Walls", *ring_sector(20.0, 21.4, ang - h, ang + h, top, WALL_TOP, 3))
        at = ang + h
    # Reveal and floor of the workmen's door.
    a.solid("Floor", rotated(MASONS_DOOR, 19.8, 21.6, -1.5, 1.5, cy - 1.2, cy))
    a.solid("Walls", rotated(MASONS_DOOR, 20.0, 21.6, -2.4, -1.5, cy - 1.2, cy + 4.6), rotated(MASONS_DOOR, 20.0, 21.6, 1.5, 2.4, cy - 1.2, cy + 4.6),
            rotated(MASONS_DOOR, 20.0, 21.6, -1.5, 1.5, cy + 3.9, cy + 4.6))
    # The dome, open under the shafts.
    steps = [(20.0, WALL_TOP), (19.0, -19.5), (HOLE_R[1], -17.06), (16.0, -15.2), (HOLE_R[0], -13.92), (11.0, -12.0), (5.5, -10.4)]
    for (r0, y0), (r1, y1) in zip(steps[:-1], steps[1:]):
        for i in range(72):
            b0, b1 = 5 * i, 5 * (i + 1)
            if HOLE_R[0] < (r0 + r1) / 2 < HOLE_R[1] and any(abs((b0 + b1) / 2 - h) < 5 for h in DOME_HOLES):
                continue
            p, q = compass(b0, r0), compass(b1, r0)
            u, w = compass(b0, r1), compass(b1, r1)
            P, Q = compass(b0, r0 + 1.4), compass(b1, r0 + 1.4)
            U, V = compass(b0, r1 + 1.0), compass(b1, r1 + 1.0)
            a.solid("Walls", soup([[(p[0], y0, p[1]), (u[0], y1, u[1]), (w[0], y1, w[1]), (q[0], y0, q[1])][::-1],
                                   [(P[0], y0, P[1]), (U[0], y1 + 1, U[1]), (V[0], y1 + 1, V[1]), (Q[0], y0, Q[1])]]))
    a.solid("Walls", prism(ngon(cx, cz, 6.5, 24), -9.4, -10.4))
    for ang in DOME_HOLES:
        r0, r1 = HOLE_R
        a.solid("Shafts", rotated(ang, r0 - 0.5, r0, -2.1, 2.1, -13.6, -8.0), rotated(ang, r0, r1, 1.6, 2.1, -16.5, -8.0), rotated(ang, r0, r1, -2.1, -1.6, -16.5, -8.0),
                rotated(ang, r1, 23.0, -2.1, 2.1, -16.6, HOLE_LEDGE), rotated(ang, r1, 23.0, 1.25, 2.1, HOLE_LEDGE, -8.0), rotated(ang, r1, 23.0, -2.1, -1.25, HOLE_LEDGE, -8.0),
                rotated(ang, r1, 23.0, -1.25, 1.25, HOLE_LEDGE + 2.8, -8.0), rotated(ang, 23.0, 23.5, -2.1, 2.1, -16.5, -8.0), rotated(ang, r0 - 0.5, 23.5, -2.1, 2.1, -8.0, -7.5))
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
    a.marker("Heartquake", (cx, cy + 2.62, cz))
    p = compass(MASONS_DOOR, 20.8)
    a.marker("MasonsDoor", (p[0], cy, p[1]), -MASONS_DOOR)
    torches = []
    for ang in (30.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5):
        x, z = compass(ang, 19.45)
        torches.append((x, cy + 3.6, z))
    a.marks("Torch", torches, 71)
    a.marks("Brazier", [(*(lambda p: (p[0], cy + 1.45, p[1]))(compass(ang, 17.6)),) for ang in (135.0, 225.0)] +
            [(*(lambda p: (p[0], cy + 1.45, p[1]))(compass(ang, 12.6)),) for ang in (11.0, 349.0)], 71)
    with a.at("After"):
        for ang, far in HEAPS:
            a.solid("Rubble", prism(ngon(*compass(ang, far), 1.15, 10), cy + 0.7, cy - 0.1))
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
    # The ragged edges of the openings, for every row of stones that they cut.
    open_rows = [i for i in range(rows) if HOLE_R[0] < math.hypot(*(np.array(dome_point(0, (ts[i] + ts[i + 1]) / 2))[[0, 2]] - [CX, CZ])) < HOLE_R[1] + 0.2]
    gaps = {(i, h): (h - 6.2 - r.uniform(0, 0.8), h + 6.2 + r.uniform(0, 0.8)) for i in open_rows for h in DOME_HOLES}
    for i in range(rows):
        t0, t1 = ts[i], ts[i + 1]
        radius = 20.0 * math.cos((t0 + t1) / 2 * math.pi / 2)
        n = max(16, int(round(2 * math.pi * radius / 2.3 / 8)) * 8)
        turn = 0.5 if i % 2 else 0.0
        whole, loose = [], []
        for k in range(n):
            pieces = [(360 * (k + turn) / n + 0.05, 360 * (k + 1 + turn) / n - 0.05)]
            for h in DOME_HOLES if i in open_rows else ():
                g0, g1 = gaps[i, h]
                pieces = [q for b0, b1 in pieces for q in ((b0, min(b1, g0)), (max(b0, g1), b1)) if q[1] - q[0] > 1.6]
            for b0, b1 in pieces:
                c = []
                j = r.uniform(-0.03, 0.05)
                for q in range(8):
                    ang = b1 if q & 1 else b0
                    t = t1 - 0.0004 if q & 2 else t0 + 0.0004
                    c.append(dome_point(ang, t, j if q & 4 else -0.6))
                falls = i == 1 and any(abs((b0 + b1) / 2 % 360 - h) < 6.0 for h in LOOSE)
                (loose if falls else whole).append(c)
        a.add("WallBlocks", hexas(np.array(whole), 0.07, 510 + i, skip=(BACK,)))
        if loose:
            with a.at("Before"):
                a.add("WallBlocks", hexas(np.array(loose), 0.07, 530 + i, skip=(BACK,)))
            with a.at("After"):                               # they hang crooked, or are gone
                left = [np.array(c) + [0, -0.35, 0] + (np.array([CX, CY, CZ]) - np.mean(c, 0)) * 0.012 for c in loose[::3]]
                a.add("WallBlocks", hexas(np.array(left), 0.07, 545 + i))
    for i, h in enumerate(DOME_HOLES):
        shaft_over(a, h, 550 + 10 * i)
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
            if 0.28 < t < 0.55 and any(abs((ang - h + 180) % 360 - 180) < 11 for h in DOME_HOLES):
                continue
            if t < 0.2 and any(abs(ang - h) < 9 for h in LOOSE):      # they fall with the stones that carry them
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


def dark_shell(x, z, turn, hv, floor_y):
    """A plain box around a shaft and its tunnel, which closes the cracks at the corners of the rough rock."""
    far = -hv - 6.0
    line = [(-3.0, far), (-3.0, -hv), (-3.0, 0.0), (-3.0, hv + 0.5), (3.0, hv + 0.5), (3.0, 0.0), (3.0, -hv), (3.0, far), (-3.0, far)]
    q = np.array([(u, 0.0, v) for u, v in line]) @ turn.T + [x, 0, z]
    foot = np.maximum(np.nan_to_num(dome_height(q[:, 0], q[:, 2]), nan=-99.0) + 0.15, floor_y - 1.0)
    faces = [[(u0, y0, v0), (u0, -7.4, v0), (u1, -7.4, v1), (u1, y1, v1)] for (u0, v0), (u1, v1), y0, y1 in zip(line[:-1], line[1:], foot[:-1], foot[1:])]
    faces.append([(-3.0, -7.4, far), (3.0, -7.4, far), (3.0, -7.4, hv + 0.5), (-3.0, -7.4, hv + 0.5)])
    shell = soup(faces)
    corners = shell.v[shell.f]
    inward = np.array([0.0, -10.5, -1.0]) - corners.mean(1)
    flip = (np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]) * inward).sum(1) < 0
    shell.f[flip] = shell.f[flip][:, ::-1]
    wrong = (shell.n[shell.f[:, 0]] * inward).sum(1) < 0
    shell.n[np.unique(shell.f[wrong])] *= -1
    return shell


def shaft_over(a, angle, seed):
    """An opening in the dome: a dark shaft in the rock, and the mouth of a tunnel over its outer rim."""
    mid = sum(HOLE_R) / 2
    x, z = compass(angle, mid)
    put = (x, 0.0, z, -angle)                                 # local +Z looks at the middle of the room
    turn = basis(-angle)
    hu, hv = 2.42, (HOLE_R[1] - HOLE_R[0]) / 2 + 0.45
    floor_y, high = HOLE_LEDGE, 2.75

    def side(s):
        g = s * 2 * math.pi
        c, q = np.cos(g), np.sin(g)
        return np.sign(c) * np.abs(c) ** 0.35 * hu, np.sign(q) * np.abs(q) ** 0.35 * hv

    def p(s, t):
        u, v = side(s)
        q = np.stack([u, np.zeros_like(u), v], 1) @ turn.T + [x, 0, z]
        low = dome_height(q[:, 0], q[:, 2]) + 0.12
        return np.stack([u, low + t * (-8.6 - low), v], 1)

    def n(s, t):
        u, v = side(s)
        return -_unit(np.stack([u / hu ** 2, np.zeros_like(u), v / hv ** 2], 1))

    rock = rock_sheet(p, 40, 14, n, 0.34, 1.5, seed, smooth=40)
    c = rock.v[rock.f].mean(1)
    mouth = (c[:, 2] < -hv + 0.75) & (np.abs(c[:, 0]) < 1.12) & (c[:, 1] > floor_y - 0.1) & (c[:, 1] < floor_y + high - 0.35)
    rock.f = rock.f[~mouth]
    top = rock_sheet(lambda s, t: np.stack([(s - 0.5) * 2 * (hu + 0.3), np.full_like(s, -8.9), (t - 0.5) * 2 * (hv + 0.3)], 1), 8, 8,
                     lambda s, t: np.tile([0, -1, 0], (len(s), 1)), 0.7, 1.6, seed + 1)

    def tunnel(s, t):
        g = -0.62 + s * (math.pi + 1.24)
        k = 1 + 0.10 * np.sin(5 * t + seed)
        return np.stack([1.42 * k * np.cos(g), floor_y + 1.0 + np.where(np.sin(g) > 0, 1.75 * k, 1.75) * np.sin(g), -hv + 0.12 - 5.4 * t], 1)

    way = rock_sheet(tunnel, 18, 8, lambda s, t: _unit(np.stack([-tunnel(s, t)[:, 0], floor_y + 1.2 - tunnel(s, t)[:, 1], np.zeros_like(s)], 1)), 0.30, 1.3, seed + 2, smooth=40)
    end = rock_sheet(lambda s, t: np.stack([(s - 0.5) * 3.4, floor_y - 0.2 + 3.4 * t, np.full_like(s, -hv - 5.1)], 1), 6, 6, lambda s, t: np.tile([0, 0, 1], (len(s), 1)), 0.5, 1.4, seed + 3)
    ground = rock_sheet(lambda s, t: np.stack([(s - 0.5) * 2.9, np.full_like(s, floor_y - 0.02), -hv + 0.35 - 5.6 * t], 1), 8, 14, lambda s, t: np.tile([0, 1, 0], (len(s), 1)), 0.10, 1.2, seed + 4)
    a.put([("Rock", rock), ("Rock", top), ("Rock", way), ("Rock", end), ("Rock", ground)], *put)
    a.put([("Rock", project(dark_shell(x, z, turn, hv, floor_y), 4.0))], *put)
    r = rng(seed + 5)
    lip = [fragment(r.uniform(0.7, 1.0), 0.42, r.uniform(0.7, 0.95), seed + 6 + k, 2, scale=2.4).rot(r.uniform(-20, 20)).move(-0.85 + 0.85 * k, floor_y - 0.23, -hv + 0.42) for k in range(3)]
    a.put([("Rubble", merge(lip))], *put)
    # Broken stones in the torn edge.
    rim = []
    for k in range(9):
        s = r.uniform(0.35, 0.62)
        t = r.uniform(0.35, 0.49)
        side_ = angle + (1 if k % 2 else -1) * (6.6 + r.uniform(-0.2, 0.5))
        rim.append(fragment(s * 1.5, s, s * 1.2, seed + 20 + k, 3).rot(r.uniform(0, 360), r.uniform(-40, 40), r.uniform(-40, 40)).move(*dome_point(side_, t, -0.22)))
    a.add("WallBlocks", *rim)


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
    plain = AT(MASONS_DOOR)
    holes = [door_hole(AT(ang), w, s, r, 0.75) for ang, (w, s, r) in sorted(doors.items())]
    holes += [door_hole(AT(ang), 4.4, 5.2, 2.2, 0.65, 1.0) for ang in (135.0, 225.0)] + [door_hole(plain, *DOOR, 0.5)]
    a.put(bend_to(wall(0, ROUND, 0, high, 10, holes=holes, course=0.92, width=(1.2, 2.1), back=False)))
    a.put(bend_to([("WallBlocks", backing_ring(high, holes))]))
    for i, (ang, (w, s, r)) in enumerate(sorted(doors.items())):
        x = AT(ang)
        a.put(bend_to([(m, g.move(x, 0, 0)) for m, g in doorway(w, s, r, 1.2, 20 + i, 0.75, 0.22, "chain", 0.5, 0.10, lift=0.08)]))
        # over every way in a gold sun in a frame
        a.put(bend_to([("Trim", rosette_wall(x, 8.05, 0.06, 1.5)), ("Trim", frame_rect(x - 0.85, x + 0.85, 7.2, 8.9, 0.24, "knot", 0.03, 0.08, 0.5))]))
    for i, ang in enumerate((135.0, 225.0)):
        x = AT(ang)
        r = 2.2
        back = wall(x - r - 0.05, x + r + 0.05, 1.0, 7.5, 40 + i, 0.8, depth=0.05, back=False)
        a.put(bend_to([("WallBlocks", arch(4.4, 5.2, 0.65, 1.1, 1.0, 42 + i, out=0.18, teeth=TEETH).move(x, 0, 0)), *[(m, g.move(0, 0, -0.75)) for m, g in back],
                       ("WallBlocks", blocks_along(5.7, 0.62, 1.0, -0.8, 0.32, 0, 1.5, 44 + i).move(x - 2.85, 0, 0))]))
        p = compass(ang, 19.62)
        a.put(banner(2.7, 5.0, 46 + i), p[0], CY + 6.9, p[1], -ang)
    for k in range(8):
        x = AT(22.5 + 45 * k)
        low = 0 if k else 5.35                                # the first one ends on a bracket over the workmen's door
        a.put(bend_to(pilaster(x, low, high - 0.2, 1.7, 0.2, 50 + k)))
        if low:
            a.put(bend_to(corbel(x, low, 0, 0, 0.42, 1.8, 0.62, 58, 2)))
    full = [(x, 0.0) for x in np.linspace(0, ROUND, 91)]
    a.put(bend_to([("Trim", band(full, 9.4, 0.75, "chain", seed=1)), ("Trim", cornice(full, high - 0.65, 1.1, seed=2))]))
    # the base runs between the openings
    ends = []
    for x, half in sorted([(AT(ang), door_reach(w, 0.75, 0.5)) for ang, (w, *_) in doors.items()] + [(plain, DOOR[0] / 2 + 0.56)]):
        ends += [x - half, x + half]
    ends = [0.0] + ends + [ROUND]
    for u, v in zip(ends[::2], ends[1::2]):
        n = max(2, int((v - u) / 1.2))
        a.put(bend_to([("Trim", run([(x, 0.0) for x in np.linspace(u, v, n)], 0, p_base(0.7), "roll", seed=3, caps=u > 0 and v < ROUND))]))


def masons_door(a):
    """The workmen's way out: plain stones without any ornament, a flat arch, and rough blocks through the thick of the wall."""
    w, s, r = DOOR
    put = (*(lambda p: (p[0], CY, p[1]))(compass(MASONS_DOOR, 20.0)), -MASONS_DOOR)
    a.put([("HallBlocks", arch(w, s, 0.5, 0.86, 0, 140, out=0.24, n=7, rise=r, proud=0.0, bevel=0.06, teeth=TEETH)),
           ("HallBlocks", arch(w, s, 0.6, 0.976, 0, 141, out=-0.624, n=5, rise=r, proud=0.0, bevel=0.07, teeth=(1.0, 0.95))),
           ("Stone", sill(w + 0.7, 0.09, -1.6, 142, up=0.012, size=1.1))], *put)
    a.put(dark_box(-2.3, 2.3, -0.9, 5.9, -1.58, -0.75, S=[], N=[(-1.6, 1.6, -0.5, 4.0)]), *put)


def backing_ring(high, holes):
    """Mortar behind the bent wall, in narrow strips so that it follows the curve."""
    out = []
    n = 84
    for i in range(n):
        x0, x1 = ROUND * i / n, ROUND * (i + 1) / n
        out.append(backing(x0, x1, 0, high, -0.27, [h for h in holes if h.x - h.w < x1 and h.x + h.w > x0]))
    return merge(out)


def floor_art(a):
    a.add("TempleFloor", disc(CX, CZ, 20.05, CY))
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


def hidden(a):
    """Dark stone behind wall, dome and passages, so that no joint lets the sky in; open where the shafts begin."""
    back = 0.9
    r = 20.0 + back * 1.0
    ways = [ang for _, ang in ALCOVES] + [180.0]
    always = []
    n = 120
    around = sorted([360 * i / n for i in range(n + 1)] + [h + s for h in DOME_HOLES for s in (-7.1, 7.1)])
    ts = np.linspace(0, 0.97, 23)
    far = [math.hypot(q[0] - CX, q[2] - CZ) for q in (dome_point(0, t, -back) for t in ts)]
    t_open = [float(np.interp(-q, [-f for f in far], ts)) for q in (HOLE_R[1] + 0.35, HOLE_R[0] - 0.35)]
    ts = np.sort(np.concatenate([ts, t_open]))
    for b0, b1 in zip(around[:-1], around[1:]):
        mid = (b0 + b1) / 2
        low = [(CY - 1.4, -30.1), (-30.1, dome_point(0, 0, -back)[1])]
        if any(abs((mid - w + 180) % 360 - 180) < 6.5 for w in ways + [MASONS_DOOR]):
            low = low[1:]
        p, q = compass(b0, r), compass(b1, r)
        for y0, y1 in low:
            always.append([(p[0], y0, p[1]), (p[0], y1, p[1]), (q[0], y1, q[1]), (q[0], y0, q[1])])
        for t0, t1 in zip(ts[:-1], ts[1:]):
            if t_open[0] - 1e-6 <= t0 and t1 <= t_open[1] + 1e-6 and any(abs(mid - h) < 7.1 for h in DOME_HOLES):
                continue
            c = np.array([dome_point(b0, t0, -back), dome_point(b0, t1, -back), dome_point(b1, t1, -back), dome_point(b1, t0, -back)])
            always.append(c)
    top = [dome_point(b, 0.965, -back) for b in around[:-1]]
    always.append(top)
    always.append([(x, CY - 1.4, z) for x, z in (compass(b, r) for b in around[:-1])][::-1])
    m = soup(always)
    look = np.array([CX, CY + 5, CZ]) - m.v[m.f].mean(1)
    t = m.v[m.f]
    flip = (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * look).sum(1) < 0
    m.f[flip] = m.f[flip][:, ::-1]
    wrong = (m.n[m.f[:, 0]] * look).sum(1) < 0
    m.n[np.unique(m.f[wrong])] *= -1
    a.add("Rock", project(m, 4.0))
    for _, ang in ALCOVES:
        a.put(dark_box(-2.75, 2.75, -0.9, 5.9, -27.0, -20.6, S=[]), CX, CY, CZ, -ang)


def passages(a):
    """The ways behind the grates; their walls stand back behind the jambs."""
    wide = 2.0 + 0.24
    for i, (name, ang) in enumerate(ALCOVES):
        x, z = compass(ang, 20.94)
        at = (x, CY, z, -ang)
        for side in (-1, 1):
            a.put(wall(0, 5.4, 0, 3.4, 100 + 4 * i + side, course=0.8), *on(at, side * wide, 0, 0.0 if side < 0 else -5.4, 90 if side < 0 else -90))
        a.put(barrel(2 * wide - 0.08, 5.4, 3.2, 2.02, 120 + i, 0.4, 0.0, 1.0), *at)
        a.put([("TempleFloor", floor(-wide, wide, -5.6, 0.08, 0)), ("Stone", sill(4.24, 1.02, 0.0, 125 + i))], *at)

        def p(s, t):
            return np.stack([-2.6 + 5.2 * s, -0.4 + 6 * t, np.full_like(s, -5.2)], 1)
        rock = rock_sheet(p, 9, 10, lambda s, t: np.tile([0, 0, 1], (len(s), 1)), 0.9, 1.8, 130 + i)
        a.put([("Rock", rock)], *at)


def cracks(a):
    """Cracks over floor, wall and dome."""
    r = rng(900)
    out = []
    ground = lambda u, v: (CX + u, CY + 0.021, CZ + v)
    for ang, start, turn in ((35, 7.2, 0.2), (118, 7.4, -0.3), (163, 9.0, 0.25), (221, 7.2, -0.2), (286, 7.3, 0.3), (338, 9.5, -0.2)):
        t = math.radians(ang)
        out += crack(r, ground, start * math.sin(t), -start * math.cos(t), math.atan2(-math.cos(t), math.sin(t)) + turn, r.uniform(7.0, 9.5), 0.17)

    def flat(u, v):
        x, z = compass(math.degrees(u / RELIC_RADIUS), RELIC_RADIUS - 0.062)
        return x, CY + v, z
    for ang, y, head in ((36, 8.9, -1.7), (56, 6.8, -1.3), (104, 8.8, -1.8), (158, 8.9, -1.4), (199, 8.6, -1.75), (256, 8.9, -1.4), (298, 7.5, -1.9), (346, 9.0, -1.45)):
        out += crack(r, flat, AT(ang), y, head, r.uniform(4.5, 6.5), 0.20)
    vault = lambda u, v: dome_point(math.degrees(u / 16.0), v / 21.0, 0.085)
    for ang in LOOSE:
        for head in (1.2, 1.9):
            out += crack(r, vault, math.radians(ang) * 16.0, 0.175 * 21.0, head + r.uniform(-0.2, 0.2), r.uniform(4.5, 7.0), 0.26)
    a.add("WallBlocks", crack_mesh(out, (CX, CY + 5, CZ)), chunked=False)


def finish(a):
    """After the baking: night in the shafts, so that the openings can be read from the floor, and black in the cracks."""
    for _, material, m, _ in a.parts:
        if material.startswith("Rock") or material == "Rubble":
            far = np.hypot(m.v[:, 0] - CX, m.v[:, 2] - CZ)
            up = m.v[:, 1] - np.where(far < 19, dome_height(m.v[:, 0], m.v[:, 2]) + 0.1, -16.0)
            deep = np.where((far > 13) & (m.v[:, 1] > -18.5) & (up > 0), np.clip(0.55 + up / 5.0, 0, 0.93), 0)
            m.c[:, 0] *= 1 - deep
            m.c[:, 1] *= 1 - deep
    blacken_cracks(a, "After")


def build(a):
    after_bake(a, finish)
    hidden(a)
    floor_art(a)
    ring_wall(a)
    dome(a)
    dais(a)
    throne(a)
    masons_door(a)
    passages(a)

    def facing(p):
        ang = math.degrees(math.atan2(p[0] - CX, -(p[2] - CZ)))
        return (-ang, 0.55 if abs(ang - 30.5) < 1 else 0.35)

    fires(a, facing)
    with a.at("After"):
        cracks(a)
        way = lambda x, z, ang: abs((x - CX) * math.cos(math.radians(ang)) + (z - CZ) * math.sin(math.radians(ang))) < 2.2
        keep = lambda x, z: math.hypot(x - CX, z - CZ) > 19 or math.hypot(x - CX, z - CZ) < 7.2 or way(x, z, 180) or (x > CX and z < CZ and way(x, z, MASONS_DOOR))
        a.add(*debris(CX - 18, CX + 18, CZ - 18, CZ + 18, CY, 170, 201, (0.08, 0.26), free=keep))
        for i, (ang, far) in enumerate(HEAPS):                # what fell from the dome lies along the wall
            x, z = compass(ang, far)
            a.add("WallBlocks", *rubble(x - 1.0, x + 1.0, z - 1.0, z + 1.0, CY, CY + 0.8, 210 + i, 9, (0.5, 1.25)))
            a.add("Rubble", mound(x - 1.5, x + 1.5, z - 1.5, z + 1.5, CY, 0.4, 215 + i, 10))
