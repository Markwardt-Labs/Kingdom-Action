"""Arms told by their joints instead of by where the hands are, for bodies whose arms are not as long as those of a man: whatever is asked for, shoulder, elbow and wrist only do what real ones can.

Supports build.py and is not run directly. Works with the poses of act.py and the fighter of fights.py. An arm is a dictionary of degrees:

    swing   how far the upper arm is lifted ahead from hanging: 90 is level ahead, 180 straight up, below 0 is behind the body
    out     how far it is lifted away from the body
    turn    how far the upper arm is rolled inward: 0 bends the elbow ahead and up, 90 brings the forearm across the body
    bend    how far the elbow is bent: 0 is straight

The right arm holds something: along says where its top points, roll how far it is turned in the fist. The wrist brings it there as far as a wrist and a forearm go.
The left arm is free: palm is how far the forearm is turned (0 has the thumb up, 90 the palm down), flex bends the wrist toward the palm, grip closes the hand.
An arm with door says where the thing in its fist looks and where the top of that is.

All directions are told in one frame: "level" goes with the way the chest faces but stays upright, "half" follows it by half, "chest" leans with it, "world" stands still.
"""
import math

import numpy as np

import rig
from act import I, frame_map, rotation
from moves import fist, fist_offset, turn_about
from surface import smoothstep, unit

ahead = np.array([0, 0, 1.0])


def mixed(a, b, t):
    """Between two arms."""
    return {k: a[k] if isinstance(a[k], str) or a[k] is None else tuple(np.asarray(a[k], float) * (1 - t) + np.asarray(b.get(k, a[k]), float) * t) if np.ndim(a[k]) else a[k] * (1 - t) + b.get(k, a[k]) * t for k in a}


def bones(side, swing=0.0, out=8.0, turn=0.0, bend=15.0, **_):
    """The directions of the upper arm and the forearm, the one the elbow bends to, and the one the thumb points at when the forearm is not turned, with what lies inward of it."""
    s = 1 if side == "Left" else -1
    a, o, r, b = (math.radians(x) for x in (swing, out, turn, max(bend, 4.0)))
    upper = np.array([s * math.sin(o), -math.cos(a) * math.cos(o), math.sin(a) * math.cos(o)])
    front = np.array([0, math.sin(a), math.cos(a)])
    inner = np.cross(upper, front) * s
    way, inward = front * math.cos(r) + inner * math.sin(r), inner * math.cos(r) - front * math.sin(r)
    fore = upper * math.cos(b) + way * math.sin(b)
    thumb = way * math.cos(b) - upper * math.sin(b)
    return upper, fore, way, thumb, inward


def held(side, arm):
    """How a fist holds a shaft: where that points in the end, the direction of its front, the lean of it in the fist, the thumb and the knuckles."""
    _, fore, _, thumb, inward = bones(side, **arm)
    want = unit(np.asarray(arm.get("along", (0, 1, 0)), float))
    straight = 1 - math.sin(math.radians(min(max(arm.get("bend", 15.0), 4.0), 90)))
    turned = math.degrees(math.atan2(want @ inward, want @ thumb))
    turned = float(np.clip(turned, -80 - 50 * straight, 85 + 50 * straight))
    angle = float(np.clip(math.degrees(math.acos(np.clip(want @ fore, -1, 1))), 34, 118))
    t = thumb * math.cos(math.radians(turned)) + inward * math.sin(math.radians(turned))
    slant = float(np.clip((90 - angle) * 0.85, 0, 42))
    tilt = math.radians(90 - angle - slant)
    knuckles, up = fore * math.cos(tilt) - t * math.sin(tilt), fore * math.sin(tilt) + t * math.cos(tilt)
    c, k = math.cos(math.radians(slant)), math.sin(math.radians(slant))
    return up * c + knuckles * k, knuckles * c - up * k, slant, up, knuckles


