"""Causeway: the vast cavern x -32..32, z -114..-190 with the bridge at -30 and the four kneeling statues."""
from vault_rooms import *
from vault_kit import _unit
from vault_sculpt import FIGURES, kneeling, picture
from vault_layout import *

NAME = "Causeway"
RAIL = 0.95
DEEP = -75.0
STRIP = 3.2                 # the floor beside the break, which is black with powder when the bridge is gone
TORN = (-46.0, -39.0)       # what is left of the pier in the gap, and of the northern half of the one under the platform


def climbs():
    """Where stones that carry the rim of the platform stand out so far that one can climb over them: (x, z) of their middle."""
    return [(s * 8.7, z) for s in (-1, 1) for z in CLIMBS_Z]


def deck(a, z0, z1, half=3.0):
    a.solid_box("Floor", -half, half, -31.4, -30, z0, z1)


def rails(a, z0, z1, half=3.0):
    for side in (-1, 1):
        a.solid_box("Parapets", side * half, side * (half - 0.4), -30.2, -30 + RAIL, z0, z1)


def layout(a):
    south, north = BREAK
    deck(a, -142, -114)
    rails(a, -142, -114)
    deck(a, south, -142, 9.0)
    deck(a, -190, north)
    rails(a, -190, north)
    rails(a, south, -142, 9.0)
    for side in (-1, 1):
        a.solid_box("Parapets", side * 9, side * 3, -30.2, -30 + RAIL, -142.4, -142)
    for x, z in climbs():
        with a.at("Always" if z > south else "Before"):
            a.solid_box("Consoles", x - 1.25, x + 1.25, -32.9, -31.9, z - 0.75, z + 0.75)
    with a.at("Before"):
        deck(a, -160, south, 9.0)
        rails(a, -160, south, 9.0)
        for side in (-1, 1):
            a.solid_box("Parapets", side * 9, side * 3, -30.2, -30 + RAIL, -160, -159.6)
        deck(a, north, -160)
        rails(a, north, -160)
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
        a.marks("Fall", [(-4.0, -2.0, -145.0), (5.0, -2.0, -156.0), (0.0, -2.0, -172.0), (9.0, -2.0, -126.0), (-6.0, -2.0, -183.0), (14.0, -2.0, -140.0)], 41)
    a.marks("Brazier", [(11.0, -26.9, -132.0), (-11.0, -26.9, -132.0), (11.0, -26.9, -170.0), (-11.0, -26.9, -170.0), (-7.4, -28.55, -143.6)], 41)
    with a.at("Before"):
        a.marks("Brazier", [(-7.4, -28.55, -158.4), (7.4, -28.55, -158.4)], 46)
    a.marks("Torch", [(-5.1, -26.7, -115.1), (5.1, -26.7, -115.1), (-5.1, -26.7, -188.9), (5.1, -26.7, -188.9)], 41)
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


def portal(a, put, w, spring, rise, depth, seed, foot=None):
    """Front of a gate in the living rock: masonry with a ragged outline, pilasters, a chain frieze and a broken gable."""
    ring, trim = 0.9, 0.6
    edge = lambda x, y: abs(x) < 10.2 + 1.5 * math.sin(y * 0.9 + seed) + 0.8 * math.sin(y * 2.3) - max(y - 13, 0) * 0.9 and y < 19.5 + 1.2 * math.sin(x * 1.3 + seed)
    a.put(wall(-13, 13, -9, 21, seed, course=1.0, width=(1.3, 2.5), holes=[door_hole(0, w, spring, rise, ring)], inside=edge, rough=0.05, back=False), *put)
    a.put(wall(-w / 2 - 0.7, w / 2 + 0.7, -9, 0, seed + 1, course=1.0), *put)
    a.put(doorway(w, spring, rise, depth, seed + 2, ring, 0.25, "chain", trim, 0.12, foot=foot, lift=0.10), *put)
    for x in (-5.1, 5.1, -8.8, 8.8):
        big = abs(x) < 6
        a.put(pilaster(x, 0, 11.2, 1.5 if big else 1.2, 0.55 if big else 0.35, seed + int(x) + 9), *put)
    line = [(-9.7, 0.0), (9.7, 0.0)]
    a.put([("Trim", band(line, 11.4, 0.85, "chain", seed=seed, out=0.42)), ("Trim", cornice(line, 12.6, 1.3, seed=seed))], *put)
    a.put([("WallBlocks", blocks_along(19.4, 11.2, 12.65, -0.2, 0.41, 0, 1.6, seed + 3).move(-9.7, 0, 0))], *put)
    a.put([("Trim", rosette_wall(x, 9.1, 0.06, 1.5)) for x in (-3.0, 3.0)], *put)
    for x in (-6.95, 6.95):
        a.put(banner(1.9, 5.2, seed + int(x)), *on(put, x, 9.6, 0.42))


