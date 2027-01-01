"""Long hair that falls in clumps: a few guides are grown over head and body, neighbors share their waves, and each guide carries broad, narrow and fine locks.

Supports build.py and is not run directly. Built on hair.Hair, for heads that hair.mane makes too stringy.
"""
import math

import numpy as np

import surface
from hair import Hair
from surface import lerp, smoothstep, unit


def frames_of(path, center):
    """Tangent, side and outward direction along a path of hair."""
    t = unit(np.gradient(path, axis=0))
    out = (path - center) * np.array([1, 0.25, 1]) + np.array([0, 0.02, 0])
    side = unit(np.cross(t, out))
    return t, side, np.cross(side, t)


def clear(h, path, least, obstacles=(), skip=2):
    """Pushes the points of a path off the body and out of round obstacles (center, radii)."""
    q = path.copy()
    spots, normals, _ = h.body.nearest(q[skip:])
    away = ((q[skip:] - spots) * normals).sum(1)
    want = least * np.minimum(np.arange(1, len(away) + 1) / 3, 1)
    q[skip:] += normals * np.clip(want - away, 0, 0.12)[:, None]
    for center, radii in obstacles:
        d = (q - center) / radii
        r = np.linalg.norm(d, axis=1)
        inside = (r < 1) & (np.arange(len(q)) >= skip)
        q[inside] = center + d[inside] / np.maximum(r[inside], 0.2)[:, None] * radii
    return q


def even(path, rounds=2):
    q = path.copy()
    for _ in range(rounds):
        q[1:-1] = (q[:-2] + q[2:] + 2 * q[1:-1]) / 4
    return q


