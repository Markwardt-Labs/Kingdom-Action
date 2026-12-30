"""Gives a head the shape of a given face: control points of the skin are moved, a smooth field carries everything between them, and the small forms are planed away.

Supports build.py and is not run directly. Needs numpy only. A face is a dict: "moves" names vertices of the base mesh and how far each goes in meters
(those off the middle are mirrored), "still" the vertices that stay, "reach" how far a move is felt, and "smooth" the rounds of planing. "unfold" are rounds of planing for the folds
that a smile leaves beside the mouth. "lower" shortens and tapers the face
below the nose: pairs of a height above the base of the nose and, for "raise", how far that height goes up, for "narrow", the share of its width it loses. An open mouth is set right by "mouth": how far the
"upper-teeth", "lower-teeth" and "tongue" are shifted, and "follow", the share of the lower teeth's way that the tongue goes with them.
"""
import numpy as np

from surface import smoothstep


class Face:
    """The field of one face on one head."""

    def __init__(self, source, v, face):
        self.source, self.reach = source, face["reach"]
        self.mouth, self.lower = face.get("mouth", {}), face.get("lower")
        self.nose = v[312]
        base = source.vertices
        body = source.vertices_of("body")
        centers, moves, eyes = [], [], {"l": [], "r": []}
        for name, (index, move) in face["moves"].items():
            sides = [(index, np.array(move, float))]
            if abs(base[index][0]) > 1e-3:
                other = int(body[np.argmin(np.linalg.norm(base[body] - base[index] * (-1, 1, 1), axis=1))])
                sides.append((other, np.array(move, float) * (-1, 1, 1)))
            for i, m in sides:
                centers.append(v[i])
                moves.append(m)
                if name.startswith(("eye_", "lid_")):
                    eyes["l" if base[i][0] > 0 else "r"].append(m)
        for index in face["still"]:
            centers.append(v[index])
            moves.append(np.zeros(3))
        self.centers = np.array(centers)
        self.weights = np.linalg.solve(self.kernel(self.centers) + np.eye(len(centers)) * 2e-3, np.array(moves))
        # The joint an eyeball is set around lies deep behind the lids, where the field has faded: it goes as far as they do, but not nearer or farther.
        self.eyes = {s: np.mean(m, 0) * (1, 1, 0) for s, m in eyes.items() if m}

    def kernel(self, points):
        return np.exp(-((points[:, None] - self.centers[None]) ** 2).sum(-1) / (2 * self.reach ** 2))

    def move(self, points):
        """How far points of the head are carried: by the field, and then by the shaping of the lower face."""
        out = np.concatenate([self.kernel(part) @ self.weights for part in np.array_split(points, max(len(points) // 2000, 1))])
        return out + self.tapered(points + out) if self.lower else out

    def tapered(self, points):
        """How far the lower face takes points. The nose and what lies behind the face stay."""
        height = points[:, 1] - self.nose[1]
        front = smoothstep(0.035, 0.085, points[:, 2])
        out = np.zeros_like(points)
        for name in ("raise", "narrow"):
            at, amount = np.array(sorted(self.lower[name])).T
            share = np.interp(height, at, amount) * front
            if name == "raise":
                out[:, 1] = share
            else:
                out[:, 0] = -points[:, 0] * share * smoothstep(0.012, 0.032, np.abs(points[:, 0]))
        return out

    def apply(self, v):
        """The head moved by the field, with the eyes' joints following their lids."""
        out = v + self.move(v)
        for s, move in self.eyes.items():
            cube = self.source.cubes[f"joint-{s}-eye"]
            index = cube if isinstance(cube[0], int) else [i for a, b in cube for i in range(a, b + 1)]
            out[index] = v[index] + move
        for part in ("upper-teeth", "lower-teeth", "tongue"):
            out[self.source.vertices_of(f"helper-{part}")] += self.mouth.get(part, (0, 0, 0))
        return out

    def follow(self, d):
        """Takes the tongue down with the lower teeth in an expression: the base mesh leaves it where it is, filling the open mouth."""
        lower = d[self.source.vertices_of("helper-lower-teeth")].mean(0)
        d[self.source.vertices_of("helper-tongue")] += lower * self.mouth.get("follow", 0.0)


class Mouth:
    """What lies behind the lips of a face with hollow cheeks: the pocket of the skin, the teeth and the tongue. The base mesh makes them for round cheeks and lets the wall behind the upper lip fall as the mouth opens. There the pocket would come out
    beside the mouth and hide the teeth, so all of it is drawn in, and in an expression its front goes with the lips, and the rest with the jaw."""

    def __init__(self, source, v, narrow=0.84, back=0.0065, upper=(0, -0.0045, -0.002), lower=(0, -0.0015, -0.0035), tongue=(0, -0.006, -0.012), ahead=0.0):
        """Draws in what belongs to the mouth of a head: the share of its width that is left, and how far the pocket goes back and each part of the rest moves, in meters. Ahead is how far the lips then stand forward with all of it."""
        self.source = source
        body = source.faces_of("body")
        quads, picture = source.faces[body], source.masks["inside-mouth"]
        spots = ((source.uvs[source.face_uvs[body]].mean(1) * (1, -1) + (0, 1)) * len(picture)).astype(int)
        inside = picture[spots[:, 1], spots[:, 0]] > 127
        # How many rows of faces a vertex lies behind the edge of the lips, and the vertex of that edge it lies behind.
        self.row, self.edge = np.full(len(v), -1), np.arange(len(v))
        self.row[np.intersect1d(quads[inside], quads[~inside])] = 0
        links = quads[inside][:, [0, 1, 1, 2, 2, 3, 3, 0]].reshape(-1, 2)
        links = np.concatenate([links, links[:, ::-1]])
        while True:
            a, b = links[(self.row[links[:, 0]] >= 0) & (self.row[links[:, 1]] < 0)].T
            if not len(a):
                break
            self.row[b], self.edge[b] = self.row[a] + 1, self.edge[a]
        bite = (v[source.vertices_of("helper-upper-teeth"), 1].min() + v[source.vertices_of("helper-lower-teeth"), 1].max()) * 0.5
        self.low = smoothstep(0.004, -0.004, v[:, 1] - bite)
        deep = smoothstep(0, 3, self.row)
        v[:, 0] *= 1 - (1 - narrow * 0.92) * deep
        v[:, 2] -= back * deep
        for part, move in (("upper-teeth", upper), ("lower-teeth", lower), ("tongue", tongue)):
            i = source.vertices_of(f"helper-{part}")
            v[i] = v[i] * (narrow, 1, 1) + move
        self.shut(v)
        lips = v[self.row == 0].mean(0)
        v[:, 2] += ahead * np.exp(-(v[:, 0] / 0.034) ** 2 - ((v[:, 1] - lips[1]) / 0.021) ** 2) * smoothstep(lips[2] - 0.075, lips[2] - 0.035, v[:, 2])

    def shut(self, v, over=0.0010, wide=0.014, near=0.005):
        """Closes the lips: in the middle, where a mouth with hanging corners stands open by a hair and the teeth glint, and toward the corners, where the lower lip lies so far behind the upper one that a hole would be left. Which lip a vertex belongs to is told by the jaw, which takes the lower one down."""
        moved, by = self.source.target("expression/units/caucasian/mouth-open")
        falls = np.zeros(len(v))
        falls[moved] = by[:, 1]
        edge = np.nonzero(self.row == 0)[0]
        edge = edge[np.argsort(v[edge, 0])]
        lower = falls < falls[edge].min() * 0.5
        skin = np.unique(self.source.faces[self.source.faces_of("body")])
        skin = skin[np.linalg.norm(v[skin] - v[edge].mean(0), axis=1) < 0.05]
        up, low = edge[~lower[edge]], edge[lower[edge]]
        height = lambda i, x: np.interp(x, v[i, 0], v[i, 1])
        moves = [np.maximum(height(up, v[i, 0]) - height(low, v[i, 0]) + over, 0) * np.exp(-(v[i, 0] / wide) ** 2) * way for i, way in ((up, -0.5), (low, 0.5))]
        for own, i, move in ((~lower, up, moves[0]), (lower, low, moves[1])):
            on = skin[own[skin]]
            far = np.linalg.norm(v[on, None] - v[i], axis=2)
            v[on, 1] += move[far.argmin(1)] * np.exp(-(far.min(1) / near) ** 2)
        x = np.abs(v[low, 0])
        beside = smoothstep(wide, wide + 0.005, x)
        reach = [np.interp(v[low, 0], v[up, 0], v[up, k]) for k in (1, 2)]
        moves = np.stack([0 * x, np.maximum(reach[0] + over * 0.2 - v[low, 1], 0) * beside, np.maximum(reach[1] - over * 0.6 - v[low, 2], 0) * beside], 1)
        on = skin[lower[skin]]
        far = np.linalg.norm(v[on, None] - v[low], axis=2)
        v[on] += moves[far.argmin(1)] * np.exp(-(far.min(1) / near) ** 2)[:, None]

    def follow(self, d):
        """Makes the mouth go along in an expression."""
        jaw = d[self.source.vertices_of("helper-lower-teeth")].mean(0)
        i = np.nonzero(self.row > 0)[0]
        front = (1 - smoothstep(1, 6, self.row[i]))[:, None]
        d[i] = d[self.edge[i]] * front + jaw * self.low[i, None] * (1 - front)
        d[self.source.vertices_of("helper-tongue")] += jaw


def planed(source, v, rounds, strength=0.6, unfold=0):
    """Takes the small hollows and ridges out of cheeks, chin and forehead, and leaves lids, nose and lips as they are. Unfold are more rounds for the folds of a smile alone."""
    base = source.vertices
    cube = source.cubes["joint-l-eye"]
    eye = base[cube if isinstance(cube[0], int) else [i for a, b in cube for i in range(a, b + 1)]].mean(0)
    # In the units of the painter: distances between the eyes' middle and the nose, up from the eyes.
    u, w = np.abs(base[:, 0]) / eye[0], (base[:, 1] - eye[1]) / eye[0]
    head = source.weights[:, source.bones.index("head")]

    def oval(cu, cw, ru, rw):
        return 1 - smoothstep(0.6, 1.0, np.hypot((u - cu) / ru, (w - cw) / rw))

    share = head * smoothstep(0.35, 0.75, base[:, 2])
    keep = np.maximum.reduce([oval(1.0, 0.0, 0.72, 0.36), oval(0.0, -0.8, 1.1, 1.4), oval(0.0, -2.42, 0.95, 0.42)])
    fold = share * oval(0.86, -1.85, 0.46, 0.72) * (1 - oval(0.0, -2.42, 0.82, 0.3)) * (1 - oval(0.0, -1.35, 0.5, 0.55))
    share = share * (1 - keep)
    quads = source.faces[source.faces_of("body")]
    edges = np.unique(np.sort(np.concatenate([quads[:, [0, 1]], quads[:, [1, 2]], quads[:, [2, 3]], quads[:, [3, 0]]]), 1), axis=0)
    edges = edges[edges[:, 0] != edges[:, 1]]
    count = np.zeros(len(v))
    np.add.at(count, edges.reshape(-1), 1)
    out = v.copy()
    for turn in range(rounds + unfold):
        now = share if turn < rounds else fold
        # One step towards the neighbors and one a little farther back, so that the head keeps its size.
        for step in (strength, -strength * 1.04):
            total = np.zeros_like(out)
            np.add.at(total, edges[:, 0], out[edges[:, 1]])
            np.add.at(total, edges[:, 1], out[edges[:, 0]])
            off = np.where(count[:, None] > 0, total / np.maximum(count, 1)[:, None] - out, 0)
            out = out + off * (step * now)[:, None]
    return out
