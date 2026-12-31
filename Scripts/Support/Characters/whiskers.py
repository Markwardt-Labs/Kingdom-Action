"""A trimmed beard that looks carved, as the great manes do: masses of hair that lie on the jaw, with ridges from the edge of the beard to its ends, which part into pointed locks.

Supports build.py and is not run directly. Built on mane.Mane. Places are told on the base mesh, so that they lie the same way on every face: the angle around the head (0 in front, 13 at the corners of the mouth, 55 at the ears)
and the height from the eyes in shares of half their distance (the nose ends at -1.6, the lips meet at -2.2, the chin ends at -3.6).
"""
import numpy as np

import groom
from hair import Hair
from mane import Mane, even
from skin import source_joint
from surface import Body, Noise, catmull, lerp, smoothstep, unit

# Where a trimmed beard begins, going from the middle of the face to the ear, and where it ends below: (angle, height).
upper_edge = ((0, -1.70), (8, -1.74), (13, -1.94), (19, -2.20), (27, -2.22), (35, -2.02), (41, -1.70), (46, -1.18), (50, -0.40), (53, 0.40), (55, 0.90), (100, 0.90))
lower_edge = ((0, -4.05), (30, -3.90), (55, -3.45), (75, -2.95), (90, -2.45))


def shadow(color, amount=0.85, neck=0.25):
    """A layer for the skin: the dark of the beard below its locks, so that no skin shows between them, and a shade of what is shaved every day on the neck."""
    def paint(painter):
        eye = painter.eye
        high = (painter.y - eye[1]) / eye[0]
        across = painter.ax / eye[0]
        angle = np.degrees(np.arctan2(painter.ax, painter.z - 0.35))
        field = np.maximum(high - np.interp(angle, *zip(*upper_edge)), np.interp(angle, *zip(*lower_edge)) - high)
        field = np.maximum(field, (angle - np.interp(high, [-3.4, -2.7, -2.1, -1.6, -0.5, 1], [84, 74, 65, 60, 58, 57])) * 0.045)
        # The lips and what lies right below them stay free.
        mouth = 1 - np.sqrt((across / 0.88) ** 2 + ((high + 2.24) / 0.36) ** 2)
        field = np.maximum(field, np.where(angle < 40, mouth * 0.42, -9.0))
        rough = 0.05 * painter.noise(painter.c.p * (30, 12, 30), 1.0) + 0.04 * painter.noise(painter.c.p, 22)
        head = painter.head * smoothstep(-0.1, 0.2, painter.z)
        shaved = smoothstep(-2.3, -3.2, high) * smoothstep(-6.2, -4.6, high) * smoothstep(-0.2, 0.3, painter.z)
        painter.tint(shaved * neck * np.clip(0.8 + 0.4 * painter.noise(painter.c.p, 45), 0, 1), color)
        painter.tint(smoothstep(0.08, -0.14, field + rough) * head * amount, color)
        painter.rough = lerp(painter.rough, 0.85, smoothstep(0.10, -0.12, field) * head)
    return paint


