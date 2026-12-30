"""Boots built over a last: a shaped sole with a low heel, the leather drawn up from all around its edge over a round toe, and a shaft that has slid down around the ankle in folds.

Supports build.py and is not run directly. A place on a boot is told by its share of the length, from the heel (0) to the tip of the toes (1), and by how far it lies to the outer or the inner side.
"""
import math

import numpy as np

import garments as g
import rig
import surface
from surface import Noise, Piece, lerp, smoothstep, unit

# How far the edge of the sole lies from its middle line to the outer and to the inner side, in shares of its length.
outline = ((0, 0.15, 0.30, 0.45, 0.60, 0.74, 0.86, 1), (0.100, 0.114, 0.112, 0.120, 0.146, 0.164, 0.162, 0.150), (0.100, 0.110, 0.095, 0.084, 0.112, 0.148, 0.160, 0.156))
# The slices of the leather over the foot: height, how far its front has drawn back from the tip, how far its back stands out behind the heel, its breadth, and how much of it is already the leg.
slices = ((0.020, 0.004, -0.003, 0.97, 0), (0.027, 0.000, 0.000, 1.00, 0), (0.036, -0.003, 0.003, 1.04, 0), (0.047, -0.002, 0.004, 1.05, 0), (0.057, 0.002, 0.004, 1.04, 0), (0.066, 0.009, 0.003, 1.01, 0), (0.074, 0.020, 0.002, 0.97, 0), (0.081, 0.036, 0.001, 0.93, 0), (0.088, 0.058, 0.000, 0.89, 0),
          (0.097, 0.085, -0.001, 0.84, 0.02), (0.108, 0.113, -0.002, 0.80, 0.07), (0.121, 0.138, -0.003, 0.77, 0.22), (0.135, 0.156, -0.004, 0.75, 0.48), (0.150, 0.167, -0.004, 0.74, 0.80))


