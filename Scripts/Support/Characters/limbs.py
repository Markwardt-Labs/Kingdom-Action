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
