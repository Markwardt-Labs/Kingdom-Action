"""Things that leave the hand: a vial thrown up and caught, a harpoon on its line, a coin. The game plays nothing but the turns of bones,
so each of them hangs on two long bones that lie folded over each other, like an arm nobody sees, and that carry it wherever it has to be.

Supports build.py and is not run directly.
"""
import math

import numpy as np

import glb
import rig
from surface import unit


def carrier(p, name, parent, spot, length=1.2, way=(1, 0, 0)):
    """The bones for one thing that rests at a place of its parent (on the body as shaped). Whatever is bound to the bone of that name can go twice the length away. Way is where the folded bones point, best across the flight."""
    spot = np.asarray(spot, float)
    p.sk.add(f"{name}A", parent, spot)
    p.sk.add(f"{name}B", f"{name}A", spot + unit(way) * length)
    p.sk.add(name, f"{name}B", spot)
    return name


def swing(a, b):
    """The shortest turn that takes one direction to another."""
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), float(a @ b)
    if c < -0.9999:
        side = unit(np.cross(a, (0.3, 0.9, 0.2)))
        return 2 * np.outer(side, side) - np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def turned_about(axis, degrees):
    x, y, z = unit(np.asarray(axis, float))
    a = math.radians(degrees)
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k


def fly(clips, clip, name, way):
    """Lays the flight of a thing into a clip that has been made. Way is a function of the time and of a function that tells the place and the turn of any bone at that moment
    ("rest" for where the thing rests); it returns the place in meters and the turn, or None while the thing rests."""
    sk = clips.person.sk
    i = next((k for k, made in enumerate(clips.made) if made[0] == clip), None)
    if i is None:
        return
    _, times, quats, roots, bones = clips.made[i]
    local = sk.local_rest()
    a, b, c = (sk.names.index(n) for n in (f"{name}A", f"{name}B", name))
    arm = local[b][0]
    column = {bone: k for k, bone in enumerate(bones)}
    rows = []
    for f, time in enumerate(times):
        known = {}

        def total(bone):
            if bone not in known:
                t, r = local[bone]
                r = rig.quat_matrix(quats[f, column[bone]]) if bone in column else r
                parent = sk.parents[bone]
                if parent < 0:
                    known[bone] = (roots[f] * sk.hip_height, r)
                else:
                    q, turn = total(parent)
                    known[bone] = (q + turn @ t, turn @ r)
            return known[bone]

        base, still = total(a)
        at = lambda n: (base, still) if n == "rest" else total(sk.names.index(n))
        goal = way(float(time), at)
        spot, turn = (base, still) if goal is None else goal
        turn = still if turn is None else turn
        half = (np.asarray(spot, float) - base) / 2
        long = np.linalg.norm(arm)
        far = np.linalg.norm(half)
        if far > long * 0.999:
            half, far = half * (long * 0.999 / far), long * 0.999
        rest = still @ arm
        across = rest - (half * (rest @ half) / far ** 2 if far > 1e-6 else 0)
        up = unit(across) * math.sqrt(max(long ** 2 - far ** 2, 0))
        first, second = swing(rest, half + up) @ still, swing(rest, up - half) @ still
        above = total(sk.parents[a])[1]
        rows.append(np.stack([above.T @ first, first.T @ second, second.T @ turn]))
    more = glb.matrices_to_quats(np.stack(rows))
    clips.made[i] = (clip, times, np.concatenate([quats, more], 1), roots, list(bones) + [a, b, c])


def thrown(start, end, share, high=0.0):
    """A place on the way of something thrown, with a height of the arc above the straight line."""
    start, end = np.asarray(start, float), np.asarray(end, float)
    return start + (end - start) * share + np.array([0, 4 * high * share * (1 - share), 0])


def settle(clips, *names):
    """Keeps these things where they rest in every clip that does not move them, whatever was played before. Comes after all flights."""
    sk = clips.person.sk
    local = sk.local_rest()
    for i, (clip, times, quats, roots, bones) in enumerate(clips.made):
        more = [sk.names.index(n + end) for n in names for end in ("A", "B", "")]
        more = [b for b in more if b not in bones]
        if more:
            still = glb.matrices_to_quats(np.stack([[local[b][1] for b in more]] * len(times)))
            clips.made[i] = (clip, times, np.concatenate([quats, still], 1), roots, list(bones) + more)


def blended(a, b, share):
    """A turn between two others."""
    p, q = rig.matrix_quat(a), rig.matrix_quat(b)
    q = q if p @ q > 0 else -q
    return rig.quat_matrix(unit(p * (1 - share) + q * share))
