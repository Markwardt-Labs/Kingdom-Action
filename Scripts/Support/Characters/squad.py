"""What the soldiers who go down into the Vault with the hero have in common: the plain clothes of the king's last men, worn by each in his own way.

Supports build.py and is not run directly. Runs inside Blender.
"""
import math

import numpy as np

import garments as g
import surface
from surface import Noise, Piece, lerp, smoothstep, unit


def wrinkled(eye_lines=0.4, brow_lines=0.4, color="#7a3f28"):
    """A layer for the skin: lines across the forehead and at the corners of the eyes."""
    def paint(painter):
        x, y, eye = painter.ax, painter.y, painter.eye
        across, corner = np.zeros_like(x), np.zeros_like(x)
        for k, up in enumerate((0.40, 0.49, 0.58)):
            bend = eye[1] + up + 0.025 * np.sin(x * 7 + k) - 0.10 * x ** 2
            across = np.maximum(across, np.exp(-((y - bend) / 0.009) ** 2) * smoothstep(0.42 - 0.05 * k, 0.2, x))
        for slope in (0.30, 0.0, -0.34):
            far = x - (eye[0] + 0.17)
            corner = np.maximum(corner, np.exp(-((y - eye[1] - 0.01 - slope * far) / 0.007) ** 2) * smoothstep(0.0, 0.03, far) * smoothstep(0.15, 0.07, far))
        painter.tint(across * painter.front * brow_lines, color)
        painter.tint(corner * painter.front * eye_lines, color)
    return paint


def neckline(p, worn, color="#bda982"):
    """The hem around the neck and the slit of a shirt, and its laces."""
    p.trim(worn, width=0.014, thick=0.007, select=lambda l: np.abs(l["p"][:, 0]).mean() < 0.12 and l["p"][:, 1].mean() > p.y("bust"), material="linen", color=color)


def laces(p, color="#5a3a24", tails=0.07, low="neck-0.225", high="neck-0.095"):
    rows = np.linspace(0, 1, 5)
    line = np.array([[lerp(0.03, 0.012, t), lerp(p.y(high), p.y(low), t), 0.3] for t in rows])
    left = p.body.nearest(np.array([[q[0], q[1], p.body.outer((q[0], q[1], -0.05), (0, 0, 1)) - 0.05] for q in line]))[0]
    g.lacing(p, left + (0.008, 0, 0.012), left * (-1, 1, 1) + (-0.008, 0, 0.012), radius=0.0024, tails=tails, color=color)


def girdle(p, at="hip+0.088", width=0.044, thick=0.008, lift=0.014, color="#6b3a1e", metal="#b0a894", size=(0.052, 0.046, 0.0055), **looks):
    """The belt with its buckle."""
    b = g.belt(p, p.y(at), width=width, thick=thick, lift=lift, material="leather", color=color, **{"wear": 0.8, **looks})
    k = int(np.argmax(b.path[:, 2]))
    p.place(g.buckle(*size, color=metal), b.path[k], lift=thick * 0.25, snap=False, out=(0, 0, 1), w=b.path_w[k])
    return b


def boots(p, color="#6a4022", top=0.66, wrinkle=0.009, **more):
    return g.boots(p, **{**dict(top=top, offset=0.013, wrinkle=wrinkle, color=color, sole=0.018, heel_size=0.031, heel_tip=1.0, bulk=0.004), **more})


def neck_ring(p, front, back, reach, count=44, side=None, lift=0.0, width=1.0):
    """A closed line around the neck, on the shoulders: heights in front and behind over the neck joint, and how far it stands off the middle in front, at the sides and behind."""
    neck = p.joint["Neck"]
    a = np.linspace(0, 2 * math.pi, count, endpoint=False)
    turn = np.abs(np.degrees((a + math.pi) % (2 * math.pi) - math.pi))
    side = lerp(front, back, 0.6) if side is None else side
    y = neck[1] + np.interp(turn, [0, 90, 180], [front, side, back])
    r = np.interp(turn, [0, 90, 180], reach)
    d = np.stack([np.sin(a), a * 0, np.cos(a)], 1)
    q = np.stack([d[:, 0] * r * width, y, neck[2] + d[:, 2] * r], 1)
    # Nothing of it lies below the skin.
    near, normal, _ = p.body.nearest(q)
    deep = np.maximum(lift - ((q - near) * normal).sum(1), 0)
    q = q + normal * deep[:, None]
    for _ in range(4):
        q = (np.roll(q, 1, 0) + np.roll(q, -1, 0) + 2 * q) / 4
    return q, d


