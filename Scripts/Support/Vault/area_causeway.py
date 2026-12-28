"""Causeway: the vast cavern x -32..32, z -114..-190 with the bridge at -30 and the four kneeling statues."""
from vault_rooms import *
from vault_kit import _unit
from vault_sculpt import FIGURES, kneeling, picture
from vault_layout import *

NAME = "Causeway"
RAIL = 0.95
DEEP = -75.0


def deck(a, z0, z1, half=3.0):
    a.solid_box("Floor", -half, half, -31.4, -30, z0, z1)


def rails(a, z0, z1, half=3.0):
    for side in (-1, 1):
        a.solid_box("Parapets", side * half, side * (half - 0.4), -30.2, -30 + RAIL, z0, z1)


def layout(a):
    deck(a, -118, -114)
    rails(a, -117.4, -114)
    deck(a, -160, -142, 9.0)
    for z0, z1 in NORTH_WHOLE:
        deck(a, z0, z1)
        rails(a, z0 + (0.3 if z0 > -190 else 0), z1 - 0.3)
    # Rim of the central platform. The openings are the bridge ends and, on the way out, the place of the jump to the statue.
    for side in (-1, 1):
        a.solid_box("Parapets", side * 9, side * 3, -30.2, -30 + RAIL, -160, -159.6)
    a.solid_box("Parapets", -9, -3, -30.2, -30 + RAIL, -142.4, -142)
    a.solid_box("Parapets", -9, -8.6, -30.2, -30 + RAIL, -160, -142)
    a.solid_box("Parapets", 8.6, 9, -30.2, -30 + RAIL, -160, -146)
    with a.at("Before"):
        a.solid_box("Parapets", 8.6, 9, -30.2, -30 + RAIL, -146, -142)
        a.solid_box("Parapets", 3, 9, -30.2, -30 + RAIL, -142.4, -142)
        deck(a, -142, -118)
        rails(a, -142, -117.4)
        edges = [(-185.5, -181.5), (-178.5, -172.4), (-170.0, -160.0)]
        for z0, z1 in edges:
            deck(a, z0, z1)
            rails(a, z0 - 0.3, z1 + (0.3 if z1 < -160 else 0))
    # The cavern: far walls, roof and a floor deep in the mist that only catches what falls.
    a.solid("Walls", box(-34, -32, DEEP - 2, 2, -192, -112), box(32, 34, DEEP - 2, 2, -192, -112), box(-34, 34, 0, 2, -192, -112), box(-34, 34, DEEP - 2, DEEP, -192, -112))
    a.solid("Walls", box(-32, -2.5, DEEP, 0, -114, -112.8), box(2.5, 32, DEEP, 0, -114, -112.8), box(-2.5, 2.5, -23.5, 0, -114, -112.8), box(-2.5, 2.5, DEEP, -31.5, -114, -112.8))
    a.solid("Walls", box(-32, -2, DEEP, 0, -191.4, -190), box(2, 32, DEEP, 0, -191.4, -190), box(-2, 2, -24.4, 0, -191.4, -190), box(-2, 2, DEEP, -31.4, -191.4, -190))
    for name, (x, z) in STATUES.items():
        s = 1 if x > 0 else -1
        t = 1 if z > -150 else -1                    # the bowls are held on the side of the central platform
        a.solid("Statues", prism(ngon(s * 19.2, z + t * 1.7, 3.6), -21.6, DEEP), prism(ngon(s * 18.2, z + t * 1.7, 1.9), -12.5, -21.6))
        a.solid("Statues", prism(ngon(s * 11.0, z - t * 4.0, 2.165), -27.5, -29.2))
    with a.at("After"):
        n, x, y, z, hx, hz = STATUE_ROUTE[0]
        a.solid_box("Route", x - hx, x + hx, DEEP, y, z - hz, z + hz)
        for (n, x, y, z, hx, hz), low in zip(STATUE_ROUTE[2:5], (1.6, 1.8, 3.0)):
            a.solid_box("Route", x - hx, x + hx, y - low, y, z - hz, z + hz)
        for n, x, y, z, hx, hz in STATUE_ROUTE[5:]:
            a.solid_box("Route", x - hx, x + hx, y - 1.4, y, z - hz, z + hz)
        a.solid_box("Route", 11.1, 13.3, -24.35, -23.32, -121.2, -114)      # the beam reaches the wall
        a.solid_box("Route", 5.4, 8.6, -26.4, -25.0, -115.4, -114)          # and so does the ledge
        for i, p in enumerate(NORTH_CRUMBLE):
            a.marker(f"Crumble_Bridge_{i + 1}", p)
        a.marks("Fall", [(-4.0, -2.0, -150.0), (5.0, -2.0, -156.0), (0.0, -2.0, -172.0), (9.0, -2.0, -126.0), (-6.0, -2.0, -183.0), (14.0, -2.0, -140.0)], 41)
    with a.at("Before"):
        a.marker("Brazier_41", (11.0, -26.9, -132.0))   # the fire in the bowl of the smith goes out with the collapse
    a.marker("Brazier_42", (-11.0, -26.9, -132.0))
    a.marker("Brazier_43", (11.0, -26.9, -170.0))
    a.marker("Brazier_44", (-11.0, -26.9, -170.0))
    a.marks("Brazier", [(-7.4, -28.55, -143.6), (-7.4, -28.55, -158.4), (7.4, -28.55, -158.4)], 45)
    a.marks("Torch", [(-3.7, -26.7, -114.55), (3.7, -26.7, -114.55), (-3.2, -26.7, -189.45), (3.2, -26.7, -189.45)], 41)
    a.marks("Drip", [(-14.0, -2.0, -140.0), (12.0, -2.0, -160.0), (-8.0, -2.0, -182.0)], 41)


