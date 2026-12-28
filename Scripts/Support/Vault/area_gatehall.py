"""Gatehall: x -8..8, z -1.2..-22, floor 0, ceiling 10, and the stair down to the hall of carvings."""
from vault_things import *
from vault_layout import *

NAME = "Gatehall"
MATERIALS = {"WallBlocks": "HallBlocks", "Stone": "HallStone"}


def layout(a):
    a.solid_box("Floor", -8, 8, -1.2, 0, -22.0, -1.2)
    a.solid("Floor", prism([(-2.5, -22), (2.5, -22), (2.5, -34), (-2.5, -34)], [0, 0, -6, -6], [-1.2, -1.2, -7.2, -7.2]))
    a.solid_box("Walls", -9.4, -8, -1.2, 10, -23.2, -0.6)
    a.solid_box("Walls", 8, 9.4, -1.2, 10, -23.2, -0.6)
    a.solid_box("Walls", -9.4, -3, -1.2, 10, -1.2, -0.6)
    a.solid_box("Walls", 3, 9.4, -1.2, 10, -1.2, -0.6)
    a.solid_box("Walls", -3, 3, 8, 10, -1.2, -0.6)
    a.solid_box("Walls", -9.4, -2.5, -1.2, 10, -23.2, -22)
    a.solid_box("Walls", 2.5, 9.4, -1.2, 10, -23.2, -22)
    a.solid_box("Walls", -2.5, 2.5, 6.5, 10, -23.2, -22)
    a.solid_box("Walls", -9.4, 9.4, 10, 11, -23.2, -0.6)
    for x0, x1 in ((-3.7, -2.5), (2.5, 3.7)):
        a.solid("Walls", prism([(x0, -23.2), (x1, -23.2), (x1, -34), (x0, -34)], [6.4, 6.4, 0.6, 0.6], -8))
    a.solid("Walls", prism([(-3.7, -23.2), (3.7, -23.2), (3.7, -34), (-3.7, -34)], [7.4, 7.4, 1.6, 1.6], [6.4, 6.4, 0.6, 0.6]))
    broken = (4.5, -11.0)
    for x, z in GATE_COLUMNS:
        if (x, z) != broken:
            a.solid("Columns", prism(ngon(x, z, 0.95), 10, 0))
    with a.at("Before"):
        a.solid("Columns", prism(ngon(*broken, 0.95), 10, 0))
    with a.at("After"):
        a.solid("Columns", prism(ngon(*broken, 0.95), 1.7, 0))
        # The fallen shaft lies along the east wall, blocks of the vault in the corners.
        a.solid_box("Rubble", 6.35, 8, 0, 1.5, -18.6, -12.6)
        a.solid_box("Rubble", -8, -6.4, 0, 1.3, -9.8, -6.6)
        a.solid_box("Rubble", 5.9, 8, 0, 2.2, -4.2, -1.2)
        a.solid_box("Rubble", -8, -6.2, 0, 1.8, -22, -19.4)
        a.marker("DoorBeam", (0, 2.2, -1.75))
        a.marks("Fall", [(-3.0, 9.6, -7.0), (2.4, 9.6, -13.0), (6.4, 9.6, -8.0), (-6.2, 9.6, -17.5), (0.0, 1.8, -29.0)], 11)
    a.marks("Torch", [(-7.45, 3.2, -8.25), (7.45, 3.2, -8.25), (-7.45, 3.2, -13.75), (7.45, 3.2, -13.75), (-2.05, -0.2, -28.0), (2.05, -0.2, -28.0)], 11)
    a.marks("Brazier", [(-6.4, 1.45, -20.3), (6.4, 1.45, -20.3)], 11)


CAP = 6.4            # where the arches begin
BROKEN = (4.5, -11.0)


