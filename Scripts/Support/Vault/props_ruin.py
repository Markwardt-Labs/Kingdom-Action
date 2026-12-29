"""Single models of the collapse and of the camp: the old wooden door, the portcullis, fallen rocks, stones with signs, the powder keg.

The grey versions of props.py take names, origins and collision from here."""
from vault_rooms import *

# ------------------------------------------------------------------------------------------------- the old door

DOOR_HALF, DOOR_JAMB, DOOR_RISE = 1.485, 2.99, 0.85         # a finger narrower than the opening
PLANKS = 8
BANDS = (0.55, 1.78, 2.86)
SPLITS = ((2.30,), (1.12,), (1.30, 2.38), (2.22,), (1.05,), (1.20, 2.45), (2.35,), (1.22,))      # where the planks break


def door_top(x):
    return DOOR_JAMB + DOOR_RISE * math.sqrt(max(0.0, 1 - (x / 1.5) ** 2))


def slab(xs, low, high, front, back, seed, turned=False, tone=0.5):
    """A board with its columns at xs, ending below and above at low(i), high(i); front(i), back(i) are its faces."""
    polys, uvs = [], []
    r = rng(seed)
    o = r.random(2)
    wood = lambda p: ((p[0] + p[2]) / 1.9 + o[0], p[1] / 3.2 + o[1]) if not turned else ((p[1] + p[2]) / 1.9 + o[0], p[0] / 3.2 + o[1])
    end = lambda p: (p[0] / 1.9 + o[1], p[2] / 1.9 + o[0])

    def face(points, uv=wood):
        polys.append(np.array(points, float))
        uvs.append([uv(p) for p in points])

    n = len(xs)
    for i in range(n - 1):
        a, b = (xs[i], low(i), high(i), front(i), back(i)), (xs[i + 1], low(i + 1), high(i + 1), front(i + 1), back(i + 1))
        face([(a[0], a[1], a[3]), (b[0], b[1], b[3]), (b[0], b[2], b[3]), (a[0], a[2], a[3])])
        face([(b[0], b[1], b[4]), (a[0], a[1], a[4]), (a[0], a[2], a[4]), (b[0], b[2], b[4])])
        face([(a[0], a[2], a[3]), (b[0], b[2], b[3]), (b[0], b[2], b[4]), (a[0], a[2], a[4])], end)
        face([(a[0], a[1], a[4]), (b[0], b[1], b[4]), (b[0], b[1], b[3]), (a[0], a[1], a[3])], end)
    for i, s in ((0, -1), (n - 1, 1)):
        q = [(xs[i], low(i), back(i)), (xs[i], low(i), front(i)), (xs[i], high(i), front(i)), (xs[i], high(i), back(i))]
        face(q if s < 0 else q[::-1])
    v = np.concatenate(polys)
    f = np.concatenate([[[4 * k, 4 * k + 1, 4 * k + 2], [4 * k, 4 * k + 2, 4 * k + 3]] for k in range(len(polys))])
    m = Mesh(v, f, uv=np.concatenate(uvs).astype(np.float32))
    m.c[:, 3], m.c[:, 1] = tone, 0.6
    return m


def nail(x, y, z, r=0.034, side=1):
    m = lathe([(r * math.cos(t), r * 0.8 * math.sin(t)) for t in np.linspace(math.pi / 2, 0, 3)], 6, repeat=0.5, vscale=0.5)
    m.c[:, 1] = 1.0
    return m.rot(0, 90 * side).move(x, y, z)