def scarf(p, color, ring, thick=0.020, wide=1.5, turns=3, seed=0, deep=1.0, around=20, tilt=0.0, **looks):
    """A cloth wound around the neck: a fat roll with folds that run along it. Deep makes the folds deeper, tilt leans the roll outward at its foot, in degrees."""
    path, out = ring
    n, m = len(path), around
    noise = Noise(seed + 30)
    t = unit(np.roll(path, -1, 0) - np.roll(path, 1, 0))
    out = unit(out - t * (out * t).sum(1, keepdims=True))
    up = unit(np.cross(t, out))
    up = up * np.sign(up[:, 1:2])
    c, k = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    out, up = out * c + up * k, up * c - out * k
    a = np.linspace(0, 2 * math.pi, m, endpoint=False)
    turn = np.linspace(0, 2 * math.pi, n, endpoint=False)
    A, T = np.meshgrid(a, turn)
    fold = np.sin(A * turns + T * 2 + seed) * 0.5 + np.sin(A * (turns * 2 + 1) - T * 3 + seed * 2.1) * 0.25
    lump = noise(np.stack([np.cos(T) * 2, np.sin(T) * 2, T * 0 + seed], -1).reshape(-1, 3)).reshape(T.shape)
    r = thick * (1 + 0.20 * deep * fold + 0.22 * lump)
    v = path[:, None] + out[:, None] * (np.cos(A) * r)[..., None] + up[:, None] * (np.sin(A) * r * wide)[..., None]
    f = surface.grid_faces(n, m, True)
    last = np.arange(m)
    f = np.concatenate([f, np.stack([(n - 1) * m + last, (n - 1) * m + (last + 1) % m, (last + 1) % m, last], 1)])
    w = np.repeat(p.body.nearest(path)[2], m, 0)
    piece = Piece(v.reshape(-1, 3), f, w, None, np.stack([np.repeat(turn / 6.2832, m), np.tile(a / 6.2832, n)], 1), surface="Cloth", **{**dict(material="linen", color=color, wear=0.4, dirt=0.8), **looks})
    if (piece.normals() * (piece.v - np.repeat(path, m, 0))).sum() < 0:
        piece.flip()
    return p.add(piece)


def end_of(p, name, start, down, width, bone="UpperChest", out=(0, 0, 1), joints=3, seed=0, color="#4d6b3a", torn=0.12, bow=0.02, tail=1.15, **more):
    """An end of a scarf that hangs over the chest and swings."""
    start, down, out = np.asarray(start, float), np.asarray(down, float), unit(out)
    line = [start]
    for t in (0.25, 0.5, 0.75, 1.0):
        q = start + down * t + out * bow * math.sin(t * math.pi)
        far = p.body.outer((q[0], q[1], p.spine(q[1])[2]), (0, 0, 1), 0.5) if out[2] > 0.3 else None
        if far is not None:
            q[2] = max(q[2], p.spine(q[1])[2] + far + 0.028)
        line.append(q)
    return g.flap(p, line, width, bone=bone, name=name, chain_joints=joints, columns=7, folds=0.007, torn=torn, up=out, seed=seed, tail=tail, material="linen", color=color, **more)