def niche(x, w, base, spring, depth, seed=0):
    """The inside of a round headed niche: back wall and a sill."""
    r = w / 2
    out = wall(x - r - 0.05, x + r + 0.05, base, spring + r + 0.05, seed, course=0.55, width=(0.6, 1.1), depth=0.05, bevel=0.03, back=False)
    for _, m in out:
        m.move(0, 0, -depth)
    out.append(("WallBlocks", stone(x - r - 0.25, x + r + 0.25, base - 0.28, base, -depth, 0.24, 0.06, 0.0, seed + 1)))
    return out


def side_wall(a, side, seed):
    """East (side 1) or west wall: masonry with pilasters behind the columns and niches between them."""
    length = 20.8                                   # z -1.2 .. -22
    put = (-8, 0, -1.2, 90) if side < 0 else (8, 0, -22, -90)
    where = (lambda z: -1.2 - z) if side < 0 else (lambda z: z + 22.0)
    bays = [where(z) for z in (-3.3, -8.25, -13.75, -19.2)]
    piers = [where(z) for z in (-5.5, -11.0, -16.5)]
    holes = [Hole(b, 2.0, 3.4, 1.2, True, 0.22) for b in (bays[1], bays[2])]
    a.put(wall(0, length, 0.0, 9.6, seed, holes=holes), *put)
    for i, x in enumerate(piers + [0.45, length - 0.45]):
        a.put(pilaster(x, 0, 7.0, 1.1 if i < 3 else 0.9, 0.42, seed + 20 + i), *put)
    for i, h in enumerate(holes):
        a.put([("WallBlocks", arch(2.0, 3.4, 0.5, 0.9, 1.2, seed + 40 + i, out=0.10).move(h.x, 0, 0))], *put)
        a.put(niche(h.x, 2.0, 1.2, 3.4, 0.75, seed + 50 + i), *put)
    a.put([("Trim", band([(0, 0.0), (length, 0.0)], 5.25, 0.55, "chain", seed=seed))], *put)
    for i in (0, 3):                                # royal banners in the outer bays
        a.put(banner(1.7, 3.5, seed + i), *_on(put, bays[i], 5.0, 0.42))


def _on(put, x, y, z):
    """Place on a wall given by its (x, y, z, yaw)."""
    p = basis(put[3]) @ np.array([x, y, z])
    return put[0] + p[0], put[1] + p[1], put[2] + p[2], put[3]