def door_pieces():
    """(plank, from, to) -> parts; whole and broken door are made of the same boards."""
    out = []
    edges = np.linspace(-DOOR_HALF, DOOR_HALF, PLANKS + 1)
    r = rng(301)
    for k in range(PLANKS):
        x0, x1 = edges[k] + 0.004, edges[k + 1] - 0.004
        cuts = [None, *SPLITS[k], None]
        depth = r.uniform(-0.008, 0.008)
        tone = r.uniform(0.15, 0.85)
        jag = {}
        cols = np.array([x0, x0 + 0.016, *np.linspace(x0 + 0.05, x1 - 0.05, 6), x1 - 0.016, x1])
        for c in SPLITS[k]:                      # long splinters, other ones in the boards behind
            jag[c] = [c + np.where(np.arange(len(cols)) % 2, 1, -1) * r.uniform(0.02, 0.21, len(cols)) + r.uniform(-0.06, 0.06) for _ in range(2)]
        for c0, c1 in zip(cuts[:-1], cuts[1:]):
            parts = []
            for layer in range(2):
                low = (lambda i, q=jag[c0][layer]: q[i]) if c0 else (lambda i: 0.0)
                high = (lambda i, q=jag[c1][layer]: q[i]) if c1 else (lambda i: door_top(cols[i]))
                soft = lambda i: 0.014 if i in (0, len(cols) - 1) else 0.0
                if layer == 0:
                    parts.append(("Wood", slab(cols, low, high, lambda i: 0.078 + depth - soft(i), lambda i: 0.002, 310 + k * 3, tone=tone)))
                else:
                    parts.append(("Wood", slab(cols, low, high, lambda i: 0.0, lambda i: -0.072, 340 + k * 3, tone=1 - tone)))
            y0, y1 = c0 or 0.0, c1 or 9.0
            for b, y in enumerate(BANDS):
                if y0 < y < y1:
                    a0, a1 = x0 - 0.004 + (0.02 if k == 0 else 0), x1 + 0.004 - (0.02 if k == PLANKS - 1 else 0)
                    parts.append(("Iron", stone(a0, a1, y - 0.085, y + 0.085, 0.07, 0.104, 0.008, 0.0, 370 + b, uv="plain", scale=1.2)))
                    parts.append(("Iron", merge([nail((x0 + x1) / 2 + s * 0.085, y + s * 0.03, 0.103, 0.036) for s in (-1, 1)])))
                    parts.append(("Iron", stone(a0, a1, y - 0.06, y + 0.06, -0.090, -0.066, 0.006, 0.0, 380 + b, uv="plain", scale=1.2)))
            for y in (0.16, 1.16, 2.32, 3.10):
                if y0 + 0.15 < y < min(y1, door_top((x0 + x1) / 2)) - 0.1:
                    parts.append(("Iron", nail((x0 + x1) / 2, y, 0.078 + depth, 0.026)))
            top = min(y1, door_top((x0 + x1) / 2))
            out.append((((x0 + x1) / 2, (y0 + top) / 2, 0.0), parts))
    return out


def door_wood():
    parts = []
    edges = np.linspace(-DOOR_HALF, DOOR_HALF, PLANKS + 1)
    r = rng(301)
    for k in range(PLANKS):
        x0, x1 = edges[k] + 0.004, edges[k + 1] - 0.004
        depth = r.uniform(-0.008, 0.008)
        tone = r.uniform(0.15, 0.85)
        r.random(200)
        cols = np.array([x0, x0 + 0.016, (x0 + x1) / 2, x1 - 0.016, x1])
        soft = lambda i: 0.014 if i in (0, 4) else 0.0
        chewed = r.uniform(0.0, 0.05, 5)          # the feet are rotten
        parts.append(("Wood", slab(cols, lambda i: chewed[i], lambda i: door_top(cols[i]), lambda i: 0.078 + depth - soft(i), lambda i: 0.0, 310 + k * 3, tone=tone)))
        for y in (0.16, 1.16, 2.32, 3.10):
            parts.append(("Iron", nail((x0 + x1) / 2, y, 0.078 + depth, 0.026)))
        for y in BANDS:
            for s in (-1, 1):
                parts.append(("Iron", nail((x0 + x1) / 2 + s * 0.085, y + s * 0.03, 0.103, 0.036)))
                parts.append(("Iron", nail((x0 + x1) / 2 + s * 0.085, y - s * 0.02, -0.089, 0.022, -1)))
    ys = [0.0, 0.42, 0.88, 1.30, 1.74, 2.20, 2.62, DOOR_JAMB]
    for i, (y0, y1) in enumerate(zip(ys[:-1], ys[1:])):
        cols = np.array([-DOOR_HALF, DOOR_HALF])
        parts.append(("Wood", slab(cols, lambda i: y0 + 0.006, lambda i: y1 - 0.006, lambda i: 0.0, lambda i: -0.072 + 0.006 * (i % 2), 340 + i, True, r.uniform(0.2, 0.8))))
    cols = np.linspace(-DOOR_HALF, DOOR_HALF, 13)
    parts.append(("Wood", slab(cols, lambda i: DOOR_JAMB, lambda i: door_top(cols[i]), lambda i: 0.0, lambda i: -0.070, 350, True)))
    for b, y in enumerate(BANDS):
        half = DOOR_HALF - 0.02
        parts.append(("Iron", stone(-half, half, y - 0.085, y + 0.085, 0.07, 0.104, 0.012, 0.003, 370 + b, uv="plain", scale=1.2)))
        parts.append(("Iron", stone(-half, half, y - 0.06, y + 0.06, -0.090, -0.066, 0.008, 0.002, 380 + b, uv="plain", scale=1.2)))
        parts.append(("Iron", tube([(-half - 0.01, y - 0.16, 0.05), (-half - 0.01, y + 0.16, 0.05)], 0.05, 8, scale=0.7)))
    return parts


