"""Long hair that has weight: a lock that has been laid over the head (tresses.py) falls from there and comes to rest on neck, shoulders and back, over whatever is worn there.

Supports build.py and is not run directly.
"""
import numpy as np

import surface
from surface import Piece, lerp, smoothstep, unit


class Falls:
    """What the long hair of one person falls on."""

    def __init__(self, p, h, cover, worn=()):
        self.p, self.h = p, h
        self.eye = p.h.joint("joint-l-eye")
        self.size = np.linalg.norm(self.eye - p.h.joint("joint-r-eye")) / 2
        # Hair lies on what is worn as it does on the skin.
        whole = surface.join([Piece(x.v, x.f, np.zeros((len(x.v), 1))) for x in (cover, p.body, *worn)])
        self.ground = surface.Body(whole.v, whole.f, whole.w)

    def settle(self, path, drift, end, lift=0.012, step=0.011, stiff=0.72, most=0.9):
        """Lets a lock go on from where a path over the head has left it: it falls, comes down on neck, shoulders and back, and stays there. Drift (points and normals in, directions out) says where it goes, end at which height it is cut, lift how high it lies."""
        path = np.asarray(path, float)
        p, d, out = path[-1:], unit(path[-1:] - path[-2:-1]), [path]
        neck, shoulder = self.p.joint["Neck"][1], self.p.joint["LeftUpperArm"][1]
        for _ in range(int(most / step)):
            if p[0, 1] <= end:
                break
            _, normals, _ = self.ground.nearest(p)
            d = unit(d * stiff + unit(drift(p, normals)) * (1 - stiff))
            q = p + d * step
            spots, normals, _ = self.ground.nearest(q)
            away = ((q - spots) * normals).sum(1)
            into = np.minimum((d * normals).sum(1), 0) * (away < lift + 0.004)
            d = unit(d - normals * into[:, None])
            down = smoothstep(neck + 0.02, shoulder, q[:, 1])
            q = q + normals * (np.maximum(lift - away, 0) * 0.7 - np.minimum(np.maximum(away - lift - 0.004, 0) * 0.3, 0.008) * down)[:, None]
            p = q
            out.append(p)
        return np.concatenate(out)

    def bind(self, chains, nape, collar, shoulder, loose, share):
        """Hands the locks over. What lies on the head goes with it, what lies on shoulders and back goes with the skin there, and from the height of the shoulders down the ends swing on the chains.
        Nape and collar are the heights between which the hair passes from the head to the body: what already lies on the shoulders must not follow the head, or it sinks into them when he looks up. Loose is how far below the shoulder it swings freely, share how much of it does."""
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
            free = share * smoothstep(shoulder, shoulder - loose, y)[:, None]
            w = lerp(skin, swung(piece), free)
            on_head = smoothstep(collar, nape, y)[:, None]
            w = w * (1 - on_head)
            w[:, column["Head"]] += on_head[:, 0]
            return w

        self.h.add(held)
        self.h.chains = chains
        return self.h.pieces