def build(a):
    a.put(dark_box(-9.3, 9.3, -0.7, 10.9, -23.2, -0.72, S=[(-3.35, 3.35, -0.7, 8.35)], N=[(-3.2, 3.2, -0.7, 7.0)]))
    a.put(dark_tube(-3.2, 3.2, [(-21.9, -0.7, 7.45), (-34.05, -6.9, 1.35)]))
    a.add("TempleFloor", floor(-8, 8, -22, -1.2, 0))
    a.add("Trim", border(-8, 8, -22, -1.2, 0, 0.62, "chain", 0.44))
    a.add("Trim", border(-3.3, 3.3, -20.7, -2.5, 0, 0.42, "knot"))
    for side in (-1, 1):
        side_wall(a, side, 100 + 50 * side)
    # North wall with the arch to the stair.
    hole = Hole(0, 5.0, 4.0, 0, True, 0.3)
    a.put(wall(-8, 8, 0, 9.6, 31, holes=[hole]), 0, 0, -22)
    a.add("WallBlocks", arch(5.0, 4.0, 0.75, 1.35, 0, 32, out=0.15).move(0, 0, -22))
    a.add("Trim", archivolt(5.0 + 1.62, 4.0, 0.5, "chain", 0.02, 0.10, base=0.0).move(0, 0, -22))
    for x in (-6.4, 6.4):
        a.put(banner(1.8, 3.9, int(x * 10) + 90), x, 6.3, -21.62)
    # South wall with the great doors.
    a.put(wall(-8, 8, 0, 9.6, 41, holes=[Hole(0, 6.0, 8.0, 0, False, 0.35)]), 0, 0, -1.2, 180)
    a.add("WallBlocks", lintel(6.0, 8.0, 0.95, 0.85, 0, 42, out=0.22).rot(180).move(0, 0, -1.2))
    for side in (-1, 1):
        a.put(pilaster(side * 6.2, 0, 8.6, 1.2, 0.3, 45 + side), 0, 0, -1.2, 180)
    # Iron brackets for the beam that bars the doors.
    for x in (-3.32, -1.4, 1.4, 3.32):
        big = abs(x) > 3
        z = -1.42 if big else -0.86
        if big:
            a.add("Iron", tube([(x, 1.55, z), (x, 1.75, -1.8), (x, 1.80, -2.08), (x, 2.55, -2.12)], 0.07, 8), stone(x - 0.2, x + 0.2, 1.3, 2.7, z - 0.06, z + 0.05, 0.04, uv="plain", scale=1.2))
    # Columns, the arches they carry, and the ceiling.
    for i, (x, z) in enumerate(GATE_COLUMNS):
        if (x, z) != BROKEN:
            a.put(column(x, z, 0, CAP, 0.72, 60 + i))
    zs = [-1.2, -5.5, -11.0, -16.5, -22.0]
    for z in zs[1:4]:
        holes = [Hole(0, 7.6, CAP, CAP, True, 0.2, 2.75), Hole(-6.3, 2.35, CAP, CAP, True, 0.2, 1.7), Hole(6.3, 2.35, CAP, CAP, True, 0.2, 1.7)]
        a.put(diaphragm(-8, 8, CAP, 10, holes, 0.95, 70 + int(z)), 0, 0, z)
    for x in (-4.5, 4.5):
        holes = []
        for z0, z1 in zip(zs[:-1], zs[1:]):
            lo, hi = z0 + (-0.72 if z0 != -1.2 else -0.3), z1 + (0.72 if z1 != -22 else 0.3)
            holes.append(Hole(-(lo + hi) / 2 - 1.2, abs(hi - lo), CAP, CAP, True, 0.2, 2.35))
        a.put(diaphragm(0, 20.8, CAP, 10, holes, 0.95, 80 + int(x)), x, 0, -1.2, 90)
    xs = [-8, -4.5, 4.5, 8]
    for i, (z0, z1) in enumerate(zip(zs[:-1], zs[1:])):
        for k, (x0, x1) in enumerate(zip(xs[:-1], xs[1:])):
            x0, x1 = x0 + (0.47 if x0 != -8 else 0), x1 - (0.47 if x1 != 8 else 0)
            lo, hi = z1 + (0.47 if z1 != -22 else 0), z0 - (0.47 if z0 != -1.2 else 0)
            if k == 1:
                for m in range(2):
                    mid = (x0 + x1) / 2
                    a.put(coffer(*((x0, mid) if m == 0 else (mid, x1)), lo, hi, 9.6, 90 + i * 7 + m))
            else:
                a.put(coffer(x0, x1, lo, hi, 9.6, 90 + i * 7 + k + 2, frame=0.4))
    stair(a)
    fires(a)
    # The two states.
    with a.at("Before"):
        a.put(column(*BROKEN, 0, CAP, 0.72, 63))
        for m in chandelier_chain(0, -8.25, 9.7) + chandelier_chain(0, -13.75, 9.7):
            a.add(*m)
    with a.at("After"):
        wreck(a)


def chandelier_chain(x, z, y):
    """Small iron ring lamp over the nave."""
    out = [("Iron", chain([(x, y, z), (x, y - 1.7, z)], 0.24, 0.15, 0.028))]
    a = np.linspace(0, 2 * np.pi, 25)[:-1]
    ring = np.stack([x + 0.85 * np.cos(a), np.full(24, y - 2.5), z + 0.85 * np.sin(a)], 1)
    iron = [tube(ring, 0.05, 6, closed=True)]
    for i in range(4):
        t = i * np.pi / 2 + 0.4
        iron.append(chain([(x, y - 1.7, z), (x + 0.85 * math.cos(t), y - 2.5, z + 0.85 * math.sin(t))], 0.16, 0.10, 0.018))
    for i in range(8):
        t = i * np.pi / 4
        iron.append(lathe([(0.0, 0.0), (0.09, 0.02), (0.07, -0.08), (0.02, -0.16)], 8, repeat=0.4, x=x + 0.85 * math.cos(t), z=z + 0.85 * math.sin(t), y=y - 2.36))
    out.append(("Iron", merge(iron)))
    return out