def door_broken():
    return [(f"Chunk_{i + 1}", at, [(m, g.move(-at[0], -at[1], -at[2])) for m, g in ps]) for i, (at, ps) in enumerate(door_pieces())]


# ------------------------------------------------------------------------------------------------- the portcullis

def portcullis():
    """5.3 wide, 6.7 high; the spikes stand at the foot."""
    parts = []
    r = rng(401)
    xs, ys = np.linspace(-2.57, 2.57, 9), np.linspace(0.62, 6.60, 10)
    for i, x in enumerate(xs):
        parts.append(("Iron", stone(x - 0.062, x + 0.062, 0.40, 6.70, -0.062, 0.062, 0.014, 0.003, 402 + i, uv="plain", scale=1.2)))
        w = 0.075
        tip = np.array([x, 0.0, 0.0])
        ring = np.array([[x - w, 0.40, w], [x + w, 0.40, w], [x + w, 0.40, -w], [x - w, 0.40, -w]])
        up = ring + [0, 0.07, 0]
        s = soup([np.array([tip, ring[(k + 1) % 4], ring[k]]) for k in range(4)] + [np.array([ring[k], ring[(k + 1) % 4], up[(k + 1) % 4], up[k]]) for k in range(4)] + [up])
        t = s.v[s.f]
        out = (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * (t.mean(1) - [x, 0.35, 0])).sum(1)
        s.f = np.where((out < 0)[:, None], s.f[:, ::-1], s.f)
        s = project(harden(Mesh(s.v, s.f), 20), 1.2)
        s.c[:, 1] = 1.0
        parts.append(("Iron", s))
    for k, y in enumerate(ys):
        high = 0.055 if 0 < k < 9 else 0.075
        parts.append(("Iron", stone(-2.65, 2.65, y - high, y + high, -0.048, 0.048, 0.012, 0.003, 420 + k, uv="plain", scale=1.2)))
        for x in xs:
            for s in (-1, 1):
                parts.append(("Iron", nail(x, y, s * 0.060, 0.036, s)))
    # a plate where the chains take hold
    for x in (xs[2], xs[6]):
        parts.append(("Iron", stone(x - 0.16, x + 0.16, 6.42, 6.70, -0.075, 0.075, 0.02, 0, 440, uv="plain", scale=1.2)))
    return parts


# ------------------------------------------------------------------------------------------------- fallen rocks

