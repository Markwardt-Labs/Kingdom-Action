"""Hall of Carvings: x -9..9, z -34..-80, floor -6, vault up to 7."""
from vault_rooms import *
from vault_layout import *
from vault_sculpt import relief

NAME = "Carvings"
MATERIALS = {"WallBlocks": "HallBlocks", "Stone": "HallStone"}


def layout(a):
    a.solid_box("Floor", -9, 9, -7.2, -6, -80, -34)
    a.solid_box("Floor", -2, 2, -7.2, -6, -82.0, -80.0)
    a.solid_box("Walls", -10.4, -9, -7.2, 7, -82, -33)
    a.solid_box("Walls", 9, 10.4, -7.2, 7, -82, -33)
    a.solid_box("Walls", -10.4, 10.4, 7, 8, -82, -33)
    a.solid_box("Walls", -10.4, -2.5, -7.2, 7, -34, -33)
    a.solid_box("Walls", 2.5, 10.4, -7.2, 7, -34, -33)
    a.solid_box("Walls", -2.5, 2.5, 0.6, 7, -34, -33)
    a.solid_box("Walls", -10.4, -2, -7.2, 7, -82, -80)
    a.solid_box("Walls", 2, 10.4, -7.2, 7, -82, -80)
    a.solid_box("Walls", -2, 2, -0.6, 7, -82, -80)
    for z in HALL_PILLARS_Z:
        for x in (-5.5, 5.5):
            a.solid("Columns", prism(ngon(x, z, 0.85), 7, -6))
    torches = []
    for i, z in enumerate((-46.75, -54.25, -61.75, -69.25)):
        side = 1 if i % 2 else -1
        torches.append((side * 8.45, -2.6, z))
    torches += [(-4.2, -2.6, -34.55), (4.2, -2.6, -34.55), (-3.8, -2.6, -79.45), (3.8, -2.6, -79.45)]
    a.marks("Torch", torches, 21)
    a.marks("Brazier", [(8.1 * (1 if i % 2 == 0 else -1), -4.55, z) for i, z in enumerate(HALL_BAYS_Z)], 21)


FLOOR, CAP, TOP = -6.0, 2.6, 7.0
WEST = (-9.0, FLOOR, -34.0, 90)      # local x runs into the temple
EAST = (9.0, FLOOR, -80.0, -90)      # local x runs out of it
LENGTH = 46.0
FRIEZE = 7.55                         # over the floor, above the ornament of both doorways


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
    a.put([("Trim", band([(0, 0.0), (LENGTH, 0.0)], FRIEZE, 0.6, "chain", seed=seed))], *put)
    a.put([("WallBlocks", hexas(np.array([corners_of(x, x + 1.84 - 0.012, 0.0, 0.42, -0.2, 0.16) for x in np.arange(0, LENGTH, 1.84)]), 0.06, seed + 5, skip=(BACK, BOTTOM)))], *put)


def end_wall(a, z, yaw, w, spring, rise, seed, foot=None):
    ring, trim = 0.65, 0.4
    a.put(wall(-9, 9, 0, 13, seed, holes=[door_hole(0, w, spring, rise, ring)], course=0.9, width=(1.2, 2.2)), 0, FLOOR, z, yaw)
    a.put(doorway(w, spring, rise, 1.05, seed + 1, ring, 0.15, "chain", trim, foot=foot), 0, FLOOR, z, yaw)
    for x in (-7.6, 7.6):
        a.put(pilaster(x, 0, 8.6, 1.3, 0.3, seed + int(x)), 0, FLOOR, z, yaw)
    a.put([("Trim", band([(-9, 0), (9, 0)], FRIEZE, 0.6, "chain", seed=seed))], 0, FLOOR, z, yaw)


def vault(a):
    """Arches from pillar to pillar, coffers over the aisles, the round vault over the nave."""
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
    for i in range(46):
        a.add("WallBlocks", arch(10.1, 3.35, 0.35, 0.995, seed=700 + i, out=0.5, jambs=False, rise=3.35, bevel=0.05, n=17, skip=(TOP_,), proud=0).move(0, 0, -34.5 - i))


TOP_ = 4     # the upper side of a voussoir is never seen


def build(a):
    a.put(dark_box(-10.2, 10.2, -7.0, 7.7, -80.6, -33.4, S=[(-3.2, 3.2, -6.9, 1.5)], N=[(-2.5, 2.5, -6.9, 0.3)]))
    a.put(dark_box(-2.6, 2.6, -6.9, 0.4, -81.7, -80.2, S=[], N=[]))
    a.add("TempleFloor", floor(-9, 9, -80, -34, FLOOR))
    a.add("Trim", border(-3.9, 3.9, -79.5, -34.5, FLOOR, 0.42, "knot"))
    for i, z in enumerate(HALL_BAYS_Z):
        a.add("Trim", ring_border(0, z, 1.9, FLOOR, 0.42, "chain" if i % 2 else "knot", 40))
    for i, z in enumerate(HALL_PILLARS_Z):
        for s in (-1, 1):
            a.put(column(s * 5.5, z, FLOOR, CAP, 0.70, 20 + 2 * i + s))
    side(a, False, 100)
    side(a, True, 200)
    end_wall(a, -34.0, 180, 5.0, 4.0, 2.2, 30)
    end_wall(a, -80.0, 0, 4.0, 3.4, 1.95, 33)
    # The way through to the great stair, up to the ring of its doorway.
    a.add("WallBlocks", reveal(4.0, 3.4, 1.95, -80.9, -81.3, 36).move(0, FLOOR, 0))
    a.add("TempleFloor", floor(-2, 2, -81.3, -80, FLOOR))
    a.add("Stone", sill(4.3, -81.3, -82.0, 37).move(0, FLOOR, 0))
    vault(a)

    def facing(p):
        if abs(p[0]) > 8.3:
            return (90 if p[0] < 0 else -90, 0.35)
        return 180 if p[2] > -40 else 0

    fires(a, facing)