SOUTH = (0.0, -30.0, -114.0, 180)
NORTH = (0.0, -30.0, -190.0, 0)


def cavern(a):
    """The rock around it all: one shell over the sides and the roof, two end walls with the gates in them."""
    def shell(s, t):
        g = math.pi * (1 - t)
        c, q = np.cos(g), np.sin(g)
        x = 33.5 * np.sign(c) * np.abs(c) ** 0.42
        y = -77 + 76.5 * np.abs(q) ** 0.55
        z = -109.5 - 85 * s
        wide = 2.2 * fbm(np.stack([x * 0.05, y * 0.05, z * 0.05], 1), 2, 5)
        return np.stack([x - np.sign(x) * np.abs(wide), y - np.abs(wide) * np.clip(q, 0, 1) ** 4, z], 1)

    def inward(s, t):
        g = math.pi * (1 - t)
        n = np.stack([-np.cos(g) * 1.0, -np.abs(np.sin(g)) ** 3 * 1.2, np.zeros_like(g)], 1)
        return _unit(n)

    m = rock_sheet(shell, 68, 150, inward, 2.6, 6.5, 11, scale=7.0)
    mid = m.v[m.f].mean(1)
    m.f = m.f[(mid[:, 2] < -112.6) | (np.abs(mid[:, 0]) > 17.5)]          # the great stair stands there
    a.add("Rock", m)
    for z, look, seed in ((-112.6, -1, 12), (-191.4, 1, 13)):
        gate = 2.7 if look < 0 else 2.2

        def p(s, t, z=z):
            return np.stack([-34 + 68 * s, -77 + 82 * t, np.full_like(s, z)], 1)

        def keep(q):
            d = np.maximum(np.abs(q[:, 0]) - 10.5, np.maximum(q[:, 1] + 11.0, -40.0 - q[:, 1]))
            return np.clip(d / 4.0, 0, 1) * 1.0 + 0.0

        m = rock_sheet(p, 58, 66, lambda s, t: np.tile([0, 0, look], (len(s), 1)), 4.0, 6.5, seed, keep=keep, scale=7.0)
        if look < 0:                                                          # and must not see the relief of this wall
            near = (np.abs(m.v[:, 0]) < 17.5) & (m.v[:, 1] > -34)
            m.v[near, 2] = np.minimum(m.v[near, 2], -112.6)
        mid = m.v[m.f].mean(1)
        hole = (np.abs(mid[:, 0]) < gate + 0.7) & (mid[:, 1] > -31.6) & (mid[:, 1] < -22.6)
        m.f = m.f[~hole]
        a.add("Rock", m)
    # Stalactites, thick at the sides, thin over the bridge.
    r = rng(14)
    for i in range(64):
        x, z = r.uniform(-27, 27), r.uniform(-187, -117)
        if abs(x) < 5 and r.random() < 0.6:
            continue
        long = r.uniform(3, 10) * (0.6 + abs(x) / 30)
        top = -0.5 - 14 * max(abs(x) / 30 - 0.55, 0) ** 1.2
        w = long * r.uniform(0.10, 0.17)
        ring = [(w * q, -h * long) for q, h in ((1.7, -0.15), (1.15, 0.0), (0.80, 0.16), (0.52, 0.36), (0.33, 0.58), (0.16, 0.82), (0.01, 1.0))]
        m = lathe(ring, 9, repeat=3.0)
        wob = fbm(m.v * [0.9 / w, 0.5, 0.9 / w] + i, 2, 20 + i)
        m.v[:, [0, 2]] *= (1 + 0.28 * wob)[:, None].astype(np.float32)
        m.v[:, [0, 2]] += (m.v[:, 1:2] * r.uniform(-0.06, 0.06, 2)).astype(np.float32)
        m.n = smooth_normals(m.v, m.f)
        a.add("Rock", harden(m, 38).tone(r.uniform(0.3, 0.7)).move(x, top, z))