class Boot:
    """The boot of one foot."""

    def __init__(self, p, side, wide=1.0, room=0.012, columns=48):
        self.p, self.side, self.wide = p, side, wide
        self.ankle, self.ball, self.knee = (p.joint[side + b] for b in ("Foot", "Toes", "LowerLeg"))
        self.ahead = unit((self.ball - self.ankle) * (1, 0, 1))
        self.outer = np.cross((0, 1.0, 0), self.ahead) * (1 if side == "Left" else -1)
        along = (p.limb_body(side, "foot").v - self.ankle) @ self.ahead
        self.heel, self.tip = along.min() - room * 0.7, along.max() + room
        self.long = self.tip - self.heel
        # Around the boot, beginning at the tip and going over the outer side.
        self.turn = np.linspace(0, 2 * math.pi, columns, endpoint=False)

    def edge(self, turn, breadth=1.0, front=0.0, back=0.0, more=0.0):
        """Places on the ground plan of the boot, all around it."""
        t = 0.5 + 0.5 * np.cos(turn)
        out = np.where(np.sin(turn) >= 0, np.interp(t, outline[0], outline[1]), np.interp(t, outline[0], outline[2]))
        round_off = np.sqrt(np.maximum(1 - (1 - np.minimum(t / 0.15, 1)) ** 2, 0)) * np.maximum(1 - (1 - np.minimum((1 - t) / 0.24, 1)) ** 2.3, 0) ** 0.5
        first, last = self.heel - back - more, self.tip - front + more
        return self.ankle * (1, 0, 1) + self.ahead * lerp(first, last, t)[:, None] + self.outer * (np.sign(np.sin(turn)) * (out * round_off * self.long * self.wide * breadth + more * np.abs(np.sin(turn))))[:, None]

    def leg(self, height, room):
        """The leg at one height, all around."""
        body = self.p.limb_body(self.side, "leg")
        middle = lerp(self.ankle, self.knee, (height - self.ankle[1]) / (self.knee[1] - self.ankle[1]))
        ways = self.ahead * np.cos(self.turn)[:, None] + self.outer * np.sin(self.turn)[:, None]
        far = np.array([body.outer(middle, d, 0.3) or 0.06 for d in ways])
        for _ in range(6):
            far = (np.roll(far, 1) + np.roll(far, -1) + 2 * far) / 4
        return middle + ways * (far + room)[:, None]

    def leather(self, top, room, rolls, seed, **looks):
        """Foot and shaft in one piece."""
        rows = []
        for height, front, back, breadth, share in slices:
            foot = self.edge(self.turn, breadth, front, back) + (0, height, 0)
            rows.append(lerp(foot, self.leg(max(height, self.ankle[1] + 0.02), room) * (1, 0, 1) + (0, height, 0), share) if share else foot)
        high = lerp(self.ankle[1], self.knee[1], top)
        rows += [self.leg(y, room * lerp(1.0, 1.35, (y - 0.16) / (high - 0.16))) for y in np.arange(0.162, high, 0.0095)]
        v = np.array(rows)
        count, columns = v.shape[:2]
        for _ in range(3):
            v[3:-1] = lerp(v[3:-1], (v[2:-2] + v[4:]) / 2, 0.5 * smoothstep(0.055, 0.085, v[3:-1, :1, 1:2]))
        faces = surface.grid_faces(count, columns, True)
        n = Piece(v.reshape(-1, 3), faces).normals().reshape(v.shape)
        inside = (n * (v - v.mean(1, keepdims=True))).sum() < 0
        n = -n if inside else n
        v = v + n * self.creases(v[..., 1], rolls, seed, top)[..., None]
        size = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(v, axis=0), axis=2).mean(1))])
        around = np.linalg.norm(np.roll(v, -1, 1) - v, axis=2).sum(1).max()
        flat = v.reshape(-1, 3)
        fit = np.stack([np.tile(np.arange(columns) / columns, count), np.repeat(size / size[-1], columns)], 1)
        w = self.p.limb_body(self.side, "leg").nearest(flat)[2].reshape(count, columns, -1)
        for _ in range(3):
            w = (np.roll(w, 1, 1) + np.roll(w, -1, 1) + 2 * w) / 4
            w[1:-1] = (w[:-2] + w[2:] + 2 * w[1:-1]) / 4
        piece = Piece(flat, faces, w.reshape(len(flat), -1), surface.grid_uv(count, columns, True) * (around, size[-1]), fit, **looks)
        return self.p.add(piece.flip() if inside else piece)

    def creases(self, y, rolls, seed, top):
        """How far the leather stands out in rolls: each goes only part of the way around, and lies aslant."""
        r, noise = np.random.default_rng(seed), Noise(seed + 9)
        a = self.turn[None] * np.ones_like(y)
        high = lerp(self.ankle[1], self.knee[1], top)
        up = np.zeros_like(y)
        for at in np.arange(0.128, min(high - 0.02, 0.36), 0.030):
            first, second, turned = r.uniform(0, 6.28, 3)
            line = at + 0.013 * np.sin(a + first) + 0.005 * np.sin(2 * a + second)
            strong = rolls * r.uniform(0.75, 1.15) * smoothstep(-0.75, 0.55, np.cos(a - turned)) * np.interp(at, [0.12, 0.16, 0.26, 0.36], [0.75, 1.0, 0.7, 0.35])
            d = (y - line) / 0.0125
            # A round roll over a sharp crease.
            up += strong * (np.exp(-np.maximum(d, 0) ** 2 / 1.6 - np.minimum(d, 0) ** 2 / 0.7) - 0.62 * np.exp(-((d + 1.35) / 0.55) ** 2))
        # Where the foot bends, wrinkles run across the instep.
        across = np.cos(a) > 0.2
        q = np.stack([np.sin(a) * 1.3, y * 34, np.cos(a) * 1.3 + seed], -1).reshape(-1, 3)
        fine = noise(q).reshape(y.shape) + 0.5 * noise(q * 2.3 + 4).reshape(y.shape)
        return up + fine * (0.0022 * smoothstep(0.07, 0.10, y) + 0.0008) * np.where(across, 1.2, 0.9)

    def sole(self, thick, heel, color, **looks):
        """The sole with its rounded edge, the heel below its back, and the welt that holds the leather."""
        t = 0.5 + 0.5 * np.cos(self.turn)
        low = lerp(heel, 0.0, smoothstep(0.42, 0.58, t))
        rings = [self.edge(self.turn, more=out) + np.stack([0 * t, y, 0 * t], 1) for out, y in ((0.001, 0 * t + thick + 0.006), (0.007, 0 * t + thick + 0.004), (0.008, 0 * t + thick - 0.001), (0.007, low + 0.003), (0.003, low))]
        self.block(np.array(rings), color, **looks)
        back = np.array([x for x in np.linspace(0, 1, 25)])
        ring = math.pi + (back * 2 - 1) * math.acos(1 - 2 * 0.29)
        shape = lambda more: np.concatenate([self.edge(ring, more=more), lerp(self.edge(ring[-1:], more=more), self.edge(ring[:1], more=more), np.array([[0.25], [0.5], [0.75]]))])
        self.block(np.array([shape(0.006) + (0, heel + 0.002, 0), shape(0.007) + (0, heel - 0.002, 0), shape(0.004) + (0, 0.003, 0), shape(0.001) + (0, 0.0, 0)]), color, **looks)

    def block(self, rings, color, **looks):
        """A closed block from rings that lie above each other, the last one on the ground."""
        rows, columns = rings.shape[:2]
        v = np.concatenate([rings.reshape(-1, 3), rings[0].mean(0)[None], rings[-1].mean(0)[None]])
        a = np.arange(columns)
        b, end = (a + 1) % columns, (rows - 1) * columns
        f = np.concatenate([surface.grid_faces(rows, columns, True), np.stack([np.full(columns, rows * columns), b, a, -np.ones(columns, int)], 1), np.stack([np.full(columns, rows * columns + 1), a + end, b + end, -np.ones(columns, int)], 1)])
        toes = smoothstep(-0.02, 0.02, (v - self.ball) @ self.ahead)[:, None]
        w = self.p.only(self.side + "Foot") * (1 - toes) + self.p.only(self.side + "Toes") * toes
        piece = Piece(v, f, w, material="leather", color=color, sharp=math.radians(48), **looks)
        # Laid out flat, from the side or from above.
        corner = v[np.where(f < 0, f[:, :1], f)]
        flat = np.abs(unit(np.cross(corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0]))[:, 1]) > 0.6
        length, breadth = (corner - self.ankle) @ self.ahead, (corner - self.ankle) @ self.outer
        piece.uv = np.where(flat[:, None, None], np.stack([breadth, length], -1), np.stack([length + breadth * 0.5, corner[..., 1]], -1)) + 0.5
        middle = v[:rows * columns].mean(0)
        if (piece.normals() * (v - middle)).sum() < 0:
            piece.flip()
        return self.p.add(piece)


def boots(p, top=0.6, wide=1.0, room=0.014, rolls=0.012, thick=0.018, heel=0.012, color="#5e3823", sole_color="#2b1a12", seed=1, **looks):
    """A pair of boots. Top is how far they reach from the ankle (0) to the knee (1), room how far the leather stands off the leg, rolls how far it stands out in folds around the ankle, thick how high the sole is and heel how much of that is the heel."""
    made = []
    for k, (side, _) in enumerate(g.sides):
        boot = Boot(p, side, wide)
        made.append(boot.leather(top, room, rolls, seed + k, material="leather", color=color, **looks))
        boot.sole(thick, heel, sole_color, wear=0.35, rough=0.7, bump=0.2)
        shin = p.limb(side + "LowerLeg", 1 - top, 3.0)
        foot = p.vw[:, rig.index[side + "Foot"]] + p.vw[:, rig.index[side + "Toes"]]
        p.hide(np.where(foot > 0.5, -1.0, shin), 0.02)
    return made
