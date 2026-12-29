"""Helps act.py with things held in two hands, with poses taken over into another space, and with the swing of a walk.

Supports build.py and is not run directly. A shaft is a part of a pose from which the goals of both hands are worked out at every moment, so that
the hands never leave what they hold however fast it turns:

    shaft   at (x, y, z) where the right fist holds it, along (where its top points), edge (where its front looks), on ("chest", "hips" or "world"),
            right_roll, left_roll (degrees the fists are turned around it; left out they turn by themselves), left (meters the left fist lies further along it), left_flip (1 when the left thumb points down it),
            right_pole, left_pole (where the elbows point)

All places are shares of the body's height as in act.py.
"""
import math

import numpy as np

import rig
from act import I, change, frame_map, rotation
from surface import smoothstep, unit

ahead = np.array([0, 0, 1.0])


def turn_about(axis, degrees):
    """A rotation about any axis."""
    x, y, z = unit(np.asarray(axis, float))
    a = math.radians(degrees)
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k


def firm(actor, curl=(62, 88, 52), thumb=1.0):
    """Closes the fists of an actor around a shaft: the left hand of the library is open, its right hand loose."""
    for name in list(actor.fist):
        side = "Left" if name.startswith("Left") else "Right"
        if "Thumb" in name:
            if side == "Left":
                # The thumb of the right hand, mirrored.
                m = np.diag([-1.0, 1, 1])
                actor.fist[name] = m @ actor.fist[name.replace("Left", "Right")] @ m
            continue
        bend = curl[0] if "Proximal" in name else curl[1] if "Intermediate" in name else curl[2]
        actor.fist[name] = turn_about((0, 0, 1), -bend if side == "Left" else bend)
    return actor


def fist_offset(sk, side):
    """From the wrist to the middle of the fist, in the T pose."""
    return sk.t[sk.names.index(f"Weapon{side[0]}")] - sk.t[I[f"{side}Hand"]]


def fist(actor, side, spot, thumb, fingers, **more):
    """A goal that brings the middle of the fist to a place (shares of the height), the thumb and the knuckles pointing as told."""
    s = 1 if side == "Left" else -1
    turned = frame_map(ahead, np.array([s, 0, 0.0]), thumb, fingers)
    at = np.asarray(spot, float) - turned @ fist_offset(actor.sk, side) / actor.tall
    return {**dict(at=tuple(at), thumb=tuple(unit(thumb)), fingers=tuple(unit(fingers)), lead="thumb", grip=1.0, hips=0.0, head=0.0), **more}


def leaning(along, knuckles, slant):
    """Where the thumb and the knuckles of a fist point that holds a shaft leaning forward by some degrees."""
    c, s = math.cos(math.radians(slant)), math.sin(math.radians(slant))
    return along * c - knuckles * s, along * s + knuckles * c


def angle_about(axis, start, end):
    """Degrees from one direction to another around an axis."""
    return math.degrees(math.atan2(np.cross(start, end) @ axis, start @ end))


