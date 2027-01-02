"""Makes the clips a character has for itself: poses set by hand goals and foot goals, solved on its own skeleton, and clips of the libraries with changes laid over them.

Supports build.py and is not run directly. Lengths are shares of the body's height (0.5 is about the hips, 0.82 the shoulders, 1 the top of the head),
X is the character's left, Z is ahead, angles are degrees. A pose is a dictionary:

    hips    (x, y, z) from where they stand in rest, turn (yaw, pitch, roll): yaw to the left, pitch forward, roll to the character's left side
    spine   (yaw, pitch, roll) on top of the hips, spread over three joints
    look    (yaw, pitch, roll) of the head in the world, or relative to the chest with look_on="chest"
    left, right   hands: at (x, y, z), pole (where the elbow points), thumb and fingers (directions), grip 0 to 1, on "chest", "hips", "head" or "world";
            a hand on the chest can say with hips or head (0 to 1) how far it goes with those instead, which moves smoothly from one to the other
    left_foot, right_foot   at (x, z), lift, yaw, pitch (heel up is positive), pole (where the knee points), toes (the pitch of the toes, for feet that do not stand)
    weapon_r, weapon_l   (yaw, pitch, roll) of what is held, in the hand's own space
    slant   degrees that what the right hand holds leans forward in the fist, from the thumb toward the knuckles, as a sword does that lies across the palm
    shoulders   (left, right) degrees they are raised
"""
import math

import numpy as np

import glb
import rig
from surface import lerp, smoothstep, unit

R = rig.rest
I = rig.index


def rotation(yaw=0.0, pitch=0.0, roll=0.0):
    """Yaw to the left, then pitch forward, then roll toward the left side."""
    y, p, r = np.radians([yaw, pitch, roll])
    a = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    b = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    c = np.array([[math.cos(-r), -math.sin(-r), 0], [math.sin(-r), math.cos(-r), 0], [0, 0, 1]])
    return a @ b @ c


def part(m, share):
    """A share of a rotation."""
    q = rig.matrix_quat(m)
    if q[3] < 0:
        q = -q
    a = 2 * math.acos(min(q[3], 1))
    s = math.sqrt(max(1 - q[3] ** 2, 1e-12))
    axis = q[:3] / s
    half = a * share / 2
    return rig.quat_matrix(np.array([*(axis * math.sin(half)), math.cos(half)]))


def frame_map(a0, b0, a1, b1):
    """The rotation that takes direction a0 to a1 and turns b0 as near to b1 as it can."""
    def basis(a, b):
        a = unit(a)
        b = np.asarray(b, float) - a * (np.asarray(b, float) @ a)
        if np.linalg.norm(b) < 1e-5:
            b = np.cross(a, (0.31, 0.87, 0.12))
        b = unit(b)
        return np.stack([a, b, np.cross(a, b)], 1)
    return basis(a1, b1) @ basis(a0, b0).T