def pier(x, z, hx, hz, top, low, seed, flare=0.0, crown=None, holds=True):
    """Pillar of a bridge that goes down into the mist. crown: height from which it grows wider, when its top is broken off.
    holds: stones that stand out here and there, good enough for claws."""
    r = rng(seed)
    crown = top if crown is None else crown
    cs, out = [], []
    y = top
    i = 0
    while y > low:
        h = r.uniform(1.2, 1.7)
        grow = 0.012 * (crown - y)
        head = flare * max(0.0, 1 - (crown - y) / 3.2) ** 1.4
        a, b = hx + grow, hz + grow + head
        middle = (r.uniform(-0.25, 0.25) + (0.0 if i % 2 else 0.1)) * a
        for x0, x1 in ((-a, middle), (middle, a)):
            c = corners_of(x0 + 0.006, x1 - 0.006, y - h + 0.006, y - 0.006, -b, b)
            c += r.uniform(-0.03, 0.03, c.shape)
            cs.append(c)
        if holds and crown - y > 2.5 and y - h > low:
            for s in (-1, 1):
                for _ in range(2 if b > 2 else 1):
                    if r.random() < 0.75:
                        t, w, d = r.uniform(-0.7, 0.7) * b, r.uniform(0.3, 0.55), r.uniform(0.22, 0.42)
                        u, v = sorted((s * (a - 0.3), s * (a + d)))
                        out.append(corners_of(u, v, y - h * 0.75, y - h * 0.2, t - w, t + w, r, 0.04))
        y -= h
        i += 1
    return [("WallBlocks", hexas(np.array(cs), 0.09, seed).move(x, 0, z))] + ([("WallBlocks", hexas(np.array(out), 0.07, seed + 1).move(x, 0, z))] if out else [])


def bridge(z0, z1, seed, half=3.0):
    """A piece of the bridge from z0 (north) to z1, without its floor: ornament, edge stones, the body between them."""
    out = []
    length = z1 - z0
    v0, v1, aspect = TRIM["knot"]
    for s in (-1, 1):
        row = blocks_along(length, -1.35, -0.014, -0.9, 0.16, 0, 1.5, seed + s, 0.07)
        if s > 0:
            out.append(("WallBlocks", row.rot(90).move(half, -30, z1)))
            line = [(half + 0.17, z1), (half + 0.17, z0)]
        else:
            out.append(("WallBlocks", row.rot(-90).move(-half, -30, z0)))
            line = [(-half - 0.17, z0), (-half - 0.17, z1)]
        out.append(("Trim", run(line, -31.05, p_plain(0.62, 0.0), "chain", height=0.62, seed=seed)))
        u = s * (half - 0.62)
        n = max(2, round(length / 1.2))
        t = np.linspace(0, 1, n + 1)
        path = np.stack([np.full(n + 1, u), np.full(n + 1, -29.988), z0 + t * length], 1)
        out.append(("Trim", sweep([(0, 0.2), (0, -0.2)], path if s > 0 else path[::-1], (0, 1, 0), (s, 0, 0), v=(v0, v1), repeat=length / max(1, round(length / (0.4 * aspect))))))
    return out + [(m, g.move(0, -30.0, (z0 + z1) / 2)) for m, g in slab_block(0, 0, 0, half - 0.8, length / 2, 1.25, seed + 4)]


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
        where = (s * 11.0, -27.5, z - t * 4.0)
        a.put(fire, *where)
        # carved plates of armor on the arm: broad and flat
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