def two_hands(actor, pose, base=None):
    """Works out both hands of a pose with a shaft. The left hand stays free when the shaft has no place for it.
    A fist without a roll of its own turns around the shaft until its wrist is straight."""
    k = pose.get("shaft")
    if k is None:
        return pose
    along = unit(np.asarray(k["along"], float))
    edge = np.asarray(k.get("edge", (0, 0, 1)), float)
    edge = unit(edge - along * (edge @ along))
    on = k.get("on", "chest")
    spot = np.asarray(k["at"], float)
    old = pose.get("weapon_r", (0, 0, 0))
    hands = [("Right", spot, along, k.get("right_roll"), tuple(k.get("right_pole", (-0.5, -0.7, -0.4))))]
    if k.get("left") is not None:
        hands.append(("Left", spot + along * k["left"] / actor.tall, along * (1 - 2 * k.get("left_flip", 0)), k.get("left_roll"), tuple(k.get("left_pole", (0.5, -0.7, -0.4)))))
    rolls = [h[3] if h[3] is not None else 0.0 for h in hands]
    out = pose
    slant = pose.get("slant", 0.0)
    for turn in range(3):
        goals = {}
        for (side, there, thumb, _, pole), roll in zip(hands, rolls):
            knuckles = turn_about(along, roll) @ edge
            if side == "Right" and slant:
                thumb, knuckles = leaning(thumb, knuckles, slant)
            goals[side.lower()] = fist(actor, side, there, thumb, knuckles, pole=pole, on=on)
        out = change(out, **goals, weapon_r=(-rolls[0], old[1], old[2]))
        if turn == 2 or all(h[3] is not None for h in hands):
            break
        D, root = actor.solve(out, base)
        spots = actor.spots(D, root)
        around = {"chest": D[I["UpperChest"]], "hips": D[0]}.get(on, np.eye(3))
        for i, (side, _, _, fixed, _) in enumerate(hands):
            if fixed is None:
                fore = around.T @ unit(spots[I[f"{side}Hand"]] - spots[I[f"{side}LowerArm"]])
                flat = fore - along * (fore @ along)
                # Where the forearm runs along the shaft the knuckles look ahead and to the middle instead.
                other = np.array([0.35 if side == "Right" else -0.35, 0, 1.0])
                other = other - along * (other @ along)
                aim = flat + other * 0.8 * smoothstep(0.65, 0.15, np.linalg.norm(flat))
                if np.linalg.norm(aim) > 0.05:
                    rolls[i] = angle_about(along, edge, unit(aim))
    return out


def with_shaft(actor, tune=None):
    """A tune for Clips.add that works out the hands after any other change."""
    def run(time, pose):
        if tune:
            pose = tune(time, pose) or pose
        return two_hands(actor, pose)
    return run


def respace(actor, pose, side, on, **more):
    """The same place of a hand, told in another space: to go from a pose on the chest to one in the world without a jump. Hips and head are the shares of a hand on the chest that go with those."""
    full = two_hands(actor, pose)
    D, root = actor.solve(full)
    spots = actor.spots(D, root)
    hand = I[f"{side}Hand"]
    s = 1 if side == "Left" else -1
    shares = {k: more.pop(k, 0.0) for k in ("hips", "head")}
    bend, start, around = actor.space(D, spots, dict(on=on, **shares))
    at = np.linalg.inv(bend) @ (spots[hand] - start)
    upper, lower = I[f"{side}UpperArm"], I[f"{side}LowerArm"]
    middle = (spots[upper] + spots[hand]) / 2
    elbow = spots[lower] - middle
    goal = {**{k: v for k, v in full.get(side.lower(), {}).items() if k in ("grip", "point", "thumb_grip", "lead")}, **shares}
    goal.update(at=tuple(at / actor.tall), thumb=tuple(around.T @ D[hand] @ ahead), fingers=tuple(around.T @ D[hand] @ np.array([s, 0, 0.0])), pole=tuple(around.T @ unit(elbow)), on=on)
    return {**goal, **more}


def shaft_of(actor, pose, on="world"):
    """Where the weapon in the right hand is in a pose: its place and direction as the beginnings of a shaft."""
    full = two_hands(actor, pose)
    D, root = actor.solve(full)
    spots = actor.spots(D, root)
    hand = I["RightHand"]
    at = spots[hand] + D[hand] @ fist_offset(actor.sk, "Right")
    rest = D[hand] @ actor.sk.rest[actor.sk.names.index("WeaponR")] @ rotation(0, full.get("slant", actor.aslant) - actor.aslant, 0) @ rotation(*full.get("weapon_r", (0, 0, 0)))
    anchor = {"chest": I["UpperChest"], "hips": 0}.get(on)
    if anchor is not None:
        around = D[anchor]
        at = actor.t[anchor] + around.T @ (at - spots[anchor])
        rest = around.T @ rest
    return dict(at=tuple(at / actor.tall), along=tuple(rest[:, 1]), edge=tuple(rest[:, 2]), on=on)


