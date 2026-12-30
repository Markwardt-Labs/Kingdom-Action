"""Long hair that has weight: a lock that has been laid over the head (mane.py) falls from there and comes to rest on neck, shoulders and back, over whatever is worn there.

Supports build.py and is not run directly.
"""
import numpy as np

import surface
from surface import Piece, smoothstep, unit


class Falls:
    """What the long hair of one person falls on."""

    def __init__(self, p, h, cover, worn=()):
        self.p, self.h = p, h
        self.eye = p.h.joint("joint-l-eye")
        self.size = np.linalg.norm(self.eye - p.h.joint("joint-r-eye")) / 2
        # Hair lies on what is worn as it does on the skin.
        whole = surface.join([Piece(x.v, x.f, np.zeros((len(x.v), 1))) for x in (cover, p.body, *worn)])
        self.ground = surface.Body(whole.v, whole.f, whole.w)

    def settle(self, path, drift, end, lift=0.012, step=0.011, stiff=0.72, most=0.9, lying=9.0):
        """Lets a lock go on from where a path over the head has left it: it falls, comes down on neck, shoulders and back, and stays there. Drift (points and normals in, directions out) says where it goes, end at which height it is cut, lift how high it lies, and lying how far it goes on at most over a shoulder it has come to lie on (in meters)."""
        path = np.asarray(path, float)
        p, d, out = path[-1:], unit(path[-1:] - path[-2:-1]), [path]
        neck, shoulder = self.p.joint["Neck"][1], self.p.joint["LeftUpperArm"][1]
        for _ in range(int(most / step)):
            if p[0, 1] <= end or lying <= 0:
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
            lying -= step * float(normals[0, 1] > 0.55 and away[0] < lift + 0.006)
        return np.concatenate(out)