def boulder_prop(i):
    """1 and 3 are masonry of the temple, 2 and 4 rock of the mountain."""
    s = (0.8, 1.2, 1.7, 2.3)[i]
    if i == 0:
        return [("WallBlocks", fragment(0.80, 0.62, 0.68, 501, 5, 0.09))]
    if i == 1:
        m = boulder(1.24, 1.10, 1.16, 507, 20, 26, 3.0)
        return [("Rock", m)]
    if i == 2:                                   # stones that are still held by their mortar
        body = [fragment(1.10, 0.62, 1.20, 511, 2, 0.08).move(-0.14, 0.34, 0.02), fragment(0.78, 0.66, 1.16, 512, 2, 0.08).move(0.42, -0.28, 0.03), fragment(0.86, 0.60, 1.05, 513, 2, 0.08).move(-0.42, -0.30, -0.06), fragment(0.55, 0.50, 0.95, 514, 2, 0.08).move(0.60, 0.26, -0.05)]
        core = boulder(1.36, 1.02, 1.02, 515, 14, 40, 2.0)
        for k, g in enumerate(body):
            g.rot((9, -14, 7, 16)[k], (-6, 8, 5, -9)[k], (5, -7, 10, 6)[k])
        return [(m, g.rot(25, 14, 18)) for m, g in (("WallBlocks", merge(body)), ("Rubble", core))]
    m = boulder(2.40, 2.12, 2.24, 523, 26, 24, 4.0)
    chips = [boulder(1.5, 1.2, 1.4, 524 + k, 14, 26, 3.0).move(*p) for k, p in enumerate(((0.42, 0.26, 0.30), (-0.36, -0.34, 0.34), (-0.22, 0.34, -0.36)))]
    return [("Rock", merge([m, *chips]))]


PILE = (6.4, 6.4, -2.66, 1.34)                    # wide, high, back, front


def pile_front(y):
    return PILE[3] - 0.30 - 0.50 * y


def rock_pile():
    r = rng(601)
    wide, high, back, front = PILE
    ys = np.linspace(0, high - 0.45, 9)
    parts = []
    # The core: nothing can be seen through it.
    for side in (1, -1):
        s, t = np.meshgrid(np.linspace(-wide / 2 + 0.05, wide / 2 - 0.05, 17), np.linspace(0, high - 0.35, 17))
        z = (pile_front(t) - 0.30) if side > 0 else np.full_like(t, back + 0.42) + 0.10 * t
        p = np.stack([s, t, z], -1).reshape(-1, 3)
        p[:, 2] += side * 0.35 * fbm(p * 1.3, 3, 602 + side)
        i = (np.arange(16)[:, None] * 17 + np.arange(16)[None]).reshape(-1)
        f = np.concatenate([np.stack([i, i + 1, i + 18], 1), np.stack([i, i + 18, i + 17], 1)])
        parts.append(("Rubble", project(harden(Mesh(p, f if side > 0 else f[:, ::-1]), 40), 3.0)))
    parts.append(("Rubble", box(-wide / 2 + 0.1, wide / 2 - 0.1, high - 0.9, high - 0.36, -2.15, pile_front(high - 0.5) - 0.2)))
    project(parts[-1][1], 3.0)

    def put(x, y, z, s, k, lean):
        masonry = r.random() < 0.55
        a = (s * r.uniform(1.0, 1.45), s * r.uniform(0.62, 0.9), s * r.uniform(0.8, 1.1))
        m = fragment(*a, 610 + k, int(r.integers(1, 4)), 0.07) if masonry else boulder(a[0], a[1] * 1.15, a[2], 610 + k, 15, 28, 3.4)
        m.rot(r.uniform(-35, 35) + (0 if r.random() < 0.8 else 90), lean + r.uniform(-34, 34), r.uniform(-38, 38))
        reach = np.abs(m.v[:, 0]).max()
        parts.append(("WallBlocks" if masonry else "Rock", m.move(float(np.clip(x, -wide / 2 + reach, wide / 2 - reach)), y, z)))

    k = 0
    for y in np.arange(0.28, high - 0.4, 0.66):
        big = 1.45 - 0.09 * y
        x = -wide / 2 + 0.3 + r.uniform(0, 0.4)
        while x < wide / 2 - 0.15:
            s = big * r.uniform(0.48, 1.25)
            put(x + s * 0.4, y + r.uniform(-0.28, 0.28), pile_front(y) - 0.34 * s + r.uniform(-0.12, 0.18), s, k, 24)
            x += s * r.uniform(0.80, 0.98)
            k += 1
    for x, y, s in ((-1.9, 1.0, 2.1), (1.2, 0.7, 1.9), (0.2, 2.6, 2.0), (2.0, 3.6, 1.7), (-2.0, 4.1, 1.8)):      # great ones that came down last
        put(x, y, pile_front(y) - 0.30, s, k, 24)
        k += 1
    for y in np.arange(0.4, high - 0.5, 0.92):
        x = -wide / 2 + r.uniform(0.2, 0.7)
        while x < wide / 2 - 0.2:
            s = r.uniform(0.75, 1.35)
            put(x + s * 0.4, y + r.uniform(-0.15, 0.15), back + 0.42 + 0.10 * y + r.uniform(-0.05, 0.15), s, k, -8)
            x += s * r.uniform(0.95, 1.15)
            k += 1
    x = -wide / 2 + 0.4
    while x < wide / 2 - 0.2:                   # the crest
        s = r.uniform(0.7, 1.0)
        put(x + s * 0.4, high - 0.45, r.uniform(-2.0, -1.85), s, k, 0)
        x += s * 0.9
        k += 1
    for j in range(16):                         # what has rolled to its foot
        s = r.uniform(0.18, 0.42)
        parts.append(("WallBlocks" if j % 2 else "Rock", boulder(s * 1.3, s, s, 800 + j, 9, 24, 3.0).move(r.uniform(-2.9, 2.9), s * 0.3, r.uniform(0.95, 1.25))))
    lo, hi = np.array([-wide / 2, 0.0 - 0.25, back]), np.array([wide / 2, high, front])
    for _, g in parts:
        g.v = np.clip(g.v, lo, hi).astype(np.float32)
    return parts