class Whiskers(Mane):
    """The beard of one person while it is put together."""

    def __init__(self, p, colors, seed=1, vary=0.09):
        self.p = p
        self.h = Hair(p, colors[1], tip=colors[2], root=colors[0], seed=seed, vary=vary)
        self.r, self.noise = self.h.random, Noise(seed + 40)
        self.ground, self.eye = p.limb_body("", "head"), self.h.eye
        self.size = np.linalg.norm(self.eye - p.h.joint("joint-r-eye")) / 2
        self.hanging, self.count = [], 0
        # The base mesh, which knows for each of its places where it lies on this face.
        self.told, self.unit = Body(groom.based(p), p.quads, p.v), source_joint(p.source, "joint-l-eye")

    def spot(self, angle, high):
        """A place on the face and the way out of it. The angle is negative on the right."""
        a = np.radians(angle)
        middle = np.array([0, self.unit[1] + high * self.unit[0], 0.35])
        way = np.array([np.sin(a), 0, np.cos(a)])
        far = self.told.outer(middle, way, 4.0) or 1.0
        q = self.told.nearest((middle + way * far)[None])[2]
        spots, normals, _ = self.ground.nearest(q)
        return spots[0], normals[0]

    def front(self, x, high):
        """A place on the face as seen from in front, and the way out of it: how far it is from the middle and how high, both in shares of half the distance of the eyes."""
        spot = np.array([x * self.unit[0], self.unit[1] + high * self.unit[0], 0.35])
        q = self.told.nearest((spot + (0, 0, self.told.outer(spot, np.array([0, 0, 1.0]), 4.0) or 1.0))[None])[2]
        spots, normals, _ = self.ground.nearest(q)
        return spots[0], normals[0]

    def way(self, stops, hang=(0.0, 0.0, 0.0), steps=40):
        """A line over the face through places (angle, height, how far above the skin), which then hangs on into the open by a way of its own (outward, up and ahead, in meters)."""
        spots, normals = zip(*(self.spot(a, h) for a, h, _ in stops))
        spots, normals = np.array(spots), np.array(normals)
        lifts = np.array([up for _, _, up in stops])
        path = catmull(spots, steps)
        rise = np.interp(np.linspace(0, 1, steps), np.linspace(0, 1, len(stops)), lifts)
        on, out, _ = self.ground.nearest(path)
        path = on + even(out, 4) * rise[:, None]
        side = np.sign(stops[-1][0]) or 1.0
        if np.any(hang):
            last = path[-1]
            path = np.concatenate([path, [last + np.array([hang[0] * side, hang[1], hang[2]]) * t for t in (0.5, 1.0)]])
        return even(catmull(path, steps + 12), 3)

    def add(self, soft=0.35, gloss=0.4):
        """Hands the beard over. It goes with what the face does. Gloss is how much light it catches: as much as the hair of the head does, it would look wet."""
        for piece in self.h.pieces:
            piece.looks["moves"] = True
        self.dulled(gloss)
        self.h.add()
        groom.rounded(self.p, self.h.pieces, soft)
        return self.h


