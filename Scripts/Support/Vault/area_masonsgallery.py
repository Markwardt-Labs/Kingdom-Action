"""The masons' gallery: from z -269 up through the mountain to the opening above the great doors."""
from masons_kit import *
from masons_way import rock, solids
from vault_layout import BLADE_DROP

NAME = "MasonsGallery"
SLEDGE_SETS = [1.0, 5.4, 9.8, 14.2, 18.6, 23.0, 27.4, 31.8]
SLEDGE_TORCHES = {0: 1, 2: -1, 5: 1, 7: -1}
STEPS_SETS = [2.6, 6.4, 10.2, 14.0, 17.8]
STEPS_TORCHES = {1: 1, 4: -1}
WEST_SETS = [2.8, 6.8, 10.8, 14.8, 18.8, 22.6]
WEST_TORCHES = {1: 1, 4: -1}
LAST_SETS = [2.4, 6.6, 11.4, 16.6, 21.8, 26.6, 31.2, 35.4]
LAST_TORCHES = {1: 1, 4: -1, 6: 1}
RUN_SETS = [3.0, 6.6, 10.2, 13.8, 17.4, 21.0, 24.6, 28.2, 31.8, 35.0]
RUN_TORCHES = {0: 1, 3: -1}
GUARD_TORCHES = [(66.0 - 2.05, 3.1, -199.4, 90), (66.0 + 2.05, 3.1, -193.0, -90), (66.0 - 2.05, 3.1, -186.0, 90), (66.0 + 2.05, 3.1, -178.8, -90), (62.9, 3.4, -203.0 + 0.55 - 1.2, 180), (69.0, 3.4, -174.4, 0)]
WALL_TORCHES = [(58.7, 0.6, -226.0, 90), (73.4, 0.8, -216.0, -90), (58.6, 1.6, -207.8, 90), (58.0, 10.0, -141.5, 90), (57.4, 9.6, -115.0, 90), (70.6, 9.6, -112.8, -90), (57.6, 18.6, -103.4, 90), (36.0, 19.2, -85.1, 0), (47.4 - 0.9, 19.0, -76.4, -90)]
BRAZIERS = [(59.6, 6.0, -122.6), (76.6, 6.0, -134.6), (26.6, 15.5, -80.8), (43.0, 15.5, -72.4)]
PROPS = [  # middle x, z, half sizes, foot, height
    (69.95, -246.0, 0.9, 1.6, None, 1.6), (61.2, -122.2, 1.6, 0.6, 6.0, 1.5), (77.6, -128.0, 0.7, 1.4, 6.0, 1.5), (58.2, -130.6, 0.8, 1.0, 6.0, 1.4),
    (69.2, -114.4, 0.8, 0.9, 6.0, 1.3), (59.0, -108.0, 1.0, 0.8, 9.0, 1.2), (28.6, -84.0, 1.2, 0.8, 15.5, 1.2), (46.2, -78.8, 0.9, 0.8, 15.5, 1.3), (-2.4, -9.4, 0.9, 1.4, 29.0, 1.3)]
DARTS = [(GUARD_X - GUARD_WIDTH / 2, GUARD_Y + 1.2, GUARD_DARTS_Z, -90), (GUARD_X + GUARD_WIDTH / 2, GUARD_Y + 1.2, GUARD_DARTS_Z, 90)]


def height(points, z):
    p = np.array(points)
    o = np.argsort(p[:, 2])
    return float(np.interp(z, p[o, 2], p[o, 1])), float(np.interp(z, p[o, 2], p[o, 0]))


def barrier_places():
    out = []
    for i, share, high in BARRIERS:
        p, q = np.array(LAST_WAY[i]), np.array(LAST_WAY[i + 1])
        out.append((p + (q - p) * share, math.degrees(math.atan2(-(q - p)[0], -(q - p)[2])), high))
    return out


