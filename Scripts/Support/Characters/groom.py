"""Hair and beards as one combed mass: a piece of the skin raised by the thickness of the hair, with locks carved into it that run the way it is combed, and loose locks laid over it.

Supports build.py and is not run directly. Regions are told on the base mesh, so that they lie the same way on every face: the angle around the head
(0 in front, about 55 to 105 at the ears) and the height from the eyes in shares of half their distance (the nose ends at -1.6, the lips meet at -2.2, the chin ends at -3.6).
"""

import numpy as np

import rig
import surface
from skin import rgb, source_joint
from surface import Noise, Piece, catmull, lerp, smoothstep, unit


def based(p):
    """The places of the refined body on the base mesh."""
    if not hasattr(p, "base"):
        quads = p.lookup[p.source.faces[p.body_faces]]
        p.base = surface.refine(p.source.vertices[p.body_vertices], quads)[0]
    return p.base


class Place:
    """Where points lie on the head."""

    def __init__(self, p, base, v, n, head):
        eye = source_joint(p.source, "joint-l-eye")
        self.v, self.n, self.head = v, n, head
        self.x, self.high, self.deep = base[:, 0] / eye[0], (base[:, 1] - eye[1]) / eye[0], base[:, 2]
        self.across = np.abs(self.x)
        self.angle = np.degrees(np.arctan2(np.abs(base[:, 0]), base[:, 2] - 0.35))
        self.side = np.where(base[:, 0] < 0, -1.0, 1.0)

    def line(self, *points):
        """A value that changes with the angle around the head: (angle, value) pairs."""
        return np.interp(self.angle, *zip(*points))


def spread(v, quads, directions):
    """Numbers over a mesh that grow by the way gone in each of the given directions (each an array of one direction per vertex), by least squares."""
    e = np.unique(np.sort(np.concatenate([quads[:, [0, 1]], quads[:, [1, 2]], quads[:, [2, 3]], quads[:, [3, 0]], quads[:, [0, 2]]]), 1), axis=0)
    a, b = e.T
    way = v[b] - v[a]
    count = len(v)

    def back(values):
        return np.bincount(b, values, count) - np.bincount(a, values, count)
    out = []
    for d in directions:
        want = (way * (d[a] + d[b]) / 2).sum(1)
        x = np.zeros(count)
        r = back(want)
        q, size = r.copy(), r @ r
        for _ in range(500):
            lq = back(q[b] - q[a]) + 1e-7 * q
            step = size / max(q @ lq, 1e-20)
            x += step * q
            r -= step * lq
            new = r @ r
            if new < 1e-10 * count * 1e-4:
                break
            q, size = r + q * new / size, new
        out.append(x)
    return out