def trimmed(w, thick=0.0056, clump=0.0115, long=1.0, mustache=1.0):
    """A short full beard: from the ears down along the jaw to a square chin, a mustache that runs down beside the mouth into it, and a tuft below the lip. Thick is how high its locks stand and clump how broad they are, long a share of how far it hangs below the jaw and mustache one of how full that is."""
    # From the middle of the chin to the ear: where the hair begins, how it lies on the face, and how it hangs from the jaw.
    columns = (([(0, -2.58, -0.001), (0, -3.00, 0.002), (0, -3.46, 0.002)], (0.0, -0.007, 0.003)),
               ([(8, -2.60, -0.001), (9.0, -3.02, 0.002), (9.5, -3.46, 0.002)], (0.0005, -0.007, 0.002)),
               ([(16, -2.48, -0.001), (18, -2.92, 0.002), (19.5, -3.40, 0.002)], (0.0010, -0.006, 0.000)),
               ([(24, -2.26, -0.001), (27, -2.70, 0.002), (30, -3.24, 0.002)], (0.0005, -0.004, -0.002)),
               ([(33, -2.10, -0.001), (37, -2.48, 0.001), (41, -2.92, 0.001)], (0.0, -0.003, -0.002)),
               ([(41, -1.72, -0.001), (45, -2.08, 0.001), (49, -2.52, 0.000)], (0.0, -0.002, -0.002)),
               ([(47, -1.10, -0.001), (50, -1.54, 0.000), (55, -2.08, 0.000)], (0.0, -0.001, -0.002)),
               ([(50.5, -0.30, -0.001), (53, -0.92, 0.000), (59, -1.66, 0.000)], (0.0, -0.001, -0.001)),
               ([(53, 0.45, -0.001), (55, -0.38, 0.000), (61, -1.30, 0.000)], (0.0, -0.001, -0.001)),
               ([(58, 0.80, -0.002), (58, -0.05, -0.001), (62, -0.98, -0.001)], (0.0, -0.001, -0.001)))

    def side(s, up=0.0, begin=0.0, end=1.0):
        """The ways of one side, or a part of them from begin to end, raised a little."""
        out = []
        for stops, hang in columns:
            q = w.way([(s * a if a else s * 0.2, h, lift + up) for a, h, lift in stops], [x * long for x in hang])
            out.append(q[int(begin * (len(q) - 1)): int(end * (len(q) - 1)) + 1])
        return out

    detail = dict(strand=0.0044, carve=0.50, hook=0.002, dark=0.016, loose=0.25)
    for s in (1, -1):
        # Below lies what hangs from the jaw, over it two coats of shorter locks. At the edge of the beard all of them rise slowly out of the skin.
        w.sheet(side(s), clump, thick, rows=18, split=0.62, point=0.36, ragged=0.12, blunt=1.35, first=0.60, root=0.012, shade=0.80, **detail)
        w.sheet(side(s, 0.0012, 0.0, 0.84), clump * 0.95, thick, rows=16, split=0.45, point=0.46, ragged=0.24, blunt=1.35, first=0.55, root=0.012, shade=0.93, **detail)
        w.sheet(side(s, 0.0018, 0.0, 0.58), clump * 0.85, thick * 0.8, rows=12, split=0.30, point=0.62, ragged=0.34, blunt=1.2, first=0.50, root=0.010, shade=1.0, **detail)
        # The mustache covers the lip from the nose down to the red, and only right below the nose it is parted.
        lip = [[(0.0, -1.76, 0.000), (1.6, -1.96, 0.002), (6.5, -2.10, 0.003), (11.8, -2.27, 0.003), (14.6, -2.60, 0.003), (15.2, -2.94, 0.003)],
               [(0.6, -1.68, 0.000), (4.6, -1.86, 0.003), (10.6, -2.02, 0.004), (15.2, -2.32, 0.004), (17.4, -2.72, 0.003), (17.6, -3.02, 0.003)],
               [(4.0, -1.66, -0.001), (9.0, -1.79, 0.003), (14.0, -2.00, 0.003), (18.0, -2.36, 0.003), (20.0, -2.78, 0.003), (20.2, -3.06, 0.003)]]
        ways = [w.way([(s * a, h, up) for a, h, up in stops]) for stops in lip]
        for part, size, shade in ((1.0, 0.0085, 0.82), (0.72, 0.0072, 0.96)):
            for piece in w.sheet([q[: int(part * len(q))] for q in ways], size, 0.0060 * mustache, rows=18, split=0.38, point=0.46, ragged=0.18, blunt=1.4, first=0.80, root=0.004, shade=shade, **{**detail, "dark": 0.008}):
                piece.v += piece.normals() * 0.0016 * (1 - part)
                piece.anchor = piece.path
    # A tuft below the lip.
    for a, low, wide in ((3.0, -2.92, 0.0075), (-3.0, -2.96, 0.0075), (0, -3.04, 0.0095)):
        w.lock(w.way([(a, -2.56, -0.003), (a * 0.9, -2.70, 0.002), (a * 0.5, low, 0.004)]), wide, 0.0036, start=0.25, point=0.62, segments=12, strand=0.0040, carve=0.45, dark=0.003, shade=0.9)


def brows(w, line, gap=None, tall=(0.105, 0.125, 0.030), thick=0.0034, shade=0.72):
    """Heavy brows in one carved piece each, whose hairs run outward and end in points one after the other. Line tells their middle from the eye, in shares of half the distance of the eyes, from the nose outward, and tall half of their breadth at the nose, at the arch and at the end, told the same way. Gap is where on his left nothing grows, as shares of the way along it."""
    path = catmull(np.array([(x, y, 0.0) for x, y in line]), 48)
    along = np.linspace(0, 1, len(path))
    half = np.interp(along, (0, 0.45, 1), tall)
    for s in (1, -1):
        for begin, end in ((0.0, 1.0),) if s < 0 or not gap else ((0.0, gap[0]), (gap[1], 1.0)):
            here = path[int(begin * 47): int(end * 47) + 1]
            wide = half[int(begin * 47): int(end * 47) + 1]
            ways = []
            for row in (-1.0, 0.0, 1.0):
                spots = [w.front(s * (1 + x), y + row * up) for (x, y, _), up in zip(here[::3], wide[::3])]
                ways.append(np.array([spot + out * 0.0006 for spot, out in spots]))
            for up, share, tone in ((0.0, 1.0, 0.9), (0.0010, 0.80, 1.0)):
                w.sheet([q[: max(int(share * len(q)), 4)] for q in ways], 0.0052, thick, strand=0.0024, carve=0.50, rows=16, split=0.20, point=0.60, ragged=0.30, blunt=1.3, first=0.8, loose=0.2, hook=0.0008, dark=0.004, root=0.003, shade=shade * tone, flick=up)