def stair(a):
    a.add("Stone", steps(5.0, 24, 0.5, 0.25, 33, side=0.05).rot(180).move(0, 0, -22))
    for side in (-1, 1):
        floor_at = lambda d: -d * 0.5
        put = (-2.5, 0, -22, 90) if side < 0 else (2.5, 0, -34, -90)
        depth = (lambda x: x) if side < 0 else (lambda x: 12 - x)
        a.put(wall(0, 12, -6.3, 6.6, 34 + side, course=0.8, inside=lambda x, y: floor_at(depth(x)) - 0.4 < y < floor_at(depth(x)) + 5.4), *put)
        # handrail of stone that follows the steps
        path = np.array([(side * 2.5, 1.05, -21.9), (side * 2.5, -2.0, -28.0), (side * 2.5, -4.95, -33.9)])
        if side > 0:
            path = path[::-1]
        up = np.array([0, 2.0, 0]) / 2.0
        a.add("Trim", sweep(p_band(0.32, 0.10, 0.05), path, (-side, 0, 0), up, v=TRIM["knot"][:2], repeat=0.34 * TRIM["knot"][2]))
    a.put(barrel(5.0, 12.0, 4.55, 1.75, 35, 0.45, 0.5, 1.0, ribs=3), 0, 0, -22)


def fires(a):
    for state, name, p, _ in list(a.markers):
        if state != a.state:
            continue
        if name.startswith("Torch"):
            on_stair = p[2] < -23
            yaw = 90 if p[0] < 0 else -90
            a.put(torch(0.45 if on_stair else 0.55), *p, yaw)
        elif name.startswith("Brazier"):
            a.put(fire_stand(int(abs(p[0]) * 10)), p[0], 0, p[2])


def wreck(a):
    x, z = BROKEN
    a.put(column(x, z, 0, CAP, 0.72, 64, broken=1.75))
    # The shaft lies in three drums along the east wall.
    for i, (dz, turn, tilt) in enumerate(((-13.7, 4, 3), (-15.6, -7, -2), (-17.5, 9, 4))):
        m = shaft(0, 0, -0.85, 0.85, 0.70, 200 + i, torn=i != 1)
        a.add("Stone", m.rot(0, 90).rot(turn, 0, 25 * i).move(7.15, 0.68, dz))
    a.put([(k, m.rot(12, 68, 20).move(6.1, 0.45, -12.2)) for k, m in capital_block(0, 0, -0.6, 0.6, 0.72, 0.95, 66)])
    for i, (x0, x1, z0, z1, top) in enumerate(((-8, -6.3, -9.9, -6.5, 1.3), (5.8, 8, -4.3, -1.3, 2.2), (-8, -6.1, -22, -19.3, 1.8), (6.2, 8, -18.8, -12.4, 1.1))):
        a.add("WallBlocks", *rubble(x0, x1, z0, z1, 0, top, 210 + i, 13))
        a.add("Rubble", mound(x0 - 0.5, x1 + 0.2, z0 - 0.5, z1 + 0.5, 0, top * 0.62, 215 + i))
    r = rng(5)
    pts = [(r.uniform(-7.4, 7.4), 0, r.uniform(-21, -2)) for _ in range(90)]
    a.add("WallBlocks", *scatter([p for p in pts if abs(p[0]) > 2.2 or r.random() < 0.3], 6, (0.08, 0.26)))
    a.add("Iron", chain(smooth_path([(1.2, 0.05, -12.6), (1.7, 0.05, -13.4), (1.2, 0.05, -14.2), (2.0, 0.05, -14.9)], 6), 0.24, 0.15, 0.028))
