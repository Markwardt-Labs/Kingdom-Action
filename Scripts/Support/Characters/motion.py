"""Turns the clips of the two animation libraries into clips of the shared skeleton.

Run by build.py. Hips are measured in hip heights, so that a body of any size plays them with Skeleton3D.motion_scale.
"""
import os

import numpy as np

import glb
import rig

repository = os.path.abspath(f"{os.path.dirname(os.path.abspath(__file__))}/../../..")


def to_local(rotations):
    """Global bone rotations (bones, 3, 3) as rotations below the parent."""
    return np.stack([rotations[i] if p < 0 else rotations[p].T @ rotations[i] for i, p in enumerate(rig.parents)])


def convert(library, clip, rate=30):
    """A clip of a library as times, local rotations and hip places of the shared skeleton."""
    frames = max(int(round(library.length(clip) * rate)), 1) + 1
    times = np.arange(frames) / rate
    height = library.t_positions[0][1]
    rotations, roots = [], []
    for time in times:
        r, p = library.pose(clip, time)
        turned = np.stack([r[i] @ library.t_rotations[i].T @ rig.rest[i] for i in range(len(rig.names))])
        rotations.append(to_local(turned))
        roots.append((p[0] - library.t_positions[0]) / height + (0, 1, 0))
    return times, glb.matrices_to_quats(np.stack(rotations)), np.stack(roots)


class Standard:
    """The proportions the library was animated in, used where a clip file needs a body of its own."""

    def __init__(self, library):
        self.t = library.t_positions / library.t_positions[0][1]
        self.shaped = self.t
        self.turn = np.stack([np.eye(3)] * len(rig.names))
        self.hip_height = 1.0
        self.names, self.parents, self.rest = rig.names, rig.parents, rig.rest

    local_rest = rig.Skeleton.local_rest
    inverse_binds = rig.Skeleton.inverse_binds
    shaped_rotation = rig.Skeleton.shaped_rotation


def write_common(path, clips):
    """Writes the clips everybody uses. Clips are (library, name in it, name in the game)."""
    out = glb.Glb()
    out.skeleton(Standard(clips[0][0]))
    speck = {"positions": np.zeros((3, 3)), "normals": np.tile((0.0, 1.0, 0.0), (3, 1)), "triangles": [0, 1, 2], "joints": np.zeros((3, 4)), "weights": np.tile((1.0, 0, 0, 0), (3, 1)), "material": out.material("Speck")}
    out.mesh("Speck", [speck])
    for library, name, title in clips:
        out.clip(title, *convert(library, name))
    out.save(path)
