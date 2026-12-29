"""Long hair that has weight: every lock leaves a combed mass on the head (groom.py), hangs down from it, and comes to rest on neck, shoulders and back, over whatever is worn there.

Supports build.py and is not run directly.
"""
import numpy as np

import groom
import surface
from hair import Hair
from surface import Piece, lerp, smoothstep, unit


class Falls:
    """The long hair of one person over a mass that covers the head."""

    def __init__(self, p, mass, colors, worn=(), seed=1, vary=0.10):
        self.p, self.mass, self.colors = p, mass, colors
        self.h = Hair(p, colors[1], tip=colors[2], root=colors[0], seed=seed, vary=vary)
        self.r = self.h.random
        self.eye = p.h.joint("joint-l-eye")
        self.size = np.linalg.norm(self.eye - p.h.joint("joint-r-eye")) / 2
        # Hair lies on what is worn as it does on the skin.
        whole = surface.join([Piece(x.v, x.f, np.zeros((len(x.v), 1))) for x in (mass, p.body, *worn)])
        self.ground = surface.Body(whole.v, whole.f, whole.w)
        self.paths = []

    def starts(self, count, where):
        """Places on the mass that keep apart from each other. Where gets points and their heights from the eyes, in shares of half the eyes' distance."""
        v = self.mass.v
        ok = np.nonzero(where(v, (v[:, 1] - self.eye[1]) / self.size))[0]
        return v[ok][groom.spaced(v[ok], count, self.r)]

    def above(self, lift, points):
        """How high the layers lie at each point: flat on the head, and at their full height once they hang."""
        return lift * lerp(1.0, 0.45, smoothstep(self.eye[1] - 1.5 * self.size, self.eye[1] + 1.0 * self.size, points[:, 1]))

    def fall(self, starts, way, drift, end, lift=0.006, step=0.011, messy=0.1, stiff=0.6, most=0.9):
        """Lets a lock fall from each start. Way combs it over the head, drift (points and normals in, directions out) says where it goes once it has left the head, end at which height it is cut."""
        n = len(starts)
        lift, end = np.broadcast_to(np.asarray(lift, float), (n,)), np.broadcast_to(np.asarray(end, float), (n,))
        p, normals, _ = self.ground.nearest(np.asarray(starts, float))
        p = p - normals * 0.007
        d = way(p, normals)
        own = self.r.normal(size=(n, 3)) * messy
        jaw = self.eye[1] - 1.6 * self.size
        paths, alive = [[q] for q in p], np.ones(n, bool)
        for k in range(int(most / step)):
            free = smoothstep(jaw + 1.6 * self.size, jaw, p[:, 1])[:, None]
            want = unit(lerp(way(p, normals), drift(p, normals), free) + own)
            d = unit(d * stiff + want * (1 - stiff))
            q = p + d * step
            spots, normals, _ = self.ground.nearest(q)
            away = ((q - spots) * normals).sum(1)
            least = self.above(lift, p) * smoothstep(0, 6, k + 1)
            into = np.minimum((d * normals).sum(1), 0) * (away < least + 0.004)
            d = unit(d - normals * into[:, None])
            # On the head a lock is drawn back to the mass, beside the neck it hangs free, and what has come down on the body stays there.
            rests = smoothstep(self.p.joint["Neck"][1], self.p.joint["LeftUpperArm"][1], p[:, 1])
            off = np.maximum(np.maximum(away - least - 0.003, 0) * (1 - free[:, 0]) * 0.7, np.minimum(np.maximum(away - least - 0.006, 0) * 0.25, 0.007) * rests)
            q = q + normals * (np.maximum(least - away, 0) - off)[:, None]
            p = np.where(alive[:, None], q, p)
            for i in np.nonzero(alive)[0]:
                paths[i].append(p[i])
            alive &= p[:, 1] > end
            if not alive.any():
                break
        return [np.array(q) for q in paths]

    def waved(self, path, size, length, phase, lift):
        """Lays a wave over a path, which grows from the ear down, and puts it back onto what carries it."""
        count = max(int(np.linalg.norm(np.diff(path, axis=0), axis=1).sum() / 0.009), 12)
        c = surface.catmull(path, count)
        for _ in range(3):
            c[1:-1] = (c[:-2] + c[2:] + 2 * c[1:-1]) / 4
        t = unit(np.gradient(c, axis=0))
        out = self.outward(c)
        side = unit(np.cross(t, out))
        along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        # The waves of neighbors swing together, since they are counted from the same height.
        origin = np.interp(-self.eye[1], -c[:, 1], along)
        a = 2 * np.pi * (along - origin) / length + phase
        grow = smoothstep(0, 0.10, along) * lerp(0.35, 1.0, smoothstep(self.eye[1] + 1.5 * self.size, self.eye[1] - 3 * self.size, c[:, 1]))
        c = c + side * (size * grow * np.sin(a))[:, None] + out * (size * 0.45 * grow * smoothstep(self.eye[1], self.eye[1] - 3 * self.size, c[:, 1]) * (1 + np.sin(a + 1.2)))[:, None]
        spots, normals, _ = self.ground.nearest(c)
        away = ((c - spots) * normals).sum(1)
        lift = self.above(lift, c)
        # On the head it stays as close as it was laid.
        c = c - normals * (np.maximum(away - lift - 0.002, 0) * smoothstep(self.eye[1] - 1.0 * self.size, self.eye[1] + 0.6 * self.size, c[:, 1]) * 0.8)[:, None]
        least = lift * smoothstep(0, 0.05, along) - 0.008 * smoothstep(0.035, 0, along)
        c = c + normals * np.maximum(least - away, 0)[:, None]
        for _ in range(6):
            c[1:-1] = (c[:-2] + c[2:] + 2 * c[1:-1]) / 4
        return c

    def outward(self, c):
        """The way out of head and body along a path, evened so that no lock twists."""
        n = self.ground.nearest(c)[1]
        for _ in range(12):
            n[1:-1] = unit(n[:-2] + n[2:] + n[1:-1])
        return n

    def draw(self, paths, width, lift, wave=0.010, wave_length=0.18, turn=0.012, flat=0.4, segments=28, sides=6, taper=(0.4, 0.2), shade=1.0, tip=0.0, crowd=1.0):
        """Draws a lock along each path. Turn is how much the waves differ between neighbors, by their distance around the head."""
        lift = np.broadcast_to(np.asarray(lift, float), (len(paths),))
        for path, high in zip(paths, lift):
            low = path[len(path) // 2:].mean(0) - self.h.center
            phase = np.degrees(np.arctan2(low[0], low[2])) * turn + self.r.normal() * 0.35
            c = self.waved(path, wave * self.r.uniform(0.75, 1.2), wave_length * self.r.uniform(0.94, 1.06), phase, high)
            piece = self.h.lock(c, width * self.r.uniform(0.8, 1.2), flat=flat, segments=segments, sides=sides, taper=taper, tip=tip, crowd=crowd, out=self.outward(self.rows(c, segments, crowd)), shade=shade * self.r.uniform(0.92, 1.08))
            self.paths.append(c)
            piece.looks["least_light"] = 0.45

    def rows(self, path, segments, crowd):
        """Where the rings of a lock lie: with a crowd above one, more of them near the root, where it bends over the skull."""
        fine = surface.catmull(path, (segments + 1) * 6)
        return fine[np.round(np.linspace(0, 1, segments + 1) ** crowd * (len(fine) - 1)).astype(int)]

    def bind(self, chains, nape, collar, shoulder, loose):
        """Hands the locks over. What lies on the head goes with it, what lies on shoulders and back goes with the skin there, and from the height of the shoulders down the ends swing on the chains.
        Nape and collar are the heights between which the hair passes from the head to the body: what already lies on the shoulders must not follow the head, or it sinks into them when he looks up. Loose is how far below the shoulder it swings freely."""
        p = self.p
        names = p.sk.names
        swung = self.h.hang(chains, hold="UpperChest")
        column = {n: names.index(n) for n in ("Head", "LeftUpperArm", "RightUpperArm", "LeftShoulder", "RightShoulder")}

        def held(piece):
            skin = p.pad(p.body.nearest(piece.v)[2])
            for s in ("Left", "Right"):
                # An arm that is raised must not take the hair along.
                skin[:, column[f"{s}Shoulder"]] += skin[:, column[f"{s}UpperArm"]]
                skin[:, column[f"{s}UpperArm"]] = 0
            skin /= np.maximum(skin.sum(1, keepdims=True), 1e-9)
            y = piece.v[:, 1]
            # Part of its weight keeps it on the body, or the ends would roll up when he leans into a run.
            free = 0.55 * smoothstep(shoulder, shoulder - loose, y)[:, None]
            w = lerp(skin, swung(piece), free)
            on_head = smoothstep(collar, nape, y)[:, None]
            w = w * (1 - on_head)
            w[:, column["Head"]] += on_head[:, 0]
            return w

        self.h.add(held)
        self.h.chains = chains
        return self.h.pieces
