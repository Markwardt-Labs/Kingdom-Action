"""Sculpts muscles onto a body, on a skin finer than the one everybody is made from. Each muscle is a mass that lies between places told on the body, and where two of them meet a furrow remains.

Supports build.py and is not run directly. Runs inside Blender. Everything is told for the left side of the body and appears on both. The body is sculpted with its arms hanging, as it is seen most of the time: arms that
come down from where they are in the shape of the body would press the chest together.
A place is ("front", x, y), ("back", x, y) or ("flank", z, y) in meters on the trunk, or on a limb (bone, angle, share of the way down) with 0 in front, 90 on the outer side, 180 behind and -90 inside,
or simply the point (x, y, z) that it is nearest to. On the head it is ("face", x, y) or, seen from the side, ("side", z, y), both told on the face everybody is made from, from the middle between the eyes and with half of
their distance as the unit: the nose ends at -1.6, the lips meet at -2.2 and the chin ends at -3.6.
"""
import numpy as np

import rig
import surface
from act import part
from skin import source_joint
from surface import Piece, catmull, lerp, smoothstep, unit

arms = ("UpperArm", "LowerArm", "Hand", "Thumb", "Index", "Middle", "Ring", "Little")
legs = ("UpperLeg", "LowerLeg", "Foot", "Toes")


def soft_max(a, b, k):
    """The greater of two values, rounded off where they are nearly alike."""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.maximum(a, b) + h * h * k / 4


def between(a, b):
    """The shortest turn that takes one direction to another."""
    a, b = unit(a), unit(b)
    axis, c = np.cross(a, b), a @ b
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


