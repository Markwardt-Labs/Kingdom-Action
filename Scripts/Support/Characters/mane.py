"""A heavy mane that looks carved out of a few pieces: masses of hair that lie on the head and fall over neck, shoulders and back, with ridges that run through from the parting to the tips. Above each of them is one surface, further down it parts into broad pointed locks.

Supports build.py and is not run directly. Built on hair.Hair and falls.Falls. Directions on the head are told in degrees: the azimuth is 0 in front, 90 at the left ear, negative on the right and 180 behind, the elevation 90 at the top.
"""
import math

import numpy as np

import falls
import groom
import surface
from hair import Hair
from surface import Noise, Piece, catmull, lerp, smoothstep, unit


def direction(azimuth, elevation):
    a, e = np.radians(azimuth), np.radians(elevation)
    return np.stack([np.sin(a) * np.cos(e), np.sin(e) * np.ones_like(a), np.cos(a) * np.cos(e)], -1)


def even(x, rounds):
    """Values along a line, evened out but for its ends."""
    x = np.array(x, float)
    for _ in range(rounds):
        x[1:-1] = (x[:-2] + x[2:] + 2 * x[1:-1]) / 4
    return x


def paced(path, rows):
    """Points along a path that lie closer together where it bends, so that it is round there without wasting any on the rest."""
    fine = catmull(path, rows * 8)
    way = np.diff(fine, axis=0)
    size, ways = np.linalg.norm(way, axis=1), unit(way)
    turn = np.degrees(np.arccos(np.clip((ways[1:] * ways[:-1]).sum(1), -1, 1)))
    turn = even(np.concatenate([[0], turn]) + np.concatenate([turn, [0]]), 12) / 2
    share = size / size.sum() + turn / 110
    at = np.concatenate([[0], np.cumsum(share)])
    at = np.interp(np.linspace(0, at[-1], rows), at, np.arange(len(at)))
    return np.stack([np.interp(at, np.arange(len(fine)), fine[:, k]) for k in range(3)], 1)