# ------------------------------------------------------------------------------------------------- the stones with the signs

GATE = [[(-0.16, 0.36), (-0.155, 0.70)], [(0.16, 0.35), (0.165, 0.71)], [(-0.21, 0.71), (0.0, 0.80), (0.22, 0.70)], [(0.0, 0.42), (0.01, 0.66)]]
DOOR_BAR = [[(-0.23, 0.60), (0.23, 0.57)], [(-0.13, 0.46), (-0.18, 0.47), (-0.18, 0.72), (-0.12, 0.72)], [(0.13, 0.45), (0.18, 0.45), (0.185, 0.70), (0.13, 0.71)]]
PIE = [[(0.175 * math.cos(t), 0.62 + 0.175 * math.sin(t)) for t in np.linspace(0.75, 0.75 + 2 * math.pi, 25)], [(0.0, 0.62), (0.135, 0.735)], [(0.0, 0.62), (0.03, 0.79)]]
TWO = [[(-0.12, 0.38), (-0.03, 0.80)], [(0.04, 0.36), (0.13, 0.78)]]
CROSS = [[(-0.17, 0.42), (0.17, 0.84)], [(0.18, 0.44), (-0.15, 0.83)]]
# height, width at foot, middle and shoulder, how the top is cut, sign and how far up it sits
NAMES = [(1.30, 0.62, 0.60, 0.50, 0.16, GATE, 0.05), (1.12, 0.66, 0.62, 0.56, -0.10, DOOR_BAR, -0.02), (1.02, 0.58, 0.64, 0.54, 0.05, PIE, -0.06), (1.22, 0.54, 0.58, 0.42, 0.26, TWO, 0.05), (1.35, 0.60, 0.56, 0.48, -0.22, CROSS, 0.08)]