def patch(p, below, center, size=(0.05, 0.045), color="#8a7a5c", toward=(0, 0, 1), seed=0):
    """A patch sewn on a piece of clothing with coarse stitches."""
    body = surface.Body(below.v, below.f, below.w)
    toward = unit(toward)
    across = unit(np.cross((0, 1, 0), toward))
    up = np.cross(toward, across)
    r = np.random.default_rng(seed)
    n = 7
    u, v = np.meshgrid(np.linspace(-0.5, 0.5, n), np.linspace(-0.5, 0.5, n))
    flat = np.asarray(center, float) + across * (u * size[0])[..., None] + up * (v * size[1])[..., None] + across * r.uniform(-0.002, 0.002, (n, n, 1))
    spots, normals, w = body.nearest(flat.reshape(-1, 3))
    piece = Piece(spots + normals * 0.0035, surface.grid_faces(n, n), w, None, np.stack([u.ravel() + 0.5, v.ravel() + 0.5], 1), surface="Outfit", material="linen", color=color, wear=0.6, dirt=0.8)
    if (piece.normals() * normals).sum() < 0:
        piece.flip()
    p.add(piece)
    grid = (spots + normals * 0.004).reshape(n, n, 3)
    outs = normals.reshape(n, n, 3)
    edge = np.concatenate([grid[0, :-1], grid[:-1, -1], grid[-1, :0:-1], grid[:0:-1, 0]])
    away = np.concatenate([outs[0, :-1], outs[:-1, -1], outs[-1, :0:-1], outs[:0:-1, 0]])
    middle = edge.mean(0)
    weights = np.concatenate([w.reshape(n, n, -1)[0, :-1], w.reshape(n, n, -1)[:-1, -1], w.reshape(n, n, -1)[-1, :0:-1], w.reshape(n, n, -1)[:0:-1, 0]])
    for k in range(0, len(edge), 2):
        inward = unit(middle - edge[k])
        line = np.array([edge[k] - inward * 0.005, edge[k] + away[k] * 0.0022, edge[k] + inward * 0.006])
        p.add(surface.tube(line, 0.0013, 4, away[k], weights=np.tile(weights[k], (3, 1)), material="linen", color="#3a2a1c"))


# How they move.

def round_of(keys):
    """Keys that go round: the last pose is the first one again."""
    from act import Keys
    return Keys(keys, True)


def free(at, fingers, palm, pole=(0.7, -0.6, -0.4), grip=0.2, on="chest", **more):
    """The goal of the empty left hand: where the wrist is, where the fingers point and where the palm looks."""
    from gestures import hand
    return hand("Left", at, fingers, palm, pole=pole, grip=grip, on=on, **more)


# How far a sword leans in the fist, from the thumb toward the knuckles: while it is carried, while it is held up, and when arm and blade make one line in a blow.
aslant, held_up, outstretched = 38.0, 22.0, 42.0


def carried_low(f, along=(-0.06, -0.80, 0.60), out=0.10, ahead=0.02, straight=0.972, pole=(-0.5, 0.0, -1)):
    """The sword carried low on the move: Out and ahead say where the arm hangs, straight how far it is stretched."""
    from act import I
    from moves import leaning
    t, tall = f.who.t, f.who.tall
    upper, lower, hand = (t[I[f"Right{b}"]] for b in ("UpperArm", "LowerArm", "Hand"))
    long = (np.linalg.norm(lower - upper) + np.linalg.norm(hand - lower)) * straight
    along = unit(np.asarray(along, float))
    down = unit(np.array([-out, -1.0, ahead]))
    knuckles = unit(down - along * (down @ along))
    _, fingers = leaning(along, knuckles, aslant)
    wrist = np.asarray(upper) * (1, 1, 1) + down * long
    from moves import fist_offset
    fist = wrist + unit(fingers) * np.linalg.norm(fist_offset(f.who.sk, "Right")) * 0.95
    return dict(at=tuple(fist / tall), along=tuple(along), edge=tuple(knuckles), on="chest", right_pole=pole)


