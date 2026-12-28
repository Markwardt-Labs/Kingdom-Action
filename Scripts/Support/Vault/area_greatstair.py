"""Great Stair: a square shaft x -15..15, z -82..-112, from 8 down to -30."""
from vault_rooms import *
from vault_layout import *

NAME = "GreatStair"
MATERIALS = {"WallBlocks": "HallBlocks", "Stone": "HallStone"}
T = 1.2       # thickness of flights and landings
RAIL = 0.95   # height of the parapets
W = 0.4       # their width


def ramp(x0, z0, x1, z1, along, y0, y1, thick=T):
    """Sloped slab over the rectangle; along 'x' or 'z', y0 at the first coordinate, y1 at the second."""
    pts = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    top = [y0, y1, y1, y0] if along == "x" else [y0, y0, y1, y1]
    return prism(pts, top, [t - thick for t in top])


def rail(p, q, y0, y1):
    """Parapet from p to q (x, z), inside is to the left of the line."""
    d = np.array([q[0] - p[0], q[1] - p[1]], float)
    d /= np.linalg.norm(d)
    n = np.array([d[1], -d[0]]) * W
    pts = [p, q, (q[0] + n[0], q[1] + n[1]), (p[0] + n[0], p[1] + n[1])]
    return prism(pts, [y0 + RAIL, y1 + RAIL, y1 + RAIL, y0 + RAIL], [y0 - 0.2, y1 - 0.2, y1 - 0.2, y0 - 0.2])


# Parapets: state, from (x, z), to (x, z), floor height at both ends. The width goes to the inside.
RAILS = [
    ("Always", (15.0, -87.0), (-10.5, -87.0), -6.0, -6.0),
    ("Before", (-10.5, -87.0), (-10.5, -106.0), -6.0, -12.0),
    ("Before", (-10.5, -106.0), (-9.0, -106.0), -12.0, -12.0),
    ("Before", (-9.0, -106.0), (-9.0, -107.5), -12.0, -12.0),
    ("Before", (-9.0, -107.5), (3.0, -107.5), -12.0, -18.0),
    ("Always", (3.0, -107.5), (3.0, -103.4), -18.0, -18.0),
    ("Before", (3.0, -103.4), (3.0, -100.0), -18.0, -18.0),
    ("Before", (3.0, -100.0), (6.4, -100.0), -18.0, -18.0),
    ("Always", (6.4, -100.0), (10.5, -100.0), -18.0, -18.0),
    ("Always", (10.5, -100.0), (10.5, -88.0), -18.0, -24.0),
    ("Always", (10.5, -88.0), (9.0, -88.0), -24.0, -24.0),
    ("Always", (9.0, -88.0), (9.0, -86.5), -24.0, -24.0),
    ("Before", (9.0, -86.5), (-9.0, -86.5), -24.0, -30.0),
]