def name_stone(i):
    high, foot, mid, shoulder, cut, sign, lift = NAMES[i]
    r = rng(700 + i)
    nx, ny = 64, 128
    knots = np.linspace(0, 1, 9)
    left, right = r.uniform(-0.028, 0.028, 9), r.uniform(-0.028, 0.028, 9)
    s, t = np.meshgrid(np.linspace(-1, 1, nx + 1), np.linspace(0, 1, ny + 1))
    half = np.interp(t, [0, 0.5, 0.86, 1.0], [foot / 2, mid / 2, shoulder / 2, shoulder / 2 * 0.72])
    x = s * half + np.where(s < 0, np.interp(t, knots, left), np.interp(t, knots, right)) * np.abs(s)
    crest = high + cut * x + np.interp(s, np.linspace(-1, 1, 7), r.uniform(-0.05, 0.03, 7)) - 0.10 * np.abs(s) ** 3
    y = -0.15 + t * (crest + 0.15)
    rim = np.minimum((1 - np.abs(s)) * half, (1 - t) * high)
    q = np.stack([x, y, x * 0 + i * 3.0], -1).reshape(-1, 3)
    value, d1, d2 = cells(q * 5.0, 710 + i)
    flakes = (value * np.clip((d2 - d1) / 0.2, 0, 1)).reshape(x.shape)
    soft = fbm(q * 3.0, 3, 720 + i).reshape(x.shape)
    # The front is ground flat where the sign stands, rough toward its rim.
    plain = np.clip(rim / 0.11, 0, 1) ** 0.6
    front = 0.15 - 0.075 * (1 - np.clip(rim / 0.085, 0, 1)) ** 1.6 - 0.030 * (1 - plain) * np.abs(flakes) + 0.008 * soft
    behind = -0.15 + 0.085 * (1 - np.clip(rim / 0.10, 0, 1)) ** 1.4 + 0.045 * flakes + 0.03 * soft
    # Scratches of a sword's point: deep in the middle of a stroke, running out at its end; each was drawn twice.
    groove, rims = np.zeros_like(x), np.zeros_like(x)
    for line in sign:
        for again in range(2):
            p = np.array(line, float) + [0, lift] + (r.uniform(-0.009, 0.009, (len(line), 2)) if again else 0)
            reach = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
            for (a, b), far in zip(zip(p[:-1], p[1:]), reach[:-1]):
                d = b - a
                k = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1)
                away = np.hypot(x - a[0] - k * d[0], y - a[1] - k * d[1])
                along = (far + k * np.hypot(*d)) / reach[-1]
                deep = (0.55 + 0.45 * np.sin(np.pi * np.clip(along * 0.9 + 0.08, 0, 1))) * (0.6 if again else 1.0)
                groove = np.maximum(groove, np.clip(1 - away / 0.017, 0, 1) * deep)
                rims = np.maximum(rims, np.clip(1 - np.abs(away - 0.021) / 0.010, 0, 1))
    front = front - 0.020 * groove + 0.004 * rims
    w = nx + 1
    k = (np.arange(ny)[:, None] * w + np.arange(nx)[None]).reshape(-1)
    f = np.concatenate([np.stack([k, k + 1, k + w + 1], 1), np.stack([k, k + w + 1, k + w], 1)])
    n = w * (ny + 1)
    v = np.concatenate([np.stack([x, y, front], -1).reshape(-1, 3), np.stack([x, y, behind], -1).reshape(-1, 3)])
    ring = np.concatenate([np.arange(w), np.arange(1, ny + 1) * w + nx, (ny * w + np.arange(nx)[::-1]), np.arange(1, ny)[::-1] * w])
    nxt = np.roll(ring, -1)
    f = np.concatenate([f, f[:, ::-1] + n, np.stack([ring, nxt + n, nxt], 1), np.stack([ring, ring + n, nxt + n], 1)])
    m = Mesh(v, f)
    wear = np.concatenate([(np.clip(0.30 + rims * 0.9 - groove * 0.3, 0, 1)).reshape(-1), np.full(n, 0.4)])
    m.c[:, 1] = wear
    m.c[:, 3] = 0.5
    # fewer triangles where nothing is scratched
    m = thin(m, 0.19)
    m = project(harden(m, 38), 2.2, seed=730 + i)
    return [("Stone", m)]


def thin(m, share):
    import bpy
    data = bpy.data.meshes.new("Thin")
    data.from_pydata(m.v.astype(float).tolist(), [], m.f.tolist())
    c = data.color_attributes.new("C", "FLOAT_COLOR", "POINT")
    c.data.foreach_set("color", m.c.astype(np.float32).ravel())
    o = bpy.data.objects.new("Thin", data)
    bpy.context.scene.collection.objects.link(o)
    d = o.modifiers.new("Fewer", "DECIMATE")
    d.ratio = share
    o.modifiers.new("Triangles", "TRIANGULATE")
    done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    v, col = np.zeros(len(done.vertices) * 3, np.float32), np.zeros(len(done.vertices) * 4, np.float32)
    done.vertices.foreach_get("co", v)
    done.color_attributes["C"].data.foreach_get("color", col)
    f = np.zeros(len(done.polygons) * 3, np.int32)
    done.polygons.foreach_get("vertices", f)
    bpy.data.objects.remove(o)
    out = Mesh(v.reshape(-1, 3), f.reshape(-1, 3).astype(np.int64))
    out.c = col.reshape(-1, 4)
    return out