def console(x, z, seed):
    """A heavy stone under the rim that stands out farther than the rim itself, and an old chain that hangs from it."""
    s = 1 if x > 0 else -1
    r = rng(seed)
    inner, edge, far = sorted((s * 7.4, s * 9.95)), sorted((s * 7.5, s * 8.95)), sorted((s * 7.4, s * 9.3))
    out = [("WallBlocks", hexas(np.array([corners_of(*inner, -32.9, -31.9, z - 0.72, z + 0.72, r, 0.03), corners_of(*edge, -31.95, -31.36, z - 0.62, z + 0.62),
                                          corners_of(*far, -33.8, -32.88, z - 0.55, z + 0.55, r, 0.04)]), 0.09, seed))]
    a = np.linspace(0, 2 * np.pi, 17)[:-1]
    px = s * 10.02
    out.append(("Iron", tube(np.stack([np.full(16, px), -32.55 + 0.2 * np.sin(a), z + 0.2 * np.cos(a)], 1), 0.045, 6, closed=True)))
    out.append(("Iron", tube([(s * 9.8, -32.36, z), (s * 10.06, -32.36, z)], 0.06, 7)))
    low = -32.7 - r.uniform(5.0, 11.0)
    out.append(("Iron", chain([(px, -32.7, z), (px + s * 0.03, (low - 32.7) / 2, z + 0.02), (px + s * 0.02, low, z - 0.02)], 0.62, 0.38, 0.06, 6, 5)))
    return out


def platform_rim(a):
    """The platform between the two halves of the bridge. What the powder will take lies under Before."""
    south, _ = BREAK
    ring = lambda *k: [ring_border(0, -151, *k)]
    flat = [border(-9, 9, -160, -142, -30, 0.42, "chain", 0.5), *ring(6.6, -30, 0.7, "chain", 64), *ring(3.4, -30, 0.5, "knot", 40), *ring(1.0, -30, 0.5, "rosette", 24)]
    for side, line in enumerate(([(-9.02, -142.0), (9.02, -142.0)], [(9.02, -142.0), (9.02, -160.0)], [(9.02, -160.0), (-9.02, -160.0)], [(-9.02, -160.0), (-9.02, -142.0)])):
        flat.append(run(line, -31.05, p_plain(0.62, 0.03), "chain", height=0.62, seed=side))
    for m in flat:
        gone, rest = cut(m, 2, south)
        a.add("Trim", rest)
        with a.at("Before"):
            a.add("Trim", gone)
    a.put(slab_block(0, -30, (south - 142) / 2, 9, (-142 - south) / 2, 1.4, 90))
    for s in (-1, 1):
        a.put(parapet(*(((9, -142), (9, south)) if s > 0 else ((-9, south), (-9, -142))), 0, 0, 103 + s), 0, -30, 0)
    a.put(parapet((-3, -142.0), (-9, -142.0), 0, 0, 102) + parapet((9, -142.0), (3, -142.0), 0, 0, 106), 0, -30, 0)
    a.put(pier(0, -147.4, 6.4, 2.8, -34.4, -74, 91))
    a.put(pier(0, -153.8, 6.4, 3.6, TORN[1], -74, 89, crown=-34.4))
    with a.at("Before"):
        a.put(slab_block(0, -30, (south - 160) / 2, 9, (south + 160) / 2, 1.4, 88))
        for s in (-1, 1):
            a.put(parapet(*(((9, south), (9, -160)) if s > 0 else ((-9, -160), (-9, south))), 0, 0, 108 + s), 0, -30, 0)
        a.put(parapet((9, -159.6), (3, -159.6), 0, 0, 100) + parapet((-3, -159.6), (-9, -159.6), 0, 0, 101), 0, -30, 0)
        a.put(pier(0, -153.8, 6.4, 3.6, -34.4, TORN[1], 87))
    for i in range(4):                       # a crown of brackets under the platform
        for k in (-6.4, -2.2, 2.2, 6.4):
            yaw = i * 90
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            z = -151 - k * s + 6.3 * c
            with a.at("Always" if z > south else "Before"):
                a.put(corbel(k * c + 6.3 * s, -31.4, z, yaw, 2.5, 1.5, 3.2, 92 + 4 * i))
    for i, (x, z) in enumerate(climbs()):
        with a.at("Always" if z > south else "Before"):
            a.put(console(x, z, 400 + i))