def strain(actor, pose, side):
    """How unnatural the wrist of a solved pose is: bent away from the forearm, or turned further than a forearm turns."""
    D, root = actor.solve(pose)
    s = 1 if side == "Left" else -1
    hand = D[I[f"{side}Hand"]]
    spots = actor.spots(D, root)
    fore = unit(spots[I[f"{side}Hand"]] - spots[I[f"{side}LowerArm"]])
    bend = math.degrees(math.acos(np.clip(fore @ hand @ np.array([s, 0, 0.0]), -1, 1)))
    inside, thumb = unit(spots[I[f"{side}UpperArm"]] - spots[I[f"{side}LowerArm"]]), hand @ ahead
    inside, thumb = inside - fore * (inside @ fore), thumb - fore * (thumb @ fore)
    twist = 0.0 if np.linalg.norm(thumb) < 0.1 else abs(angle_about(fore, unit(inside), unit(thumb)))
    return (bend / 45) ** 2 + (twist / 80) ** 2 + 4 * (max(bend - 60, 0) / 20) ** 2 + 4 * (max(twist - 95, 0) / 25) ** 2


def eased(actor, pose, side, spans=(0, -25, 25, -50, 50, 75, -75)):
    """Turns the elbow of one arm of a pose with a shaft around the line from shoulder to fist until the wrist is most at ease."""
    name = f"{side.lower()}_pole"
    full = two_hands(actor, pose)
    D, root = actor.solve(full)
    spots = actor.spots(D, root)
    around = {"chest": D[I["UpperChest"]], "hips": D[0]}.get(pose["shaft"].get("on", "chest"), np.eye(3))
    line = around.T @ unit(spots[I[f"{side}Hand"]] - spots[I[f"{side}UpperArm"]])
    pole = unit(np.asarray(full[side.lower()]["pole"], float))
    best = None
    for span in spans:
        way = change(pose, shaft={name: tuple(turn_about(line, span) @ pole)})
        cost = min(strain(actor, two_hands(actor, change(way, shaft=dict(right_roll=float(a), left_roll=float(a)))), side) for a in range(0, 360, 20)) + (span / 70) ** 2
        if best is None or cost < best[0] - 0.05:
            best = (cost, way)
    return best[1]


