"""Shapes a human body from the MakeHuman base mesh and its morph targets, in numpy only.

Supports build.py and is not run directly. Axes are those of Godot: Y up, the face looks along +Z, the character's left is +X. Meters.
"""
import json
import os

import numpy as np

here = os.path.dirname(os.path.abspath(__file__))


class Source:
    """The packed base mesh, targets, rig and weights."""

    def __init__(self, path=None):
        path = path or os.environ.get("HUMAN_DATA") or f"{here}/Data/human.npz"
        pack = np.load(path)
        self.vertices = pack["vertices"].astype(np.float64)
        self.uvs = pack["uvs"].astype(np.float64)
        self.faces = pack["faces"]
        self.face_uvs = pack["face_uvs"]
        self.face_groups = pack["face_groups"]
        self.group_names = [str(n) for n in pack["group_names"]]
        self.bones = [str(n) for n in pack["bones"]]
        self.weights = pack["weights"].astype(np.float64)
        self.rig = json.loads(str(pack["rig"]))
        self.cubes = json.loads(str(pack["cubes"]))
        self.names = {str(n): i for i, n in enumerate(pack["target_names"])}
        self.starts = pack["target_starts"]
        self.indices = pack["target_indices"]
        self.deltas = pack["target_deltas"]
        self.masks = {k[5:]: pack[k] for k in pack.files if k.startswith("mask_")}
        self.used = set()

    def target(self, name):
        """The vertices a morph target moves and by how much."""
        i = self.names[name]
        self.used.add(name)
        a, b = self.starts[i], self.starts[i + 1]
        return self.indices[a:b].astype(np.int64), self.deltas[a:b].astype(np.float64) / 1000

    def faces_of(self, prefix):
        """The indices of the faces of every group whose name begins so."""
        wanted = [i for i, n in enumerate(self.group_names) if n.startswith(prefix)]
        return np.nonzero(np.isin(self.face_groups, wanted))[0]

    def vertices_of(self, prefix):
        """The indices of the vertices of every group whose name begins so."""
        return np.unique(self.faces[self.faces_of(prefix)])


def spread(value, low="min", middle="average", high="max"):
    """How much of the low, middle and high version a value from 0 to 1 takes."""
    if value < 0.5:
        return [(low, 1 - value * 2), (middle, value * 2)]
    return [(middle, 2 - value * 2), (high, value * 2 - 1)]


class Human:
    """A body: every vertex of the base mesh (helpers included) after the macro and detail targets."""

    def __init__(self, source, gender, muscle=0.5, weight=0.5, height=0.5, proportions=0.5, age=0.0, cup=0.5, firmness=0.5, race=None, details=None):
        self.source = source
        v = source.vertices.copy()
        race = race or {"caucasian": 1.0}
        ages = [("young", 1 - age), ("old", age)]

        def add(name, amount):
            if abs(amount) > 1e-6:
                indices, deltas = source.target(name)
                v[indices] += deltas * amount

        for a, wa in ages:
            for r, wr in race.items():
                add(f"macrodetails/{r}-{gender}-{a}", wa * wr)
            for m, wm in spread(muscle):
                for w, ww in spread(weight):
                    mix = wa * wm * ww
                    if mix < 1e-6:
                        continue
                    stem = f"{gender}-{a}-{m}muscle-{w}weight"
                    add(f"macrodetails/universal-{stem}", mix)
                    if height != 0.5:
                        add(f"macrodetails/height/{stem}-{'maxheight' if height > 0.5 else 'minheight'}", mix * abs(height * 2 - 1))
                    if proportions != 0.5:
                        add(f"macrodetails/proportions/{stem}-{'idealproportions' if proportions > 0.5 else 'uncommonproportions'}", mix * abs(proportions * 2 - 1))
                    if gender == "female":
                        for c, wc in spread(cup):
                            for f, wf in spread(firmness):
                                if c == "average" and f == "average":
                                    continue
                                add(f"breast/{stem}-{c}cup-{f}firmness", mix * wc * wf)
        for name, value in (details or {}).items():
            for target in self.resolve(name, value):
                add(target, abs(value))
        self.v = v * 0.1

    def resolve(self, name, value):
        """The targets a detail such as 'eyes/eye-scale' means: both sides, and the direction the sign asks for."""
        folder, stem = name.split("/", 1)
        ends = [("decr", "incr"), ("down", "up"), ("in", "out"), ("backward", "forward"), ("concave", "convex"), ("compress", "uncompress")]
        found = []
        for side in ("", "l-", "r-"):
            for low, high in ends:
                target = f"{folder}/{side}{stem}-{high if value > 0 else low}"
                if target in self.source.names:
                    found.append(target)
                    break
            else:
                if f"{folder}/{side}{stem}" in self.source.names:
                    found.append(f"{folder}/{side}{stem}")
        if not found:
            raise KeyError(name)
        # A plain name that is there for the middle and for the sides would be applied twice.
        return found[:1] if not found[0].startswith((f"{folder}/l-", f"{folder}/r-")) else found

    def joint(self, name):
        """The middle of a joint cube."""
        return self.v[self.source.cubes[name]].mean(axis=0) if isinstance(self.source.cubes[name][0], int) else self.v[[i for a, b in self.source.cubes[name] for i in range(a, b + 1)]].mean(axis=0)

    def weight(self, bone):
        """How much a bone holds of each vertex."""
        return self.source.weights[:, self.source.bones.index(bone)]

    def scale_about(self, center, factor, mask):
        """Scales the vertices around a point, as far as the mask says."""
        factor = np.asarray(factor, float) * np.ones(3)
        self.v += (self.v - center) * (factor - 1) * mask[:, None]

    def ground(self):
        """Puts the soles on the floor."""
        body = self.source.vertices_of("body")
        self.v[:, 1] -= self.v[body, 1].min()

    def normals(self, faces):
        """Smooth vertex normals over the given quads."""
        f = self.source.faces[faces]
        n = np.cross(self.v[f[:, 2]] - self.v[f[:, 0]], self.v[f[:, 3]] - self.v[f[:, 1]])
        out = np.zeros_like(self.v)
        for k in range(4):
            np.add.at(out, f[:, k], n)
        return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)