def layout(a):
    solids(a, "gallery")
    a.solid_box("Floor", -2.4, 2.4, LOFT[1] - 1.2, LOFT[1], -5.0, MOUTH_Z)
    x0, x1, z0, z1 = CHASM[0] - CHASM[3], CHASM[0] + CHASM[3], CHASM_NORTH, CHASM_SOUTH
    a.solid_box("Floor", 63.4, 69.8, -12.2, -11.0, -267.0, -264.9)
    # The lips of the chasm and of the pit: the edges on which he lands and from which he leaps are exact.
    a.solid_box("Route", 62.6, 69.6, -3.4, -2.0, z0 - 2.0, z0 + 0.12)
    a.solid_box("Route", 61.8, 70.2, GUARD_Y - 1.4, GUARD_Y, z1 - 0.32, z1 + 3.0)
    for n, x, y, z, hx, hz in CHASM_ROUTE:
        if n == "Rock needle":
            a.solid_box("Route", x - hx, x + hx, y - 2.0, y, z - hz, z + hz)
    a.solid_box("Floor", 57.0, 79.0, 4.8, 6.0, -156.0, CAVERN_PIT[0] + 0.1)
    a.solid_box("Floor", 56.2, 79.8, 4.6, 6.0, CAVERN_PIT[1] - 0.1, -120.0)
    a.solid_box("Route", BRIDGE_X - BRIDGE_HALF, BRIDGE_X + BRIDGE_HALF, 5.5, 6.0, CAVERN_PIT[0] - 0.4, CAVERN_PIT[1] + 0.4)
    # The guarded corridor.
    n, s = GUARD
    half, top = GUARD_WIDTH / 2, GUARD_Y + GUARD_SPRING
    a.solid("Walls", box(GUARD_X - half - 1.2, GUARD_X - half, GUARD_Y - 1, top + 3, n, s), box(GUARD_X + half, GUARD_X + half + 1.2, GUARD_Y - 1, top + 3, n, s), box(GUARD_X - half - 1, GUARD_X + half + 1, top + 1.3, top + 3, n, s))
    a.solid("Walls", box(GUARD_X - 4.8, GUARD_X - half, GUARD_Y - 1, GUARD_Y + 8.4, n, n + 0.8), box(GUARD_X + half, GUARD_X + 4.8, GUARD_Y - 1, GUARD_Y + 8.4, n, n + 0.8), box(GUARD_X - half, GUARD_X + half, top + 1.3, GUARD_Y + 8.4, n, n + 0.8))
    a.solid("Walls", box(GUARD_X - 4.8, GUARD_X - half, GUARD_Y - 1, GUARD_Y + 8.4, s - 0.8, s), box(GUARD_X + half, GUARD_X + 4.8, GUARD_Y - 1, GUARD_Y + 8.4, s - 0.8, s), box(GUARD_X - half, GUARD_X + half, top + 1.3, GUARD_Y + 8.4, s - 0.8, s))
    # The benches of the quarry.
    for name, x, y, z, hx, hz in BENCHES[1:]:
        a.solid_box("Route", x - hx - 0.6, x + hx + 0.6, y - 3.4, y, z - hz, (z + hz + 0.3) if y < 15 else z + hz + 1.6)
    for at, yaw, high in barrier_places():
        c = np.array([[-3.0, -0.42], [3.0, -0.42], [3.0, 0.42], [-3.0, 0.42]])
        r = math.radians(yaw)
        a.solid("Route", prism([(at[0] + u * math.cos(r) + w * math.sin(r), at[2] - u * math.sin(r) + w * math.cos(r)) for u, w in c], at[1] + high, at[1] - 0.6))
    for x, z, hx, hz, y, h in PROPS:
        if h:
            y = height(SLEDGE, z)[0] if y is None else y
            a.solid_box("Props", x - hx, x + hx, y - 0.4, y + h, z - hz, z + hz)
    for x, y, z in BRAZIERS:
        a.solid("Props", prism(ngon(x, z, 0.45), y + 1.2, y - 0.1))
    with a.at("After"):
        for n, x, y, z, hx, hz in CHASM_ROUTE:
            if n.startswith("Crumble"):
                a.marker(n, (x, y, z))
        for i, z in enumerate(GUARD_BLADES_Z):
            a.marker(f"Blade_{81 + i}", (GUARD_X, GUARD_Y + BLADE_DROP, z))
        for i, (x, y, z, yaw) in enumerate(DARTS):
            a.marker(f"Dart_{81 + i}", (x, y, z), yaw)
        flames = []
        for way, w, h, places, seed, torches in sets():
            flames += sets_along(way, w, h, places, seed, torches=torches)[1]
        a.marks("Torch", [p for p in flames if p[2] >= SEAM_Z] + [t[:3] for t in GUARD_TORCHES + WALL_TORCHES], 81)
        a.marks("Brazier", [(x, y + 1.3, z) for x, y, z in BRAZIERS], 81)
        a.marks("Fall", [(67.6, -2.6, -255.0), (66.4, 1.6, -238.0), (66.0, 6.6, -218.0), (67.4, 7.8, -166.0), (68.0, 16.0, -146.0), (66.0, 16.4, -129.0), (64.0, 18.0, -104.0), (52.0, 19.2, -91.0), (36.0, 21.0, -78.0), (15.0, 20.4, -63.5), (0.0, 25.6, -36.0), (0.0, 31.4, -20.0)], 81)
        a.marks("Shaft", [(x, low + 5.5, z) for x, z, half, low, high in CHIMNEYS], 81)
        a.marker("Dawn_1", (0, 31.0, -3.0), 0)