class Actor:
    """Solves poses on one skeleton."""

    def __init__(self, person, libraries):
        self.sk = person.sk
        self.libraries = libraries
        self.aslant = getattr(person, "aslant", 0.0)
        # How many degrees a shoulder rises with an arm that is raised.
        self.rise = getattr(person, "rise", 14.0)
        self.t = person.sk.t
        self.tall = person.sk.t[I["Head"]][1] / 0.885
        # The fist and the loose hand are taken from the library.
        library = self.library_of("Sword_Idle")
        r, _ = library.pose("Sword_Idle", 0.1)
        self.fist = self.finger_turns(library, r)
        self.floor = {s: self.t[I[f"{s}Foot"]].copy() for s in ("Left", "Right")}

    def library_of(self, clip):
        return next(x for x in self.libraries if clip in x.clips)

    def finger_turns(self, library, r):
        turned = np.stack([r[i] @ library.t_rotations[i].T for i in range(len(rig.names))])
        out = {}
        for i, n in enumerate(rig.names):
            if any(f in n for f in ("Thumb", "Index", "Middle", "Ring", "Little")):
                p = rig.parents[i]
                out[n] = turned[p].T @ turned[i]
        return out

    def rest_pose(self):
        """Standing still with hanging arms."""
        hand = lambda s: dict(at=(0.150 * s, 0.475, 0.03), pole=(0.35 * s, 0, -1), grip=0.3, on="chest", thumb=(-0.25 * s, 0, 1), fingers=(0.05 * s, -1, 0.1))
        foot = lambda s: dict(at=(0.055 * s, 0.0), yaw=8 * s)
        return dict(hips=(0, 0, 0), turn=(0, 0, 0), spine=(0, 0, 0), look=(0, 0, 0), left=hand(1), right=hand(-1), left_foot=foot(1), right_foot=foot(-1), shoulders=(0, 0), weapon_r=(0, 0, 0), weapon_l=(0, 0, 0))

    def solve(self, pose, base=None):
        """World turns (from the T pose) of all bones and the place of the hips, in meters. Base is a pose from a library clip that everything not given in the pose is taken from."""
        n = len(rig.names)
        D = [np.eye(3)] * n if base is None else list(base[0])
        P = np.zeros((n, 3))
        H = self.tall
        given = pose.keys()
        if base is None or "turn" in given or "hips" in given:
            hips = np.asarray(pose.get("hips", (0, 0, 0)), float) * H
            turn = rotation(*pose.get("turn", (0, 0, 0)))
            if base is not None:
                feet = {s: self.place(D, base[1], f"{s}Foot") for s in ("Left", "Right")}
                if "line" in given:
                    # The feet are set closer to one line, or further apart.
                    for foot in feet.values():
                        foot[0] *= pose["line"]
                old = D[0]
                root = base[1] + hips
                change = turn
                for i in range(n):
                    if not rig.names[i].endswith(("Leg", "Foot", "Toes")):
                        D[i] = change @ D[i]
                D[0] = change @ old
            else:
                root = self.t[0] + hips
                D[0] = turn
        else:
            root = base[1]
        if base is None or "spine" in given:
            s = rotation(*pose.get("spine", (0, 0, 0)))
            before = [D[I[b]] for b in ("Spine", "Chest", "UpperChest")] if base is not None else None
            for k, b in enumerate(("Spine", "Chest", "UpperChest")):
                share = part(s, (0.3, 0.65, 1.0)[k])
                if base is None:
                    D[I[b]] = D[0] @ share
                else:
                    D[I[b]] = D[0] @ share @ D[0].T @ before[k]
            if base is not None:
                turn_by = D[I["UpperChest"]] @ before[2].T
                for i in range(n):
                    if any(w in rig.names[i] for w in ("Shoulder", "Arm", "Hand", "Neck", "Head", "Thumb", "Index", "Middle", "Ring", "Little")):
                        D[i] = turn_by @ D[i]
        chest = D[I["UpperChest"]]
        if base is None or "look" in given:
            look = rotation(*pose.get("look", (0, 0, 0)))
            if pose.get("look_on") == "chest":
                look = chest @ look
            D[I["Head"]] = look
            D[I["Neck"]] = chest @ part(chest.T @ look, 0.45)
        for k, (side, s) in enumerate((("Left", 1), ("Right", -1))):
            goal = pose.get(side.lower())
            if goal is None and base is not None:
                continue
            goal = goal or self.rest_pose()[side.lower()]
            lift = pose.get("shoulders", (0, 0))[k]
            at = np.asarray(goal["at"], float) * H
            # Where the goal lies once the body has moved.
            spots = self.spots(D, root)
            bend, start, around = self.space(D, spots, goal)
            target = bend @ at + start
            high = (target - spots[I[f"{side}UpperArm"]]) @ (0, 1, 0) / (0.35 * H)
            D[I[f"{side}Shoulder"]] = chest @ rotation(0, 0, -(lift + self.rise * max(high, 0)) * s)
            spots = self.spots(D, root)
            self.reach(D, side, s, spots[I[f"{side}UpperArm"]], target, around @ unit(np.asarray(goal.get("pole", (0.35 * s, -0.3, -1)), float)), goal, around)
            grip = goal.get("grip", 0.3)
            for name, turn in self.fist.items():
                if name.startswith(side):
                    i = I[name]
                    amount = grip * goal.get("thumb_grip", 1.0) if "Thumb" in name else grip
                    if "point" in goal and "Index" in name:
                        amount = lerp(amount, 0.05, goal["point"])
                    D[i] = D[rig.parents[i]] @ part(turn, amount)
        for side, s in (("Left", 1), ("Right", -1)):
            goal = pose.get(f"{side.lower()}_foot")
            if goal is None and base is not None:
                if "turn" in given or "hips" in given:
                    self.step(D, side, self.spots(D, root)[I[f"{side}UpperLeg"]], feet[side], D[I[f"{side}Foot"]], D[I[f"{side}Toes"]], self.knee(base, side, pose.get("knees", 0.0)))
                continue
            goal = goal or self.rest_pose()[f"{side.lower()}_foot"]
            foot, toes = self.t[I[f"{side}Foot"]], self.t[I[f"{side}Toes"]]
            flat = rotation(goal.get("yaw", 0), 0, 0)
            pitch = goal.get("pitch", 0)
            turned = flat @ rotation(0, pitch, goal.get("roll", 0))
            at = np.array([goal["at"][0] * H, foot[1], goal["at"][1] * H])
            if pitch > 0:
                # The heel rises, the ball of the foot stays.
                ankle = at + flat @ (toes - foot) - turned @ (toes - foot)
            else:
                heel = np.array([0, -foot[1], -0.03])
                ankle = at + flat @ heel - turned @ heel
            ankle[1] += goal.get("lift", 0) * H
            pole = goal.get("pole", (0.12 * s, 0, 1))
            toe = flat @ rotation(0, goal["toes"], goal.get("roll", 0)) if "toes" in goal else flat if pitch > 0 else turned
            self.step(D, side, self.spots(D, root)[I[f"{side}UpperLeg"]], ankle, turned, toe, flat @ unit(np.asarray(pole, float)))
        return D, root

    def space(self, D, spots, goal):
        """The space the place of a hand is told in: what turns it, where it starts, and how directions are turned in it."""
        on = goal.get("on", "chest")
        if on == "world":
            return np.eye(3), np.zeros(3), np.eye(3)
        shares = {on: 1.0}
        if on == "chest":
            hips, head = float(np.clip(goal.get("hips", 0.0), 0, 1)), float(np.clip(goal.get("head", 0.0), 0, 1))
            shares = {"chest": 1 - hips - head, "hips": hips, "head": head}
        bend, start, around = np.zeros((3, 3)), np.zeros(3), None
        for name, share in shares.items():
            if abs(share) < 1e-6:
                continue
            i = I[{"chest": "UpperChest", "hips": "Hips", "head": "Head"}[name]]
            bend = bend + share * D[i]
            start = start + share * (spots[i] - D[i] @ self.t[i])
            around = D[i] if around is None else around @ part(around.T @ D[i], share)
        return bend, start, around

    def spots(self, D, root):
        P = np.zeros((len(rig.names), 3))
        P[0] = root
        for i, p in enumerate(rig.parents):
            if p >= 0:
                P[i] = P[p] + D[p] @ (self.t[i] - self.t[p])
        return P

    def place(self, D, root, bone):
        return self.spots(D, root)[I[bone]]

    def knee(self, base, side, ahead=0.0):
        """Where a knee of a library clip points. Ahead (meters) holds the knees of nearly straight legs forward."""
        P = self.spots(base[0], base[1])
        a, b, c = (P[I[f"{side}{x}"]] for x in ("UpperLeg", "LowerLeg", "Foot"))
        d = b - (a + c) / 2 + np.array([0, 0, ahead])
        return unit(d) if np.linalg.norm(d) > 0.004 else np.array([0, 0, 1.0])

    def bend(self, start, target, pole, a, b):
        """Where the elbow or the knee goes."""
        way = target - start
        far = np.linalg.norm(way)
        reach = min(max(far, abs(a - b) * 1.02 + 1e-4), (a + b) * 0.9985)
        d = way / max(far, 1e-9)
        x = (a * a - b * b + reach * reach) / (2 * reach)
        h = math.sqrt(max(a * a - x * x, 0))
        side = pole - d * (pole @ d)
        side = unit(side) if np.linalg.norm(side) > 1e-5 else unit(np.cross(d, (0.3, 0.2, 0.9)))
        return start + d * x + side * h, start + d * reach, side

    def reach(self, D, side, s, start, target, pole, goal, around):
        upper, lower, hand = I[f"{side}UpperArm"], I[f"{side}LowerArm"], I[f"{side}Hand"]
        a, b = np.linalg.norm(self.t[lower] - self.t[upper]), np.linalg.norm(self.t[hand] - self.t[lower])
        elbow, wrist, out = self.bend(start, target, pole, a, b)
        along = np.array([s, 0, 0.0])
        ahead = np.array([0, 0, 1.0])
        # In the T pose the elbow points back, the forearm bends forward.
        D[upper] = frame_map(self.t[lower] - self.t[upper], ahead, elbow - start, -out)
        fore = unit(wrist - elbow)
        plain = frame_map(self.t[hand] - self.t[lower], ahead, fore, -out)
        fingers = around @ unit(np.asarray(goal["fingers"], float)) if goal.get("fingers") is not None else fore
        if goal.get("thumb") is not None:
            turned = frame_map(along, ahead, fingers, around @ unit(np.asarray(goal["thumb"], float)))
            if goal.get("lead") == "thumb":
                turned = frame_map(ahead, along, around @ unit(np.asarray(goal["thumb"], float)), fingers)
        else:
            turned = frame_map(along, plain @ ahead * 0 + ahead, fingers, plain @ ahead)
        # A part of the twist of the hand is already in the forearm.
        x, y = plain @ ahead, turned @ ahead
        y = y - fore * (y @ fore)
        if np.linalg.norm(y) > 0.05:
            y = unit(y)
            x = unit(x - fore * (x @ fore))
            angle = math.atan2(np.cross(x, y) @ fore, x @ y)
            k = np.array([[0, -fore[2], fore[1]], [fore[2], 0, -fore[0]], [-fore[1], fore[0], 0]])
            w = angle * 0.55
            plain = (np.eye(3) + math.sin(w) * k + (1 - math.cos(w)) * k @ k) @ plain
        D[lower] = plain
        D[hand] = turned

    def step(self, D, side, start, ankle, foot, toes, pole):
        upper, lower = I[f"{side}UpperLeg"], I[f"{side}LowerLeg"]
        a, b = np.linalg.norm(self.t[lower] - self.t[upper]), np.linalg.norm(self.t[I[f"{side}Foot"]] - self.t[lower])
        knee, end, out = self.bend(start, ankle, pole, a, b)
        ahead = np.array([0, 0, 1.0])
        D[upper] = frame_map(self.t[lower] - self.t[upper], ahead, knee - start, out)
        D[lower] = frame_map(self.t[I[f"{side}Foot"]] - self.t[lower], ahead, end - knee, out)
        D[I[f"{side}Foot"]], D[I[f"{side}Toes"]] = foot, toes

    def base(self, clip, time):
        """A moment of a library clip as turns from the T pose and the place of the hips on this body."""
        r, p = self.library_pose(clip, time)
        return r, p

    def library_pose(self, clip, time):
        library, name = self.library_of(clip), clip
        r, p = library.pose(name, time)
        turned = [r[i] @ library.t_rotations[i].T for i in range(len(rig.names))]
        height = library.t_positions[0][1]
        root = (p[0] - library.t_positions[0]) / height * self.sk.hip_height + self.t[0]
        return turned, root