def legs(pose, left=None, right=None):
    """Legs told by their joints, for bodies that do not stand: swing lifts the thigh ahead (90 is square to the trunk), out spreads it, turn rolls the knee outward, bend folds the knee, point stretches the foot and toes curls them down."""
    limbs = dict(pose.get("limbs", {}))
    for side, s, leg in (("Left", 1, left), ("Right", -1, right)):
        if leg:
            k = {**dict(swing=0.0, out=4.0, turn=6.0, bend=8.0, point=20.0, toes=0.0), **leg}
            thigh = rotation(0, 0, -k["out"] * s) @ rotation(0, -k["swing"], 0) @ rotation(k["turn"] * s, 0, 0)
            for name, turned in (("UpperLeg", thigh), ("LowerLeg", rotation(0, k["bend"], 0)), ("Foot", rotation(0, k["point"], 0)), ("Toes", rotation(0, k["toes"], 0))):
                limbs[f"{side}{name}"] = tuple(rig.matrix_quat(turned))
    return {**pose, "limbs": limbs}


def wheeled(pose, degrees, about=(0.0, 0.0)):
    """The same pose turned to the left as a whole around a place on the floor. Only for hands that are told from the body."""
    way = rotation(degrees, 0, 0)
    middle = np.array([about[0], 0, about[1]])
    place = lambda x, z: way @ (np.array([x, 0, z]) - middle) + middle
    out = dict(pose)
    x, y, z = pose["hips"]
    spot = place(x, z)
    out["hips"] = (spot[0], y, spot[2])
    for k in ("turn", "look"):
        yaw, pitch, roll = pose[k]
        out[k] = (yaw + degrees, pitch, roll)
    for k in ("left_foot", "right_foot"):
        spot = place(*pose[k]["at"])
        out[k] = {**pose[k], "at": (spot[0], spot[2]), "yaw": pose[k].get("yaw", 0) + degrees}
    return out