def layout(a):
    a.solid_box("Floor", -15, 15, -31.5, -30, -112, -82)
    a.solid_box("Floor", -2.5, 2.5, -31.5, -30, -114, -112)
    a.solid_box("Floor", -15, 15, -6 - T, -6, -87, -82)                                 # L0
    a.solid_box("Floor", -15, -9, -12 - T, -12, -112, -106)                             # L1
    a.solid_box("Floor", 3, 15, -18 - T, -18, -112, -100)                               # L2
    a.solid("Floor", ramp(10.5, -100, 15, -88, "z", -18, -24))                          # flight 3
    a.solid_box("Floor", 9, 15, -24 - T, -24, -88, -82)                                 # L3
    a.solid("Walls", box(-16.4, -15, -31.5, 8, -113.4, -80.6), box(15, 16.4, -31.5, 8, -113.4, -80.6), box(-16.4, 16.4, 8, 9.2, -113.4, -80.6))
    a.solid("Walls", box(-15, -2, -7.2, 8, -82, -81.4), box(2, 15, -7.2, 8, -82, -81.4), box(-2, 2, -0.6, 8, -82, -81.4), box(-15, 15, -31.5, -7.2, -82, -81.4))
    a.solid("Walls", box(-15, -2.5, -31.5, 8, -114, -112), box(2.5, 15, -31.5, 8, -114, -112), box(-2.5, 2.5, -23.5, 8, -114, -112))
    for state, p, q, y0, y1 in RAILS:
        with a.at(state):
            a.solid("Parapets", rail(p, q, y0, y1))
    with a.at("Before"):
        a.solid("Floor", ramp(-15, -106, -10.5, -87, "z", -12, -6))
        a.solid("Floor", ramp(-9, -112, 3, -107.5, "x", -12, -18))
        a.solid("Floor", ramp(-9, -86.5, 9, -82, "x", -30, -24))
    with a.at("After"):
        s0, s1 = FLIGHT4_STUMP
        a.solid("Floor", prism([(s0, -86.5), (s1, -86.5), (s1, -82), (s0, -82)], [flight4(s0), flight4(s1), flight4(s1), flight4(s0)], -30.5))
        for x0, x1 in (FLIGHT4_PIECE, (FLIGHT4_TOP, 9.0)):
            a.solid("Floor", ramp(x0, -86.5, x1, -82, "x", flight4(x0), flight4(x1)))
        for name, x, y, z, hx, hz in STAIR_BLOCKS:
            a.solid_box("Rubble", x - hx, x + hx, -30.5, y, z - hz, z + hz)
        name, x, y, z, hx, hz = COLUMN_TOP
        a.solid("Columns", prism(ngon(x, z, 1.4), y, y - 2.0), prism(ngon(x - 0.25, z - 0.3, 1.0), y - 2.0, -30.5))
        for i, p in enumerate(FLIGHT1_SLABS):
            a.marker(f"Crumble_Stair_{i + 1}", p)
        a.marks("Fall", [(-5.0, 7.0, -92.0), (6.0, 7.0, -104.0), (-11.0, 7.0, -99.0), (1.0, 7.0, -89.0), (12.0, 7.0, -94.0)], 31)
    a.marker("Chandelier", CHANDELIER)
    a.marks("Torch", [(-6.0, -2.7, -82.55), (6.0, -2.7, -82.55), (-14.45, -6.2, -96.5), (-14.45, -8.7, -109.0), (-3.0, -11.6, -111.45), (9.0, -14.7, -111.45),
                      (14.45, -14.7, -106.0), (14.45, -17.7, -94.0), (14.45, -20.7, -85.0), (0.0, -23.6, -82.55), (-4.4, -26.7, -111.45), (4.4, -26.7, -111.45)], 31)
    a.marks("Brazier", [(-12.6, -28.55, -109.4), (12.6, -28.55, -109.4), (-12.6, -28.55, -90.0)], 31)
    a.marks("Drip", [(-10.0, 7.5, -100.0), (8.0, 7.5, -90.0)], 31)


NORTH = (0.0, -30.0, -112.0, 0)
SOUTH = (0.0, -30.0, -82.0, 180)
WEST = (-15.0, -30.0, -82.0, 90)
EAST = (15.0, -30.0, -112.0, -90)