def hung(f, pose, side, out, ahead, bend, pole):
    """Where the wrist of an arm that hangs by its own weight is, and where its forearm points, both told on the chest. Out and ahead lean the line from shoulder to wrist away from straight down, bend is that of the elbow, all in degrees."""
    from act import I
    who = f.who
    D, root = who.solve({k: v for k, v in pose.items() if k not in ("shaft", "right", "left")})
    spots = who.spots(D, root)
    chest = D[I["UpperChest"]]
    upper, lower, hand = (I[f"{side}{b}"] for b in ("UpperArm", "LowerArm", "Hand"))
    shoulder = who.t[I["UpperChest"]] + chest.T @ (spots[upper] - spots[I["UpperChest"]])
    a, b = np.linalg.norm(who.t[lower] - who.t[upper]), np.linalg.norm(who.t[hand] - who.t[lower])
    s = 1 if side == "Left" else -1
    # Down is where gravity pulls, however far the chest leans, and ahead is where the chest looks.
    down, front = np.array([0, -1.0, 0]), chest[:, 2] * (1, 0, 1)
    front = unit(front)
    line = chest.T @ unit(down + np.cross((0, 1.0, 0), front) * s * math.tan(math.radians(out)) + front * math.tan(math.radians(ahead)))
    reach = math.sqrt(a * a + b * b + 2 * a * b * math.cos(math.radians(bend)))
    elbow, wrist, _ = who.bend(shoulder, shoulder + line * reach, np.asarray(pole, float), a, b)
    return wrist, unit(wrist - elbow)


def bent_arm(f, pose, side, upper, lower):
    """Where the wrist of an arm is, where its forearm points and the pole that holds its elbow there, all told on the chest. Upper and lower are how far each half of the arm leans to its own side and to the front from straight down, in degrees."""
    from act import I
    who = f.who
    D, root = who.solve({k: v for k, v in pose.items() if k not in ("shaft", "right", "left")})
    spots = who.spots(D, root)
    chest = D[I["UpperChest"]]
    joints = [I[f"{side}{b}"] for b in ("UpperArm", "LowerArm", "Hand")]
    shoulder = who.t[I["UpperChest"]] + chest.T @ (spots[joints[0]] - spots[I["UpperChest"]])
    out = np.cross((0, 1.0, 0), ahead_of(chest)) * (1 if side == "Left" else -1)
    ways = [chest.T @ unit(np.array([0, -1.0, 0]) * math.cos(math.radians(a)) * math.cos(math.radians(b)) + out * math.sin(math.radians(a)) * math.cos(math.radians(b)) + ahead_of(chest) * math.sin(math.radians(b))) for a, b in (upper, lower)]
    elbow = shoulder + ways[0] * np.linalg.norm(who.t[joints[1]] - who.t[joints[0]])
    wrist = elbow + ways[1] * np.linalg.norm(who.t[joints[2]] - who.t[joints[1]])
    return wrist, ways[1], tuple(unit(elbow - (shoulder + wrist) / 2)), chest


def ahead_of(chest):
    """Where a chest looks, along the ground."""
    return unit(chest[:, 2] * (1, 0, 1))


def resting_hand(f, pose, upper=(28, 0), lower=(6, 22), grip=0.35, turned=0.0):
    """The empty left hand at the end of a bent arm that stands off the body, straight on from the forearm. Turned rolls the palm from the thigh toward behind him."""
    wrist, fore, pole, chest = bent_arm(f, pose, "Left", upper, lower)
    r = math.radians(turned)
    front = chest.T @ (ahead_of(chest) * math.cos(r) - np.cross((0, 1.0, 0), ahead_of(chest)) * math.sin(r))
    return dict(at=tuple(wrist / f.who.tall), pole=pole, fingers=tuple(fore), thumb=tuple(unit(front - fore * (front @ fore))), grip=grip, on="chest")


def stood_easy(f, pose, out=7.0, ahead=1.0, bend=16.0, turned=8.0, slant=aslant, ease=4.0, pole=(-0.25, 0.0, -1)):
    """The sword at the side in an arm that hangs: the wrist stays straight and the point is low, ahead and turned out a little. Ease drops the point by bending the wrist that many degrees. The pose this is for has to lean the sword by the same slant."""
    from moves import fist, fist_offset, leaning
    wrist, fore = hung(f, pose, "Right", out, ahead, bend, pole)
    front = np.array([-math.sin(math.radians(turned)), 0.0, math.cos(math.radians(turned))])
    thumb = unit(front - fore * (front @ fore))
    thumb, fingers = leaning(thumb, fore, -ease)
    # The other way round than a fist leans: from where thumb and knuckles point to the shaft.
    c, s = math.cos(math.radians(slant)), math.sin(math.radians(slant))
    along, knuckles = thumb * c + fingers * s, fingers * c - thumb * s
    goal = fist(f.who, "Right", (0, 0, 0), thumb, fingers)
    spot = wrist / f.who.tall - np.asarray(goal["at"])
    return dict(at=tuple(spot), along=tuple(along), edge=tuple(knuckles), on="chest", right_pole=pole)