class Limbs:
    """Puts the arms of one fighter into poses."""

    def __init__(self, f, frame="level"):
        self.f, self.who, self.frame = f, f.who, frame

    def __call__(self, pose, right=None, left=None, frame=None, base=None):
        """The pose with its arms as told; the goals of the hands go with the chest."""
        out = {k: v for k, v in pose.items() if k != "limbs"}
        frame = frame or self.frame
        for side, arm in (("Right", right), ("Left", left)):
            if arm:
                for _ in range(3):
                    # The shoulder rises with the hand, and the hand starts at the shoulder.
                    out = self.placed(out, side, arm, frame, base)
        return out

    def at(self, right=None, left=None, frame=None):
        """The same as a function of a pose."""
        return lambda pose: self(pose, right, left, frame)

    def placed(self, pose, side, arm, frame, base):
        who, tall = self.who, self.who.tall
        plain = {**pose, side.lower(): pose.get(side.lower(), who.rest_pose()[side.lower()])}
        D, root = who.solve(self.f.gripped(plain, base), base)
        spots, chest = who.spots(D, root), D[I["UpperChest"]]
        around = chest if frame == "chest" else np.eye(3)
        if frame in ("level", "half"):
            way = chest @ ahead
            around = rotation(math.degrees(math.atan2(way[0], way[2])) * (0.5 if frame == "half" else 1))
        upper, fore, way, thumb, inward = bones(side, **arm)
        a, b = (np.linalg.norm(who.t[I[f"{side}{x}"]] - who.t[I[f"{side}{y}"]]) for x, y in (("LowerArm", "UpperArm"), ("Hand", "LowerArm")))
        wrist = spots[I[f"{side}UpperArm"]] + around @ (upper * a + fore * b)
        place = lambda q: tuple((chest.T @ (q - spots[I["UpperChest"]]) + who.t[I["UpperChest"]]) / tall)
        way_of = lambda d: tuple(chest.T @ around @ d)
        s = 1 if side == "Left" else -1
        middle = lambda up, knuckles: wrist + around @ (frame_map(ahead, np.array([s, 0, 0.0]), up, knuckles) @ fist_offset(who.sk, side))
        if side == "Right":
            along, edge, slant, up, knuckles = held(side, arm)
            roll = float(arm.get("roll", 0.0))
            shaft = dict(at=place(middle(up, knuckles)), along=way_of(along), edge=way_of(turn_about(along, roll) @ edge), on="chest", right_pole=way_of(-way), right_roll=-roll)
            return {**{k: v for k, v in pose.items() if k != "right"}, "shaft": shaft, "slant": slant}
        if "door" in arm:
            looks, top = arm["door"]
            top = unit(np.asarray(top, float))
            # The hand gives way as far as a wrist can, the rest is what the thing it holds has to follow.
            want = unit(np.cross(np.asarray(looks, float), top))
            angle = math.degrees(math.acos(np.clip(want @ fore, -1, 1)))
            most = 42.0
            if angle > most:
                want = unit(fore * math.sin(math.radians(angle - most)) + want * math.sin(math.radians(most)))
            return {**pose, "left": fist(who, side, place(middle(top, want)), way_of(top), way_of(want), pole=way_of(-way), on="chest")}
        turned, flex = math.radians(arm.get("palm", 0.0)), math.radians(arm.get("flex", 0.0))
        t = thumb * math.cos(turned) + inward * math.sin(turned)
        fingers = fore * math.cos(flex) + np.cross(fore, t) * s * math.sin(flex)
        return {**pose, "left": dict(at=place(wrist), fingers=way_of(fingers), thumb=way_of(t), pole=way_of(-way), grip=arm.get("grip", 0.3), on="chest", hips=0.0, head=0.0)}

    def grasp(self, pose, far, share=1.0, pole=(0.7, -0.7, -0.2)):
        """Lays the left fist onto what the right hand holds, wherever that is in this moment: far (meters) along it, share (0 to 1) of the way there. The pole goes with the chest."""
        if share < 0.002:
            return pose
        from moves import respace, shaft_of
        who, tall = self.who, self.who.tall
        shaft = shaft_of(who, pose)
        along = unit(np.asarray(shaft["along"], float))
        spot = np.asarray(shaft["at"], float) + along * far / tall
        D, root = who.solve(pose)
        spots = who.spots(D, root)
        elbow_way = D[I["UpperChest"]] @ unit(np.asarray(pole, float))
        fore = unit(spot * tall - spots[I["LeftUpperArm"]])
        rest = {k: v for k, v in pose.items() if k != "left"}
        if "limbs" in pose:
            rest["limbs"] = {k: v for k, v in pose["limbs"].items() if not k.startswith("Left") or k.endswith(("Leg", "Foot", "Toes"))}
        for _ in range(4):
            flat = fore - along * (fore @ along)
            # Where the forearm runs along the shaft the knuckles look away from the chest instead.
            flat = flat + D[I["UpperChest"]] @ ahead * 0.6 * smoothstep(0.5, 0.1, np.linalg.norm(flat))
            goal = fist(who, "Left", spot, along, unit(flat - along * (flat @ along)), pole=tuple(elbow_way), on="world")
            E, at = who.solve({**rest, "left": goal})
            there = who.spots(E, at)
            fore = unit(there[I["LeftHand"]] - there[I["LeftLowerArm"]])
        if share > 0.998:
            return {**rest, "left": goal}
        if any(k.startswith("LeftUpperArm") for k in pose.get("limbs", {})):
            # From joint to joint, so that the elbow never flips on the way.
            E, _ = who.solve({**rest, "left": goal})
            limbs, t = dict(pose["limbs"]), float(smoothstep(0, 1, share))
            for name in [k for k in limbs if k.startswith("Left") and not k.endswith(("Leg", "Foot", "Toes"))]:
                a, b = np.asarray(limbs[name], float), np.asarray(rig.matrix_quat(E[rig.parents[I[name]]].T @ E[I[name]]), float)
                limbs[name] = tuple(unit(a * (1 - t) + (b if a @ b >= 0 else -b) * t))
            return {**pose, "limbs": limbs}
        free = respace(who, pose, "Left", "world")
        t = float(smoothstep(0, 1, share))
        blend = {k: tuple(unit(unit(np.asarray(free[k], float)) * (1 - t) + unit(np.asarray(goal[k], float)) * t + 1e-6)) for k in ("pole", "thumb", "fingers")}
        return {**rest, "left": dict(goal, **blend, at=tuple(np.asarray(free["at"], float) * (1 - t) + np.asarray(goal["at"], float) * t), grip=free.get("grip", 0.3) * (1 - t) + t)}

    def march(self, name, length, base, pose, right=None, left=None, gait=None, phase=0.24, frame="level", hold=None, lag=0.03):
        """Walks and runs on the legs of a library clip, given with its own length. Arms are functions of how far the right hand is ahead (-1 to 1) and of the time; the left one is told the opposite.
        Hold (meters, pole) lays the left hand onto what the right one holds."""
        from moves import wave
        clip, long = base

        def run(time, q):
            below = self.who.library_pose(clip, time * long / length)
            if gait:
                q = gait(time, q) or q
            a = wave(time, length, phase - lag)
            q = self(q, right(a, time) if right else None, left(-a, time) if left else None, frame, below)
            if hold:
                q = self.clasped(q, below, *hold)
            return q
        self.f.clips.add(name, length, pose, tune=lambda t, q: self.f.gripped(run(t, q), self.who.library_pose(clip, t * long / length)), base=clip, base_time=lambda t: t * long / length)

    def clasped(self, pose, base, far, pole):
        """The left fist on what the right one holds, in a pose that lies over a clip of a library."""
        who = self.who
        shaft = pose["shaft"]
        along, best = unit(np.asarray(shaft["along"], float)), None
        spot = np.asarray(shaft["at"], float) + along * far / who.tall
        fore = np.array([-0.5, 0.2, 0.8])
        for _ in range(4):
            flat = fore - along * (fore @ along)
            best = fist(who, "Left", spot, along, unit(flat), pole=pole, on="chest")
            D, root = who.solve(self.f.gripped({**pose, "left": best}, base), base)
            spots = who.spots(D, root)
            fore = D[I["UpperChest"]].T @ unit(spots[I["LeftHand"]] - spots[I["LeftLowerArm"]])
        return {**pose, "left": best}