def combed(p, region, comb, height, colors, long=None, rounds=1, lock=0.012, depth=0.0035, fine=0.45, reach=0.075, ragged=0.005, seed=1, moves=False, gather=None):
    """One combed mass of hair. Every function gets a Place.
    Region is negative (in meters) where hair grows, comb the way it lies, height its thickness in meters, long a way it is drawn out beyond that. Colors are those of the depth between the locks, of the locks, and of their lit ridges.
    Lock is the breadth of the locks carved into it, depth how deep they are carved, reach about how long they are, ragged how far single strands reach over the edge. Moves lets it go with what the face does, as a beard has to."""
    base = based(p)
    head = p.vw[:, rig.index["Head"]] + p.vw[:, rig.index["Neck"]]
    field = np.where(head > 0.4, region(Place(p, base, p.v, p.n, head)), 1.0)
    keep = (field[p.quads] < 0.010).any(1) & (head[p.quads] > 0.4).all(1)
    used, inverse = np.unique(p.quads[keep], return_inverse=True)
    v, f = p.v[used], inverse.reshape(-1, 4)
    carried = np.concatenate([base[used], p.vw[used]], 1)
    for _ in range(rounds):
        v, f, carried = surface.refine(v, f, carried)
    n = Piece(v, f).normals()
    place = Place(p, carried[:, :3], v, n, None)
    way = comb(place)
    way = unit(way - n * (way * n).sum(1, keepdims=True) + 1e-9)
    across = np.cross(n, way)
    side, along = spread(v, f, (across, way))
    noise, other = Noise(seed), Noise(seed + 7)
    q = np.stack([side / lock, along / reach, np.zeros(len(v))], 1)
    q[:, 0] += 0.35 * other(np.stack([side / 0.03, along / 0.03, along * 0], 1))
    first = noise(q * (1.0, 1.0, 1))
    second = other(q * (2.6, 1.7, 1) + 11)
    third = noise(q * (6.0, 2.5, 1) + 23)
    # Where the noise crosses zero lies a furrow, between furrows a rounded lock.
    ridge = 1 - np.exp(-np.abs(first) / 0.16)
    small = 1 - np.exp(-np.abs(second) / 0.20)
    field = region(place) + ragged * (0.75 * first + 0.55 * second + 0.5 * third)
    thick = height(place)
    # The edge sinks into the skin, so that strands end there one by one.
    rise = smoothstep(0.0035, -0.016, field)
    up = thick * rise + depth * ((ridge - 0.62) + fine * (small - 0.6)) * smoothstep(0.004, -0.010, field) - 0.0030 * smoothstep(-0.002, 0.004, field) + 0.0005
    v = v + n * up[:, None]
    if long is not None:
        v = v + long(place) * (rise * (0.80 + 0.20 * ridge + 0.10 * second))[:, None]
    deep, plain, light = (rgb(c) for c in colors)
    # The locks differ from one another.
    tone = other(np.stack([side / (lock * 1.6), along / (reach * 1.8), side * 0 + 5], 1))
    c = lerp(deep, plain, smoothstep(0.05, 0.75, ridge * (0.55 + 0.45 * small))[:, None])
    c = lerp(c, light, (np.clip(0.42 * smoothstep(0.55, 1.0, ridge) * smoothstep(0.3, 0.9, small) + 0.40 * tone, 0, 1))[:, None])
    c = c * (1 + 0.13 * third)[:, None]
    # Nothing of what lies below the skin is kept.
    shown = (field < 0.0045)[f].any(1)
    used, inverse = np.unique(f[shown], return_inverse=True)
    piece = Piece(v[used], inverse.reshape(-1, 4), carried[used, 3:], None, np.stack([side, along], 1)[used] / (0.040, 0.16), surface="Hair")
    if gather is not None:
        piece.v = gather(piece.v)
    piece.looks.update(colors=np.clip(c[used], 0, 1), least_light=0.50)
    piece.along = way[used]
    if moves:
        piece.looks["moves"] = True
    p.pieces.append(piece)
    # What is laid over the mass lies on the skin where the mass ends.
    skin = p.limb_body("", "head")
    whole = surface.join([Piece(piece.v, piece.f, np.zeros((len(piece.v), 1))), Piece(skin.v, skin.f, np.zeros((len(skin.v), 1)))])
    piece.body = surface.Body(whole.v, whole.f, whole.w)
    return piece