def mix(a, b, t):
    """Between two poses."""
    out = {}
    for k in a.keys() | b.keys():
        x, y = a.get(k), b.get(k)
        if x is None or y is None:
            out[k] = x if y is None else y
        elif isinstance(x, dict):
            out[k] = mix(x, y, t)
        elif isinstance(x, str):
            out[k] = x if t < 0.5 else y
        else:
            out[k] = tuple(np.asarray(x, float) * (1 - t) + np.asarray(y, float) * t) if np.ndim(x) else x * (1 - t) + y * t
    return out


def change(pose, **more):
    """A pose with some of it changed; hands and feet can be changed in part."""
    out = {k: dict(v) if isinstance(v, dict) else v for k, v in pose.items()}
    for k, v in more.items():
        out[k] = {**out.get(k, {}), **v} if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def flatten(pose, path=()):
    out = {}
    for k, v in pose.items():
        if isinstance(v, dict):
            out.update(flatten(v, path + (k,)))
        elif not isinstance(v, str):
            out[path + (k,)] = np.atleast_1d(np.asarray(v, float))
    return out


class Keys:
    """Poses at times with smooth ways between them. Each key is (time, pose) or (time, pose, "hold" / "snap" / "flow"):
    flow passes through, hold comes to rest there, snap arrives fast and stops hard."""

    def __init__(self, keys, loop=False):
        self.keys = [k if len(k) == 3 else (*k, "hold") for k in keys]
        self.loop = loop
        self.length = self.keys[-1][0]
        self.flat = [flatten(k[1]) for k in self.keys]

    def __call__(self, time):
        k = self.keys
        if time <= k[0][0]:
            return k[0][1]
        for i in range(len(k) - 1):
            if time <= k[i + 1][0]:
                break
        a, b = k[i], k[i + 1]
        h = b[0] - a[0]
        t = (time - a[0]) / h
        out = mix(a[1], b[1], 0.0 if t < 0.5 else 1.0)
        fa, fb = self.flat[i], self.flat[i + 1]

        def slope(j, name):
            if k[j][2] != "flow":
                return 0.0
            before, after = j - 1, j + 1
            if self.loop:
                if before < 0:
                    before = len(k) - 2
                if after >= len(k):
                    after = 1
            if before < 0 or after >= len(k) or name not in self.flat[before] or name not in self.flat[after]:
                return 0.0
            span = (k[j][0] - k[before][0]) % self.length if self.loop else k[j][0] - k[before][0]
            next_span = (k[after][0] - k[j][0]) % self.length if self.loop else k[after][0] - k[j][0]
            return (self.flat[after][name] - self.flat[before][name]) / max(span + next_span, 1e-6)

        if b[2] == "snap":
            t = t ** 2.2
        for name in fa.keys() & fb.keys():
            p0, p1 = fa[name], fb[name]
            m0, m1 = (np.asarray(slope(i, name)) * h, np.asarray(slope(i + 1, name)) * h) if b[2] != "snap" else (0.0, (p1 - p0) * 2)
            t2, t3 = t * t, t * t * t
            v = (2 * t3 - 3 * t2 + 1) * p0 + (t3 - 2 * t2 + t) * m0 + (-2 * t3 + 3 * t2) * p1 + (t3 - t2) * m1 if b[2] != "snap" else p0 + (p1 - p0) * t
            target = out
            for key in name[:-1]:
                target = target[key]
            target[name[-1]] = tuple(v) if len(v) > 1 else float(v[0])
        return out