class Grip:
    """Something long that is wielded with one hand or with both: the right arm leads it, and the left hand finds its place on it at every moment. Low is how far that lies from the right fist, in meters."""

    def __init__(self, arms, low, pole=(0.7, -0.7, -0.2)):
        self.arms, self.low, self.pole = arms, low, pole

    def both(self, pose, right, far=None, pole=None, frame="level"):
        """Both hands on it."""
        far, pole = self.low if far is None else far, pole or self.pole
        return {**self.arms.grasp(self.arms(pose, right, dict(swing=35, out=10, turn=50, bend=70, grip=1.0), frame), far, pole=pole), "far": far, "share": 1.0, "elbow": pole}

    def alone(self, pose, right=None, left=None, frame="level"):
        """In the right hand alone."""
        return {**self.arms(pose, right, left, frame), "far": self.low, "share": 0.0, "elbow": self.pole}

    def kept(self, more=None):
        """A tune that keeps the left hand where it belongs however the right one moves."""
        def run(t, q):
            q = more(t, q) if more else q
            return self.arms.grasp(q, q["far"], q["share"], q["elbow"])
        return run

    def spot(self, pose):
        """Where it is in a pose, to keep it there with stuck."""
        from moves import shaft_of
        return {**shaft_of(self.arms.who, pose), "slant": pose.get("slant", 0.0)}

    def stuck(self, pose, spot, share, right_pole=(-0.7, -0.6, -0.2)):
        """A pose of a flail that holds something that does not move, such as an axe in the floor: share (0 to 1) says how much the arms follow it instead of the body."""
        if share < 0.002:
            return pose
        from moves import two_hands
        who = self.arms.who
        slant = spot["slant"]
        hold = {k: v for k, v in spot.items() if k != "slant"}
        plain = {**{k: v for k, v in pose.items() if k not in ("shaft", "right")}, "slant": slant, "limbs": {k: v for k, v in pose["limbs"].items() if k.endswith(("Leg", "Foot", "Toes"))}}
        D, _ = who.solve(two_hands(who, {**plain, "shaft": {**hold, "right_roll": 0.0, "right_pole": right_pole}}))
        limbs, t = dict(pose["limbs"]), float(smoothstep(0, 1, share))
        for name in [k for k in limbs if k.startswith("Right") and not k.endswith(("Leg", "Foot", "Toes"))]:
            a, b = np.asarray(limbs[name], float), np.asarray(rig.matrix_quat(D[rig.parents[I[name]]].T @ D[I[name]]), float)
            limbs[name] = tuple(unit(a * (1 - t) + (b if a @ b >= 0 else -b) * t))
        return {**pose, "limbs": limbs, "slant": pose.get("slant", 0.0) * (1 - t) + slant * t}