def tufts(p, mass, starts, comb, colors, length=0.05, width=0.012, lift=0.0015, segments=8, sides=5, flat=0.45, bend=0.0, fall=0.0, away=0.0, seed=1, soft=0.65, vary=0.10, taper=(0.55, 0.3), wave=0.0, waves=1.3, moves=False, cling=0.75, messy=0.0):
    """Locks laid over a combed mass, which give it an outline: they begin at the starts, follow the comb over it and come free at their ends. Comb gets points and normals. Length and width may be one for each; fall pulls the ends down, away lifts them off; cling (0 to 1) draws what has come off back to the mass, messy turns each lock its own way."""
    import hair as hairs
    r = np.random.default_rng(seed)
    h = hairs.Hair(p, colors[1], tip=colors[2], root=colors[0], seed=seed, vary=vary)
    long = np.broadcast_to(np.asarray(length, float), (len(starts),))
    wide = np.broadcast_to(np.asarray(width, float), (len(starts),))
    made = []
    for start, size, breadth in zip(np.asarray(starts, float), long, wide):
        size *= r.uniform(0.8, 1.2)
        count = 14
        spot, normal, _ = (x[0] for x in mass.body.nearest(start[None]))
        q = [spot - normal * breadth * 0.22]
        d = comb(spot[None], normal[None])[0]
        turn = r.normal() * bend
        own = r.normal(size=3) * messy
        for k in range(count - 1):
            s = k / (count - 1)
            want = comb(q[-1][None], normal[None])[0]
            d = unit(d * 0.55 + want * 0.45 + np.cross(normal, want) * turn + np.array([0, -1.0, 0]) * fall * s + normal * away * s ** 2 + own * 0.45)
            step = q[-1] + d * size / (count - 1)
            spot, normal, _ = (x[0] for x in mass.body.nearest(step[None]))
            high = (step - spot) @ normal
            least = lift * smoothstep(0, 0.25, s) - breadth * 0.22 * smoothstep(0.25, 0, s)
            most = least + 0.0015 + away * 0.10 * s ** 2
            if high < least:
                step = step + normal * (least - high)
            elif high > most:
                step = step - normal * (high - most) * cling
            q.append(step)
        q = np.array(q)
        q[1:-1] = (q[:-2] + q[2:] + 2 * q[1:-1]) / 4
        piece = h.lock(q, breadth * r.uniform(0.85, 1.2), flat=flat, segments=segments, sides=sides, taper=taper, wave=wave, waves=waves, out=normal_of(mass, q, segments + 1))
        piece.looks["least_light"] = 0.50
        if soft:
            # Light falls on a lock mostly as on the mass it is part of.
            _, round_it, _ = mass.body.nearest(piece.v)
            shaded = unit(lerp(piece.normals(), round_it, soft))
            piece.normals = lambda shaded=shaded: shaded
        if moves:
            piece.looks["moves"], piece.anchor = True, q[0]
        made.append(piece)
    h.add()
    return made


def rounded(p, pieces, soft=0.7):
    """Lets the light fall on long locks as if they were one round mass, which keeps them from looking like straw. Above the eyes that is the head, below them a pillar around the neck."""
    eye, neck = p.h.joint("joint-l-eye"), p.joint["Neck"]
    middle = np.array([0, eye[1] + 0.03, eye[2] - 0.09])
    for piece in pieces:
        above = smoothstep(eye[1] - 0.06, eye[1] + 0.05, piece.v[:, 1])[:, None]
        out = lerp((piece.v - (0, 0, neck[2] + 0.02)) * (1, 0, 1), piece.v - middle, above)
        n = piece.normals()
        out = unit(out)
        shaded = unit(lerp(n, out, soft * smoothstep(-0.5, 0.2, (n * out).sum(1))[:, None]))
        piece.normals = lambda shaded=shaded: shaded
        piece.looks["least_light"] = 0.45


def layers(p, mass, way, colors, rows, seed=1, **looks):
    """Loose locks in layers over the hair of the head. Rows are (lowest, highest, how many, length, width, lift), heights told from the eyes in shares of half their distance; more can follow in a dictionary."""
    eye, size = p.h.joint("joint-l-eye"), np.linalg.norm(p.h.joint("joint-l-eye") - p.h.joint("joint-r-eye")) / 2
    v = mass.v
    high = (v[:, 1] - eye[1]) / size
    r = np.random.default_rng(seed)
    for k, (low, up, count, long, wide, lift, *more) in enumerate(rows):
        own = {**looks, **(more[0] if more else {})}
        where = own.pop("where", None)
        ok = (high > low) & (high < up)
        if where is not None:
            ok &= where(v)
        elif low < 0:
            ok &= v[:, 2] < eye[2] - 0.10
        at = np.nonzero(ok)[0]
        tufts(p, mass, v[at][spaced(v[at], count, r)], way, colors, **{**dict(length=long, width=wide, lift=lift, away=0.02, bend=0.04, flat=0.55, seed=seed * 10 + k, segments=8), **own})