def sets():
    return [(SLEDGE, 5.8, 4.9, SLEDGE_SETS, 1000, SLEDGE_TORCHES), (STEPS, 5.0, 5.1, STEPS_SETS, 1400, STEPS_TORCHES), (WEST, 5.0, 4.7, WEST_SETS, 1700, WEST_TORCHES),
            (LAST_WAY, 5.0, 4.7, LAST_SETS, 2000, LAST_TORCHES), (RUN[1:], 5.4, 5.0, RUN_SETS, 2400, RUN_TORCHES)]


def sledge_way(a):
    p = np.array(SLEDGE)
    for s in (-0.62, 0.62):
        for i in range(len(p) - 1):
            a.add("Wood", beam(p[i] + [s, 0.03, 0], p[i + 1] + [s, 0.03, 0], 0.20, 0.16, 1100 + i))
    for i, z in enumerate(np.arange(-266.5, -231.0, 1.25)):
        y, x = height(SLEDGE, z)
        a.add("Wood", beam((x - 1.15, y - 0.03, z + 0.05 * math.sin(i * 2.3)), (x + 1.15, y - 0.03, z - 0.05 * math.sin(i * 1.7)), 0.22, 0.14, 1110 + i))
    y, x = height(SLEDGE, -246.0)
    a.put(sledge(69.95, y + 0.02, -246.0, 180 + math.degrees(math.atan2(-2.2, 15)) , -15.0, 1150))
    y, x = height(SLEDGE, -233.0)
    # What pulled the sledges: a drum over the way, at the edge of the chasm only its rope is left.
    a.add("Rope", rope((69.6, height(SLEDGE, -244.4)[0] + 0.4, -244.3), (66.4, y + 0.16, -234.0), 0.05, 0.034, 8))
    a.put(basket(64.2, height(SLEDGE, -240)[0], -240, 1160))
    a.add(*chips(64.4, 68.4, -236, -230.4, -2.0, 24, 1161))


def crumble_stand(x, y, z, seed):
    """Two posts out of the depth on which the loose slab rests; what is left of them is too narrow to stand on."""
    parts = []
    for s in (-1, 1):
        parts.append(("Wood", beam((x + s * 1.9, -33.0, z), (x + s * 1.12, y - 0.62, z), 0.30, 0.30, seed + s)))
        parts.append(("Wood", beam((x + s * 1.12, y - 0.52, z - 1.15), (x + s * 1.12, y - 0.52, z + 1.15), 0.20, 0.20, seed + s + 3)))
        for k in (-1, 1):
            parts.append(("Wood", beam((x + s * 1.16, y - 1.75, z), (x + s * 1.12, y - 0.66, z + k * 0.95), 0.14, 0.14, seed + s + k + 6)))
        parts.append(("Rope", wrap((x + s * 1.13, y - 0.86, z), (0, 1, 0), 0.21, 3)))
    for i, low in enumerate((4.0, 11.0, 18.0)):
        w = 1.12 + 0.78 * (low / 31.0)
        parts.append(("Wood", beam((x - w - 0.3, y - low, z), (x + w + 0.3, y - low, z), 0.20, 0.22, seed + 12 + i)))
        parts.append(("Wood", beam((x - w, y - low - 0.2, z + 0.1), (x + w + 0.12, y - low - 5.4, z + 0.1), 0.15, 0.17, seed + 16 + i)))
    return parts