def portal(a, put, w, spring, rise, depth, seed):
    """Front of a gate in the living rock: masonry with a ragged outline, pilasters, a chain frieze and a broken gable."""
    r = rng(seed)
    edge = lambda x, y: abs(x) < 10.2 + 1.5 * math.sin(y * 0.9 + seed) + 0.8 * math.sin(y * 2.3) - max(y - 13, 0) * 0.9 and y < 19.5 + 1.2 * math.sin(x * 1.3 + seed)
    a.put(wall(-13, 13, -9, 21, seed, course=1.0, width=(1.3, 2.5), holes=[Hole(0, w, spring, 0.0, True, 0.3, rise)], inside=edge, rough=0.05, back=False), *put)
    a.put(wall(-w / 2 - 0.6, w / 2 + 0.6, -9, 0, seed + 1, course=1.0), *put)
    a.put([("WallBlocks", arch(w, spring, 0.9, depth, 0, seed + 2, out=0.25, rise=rise)),
           ("Trim", archivolt(w + 1.95, spring, 0.6, "chain", 0.10, 0.12, base=0.0, rise=rise + 0.97))], *put)
    for x in (-5.1, 5.1, -8.8, 8.8):
        big = abs(x) < 6
        a.put(pilaster(x, 0, 11.2, 1.5 if big else 1.2, 0.55 if big else 0.35, seed + int(x) + 9), *put)
    line = [(-9.7, 0.0), (9.7, 0.0)]
    a.put([("Trim", band(line, 11.4, 0.85, "chain", seed=seed, out=0.42)), ("Trim", cornice(line, 12.6, 1.3, seed=seed))], *put)
    a.put([("WallBlocks", blocks_along(19.4, 11.2, 12.65, -0.2, 0.41, 0, 1.6, seed + 3).move(-9.7, 0, 0))], *put)
    a.put([("Trim", rosette_wall(x, 9.1, 0.06, 1.5)) for x in (-3.0, 3.0)], *put)
    for x in (-6.95, 6.95):
        a.put(banner(1.9, 5.2, seed + int(x)), *on(put, x, 9.6, 0.42))


def pier(x, z, hx, hz, top, low, seed, flare=0.0):
    """Pillar of a bridge that goes down into the mist."""
    r = rng(seed)
    cs = []
    y = top
    i = 0
    while y > low:
        h = r.uniform(1.2, 1.7)
        grow = 0.012 * (top - y)
        head = flare * max(0.0, 1 - (top - y) / 3.2) ** 1.4
        a, b = hx + grow, hz + grow + head
        cut = (r.uniform(-0.25, 0.25) + (0.0 if i % 2 else 0.1)) * a
        for x0, x1 in ((-a, cut), (cut, a)):
            c = corners_of(x0 + 0.006, x1 - 0.006, y - h + 0.006, y - 0.006, -b, b)
            c += r.uniform(-0.03, 0.03, c.shape)
            cs.append(c)
        y -= h
        i += 1
    return [("WallBlocks", hexas(np.array(cs), 0.09, seed).move(x, 0, z))]