def swept(p, side=0.12, wide=0.18, part=-0.012, down=0.35):
    """A way over the head for loose locks: back from the brow, down behind the ears."""
    eye, size = p.h.joint("joint-l-eye"), np.linalg.norm(p.h.joint("joint-l-eye") - p.h.joint("joint-r-eye")) / 2

    def way(q, m):
        up = np.clip(((q[:, 1] - eye[1]) / size - 1.6) / 1.3, 0, 1)
        behind = smoothstep(eye[2] - 0.10, eye[2] - 0.17, q[:, 2])
        d = np.stack([np.sign(q[:, 0] - part) * (side + wide * up), -down * (1 - up) - 1.1 * behind, -1.0 + 0.8 * behind], 1)
        return unit(d - m * (d * m).sum(1, keepdims=True))
    return way


def normal_of(mass, q, count):
    """The way out of a mass along a line."""
    _, n, _ = mass.body.nearest(surface.catmull(q, count))
    for _ in range(3):
        n[1:-1] = unit(n[:-2] + n[2:] + 2 * n[1:-1])
    return n


# Beards.

def beard(p, colors, cheeks=0.0, thick=0.006, chin=0.010, long=0.0, ahead=0.25, lock=0.011, depth=0.0030, seed=3, whiskers=1.0, tips=34, tip_length=0.034, tip_width=1.15, sideburns=True, wide=1.0, lips=1.0, low=0.0, mustache=1.0, part=0.10, reach=0.06, wave=0.0):
    """A beard that is part of the face: mustache, cheeks and chin in one, combed down and back along the jaw. Cheeks moves its upper edge there (up is positive), thick and chin are its thickness on the jaw and at the chin,
    long how far it hangs beyond the chin (in meters), tips how many loose locks end at its lower edge. Lips is how much of the mouth it leaves free, low moves its edge on the neck down."""
    unit_size = np.linalg.norm(p.h.joint("joint-l-eye") - p.h.joint("joint-r-eye")) / 2

    def region(q):
        top = q.line((0, -1.70), (8, -1.74), (13, -1.96), (19, -2.30 + cheeks), (27, -2.22 + cheeks), (35, -1.85 + cheeks), (41, -1.20 + cheeks), (45, -0.40 + cheeks * 0.5), (48, 0.35), (52, 0.8 if sideburns else -0.6), (100, 0.8))
        under = q.line((0, -4.25 - low), (30, -4.05 - low), (55, -3.60 - low), (75, -3.05 - low * 0.5), (90, -2.5))
        field = np.maximum(q.high - top, under - q.high)
        # Behind it ends before the ear, below the ear at the corner of the jaw.
        field = np.maximum(field, (q.angle - np.interp(q.high, [-3.4, -2.7, -2.1, -1.6, -0.5, 1], [86, 76, 66, 60, 58, 57])) * 0.045)
        # The mouth stays free, and the hollow below the lower lip thins out.
        mouth = 1 - np.sqrt((q.across / (0.86 * lips)) ** 2 + ((q.high + 2.215) / (0.42 * lips)) ** 2)
        field = np.maximum(field, np.where(q.angle < 40, mouth * 0.42, -9))
        beside = np.exp(-((q.across - 0.50) / 0.20) ** 2 - ((q.high + 2.78) / 0.13) ** 2) * 0.26 - 0.10
        return np.maximum(field, np.where(q.angle < 30, beside, -9)) * unit_size

    def lip(q):
        return smoothstep(-2.30, -2.05, q.high) * smoothstep(24, 15, q.angle)

    def comb(q):
        out = np.stack([q.side * (0.10 + 0.25 * smoothstep(8, 40, q.angle)), -1.0 + 0 * q.x, -0.55 * smoothstep(28, 60, q.angle)], 1)
        hair = np.stack([q.side * smoothstep(0, part, q.across) * 1.0, -0.42 - 0.9 * smoothstep(0.45, 0.95, q.across), -0.25 + 0 * q.x], 1)
        return lerp(out, hair, lip(q)[:, None])

    def height(q):
        front = np.exp(-(q.angle / 34.0) ** 2) * smoothstep(-2.5, -3.1, q.high)
        high = lerp(thick * lerp(0.35, 1.0, smoothstep(-0.6, -2.6, q.high)), chin, front)
        high = lerp(high, 0.0062 * mustache * lerp(0.75, 1.0, smoothstep(0.0, 0.4, q.across)), lip(q))
        return high * smoothstep(-4.3 - low, -3.7, q.high) * lerp(1.0, 0.55, smoothstep(50, 78, q.angle))

    def drawn(q):
        share = np.exp(-(q.angle / (38.0 * wide)) ** 2) * smoothstep(-2.55, -3.45, q.high) * smoothstep(-4.4 - low, -3.75, q.high)
        return np.stack([0 * share, -1.0 * share, ahead * share], 1) * long

    mass = combed(p, region, comb, height, colors, long=drawn if long else None, lock=lock, depth=depth, reach=reach, seed=seed, moves=True, ragged=0.0045, rounds=1)
    r = np.random.default_rng(seed + 1)
    eye = p.h.joint("joint-l-eye")
    v, n = mass.v, mass.body.n[:len(mass.v)]
    x, y = np.abs(v[:, 0]) / unit_size, (v[:, 1] - eye[1]) / unit_size
    mouth = p.h.joint("joint-mouth")

    def way(q, m):
        # On the finished beard: down, back along the jaw, and the mustache to its sides.
        s = np.sign(q[:, 0] + 1e-9)
        a = np.abs(q[:, 0]) / unit_size
        back = smoothstep(0.9, 1.9, a)
        d = np.stack([s * (0.12 + 0.12 * back), -1.0 + 0 * a, -0.45 * back + 0.10 * (1 - back)], 1)
        return unit(d - m * (d * m).sum(1, keepdims=True))

    def way_lip(q, m):
        s = np.sign(q[:, 0] + 1e-9)
        a = np.abs(q[:, 0]) / unit_size
        d = np.stack([s * 1.0, -0.40 - 1.6 * smoothstep(0.5, 0.95, a), -0.35 + 0 * a], 1)
        return unit(d - m * (d * m).sum(1, keepdims=True))

    # Locks at the chin and along the jaw, and those of the mustache.
    ok = np.nonzero((y < -2.70) & (n[:, 1] > -0.80) & (n[:, 2] > -0.2))[0]
    if tips and len(ok):
        pick = spaced(v[ok], tips, r)
        starts = v[ok][pick]
        size = tip_length * lerp(0.75, 1.15, np.exp(-(np.abs(starts[:, 0]) / unit_size / 0.9) ** 2))
        tufts(p, mass, starts, way, colors, length=size, width=lock * tip_width, away=0.10, fall=0.15, bend=0.05, seed=seed + 2, moves=True, wave=wave)
    if whiskers:
        rows = []
        for s in (1, -1):
            for k in range(int(7 * whiskers)):
                t = k / max(int(7 * whiskers) - 1, 1)
                rows.append((s * lerp(0.10, 0.72, t) * unit_size, mouth[1], 0))
        upper = np.nonzero((y > -1.98) & (y < -1.72) & (x < 0.85) & (n[:, 2] > 0.2))[0]
        if len(upper):
            starts = np.array([v[upper][np.argmin(np.abs(v[upper, 0] - q[0]) + 0.3 * np.abs(y[upper] + 1.80) * unit_size)] for q in rows])
            tufts(p, mass, starts, way_lip, colors, length=0.024 * unit_size / 0.031, width=0.0075, lift=0.0008, segments=6, bend=0.03, seed=seed + 3, moves=True, fall=0.1)
    return mass


