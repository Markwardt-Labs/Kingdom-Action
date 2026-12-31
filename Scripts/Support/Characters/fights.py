"""Clips of people who fight: poses with a sword told on the chest or in the world, parts of the body that lead and lag, steps, and bodies that lie on the ground.

Supports build.py and is not run directly. Works with the poses of act.py and the shafts of moves.py. Lengths are shares of the body's height.
"""
import math

import numpy as np

import rig
from act import I, Clips, Keys, change, frame_map, rotation
from gestures import step as step_of
from moves import firm, respace, rolled, shaft_of, two_hands, wave
from surface import smoothstep, unit


def lead(keys, hips=0.0, spine=0.0, look=0.0, left=0.0, loop=False):
    """Plays the parts of a row of keys a little apart: hips and chest go ahead of the arms by some seconds, as they do in every strong movement."""
    row = Keys(keys, loop)
    end = row.length

    def at(time, shift):
        t = time + shift
        return row(t % end if loop else min(max(t, 0.0), end))

    def run(time):
        out = dict(row(time))
        for shift, names in ((hips, ("hips", "turn")), (spine, ("spine", "shoulders")), (look, ("look",)), (left, ("left",))):
            if shift:
                # The clip still begins in its first pose.
                there = at(time, shift if loop else shift * float(smoothstep(0, 0.16, time)))
                out.update({k: there[k] for k in names if k in there})
        return out
    run.length = end
    run.keys = keys
    return run


arms = [n for n in rig.names if any(part in n for part in ("Shoulder", "Arm", "Hand", "Thumb", "Index", "Middle", "Ring", "Little"))]
legs = [n for n in rig.names if any(part in n for part in ("Leg", "Foot", "Toes"))]


def turned_limbs(solve):
    """Lets poses say "limbs": how arms and legs are turned against the bone before them, which counts more than any goal of hand or foot."""
    def run(pose, base=None):
        D, root = solve(pose, base)
        limbs = pose.get("limbs")
        if limbs:
            for name in (*arms, *legs):
                if name in limbs:
                    q = np.asarray(limbs[name], float)
                    D[I[name]] = D[rig.parents[I[name]]] @ rig.quat_matrix(q / np.linalg.norm(q))
        return D, root
    return run


def deep_knees(actor):
    """Lets legs fold as far as they can. Where the thigh is shorter than the shin the plain way turns a thigh round by half a turn as soon as the foot comes close to the hip; everywhere else this is the same."""
    def step(D, side, start, ankle, foot, toes, pole):
        upper, lower, end = (I[f"{side}{x}"] for x in ("UpperLeg", "LowerLeg", "Foot"))
        a, b = np.linalg.norm(actor.t[lower] - actor.t[upper]), np.linalg.norm(actor.t[end] - actor.t[lower])
        knee, heel, out = actor.bend(start, ankle, pole, a, b)
        down = unit(heel - start)
        ahead = np.array([0, 0, 1.0])
        for bone, rest, way in ((upper, actor.t[lower] - actor.t[upper], knee - start), (lower, actor.t[end] - actor.t[lower], heel - knee)):
            D[bone] = frame_map(rest, ahead, way, out * (way @ down) - down * (way @ out))
        D[end], D[I[f"{side}Toes"]] = foot, toes
    return step


def flex(pose, **turns):
    """Turns single limbs of a pose with "limbs" a little further: bone=(yaw, pitch, roll) in the space of the bone before it."""
    limbs = dict(pose["limbs"])
    for name, turn in turns.items():
        limbs[name] = tuple(rig.matrix_quat(rotation(*turn) @ rig.quat_matrix(np.asarray(limbs[name], float) / np.linalg.norm(limbs[name]))))
    return {**pose, "limbs": limbs}