def bridge(a, z0, z1, seed, half=3.0, rail=(True, True), torn=(False, False), carry=True):
    """A piece of the bridge from z0 (north) to z1: floor, edge stones, an arch under it, the parapets of the collision are built apart."""
    out = [("TempleFloor", floor(-half, half, z0, z1, -30.0))]
    length = z1 - z0
    out.append(("Trim", border(-half, half, z0, z1, -30.0, 0.4, "knot", 0.42)) if length > 3 else ("Trim", None))
    for s in (-1, 1):
        row = blocks_along(length, -1.35, -0.014, -0.9, 0.16, 0, 1.5, seed + s, 0.07)
        if s > 0:
            out.append(("WallBlocks", row.rot(90).move(half, -30, z1)))
            line = [(half + 0.17, z1), (half + 0.17, z0)]
        else:
            out.append(("WallBlocks", row.rot(-90).move(-half, -30, z0)))
            line = [(-half - 0.17, z0), (-half - 0.17, z1)]
        v0, v1, aspect = TRIM["chain"]
        out.append(("Trim", run(line, -31.05, p_plain(0.62, 0.0), "chain", height=0.62, seed=seed)))
    out += [(m, g.move(0, -30.0, (z0 + z1) / 2)) for m, g in slab_block(0, 0, 0, half - 0.8, length / 2, 1.25, seed + 4)]
    if torn[0]:
        out.append(("WallBlocks", curb((-half, z0), (half, z0), -30.0, seed + 5, high=1.3, depth=0.6, over=0.12)))
    if torn[1]:
        out.append(("WallBlocks", curb((half, z1), (-half, z1), -30.0, seed + 6, high=1.3, depth=0.6, over=0.12)))
    return out


def span(z0, z1, seed, rise=None, half=2.7):
    """The arch that carries the bridge between two piers."""
    w = z1 - z0
    out = []
    for k in range(3):
        x0 = -half + k * 2 * half / 3
        m = arch(w, 0, 0.95, 2 * half / 3 - 0.02, 0, seed + k, out=0.0, jambs=False, rise=rise or min(w * 0.42, 6.5), proud=0)
        out.append(("WallBlocks", m.rot(-90).move(x0, 0, 0)))
    y = -31.3 - 0.95 - (rise or min(w * 0.42, 6.5))
    return [(m, g.move(0, y, (z0 + z1) / 2)) for m, g in out]


def railing(a, z0, z1, seed, half=3.0):
    a.put(parapet((half, z1), (half, z0), 0, 0, seed), 0, -30, 0)
    a.put(parapet((-half, z0), (-half, z1), 0, 0, seed + 3), 0, -30, 0)


def statues(a):
    for i, (name, (x, z)) in enumerate(STATUES.items()):
        s = 1 if x > 0 else -1
        t = 1 if z > -150 else -1
        a.put(kneeling(name, x, z, t))
        # the block it kneels on, and the rock under that
        k = FIGURES[name]
        low = -21.35 - (picture("Statue" + name, 2).shape[0] * 2 - k["shoulder"][1]) * k["sy"]
        along = (k["shoulder"][0] - k["mid"]) * k["sx"]
        mid = z - t * 1.6 - s * along
        a.put(platform(s * 16.4, low + 0.4, mid, 9.2, 11.5, low - 5.5, 300 + 10 * i, rows=2, trim="chain"))
        a.put(platform(s * 16.8, low - 5.2, mid, 9.8, 12.0, -76, 305 + 10 * i, rows=7))
        # the bowl of fire
        fire = bowl(2.12, 0, 1.62, 310 + i, coals=40, thick=0.16)
        cold = [(m, g if m != "Coal" else g.mask(0.0)) for m, g in fire]
        where = (s * 11.0, -27.5, z - t * 4.0)
        if name == "Smith":
            with a.at("Before"):
                a.put([(m, g.copy()) for m, g in bowl(2.12, 0, 1.62, 310 + i, coals=40, thick=0.16)], *where)
            with a.at("After"):
                a.put(cold, *where)
                a.add("Rubble", mound(where[0] - 1.9, where[0] + 1.9, where[2] - 1.9, where[2] + 1.9, -27.62, 0.10, 330, 8))
        else:
            a.put(fire, *where)
        # carved plates of armor on the arm: flat, so that they can carry a climber
        p = lambda px, pz: (s * px, z - t * pz)
        for j, (px, pz, y, hx, hz, thick) in enumerate(((14.2, 4.6, -25.7, 1.1, 1.1, 1.0), (16.6, 5.05, -24.1, 1.1, 1.05, 1.1), (16.6, 1.6, -21.0, 1.5, 1.5, 1.2))):
            q = p(px, pz)
            a.put(platform(q[0], y, q[1], hx, hz, y - thick, 340 + 10 * i + j, rows=1, trim="chain" if j == 2 else "knot"))