def chasm(a):
    for i, (n, x, y, z, hx, hz) in enumerate(CHASM_ROUTE):
        if n.startswith("Crumble"):
            a.put(crumble_stand(x, y, z, 1200 + 30 * i))
        elif n == "Rock needle":
            a.put(rough([("WallBlocks", stone(x - hx, x + hx, y - 0.55, y, z - hz, z + hz, 0.07, 0.03, 1290))]))
            a.add("Hewn", fragment(3.5, 1.3, 3.5, 1291, 1, 0.12, smooth=24).move(x, y - 1.2, z))
    for x0, x1, y, z, s in ((62.6, 69.4, -2.0, CHASM_NORTH, 1), (62.0, 70.0, GUARD_Y, CHASM_SOUTH, -1)):
        a.add("Wood", beam((x0 - 0.6, y - 0.18, z - s * 0.06), (x1 + 0.6, y - 0.18, z - s * 0.06), 0.36, 0.36, 1300 + s))
        a.add("Hewn", fragment(x1 - x0 + 1.6, 1.5, 1.5, 1302 + s, 1, 0.1, smooth=24).move((x0 + x1) / 2, y - 1.1, z - s * 0.70))
        for x in np.linspace(x0 + 0.7, x1 - 0.7, 4):
            a.add("Iron", spike(x, y, z - s * 0.06, 0.045))
    # Beams across, high over the way, with ropes that once held a bridge.
    for i, z in enumerate((-226.6, -219.0, -209.6)):
        a.add("Wood", beam((56.4, 5.2 - 0.3 * i, z), (75.6, 5.0 + 0.2 * i, z), 0.40, 0.46, 1310 + i))
        for k, s in enumerate((-1, 1)):
            a.add("Rope", rope((66 + s * 2.1, 5.0, z), (66 + s * 2.4, 0.4 - 1.6 * ((i + k) % 2), z + 0.2), 0.0, 0.036))
            a.add("Rope", wrap((66 + s * 2.1, 5.1, z), (1, 0, 0), 0.30, 3))
    for i, (x, y, z, yaw) in enumerate(((58.2, -8.0, -222.0, 60), (73.9, -12.0, -212.0, -80), (59.0, -17.0, -210.5, 100))):
        a.put(corbel_timber(x, y, z, yaw, 1330 + i))


def guarded(a):
    n, s = GUARD
    a.add("TempleFloor", floor(GUARD_X - 2.5, GUARD_X + 2.5, n - 0.3, s + 0.3, GUARD_Y + 0.004))
    a.add("Trim", border(GUARD_X - 2.5, GUARD_X + 2.5, n + 0.2, s - 0.2, GUARD_Y + 0.004, 0.4, "knot", 0.35))
    for z0, z1 in ((n - 3.75, n), (s, s + 4.9)):        # the rock lies deeper under the corridor and a little before it
        a.add("MasonFloor", box(GUARD_X - 3.9, GUARD_X + 3.9, GUARD_Y - 0.5, GUARD_Y - 0.004, z0, z1))
    corridor(a, (GUARD_X, GUARD_Y, s), 0, GUARD_WIDTH, s - n, GUARD_SPRING, GUARD_RISE, 1500, 4, low=0.0)
    for z, yaw in ((n, 180), (s, 0)):
        put = (GUARD_X, GUARD_Y, z, yaw)
        hole = Hole(0, GUARD_WIDTH, GUARD_SPRING, 0, True, 0.26, GUARD_RISE)
        a.put(wall(-5.2, 5.2, -0.3, 8.8, 1520 + yaw, holes=[hole], rough=0.05), *put)
        a.put([("WallBlocks", arch(GUARD_WIDTH, GUARD_SPRING, 0.6, 0.8, 0, 1522 + yaw, out=0.14, rise=GUARD_RISE)), ("Trim", archivolt(GUARD_WIDTH + 1.28, GUARD_SPRING, 0.36, "knot", 0.02, 0.08, base=0.0, rise=GUARD_RISE + 0.64))], *put)
    for i, z in enumerate(GUARD_BLADES_Z):
        a.put(blade_slot(1530 + i, 0.6), GUARD_X, GUARD_Y + BLADE_DROP + 0.32, z)
        a.add("TempleFloor", stone(GUARD_X - 2.4, GUARD_X + 2.4, GUARD_Y - 0.2, GUARD_Y + 0.012, z - 0.16, z + 0.16, 0.01, 0, 1535 + i, uv="plain"))
    for s in (-1, 1):
        a.put([("WallBlocks", stone(-0.62, 0.62, -0.62, 0.62, -0.2, 0.07, 0.06, 0, 1540 + s)), ("Trim", frame_rect(-0.42, 0.42, -0.42, 0.42, 0.14, "knot", 0.075, 0.03, 0.4)), ("Trim", rosette_wall(0, 0, 0.07, 0.8))],
              GUARD_X + s * GUARD_WIDTH / 2, GUARD_Y + 1.2, GUARD_DARTS_Z, 90 if s < 0 else -90)
    for i, (x, y, z, yaw) in enumerate(GUARD_TORCHES):
        a.put(torch(0.45, 1550 + i), x, y, z, yaw)