def floors(a):
    """The floor of bridge and platform. Beside the break it belongs to the state, since it is black afterwards."""
    south, north = BREAK
    a.add("TempleFloor", floor(-3, 3, -142, -114, -30), floor(-9, 9, south + STRIP, -142, -30), floor(-3, 3, -190, north - STRIP, -30))
    for state in ("Before", "After"):
        with a.at(state):
            a.add("TempleFloor", floor(-9, 9, south, south + STRIP, -30, step=0.45), floor(-3, 3, north - STRIP, north, -30, step=0.45))
    with a.at("Before"):
        a.add("TempleFloor", floor(-9, 9, -160, south, -30), floor(-3, 3, north, -160, -30))


def build(a):
    south, north = BREAK
    cavern(a)
    portal(a, SOUTH, 5.0, 4.0, 2.5, 1.09, 30)
    portal(a, NORTH, 4.0, 3.6, 1.95, 1.1, 50, foot=-0.9)
    a.add("Stone", sill(5.3, -113.16, -114.0, 60).move(0, -30, 0))
    statues(a)
    colossal_chains(a)
    mist(a)
    floors(a)
    # The southern bridge.
    a.put(bridge(-142, -114, 61))
    a.put(corbel(-1.6, -31.35, -114, 180, 3.4, 1.4, 3.6, 62) + corbel(1.6, -31.35, -114, 180, 3.4, 1.4, 3.6, 63))
    railing(a, -142, -114.36, 114)
    a.put(pier(0, -130, 2.6, 1.3, -31.25, -74, 117))
    a.put(span(-128.7, -118.4, 118) + span(-141.6, -131.3, 121))
    # What stays of the northern one, and what does not.
    a.put(corbel(-1.4, -31.35, -190, 0, 3.8, 1.3, 3.8, 64) + corbel(1.4, -31.35, -190, 0, 3.8, 1.3, 3.8, 65))
    a.put(bridge(-190, north, 70))
    railing(a, -189.64, north, 74)
    a.put(pier(0, -180, 2.6, 1.25, -31.25, -74, 78))
    a.put(span(-189.4, -181.3, 160))
    a.put(pier(0, -171.2, 2.6, 1.0, TORN[0], -74, 79, crown=-31.25))
    platform_rim(a)
    with a.at("Before"):
        a.put(bridge(north, -160, 130))
        railing(a, north, -160, 134)
        a.put(pier(0, -171.2, 2.6, 1.0, -31.25, TORN[0], 80))
        a.put(span(-178.8, -172.2, 163) + span(-170.2, -160.4, 166))

    def facing(p):
        if name_of(a, p) in ("Brazier_41", "Brazier_42", "Brazier_43", "Brazier_44"):
            return None
        return 180 if p[2] > -120 else 0

    fires(a, facing)
    with a.at("Before"):
        fires(a, facing)
    with a.at("After"):
        wreck(a)
    after_bake(a, finish)


def name_of(a, p):
    return next((n for _, n, q, _ in a.markers if q == p), "")


def rods(points, look, seed):
    """Iron cramps that held the stones together, bent where the powder tore them out."""
    r = rng(seed)
    out = []
    for x, y, z in points:
        long = r.uniform(0.7, 1.5)
        side, down = r.uniform(-0.35, 0.35), r.uniform(0.1, 0.5)
        out.append(tube(smooth_path([(x, y, z - look * 0.5), (x, y, z + look * long * 0.35), (x + side * 0.4, y - down * 0.3, z + look * long * 0.75), (x + side, y - down, z + look * long)], 3), 0.045, 6))
    return merge(out)