class Mane:
    """The mane of one person while it is put together."""

    # Places across a strand, on its upper and on its lower side.
    upper, lower = np.sin(np.linspace(-math.pi / 2, math.pi / 2, 5)), np.array([0.0])

    def __init__(self, p, colors, line, worn=(), seed=1, vary=0.09, cap=0.55):
        self.p = p
        self.h = Hair(p, colors[1], tip=colors[2], root=colors[0], seed=seed, line=line, vary=vary)
        self.r, self.noise = self.h.random, Noise(seed + 40)
        self.cover = self.h.cap(shade=cap)
        self.falls = falls.Falls(p, self.h, self.cover, worn)
        self.ground, self.size, self.eye = self.falls.ground, self.falls.size, self.h.eye
        self.h.body = self.ground
        self.hanging, self.count = [], 0

    # Ways.

    def over(self, stops, step=7.0, rounds=3):
        """A line over the head through places (azimuth, elevation, height above the skin), on the shortest way from each to the next."""
        ways, lifts = [], []
        for (a, e, up), (b, f, over) in zip(stops[:-1], stops[1:]):
            first, last = direction(a, e), direction(b, f)
            angle = math.acos(np.clip(first @ last, -1, 1))
            count = max(int(math.degrees(angle) / step), 1)
            for k in range(count):
                t = k / count
                ways.append(unit(lerp(first, last, t)) if angle < 1e-3 else (math.sin((1 - t) * angle) * first + math.sin(t * angle) * last) / math.sin(angle))
                lifts.append(lerp(up, over, smoothstep(0, 1, t)))
        ways, lifts = np.array(ways + [direction(*stops[-1][:2])]), np.array(lifts + [stops[-1][2]])
        ways, center = unit(even(ways, 2)), self.h.center
        far = np.array([self.h.head.outer(center, w, 0.4) or 0.1 for w in ways])
        return even(center + ways * (even(far, rounds) + lifts)[:, None], 1)

    def fall(self, path, end, ahead=0.0, aside=0.25, lift=0.014, flick=0.0, wide=0.044, lying=9.0):
        """Lets a lock fall from where its way over the head ends, down to a height. Ahead is how much the shoulders carry it to the front (or behind them, when negative), aside how far it drifts outward, flick how far its end comes off the body (in meters), and lying how far it goes on over the shoulder on which it comes to lie (in meters)."""
        eye, size, neck = self.eye, self.size, self.p.joint["Neck"][1]
        reach = abs(self.p.joint["LeftUpperArm"][0])

        def drift(q, n):
            s, x = np.sign(q[:, 0] + 1e-6), np.abs(q[:, 0])
            carried = smoothstep(0.10, 0.60, n[:, 1]) * smoothstep(eye[1] - 2.5 * size, neck, q[:, 1])
            # Nothing slides off the shoulder onto the arm.
            out = lerp(aside * smoothstep(0.0, 0.09, x), -0.35, smoothstep(0.68, 0.96, x / reach))
            return np.stack([s * out, -1.0 + 0 * x, ahead * lerp(0.12, 1.7, carried)], 1)

        path = self.falls.settle(path, drift, end, lift, lying=lying)
        # Beside the head nothing stands off farther than a thick head of hair does.
        spots, normals, _ = self.h.head.nearest(path)
        far = ((path - spots) * normals).sum(1) - wide
        path = even(path - normals * (np.maximum(far, 0) * smoothstep(neck - 0.02, eye[1] - 1.7 * size, path[:, 1]))[:, None], 5)
        along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        near = smoothstep(along[-1] - 0.13, along[-1], along)[:, None] ** 1.5
        _, normals, _ = self.ground.nearest(path)
        return path + even(normals, 6) * near * flick

    def before(self, path, x, end, lift=0.014, near=0.010, inward=0.0, flick=0.0):
        """Lets a lock hang in front of the shoulder, from where its way over the head ends to the height at which it is cut: close beside cheek and jaw, over the collarbone at x and down on the chest, there drawn to the middle by inward. Near is how high it lies above the cheek and lift how high above the chest (all in meters)."""
        s, neck = np.sign(path[-1, 0]) or 1.0, self.p.joint["Neck"][1]
        jaw = self.eye[1] - 2.6 * self.size

        def chest(x, y):
            far = self.ground.outer((s * x, y, 0.0), (0, 0, 1.0), 0.4) or 0.1
            return np.array([s * x, y, far + lift])
        # It comes to lie well before it ends, or its point would turn up like a hook.
        bone, last = chest(x, np.clip(end + 0.045, neck - 0.105, neck - 0.065)), chest(x - inward, end)
        middle = lerp(path[-1], bone, 0.5) + (s * 0.004, 0.0, 0.010)
        path = catmull(np.concatenate([path[:-1:2], path[-1:], [middle, bone, last]]), 56)
        for _ in range(5):
            spots, normals, _ = self.ground.nearest(path)
            away = ((path - spots) * normals).sum(1)
            free = smoothstep(0.10, 0.25, np.linspace(0, 1, len(path)))
            # On top of the head it lies as close as the rest, or it would stand off there like a handle.
            want = lerp(near * lerp(0.2, 1.0, smoothstep(self.eye[1] + 1.2 * self.size, jaw, path[:, 1])), lift, smoothstep(jaw, neck, path[:, 1]))
            path = even(path + normals * (np.maximum(want - away, 0) * free)[:, None], 3)
        tip = smoothstep(0.78, 1.0, np.linspace(0, 1, len(path)))[:, None] ** 1.5
        return path + tip * flick * np.array([s * 0.5, 0.2, 1.0])

    # Locks.

    def frames(self, path):
        """Along, across and away from the body at every point of a path, and how far it lies from the body there. The turn of a lock is handed on from point to point, so that it never twists where the body below it bends."""
        t = unit(np.gradient(path, axis=0))
        spots, normals, _ = self.ground.nearest(path)
        away = ((path - spots) * normals).sum(1)
        neck = self.p.joint["Neck"]
        free = unit((path - (0, 0, neck[2])) * (1, 0, 1) + (0, 0.02, 0))
        near = smoothstep(0.07, 0.025, away)
        want = lerp(free, normals, near[:, None])
        want = unit(want - t * (want * t).sum(1, keepdims=True))
        out = [want[0]]
        for i in range(1, len(path)):
            n = unit(out[-1] - t[i] * (out[-1] @ t[i]))
            out.append(unit(n + (want[i] - n) * (0.10 + 0.25 * near[i]) * max(n @ want[i], 0)))
        out = unit(even(out, 5))
        across = unit(np.cross(t, out))
        return t, across, np.cross(across, t), away

    def lock(self, path, width, thick=0.012, start=0.35, point=0.45, segments=None, shade=1.0, strand=0.0105, carve=0.15, dark=0.14):
        """One strand along a path, flat and rounded. Start is how broad it begins, point the share of its length over which it runs out to its tip, strand the breadth of the furrows carved into it, carve how deep they are, and dark how far down from its root it is darker (in meters)."""
        rows = segments or int(np.clip(np.linalg.norm(np.diff(path, axis=0), axis=1).sum() / 0.016, 9, 40))
        c = paced(path, rows)
        along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        size = along[-1]
        s = along / size
        t, across, up, away = self.frames(c)
        self.count += 1
        own = self.count * 3.7
        taper = np.maximum(lerp(start, 1.0, smoothstep(0, min(0.06 / size, 0.5), s)) * np.maximum(1 - smoothstep(1 - point, 1.0, s) ** 1.25, 0) ** 0.85, 0.02)
        x = np.concatenate([self.upper, self.lower])
        columns, high = len(x), len(self.upper)
        # It lies on what is below it with its whole breadth.
        flat = c[:, None] + across[:, None] * (x[:high:2] * width / 2)[None, :, None] * taper[:, None, None]
        spots, normals, _ = self.ground.nearest(flat.reshape(-1, 3))
        lying = ((flat.reshape(-1, 3) - spots) * normals).sum(1).reshape(rows, -1) - away[:, None]
        alike = np.clip((normals.reshape(rows, -1, 3) * up[:, None]).sum(2) * 2 - 0.8, 0, 1).min(1)
        lying = even(np.clip(lying, -0.012, 0.016) * (smoothstep(0.06, 0.03, away) * alike)[:, None], 4)
        bent = np.stack([np.interp(x, x[:high:2], row) for row in lying])
        # Strands that run along it, part and meet again.
        breadth = x[None] * taper[:, None] * width / 2
        q = np.stack([(breadth / strand + 0.5 * self.noise(np.stack([along / 0.09, along * 0 + own, along * 0], 1))[:, None]).reshape(-1), np.repeat(along / 0.13, columns) + own, np.full(rows * columns, own * 1.7)], 1)
        first, second = self.noise(q).reshape(rows, columns), self.noise(q * (2.1, 1.5, 1) + 5).reshape(rows, columns)
        ridge = 1 - np.exp(-np.abs(first) / 0.17)
        top = np.arange(columns) < high
        body = np.sqrt(np.maximum(1 - np.abs(x) ** 2.6, 0))
        heavy = thick * np.minimum(taper * 1.35, 1.0) ** 0.7
        rise = np.where(top, body * (1 - carve + carve * ridge + 0.10 * second), -0.30 * body) * heavy[:, None]
        v = c[:, None] + across[:, None] * (x[None, :, None] * width / 2) * taper[:, None, None] + up[:, None] * (rise - bent)[..., None]
        piece = Piece(np.concatenate([v.reshape(-1, 3), c[:1], c[-1:] + t[-1:] * width * 0.05]), self.faces(rows, columns), surface="Hair", material="plain")
        # The painted strands of the game lie on it in meters, a little finer than on others, and elsewhere on every lock.
        around = np.concatenate([x[:high], 2 - x[high:], [3.0]]) * width * 0.75 + own
        a, b = np.meshgrid(np.arange(rows - 1), np.arange(columns), indexing="ij")
        a, b = a.reshape(-1), b.reshape(-1)
        layout = np.stack([np.stack([around[b], along[a]], 1), np.stack([around[b + 1], along[a]], 1), np.stack([around[b + 1], along[a + 1]], 1), np.stack([around[b], along[a + 1]], 1)], 1)
        piece.uv = np.concatenate([layout, np.zeros((2 * columns, 4, 2)) + own])
        color = lerp(self.h.root, self.h.color, smoothstep(0, dark, along)[:, None] if dark else 1.0)
        color = lerp(color, self.h.tip, (smoothstep(0.35, 1.0, s) * 0.75)[:, None])[:, None] * np.clip(1 + self.r.normal() * self.h.vary, 0.75, 1.3) * shade
        depth = np.where(top, lerp(0.50, 1.10, ridge) * lerp(0.72, 1.0, body) * (1 + 0.10 * second), 0.55)
        piece.looks["colors"] = self.lit(color * depth[..., None], top & (np.abs(x) < 0.99))
        piece.along = np.concatenate([np.repeat(t, columns, 0), t[:1], t[-1:]])
        piece.path, piece.row = c, np.concatenate([np.repeat(np.arange(rows), columns), [0, rows - 1]])
        if (piece.normals()[columns: columns + high] * up[1]).sum() < 0:
            piece.flip()
        self.h.pieces.append(piece)
        return piece

    def faces(self, rows, columns):
        around = np.arange(columns)
        following, count = (around + 1) % columns, rows * columns
        return np.concatenate([surface.grid_faces(rows, columns, True), np.stack([np.full(columns, count), following, around, -np.ones(columns, int)], 1),
                               np.stack([np.full(columns, count + 1), around + count - columns, following + count - columns, -np.ones(columns, int)], 1)])

    def lit(self, color, outer):
        """The colors of a lock, whose rows end in one place each at its root and its tip. Outer says for every place across whether it catches light from behind: edges and undersides do not, or they would shine beside the face like tin, and every lock has a dark contour."""
        rows, columns = color.shape[:2]
        color = np.dstack([color, np.tile(outer, (rows, 1))]).reshape(-1, 4)
        return np.clip(np.concatenate([color, color[:1] * (1, 1, 1, 0), color[-1:]]), 0, 1)

    def dulled(self, gloss):
        """Takes some of the shine off all of the hair, as a share, and off its roots and its ends altogether: they are thinner than a pixel, and what gleams there flickers as a bright dot."""
        for piece in self.h.pieces:
            far = piece.row / piece.row.max()
            piece.looks["colors"][:, 3] *= gloss * smoothstep(0.0, 0.10, far) * smoothstep(1.0, 0.80, far)

    def gathered(self, way, rows, bent, winds=0.0, swell=(0.10, 0.45)):
        """Shares of the length of a way that lie closer together where it bends. Winds is how far the waves on it turn from step to step (in degrees), swell between which shares of it they grow."""
        ahead = unit(np.diff(way, axis=0))
        turn = np.degrees(np.arccos(np.clip((ahead[1:] * ahead[:-1]).sum(1), -1, 1)))
        turn = even(np.concatenate([[0], turn]) + np.concatenate([turn, [0]]), 6) / 2
        at = np.concatenate([[0], np.cumsum(1 / len(ahead) + (turn + winds * smoothstep(*swell, np.linspace(0, 1, len(ahead)))) * bent / 180)])
        return np.interp(np.linspace(0, at[-1], rows), at, np.linspace(0, 1, len(way)))

    def sheet(self, ways, clump=0.055, thick=0.016, strand=0.011, carve=0.42, rows=40, split=0.45, point=0.55, ragged=0.20, wave=0.0, length=0.26, phase=0.0, turn=0.0, loose=0.35, hook=0.010, flick=0.0, first=0.35, calm=0.0, blunt=2.0, shade=1.0, vary=0.05, dark=0.12, root=0.0, bent=0.0, thin=0.7, swell=(0.10, 0.45)):
        """A mass of hair that looks carved out of one piece: it runs along ways that lie side by side (paths, all from root to tip), with ridges that follow them from one end to the other. Above split (a share of its length) it is one surface, below it parts into broad locks that run out to points.
        Clump is about how broad a lock is, strand how far the ridges lie from each other and thick how high a lock stands (in meters), first how much of that there is on the head, before it parts, ragged how much the locks differ in length and loose how much each goes its own way, blunt how round their ends are (1 is a long point), turn how far the waves of one side of the mass are ahead of those of the other (in radians), hook how far the points turn aside and flick how far they come off the body (in meters), calm how far from its first way (in meters) the waves are held back above split, so that its edge stays where it is, dark how far down from its root it is darker and root how far down from there it rises out of the skin to its height (in meters), bent how much closer together it is told where it bends (0 for more toward its tips instead), thin how soon it grows flat as it narrows to its points, swell between which shares of its length the waves grow."""
        r, fine = self.r, 96
        steps = np.linspace(0, 1, fine)
        grid = []
        for way in ways:
            q = catmull(way, 160)
            far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
            grid.append(np.stack([np.interp(steps * far[-1], far, q[:, k]) for k in range(3)], 1))
        grid = np.array(grid)
        count = (len(grid) - 1) * 12 + 1
        grid = np.stack([catmull(grid[:, i], count) for i in range(fine)], 1)
        for _ in range(6):
            grid[1:-1] = (grid[:-2] + grid[2:] + 2 * grid[1:-1]) / 4
        sizes = np.linalg.norm(np.diff(grid, axis=1), axis=2).sum(1)
        t, across = unit(np.gradient(grid, axis=1)), unit(np.gradient(grid, axis=0))
        up = unit(np.cross(across, t))
        spots, normals, _ = self.ground.nearest(grid.reshape(-1, 3))
        if (up.reshape(-1, 3) * normals).sum() < 0:
            up = -up
        for _ in range(4):
            up[:, 1:-1] = (up[:, :-2] + up[:, 2:] + 2 * up[:, 1:-1]) / 4
        up = unit(up)
        # Breadth is told where the mass is broadest.
        gaps = np.linalg.norm(np.diff(grid, axis=0), axis=2)
        gaps = gaps[:, gaps.sum(0).argmax()]
        breadth = np.concatenate([[0], np.cumsum(gaps)])
        whole = breadth[-1]

        def at(field, s, q):
            """A field of the grid at shares of the length and places across."""
            c, i = np.interp(q, breadth, np.arange(count)), np.clip(s, 0, 1) * (fine - 1)
            c0, i0 = np.minimum(c.astype(int), count - 2), np.minimum(i.astype(int), fine - 2)
            c, i = (c - c0)[..., None], (i - i0)[..., None]
            return lerp(lerp(field[c0, i0], field[c0, i0 + 1], i), lerp(field[c0 + 1, i0], field[c0 + 1, i0 + 1], i), c)

        self.count += 1
        own = self.count * 3.7
        locks = max(int(round(whole / clump)), 1)
        parts = r.uniform(0.75, 1.25, locks)
        edges = np.concatenate([[0], np.cumsum(parts / parts.sum())]) * whole
        shorter = r.uniform(0, ragged, locks)
        shorter[r.integers(locks)] = 0
        made = []
        winds = math.degrees(4 * math.atan(2 * math.pi * wave / length)) / length * sizes.mean() / fine * 0.7
        for k in range(locks):
            middle, half = (edges[k] + edges[k + 1]) / 2, (edges[k + 1] - edges[k]) / 2
            columns = max(int(round(half * 2 / strand * 3.2)) | 1, 7)
            x, last = np.linspace(-1, 1, columns), 1 - shorter[k]
            # Closer together toward the tip, which bends most where it comes to lie.
            s = last * (self.gathered(grid[min(int(np.interp(middle, breadth, np.arange(count))), count - 1)], rows, bent, winds, swell) if bent else lerp(np.linspace(0, 1, rows), 1 - (1 - np.linspace(0, 1, rows)) ** 1.6, 0.7))
            share, size = s / last, float(np.interp(middle, breadth, sizes))
            along, free = s * size, smoothstep(split * 0.75, 1.0, share)
            # Full almost to the end, as heavy locks are.
            narrow = np.maximum((1 - np.clip((share - 1 + point) / point, 0, 1) ** blunt) ** 0.85, 0.02)
            place = middle + half * x[None] * narrow[:, None]
            # All of it waves together, and each lock a little for itself once it is free.
            grown = smoothstep(*swell, s)[:, None]
            swing = 2 * math.pi * along[:, None] / length + phase + turn * place / whole
            if calm:
                grown = grown * lerp(lerp(0.2, 1.0, smoothstep(0, calm, place)), 1.0, smoothstep(split, split + 0.3, s)[:, None])
            swung = place + wave * grown * np.sin(swing) + free[:, None] * loose * half * np.sin(2 * math.pi * along / r.uniform(0.15, 0.24) + r.uniform(0, 6.28))[:, None] + hook * r.uniform(-1, 1) * share[:, None] ** 4
            c = at(grid, s, np.full(rows, middle))
            v, out, way, side = (at(f, np.repeat(s[:, None], columns, 1), np.clip(swung, 0, whole)) for f in (grid, up, t, across))
            # Beside the last way there is nothing to go by, so the rest is taken straight on.
            v = v + side * (swung - np.clip(swung, 0, whole))[..., None]
            # Ridges that part and meet again, broad ones and fine ones.
            q = (middle + half * x)[None] * np.ones((rows, 1))
            q = np.stack([(q / strand + 0.6 * self.noise(np.stack([along / 0.10, along * 0 + own, along * 0 + k * 0.3], 1))[:, None]).reshape(-1), np.repeat(along / 0.16, columns) + own, np.full(rows * columns, own * 1.7)], 1)
            coarse, small = self.noise(q * (0.55, 0.8, 1)).reshape(rows, columns), self.noise(q * (1.6, 1.4, 1) + 5).reshape(rows, columns)
            ridge = 1 - np.exp(-np.abs(coarse) / 0.16)
            body = np.sqrt(np.maximum(1 - np.abs(x) ** 2.4, 0))
            heavy = thick * r.uniform(0.80, 1.25) * np.minimum(narrow * 1.35, 1.0) ** thin * lerp(first, 1.0, smoothstep(split * 0.6, split * 1.5, s))
            if root:
                heavy = heavy * np.sqrt(smoothstep(0, root, along))
            rise = body * ((1 - carve) + carve * ridge + 0.14 * small) * heavy[:, None] + wave * 0.30 * grown * np.cos(swing * 0.9) + flick * share[:, None] ** 3
            v = v + out * rise[..., None]
            under = at(grid, s, swung[:, columns // 2]) + out[:, columns // 2] * (wave * 0.30 * grown[:, grown.shape[1] // 2] * np.cos(swing[:, columns // 2] * 0.9) + flick * share ** 3 - 0.40 * heavy)[:, None]
            rounds = columns + 1
            v = np.concatenate([v, under[:, None]], 1)
            tip = v[-1, columns // 2] + way[-1, columns // 2] * half * 0.08
            piece = Piece(np.concatenate([v.reshape(-1, 3), v[0, columns // 2][None], tip[None]]), self.faces(rows, rounds), surface="Hair", material="plain")
            around = np.concatenate([middle + half * x, [middle + half], [middle + half * 2]]) * 0.75 + own
            a, b = np.meshgrid(np.arange(rows - 1), np.arange(rounds), indexing="ij")
            a, b = a.reshape(-1), b.reshape(-1)
            piece.uv = np.concatenate([np.stack([np.stack([around[b], along[a]], 1), np.stack([around[b + 1], along[a]], 1), np.stack([around[b + 1], along[a + 1]], 1), np.stack([around[b], along[a + 1]], 1)], 1), np.zeros((2 * rounds, 4, 2)) + own])
            color = lerp(self.h.root, self.h.color, smoothstep(0, dark, along)[:, None])
            color = lerp(color, self.h.tip, (smoothstep(0.35, 1.0, share) * 0.75)[:, None])[:, None] * np.clip(1 + r.normal() * vary, 0.8, 1.25) * shade
            depth = lerp(0.42, 1.12, ridge) * lerp(lerp(1.0, 0.62, smoothstep(0, split, s))[:, None], 1.0, body) * (1 + 0.12 * small)
            piece.looks["colors"] = self.lit(color * np.concatenate([depth, np.full((rows, 1), 0.35)], 1)[..., None], np.append(np.abs(x) < 0.99, False))
            piece.along = np.concatenate([np.concatenate([way, way[:, columns // 2][:, None]], 1).reshape(-1, 3), way[0, columns // 2][None], way[-1, columns // 2][None]])
            piece.path, piece.row = c, np.concatenate([np.repeat(np.arange(rows), rounds), [0, rows - 1]])
            if (piece.normals()[rounds + 1: rounds + columns - 1] * out[1, 1: columns - 1]).sum() < 0:
                piece.flip()
            self.h.pieces.append(piece)
            made.append(piece)
        return made

    # Done.

    def add(self, azimuths, joints, below, loose=0.10, share=0.7, soft=0.45, before=1.0):
        """Hands the mane over. What lies on the head goes with it, what lies on shoulders, chest and back goes with the skin there, and from the height of the shoulders down the ends swing on chains of bones at the given azimuths.
        Loose is how far below the shoulders it swings freely, share how much of it does, and before how much of that is left to what hangs before the shoulders, where short thick hair would be crushed against the chest. A lock is held along its middle line, so that it never crumples."""
        p, names = self.p, self.p.sk.names
        chains = self.h.groups([q for q in self.hanging if np.ptp(q[:, 1]) > 0.18], azimuths, joints, below, parent="UpperChest")
        swung, trunk = self.h.hang(chains, hold="UpperChest"), p.limb_body("", "torso")
        column = {n: names.index(n) for n in ("Head", "LeftShoulder", "RightShoulder", *(n for n in names if n.endswith("UpperArm")))}
        neck, shoulder = p.joint["Neck"], p.joint["LeftUpperArm"][1] + 0.02

        def held(piece):
            c = piece.path
            skin = p.pad(trunk.nearest(c)[2]).copy()
            for s in ("Left", "Right"):
                # An arm that is raised must not take the hair along.
                for arm in (n for n in column if n.endswith(f"{s}UpperArm")):
                    skin[:, column[f"{s}Shoulder"]] += skin[:, column[arm]]
                    skin[:, column[arm]] = 0
            skin /= np.maximum(skin.sum(1, keepdims=True), 1e-9)
            # Part of its weight keeps it on the body, or the ends would roll up when he leans into a run.
            ahead = smoothstep(neck[2] + 0.02, neck[2] + 0.06, c[:, 2])
            for s in ("Left", "Right"):
                # Nor may a shoulder that is drawn up push together what hangs before it.
                passed = skin[:, column[f"{s}Shoulder"]] * ahead * (1 - before)
                skin[:, column[f"{s}Shoulder"]] -= passed
                skin[:, names.index("UpperChest")] += passed
            w = lerp(skin, swung(Piece(c, np.zeros((0, 4), int))), (share * lerp(1, before, ahead) * smoothstep(shoulder, shoulder - loose, c[:, 1]))[:, None])
            # What hangs before the shoulders passes from the head to the chest along all of its free length, the rest at the neck: what already lies on the shoulders must not follow the head, or it sinks into them when he looks up.
            on_head = lerp(smoothstep(neck[1] + 0.005, self.eye[1] - 1.8 * self.size, c[:, 1]), smoothstep(neck[1] - 0.06, self.eye[1] - 0.2 * self.size, c[:, 1]), ahead)[:, None]
            w = w * (1 - on_head)
            w[:, column["Head"]] += on_head[:, 0]
            return even(w, 8)[piece.row]

        self.h.add(held)
        self.h.chains = chains
        groom.rounded(p, self.h.pieces, soft)
        return self.h