def walls(a):
    """Four walls 30 wide and 38 high: piers in the corners, great blind arches above and below, friezes at three heights."""
    blind = lambda x, base, spring, w=6.4: Hole(x, w, spring, base, True, 0.32)
    side = {
        "N": (NORTH, (-15, 15), [Hole(0, 5.0, 4.0, 0, True, 0.3), blind(-7.5, 25.0, 30.6), blind(7.5, 25.0, 30.6), blind(-9.0, 1.6, 7.0, 5.2)]),
        "S": (SOUTH, (-15, 15), [Hole(0, 4.0, 27.4, 24.0, True, 0.3), blind(-8.6, 26.0, 31.4, 5.6), blind(8.6, 26.0, 31.4, 5.6), blind(0, 13.6, 17.6, 7.0)]),
        "W": (WEST, (0, 30), [blind(8.6, 26.0, 31.2, 5.6), blind(21.6, 26.0, 31.2, 5.6), blind(8.4, 6.0, 13.0), blind(21.0, 1.6, 8.4)]),
        "E": (EAST, (0, 30), [blind(7.0, 25.0, 31.0), blind(21.0, 25.0, 31.0), blind(21.0, 1.4, 4.0, 5.6), blind(6.0, 2.0, 7.0, 5.0)]),
    }
    for n, (key, (put, (x0, x1), holes)) in enumerate(side.items()):
        a.put(wall(x0, x1, 0, 38, 100 + n, course=1.12, width=(1.5, 2.9), holes=holes, rough=0.05, bevel=0.07), *put)
        for i, h in enumerate(holes):
            door = h.base in (0, 24.0) and h.x == 0
            if door:
                depth, rise = (2.15, 2.45) if key == "N" else (0.95, 1.95)
                h.rise = rise
                a.put([("WallBlocks", arch(h.w, h.spring, 0.8, depth, h.base, 140 + n, out=0.18, rise=h.w / 2)),
                       ("Trim", archivolt(h.w + 1.75, h.spring, 0.5, "chain", 0.02, 0.1, base=h.base))], *put)
                continue
            a.put([("WallBlocks", arch(h.w, h.spring, 0.7, 1.1, h.base, 150 + 10 * n + i, out=0.16).move(h.x, 0, 0))], *put)
            r = h.w / 2
            a.put([(m, g.move(0, 0, -0.75)) for m, g in wall(h.x - r - 0.05, h.x + r + 0.05, h.base, h.top + 0.05, 200 + 10 * n + i, 1.0, (1.2, 2.2), depth=0.05, back=False)], *put)
            a.put([("WallBlocks", blocks_along(h.w + 1.0, h.base - 0.4, h.base, -0.8, 0.3, 0, 1.6, 230 + 10 * n + i).move(h.x - r - 0.5, 0, 0))], *put)
            if h.base > 20:     # banners in the high arches
                a.put(banner(2.7, 5.4, 10 * n + i), *on(put, h.x, h.spring + 1.2, -0.42))
        for x in (x0 + 0.75, x1 - 0.75):
            for y0, y1 in ((0, 11.6), (12.4, 23.6), (24.4, 37.6)):
                a.put(pilaster(x, y0, y1, 1.5, 0.42, 260 + n + int(y0 + x)), *put)
        for y, orn in ((11.55, "knot"), (23.35 if key != "S" else 22.2, "chain"), (34.6, "chain")):
            a.put([("Trim", band([(x0, 0.0), (x1, 0.0)], y, 0.7, orn, seed=n))], *put)
        a.put([("Trim", cornice([(x0, 0.0), (x1, 0.0)], 37.2, 1.1, seed=n))], *put)
        a.put([("Trim", run([(x0, 0.0), (x1, 0.0)], 0, p_base(0.75), "roll", seed=n))] if key in "WE" else
              [("Trim", run([(x0, 0.0), (-3.6, 0.0)], 0, p_base(0.75), "roll", seed=n)), ("Trim", run([(3.6, 0.0), (x1, 0.0)], 0, p_base(0.75), "roll", seed=n))], *put)


