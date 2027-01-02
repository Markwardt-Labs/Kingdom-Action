"""Gatehall: x -8..8, z -1.2..-22, floor 0, ceiling 10, and the stair down to the hall of carvings."""
from vault_rooms import *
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
    for x, z in GATE_COLUMNS:
        a.solid("Columns", prism(ngon(x, z, 0.95), 10, 0))
    a.marks("Torch", [(-7.45, 3.2, -8.25), (7.45, 3.2, -8.25), (-7.45, 3.2, -13.75), (7.45, 3.2, -13.75), (-2.05, -0.2, -28.0), (2.05, -0.2, -28.0)], 11)
    a.marks("Brazier", [(-6.4, 1.45, -20.3), (6.4, 1.45, -20.3)], 11)


CAP = 6.4            # where the arches begin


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
        a.put(banner(1.7, 3.5, seed + i), *on(put, bays[i], 5.0, 0.42))


def build(a):
    a.put(dark_box(-9.3, 9.3, -0.7, 10.9, -22.6, -0.72, S=[(-3.35, 3.35, -0.7, 8.35)], N=[(-3.2, 3.2, -0.7, 7.2)]))
    a.put(dark_tube(-3.2, 3.2, [(-22.2, -0.9, 7.45), (-33.8, -6.9, 1.6)]))
    a.add("TempleFloor", floor(-8, 8, -22, -1.2, 0))
    a.add("Trim", border(-8, 8, -22, -1.2, 0, 0.62, "chain", 0.44))
    a.add("Trim", border(-3.3, 3.3, -20.7, -2.5, 0, 0.42, "knot"))
    for side in (-1, 1):
        side_wall(a, side, 100 + 50 * side)
    # North wall with the arch to the stair.
    a.put(wall(-8, 8, 0, 9.6, 31, holes=[door_hole(0, 5.0, 4.0, 2.5, 0.75)]), 0, 0, -22)
    a.put(doorway(5.0, 4.0, 2.5, 1.05, 32, 0.75, 0.15, "chain", 0.5, foot=-0.8), 0, 0, -22)
    for x in (-6.4, 6.4):
        a.put(banner(1.8, 3.9, int(x * 10) + 90), x, 6.3, -21.62)
    # South wall with the great doors. The jambs stand back, so that the open leaves lie beside them.
    a.put(wall(-8, 8, 0, 9.6, 41, holes=[Hole(0, 6.0, 8.0, 0, False, 0.9)]), 0, 0, -1.2, 180)
    a.add("WallBlocks", lintel(6.54, 8.05, 0.95, 0.62, 0, 42, out=0.22, teeth=(1.0, 0.86), drop=0.0).rot(180).move(0, 0, -1.2))
    for side in (-1, 1):
        a.put(pilaster(side * 6.2, 0, 8.6, 1.2, 0.3, 45 + side), 0, 0, -1.2, 180)
    # Columns, the arches they carry, and the ceiling.
    for i, (x, z) in enumerate(GATE_COLUMNS):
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
    for z in (-8.25, -13.75):
        a.put(chandelier_chain(0, z, 9.7))
    stair(a)

    def facing(p):
        return (90 if p[0] < 0 else -90, 0.59 if p[2] < -23 else 0.55)

    fires(a, facing)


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
    """Between the doorway of this hall and the one of the hall of carvings."""
    a.add("Stone", steps(5.0, 24, 0.5, 0.25, 33, side=0.15).rot(180).move(0, 0, -22))
    a.add("Stone", sill(5.0, -21.57, -22.03, 36))
    descent(a, (0, -0.45, -22.9), 0, 5.0, 10.2, 5.1, (7.13, 1.2), 1.75, 35, rail=1.05)