def colossal_chains(a):
    """What is left of a giant chain, the oldest thing in the vault: it hangs from the roof on both sides of the platform."""
    for i, (p, q, sag) in enumerate((((-22, -3, -143), (-30, -26, -158), 6.0), ((23, -3, -157), (30.5, -30, -147), 7.0), ((-12, -1.5, -166), (13, -2.0, -160), 9.0))):
        a.add("Iron", chain(catenary(p, q, sag, 18), 3.0, 1.9, 0.34, 8, 6, twist=0.4).uvs(0.5))
    for i, (x, z, low) in enumerate(((-13.5, -150.5, -21.0), (14.0, -152.5, -17.5), (21.0, -140.0, -14.0))):
        path = [(x, -1.0, z), (x + 0.2, (low - 1) / 2, z + 0.1), (x + 0.1, low, z)]
        a.add("Iron", chain(path, 3.0, 1.9, 0.34, 8, 6).uvs(0.5))


def mist(a):
    for i, (y, d) in enumerate(((-52.0, 0.35), (-56.0, 0.6), (-60.5, 0.85), (-65.0, 1.0))):
        m = quad_plane((-34, y, -192), (68, 0, 0), (0, 0, 80), 8, 10, (0, 1, 0), 8.0)
        a.add("Mist", m.mask(d), chunked=False)
    a.add("Rock", quad_plane((-34, -74, -192), (68, 0, 0), (0, 0, 80), 6, 8, (0, 1, 0), 8.0))


def build(a):
    cavern(a)
    portal(a, SOUTH, 5.0, 4.0, 2.45, 1.3, 30)
    portal(a, NORTH, 4.0, 3.6, 1.95, 1.5, 50)
    a.add("TempleFloor", floor(-2.5, 2.5, -114, -112.6, -30.0))
    statues(a)
    colossal_chains(a)
    mist(a)
    # Whole pieces of the bridge and what carries them.
    a.put(bridge(a, -118, -114, 60, torn=(False, False)))
    a.put(corbel(-1.6, -31.35, -114, 180, 3.4, 1.4, 3.6, 61) + corbel(1.6, -31.35, -114, 180, 3.4, 1.4, 3.6, 62))
    railing(a, -117.4, -114, 63)
    a.put(corbel(-1.4, -31.35, -190, 0, 3.8, 1.3, 3.8, 64) + corbel(1.4, -31.35, -190, 0, 3.8, 1.3, 3.8, 65))
    for i, (z0, z1) in enumerate(NORTH_WHOLE):
        a.put(bridge(a, z0, z1, 70 + 10 * i))
        railing(a, z0 + (0.3 if z0 > -190 else 0), z1 - 0.3, 74 + 10 * i)
        if i:
            a.put(pier(0, (z0 + z1) / 2, 2.6, 1.0 if i == 2 else 1.25, -31.25, -74, 77 + i))
    # The central platform.
    a.put(landing(-9, 9, -160, -142, -30, 1.4, 90))
    a.add("Trim", ring_border(0, -151, 6.6, -30, 0.7, "chain", 64), ring_border(0, -151, 3.4, -30, 0.5, "knot", 40), ring_border(0, -151, 1.0, -30, 0.5, "rosette", 24))
    for side, line in enumerate(([(-9.02, -142.0), (9.02, -142.0)], [(9.02, -142.0), (9.02, -160.0)], [(9.02, -160.0), (-9.02, -160.0)], [(-9.02, -160.0), (-9.02, -142.0)])):
        a.add("Trim", run(line, -31.05, p_plain(0.62, 0.03), "chain", height=0.62, seed=side))
    a.put(pier(0, -151, 6.4, 6.4, -34.4, -74, 91))
    for i in range(4):                       # a crown of brackets under the platform
        for k in (-6.4, -2.2, 2.2, 6.4):
            yaw = i * 90
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            a.put(corbel(k * c + 6.3 * s, -31.4, -151 - k * s + 6.3 * c, yaw, 2.5, 1.5, 3.2, 92 + 4 * i))
    a.put(parapet((9, -159.6), (3, -159.6), 0, 0, 100) + parapet((-3, -159.6), (-9, -159.6), 0, 0, 101), 0, -30, 0)
    a.put(parapet((-3, -142.0), (-9, -142.0), 0, 0, 102), 0, -30, 0)
    a.put(parapet((-9, -160), (-9, -142), 0, 0, 103) + parapet((9, -146), (9, -160), 0, 0, 104), 0, -30, 0)

    def facing(p):
        if name_of(a, p) in ("Brazier_41", "Brazier_42", "Brazier_43", "Brazier_44"):
            return None
        return 180 if p[2] > -120 else 0

    fires(a, facing)
    with a.at("Before"):
        a.put(parapet((9, -142), (9, -146), 0, 0, 105) + parapet((9, -142.0), (3, -142.0), 0, 0, 106), 0, -30, 0)
        a.put(bridge(a, -142, -118, 110))
        railing(a, -142, -117.4, 114)
        a.put(pier(0, -130, 2.6, 1.3, -31.25, -74, 117))
        a.put(span(-128.7, -118.4, 118) + span(-141.6, -131.3, 121))
        for i, (z0, z1) in enumerate([(-185.5, -181.5), (-178.5, -172.4), (-170.0, -160.0)]):
            a.put(bridge(a, z0, z1, 130 + 10 * i))
            railing(a, z0 - 0.3, z1 + (0.3 if z1 < -160 else 0), 134 + 10 * i)
        a.put(span(-189.4, -181.3, 160) + span(-178.8, -172.2, 163) + span(-170.2, -160.4, 166))
    with a.at("After"):
        wreck(a)