def rough_stairs(a):
    """Logs across the slope, held by stakes, their heads just over the ground."""
    p, q = np.array(STEPS[0]), np.array(STEPS[1])
    n = 14
    for i in range(1, n):
        m = p + (q - p) * i / n
        a.add("Wood", tube([m + [-1.75, -0.07, 0.1], m + [0, -0.06, 0], m + [1.75, -0.07, -0.1]], [0.12, 0.13, 0.11], 8, scale=2.2, tone=(i * 0.37) % 1.0, wear=0.8))
        for s in (-1, 1):
            a.add("Wood", tube([m + [s * 1.35, -0.3, 0.17], m + [s * 1.35, 0.13, 0.17]], [0.05, 0.045], 6, scale=1.0))


def bridge(a):
    x, half, y = BRIDGE_X, BRIDGE_HALF, 6.0
    z0, z1, low = CAVERN_PIT
    a.add(*boards(x - half, x + half, z0 - 0.5, z1 + 0.5, y + 0.012, 0.10, 1600, "x", 0.03, 0.16))
    for s in (-1, 0, 1):
        a.add("Wood", beam((x + s * 1.35, y - 0.28, z0 - 0.7), (x + s * 1.35, y - 0.28, z1 + 0.7), 0.26, 0.34, 1610 + s))
    for i, z in enumerate(np.linspace(z0 + 2.4, z1 - 2.4, 4)):
        a.add("Wood", beam((x - half - 0.35, y - 0.62, z), (x + half + 0.35, y - 0.62, z), 0.32, 0.34, 1620 + i))
        for s in (-1, 1):
            a.add("Wood", beam((x + s * 3.4, low - 0.2, z), (x + s * 1.45, y - 0.75, z), 0.32, 0.32, 1630 + 2 * i + s))
        for k, h in enumerate((6.0, 12.0, 18.0)):
            w = 1.45 + 1.95 * h / 23.0
            a.add("Wood", beam((x - w - 0.35, y - h, z), (x + w + 0.35, y - h, z), 0.22, 0.24, 1650 + 4 * i + k))
            w0 = 1.45 + 1.95 * max(h - 6.0, 0.8) / 23.0
            a.add("Wood", beam((x - w, y - h, z + 0.18), (x + w0, y - max(h - 6.0, 0.9), z + 0.18), 0.16, 0.18, 1670 + 4 * i + k), beam((x + w, y - h, z - 0.18), (x - w0, y - max(h - 6.0, 0.9), z - 0.18), 0.16, 0.18, 1690 + 4 * i + k))
    zs = np.linspace(z0 + 2.4, z1 - 2.4, 4)
    for s in (-1, 1):
        for i in range(3):
            a.add("Wood", beam((x + s * 1.75, y - 6.2, zs[i]), (x + s * 1.5, y - 1.0, zs[i + 1]), 0.16, 0.18, 1710 + 3 * i + s))
        posts = [z0 + 0.2, *zs, z1 - 0.2]
        for i, z in enumerate(posts):
            a.add("Wood", beam((x + s * (half + 0.08), y - 0.75, z), (x + s * (half + 0.16), y + 1.02, z), 0.13, 0.13, 1730 + 7 * s + i))
        for i in range(len(posts) - 1):
            if (s, i) == (1, 2):      # torn
                a.add("Rope", rope((x + half + 0.15, y + 0.9, posts[i]), (x + half + 0.35, y - 1.5, posts[i] + 0.3), 0.0, 0.036))
                continue
            a.add("Rope", rope((x + s * (half + 0.15), y + 0.9, posts[i]), (x + s * (half + 0.15), y + 0.9, posts[i + 1]), 0.16, 0.036))


