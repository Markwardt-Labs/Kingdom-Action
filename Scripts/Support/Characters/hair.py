"""Grows hair, beards and fur as sculpted locks: every lock starts on the skin, is combed, falls and slides over the body, and is then drawn as a tapered strand.

Supports build.py and is not run directly.
"""
import math

import numpy as np

import surface
from skin import rgb
from surface import Piece, lerp, smoothstep, unit


def fibonacci(count):
    """Directions spread evenly over a ball."""
    i = np.arange(count) + 0.5
    y = 1 - 2 * i / count
    r = np.sqrt(1 - y * y)
    a = math.pi * (1 + math.sqrt(5)) * i
    return np.stack([np.cos(a) * r, y, np.sin(a) * r], 1)


class Hair:
    """The hair of one person."""

    # How high above the middle of the skull the hair begins, in degrees, going from the front (0) to the back (180).
    line = ((0, 25, 45, 60, 72, 80, 92, 105, 130, 180), (47, 46, 38, 24, 4, -10, 4, -14, -36, -42))

    def __init__(self, person, color, tip=None, root=None, seed=3, line=None, vary=0.12):
        self.p, self.h = person, person.h
        self.random = np.random.default_rng(seed)
        self.color = rgb(color)
        self.tip = rgb(tip) if tip else np.minimum(self.color * 1.25, 1)
        self.root = rgb(root) if root else self.color * 0.6
        self.vary = vary
        if line:
            self.line = line
        spots = person.v[person.vw[:, person.sk.names.index("Head")] > 0.6]
        eye = self.h.joint("joint-l-eye")
        self.top, self.eye = spots[:, 1].max(), eye
        skull = spots[spots[:, 1] > eye[1] + 0.02]
        self.scale = (self.top - eye[1]) / 0.115
        self.center = np.array([0, eye[1] + 0.012 * self.scale, (skull[:, 2].min() + skull[:, 2].max()) / 2])
        self.size = np.array([np.abs(skull[:, 0]).max(), self.top - self.center[1], np.ptp(skull[:, 2]) / 2])
        self.head = person.limb_body("", "head")
        self.body = person.body
        self.pieces = []
        self.paths = []

    # Places on the head.

    def angles(self, p):
        """Azimuth (0 in front, 90 at the left ear, both sides alike) and elevation of points, in degrees."""
        d = np.asarray(p) - self.center
        return np.degrees(np.arctan2(np.abs(d[..., 0]), d[..., 2])), np.degrees(np.arctan2(d[..., 1], np.hypot(d[..., 0], d[..., 2])))

    def spot(self, azimuth, elevation):
        """The place on the skin in a direction from the middle of the skull. The azimuth is negative on the right."""
        a, e = math.radians(azimuth), math.radians(elevation)
        d = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
        r = self.head.outer(self.center, d, 0.4)
        return self.center + d * (r if r is not None else 0.1)

    def cap(self, lift=0.004, inset=2.0, shade=0.75):
        """A thin cover in the hair's color below the locks, so that no skin shows between them."""
        az, el = self.angles(self.p.v)
        field = np.radians(np.interp(az, *self.line) + inset - el) * 0.1
        head = self.p.vw[:, self.p.sk.names.index("Head")] + self.p.vw[:, self.p.sk.names.index("Neck")]
        field = np.where(head > 0.5, field, 1.0)
        fit = np.stack([np.radians(self.p.angle) * 0.1, np.radians(el) * 0.1], 1)
        edge = np.clip(-field / 0.03, 0, 1)
        piece = self.p.shell(field, offset=lambda v, n: lift * np.ones(len(v)), least=0.001, fit=fit, hide=False, rim=False, surface="Hair")
        piece.looks["colors"] = lerp(self.color, self.root, 0.4) * shade
        # The edge sinks into the skin.
        count = surface.rims(piece.f[:, :3])
        for loop, _ in count:
            spots, normals, _ = self.p.body.nearest(piece.v[loop])
            piece.v[loop] = spots - normals * 0.002
        self.field, self.edge = field, edge
        return piece

    def roots(self, count, low=None, high=90, front=0, back=180, jitter=0.35, margin=3.0):
        """Places evenly spread where hair grows."""
        d = fibonacci(count * 3)
        d = unit(d + self.random.normal(size=d.shape) * jitter * 2 / math.sqrt(count * 3))
        az = np.degrees(np.arctan2(np.abs(d[:, 0]), d[:, 2]))
        el = np.degrees(np.arcsin(d[:, 1]))
        floor = np.interp(az, *self.line) + margin
        ok = (el > (floor if low is None else np.maximum(floor, low))) & (el <= high) & (az >= front) & (az <= back)
        out = []
        for a, b, x in zip(az[ok], el[ok], d[ok, 0]):
            out.append(self.spot(math.copysign(a, x), b))
        return np.array(out)

    # Growing.

    def grow(self, roots, length, start, comb=None, gravity=0.25, clearance=0.012, stiff=0.75, step=0.012, face=True, body=None, spread=0.0, settle=0.7):
        """Paths of locks. Start and comb give a direction for points (n, 3); length and clearance are one number or one for each lock."""
        body = body or self.body
        n = len(roots)
        length = np.broadcast_to(np.asarray(length, float), (n,)).copy()
        clearance = np.broadcast_to(np.asarray(clearance, float), (n,))
        _, normals, _ = body.nearest(roots)
        p = roots - normals * 0.004
        d = unit(start(roots, normals) if callable(start) else np.broadcast_to(start, roots.shape))
        steps = int(math.ceil(length.max() / step))
        paths = [p.copy()]
        wander = self.random.normal(size=(n, 3)) * spread
        for i in range(steps):
            spots, normals, _ = body.nearest(p)
            away = ((p - spots) * normals).sum(1)
            near = np.exp(-np.maximum(away, 0) / 0.03)
            force = np.zeros_like(p)
            force[:, 1] -= gravity
            if comb is not None:
                force += comb(p, normals) * near[:, None]
            if face:
                # Hair keeps out of the face.
                az, el = self.angles(p)
                front = smoothstep(62, 38, az) * smoothstep(8, -8, el - np.interp(az, *self.line)) * (p[:, 1] > self.eye[1] - 0.14 * self.scale)
                force[:, 0] += np.sign(p[:, 0] + 1e-6) * front * 1.2
                force[:, 2] -= front * 0.5
            d = unit(d * stiff + force * (1 - stiff) * 2 + wander * 0.1)
            into = np.minimum((d * normals).sum(1), 0) * (away < clearance * 1.5)
            d = unit(d - normals * into[:, None])
            p = p + d * step
            spots, normals, _ = body.nearest(p)
            away = ((p - spots) * normals).sum(1)
            want = clearance * min((i + 1) / 4, 1)
            p = p + normals * (np.maximum(want - away, 0) * settle)[:, None]
            paths.append(p.copy())
        paths = np.stack(paths, 1)
        out = []
        for k in range(n):
            count = max(int(round(length[k] / step)), 4)
            out.append(paths[k, : count + 1])
        return out

    # Drawing.

    def lock(self, path, width=0.03, flat=0.45, segments=14, wave=0.0, waves=3.0, curl=0.0, curls=5.0, phase=None, taper=(0.35, 0.25), tip=0.0, twist=0.0, shade=1.0, sides=6, light=None, grow=0.35, out=None, surface_name="Hair", colors=None, keep=True, crowd=1.0):
        """One lock along a path. Waves swing sideways, curls wind around the path. A crowd above one places more of the segments near the root."""
        phase = self.random.uniform(0, 6.28) if phase is None else phase
        s = np.linspace(0, 1, segments + 1) ** crowd
        if crowd == 1:
            c = surface.catmull(path, segments + 1)
        else:
            fine = surface.catmull(path, (segments + 1) * 6)
            along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
            c = np.stack([np.interp(s * along[-1], along, fine[:, k]) for k in range(3)], 1)
        t = unit(np.gradient(c, axis=0))
        outward = c - self.center if out is None else np.broadcast_to(out, c.shape)
        outward = outward * np.array([1, 0.25, 1]) + np.array([0, 0.02, 0])
        side = unit(np.cross(t, outward))
        up = np.cross(side, t)
        swell = np.minimum(s / max(grow, 1e-3), 1) ** 1.2
        a = 2 * math.pi * waves * s + phase
        b = 2 * math.pi * curls * s + phase
        c = c + side * (wave * swell * np.sin(a) + curl * swell * np.cos(b))[:, None] + up * (wave * 0.35 * swell * np.cos(a * 0.9) + curl * swell * np.sin(b))[:, None]
        start, share = taper
        w = lerp(start, 1, smoothstep(0, share, s)) * (tip + (1 - tip) * np.sqrt(np.maximum(1 - smoothstep(0.45, 1.0, s) ** 1.3, 0)))
        w = np.maximum(w, 0.03)
        profile = surface.circle(sides, 0.5, flat)
        piece = surface.sweep(c, profile * width, up, scale=w, twist=twist * s if twist else None, caps=True, material="plain", surface=surface_name)
        own = 1 + self.random.normal() * self.vary
        base = lerp(self.root, self.color, smoothstep(0, 0.3, s)[:, None])
        base = lerp(base, self.tip, (smoothstep(0.45, 1.0, s) * 0.8)[:, None])
        base = base * np.clip(own, 0.7, 1.35) * shade
        if colors is not None:
            base = np.broadcast_to(colors, base.shape) * np.clip(own, 0.7, 1.35)
        rows = np.repeat(base, sides, 0)
        # The middle of a lock is lighter than its edges, as painted.
        middle = np.tile(0.82 + 0.3 * np.maximum(np.sin(np.arange(sides) / sides * 2 * math.pi), 0), segments + 1)
        rows = np.concatenate([rows * middle[:, None], base[:1], base[-1:]])
        piece.looks["colors"] = np.clip(rows, 0, 1)
        piece.path = c
        if keep:
            self.pieces.append(piece)
        return piece

    def locks(self, paths, width=0.03, **more):
        """Many locks; the width may be one for each."""
        width = np.broadcast_to(np.asarray(width, float), (len(paths),))
        return [self.lock(p, w * self.random.uniform(0.8, 1.2), **more) for p, w in zip(paths, width)]

    def braid(self, path, width=0.05, turns=9, segments=None, strands=3, tail=0.08, **more):
        """A plait of three strands along a path, tied near its end."""
        segments = segments or int(turns * 8)
        c = surface.catmull(path, segments + 1)
        t = unit(np.gradient(c, axis=0))
        outward = (c - self.center) * (1, 0.2, 1)
        side = unit(np.cross(t, outward))
        up = np.cross(side, t)
        s = np.linspace(0, 1, segments + 1)
        shrink = lerp(1.0, 0.55, smoothstep(0.1, 1, s))
        made = []
        for k in range(strands):
            a = 2 * math.pi * (s * turns / 3 * 1.0 + k / strands)
            q = c + side * (np.sin(a) * width * 0.34 * shrink)[:, None] + up * (np.sin(2 * a) * width * 0.17 * shrink)[:, None]
            piece = self.lock(q, width * 0.62, flat=0.62, segments=segments, taper=(0.8, 0.05), tip=0.55, **more)
            made.append(piece)
        self.braid_path = c
        return made

    def add(self, bind=None):
        """Hands the locks over to the person. Bind gives each piece its weights; without it everything hangs on the head."""
        w = self.p.only("Head")
        for piece in self.pieces:
            if bind is not None:
                piece.w = bind(piece)
            if piece.w is None:
                piece.w = np.tile(w, (len(piece.v), 1))
            self.p.pieces.append(piece)
        return self.pieces

    # Hanging hair on chains of bones.

    def chain(self, name, points, parent="Head"):
        """A chain of bones that the game lets swing. The points run from where it hangs to its end."""
        names = []
        for i, q in enumerate(np.asarray(points, float)):
            bone = f"Hair_{name}_{i}"
            self.p.sk.add(bone, names[-1] if names else parent, q)
            names.append(bone)
        return names

    def hang(self, chains, start=0.0, blend=0.05, hold="Head"):
        """A rule that binds pieces to chains: across by nearness, along by how far down the chain a point lies. Chains are lists of bone names."""
        sk = self.p.sk
        spots = [np.array([sk.shaped[sk.names.index(b)] for b in chain]) for chain in chains]

        def bind(piece):
            w = np.zeros((len(piece.v), len(sk.names)))
            far = []
            along = []
            for q in spots:
                best, where = np.full(len(piece.v), 1e9), np.zeros(len(piece.v))
                for i in range(len(q) - 1):
                    e = q[i + 1] - q[i]
                    t = np.clip(((piece.v - q[i]) @ e) / (e @ e), 0, 1)
                    d = np.linalg.norm(piece.v - q[i] - t[:, None] * e, axis=1)
                    near = d < best
                    best, where = np.where(near, d, best), np.where(near, i + t, where)
                past = ((piece.v - q[0]) @ unit(q[1] - q[0]))
                far.append(best)
                along.append(np.where(past < 0, past / blend, where))
            far = np.stack(far, 1)
            share = np.exp(-(far - far.min(1, keepdims=True)) / 0.025)
            share /= share.sum(1, keepdims=True)
            for k, chain in enumerate(chains):
                at = along[k] - start
                loose = smoothstep(-0.6, 0.6, at)
                w[:, sk.names.index(hold)] += share[:, k] * (1 - loose)
                at = np.clip(at, 0, len(chain) - 1.001)
                i = np.floor(at).astype(int)
                f = at - i
                for j, b in enumerate(chain[:-1]):
                    column = sk.names.index(b)
                    # A bone moves what lies between its own joint and the next one.
                    w[:, column] += share[:, k] * loose * np.where(i == j, 1 - smoothstep(0.5, 1, f) * 0.5 - (1 - smoothstep(0, 0.5, f)) * (0.5 if j else 0.0), 0)
                    if j:
                        w[:, column] += share[:, k] * loose * np.where(i == j - 1, smoothstep(0.5, 1, f) * 0.5, 0)
                    if j + 1 < len(chain) - 1:
                        w[:, column] += share[:, k] * loose * np.where(i == j + 1, (1 - smoothstep(0, 0.5, f)) * 0.5, 0)
                last = sk.names.index(chain[-2])
                w[:, last] += share[:, k] * loose * np.where(i == len(chain) - 2, smoothstep(0.5, 1, f) * 0.5, 0)
            return w / np.maximum(w.sum(1, keepdims=True), 1e-9)

        return bind

    def even_path(self, path, count=24):
        return surface.catmull(path, count)

    def groups(self, paths, azimuths, joints=5, below=None, names=None, parent="Head"):
        """Chains of bones through the middle of the hanging hair, one for each azimuth. Below says at which height they begin."""
        below = self.eye[1] - 0.05 * self.scale if below is None else below
        ways = np.stack([self.even_path(q) for q in paths])
        low = ways[:, -6:].mean(1) - self.center
        az = np.degrees(np.arctan2(low[:, 0], low[:, 2]))
        chains = []
        for k, a in enumerate(azimuths):
            off = np.abs((az - a + 180) % 360 - 180)
            near = off < 38
            if near.sum() < 2:
                near = off <= np.sort(off)[min(3, len(off) - 1)]
            middle = ways[near].mean(0)
            start = np.argmax(middle[:, 1] < below) if (middle[:, 1] < below).any() else len(middle) // 2
            part = surface.catmull(middle[min(start, len(middle) - 4):], joints + 1)
            chains.append(self.chain(names[k] if names else f"{k}", part, parent))
        return chains