class Clips:
    """The clips of one character, written into its file."""

    def __init__(self, person, libraries, rate=30):
        self.actor, self.rate, self.made = Actor(person, libraries), rate, []
        self.person = person

    def add(self, name, length, pose, base=None, base_time=None, tune=None):
        """Pose is a pose, Keys or a function of time. Base is a library clip played below it; tune changes a pose by time."""
        sk = self.person.sk
        frames = max(int(round(length * self.rate)), 1) + 1
        times = np.arange(frames) / self.rate
        count = len(rig.names)
        # A person may name further bones that a pose turns, such as the limbs of a bow.
        held = [n for n in ("WeaponR", "WeaponL", *getattr(self.person, "moving", ())) if n in sk.names]
        rotations, roots, hands, solved = [], [], [], []
        for time in times:
            now = pose(time) if callable(pose) else pose
            if tune:
                now = tune(time, now) or now
            below = None
            if base:
                at = base_time(time) if base_time else time
                below = self.actor.library_pose(base, at)
            solved.append((now, below))
        for now, D, root in self.cleared(solved):
            G = [D[i] @ R[i] for i in range(count)]
            rotations.append(np.stack([G[i] if p < 0 else G[p].T @ G[i] for i, p in enumerate(rig.parents)]))
            roots.append(root / sk.hip_height)
            row = []
            for h in held:
                i = sk.names.index(h)
                rest = sk.rest[sk.parents[i]].T @ sk.rest[i]
                turn = now.get("weapon_r" if h == "WeaponR" else "weapon_l", (0, 0, 0)) if h.startswith("Weapon") else now.get("moving", {}).get(h, (0, 0, 0))
                if h == "WeaponR" and "slant" in now:
                    rest = rest @ rotation(0, now["slant"] - getattr(self.person, "aslant", 0.0), 0)
                row.append(rest @ rotation(*turn))
            hands.append(np.stack(row) if row else np.zeros((0, 3, 3)))
        rotations = np.stack(rotations)
        if held:
            rotations = np.concatenate([rotations, np.stack(hands)], 1)
        bones = list(range(count)) + [sk.names.index(h) for h in held]
        self.made.append((name, times, glb.matrices_to_quats(rotations), np.stack(roots), bones))
        return self

    def cleared(self, moments):
        """Solves the poses of a clip, given with what lies below each, and keeps the arms out of a bust. Where swinging the elbows is not enough the hands move a few centimeters away from it, both of them when they hold the same thing."""
        actor = self.actor
        moved = np.zeros((len(moments), 2, 3))
        for turn in range(6):
            out = []
            for (now, below), (left, right) in zip(moments, moved):
                shaft = now.get("shaft") or {}
                if shaft.get("left") is not None and now.get("clasp", 1.0) > 0.5:
                    left = right = left + right
                more = {}
                for side, by in (("left", left), ("right", right)):
                    if side in now and np.abs(by).max() > 1e-5:
                        # The way is told on the chest, the place of the hand wherever the pose tells it.
                        D, root = actor.solve(now, below)
                        bend, _, _ = actor.space(D, actor.spots(D, root), now[side])
                        more[side] = dict(at=tuple(np.asarray(now[side]["at"], float) + np.linalg.inv(bend) @ D[I["UpperChest"]] @ by / actor.tall))
                out.append((now, *actor.solve(change(now, **more) if more else now, below)))
            if "Jiggle_BustLeft" not in self.person.sk.names:
                return out
            left = self.clear_bust([D for _, D, _ in out], [root for _, _, root in out])
            if turn == 5 or np.linalg.norm(left, axis=2).max() < 0.002:
                return out
            soft = np.pad(left, ((6, 6), (0, 0), (0, 0)), mode="edge")
            kernel = np.exp(-np.linspace(-1.7, 1.7, 13) ** 2)
            # The hand keeps its way, it only goes a little around.
            moved += np.stack([[np.convolve(soft[:, a, b], kernel / kernel.sum() * 1.4, mode="valid") for b in range(3)] for a in range(2)]).transpose(2, 0, 1)
            size = np.linalg.norm(moved, axis=2, keepdims=True)
            moved *= np.minimum(1, 0.07 / np.maximum(size, 1e-9))

    def clear_bust(self, turns, roots, slack=0.008):
        """Swings the elbows around the line from the shoulder to the wrist wherever an arm would go into the bust, as far as needed and no faster than it can be done well. The hands stay where they are. Gives back how far each of them (left, right) would have to move, on the chest, for what is left."""
        sk, actor = self.person.sk, self.actor
        rest = np.zeros((len(turns), 2, 3))
        ball, chest = getattr(self.person, "bust_ball", 0.060), I["UpperChest"]
        middles = [sk.t[sk.names.index(f"Jiggle_Bust{s}")] + (-0.007 * k, -0.006, 0.042) - actor.t[chest] for s, k in (("Left", 1), ("Right", -1))]
        angles = np.radians(np.arange(-80, 81, 4))
        zero = len(angles) // 2

        def gap(m, a, b):
            d = b - a
            return np.linalg.norm(m - a - d * np.clip(((m - a) * d).sum(-1, keepdims=True) / np.maximum((d * d).sum(-1, keepdims=True), 1e-9), 0, 1), axis=-1)

        for side in ("Left", "Right"):
            upper, lower, hand = (I[f"{side}{x}"] for x in ("UpperArm", "LowerArm", "Hand"))
            deep, lines = np.zeros((len(turns), len(angles))), []
            for f, (D, root) in enumerate(zip(turns, roots)):
                P = actor.spots(D, root)
                line = unit(P[hand] - P[upper])
                lines.append(line)
                elbow = P[lower] - P[upper]
                flat = elbow - line * (elbow @ line)
                c, s = np.cos(angles)[:, None], np.sin(angles)[:, None]
                elbows = P[upper] + line * (elbow @ line) + flat * c + np.cross(line, flat) * s
                for middle in middles:
                    m = P[chest] + D[chest] @ middle
                    start = P[upper] * 0.6 + elbows * 0.4
                    deep[f] = np.maximum(deep[f], np.maximum(ball + 0.042 - gap(m, start, elbows), ball + 0.040 - gap(m, elbows, np.broadcast_to(P[hand], elbows.shape))))
            if deep[:, zero].max() <= slack:
                self.left_over(turns, roots, side, ball, middles, slack, rest)
                continue
            # The cheapest way through all frames: out of the bust first, then little turning, and none of it sudden.
            price = (np.maximum(deep - slack, 0) * 100) ** 2 * 6 + np.degrees(angles) ** 2 * 0.0006
            turn = (np.degrees(angles)[:, None] - np.degrees(angles)[None]) ** 2 * 0.012
            total, came = price[0], []
            for row in price[1:]:
                ways = total[None] + turn
                came.append(ways.argmin(1))
                total = ways.min(1) + row
            path = [int(total.argmin())]
            for back in reversed(came):
                path.append(int(back[path[-1]]))
            way = np.pad(angles[np.array(path[::-1])], 4, mode="edge")
            way = np.convolve(way, np.array([1, 4, 8, 11, 12, 11, 8, 4, 1]) / 60, mode="valid")
            for D, line, angle in zip(turns, lines, way):
                x, y, z = line
                k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
                swing = np.eye(3) + math.sin(angle) * k + (1 - math.cos(angle)) * k @ k
                D[upper], D[lower] = swing @ D[upper], swing @ D[lower]
            self.left_over(turns, roots, side, ball, middles, slack, rest)
        return rest

    def left_over(self, turns, roots, side, ball, middles, slack, rest):
        """Notes how far a hand would have to move for its arm to be out of the bust."""
        actor, chest, s = self.actor, I["UpperChest"], 1 if side == "Left" else -1
        for f, (D, root) in enumerate(zip(turns, roots)):
            P = actor.spots(D, root)
            a, b, c = (P[I[f"{side}{x}"]] for x in ("UpperArm", "LowerArm", "Hand"))
            palm = c + D[I[f"{side}Hand"]] @ (0.085 * s, 0, 0)
            for middle in middles:
                m = P[chest] + D[chest] @ middle
                for start, end, thick, near, far in ((a * 0.6 + b * 0.4, b, 0.042, 0.2, 0.5), (b, c, 0.040, 0.5, 1.0), (c, palm, 0.032, 1.0, 1.0)):
                    d = end - start
                    t = float(np.clip((m - start) @ d / max(d @ d, 1e-9), 0, 1))
                    way = start + d * t - m
                    deep = ball + thick - np.linalg.norm(way) - slack
                    if deep > 0:
                        push = D[chest].T @ unit(way) * min(deep / (near + (far - near) * t), 0.04)
                        i = 0 if s > 0 else 1
                        if np.linalg.norm(push) > np.linalg.norm(rest[f, i]):
                            rest[f, i] = push

    def moment(self, name, time):
        """How far each bone has turned since the body was shaped, and where its joint is, at a moment of a clip that was made."""
        times, rotations, roots = next(m[1:4] for m in self.made if m[0] == name)
        frame, sk, turned = int(np.argmin(np.abs(times - time))), self.person.sk, []
        for i, p in enumerate(rig.parents):
            own = rig.quat_matrix(rotations[frame][i])
            turned.append(own if p < 0 else turned[p] @ own)
        return np.stack([m @ sk.shaped_rotation(i).T for i, m in enumerate(turned)]), sk.pose(turned, roots[frame] * sk.hip_height)

    def write(self, out):
        for name, times, rotations, roots, bones in self.made:
            out.clip(name, times, rotations, roots, bones=bones)


def breathe(pose, time, length=4.0, amount=1.0, sway=0.0):
    """A standing body is never quite still: the chest rises, the weight shifts a little."""
    a = 2 * math.pi * time / length
    s = pose.get("spine", (0, 0, 0))
    h = pose.get("hips", (0, 0, 0))
    l = pose.get("look", (0, 0, 0))
    out = change(pose, spine=(s[0], s[1] - 1.3 * amount * math.sin(a), s[2]), hips=(h[0] + sway * 0.006 * math.sin(a), h[1] - 0.0012 * amount * (1 - math.cos(a)), h[2]), look=(l[0], l[1] + 0.8 * amount * math.sin(a + 0.6), l[2]))
    if "shoulders" in out:
        x = out["shoulders"]
        out["shoulders"] = (x[0] + 1.6 * amount * math.sin(a), x[1] + 1.6 * amount * math.sin(a))
    return out