def cavern(a):
    bridge(a)
    for z, s in ((CAVERN_PIT[0], 1), (CAVERN_PIT[1], -1)):
        for x0, x1 in ((57.4, BRIDGE_X - BRIDGE_HALF - 0.3), (BRIDGE_X + BRIDGE_HALF + 0.3, 78.6)):
            r = rng(int(x0 * 10 + z))
            x = x0
            while x < x1 - 0.3:
                w = min(r.uniform(0.7, 1.5), x1 - x)
                a.add("MasonStone", fragment(w * 1.05, 0.75, 0.9, int(x * 100), 2, 0.12, smooth=26).move(x + w / 2, 6.0 - 0.30 + r.uniform(-0.03, 0.05), z - s * 0.26))
                x += w
    a.put(stack(61.2, 6.0, -122.2, 4, 1800, 2, 3, (1.0, 0.6, 0.8)) + stack(77.6, 6.0, -128.0, 88, 1810, 2, 2, (1.2, 0.62, 0.9)) + half_cut(58.2, 6.0, -130.6, 1.35, 70, 1820))
    for i, way in enumerate(CAVERN_SIDES):
        a.put(sets_along(way, 3.2, 3.5, [2.8], 1830 + 40 * i, cover=False)[0])
    a.add(*chips(58, 78, -136.5, -121.5, 6.0, 120, 1840))
    a.add("Rubble", mound(56.8, 60.4, -124.0, -120.4, 6.0, 0.5, 1841, 12), mound(75.6, 79.4, -137.0, -134.0, 6.0, 0.4, 1842, 12))
    # A great beam under the roof, with a tackle over the pit.
    a.add("Wood", beam((55.8, 16.6, -143.4), (80.2, 16.9, -143.4), 0.5, 0.56, 1850), beam((57.0, 12.2, -143.4), (61.2, 16.4, -143.4), 0.3, 0.32, 1851), beam((79.0, 12.4, -143.4), (74.8, 16.5, -143.4), 0.3, 0.32, 1852))
    a.put(pulley(73.0, 16.45, -143.4, 0, 1.6))
    a.add("Rope", rope((73.24, 15.8, -143.4), (73.24, 2.2, -143.4), 0.0, 0.04), rope((72.76, 15.8, -143.4), (77.4, 8.4, -138.2), 0.0, 0.04), wrap((73.0, 16.75, -143.4), (1, 0, 0), 0.40, 4, 0.04))
    a.add("MasonBlocks", stone(-0.7, 0.7, -0.9, 0.0, -0.5, 0.5, 0.06, 0.01, 1853).rot(25).move(73.24, 1.55, -143.4))
    for u in (-1, 1):
        for w in (-1, 1):
            q = basis(25) @ np.array([u * 0.6, -0.1, w * 0.42])
            a.add("Rope", rope((73.24, 2.25, -143.4), (73.24 + q[0], 1.55 + q[1], -143.4 + q[2]), 0.0, 0.03))


def quarry(a):
    for i, (n, x, y, z, hx, hz) in enumerate(BENCHES[1:]):
        front = z - hz
        # The cut face: the grooves in which the wedges stood, and blocks half out of the bench.
        r = rng(1900 + i)
        for u in np.arange(x - 5.6, x + 5.8, 0.42):
            if r.random() < 0.8:
                a.add("Iron" if r.random() < 0.25 else "MasonStone", stone(u - 0.05, u + 0.05, y - 0.05, y + 0.05, front + 0.75, front + 0.93, 0.012, 0, int(u * 100), uv="plain", scale=1.0))
        a.add("Hewn", *[fragment(w, h, 0.5, 1910 + 10 * i + k, 1, 0.08, smooth=24).move(u, y - 3.0 + h / 2 + low, front - 0.02) for k, (u, w, h, low) in enumerate(((x - 5.6, 2.6, 2.7, 0.0), (x + 4.9, 3.2, 1.5, 0.0), (x + 5.6, 2.2, 1.3, 1.5)))])
    a.put(half_cut(69.2, 6.0, -114.4, 1.35, 200, 1930) + stack(59.0, 9.0, -108.0, 90, 1931, 2, 2, (0.9, 0.55, 0.8)))
    a.add(*ladder((69.9, 6.0, -112.0), (70.1, 9.6, -110.75), 0.5, 1940))
    a.add(*ladder((58.2, 12.0, -102.6), (58.0, 15.9, -101.0), 0.5, 1941))
    a.add("Wood", beam((55.8, 19.6, -104.4), (72.2, 19.8, -104.4), 0.44, 0.5, 1942))
    a.put(pulley(66.6, 19.4, -104.4, 0, 1.3))
    a.add("Rope", rope((66.8, 18.9, -104.4), (66.8, 13.4, -104.4), 0.0, 0.036), rope((66.4, 18.9, -104.4), (70.9, 12.6, -105.0), 0.2, 0.036, 7))
    a.put([iron_hook(66.8, 13.45, -104.4, 1.4)])
    a.put(turned(pick(), 62.0, 9.02, -109.9, 30) + turned(pick(), 66.5, 12.02, -103.0, 130) + basket(68.6, 12.0, -102.4, 1950) + basket(60.2, 6.0, -112.2, 1951))
    a.add(*chips(58, 70, -115.5, -111.2, 6.0, 60, 1952))
    a.add(*chips(58, 70, -110.8, -106.2, 9.0, 40, 1953))
    a.add(*chips(58, 70, -105.8, -101.2, 12.0, 40, 1954))