# ------------------------------------------------------------------------------------------------- the powder keg

def powder_keg():
    high, wide = 0.42, 0.15
    bulge = lambda y: 0.128 + 0.026 * math.sin(math.pi * y / high)
    parts, staves = [], []
    n = 14
    r = rng(900)
    ys = np.linspace(0, high, 7)
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        gap = 0.018
        rows = []
        for y in ys:
            q = bulge(y) + r.uniform(-0.0012, 0.0012)
            rows.append([(q * math.sin(a), y, q * math.cos(a)) for a in (a0 + gap, (a0 + a1) / 2, a1 - gap)])
        rows = np.array(rows)
        v = rows.reshape(-1, 3)
        f = [(k * 3 + c, k * 3 + c + 1, k * 3 + c + 4) for k in range(6) for c in range(2)] + [(k * 3 + c, k * 3 + c + 4, k * 3 + c + 3) for k in range(6) for c in range(2)]
        o = r.random(2)
        m = Mesh(v, np.array(f), uv=np.stack([np.tile([0, 0.018, 0.036], 7) + o[0], v[:, 1] / 1.6 + o[1]], 1).astype(np.float32))
        m.c[:, 3], m.c[:, 1] = r.uniform(0.1, 0.9), 0.6
        staves.append(m)
    parts.append(("Wood", merge(staves)))
    inner = [lathe([(0.0, -0.024), (0.110, -0.024), (0.112, 0.0), (0.127, 0.0), (0.129, -0.004)], 20, repeat=0.5, vscale=1.2).move(0, high, 0),
             lathe([(0.121, high - 0.004), (0.146, high / 2), (0.121, 0.004)], 20, repeat=1, vscale=1.2)]
    parts.append(("Wood", merge(inner)))
    foot = lathe([(0.128, 0.004), (0.0, 0.004)], 20, repeat=0.5, vscale=1.2)
    parts.append(("Wood", foot))
    for y, h in ((0.035, 0.030), (0.115, 0.024), (0.305, 0.024), (0.385, 0.030)):
        q0, q1 = bulge(y + h / 2), bulge(y - h / 2)
        parts.append(("Iron", lathe([(q0 - 0.004, y + h / 2), (q0 + 0.0065, y + h / 2), (q1 + 0.0065, y - h / 2), (q1 - 0.004, y - h / 2)], 22, repeat=0.7, vscale=0.7)))
        parts.append(("Iron", nail(0, y, max(q0, q1) + 0.005, 0.009)))
    # straps: two around the keg, two loops at its back for the shoulders
    for x in (-0.062, 0.062):
        loop = [(x, 0.36, -0.125), (x, 0.40, -0.185), (x * 1.15, 0.33, -0.245), (x * 1.2, 0.20, -0.250), (x * 1.1, 0.09, -0.205), (x, 0.06, -0.125)]
        parts.append(("Leather", ribbon(smooth_path(loop, 4), (1, 0, 0), 0.036, 0.007)))
        around = [(x, y, bulge(y) + 0.008) for y in np.linspace(0.02, high - 0.02, 6)]
        parts.append(("Leather", ribbon(np.array(around), (1, 0, 0), 0.030, 0.006)))
        over = [(x, high - 0.02, 0.137), (x, high + 0.006, 0.118), (x, high + 0.007, 0.0), (x, high + 0.006, -0.118), (x, high - 0.02, -0.137), (x, 0.36, -0.150)]
        parts.append(("Leather", ribbon(np.array(over), (1, 0, 0), 0.030, 0.006)))
        parts.append(("Iron", ring3((0, 0, 0), 0.019, 0.004, 10).move(x, 0.325, bulge(0.325) + 0.015)))
    # the bung with the fuse
    parts.append(("Wood", lathe([(0.0, 0.028), (0.022, 0.026), (0.026, 0.0), (0.026, -0.02)], 12, repeat=0.3, vscale=1).move(0, high - 0.02, 0)))
    fuse = smooth_path([(0, high + 0.0, 0), (0.004, high + 0.045, 0.004), (0.035, high + 0.070, 0.018), (0.070, high + 0.045, 0.045), (0.085, high + 0.018, 0.085)], 4)
    parts.append(("Rope", tube(fuse, 0.0075, 6, scale=0.08)))
    parts.append(("Coal", tube([fuse[-1], fuse[-1] + [0.004, -0.006, 0.012]], 0.0078, 6)))
    parts[-1][1].c[:, 2] = 0.0
    return parts


