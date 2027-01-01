"""The long hair of the women, carved out of a few masses like the mane in mane.py: smooth over the crown, close to temple and cheek in front, and open in waves or ringlets from the jaw down.

Supports build.py and is not run directly. Directions on the head are told in degrees as in mane.py. Across one side of the head a place is told by its share: 0 is the edge beside the face, 1 the middle of the neck.
"""
import math

import numpy as np

import mane
import surface
from mane import direction, even
from surface import Piece, catmull, lerp, smoothstep, unit

# Where hair begins on a woman's head: a low round forehead.
hairline = ((0, 12, 25, 40, 54, 64, 72, 80, 92, 105, 130, 180), (41, 40, 37, 30, 20, 8, -2, -12, 2, -15, -37, -43))


class Waves(mane.Mane):
    """The hair of one woman while it is put together."""

    def __init__(self, p, colors, worn=(), seed=1, vary=0.06, cap=0.85, part=(0, 42), crown=(179, 60), line=hairline, full=2.5):
        super().__init__(p, colors, line, worn, seed, vary, cap)
        # Her arms, which are stretched out while she is made, are not what it lies on.
        bodies = (p.limb_body("", "torso"), p.limb_body("", "head"))
        whole = surface.join([Piece(x.v, x.f, np.zeros((len(x.v), 1))) for x in (self.cover, *bodies, *worn)])
        self.ground = self.falls.ground = self.h.body = surface.Body(whole.v, whole.f, whole.w)
        self.cover.looks["least_light"] = 0.7
        self.front, self.back = direction(*part), direction(*crown)
        self.span = math.acos(np.clip(self.front @ self.back, -1, 1))
        # How much farther from the body it hangs below the jaw than it lies above the head.
        self.full = full
        self.neck, self.shoulder = p.joint["Neck"][1], p.joint["LeftUpperArm"][1]

    # Ways.

    def parting(self, u):
        """A place on the parting, from the forehead (0) to the crown (1), in degrees."""
        d = (math.sin((1 - u) * self.span) * self.front + math.sin(u * self.span) * self.back) / math.sin(self.span)
        return math.degrees(math.atan2(d[0], d[2])), math.degrees(math.asin(np.clip(d[1], -1, 1)))

    def side(self, s, x, up, edge=0.0, woven=7.0, low=-20):
        """The way from the parting over one side (s is 1 at her left, -1 at her right) down to the jaw or the back of the head. Up is how high above the skull it lies at the back of the head, edge how far the front of it stays back from the brow (in degrees), woven how far beyond the parting it begins."""
        a, e = self.parting(min(x * 1.05, 1.0))
        to = lerp(61, 181, x ** 0.92)
        # Close to the top of the head the direction of the parting says nothing: from there the hair goes straight down its side, or some of it would take the way around the other one and leave a gap.
        turn = ((s * to - a + 180) % 360 - 180) * (1 - smoothstep(64, 80, e))
        a = s * to - turn
        on = lambda az: (az + 180) % 360 - 180
        # In front it bows over the corner of the forehead and lies on temple, cheekbone and jaw, whatever lies below it.
        front = [(s * (16 + edge), 39 + edge * 0.3, 0.004 + up * 0.35), (s * (31 + edge), 30 + edge * 0.4, 0.004 + up * 0.40), (s * (46 + edge * 0.8), 12 + edge * 0.5, 0.003 + up * 0.45), (s * (56 + edge * 0.5), -10, 0.002 + up * 0.55), (s * 62, -28, 0.002 + up * 0.70)]
        behind = [(on(a + turn * 0.30), lerp(e, 48, 0.25) + 3, 0.005 + up * 0.55), (on(a + turn * 0.62), lerp(e, 34, 0.6) + 3, 0.005 + up * 0.75), (on(a + turn * 0.92), 14, 0.005 + up * 0.95), (on(a + turn), -10, 0.005 + up), (on(a + turn), low, 0.005 + up)]
        share = smoothstep(0.0, 0.34, x)
        stops = [(*self.parting(min(x * 1.05, 1.0)), 0.004 + up * 0.35)]
        for (a0, e0, u0), (a1, e1, u1) in zip(front, behind):
            d = unit(lerp(direction(a0, e0), direction(a1, e1), share))
            stops.append((math.degrees(math.atan2(d[0], d[2])), math.degrees(math.asin(d[1])), lerp(u0, u1, share)))
        start = direction(*stops[0][:2])
        root = unit(start - unit(direction(*stops[1][:2]) - start) * math.radians(woven))
        stops.insert(0, (math.degrees(math.atan2(root[0], root[2])), math.degrees(math.asin(root[1])), -0.004))
        return self.over(stops, step=6.0, rounds=4)

    def behind(self, x, y, off=0.02, plumb=0.8):
        """A place behind her at a height. What hangs there falls from the shoulder blades and does not follow the hollow of the back: plumb says how much of that is so."""
        reach = lambda high: -(self.ground.outer((x, high, 0.0), (0, 0, -1.0), 0.5) or 0.08)
        here = reach(y)
        return np.array([x, y, lerp(here, min([here] + [reach(high) for high in np.arange(y, self.shoulder - 0.02, 0.05)]), plumb) - off])

    def ahead(self, x, y, off=0.02):
        """A place before her at a height."""
        return np.array([x, y, (self.ground.outer((x, y, 0.0), (0, 0, 1.0), 0.5) or 0.08) + off])

    def hang(self, path, places, lift=0.014):
        """Goes on from where a way over the head has ended through places (points) and stays clear of the body by lift (in meters) there. What lies on the head keeps its place: evened out it would sink into the crown and bridge the hollow of the nape."""
        fine = catmull(np.concatenate([path[:-1:2], path[-1:], np.array(places)]), 72)
        jaw = self.eye[1] - 2.6 * self.size
        for _ in range(6):
            free = smoothstep(jaw + 0.045, self.neck, fine[:, 1])[:, None]
            spots, normals, _ = self.ground.nearest(fine)
            away = ((fine - spots) * normals).sum(1)
            fine = lerp(fine, even(fine + normals * np.clip(lift - away, 0, 0.03)[:, None] * free, 3), smoothstep(0.0, 0.3, free))
        return fine

    def falling(self, path, x):
        """A way over the head (at a share x) that falls from where the head is broadest instead of following the skull inward, or it would be drawn in at the nape like the rim of a helmet. The edge beside the face stays on cheek and jaw."""
        away = path - self.h.center
        broad = np.hypot(away[:, 0], away[:, 2])
        kept = np.maximum.accumulate(broad + 0.04 * away[:, 1]) - 0.04 * away[:, 1]
        wider = lerp(1.0, kept / broad, smoothstep(0.08, 0.40, x))
        return self.h.center + away * np.stack([wider, np.ones(len(path)), wider], 1)

    def falls_behind(self, s, x, up, end, wide=(0.165, 0.210, 0.235), wind=0.0, beside=0.084, lift=0.010):
        """All of a way from the parting down behind the shoulder and over the back to a height. Wide is how far from the middle the foremost of it hangs (at the shoulder blades, halfway down and at its end), wind how far it is blown aside there, and beside how far from the neck it passes the shoulder (in meters)."""
        out = 1 - max((x - 0.1) / 0.9, 0) ** 1.25
        wind, high, free = wind * (1 - x), self.shoulder - 0.085, up * self.full
        aside = lerp(beside, 0.0, max(x - 0.1, 0) / 0.9)
        path, blade = self.falling(self.side(s, x, up), x), self.behind(s * (wide[0] * out + wind * 0.4), high, 0.014 + free * 0.9)
        y = self.shoulder + 0.060 - 0.02 * x
        straight = lerp(path[-1], blade, (path[-1][1] - y) / (path[-1][1] - high))
        points = [lerp(np.array([s * aside, y, 0.005]), straight, smoothstep(0.0, 0.45, x)), blade,
                  self.behind(s * (wide[1] * out + wind), lerp(high, end, 0.55), 0.018 + free * 1.1), self.behind(s * (wide[2] * out + wind * 1.5), end, 0.024 + free * 1.2)]
        return self.hang(path, points, lift + free * 0.6)

    def falls_before(self, s, x, up, end, near=(0.080, 0.098, 0.122), deep=0.24, spread=(0.026, 0.044, 0.054)):
        """All of a way from the parting beside the cheek over the collarbone down to a height before the shoulder. Here the share runs from the edge beside the face (0) to as far back as deep says (1). Near is how far from the middle the foremost of it lies (beside the neck, on the collarbone and at its end) and spread how much farther the hindmost (in meters)."""
        free = up * self.full
        neck, bone, last = (s * (n + w * x) for n, w in zip(near, spread))
        points = [np.array([neck, self.shoulder + 0.055, lerp(0.050, 0.010, x)]), self.ahead(bone, self.shoulder - 0.045, 0.020 + free * 0.5), self.ahead(last, end, 0.018 + free * 0.5)]
        return self.hang(self.side(s, x * deep, up), points, 0.012 + free * 0.5)

    # Locks.

    def crowned(self, way, wave, length, **looks):
        """A few broad locks from the end of the parting down the back (way takes a side and a share), over the seam at which the masses of both sides meet."""
        for s, x in ((1, 0.90), (-1, 0.90), (1, 1.0)):
            self.waved(way(s, x), 0.034, wave, length, start=0.3, phase=x * 9, thick=0.009, point=0.5, strand=0.009, segments=60, **looks)

    def curl(self, path, width, radius, pitch, thick=0.010, turns=1, start=0.18, fade=0.10, phase=None, rows=None, shade=1.0, columns=5, tail=0.35, flat=0.5):
        """A ringlet: a ribbon of hair that winds around its path. Radius is how far it winds out, pitch how long a turn is (in meters), turns its sense, start the share of its length at which it begins to wind and tail the share over which it runs out to a point."""
        r = self.r
        q = catmull(path, 200)
        along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        size = along[-1]
        rows = rows or int(np.clip(size / pitch * 15, 16, 96))
        s = np.linspace(0, 1, rows)
        c = np.stack([np.interp(s * size, along, q[:, k]) for k in range(3)], 1)
        t, across, up, _ = self.frames(c)
        wound = smoothstep(start, start + 0.25, s)
        # It winds a little tighter toward its end, and wider.
        angle = (r.uniform(0, 2 * math.pi) if phase is None else phase) + turns * 2 * math.pi * size / pitch * (s * 0.85 + 0.15 * s ** 2)
        round_it = across * np.cos(angle)[:, None] + up * np.sin(angle)[:, None]
        center = c + round_it * (radius * wound * lerp(0.8, 1.3, s))[:, None]
        way = unit(np.gradient(center, axis=0))
        # Its broad side leans outward from the middle of the winding, but never turns away from who looks at it.
        out = unit(up + round_it * (wound * 0.75)[:, None])
        out = unit(out - way * (out * way).sum(1, keepdims=True))
        beside = np.cross(way, out)
        taper = np.maximum(lerp(0.45, 1.0, smoothstep(0, fade, s)) * (1 - smoothstep(1 - tail, 1.0, s) ** 1.4) ** 0.8, 0.03)
        x = np.sin(np.linspace(-math.pi / 2, math.pi / 2, columns))
        place = np.concatenate([x, [0.0]])
        body = np.sqrt(np.maximum(1 - np.abs(place) ** 2.4, 0))
        rise = np.where(np.arange(columns + 1) < columns, body, -flat) * thick * np.minimum(taper * 1.3, 1.0)[:, None]
        v = center[:, None] + beside[:, None] * (place[None] * width / 2 * taper[:, None])[..., None] + out[:, None] * rise[..., None]
        piece = Piece(np.concatenate([v.reshape(-1, 3), center[:1], center[-1:] + way[-1:] * width * 0.1]), self.faces(rows, columns + 1), surface="Hair", material="plain")
        self.count += 1
        own, real = self.count * 3.7, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(center, axis=0), axis=1))])
        around = np.concatenate([x, [2.0, 3.0]]) * width * 0.75 + own
        a, b = np.meshgrid(np.arange(rows - 1), np.arange(columns + 1), indexing="ij")
        a, b = a.reshape(-1), b.reshape(-1)
        piece.uv = np.concatenate([np.stack([np.stack([around[b], real[a]], 1), np.stack([around[b + 1], real[a]], 1), np.stack([around[b + 1], real[a + 1]], 1), np.stack([around[b], real[a + 1]], 1)], 1), np.zeros((2 * (columns + 1), 4, 2)) + own])
        color = lerp(self.h.root, self.h.color, smoothstep(0, 0.12, real)[:, None])
        color = lerp(color, self.h.tip, (smoothstep(0.25, 1.0, s) * 0.7)[:, None]) * np.clip(1 + r.normal() * self.h.vary, 0.8, 1.25) * shade
        # What winds to the inner side lies in the shade of the rest.
        facing = lerp(1.0, lerp(0.55, 1.12, 0.5 + 0.5 * np.sin(angle)), wound)
        depth = np.where(np.arange(columns + 1) < columns, lerp(0.66, 1.06, body), 0.5)
        piece.looks["colors"] = self.lit(color[:, None] * depth[None, :, None] * facing[:, None, None], np.append(np.abs(x) < 0.99, False))
        piece.along = np.concatenate([np.repeat(way, columns + 1, 0), way[:1], way[-1:]])
        piece.path, piece.row = c, np.concatenate([np.repeat(np.arange(rows), columns + 1), [0, rows - 1]])
        k = rows // 2 * (columns + 1) + columns // 2
        if piece.normals()[k] @ out[rows // 2] < 0:
            piece.flip()
        self.h.pieces.append(piece)
        return piece

    def waved(self, path, width, wave, length, start=0.25, phase=None, **looks):
        """One loose lock that waves from a share of its length on."""
        q = catmull(path, 90)
        along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        _, across, up, _ = self.frames(q)
        angle = (self.r.uniform(0, 2 * math.pi) if phase is None else phase) + 2 * math.pi * along / length
        grown = smoothstep(start, start + 0.3, along / along[-1]) * wave
        return self.lock(q + across * (np.sin(angle) * grown)[:, None] + up * (np.cos(angle) * grown * 0.45)[:, None], width, **looks)