def hall(a):
    y = HALL[1]
    a.put(stack(28.6, y, -84.0, 0, 2200, 2, 2, (1.1, 0.55, 0.9)) + half_cut(46.2, y, -78.8, 1.2, 160, 2201))
    a.put(turned(pick(), 34.4, y + 0.01, -79.6, 70) + basket(33.6, y, -74.6, 2202) + basket(38.2, y, -83.8, 2203))
    for i, (x, z) in enumerate(HALL_PILLARS):       # wedged timbers beside the pillars that began to give
        for s in (-1, 1):
            if (i + (s > 0)) % 3:
                a.add("Wood", beam((x + s * 1.75, y - 0.1, z + 0.5 * s), (x + s * 1.65, y + 5.5, z + 0.4 * s), 0.28, 0.28, 2210 + 4 * i + s))
                a.add("Wood", stone(-0.55, 0.55, 5.45, 5.72, -0.22, 0.22, 0.02, 0, 2230 + i, uv="plain", scale=2.0).move(x + s * 1.65, y, z + 0.4 * s))
    a.add(*chips(26, 46, -85, -71, y, 90, 2240))


def last_way(a):
    for i, (at, yaw, high) in enumerate(barrier_places()):
        r = rng(2300 + i)
        x, parts = -2.75, []
        while x < 2.7:
            w = min(r.uniform(0.9, 1.4), 2.75 - x)
            parts.append(stone(x + 0.012, x + w - 0.012, -0.1, high - 0.02 + r.uniform(-0.05, 0.02), -0.42, 0.42, 0.06, 0.025, int(r.integers(1e6))))
            x += w
        a.add("MasonBlocks", merge(parts).rot(yaw).move(*at))
        a.add(*chips(at[0] - 2, at[0] + 2, at[2] - 2, at[2] + 2, at[1], 16, 2310 + i))


def loft(a):
    x, y, z = LOFT[0], LOFT[1], LOFT[2]
    a.put(turned(windlass(0, 0, 0, 0, 2520), 2.35, y, -6.2, 0))
    a.put(stack(-2.4, y, -9.4, 90, 2530, 2, 2, (1.2, 0.6, 0.9)))
    a.put(basket(-2.9, y, -6.6, 2531))
    a.add("Rope", *[ring3((0, 0, 0), 0.34 - 0.03 * k, 0.034, 16).rot(0, 90).move(-2.7, y + 0.04 + 0.055 * k, -5.2) for k in range(4)])
    a.add(*chips(-3, 3, -12, -2, y, 40, 2532))


def build(a):
    rock(a, "gallery")
    for i, (way, w, h, places, seed, torches) in enumerate(sets()):
        a.put(sets_along(way, w, h, places, seed, torches=torches, broken={3: (4,)}.get(i, ()), lean={0: (3,), 3: (2,), 4: (4,)}.get(i, ()))[0])
    sledge_way(a)
    chasm(a)
    guarded(a)
    rough_stairs(a)
    cavern(a)
    quarry(a)
    hall(a)
    last_way(a)
    loft(a)
    for i, t in enumerate(WALL_TORCHES):
        a.put(wall_torch(*t, 2600 + i))
    for i, (x, y, z) in enumerate(BRAZIERS):
        a.put(fire_basket(2620 + i), x, y, z)