def ring3(center, r, bar, n=14):
    a = np.linspace(0, 2 * np.pi, n + 1)[:-1]
    return tube(np.stack([center[0] + r * np.cos(a), center[1] + r * np.sin(a), np.full(n, center[2])], 1), bar, 6, closed=True)


def ribbon(path, across, wide, thick):
    """A flat strap along a path; across is the direction of its width."""
    p = np.asarray(path, float)
    a = np.asarray(across, float)
    t = np.gradient(p, axis=0)
    n = np.cross(t, a)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    k = len(p)
    v = np.concatenate([p - a * wide / 2 - n * thick / 2, p + a * wide / 2 - n * thick / 2, p + a * wide / 2 + n * thick / 2, p - a * wide / 2 + n * thick / 2])
    f = []
    for s in range(4):
        i, j = np.arange(k - 1) + s * k, np.arange(k - 1) + (s + 1) % 4 * k
        f += [np.stack([i, j, j + 1], 1), np.stack([i, j + 1, i + 1], 1)]
    f += [np.array([[0, k, 2 * k], [0, 2 * k, 3 * k], [k - 1, 3 * k - 1, 2 * k - 1], [k - 1, 4 * k - 1, 3 * k - 1]])]
    m = Mesh(v, np.concatenate(f))
    q = m.v[m.f]
    mid = np.concatenate([p, p, p, p])[m.f].mean(1)
    if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * (q.mean(1) - mid)).sum() < 0:
        m.f = m.f[:, ::-1]
    m = harden(Mesh(m.v, m.f), 40)
    m.c[:, 1] = 0.8
    return project(m, 0.5)


# ------------------------------------------------------------------------------------------------- names, origins and collision

def grey(p, one):
    """The plain versions for props.py: what they are called, where they stand and how they collide."""
    door = prism([(-1.48, -0.08), (1.48, -0.08), (1.48, 0.08), (-1.48, 0.08)], 3.80, 0.0)
    one("DoorWood", [door], [door])
    p["DoorWoodBroken"] = [(f"Chunk_{i + 1}", at, [("Grey", box(-0.17, 0.17, -0.5, 0.5, -0.07, 0.07))], []) for i, at in enumerate(chunk_places())]
    gate = box(-2.65, 2.65, 0, 6.7, -0.07, 0.07)
    one("Portcullis", [gate], [gate])
    for i, s in enumerate((0.8, 1.2, 1.7, 2.3)):
        one(f"Boulder_{i + 1}", [prism(ngon(0, 0, s / 2, 8), s * 0.42, -s * 0.42)])
    wide, high, back, front = PILE
    pile = Mesh(np.array([[x, y, z] for x in (-wide / 2, wide / 2) for y, z in ((0, back), (0, front), (0.35, front), (high, pile_front(high)), (high, back))]),
                np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4), (5, 7, 6), (5, 8, 7), (5, 9, 8), (0, 5, 6), (0, 6, 1), (1, 6, 7), (1, 7, 2), (2, 7, 8), (2, 8, 3), (3, 8, 9), (3, 9, 4), (4, 9, 5), (4, 5, 0)]))
    one("RockPile", [pile], [pile])
    for i, n in enumerate(NAMES):
        s = box(-0.28, 0.28, -0.15, n[0] - 0.05, -0.14, 0.14)
        one(f"NameStone_{i + 1}", [s], [s])
    one("PowderKeg", [prism(ngon(0, 0, 0.155, 12), 0.42, 0)])


def chunk_places():
    edges = np.linspace(-DOOR_HALF, DOOR_HALF, PLANKS + 1)
    out = []
    for k in range(PLANKS):
        x = (edges[k] + edges[k + 1]) / 2
        cuts = [0.0, *SPLITS[k], door_top(x)]
        out += [(x, (a + b) / 2, 0.0) for a, b in zip(cuts[:-1], cuts[1:])]
    return out