def rolled(actor, keys, step=10, ease=False):
    """Gives the shafts of a row of keys (time, pose, ...) rolls that keep the wrists natural and never jump from one key to the next. Where the first and the last key are the same pose the rolls close too. Rolls that these two have already are kept. With ease the elbows give way too."""
    if ease:
        same = keys[0][1]["shaft"] == keys[-1][1]["shaft"] and len(keys) > 1
        made = []
        for i, k in enumerate(keys):
            q = k[1]
            for side in ("Right", "Left"):
                if (side == "Right" or q["shaft"].get("left") is not None) and not (i in (0, len(keys) - 1) and q["shaft"].get(f"{side.lower()}_roll") is not None):
                    q = eased(actor, q, side)
            made.append((k[0], q, *k[2:]))
        if same:
            made[-1] = (keys[-1][0], change(keys[-1][1], shaft=made[0][1]["shaft"]), *keys[-1][2:])
        keys = made
    turns = np.arange(0, 360, step)
    wide = np.arange(-360, 361, step)
    poses = [k[1] for k in keys]
    chosen = []
    for side in ("Right", "Left"):
        if side == "Left" and any(q["shaft"].get("left") is None for q in poses):
            continue
        name = f"{side.lower()}_roll"
        other = "left_roll" if side == "Right" else "right_roll"
        table = []
        for i, q in enumerate(poses):
            if i in (0, len(poses) - 1) and q["shaft"].get(name) is not None:
                want = q["shaft"][name]
                table.append(np.where(np.abs((turns - want + 180) % 360 - 180) <= step / 2, 0.0, 1e4))
            else:
                table.append(np.array([strain(actor, two_hands(actor, change(q, shaft={name: float(a), other: q["shaft"].get(other) or 0.0})), side) for a in turns]))
        cost = [t[(wide // step) % len(turns)] for t in table]
        best, back = cost[0] + (np.abs(wide) > 180) * 1e4, []
        for i in range(1, len(keys)):
            room = 40 + 260 * (keys[i][0] - keys[i - 1][0])
            way = best[None] + ((wide[:, None] - wide[None]) / room) ** 2
            back.append(way.argmin(1))
            best = way.min(1) + cost[i]
        if len(keys) > 1 and poses[0]["shaft"] == poses[-1]["shaft"]:
            # Each beginning is followed to its own end once more, so that the turn closes.
            ends = []
            for a in np.argsort(cost[0] + (np.abs(wide) > 180) * 1e4)[:12]:
                row, trail = np.where(np.arange(len(wide)) == a, 0.0, 1e6), []
                for i in range(1, len(keys)):
                    room = 40 + 260 * (keys[i][0] - keys[i - 1][0])
                    way = row[None] + ((wide[:, None] - wide[None]) / room) ** 2
                    trail.append(way.argmin(1))
                    row = way.min(1) + cost[i]
                ends.append((row[a] + cost[0][a] * 2, a, trail))
            _, at, back = min(ends, key=lambda x: x[0])
        else:
            at = int(best.argmin())
        rolls = [at]
        for b in back[::-1]:
            rolls.append(int(b[rolls[-1]]))
        chosen.append((name, [float(wide[i]) for i in rolls[::-1]]))
    out = []
    for i, k in enumerate(keys):
        out.append((k[0], change(k[1], shaft={name: rolls[i] for name, rolls in chosen}), *k[2:]))
    return out


def consistent(keys):
    """Straightens the edges of the shafts of a row of keys, so that each is square to its shaft and turns the short way from the one before. For things that look the same from both sides."""
    out, last = [], None
    for k in keys:
        along = unit(np.asarray(k[1]["shaft"]["along"], float))
        edge = np.asarray(k[1]["shaft"].get("edge", (0, 0, 1)), float)
        edge = unit(edge - along * (edge @ along))
        if last is not None:
            # The edge before, carried along with the shaft.
            axis = np.cross(last[0], along)
            size = np.linalg.norm(axis)
            carried = turn_about(axis, math.degrees(math.atan2(size, last[0] @ along))) @ last[1] if size > 1e-6 else last[1]
            if carried @ edge < 0:
                edge = -edge
        last = (along, edge)
        out.append((k[0], change(k[1], shaft=dict(along=tuple(along), edge=tuple(edge))), *k[2:]))
    return out


def settled(actor, pose, ease=False):
    """One pose with rolls of its own, to begin and end other clips with."""
    return rolled(actor, [(0, pose)], ease=ease)[0][1]


def pivot(actor, side, foot, yaw, **more):
    """A foot turned on its ball: the toes stay where they are."""
    way = (actor.t[I[f"{side}Toes"]] - actor.t[I[f"{side}Foot"]]) / actor.tall
    old, new = rotation(foot.get("yaw", 0), 0, 0) @ way, rotation(yaw, 0, 0) @ way
    return {**foot, "at": (foot["at"][0] + old[0] - new[0], foot["at"][1] + old[2] - new[2]), "yaw": yaw, **more}


def wave(time, length, phase=0.0, times=1):
    """A sine that closes with a loop."""
    return math.sin(2 * math.pi * (time / length * times + phase))


def strut(length, sway=6.0, tilt=4.0, twist=5.0, side=0.008, phase=0.0, lean=0.0, line=None, more=None):
    """The swing of hips and chest to lay over a walk of a library: the hip of the standing leg goes out and up, the chest turns against it."""
    def run(time, pose):
        a = wave(time, length, phase)
        b = wave(time, length, phase + 0.25)
        h, t, s = pose.get("hips", (0, 0, 0)), pose.get("turn", (0, 0, 0)), pose.get("spine", (0, 0, 0))
        out = change(pose, hips=(h[0] + side * a, h[1], h[2]), turn=(t[0] + sway * b, t[1] + lean, t[2] + tilt * a), spine=(s[0] - twist * 1.6 * b, s[1], s[2] - tilt * 1.5 * a))
        if line is not None:
            out["line"] = line
        return (more(time, out) or out) if more else out
    return run