def wreck(a):
    """What the keg of powder leaves: torn edges, bent iron, rubble on the stumps of the piers. `finish` blackens it."""
    south, north = BREAK
    r = rng(230)
    a.add("WallBlocks", curb((9.0, south), (-9.0, south), -30.0, 200, depth=0.7, high=1.45, over=0.45), curb((-3.1, north), (3.1, north), -30.0, 201, depth=0.7, high=1.4, over=0.4))
    # Broken stones under the edge that hang on by their mortar.
    for i in range(16):
        s = r.uniform(0.7, 1.4)
        m = fragment(s * 1.2, s * 0.8, s, 240 + i, 2).rot(r.uniform(0, 360), r.uniform(-20, 20), r.uniform(-20, 20))
        a.add("WallBlocks", m.move(r.uniform(-8.4, 8.4), r.uniform(-31.3, -30.75), south + r.uniform(-0.25, 0.35)))
    for i in range(7):
        s = r.uniform(0.7, 1.2)
        a.add("WallBlocks", fragment(s * 1.2, s * 0.8, s, 260 + i, 2).rot(r.uniform(0, 360), r.uniform(-20, 20), r.uniform(-20, 20)).move(r.uniform(-2.5, 2.5), r.uniform(-31.3, -30.75), north + r.uniform(-0.3, 0.25)))
    a.add("Iron", rods([(x, -30.55 - 0.35 * (i % 2), south) for i, x in enumerate(np.linspace(-8.2, 8.2, 9))], -1, 231), rods([(x, -30.6, north) for x in (-2.4, -0.7, 0.9, 2.3)], 1, 232))
    # Ragged heads of the piers, with what fell on them.
    a.add("WallBlocks", *rubble(-6.6, 6.6, -157.5, -150.4, TORN[1] - 0.15, TORN[1] + 2.4, 233, 46, (0.8, 2.0), slope=lambda x, z: 0.5 + 0.28 * (z + 157.5)))
    a.add("Rubble", mound(-6.9, 6.9, -157.9, -149.4, TORN[1] - 0.1, 1.1, 234, 14))
    a.add("WallBlocks", *rubble(-2.7, 2.7, -172.3, -170.1, TORN[0] - 0.1, TORN[0] + 0.9, 235, 12, (0.7, 1.4)))
    for k in range(30):                                       # stones that lie across the rims
        s = r.uniform(0.7, 1.3)
        x0, z0, z1, top = (6.85, -157.8, -150.0, TORN[1]) if k < 22 else (2.85, -172.5, -169.9, TORN[0])
        g = r.uniform(0, 2 * (2 * x0 + z1 - z0))
        x, z = (g - x0, z0) if g < 2 * x0 else (g - 3 * x0, z1) if g < 4 * x0 else (-x0, z0 + (g - 4 * x0) % (z1 - z0)) if k % 2 else (x0, z0 + (g - 4 * x0) % (z1 - z0))
        if z == z1 and k < 22:
            x, z = math.copysign(x0, x), r.uniform(z0, z1)
        a.add("WallBlocks", fragment(s * 1.25, s * 0.7, s, 280 + k, 2).rot(r.uniform(0, 360), r.uniform(-14, 14), r.uniform(-14, 14)).move(x, top + 0.18 * s, z))
    # The first arch of the north side has lost its half; its springers stay.
    for x in (-1.8, 0.0, 1.8):
        for k in range(3):
            a.add("WallBlocks", fragment(1.75, 0.9, 0.8, 270 + k + int(10 * x), 2).rot(0, 24 * k + 8).move(x, -36.5 + 0.95 * k, -178.6 + 0.12 * k * k))
    a.add(*debris(-8.4, 8.4, south + 0.5, south + 6.5, -30, 80, 236, (0.10, 0.42)))
    a.add(*debris(-2.4, 2.4, north - 6, north - 0.5, -30, 26, 237, (0.10, 0.35)))


BLAST = np.array([0.0, -30.0, -162.0])


def finish(a):
    """After the baking: soot on what stays, and the pieces that fall, shaded as they were in their place."""
    import blast
    blast.write(a, BREAK)
    for state, material, m, _ in a.parts:
        if state != "After":
            continue
        gap = np.where(m.v[:, 2] > BLAST[2], m.v[:, 2] - BREAK[0], BREAK[1] - m.v[:, 2])
        ragged = 1.1 * fbm(m.v * [0.8, 0.8, 0.8], 3, 9)
        black = np.clip(1.0 - (gap + ragged + 0.02 * m.v[:, 0] ** 2) / 3.0, 0, 1)
        patchy = np.clip(0.62 + 0.9 * fbm(m.v * 0.55 + 7.0, 3, 12), 0.25, 0.86)
        m.c[:, 0] *= 1 - patchy * black
        m.c[:, 1] *= 1 - 0.9 * black