def wall_sun(r, seed):
    """Sun of the Founder in a ring of chain, on a wall."""
    rays = []
    for k in range(24):
        far = r * (0.96 if k % 2 == 0 else 0.70)
        w = r * 0.085
        rays.append(soup(polyhedron([((1, 0, 0), far), ((-1, 0, 0), -r * 0.30), ((0.12, 1, 0), w + 0.1 * r), ((0.12, -1, 0), w + 0.1 * r), ((0.03, 0.7, 1), 0.16), ((0.03, -0.7, 1), 0.16), ((0, 0, -1), 0.1)], 8)).rot(0, 0, k * 15))
    sun = merge(rays + [lathe([(r * 0.42 * math.cos(t), 0.42 * math.sin(t)) for t in np.linspace(math.pi / 2, 0, 8)], 32).rot(0, 90)])
    back = lathe([(0.02, 0.0), (r * 0.6, 0.0), (r * 1.02, 0.0)], 40, repeat=6.0, vscale=4.0).rot(0, 90)
    v0, v1, aspect = TRIM["chain"]
    a = np.linspace(0, 2 * math.pi, 65)
    path = np.stack([(r + 0.30) * np.cos(a), (r + 0.30) * np.sin(a), np.full(65, 0.10)], 1)
    up = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    whole = 2 * math.pi * (r + 0.30)
    ring = sweep([(-0.25, 0.42), (0.08, 0.36), (0.10, 0.0), (0.08, -0.36), (-0.25, -0.42)], path[::-1], (0, 0, 1), up[::-1], v=(v0, v1), repeat=whole / round(whole / (0.72 * aspect)))
    return [("Gold", project(harden(sun, 32), 2.4).move(0, 0, 0.06)), ("Stone", back.move(0, 0, 0.05)), ("Trim", ring)]


def adorn(a):
    """What makes the great walls speak: suns, long banners, and chains of stone that hang from bosses."""
    for put, x, y, z, r in ((EAST, 15.0, 18.6, 0.0, 2.7), (WEST, 14.8, 14.0, 0.0, 1.6), (SOUTH, 0.0, 17.2, -0.72, 2.55)):
        a.put(wall_sun(r, int(y)), *on(put, x, y, z))
    for i, (put, x, y, h) in enumerate(((EAST, 9.4, 22.9, 8.5), (EAST, 20.6, 22.9, 8.5), (SOUTH, -6.1, 20.2, 7.6), (SOUTH, 6.1, 20.2, 7.6), (NORTH, 0.0, 33.8, 10.0))):
        a.put(banner(3.2, h, 700 + i, wave=0.14), *on(put, x, y, 0.42))
    for i, (put, x0, x1, y, sag) in enumerate(((WEST, 3.2, 11.0, 17.6, 3.2), (WEST, 18.0, 25.4, 14.0, 3.0), (NORTH, -13.0, -4.7, 10.5, 3.2))):
        line = catenary((x0, y, 0.42), (x1, y, 0.42), sag, 18)
        a.put([("Statue", chain(line, 1.5, 0.92, 0.15, 8, 8))], *put)
        for x in (x0, x1):
            a.put([("WallBlocks", stone(x - 0.62, x + 0.62, y - 0.55, y + 0.75, -0.2, 0.42, 0.10, 0.02, 720 + i)), ("Trim", rosette_wall(x, y + 0.1, 0.43, 0.85))], *put)


def ceiling(a):
    n = 4
    s = 30.0 / n
    for i in range(n):
        for j in range(n):
            x0, z0 = -15 + i * s, -112 + j * s
            a.put(coffer(x0, x0 + s, z0, z0 + s, 7.55, 300 + i * n + j, deep=1.0, frame=0.9))