class Tresses:
    """The long hair of one person while it is put together."""

    def __init__(self, p, color, tip=None, root=None, seed=3, line=None, vary=0.08, cap=0.6, obstacles=()):
        self.p = p
        self.h = Hair(p, color, tip=tip, root=root, seed=seed, line=line, vary=vary)
        self.r = self.h.random
        self.obstacles = [(np.asarray(c, float), np.asarray(s, float) * np.ones(3)) for c, s in obstacles]
        self.guides = []
        self.chains = None
        self.cover = self.h.cap(shade=cap) if cap else None

    def on_head(self, stops):
        """Points above the skin of the head: (azimuth, elevation, lift), or plain places in meters given as arrays."""
        out = []
        for s in stops:
            if isinstance(s, np.ndarray):
                out.append(s)
            else:
                spot = self.h.spot(s[0], s[1])
                out.append(spot + unit(spot - self.h.center) * s[2])
        return np.array(out)

    def guide(self, path, **more):
        """Adds one guide drawn by hand."""
        self.guides.append((np.asarray(path, float), more))

    def grown(self, count, length, comb, lift=0.5, volume=0.04, gravity=0.3, stiff=0.8, layers=0.35, spread=0.3, front_length=1.0, front=0, back=180, low=None, high=90, margin=3, messy=0.2, face=True, size_of=None, bloom=0.0, **more):
        """Grows guides from places spread over the head."""
        h, r = self.h, self.r
        roots = h.roots(count, jitter=0.3, margin=margin, front=front, back=back, low=low, high=high)
        az, el = h.angles(roots)
        start = lambda q, n: comb(q, n) * 0.8 + n * lift + r.normal(size=q.shape) * 0.25 * messy
        size = length * lerp(1 - layers, 1.0, smoothstep(-25, 45, el)) * r.uniform(0.9, 1.1, len(roots)) * np.where(az < 60, front_length, 1.0) + 0.04
        if size_of is not None:
            size = size * size_of(roots)
        off = volume * lerp(0.25, 1.15, smoothstep(-10, 75, el)) + 0.006
        paths = h.grow(roots, size, start, comb, gravity=gravity, clearance=off, stiff=stiff, step=0.014, spread=spread, face=face)
        for q, e in zip(paths, el):
            if bloom:
                # Lying close to the head, the hair can still stand off the back further down.
                out = unit((q - h.center) * (1, 0, 1))
                q = q + out * (bloom * r.uniform(0.2, 1.0) * smoothstep(h.eye[1] - 0.16 * h.scale, h.eye[1] - 0.5 * h.scale, q[:, 1]))[:, None]
            # Hair on top begins broad, hair low at the neck thin, so that no cut ends show.
            self.guides.append((q, {"start": lerp(0.2, 0.5, smoothstep(5, 40, e)), **more}))
        return paths

    def hug(self, points, near):
        """How far waves and locks spread at each point: by near beside the head, growing to all of it at the shoulders."""
        eye, scale = self.h.eye[1], self.h.scale
        return lerp(near, 1.0, smoothstep(eye, eye - 0.22 * scale, points[:, 1]))

    def waved(self, path, wave, length, phase, swell=0.3, height=None, rise=0.4, near=1.0):
        """Lays a wave over a guide. Guides beside each other swing together, since the wave is counted from the same height."""
        c = surface.catmull(path, max(int(np.linalg.norm(np.diff(path, axis=0), axis=1).sum() / 0.012), 12))
        along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        height = self.h.eye[1] - 0.12 if height is None else height
        below = c[:, 1] < height
        origin = along[np.argmax(below)] if below.any() else along[-1]
        a = 2 * math.pi * (along - origin) / length + phase
        t, side, up = frames_of(c, self.h.center)
        grow = smoothstep(0, swell, along) * self.hug(c, near)
        return c + side * (wave * grow * np.sin(a))[:, None] + up * (wave * rise * grow * np.sin(a + 1.3))[:, None]

    def curled(self, path, radius, pitch, phase, turn=1, swell=0.06, tail=0.3, detail=9, near=1.0):
        """Winds a path into a corkscrew. Detail counts the steps of one turn, near is how much of its width it has beside the head."""
        size = np.linalg.norm(np.diff(path, axis=0), axis=1).sum()
        count = max(int(size / pitch * detail), 12)
        c = surface.catmull(path, count)
        along = np.linspace(0, size, count)
        t, side, up = frames_of(c, self.h.center)
        a = 2 * math.pi * along / pitch * turn + phase
        grow = smoothstep(0, swell, along) * lerp(1, 0.55, smoothstep(1 - tail, 1, along / size)) * self.hug(c, near)
        return c + side * (radius * grow * np.cos(a))[:, None] + up * (radius * grow * np.sin(a))[:, None]

    def swing(self, azimuths, joints=5, least=0.0, below=None, parent="Head"):
        """Chains of bones through the hanging hair, carried by the head or by what it lies on (parent)."""
        long = [q for q, _ in self.guides if np.linalg.norm(np.diff(q, axis=0), axis=1).sum() > least]
        self.chains = self.h.groups(long, azimuths, joints, below, parent=parent)
        return self.chains

    def clumps(self, children=(1, 4, 3), widths=(0.07, 0.034, 0.011), spread=0.034, wave=0.026, wave_length=0.21, turn=0.35, flat=(0.3, 0.42, 0.6), sides=(6, 5, 4), segments=(16, 18, 16), shades=(0.8, 1.0, 1.1), least=0.007, close=0.35, loose=0.012, taper=(0.55, 0.14), swell=0.3, pinch=1.0, near=1.0, crowd=1.0):
        """Draws the locks of all guides. Turn says how much the waves differ from one side of the head to the next, swell how far along a lock its wave has grown to its full width, pinch how close together the locks of a guide begin, near how much of the waves and of the room between locks is left beside the head, crowd how many more segments the locks have near their roots, where they bend over the skull."""
        h, r = self.h, self.r
        for path, more in self.guides:
            k = {**dict(children=children, widths=widths, spread=spread, wave=wave, wave_length=wave_length, size=1.0, least=least, close=close, swell=swell, pinch=pinch, near=near), **more}
            low = path[-max(len(path) // 3, 1):].mean(0) - h.center
            azimuth = math.degrees(math.atan2(low[0], low[2]))
            phase = math.radians(azimuth) * turn * 6 + r.normal() * 0.5
            c = even(clear(h, self.waved(path, k["wave"], k["wave_length"], phase, k["swell"], near=k["near"]), k["least"], self.obstacles))
            t, side, up = frames_of(c, h.center)
            s = np.linspace(0, 1, len(c))
            gather = lerp(1.0, k["close"], smoothstep(0.35, 1.0, s)) * lerp(k["pinch"], 1.0, smoothstep(0.0, 0.25, s))
            own = 1 + r.normal() * h.vary
            wide = self.hug(c, k["near"])
            for level, count in enumerate(k["children"]):
                for i in range(count):
                    x = 0.0 if level == 0 and count == 1 else (i + 0.5) / count * 2 - 1 + r.uniform(-0.25, 0.25)
                    y = (0.0, r.uniform(0.0, 0.45), r.uniform(0.1, 0.7))[level]
                    drift = r.normal(size=2) * loose * (0.5, 1, 2)[level]
                    q = c + side * ((x * k["spread"] * k["size"] * gather + drift[0] * s ** 1.5) * wide)[:, None] + up * ((y * k["spread"] * 0.5 * k["size"] * gather + abs(drift[1]) * s ** 1.5) * wide)[:, None]
                    wobble = r.uniform(0, 6.28)
                    q = q + side * (k["wave"] * 0.16 * level * np.sin(s * 9 + wobble) * smoothstep(0, 0.3, s) * wide)[:, None]
                    cut = r.uniform((0.92, 0.8, 0.7)[level], 1.0)
                    q = q[: max(int(len(q) * cut), 8)]
                    if level:
                        q = clear(h, q, k["least"], self.obstacles)
                    q = even(q, 6)
                    bright = shades[level] * own * lerp(0.94, 1.08, r.uniform())
                    h.lock(q, k["widths"][level] * k["size"] * r.uniform(0.85, 1.15), flat=flat[level], segments=segments[level], sides=sides[level], taper=(k.get("start", taper[0]), taper[1]), grow=0.1, shade=bright, crowd=crowd)

    def curls(self, count=2, width=0.02, radius=0.02, pitch=0.075, spread=0.03, flat=0.75, sides=5, least=0.012, vary=0.3, shades=(0.78, 1.12), taper=(0.6, 0.1), close=0.7, detail=9, tip=0.0, near=1.0, swell=0.06):
        """Draws every guide as a few corkscrew curls. Near is how much of their width they have beside the head, swell how far from the root they have grown to it."""
        h, r = self.h, self.r
        for path, more in self.guides:
            k = {**dict(count=count, size=1.0, radius=radius, pitch=pitch, width=width), **more}
            c = clear(h, path, least + k["radius"] * near, self.obstacles)
            c = even(c, 3)
            t, side, up = frames_of(c, h.center)
            s = np.linspace(0, 1, len(c))
            for i in range(k["count"]):
                a = 2 * math.pi * i / k["count"] + r.uniform(-0.6, 0.6)
                off = spread * k["size"] * lerp(1, close, s) * (0 if k["count"] == 1 else 1)
                q = c + side * (math.cos(a) * off)[:, None] + up * ((math.sin(a) * 0.5 + 0.5) * off)[:, None]
                q = q[: max(int(len(q) * r.uniform(0.8, 1.0)), 5)]
                q = self.curled(q, k["radius"] * r.uniform(1 - vary, 1 + vary), k["pitch"] * r.uniform(1 - vary * 0.5, 1 + vary * 0.5), r.uniform(0, 6.28), 1 if r.uniform() < 0.5 else -1, detail=detail, near=near, swell=swell)
                h.lock(q, k["width"] * k["size"] * r.uniform(0.8, 1.25), flat=flat, segments=len(q) - 1, sides=sides, taper=taper, tip=tip, grow=0.05, shade=r.uniform(*shades))

    def add(self):
        self.h.add(self.h.hang(self.chains) if self.chains else None)
        self.h.chains = self.chains
        return self.h


def parted(part=0.0, side=0.75, back=0.5, down=0.35, ahead=0.0):
    """A way to comb hair from a parting to both sides and back."""
    def comb(q, n):
        x = q[:, 0] - part
        d = np.stack([np.sign(x + 1e-9) * side * smoothstep(-0.01, 0.05, np.abs(x)), np.full(len(q), -down), np.full(len(q), ahead - back)], 1)
        return unit(d - n * (d * n).sum(1, keepdims=True))
    return comb