def hanging_hand(f, pose, out=8.0, ahead=1.0, bend=16.0, grip=0.42, pole=(0.3, 0.0, -1)):
    """The empty left hand at the end of an arm that hangs: straight on from the forearm, the palm toward the thigh."""
    wrist, fore = hung(f, pose, "Left", out, ahead, bend, pole)
    front = np.array([0.0, 0.0, 1.0])
    return dict(at=tuple(wrist / f.who.tall), pole=pole, fingers=tuple(fore), thumb=tuple(unit(front - fore * (front @ fore))), grip=grip, on="chest")


def talking(f, name, length, stand, marks, tune=None):
    """A loop of gestures around a stance. Marks are (time, what differs from the stance, how)."""
    from act import change
    stand = f.settled(stand)
    keys = [(0, stand, "flow")] + [(t, change(stand, **more), how) for t, more, how in marks] + [(length, stand, "flow")]
    f.add(name, length, round_of(keys), tune=tune)


def on_a_log(f, top=0.44, behind=0.17):
    """Sit: on a log of a certain height, the soles on the ground and the hands resting on his thighs. His hips are that far behind the middle of the clip that the game has them over the middle of the log. All in meters as he stands in the game."""
    import rig
    from act import I, breathe, change
    from fights import nudge
    from gestures import hand
    from moves import wave

    share = lambda meters: meters / f.height
    foot = lambda s: dict(at=(share(0.135 * s), share(0.29)), yaw=13 * s, pole=(0.28 * s, 0, 1))
    sit = change(f.rest, hips=(0.0, share(-0.40), share(-behind)), turn=(0, -6, 0), spine=(0, 13, 0), look=(0, 3, 0), shoulders=(-3, -3), left_foot=foot(1), right_foot=foot(-1))

    # Down or up until what he sits on is exactly as high as the log: only the skin over it counts, not the thighs that reach out in front.
    order, w, local = f.cloud("seat", 2400)
    for _ in range(3):
        D, root = f.who.solve(sit)
        spots, turns = f.who.spots(D, root), np.stack(D[:len(rig.names)])
        placed = ((np.einsum("nkij,nkj->nki", turns[order], local) + spots[order]) * w[..., None]).sum(1)
        low = placed[placed[:, 2] < root[2] + share(0.10) * f.who.tall][:, 1].min()
        x, y, z = sit["hips"]
        sit = change(sit, hips=(x, y - low / f.who.tall + share(top), z))

    D, root = f.who.solve(sit)
    spots = f.who.spots(D, root)
    for side, s in (("Left", 1), ("Right", -1)):
        hip, knee = spots[I[f"{side}UpperLeg"]], spots[I[f"{side}LowerLeg"]]
        wrist = (hip + (knee - hip) * 0.46) / f.who.tall + (0, share(0.13), 0)
        sit[side.lower()] = hand(side, tuple(wrist), (-0.20 * s, -0.20, 0.96), (0, -1, 0.15), pole=(0.35 * s, -0.2, -0.95), grip=0.2, on="world", point=0.0, thumb_grip=1.0)
        sit = f.touching(sit, "legs", side, toward=(0, -1, 0), deep=0.002, grips=(0.02, 0.4))

    def easy(t, q):
        q = breathe(q, t, 4.0, 1.1)
        return nudge(q, spine=(0.8 * wave(t, 8.0), 0, 0), look=(3 * wave(t, 8.0, 0.1), 1.5 * wave(t, 8.0, 0.35), 1.2 * wave(t, 8.0)))
    f.add("Sit", 8.0, sit, tune=easy)