def brows(p, colors, line=((-0.62, 0.62), (-0.2, 0.76), (0.35, 0.82), (0.95, 0.56)), count=17, length=0.021, width=0.0055, seed=8, wild=0.12):
    """Bushy brows of real hair, combed outward. Line tells them from the eye in shares of half the distance of the eyes, from the nose outward."""
    eye, size = p.h.joint("joint-l-eye"), np.linalg.norm(p.h.joint("joint-l-eye") - p.h.joint("joint-r-eye")) / 2
    skin = p.limb_body("", "head")
    fake = Piece(skin.v, skin.f, np.zeros((len(skin.v), 1)))
    fake.body = skin
    r = np.random.default_rng(seed)
    path = catmull(np.array([(x, y, 0) for x, y in line]), 40)
    for s in (1, -1):
        starts = []
        for k in range(count):
            x, y, _ = path[int(k / (count - 1) * 33)]
            y += (r.uniform(-0.06, 0.05)) * (1 - 0.5 * k / count)
            spot = np.array([s * (eye[0] + x * size * 0.92), eye[1] + y * size, eye[2] - 0.08])
            far = skin.outer(spot, np.array([0, 0, 1.0]), 0.2)
            if far:
                starts.append(spot + (0, 0, far))

        def way(q, m):
            t = np.clip((np.abs(q[:, 0]) - eye[0]) / size, -0.7, 1)
            d = np.stack([s * (0.55 + 0.6 * smoothstep(-0.6, 0.1, t)), 0.75 - 1.15 * smoothstep(-0.6, 0.8, t), 0 * t], 1)
            return unit(d - m * (d * m).sum(1, keepdims=True))
        tufts(p, fake, np.array(starts), way, colors, length=length, width=width, lift=0.0012, segments=5, sides=4, flat=0.6, away=0.10, messy=wild, seed=seed, moves=True)