class Fighter:
    """Makes the clips of one body."""

    def __init__(self, p, libraries, sword=0.775, slant=0.0):
        self.p = p
        self.clips = Clips(p, libraries)
        self.who = firm(self.clips.actor)
        self.who.solve = turned_limbs(self.who.solve)
        self.who.step = deep_knees(self.who)
        self.rest = self.who.rest_pose()
        for side, x in (("left", 1), ("right", -1)):
            # Told in full, so that nothing one pose says is left standing in the next.
            self.rest[f"{side}_foot"].update(lift=0.0, pitch=0.0, pole=(0.12 * x, 0, 1))
            self.rest[side].update(point=0.0, thumb_grip=1.0, hips=0.0, head=0.0)
        # How far what the right hand holds leans forward in the fist.
        self.rest["slant"] = slant
        self.tall = self.who.tall
        # As tall as he stands in the game, by which places told in its meters are divided.
        self.height = self.tall * p.stature
        self.sword = sword / self.tall
        self.points = {}
        self.tips = []

    # Poses.

    def over(self, pose, on="world", left=True):
        """The same pose with its hands told in another space."""
        more = {}
        if "shaft" in pose:
            k = pose["shaft"]
            goal = shaft_of(self.who, pose, on)
            keep = {n: k[n] for n in ("left", "left_flip", "right_roll", "left_roll") if n in k}
            for side in ("right", "left"):
                if side == "left" and k.get("left") is None:
                    continue
                pole = respace(self.who, pose, side.capitalize(), on)["pole"]
                keep[f"{side}_pole"] = pole
            more["shaft"] = {**goal, **keep}
        else:
            more["right"] = respace(self.who, pose, "Right", on)
        if left and not ("shaft" in pose and pose["shaft"].get("left") is not None):
            more["left"] = respace(self.who, pose, "Left", on)
        return {**pose, **more}

    def where(self, pose, bone, base=None):
        """Where a joint is in a pose, in shares of the height."""
        D, root = self.who.solve(self.gripped(pose, base), base)
        return self.who.spots(D, root)[I[bone]] / self.tall

    def gripped(self, pose, base=None):
        """Works out the hands of a pose with a shaft. Where a pose says "clasp" (0 to 1) the left hand is that far on its way from its own goal to its place on the shaft."""
        clasp = pose.get("clasp")
        if "shaft" not in pose:
            return pose
        if clasp is None or pose["shaft"].get("left") is None or "left" not in pose:
            return two_hands(self.who, pose, base)
        free = pose["left"]
        if clasp < 0.002:
            alone = {**pose, "shaft": {k: v for k, v in pose["shaft"].items() if not k.startswith("left")}}
            return two_hands(self.who, alone, base)
        full = two_hands(self.who, pose, base)
        if clasp > 0.998:
            return full
        there = full["left"]
        if there.get("on", "chest") != free.get("on", "chest") or free.get("hips") or free.get("head"):
            there = respace(self.who, {k: v for k, v in full.items() if k != "shaft"}, "Left", free.get("on", "chest"), hips=free.get("hips", 0.0), head=free.get("head", 0.0))
        t = smoothstep(0, 1, clasp)
        goal = dict(free)
        for k in ("at", "pole", "thumb", "fingers"):
            a, b = np.asarray(free.get(k, there[k]), float), np.asarray(there[k], float)
            goal[k] = tuple(a * (1 - t) + b * t) if k == "at" else tuple(unit(unit(a) * (1 - t) + unit(b) * t + 1e-6))
        goal["grip"] = free.get("grip", 0.3) * (1 - t) + 1.0 * t
        if clasp > 0.5:
            goal["lead"] = "thumb"
        return {**full, "left": goal}

    # The ground.

    def cloud(self, part, count=700):
        """Some points of the skin that belong to a part of the body, with what is needed to move them."""
        if part not in self.points:
            p, sk = self.p, self.p.sk
            names = {"trunk": ("Hips", "Spine", "Chest", "UpperChest", "Neck", "Head", "LeftShoulder", "RightShoulder"), "seat": ("Hips", "LeftUpperLeg", "RightUpperLeg"), "knees": ("LeftUpperLeg", "LeftLowerLeg", "RightUpperLeg", "RightLowerLeg"),
                     "arms": ("LeftUpperArm", "LeftLowerArm", "RightUpperArm", "RightLowerArm"), "legs": ("LeftUpperLeg", "LeftLowerLeg", "RightUpperLeg", "RightLowerLeg", "LeftFoot", "RightFoot"), "left_arm": ("LeftUpperArm", "LeftLowerArm", "LeftHand"), "right_arm": ("RightUpperArm", "RightLowerArm", "RightHand")}
            chosen = names.get(part, (part,))
            weights = p.held[:, :len(rig.names)]
            share = weights[:, [I[b] for b in chosen]].sum(1)
            pick = np.nonzero(share > 0.7)[0]
            pick = np.random.default_rng(1).choice(pick, min(count, len(pick)), replace=False)
            order = np.argsort(-weights[pick], 1)[:, :3]
            w = np.take_along_axis(weights[pick], order, 1)
            w = w / w.sum(1, keepdims=True)
            # Every point as seen from each of its bones, in the T pose.
            local = np.einsum("nkij,nkj->nki", sk.turn[order], p.v[pick][:, None] - sk.shaped[order])
            self.points[part] = order, w, local
        return self.points[part]

    def lowest(self, D, root, part="trunk"):
        """How high above the floor the lowest point of a part of the body is, in shares of the height."""
        order, w, local = self.cloud(part)
        spots, turns = self.who.spots(D, root), np.stack(D[:len(rig.names)])
        placed = np.einsum("nkij,nkj->nki", turns[order], local) + spots[order]
        return float((placed * w[..., None]).sum(1)[:, 1].min()) / self.tall

    def lying(self, pose, height=0.004, parts=("trunk",), sink=1.0, only_up=False):
        """Moves the hips up or down until the lowest part of the body rests on the floor."""
        D, root = self.who.solve(self.gripped(pose))
        gap = min(self.lowest(D, root, part) for part in parts) - height
        if only_up and gap >= 0:
            return pose
        x, y, z = pose["hips"]
        return change(pose, hips=(x, y - gap * sink, z))

    # Hands that touch.

    def covering(self, bones):
        """The skin and everything worn over it that goes with some bones, with its faces, as seen from the bones."""
        key = ("covering", *bones)
        if key not in self.points:
            sk, count = self.p.sk, len(rig.names)
            v, f, w, total = [], [], [], 0
            for points, faces, weights in [(self.p.v, self.p.quads, self.p.held)] + [(q.v, q.f, q.w) for q in self.p.pieces if q.surface in ("Outfit", "Cloth", "Hair")]:
                weights = weights.copy()
                for i in range(weights.shape[1] - 1, count - 1, -1):
                    # What swings by itself goes with what it hangs from.
                    weights[:, sk.parents[i]] += weights[:, i]
                v.append(points)
                f.append(np.where(faces >= 0, faces + total, -1))
                w.append(weights[:, :count])
                total += len(points)
            v, f, w = np.concatenate(v), np.concatenate(f), np.concatenate(w)
            mine = w[:, [I[b] for b in bones]].sum(1) > 0.6
            f = f[mine[f[:, :3]].all(1)]
            used, inverse = np.unique(f[f >= 0], return_inverse=True)
            g = np.full(f.shape, -1)
            g[f >= 0] = inverse
            self.points[key] = self.seen(v[used], w[used]), [[int(i) for i in row if i >= 0] for row in g]
        return self.points[key]

    def seen(self, v, w):
        """Points as seen from the three bones that move them most, in the T pose."""
        sk = self.p.sk
        order = np.argsort(-w, 1)[:, :3]
        w = np.take_along_axis(w, order, 1)
        return order, w / w.sum(1, keepdims=True), np.einsum("nkij,nkj->nki", sk.turn[order], v[:, None] - sk.shaped[order])

    def posed(self, seen, D, root):
        order, w, local = seen
        spots, turns = self.who.spots(D, root), np.stack(D[:len(rig.names)])
        return ((np.einsum("nkij,nkj->nki", turns[order], local) + spots[order]) * w[..., None]).sum(1)

    def touching(self, pose, against="trunk", side="Left", toward=None, deep=0.003, curl=True, grips=(0.05, 0.75), base=None):
        """The same pose with one hand laid onto the body: it moves the way its palm looks (or toward a direction in the world) until it rests on skin, cloth or hair, and the fingers close until they lie there too.
        Against is "trunk", "legs" or "head"."""
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree

        bones = {"trunk": ("Hips", "Spine", "Chest", "UpperChest", "LeftUpperLeg", "RightUpperLeg", "Neck"), "legs": ("Hips", "LeftUpperLeg", "RightUpperLeg"), "head": ("Head", "Neck", "UpperChest")}[against]
        surface, faces = self.covering(bones)
        parts = {k: [i for i, n in enumerate(rig.names) if n.startswith(side) and any(x in n for x in names)] for k, names in (("hand", ("Hand", "Thumb", "Index", "Middle", "Ring", "Little")), ("tips", ("IndexDistal", "MiddleDistal", "RingDistal", "LittleDistal")))}
        cloud = {}
        for k, chosen in parts.items():
            pick = np.nonzero(self.p.vw[:, chosen].sum(1) > 0.8)[0]
            pick = pick[:: max(len(pick) // 260, 1)]
            cloud[k] = self.seen(self.p.v[pick], self.p.vw[pick, :len(rig.names)])
        name, s = side.lower(), 1 if side == "Left" else -1
        D, root = self.who.solve(self.gripped(pose, base), base)
        tree = BVHTree.FromPolygons([Vector(q) for q in self.posed(surface, D, root)], faces)

        def nearest(points):
            return np.array([tree.find_nearest(Vector(q))[3] for q in points])

        def settle(pose, back=0.09):
            # From well outside the hand comes closer by no more than what is free before it, until something touches.
            D, root = self.who.solve(self.gripped(pose, base), base)
            goal = pose[name]
            bend, _, around = self.who.space(D, self.who.spots(D, root), goal)
            way = unit(np.asarray(toward, float)) if toward is not None else around @ unit(np.cross(goal["fingers"], goal["thumb"]) * s)
            inward = np.linalg.inv(bend) @ way / self.tall
            begin, gone = np.asarray(goal["at"], float), -back
            for _ in range(40):
                now = change(pose, **{name: dict(at=tuple(begin + inward * gone))})
                D, root = self.who.solve(self.gripped(now, base), base)
                free = nearest(self.posed(cloud["hand"], D, root)).min()
                if free < 0.0012 or gone > 0.12:
                    break
                gone += max(free * 0.92, 0.0008)
            return change(pose, **{name: dict(at=tuple(begin + inward * (gone + deep)))}), gone
        rested, gone = settle(pose)
        if curl:
            best = None
            for grip in np.linspace(*grips, 8):
                way, far = settle(change(pose, **{name: dict(grip=float(grip))}))
                D, root = self.who.solve(self.gripped(way, base), base)
                cost = nearest(self.posed(cloud["hand"], D, root)).mean() + 0.5 * nearest(self.posed(cloud["tips"], D, root)).mean()
                if best is None or cost < best[0]:
                    best = cost, way, far
            _, rested, gone = best
        if gone > 0.1:
            print(f"  a hand of {self.p.name} finds nothing to rest on")
        return rested

    # Making clips.

    def add(self, name, length, pose, tune=None, steps=None, floor=None, base=None, base_time=None):
        """Pose is a pose, keys, or a function of time. Steps carry the feet: (foot, start, end, (x, z), (x, z), yaw, yaw, height).
        Floor keeps parts of the body from going through the ground: their names, or a function of time that tells them."""
        if isinstance(pose, list):
            pose = Keys(pose)

        def run(time, now):
            if tune:
                now = tune(time, now) or now
            if steps:
                now = self.walked(time, now, steps)
            given, now = now, self.gripped(now)
            if floor:
                parts = floor(time) if callable(floor) else floor
                if parts:
                    lifted = self.lying(given, parts=parts, only_up=True)
                    now = now if lifted is given else self.gripped(lifted)
            return now
        self.clips.add(name, length, pose, tune=run, base=base, base_time=base_time)

    def walked(self, time, pose, steps):
        """A pose with its feet where a row of steps has brought them."""
        for foot, start, end, a, b, turn_a, turn_b, *high in steps:
            if time < start:
                continue
            t, lift = step_of(time, start, end, high[0] if high else 0.04)
            goal = dict(pose.get(foot, {}))
            goal.update(at=tuple(np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t), yaw=turn_a * (1 - t) + turn_b * t)
            if lift > 1e-4:
                goal["lift"] = goal.get("lift", 0) + lift
                goal["pitch"] = goal.get("pitch", 0) + 16 * math.sin(math.pi * t)
            pose = {**pose, foot: goal}
        return pose

    def rolls(self, keys, ease=False):
        """Keys whose fists stay natural on what they hold."""
        return rolled(self.who, [k if len(k) == 3 else (*k, "hold") for k in keys], ease=ease)

    def blow(self, name, keys, hips=0.05, spine=0.03, look=0.05, left=0.0, tune=None, steps=None, floor=None, ease=False):
        """A clip of one movement from keys (time, pose, how), in which hips and chest go ahead of the arms."""
        keys = self.rolls(keys, ease)
        self.add(name, keys[-1][0], lead(keys, hips, spine, look, left), tune=tune, steps=steps, floor=floor)
        return keys

    def loose(self, keys):
        """The same keys with arms and legs told by the turns of their joints, so that they swing from pose to pose in arcs and never flip."""
        out, last, spin = [], {}, None
        for key in keys:
            pose = self.gripped(self.settled(key[1]))
            D, _ = self.who.solve(pose)
            limbs = {}
            for name in (*arms, *legs):
                i = I[name]
                q = np.asarray(rig.matrix_quat(D[rig.parents[i]].T @ D[i]), float)
                if name in last and q @ last[name] < 0:
                    q = -q
                last[name] = q
                limbs[name] = tuple(q)
            held = list(pose.get("weapon_r", (0, 0, 0)))
            if spin is not None:
                held[0] += 360 * round((spin - held[0]) / 360)
            spin = held[0]
            out.append((key[0], {**{k: v for k, v in pose.items() if k not in ("shaft", "left", "right", "clasp")}, "limbs": limbs, "weapon_r": tuple(held)}, *key[2:]))
        return out

    def flail(self, name, keys, hips=0.05, spine=0.03, look=0.05, tune=None, steps=None, floor=None, free=None):
        """A clip of one movement whose arms swing by their joints. From the time free on the legs do so too; until then the feet stand where they are told.
        Free can also be a row of spans (start, end) that begin and end at keys, for bodies that leave the ground and come back to it."""
        keys = self.loose(keys)
        spans = [] if free is None else [(free, math.inf)] if np.ndim(free) == 0 else free

        def run(time, pose):
            if not any(start <= time < end for start, end in spans):
                pose = {**pose, "limbs": {k: v for k, v in pose["limbs"].items() if k in arms}}
            return (tune(time, pose) or pose) if tune else pose
        self.add(name, keys[-1][0], lead(keys, hips, spine, look), tune=run, steps=steps, floor=floor)
        return keys

    def loop(self, name, length, pose, tune=None, **more):
        """A loop around one pose."""
        self.add(name, length, self.settled(pose), tune=tune, **more)

    def settled(self, pose):
        return self.rolls([(0, pose)])[0][1] if "shaft" in pose else pose


def shake(time, at, size=1.0, length=0.22, speed=17):
    """What is left of a hard blow in the arms and the chest: a short trembling that dies away."""
    t = time - at
    if t < 0 or t > length:
        return 0.0
    return size * math.sin(t * speed * 2 * math.pi) * (1 - t / length) ** 2


def tremble(time, length, size=1.0, seed=0):
    """An uneven shiver that closes with its loop."""
    return size * (0.5 * wave(time, length, 0.13 * seed, 7 + seed % 3) + 0.35 * wave(time, length, 0.41 * seed, 13 + seed % 4) + 0.25 * wave(time, length, 0.77 * seed, 21 + seed % 5))


def nudge(pose, **more):
    """Adds to numbers of a pose: hips=(x, y, z), turn=..., spine=..., look=..., left=(x, y, z) and shaft=(x, y, z) for the places of the hands."""
    out = dict(pose)
    for k, v in more.items():
        if k in ("left", "right", "shaft"):
            if k in out:
                out[k] = {**out[k], "at": tuple(np.asarray(out[k]["at"], float) + v)}
        else:
            out[k] = tuple(np.asarray(out.get(k, (0, 0, 0)), float) + v)
    return out


def gait(length, sway=4.0, twist=8.0, tilt=2.5, side=0.004, bob=0.0, phase=0.24, line=None, right=0.06, left=0.06, lag=0.03, more=None):
    """The swing of hips, chest and arms, laid over the legs of a library's walk. Phase says when the left foot is ahead (0.24 for the walks, 0.37 for the runs);
    right and left say how far the fists swing when a pose has places for them."""
    def run(time, pose):
        ahead, stands = wave(time, length, phase), wave(time, length, phase - 0.25)
        pose = nudge(pose, hips=(side * stands, bob * wave(time, length, phase * 2 + 0.25, 2), 0), turn=(-sway * ahead, 0, -tilt * stands), spine=(twist * ahead, 0, tilt * 1.3 * stands))
        for name, size, way in (("shaft", right, 1), ("right", right, 1), ("left", left, -1)):
            if name in pose and size:
                s = way * wave(time, length, phase - lag)
                pose = nudge(pose, **{name: (0, 0.22 * size * s * s, size * s)})
        if line is not None:
            pose["line"] = line
        return (more(time, pose) or pose) if more else pose
    return run


def lifted(f, length=4.0):
    """Hangs in the air in the grip of the relic: arms spread, chest arched, head thrown back, legs hanging, trembling all over. The same pose for every body, so that one can be exchanged for another in a flash."""
    q = change(f.rest, hips=(0, 0.125, 0.0), turn=(0, -16, 0), spine=(0, -25, 0), look=(4, -58, 0), shoulders=(10, 10),
               shaft=dict(at=(-0.405, 0.850, -0.035), along=(-0.55, -0.45, 0.55), edge=(0, -0.7, -0.6), on="chest", right_pole=(-0.2, -0.6, -0.8)),
               left=dict(at=(0.385, 0.865, -0.030), pole=(0.2, -0.6, -0.8), fingers=(0.9, 0.35, 0.05), thumb=(0.15, 0.35, 0.95), grip=0.28, on="chest"),
               left_foot=dict(at=(0.058, -0.165), lift=0.120, yaw=10, pitch=62, pole=(0.25, 0, 1)), right_foot=dict(at=(-0.054, -0.250), lift=0.170, yaw=-8, pitch=74, pole=(-0.2, 0, 1)))

    def run(t, q):
        a = wave(t, length)
        s = [tremble(t, length, 1.0, k) for k in range(5)]
        q = nudge(q, hips=(0, 0.012 * a, 0), turn=(1.5 * wave(t, length, 0.2) + 0.5 * s[0], 1.5 * a, 0.5 * s[1]), spine=(0.7 * s[1], 2.5 * wave(t, length, 0.1, 2) + 0.9 * s[2], 0), look=(1.4 * s[3], 1.2 * s[4], 2 * wave(t, length, 0.3)),
                  shaft=(0, 0.006 * a + 0.0035 * s[2], 0.0035 * s[0]), left=(0, 0.006 * a + 0.0035 * s[3], 0.0035 * s[1]))
        l, r = q["left_foot"], q["right_foot"]
        return change(q, left_foot=dict(lift=l["lift"] + 0.012 * wave(t, length, -0.1), at=(l["at"][0], l["at"][1] + 0.010 * wave(t, length, 0.3) + 0.002 * s[0])), right_foot=dict(lift=r["lift"] + 0.012 * wave(t, length, -0.14), at=(r["at"][0], r["at"][1] + 0.012 * wave(t, length, 0.45) + 0.002 * s[1])))
    f.loop("Lifted", length, q, tune=run)