class Flesh:
    """The skin of one body while it is sculpted."""

    def __init__(self, p, levels=2, aside=20.0, ahead=2.0, bend=16.0, inward=26.0, loose=90):
        self.p = p
        # Joints around which the skin bends with a bone that turns half as far (rig.Skeleton.halve): the bone that turns, and the one that carries it.
        self.halves = [(rig.index[n.removeprefix("Half_")], rig.parents[rig.index[n.removeprefix("Half_")]]) for n in p.sk.names if n.startswith("Half_")]
        quads = p.lookup[p.source.faces[p.body_faces]]
        v, count = p.h.v[p.body_vertices], p.w.shape[1]
        carried = np.concatenate([p.w[p.body_vertices], p.source.vertices[p.body_vertices]], 1)
        # Refining rounds a face off, so it begins with one that is so much sharper.
        shape = v
        for _ in range(4):
            x, f = v, quads
            for _ in range(levels):
                x, f, _ = surface.refine(x, f)
            v = v + shape - x[: len(v)]
        # Refining keeps the numbers of the vertices there were, so every coarser skin is the beginning of the finer one.
        self.meshes = [(len(v), quads)]
        for _ in range(levels):
            v, quads, carried = surface.refine(v, quads, carried)
            self.meshes.append((len(v), quads))
        self.v, self.quads, self.w, self.base = v, quads, carried[:, :count], carried[:, count:]
        self.links = self.wide = self.net(quads, v)
        self.side = np.where(self.base[:, 0] < 0, -1.0, 1.0)
        self.eye = source_joint(p.source, "joint-l-eye")
        # Chest and back give way softly around the shoulders, and the elbows fold without a rim.
        for joint, near, far, rounds in (("LeftUpperArm", 0.12, 0.24, loose), ("LeftLowerArm", 0.07, 0.13, loose // 3)):
            self.w = self.even(self.w, rounds, where=smoothstep(far, near, np.linalg.norm(self.v * self.mirror - p.sk.shaped[rig.index[joint]], axis=1)))
        p.w[p.body_vertices] = self.w[: self.meshes[0][0]]
        self.hang(aside, ahead, bend, inward)
        self.v = (self.turned @ self.v[..., None])[..., 0] + self.moved
        self.high = np.zeros(len(v))
        self.measure()

    def net(self, quads, v):
        """Which vertices are joined by an edge, how much each of the two counts for the other, and the sum of that for every vertex. The nearer one counts more, or lines would appear where the mesh becomes finer."""
        e = np.unique(np.sort(np.concatenate([quads[:, [0, 1]], quads[:, [1, 2]], quads[:, [2, 3]], quads[:, [3, 0]]]), 1), axis=0)
        far = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1)
        mean = (np.bincount(e[:, 0], far, len(v)) + np.bincount(e[:, 1], far, len(v))) / np.bincount(e.reshape(-1), minlength=len(v))
        # Two that nearly touch would else hold on to each other and stay behind the others as a pit.
        near = 0.001 / np.maximum(far, 0.6 * np.maximum(mean[e[:, 0]], mean[e[:, 1]]))
        return e, near, np.bincount(e[:, 0], near, len(v)) + np.bincount(e[:, 1], near, len(v))

    def finer(self, settled=True):
        """Refines the skin once more, so that what is sculpted from now on can have narrower edges and folds than the great masses need. Settled lets the skin of the trunk come to lie evenly before that, which one whose body was not sculpted does not need."""
        if settled:
            self.settle()
        count = self.w.shape[1]
        self.v, self.quads, carried = surface.refine(self.v, self.quads, np.concatenate([self.w, self.base], 1))
        self.meshes.append((len(self.v), self.quads))
        self.w, self.base = carried[:, :count], carried[:, count:]
        self.links = self.net(self.quads, self.v)
        self.side = np.where(self.base[:, 0] < 0, -1.0, 1.0)
        self.high = np.zeros(len(self.v))
        self.carry()
        self.measure()

    def settle(self, slid=120, held=120):
        """Lets the vertices of the trunk slide over the skin until they lie evenly, and evens out how the bones hold them. Where they crowd together that would change at once, and a line would be seen in every pose."""
        trunk = smoothstep(0.35, 0.9, self.share("Spine", "Chest", "UpperChest", "Shoulder"))
        e = self.links[0]
        alike = e, np.ones(len(e)), np.bincount(e.reshape(-1), minlength=len(self.v)).astype(float)
        for _ in range(slid // 6):
            step = self.even(self.v, 6, where=trunk, links=alike) - self.v
            n = Piece(self.v, self.quads).normals()
            self.v += step - n * (step * n).sum(1, keepdims=True)
        self.links = self.wide = self.net(self.quads, self.v)
        self.w = self.even(self.w, held, where=trunk)
        self.carry()
        self.measure()

    def hang(self, aside, ahead, bend, inward):
        """Works out how the bones stand when the arms hang: how far to the side and to the front, how much bent, and how far the elbows are turned outward, in degrees."""
        shaped, count = self.p.sk.shaped, len(rig.names)
        turns = [np.eye(3) for _ in range(count)]
        self.joint, spots = {}, np.zeros((count, 3))
        for i, n in enumerate(rig.names):
            above = rig.parents[i]
            spots[i] = shaped[i] if above < 0 else spots[above] + turns[above] @ (shaped[i] - shaped[above])
            turns[i] = turns[above] if above >= 0 else turns[i]
            side = 1 if n.startswith("Left") else -1
            for bone, out, front, twist in (("UpperArm", aside, ahead, inward), ("LowerArm", aside * 0.6, ahead + bend, 0.0)):
                if n.endswith(bone):
                    a, b, c = np.radians((out, front, twist * side))
                    way = np.array([side * np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b)])
                    k = np.array([[0, -way[2], way[1]], [way[2], 0, -way[0]], [-way[1], way[0], 0]])
                    turns[i] = (np.eye(3) + k * np.sin(c) + k @ k * (1 - np.cos(c))) @ between(turns[i] @ (shaped[rig.index[rig.aims[n]]] - shaped[i]), way) @ turns[i]
            self.joint[n] = spots[i]
        self.turns, self.shifts = self.with_halves(np.array(turns), spots)
        self.carry()

    def with_halves(self, turns, spots):
        """What moves the skin with each bone that stands so: a turn and a shift, first of those that everybody has, then of those that turn half as far."""
        shaped = self.p.sk.shaped[: len(rig.names)]
        shifts = [spot - turn @ at for turn, spot, at in zip(turns, spots, shaped)]
        between = [turns[above] @ part(turns[above].T @ turns[limb], 0.5) for limb, above in self.halves]
        return np.concatenate([turns, *([between] if between else [])]), np.array(shifts + [spots[limb] - turn @ shaped[limb] for turn, (limb, _) in zip(between, self.halves)])

    def halved(self, w):
        """Weights with what both sides of a joint hold together handed to the bone that turns half as far. Skin that is held by two bones shrinks towards a joint that turns far."""
        w, half = w / w.sum(1, keepdims=True), []
        for limb, _ in self.halves:
            beyond = [i for i in range(len(rig.names)) if self.hangs_from(i, limb)]
            near = 1 - w[:, beyond].sum(1)
            both = 2 * np.minimum(w[:, limb], near)
            kept = w[:, beyond]
            w *= (1 - both / 2 / np.maximum(near, 1e-9))[:, None]
            w[:, beyond] = kept
            w[:, limb] -= both / 2
            half.append(both)
        return np.concatenate([w, np.stack(half, 1)], 1) if half else w

    def hangs_from(self, i, limb):
        while i > limb:
            i = rig.parents[i]
        return i == limb

    def carry(self):
        """Works out how every place of the skin moves with those bones."""
        w = self.halved(self.w[:, : len(rig.names)])
        self.turned = np.einsum("vb,bij->vij", w, self.turns)
        self.moved = w @ self.shifts

    # The skin.

    def share(self, *bones):
        """How much bones hold of each place of the skin. Left and Right may be left out for both."""
        return sum(self.w[:, i] for i, n in enumerate(rig.names) if n in bones or n.removeprefix("Left").removeprefix("Right") in bones)

    def measure(self, soften=18):
        """Works out the directions muscles rise in, which small forms do not disturb."""
        self.n = Piece(self.v, self.quads).normals()
        # What is as smooth as this needs no fine skin.
        soft = unit(self.even(self.n[: len(self.wide[2])], soften, links=self.wide))
        self.soft = soft if len(soft) == len(self.v) else unit(np.concatenate([soft, soft[self.wide[0]].mean(1), soft[self.meshes[-2][1]].mean(1)]))
        self.m, self.k = self.v * self.mirror, self.soft * self.mirror
        self.around = {}

    @property
    def mirror(self):
        return np.stack([self.side, np.ones(len(self.side)), np.ones(len(self.side))], 1)

    def even(self, values, rounds, amount=0.6, where=None, links=None):
        """Values spread over the skin."""
        e, counts, total = links or self.links
        (a, b), x = e.T, np.asarray(values, float).copy()
        if where is not None:
            # Only a part of the skin: what is not moved is looked at no more often than needed. Not all neighbors of what lies just outside are, so that has to stay where it is.
            where = np.where(where > 1e-4, where, 0.0)
            on = np.nonzero(where)[0]
            here = np.isin(a, on) | np.isin(b, on)
            near, inverse = np.unique(np.concatenate([a[here], b[here], on]), return_inverse=True)
            a, b = inverse[: here.sum()], inverse[here.sum(): 2 * here.sum()]
            counts, total, amount, all_of_it, x = counts[here], total[near], amount * where[near], x, x[near]
        flat = x.ndim == 1
        x = x[:, None] if flat else x
        used = np.nonzero(np.ptp(x, axis=0) > 1e-9)[0]
        amount = amount if np.ndim(amount) == 0 else amount[:, None]
        part = x[:, used]
        for _ in range(rounds):
            around = np.stack([np.bincount(a, part[b, c] * counts, len(x)) + np.bincount(b, part[a, c] * counts, len(x)) for c in range(part.shape[1])], 1) if len(used) else part
            part = part + (around / total[:, None] - part) * amount
        x[:, used] = part
        x = x[:, 0] if flat else x
        if where is None:
            return x
        all_of_it[near] = x
        return all_of_it

    def polar(self, bone):
        """The angle around a limb, the share of the way down it and the distance from its middle, of every place."""
        if bone not in self.around:
            # The front of a limb is where it is as the body was shaped, and it turns with the limb.
            name = f"Left{bone}"
            i, j = rig.index[name], rig.index[rig.aims[name]]
            axis = self.p.sk.shaped[j] - self.p.sk.shaped[i]
            long = np.linalg.norm(axis)
            front = unit(np.array([0, 0, 1.0]) - axis * axis[2] / long ** 2)
            outer = np.cross(axis / long, front)
            outer = outer * np.sign(outer[0])
            a, turn = self.joint[name], self.turns[rig.index[name]]
            axis, front, outer = turn @ axis, turn @ front, turn @ outer
            t = (self.m - a) @ axis / long ** 2
            d = self.m - a - t[:, None] * axis
            self.around[bone] = np.degrees(np.arctan2(d @ outer, d @ front)), t, np.linalg.norm(d, axis=1), long, a, axis / long, front, outer
        return self.around[bone]

    def place(self, spot):
        """The number of the vertex nearest to a place."""
        kind, a, b = spot
        if not isinstance(kind, str):
            return int(np.argmin(((self.m - np.asarray(spot, float)) ** 2).sum(1)))
        if kind in ("face", "side"):
            x, y, z = ((self.base - self.eye * (0, 1, 1)) / self.eye[0]).T
            aside = np.abs(np.abs(x) - a) + 9.0 * (self.k[:, 2] < 0.15) if kind == "face" else np.abs(z - a) + 9.0 * (np.abs(x) < 1.0)
            return int(np.argmin(np.hypot(aside, y - b) + 9.0 * (self.share("Head", "Neck") < 0.5) + 9.0 * (self.v[:, 0] * self.side < -1e-6)))
        if kind in ("front", "back", "flank"):
            aside = (self.share(*arms) > (0.5 if kind != "flank" else 0.3)) | (self.share("Head") > 0.4)
            toward = {"front": self.k[:, 2] < 0.08, "back": self.k[:, 2] > -0.08, "flank": self.k[:, 0] < 0.25}[kind]
            x = self.m[:, 2 if kind == "flank" else 0]
            return int(np.argmin(np.hypot(x - a, self.m[:, 1] - b) + 9.0 * (aside | toward)))
        angle, t, r, long = self.polar(kind)[:4]
        near = {"UpperArm": ("Shoulder", "UpperArm", "LowerArm"), "LowerArm": ("UpperArm", "LowerArm", "Hand"), "UpperLeg": ("Hips", "UpperLeg", "LowerLeg"), "LowerLeg": ("UpperLeg", "LowerLeg", "Foot")}[kind]
        turn = np.radians((angle - a + 180) % 360 - 180) * np.maximum(r, 0.03)
        return int(np.argmin(np.hypot(turn, (t - b) * long) + 9.0 * (self.share(*near) < 0.6)))

    def line(self, spots, steps=36):
        """A smooth line over the skin through places, and the way the skin looks along it."""
        index = [self.place(s) for s in spots]
        q, n = catmull(self.m[index], steps), unit(catmull(self.k[index], steps))
        for i in range(steps):
            near = int(np.argmin(((self.m - q[i]) ** 2).sum(1)))
            n[i] = self.k[near]
            q[i] -= n[i] * ((q[i] - self.m[near]) @ n[i])
        return q, n

    # Masses.

    def swell(self, bone, stops, lumps=(), inner=1.0, flat=0.0):
        """Thickens a limb all around: stops are (share of the way down, factor). Lumps are (share, angle, length as a share, width in degrees, height in meters). Inner is how much of it there is where two legs meet."""
        angle, t, r, long, a, axis, front, outer = self.polar(bone)
        near = self.share(bone)
        out = self.m - a - np.outer((self.m - a) @ axis, axis)
        grow = np.interp(t, *np.transpose(stops)) - 1
        if inner < 1:
            grow = grow * lerp(inner, 1.0, smoothstep(-0.75, 0.1, np.sin(np.radians(angle))))
        move = out * grow[:, None]
        for at, turn, along, wide, high in lumps:
            away = (angle - turn + 180) % 360 - 180
            move += unit(out) * (high * np.exp(-((t - at) / along) ** 2 - (away / wide) ** 2))[:, None]
        self.v += move * near[:, None] * self.mirror
        self.measure()

    def calm(self, where, rounds=40):
        """Smooths away the small forms the skin has, without letting it shrink."""
        x = self.v
        for _ in range(4):
            x = self.even(x, rounds // 4, 0.55, where)
            x = self.even(x, rounds // 4, -0.50, where)
        self.v = x
        self.measure()

    def plain(self, where, rounds):
        """Takes away every form the skin has that is smaller than what so many rounds reach. Its places only sink or rise, so that nothing painted on them shifts."""
        self.v += self.soft * ((self.even(self.v, rounds, where=where) - self.v) * self.soft).sum(1, keepdims=True)
        self.measure()

    def bridge(self, a, b, inner, outer, rounds):
        """Fills the fold that runs from one point to another, so that what lies on both sides of it becomes one surface: all of it nearer than inner, fading to where it is as far off as outer."""
        a, b = np.array(a, float), np.array(b, float)
        t = np.clip((self.m - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        self.v = self.even(self.v, rounds, where=smoothstep(outer, inner, np.linalg.norm(self.m - a - t[:, None] * (b - a), axis=1)))
        self.measure()

    def mend(self, center, inner, outer):
        """Puts the even curve of what lies around a place where the body has something of its own: all of it nearer than inner, fading to where it is as far off as outer. Smoothing would leave a place standing out whose mesh is finer."""
        near = np.linalg.norm(self.m - center, axis=1) < outer * 1.6
        up = unit(self.k[near].mean(0))
        right = unit(np.cross((0.0, 1.0, 0.0), up))
        d = self.m - center
        a, b, h = d @ right, d @ np.cross(up, right), d @ up
        far = np.hypot(a, b)
        own = (self.k @ up > 0.2) & (np.abs(h) < outer) & (far < outer)
        terms = np.stack([a ** i * b ** j / outer ** (i + j) for i in range(4) for j in range(4 - i)], 1)
        ring = own & (far > inner)
        curve = terms @ np.linalg.lstsq(terms[ring], h[ring], rcond=None)[0]
        self.v += np.outer((curve - h) * own * smoothstep(outer, inner, far), up) * self.mirror
        self.measure()

    def barrel(self, rows, where):
        """Gives the trunk plain round sections: rows are (height, half of the breadth, depth in front, depth behind, how square), depths told from the middle of the body."""
        heights, *values = np.transpose(rows)
        y = self.m[:, 1]
        half, front, back, square = (self.along(y, heights, v) for v in values)
        middle = (front - back) / 2
        x, z = self.m[:, 0], self.m[:, 2] - middle
        deep = np.where(z > 0, front - middle, back + middle)
        scale = np.maximum(np.abs(x / half) ** square + np.abs(z / deep) ** square, 1e-6) ** (-1 / square)
        much = where * smoothstep(0.35, 0.9, scale)
        self.v[:, 0] *= lerp(1, scale, much)
        self.v[:, 2] = lerp(self.v[:, 2], middle + z * scale, much)
        self.measure()

    def along(self, y, heights, values):
        """Values told for some heights at every other, evened, or the rows would be seen as rings."""
        fine = np.arange(heights.min() - 0.1, heights.max() + 0.1, 0.002)
        bell = np.exp(-(np.arange(-20, 21) / 8.0) ** 2)
        return np.interp(y, fine, np.convolve(np.pad(np.interp(fine, heights, values), 20, mode="edge"), bell / bell.sum(), "valid"))

    def outline(self, rows, near=("Hips", "Spine", "Chest", "UpperChest", "Shoulder"), front=None, back=None):
        """Makes the trunk as wide as told: rows are (height, half of the width). Front and back are (height, depth) of its middle, told the same way."""
        trunk = smoothstep(0.35, 0.9, self.share(*near))
        y = self.m[:, 1]
        own = trunk > 0.5

        def scale(values, rows, pick):
            heights, wanted = np.transpose(rows)
            now = []
            for h in heights:
                on = own & (np.abs(y - h) < 0.007) & pick
                now.append(np.max(values[on]) if on.any() else np.nan)
            return self.along(y, heights, wanted / np.where(np.isnan(now), wanted, now))

        self.v[:, 0] *= lerp(1, scale(self.m[:, 0], rows, np.ones(len(y), bool)), trunk)
        for sign, rows in ((1, front), (-1, back)):
            if rows:
                z = self.v[:, 2] * sign
                k = scale(z, rows, np.abs(self.m[:, 0]) < 0.05)
                self.v[:, 2] = np.where(z > 0, z * lerp(1, k, trunk), z) * sign
        self.measure()

    def lump(self, spot, radii, high, where=None, toward=None, turn=0.0):
        """A soft round mass on the trunk or a limb. Radii are its breadth, height and depth, turn leans it from its height toward its breadth."""
        center = self.m[self.place(spot)] if isinstance(spot[0], str) else np.asarray(spot, float)
        d = self.m - center
        c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
        x, y = d[:, 0] * c + d[:, 1] * s, d[:, 1] * c - d[:, 0] * s
        much = np.exp(-(x / radii[0]) ** 2 - (y / radii[1]) ** 2 - (d[:, 2] / radii[2]) ** 2) * high
        if where is not None:
            much = much * where
        way = self.soft if toward is None else np.asarray(toward, float) * self.mirror
        self.v += way * much[:, None]
        self.measure()

    # Muscles.

    def belly(self, spots, wide, high, power=0.85, where=None, sides=(1.0, 1.0), k=0.003, steps=36):
        """A muscle that runs through places: how wide it is to each side and how high it stands, both along its way. Sides makes it narrower or wider to the left and to the right of its way."""
        q, n = self.line(spots, steps)
        s = np.linspace(0, 1, steps)
        half = np.interp(s, np.linspace(0, 1, len(wide)), wide)
        rise = np.interp(s, np.linspace(0, 1, len(high)), high) if np.ndim(high) else np.full(steps, high)
        d, along, aside = self.nearest(q, n, half.max() * max(sides))
        reach = np.interp(along, s, half) * np.where(aside > 0, sides[0], sides[1])
        much = np.interp(along, s, rise) * np.clip(1 - (d / np.maximum(reach, 1e-4)) ** 2, 0, 1) ** power
        self.join(much, where, k)
        return self

    def nearest(self, q, n, reach):
        """How far every place lies from a line over the skin, how far along it, and on which side. Heights over the skin do not count, and what looks another way does not belong to it."""
        d, along, aside = np.full(len(self.m), 9.0), np.zeros(len(self.m)), np.zeros(len(self.m))
        ok = np.nonzero(((self.m > q.min(0) - reach - 0.03) & (self.m < q.max(0) + reach + 0.03)).all(1))[0]
        m, k = self.m[ok], self.k[ok]
        best = np.full(len(ok), 9.0)
        for i in range(len(q) - 1):
            e = q[i + 1] - q[i]
            t = np.clip((m - q[i]) @ e / max(e @ e, 1e-12), 0, 1)
            up = unit(lerp(n[i], n[i + 1], 0.5))
            off = m - q[i] - t[:, None] * e
            deep = off @ up
            flat = off - deep[:, None] * up
            far = np.sqrt((flat ** 2).sum(1) + (np.maximum(np.abs(deep) - 0.03, 0) * 1.5) ** 2) + 9.0 * (k @ up < 0.05)
            near = far < best
            best = np.where(near, far, best)
            along[ok] = np.where(near, (i + t) / (len(q) - 1), along[ok])
            aside[ok] = np.where(near, np.cross(up, e) @ flat.T, aside[ok])
        d[ok] = best
        return d, along, aside

    def plate(self, spots, rolls, high, where=None, k=0.003, power=0.5, facing=0.1, about=None, even=0):
        """A broad flat muscle inside of an outline told by places, counterclockwise as one looks at it. Rolls say for the edge that begins at each place how far inside the muscle has its whole height; below zero the edge fades out without being seen.
        About is the depth of the upright axis around which the outline is unrolled, for a muscle that runs around the trunk. Even makes one round surface of it, without the lines at which its edges would begin."""
        index = [self.place(s) for s in spots]
        q, n = self.m[index], self.k[index]
        up = unit(n.mean(0))
        side = unit(np.cross((0.0, 1.0, 0.0), up))
        if about is None:
            flat = lambda v: (v @ side, v @ np.cross(up, side))
        else:
            flat = lambda v: (np.arctan2(v[..., 0], v[..., 2] - about), v[..., 1])
        near = ((self.m > q.min(0) - 0.06) & (self.m < q.max(0) + 0.06)).all(1)
        on = np.nonzero(near & (self.k @ up > facing) if about is None else near)[0]
        m = self.m[on]
        (x, y), (cx, cy) = flat(m), flat(q)
        inside, part = np.zeros(len(on), bool), np.ones(len(on))
        for i in range(len(q)):
            j = (i + 1) % len(q)
            crossed = (cy[i] > y) != (cy[j] > y)
            inside ^= crossed & (x < cx[i] + (y - cy[i]) * (cx[j] - cx[i]) / (cy[j] - cy[i] if cy[i] != cy[j] else 1))
            normal, e = unit(n[i] + n[j]), q[j] - q[i]
            off = m - q[i] - np.outer(np.clip((m - q[i]) @ e / (e @ e), 0, 1), e)
            r = np.clip(np.linalg.norm(off - np.outer(off @ normal, normal), axis=1) / abs(rolls[i]), 0, 1)
            part *= (1 - (1 - r) ** 2) ** power if rolls[i] > 0 else r * r * (3 - 2 * r)
        much = np.zeros(len(self.m))
        much[on] = part * inside
        much = self.even(much, even) if even else much
        self.join(much * (high(self) if callable(high) else high), where, k)
        return self

    def pad(self, spot, radii, high, turn=0.0, power=0.8, square=2.3, where=None, k=0.004, sag=0.0):
        """A cushion around a place: how far it reaches to its sides and up and down, and how far it is turned counterclockwise as one looks at it. Sag moves what is highest of it downward, as a share, so that it is steep below and runs out softly above."""
        i = self.place(spot)
        center, up = self.m[i], unit(self.k[i])
        side = unit(np.cross((0.0, 1.0, 0.0), up))
        d = self.m - center
        x, y, deep = d @ side, d @ np.cross(up, side), d @ up
        c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
        tall = (y * c - x * s) / radii[1]
        tall = np.where(np.abs(tall) < 1, tall + sag * (1 - tall ** 2), tall)
        far = np.abs((x * c + y * s) / radii[0]) ** square + np.abs(tall) ** square
        self.join(high * np.clip(1 - far, 0, 1) ** power * (self.k @ up > 0) * (np.abs(deep) < max(radii)), where, k)
        return self

    def join(self, much, where=None, k=0.003):
        """Lets another muscle rise among those there are."""
        much = much if where is None else much * where
        # What does not reach a place leaves it as it is, also where the edges are rounded.
        self.high = np.where(much > 1e-6, soft_max(self.high, much, np.minimum(k, np.maximum(much, 1e-5))), self.high)

    def soften(self, rounds):
        """Rounds off the muscles told so far, before others with crisper edges are laid over them."""
        self.high = self.even(self.high, rounds)
        return self

    def furrow(self, spots, wide, deep, where=None, steps=36, power=1.5):
        """A groove along a line."""
        q, n = self.line(spots, steps)
        s = np.linspace(0, 1, steps)
        half = np.interp(s, np.linspace(0, 1, len(wide)), wide)
        d, along, _ = self.nearest(q, n, half.max())
        much = np.interp(along, s, np.interp(s, np.linspace(0, 1, len(deep)), deep) if np.ndim(deep) else np.full(steps, deep)) * np.clip(1 - (d / np.interp(along, s, half)) ** 2, 0, 1) ** power
        self.high -= much if where is None else much * where
        return self

    def lay(self, even=2):
        """Moves the skin by the muscles told so far and begins anew on top of them."""
        self.v += self.soft * self.even(self.high, even)[:, None]
        self.high = np.zeros(len(self.v))
        self.measure()
        return self

    def level(self, k):
        """The skin of the finished body refined k times: vertices, faces, weights, and for every face the one of the base mesh it lies on."""
        count, quads = self.meshes[k]
        return self.rest[:count].copy(), quads, self.w[:count].copy(), np.arange(len(quads)) % len(self.meshes[0][1])

    def filled(self, values, where):
        """Values of the skin that the game draws with those of a part of it replaced by what surrounds that part."""
        count, quads = self.meshes[1]
        return self.even(values, 600, where=np.minimum(where * 20, 1), links=self.net(quads, self.v[:count]))

    def curves(self, *reach):
        """How far every place stands out of its surroundings, in meters: for each reach, of what so many rounds of evening take away."""
        n, x, out, done = Piece(self.rest, self.quads).normals(), self.rest, [], 0
        for rounds in reach:
            x, done = self.even(x, rounds - done), rounds
            out.append(((self.rest - x) * n).sum(1))
        return out

    def done(self):
        """Gives the body the skin that was sculpted, in the pose it was shaped in."""
        p = self.p
        p.flesh = self
        self.rest = np.linalg.solve(self.turned, (self.v - self.moved)[..., None])[..., 0]
        p.h.v[p.body_vertices] = self.rest[: self.meshes[0][0]]
        # Which bones hold the skin the game draws, before anything is handed to those that turn half as far.
        self.held = self.w[: self.meshes[1][0]].copy()
        self.w = p.pad(self.halved(self.w[:, : len(rig.names)]))
        p.w = p.pad(p.w)
        p.w[p.body_vertices] = self.w[: self.meshes[0][0]]
        p.prepare()
        return p

    def relaxed(self, turns, spots, a, b, inner, outer, rounds):
        """What the skin that the game draws lacks in another pose to run evenly past the fold around the line from a to b: how far each place has to go, and how its normal changes, both told on the body as shaped, so that any share of it can be added, and how much of it is evened out. That is all of it nearer than inner, fading to where it is as far off as outer.
        Where the head holds the skin it stays, since it belongs to another mesh there."""
        count, quads = self.meshes[1]
        rest, w = self.rest[:count], self.w[:count, : len(rig.names) + len(self.halves)]
        turns, shifts = self.with_halves(turns, spots)
        turned = np.einsum("vb,bij->vij", w, turns)
        v = (turned @ rest[..., None])[..., 0] + w @ shifts
        a, b, m = np.array(a, float), np.array(b, float), self.m[:count]
        t = np.clip((m - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        where = smoothstep(outer, inner, np.linalg.norm(m - a - t[:, None] * (b - a), axis=1)) * smoothstep(0.02, 0.0, w[:, rig.index["Head"]])
        even, back = self.even(v, rounds, where=where, links=self.net(quads, self.v[:count])), np.linalg.inv(turned)
        normal = lambda x: unit((back @ Piece(x, quads).normals()[..., None])[..., 0])
        return (back @ (even - v)[..., None])[..., 0], normal(even) - normal(v), where