def spaced(points, count, random):
    """Picks points that keep apart from each other."""
    chosen = [int(random.integers(len(points)))]
    far = np.linalg.norm(points - points[chosen[0]], axis=1)
    while len(chosen) < min(count, len(points)):
        k = int(np.argmax(far))
        chosen.append(k)
        far = np.minimum(far, np.linalg.norm(points - points[k], axis=1))
    return np.array(chosen)


# The hair of the head.

def crop(p, colors, line, comb, height, lock=0.016, depth=0.0045, seed=2, reach=0.09, ragged=0.006, rounds=1, fine=0.45, long=None, gather=None):
    """The hair of the head as one combed mass.  Line is its edge: (angle, height) pairs from the forehead (0) over the ears (55 to 105) to the nape (180)."""
    unit_size = np.linalg.norm(p.h.joint("joint-l-eye") - p.h.joint("joint-r-eye")) / 2

    def region(q):
        return (q.line(*line) - q.high) * unit_size
    return combed(p, region, comb, height, colors, lock=lock, depth=depth, reach=reach, seed=seed, ragged=ragged, rounds=rounds, fine=fine, long=long, gather=gather)


def scalp(p, colors, line, seed=2, height=0.0055):
    """Hair close to the head below a long mane, parted in the middle, so that no skin shows between its locks."""
    def comb(q):
        side = np.clip(q.x / 0.5, -1, 1)
        return np.stack([lerp(1.0, 0.25, smoothstep(2.6, 0.5, q.high)), -side * lerp(0.2, 1.0, smoothstep(2.6, 0.5, q.high)), -0.55 * side], 1)
    return crop(p, colors, line, comb, lambda q: height + 0 * q.x, lock=0.014, depth=0.0035, reach=0.09, seed=seed)