def name_of(a, p):
    return next((n for _, n, q, _ in a.markers if q == p), "")


def wreck(a):
    # Torn ends of the bridge.
    edge = [(-118.0, "n"), (-142.0, "s"), (-185.5, "s"), (-181.5, "n"), (-178.5, "s"), (-172.4, "n"), (-170.0, "s"), (-160.0, "n")]
    for i, (z, look) in enumerate(edge):
        line = ((-3.0, z), (3.0, z)) if look == "n" else ((3.0, z), (-3.0, z))
        a.add("WallBlocks", curb(*line, -30.0, 200 + i, depth=0.6, high=1.35, over=0.16))
    a.add("WallBlocks", curb((9.0, -146.0), (9.0, -142.0), -30.0, 210, high=1.3), curb((9.0, -142.0), (3.0, -142.0), -30.0, 211, high=1.3))
    a.put(pier(0.3, -130.3, 2.6, 1.3, -44.0, -74, 212))
    a.add("WallBlocks", *rubble(-2.6, 3.0, -131.6, -129.0, -44.2, -43.2, 213, 8, (0.6, 1.3)))
    n, x, y, z, hx, hz = STATUE_ROUTE[0]
    a.put(platform(x, y, z, hx, hz, y - 1.5, 214, rows=1, trim="chain") + pier(x, z, hx - 0.06, hz - 0.06, y - 1.5, -74, 215))
    n, x, y, z, hx, hz = STATUE_ROUTE[5]
    a.put(platform(x, y, z, hx, hz, y - 1.4, 216, rows=1, trim="knot"))
    a.add("WallBlocks", blocks_along(8.0, -1.35, -0.32, -1.1, 1.1, 0.0, 2.7, 217, 0.09).rot(90).move(x, y, -113.6))
    n, x, y, z, hx, hz = STATUE_ROUTE[6]
    a.put(platform(x, y, z, hx, hz, y - 1.4, 218, rows=1, trim="chain"))
    a.add("WallBlocks", blocks_along(2 * hx, -1.4, -0.01, 0.0, 1.8, 0, 1.6, 219, 0.08).move(x - hx, y, -115.6))
    a.put(corbel(x - 0.9, y - 1.4, -114.0, 180, 3.8, 1.2, 3.4, 220) + corbel(x + 0.9, y - 1.4, -114.0, 180, 3.8, 1.2, 3.4, 221))
    a.add(*debris(-8, 8, -159, -143, -30, 70, 222, (0.08, 0.24)))
    a.add(*debris(-2.4, 2.4, -189, -186, -30, 14, 223))