def mane(p, color, tip=None, root=None, length=0.42, count=170, width=0.034, wave=0.014, waves=3.0, curl=0.0, curls=5.0, volume=0.03, part=0.0, back=0.35, side=0.75, gravity=0.3, messy=0.3,
         segments=15, seed=5, chains=(180, 125, -125, 75, -75), joints=5, cap=0.6, front_length=0.85, lift=0.5, line=None, spread=0.5, flyaway=24, flat=0.42, twist=0.0, layers=0.45, vary=0.12, sides=6, comb=None, face=True, fringe=0, fringe_length=0.6):
    """Long loose hair that falls from a parting over shoulders and back and swings on bones. Part is where the parting lies (x), back and side say where the hair is combed to."""
    h = Hair(p, color, tip=tip, root=root, seed=seed, line=line, vary=vary)
    if cap:
        h.cap(shade=cap)
    roots = h.roots(count, jitter=0.45, margin=2)
    az, el = h.angles(roots)
    r = h.random

    def own_comb(q, n):
        x = q[:, 0] - part
        d = np.stack([np.sign(x + 1e-9) * side * smoothstep(-0.01, 0.05, np.abs(x)), np.full(len(q), -0.35), np.full(len(q), -back)], 1)
        return unit(d - n * (d * n).sum(1, keepdims=True))

    combing = comb or own_comb

    def start(q, n):
        return combing(q, n) * 0.8 + n * lift + r.normal(size=q.shape) * 0.3 * messy

    # Locks from low on the head are the shortest and lie closest to the neck.
    size = length * lerp(1 - layers, 1.0, smoothstep(-25, 45, el)) * r.uniform(0.85, 1.15, len(roots)) * np.where(az < 60, front_length, 1.0) + 0.05
    lift_off = volume * lerp(0.25, 1.15, smoothstep(-10, 75, el)) + 0.005
    paths = h.grow(roots, size, start, combing, gravity=gravity, clearance=lift_off, stiff=0.8, step=0.014, spread=spread * messy * 2, face=face)
    names = h.groups([q for q, s in zip(paths, size) if s > length * 0.6], chains, joints) if chains else []
    segments = max(segments, int(math.ceil(waves * length / 0.42 * 8)), int(math.ceil(curls * 7)) if curl else 0)
    h.locks(paths, width, flat=flat, segments=segments, wave=wave, waves=waves * length / 0.42, curl=curl, curls=curls, taper=(0.5, 0.15), sides=sides, twist=twist)
    if fringe:
        # A few strands fall over the temples.
        sides_of = np.where(np.arange(fringe) % 2 == 0, 1, -1)
        front = np.array([h.spot(s * r.uniform(24, 56), np.interp(30, *h.line) + r.uniform(4, 16)) for s in sides_of])
        way = lambda q, n: np.stack([np.sign(q[:, 0]) * 0.9, np.full(len(q), -0.5), np.full(len(q), 0.35)], 1) * 0.8 + n * lift
        falls = h.grow(front, length * fringe_length * r.uniform(0.7, 1.2, fringe), way, None, gravity=gravity * 1.2, clearance=0.012, stiff=0.8, step=0.014, spread=spread * messy * 2, face=False)
        h.locks(falls, width * 0.6, flat=flat, segments=segments, wave=wave, waves=waves * fringe_length, curl=curl, curls=curls * fringe_length, taper=(0.5, 0.15), sides=sides)
    if flyaway:
        pick = r.choice(len(paths), flyaway)
        for k in pick:
            q = paths[k] + r.normal(size=3) * 0.004
            out = unit((q - h.center) * (1, 0.2, 1))
            q = q + out * (np.linspace(0, 1, len(q)) ** 1.5 * r.uniform(0.01, 0.035))[:, None]
            h.lock(q, width * 0.35, segments=segments, wave=wave * 1.5, waves=waves * length / 0.42 * 1.2, curl=curl, curls=curls, sides=4)
    h.add(h.hang(names) if names else None)
    h.chains = names
    return h