def half_arch(a, p, yaw, w, rise, spring, seed, thick=1.1):
    """A flying quarter arch from a wall up to the corner of the balcony."""
    n = 27
    m = arch(w, 0, 0.85, thick, 0, seed, out=thick / 2, n=n, jambs=False, rise=rise, broken=tuple(range(0, n // 2)))
    a.add("WallBlocks", m.move(w / 2, 0, 0).rot(yaw).move(p[0], spring, p[1]))


def build(a):
    a.put(dark_box(-16.15, 16.15, -31.6, 9.1, -113.5, -81.15, S=[(-2.5, 2.5, -6.7, -0.1)], N=[(-3.1, 3.1, -31.6, -22.9)]))
    walls(a)
    adorn(a)
    ceiling(a)
    # The bottom: flagstones with rings under the chandelier.
    a.add("TempleFloor", floor(-15, 15, -112, -82, -30), floor(-2.5, 2.5, -114, -112, -30))
    a.add("Trim", border(-15, 15, -112, -82, -30, 0.62, "chain", 0.6))
    a.add("Trim", ring_border(0, -97, 7.0, -30, 0.7, "chain", 64), ring_border(0, -97, 3.2, -30, 0.5, "knot"), ring_border(0, -97, 0.9, -30, 0.45, "rosette", 24))
    a.put(landing(-15, 15, -87, -82, -6, T, 10))
    a.put(landing(-15, -9, -112, -106, -12, T, 11))
    a.put(landing(3, 15, -112, -100, -18, T, 12))
    a.add("Trim", ring_border(9, -106, 3.6, -18, 0.5, "chain", 40))
    a.put(landing(9, 15, -88, -82, -24, T, 13))
    a.put(flight(4.5, 12, 6, 14, band_sides=(-1,)), 12.75, -18, -100)
    for i, (state, p, q, y0, y1) in enumerate(RAILS):
        with a.at(state):
            a.put(parapet(p, q, y0, y1, 20 + 5 * i))
    # What carries it all.
    half_arch(a, (3.65, -112.0), -90, 23.4, 9.0, -28.4, 60)
    half_arch(a, (15.0, -100.6), 180, 23.4, 9.0, -28.4, 61)
    for i, x in enumerate((-12.5, -7.5, -4.4, 4.4, 7.5, 12.5)):
        a.put(corbel(x, -6 - T, -82, 180, 2.4, 1.0, 2.2, 70 + i))
    for i, (x, z, yaw) in enumerate(((-15, -108, 90), (-15, -110.8, 90), (-13.6, -112, 0), (-10.2, -112, 0))):
        a.put(corbel(x, -12 - T, z, yaw, 2.6, 1.0, 2.2, 80 + i))
    for i, (x, z, yaw) in enumerate(((15, -103.4, -90), (15, -107, -90), (7.4, -112, 0), (11.2, -112, 0))):
        a.put(corbel(x, -18 - T, z, yaw, 3.0, 1.1, 2.6, 85 + i))
    for i, (x, z, yaw) in enumerate(((15, -87, -90), (15, -84, -90), (10, -82, 180), (13.4, -82, 180))):
        a.put(corbel(x, -24 - T, z, yaw, 2.4, 1.0, 1.8, 90 + i))
    for i in range(4):                      # flight 3
        z = -98.6 + i * 3.0
        a.put(corbel(15, -18 - T - (z + 100) * 0.5 - 0.15, z, -90, 2.8, 0.9, 1.8, 95 + i))
    for i, p in enumerate(FLIGHT1_SLABS):   # flight 1: brackets that stay when the stair falls
        a.put(corbel(-15, p[1] - 1.45, p[2], 90, 2.5, 1.2, 1.9, 100 + i))
    for i in range(4):                      # flight 2
        x = -7.6 + i * 3.0
        a.put(corbel(x, -12 - T - (x + 9) * 0.5 - 0.2, -112, 0, 2.6, 0.9, 1.8, 105 + i))

    def facing(p):
        if abs(p[0]) > 14:
            return 90 if p[0] < 0 else -90
        return 0 if p[2] < -100 else 180

    fires(a, facing)
    with a.at("Before"):
        a.put([(m, g.rot(180)) for m, g in flight(4.5, 19, 6, 30, band_sides=(-1,))], -12.75, -6, -87)
        a.put([(m, g.rot(90)) for m, g in flight(4.5, 12, 6, 31, band_sides=(-1,))], -9, -12, -109.75)
        a.put([(m, g.rot(-90)) for m, g in flight(4.5, 18, 6, 32, band_sides=(-1,))], 9, -24, -84.25)
    with a.at("After"):
        wreck(a)


def wreck(a):
    # Flight 4: a stump at the foot, a piece in the middle, the end at the landing.
    for x0, x1, seed in ((*FLIGHT4_STUMP, 40), (*FLIGHT4_PIECE, 41), (FLIGHT4_TOP, 9.0, 42)):
        a.put([(m, g.rot(-90)) for m, g in flight(4.5, x1 - x0, flight4(x1) - flight4(x0), seed, thick=1.1, band_sides=(-1,), rough=True)], x1, flight4(x1), -84.25)
    # the middle piece hangs on the wall
    a.put(corbel(3.7, -27.2, -82, 180, 2.6, 0.9, 1.6, 43))
    a.put(corbel(4.9, -26.8, -82, 180, 2.6, 0.9, 1.6, 44))
    for i, (name, x, y, z, hx, hz) in enumerate(STAIR_BLOCKS):
        a.put(platform(x, y, z, hx, hz, -30.3, 45 + i, trim="knot" if i else None))
        a.add("WallBlocks", *rubble(x - hx - 0.8, x + hx + 0.8, z - hz - 0.9, z - hz + 0.3, -30, -29.4, 47 + i, 7, (0.35, 0.8)))
    # The broken column that leans in the shaft: its capital is the platform.
    name, x, y, z, hx, hz = COLUMN_TOP
    foot = np.array([x - 0.55, -30.2, z - 0.7])
    head = np.array([x - 0.05, y - 1.9, z - 0.05])
    length = float(np.linalg.norm(head - foot))
    m = shaft(0, 0, 0, length, 1.02, 50, 14)
    f = frame(head - foot)                              # local +Z along the column
    a.add("Stone", m.rotate(np.stack([f[:, 0], f[:, 2], -f[:, 1]], 1)).move(*foot))
    a.add("Trim", lathe_trim([(1.03, 0.2), (1.22, 0.05), (1.26, -0.2), (1.16, -0.5), (1.04, -0.62)], "roll", 32, x=x - 0.05, y=y - 1.75, z=z - 0.05))
    a.add("Trim", lathe([(1.34, 0.62), (1.28, 0.5), (1.14, 0.25), (1.06, 0.0)], 32, v=(TRIM["knot"][0] + 0.02, TRIM["knot"][1] - 0.02), repeat=3.4, x=x - 0.03, y=y - 1.6, z=z - 0.03))
    a.put(platform(x, y, z, 1.38, 1.38, y - 0.98, 51, rows=1, trim="chain"))
    a.add("WallBlocks", *rubble(x - 2.4, x + 1.2, z - 2.6, z + 1.0, -30, -29.3, 52, 9, (0.35, 0.8)))
    # Torn edges where the flights broke away.
    a.add("WallBlocks", curb((-10.5, -87.0), (-15.0, -87.0), -6.0, 53, high=0.9), curb((-15.0, -106.0), (-9.0, -106.0), -12.0, 54, high=0.9),
          curb((-9.0, -107.5), (-9.0, -112.0), -12.0, 55, high=0.9), curb((3.0, -112.0), (3.0, -107.5), -18.0, 56, high=0.9), curb((3.0, -100.0), (6.4, -100.0), -18.0, 57, high=0.7),
          curb((3.0, -103.4), (3.0, -100.0), -18.0, 58, high=0.7))
    # What came down lies in the corners and under the balcony, low enough to step over where one can walk.
    for i, (x0, x1, z0, z1, top) in enumerate(((-15, -13.4, -105, -92.5, 0.8), (6, 14.6, -111.6, -110.4, 0.7), (13.4, 15, -108, -90, 0.6))):
        a.add("WallBlocks", *rubble(x0, x1, z0, z1, -30, -30 + top, 60 + i, 12, (0.4, 0.95)))
        a.add("Rubble", mound(x0 - 0.3, x1 + 0.3, z0, z1, -30, 0.35, 64 + i))
    a.add(*debris(-14, 14, -111, -88, -30, 170, 66, (0.08, 0.26)))
    a.add(*debris(3.6, 14, -111, -101, -18, 40, 67), debris(-14, 14, -86.5, -82.5, -6, 30, 68)[1])


