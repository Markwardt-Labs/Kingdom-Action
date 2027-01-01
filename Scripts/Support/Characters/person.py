"""Puts one character together: a shaped body, its face, clothes, hair, weapons, extra bones, textures and the file the game loads.

Supports build.py and is not run directly. Runs inside Blender.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

import bake
import faces
import glb
import rig
import skin
import surface
from human import Human
from surface import Body, Noise, Piece, clip, lerp, polygon_field, refine, rims, smoothstep, sweep, unit

expressions = {
    "Blink": {"eye-left-closure": 1.12, "eye-right-closure": 1.12},
    "Open": {"mouth-open": 1},
    "Smile": {"mouth-corner-puller": 1, "eye-left-slit": 0.12, "eye-right-slit": 0.12},
    "Grin": {"mouth-corner-puller": 0.9, "mouth-elevation": 0.55, "mouth-depression": 0.35, "eye-left-slit": 0.2, "eye-right-slit": 0.2},
    "Round": {"mouth-pursing": 0.9, "mouth-open": 0.3},
    "Frown": {"mouth-depression-retraction": 0.6, "eyebrows-left-inner-up": 0.8, "eyebrows-right-inner-up": 0.8},
    "Raise": {"eyebrows-left-up": 1, "eyebrows-right-up": 1, "eye-left-opened-up": 0.5, "eye-right-opened-up": 0.5},
    "Anger": {"eyebrows-left-down": 1, "eyebrows-right-down": 1, "nose-compression": 0.5, "eye-left-slit": 0.25, "eye-right-slit": 0.25},
    "Teeth": {"mouth-elevation": 0.8, "mouth-depression": 0.7, "mouth-retraction": 0.4},
    "Smirk": {"mouth-corner-puller": 0.35, "mouth-part-later": 0.15, "eyebrows-left-up": 0.6},
}


class Person:
    """A character being made."""

    def __init__(self, name, source, aim, shape, look, eyes="#6a4a2a", head=1.06, eye_size=0.0, hands=1.0, feet=1.0, heel=0.0, neck=1.0, seed=1, mood=None, sole=0.0, lashes="2", tall=None, sculpt=None, even_chest=False):
        self.name, self.source, self.look, self.eyes = name, source, look, eyes
        self.noise, self.lashes = Noise(seed), lashes
        self.random = np.random.default_rng(seed)
        h = self.h = Human(source, **shape)
        for expression, amount in (mood or {}).items():
            for unit_name, share in expressions.get(expression, {expression: 1.0}).items():
                i, d = source.target(f"expression/units/caucasian/{unit_name}")
                h.v[i] += d * 0.1 * share * amount
        self.body_faces = source.faces_of("body")
        self.body_vertices = source.vertices_of("body")
        self.grown = 1.0
        if tall:
            # Everybody has a height of their own, measured barefoot with a head of the usual size.
            self.grown = tall / np.ptp(h.v[self.body_vertices, 1])
            h.v *= self.grown
        if neck != 1.0:
            j = h.joint("joint-neck")
            m = h.weight("neck_01")
            h.v[:, [0, 2]] += (h.v[:, [0, 2]] - j[[0, 2]]) * (neck - 1) * m[:, None]
        if head != 1.0:
            j = h.joint("joint-head")
            h.scale_about(j, head, np.minimum(h.weight("head") + h.weight("neck_01") * smoothstep(j[1] - 0.1, j[1], h.v[:, 1]) * 0.5, 1))
        for s in "lr":
            if hands != 1.0:
                m = h.weight(f"hand_{s}") + sum(h.weight(b) for b in source.bones if b.startswith(("thumb", "index", "middle", "ring", "pinky")) and b.endswith(s))
                h.scale_about(h.joint(f"joint-{s}-hand"), hands, m)
            if feet != 1.0:
                m = h.weight(f"foot_{s}") + h.weight(f"ball_{s}")
                h.scale_about(h.joint(f"joint-{s}-ankle"), (feet, 1, feet), m)
        # A face of its own shape. The expressions keep the size of the eyes' distance the head had before.
        self.sculpted, self.expression_scale = None, self.face_scale
        if sculpt:
            field = faces.Face(source, h.v, sculpt)
            self.sculpted = field, h.v.copy()
            h.v = faces.planed(source, field.apply(h.v), sculpt["smooth"], unfold=sculpt.get("unfold", 0))
        h.ground()
        if heel:
            self.stand_on_heels(heel)
        # The soles of the shoes lift everybody a little.
        h.v[:, 1] += sole
        self.w = source.weights[:, [source.bones.index(b) for b in rig.base_names]].copy()
        self.w[:, 0] += source.weights[:, source.bones.index("Root")]
        self.w /= np.maximum(self.w.sum(1, keepdims=True), 1e-9)
        self.sk = rig.Skeleton(h, aim)
        self.pieces = []
        # How much greater he stands in the game than he is made here.
        self.stature = 1.0
        # Clips made for this character alone (act.Clips).
        self.clips = None
        self.hidden = np.zeros(len(h.v), bool)
        self.even_chest = even_chest
        # A finer skin that muscles were sculpted on (flesh.Flesh), for those who have one, and what evens it out where the arms would crease it (Flesh.relaxed), by a name the game knows (JointSkin).
        self.flesh, self.bends = None, {}
        # What lies behind the lips, for those whose cheeks are hollow (faces.Mouth).
        self.mouth = None
        self.prepare()

    def stand_on_heels(self, heel):
        """Lifts the heels, turning each foot down about its ankle and leaving the toes flat."""
        h = self.h
        for s in "lr":
            ankle, ball = h.joint(f"joint-{s}-ankle"), h.joint(f"joint-{s}-foot-1")
            length = np.linalg.norm((ball - ankle)[1:])
            a = math.asin(min(heel / length, 0.8))
            m = np.clip(h.weight(f"foot_{s}") + h.weight(f"ball_{s}"), 0, 1)
            c, k = np.cos(a * m), np.sin(a * m)
            y, z = h.v[:, 1] - ankle[1], h.v[:, 2] - ankle[2]
            h.v[:, 1], h.v[:, 2] = np.where(m > 0, ankle[1] + y * c - z * k, h.v[:, 1]), np.where(m > 0, ankle[2] + y * k + z * c, h.v[:, 2])
            ball = h.joint(f"joint-{s}-foot-1")
            m = np.clip(h.weight(f"ball_{s}"), 0, 1)
            c, k = np.cos(-a * m), np.sin(-a * m)
            y, z = h.v[:, 1] - ball[1], h.v[:, 2] - ball[2]
            h.v[:, 1], h.v[:, 2] = np.where(m > 0, ball[1] + y * c - z * k, h.v[:, 1]), np.where(m > 0, ball[2] + y * k + z * c, h.v[:, 2])
        h.ground()

    def prepare(self):
        """Measures the body and gets the meshes ready that clothes are cut from."""
        h, source = self.h, self.source
        lookup = -np.ones(len(h.v), int)
        lookup[self.body_vertices] = np.arange(len(self.body_vertices))
        quads = lookup[source.faces[self.body_faces]]
        self.lookup = lookup
        fine, fine_quads, w = refine(h.v[self.body_vertices], quads, self.w[self.body_vertices]) if self.flesh is None else self.flesh.level(1)[:3]
        if self.even_chest:
            # Clothes cut from the body show none of its small forms.
            moved, by = source.target("breast/nipple-point-decr")
            tip = np.average(np.abs(h.v[moved]), axis=0, weights=np.linalg.norm(by, axis=1)) * (1, 1, np.sign(h.v[moved, 2].mean()))
            near = np.linalg.norm(fine * np.where(fine[:, :1] < 0, (-1, 1, 1), (1, 1, 1)) - tip, axis=1)
            fine = Piece(fine, fine_quads).smooth(60, 0.5, smoothstep(0.055, 0.025, near)).v
        self.v, self.quads, self.vw = fine, fine_quads, w
        # Which part of the body a place belongs to is asked of these.
        self.held = w = w if self.flesh is None else self.flesh.held
        self.tris = np.concatenate([fine_quads[:, [0, 1, 2]], fine_quads[:, [0, 2, 3]]])
        self.body = Body(fine, fine_quads, self.vw)
        self.n = self.body.n
        even = Piece(fine + 0, fine_quads)
        even.v = self.n.copy()
        # Normals that ignore small forms, along which loose cloth is lifted off without folding over itself.
        self.soft = unit(even.smooth(14, 0.6).v)
        self.bodies = {}
        j = {n: self.sk.shaped[i] for i, n in enumerate(rig.names)}
        self.joint = j
        torso = sum(w[:, rig.index[b]] for b in ("Hips", "Spine", "Chest", "UpperChest"))
        self.torso_share = torso
        middle = (np.abs(fine[:, 0]) < 0.012) & (torso > 0.5)
        m = self.marks = {}
        m["crotch"] = fine[middle, 1].min()
        m["neck"] = j["Neck"][1]
        m["shoulder"] = j["LeftUpperArm"][1]
        chest = (torso > 0.6) & (fine[:, 1] > j["Chest"][1]) & (fine[:, 1] < j["LeftUpperArm"][1] - 0.02)
        apex = np.argmax(np.where(chest, fine[:, 2], -9))
        self.apex = np.array([abs(fine[apex, 0]), fine[apex, 1], fine[apex, 2]])
        m["bust"] = fine[apex, 1]
        ys = np.linspace(m["crotch"] + 0.12, m["bust"] - 0.03, 40)
        widths = [np.ptp(fine[(np.abs(fine[:, 1] - y) < 0.012) & (torso > 0.85), 0]) for y in ys]
        m["waist"] = ys[int(np.argmin(widths))]
        column = (np.abs(np.abs(fine[:, 0]) - self.apex[0]) < 0.02) & (torso > 0.6) & (fine[:, 2] > 0)
        ys = np.linspace(m["bust"] - 0.16, m["bust"] - 0.02, 30)
        profile = np.array([fine[column & (np.abs(fine[:, 1] - y) < 0.012), 2].max(initial=0) for y in ys])
        m["under"] = ys[int(np.argmax(np.gradient(profile)))]
        m["hip"] = j["LeftUpperLeg"][1]
        m["pit"] = j["LeftUpperArm"][1] - 0.055
        m["chin"] = h.joint("joint-jaw")[1]
        # Angle around the spine, 0 in front, 90 at the character's left, 180 behind.
        center = np.interp(fine[:, 1], [j["Hips"][1], j["Spine"][1], j["Chest"][1], j["UpperChest"][1], j["Neck"][1]], [j["Hips"][2], j["Spine"][2] , j["Chest"][2] , j["UpperChest"][2], j["Neck"][2]])
        self.angle = np.degrees(np.arctan2(fine[:, 0], fine[:, 2] - center))

    def spine(self, y):
        """The middle of the torso at a height."""
        j = self.joint
        line = [j["Hips"], j["Spine"], j["Chest"], j["UpperChest"], j["Neck"]]
        return np.array([0, y, np.interp(y, [q[1] for q in line], [q[2] for q in line])])

    def y(self, mark, plus=0.0):
        """A height on the body, named, and some meters more."""
        if isinstance(mark, str):
            for sign in "+-":
                if sign in mark:
                    a, b = mark.split(sign)
                    return self.marks[a] + float(sign + b) + plus
            return self.marks[mark] + plus
        return mark + plus

    # Regions of the body, as fields that are negative inside.

    def torso(self, points, both=True, radius=0.15):
        """A shape drawn on the torso as (angle, height) points; both sides unless told otherwise."""
        # A shape that reaches the middle in front or behind goes on past it, so that the two halves meet without an edge.
        past = {0: -40, 180: 220} if both else {}
        shape = [(math.radians(past.get(a, a)) * radius, self.y(b)) for a, b in points]
        a = np.abs(self.angle) if both else self.angle
        field = polygon_field(shape, np.radians(a) * radius, self.v[:, 1])
        other = 1 - self.torso_share
        return np.where(other > 0.999, 1.0, field)

    def limb(self, bone, start, end, side_mask=0.5):
        """A stretch of a limb, from its joint (0) to the next one (1)."""
        a, b = self.joint[bone], self.joint[rig.aims[bone]]
        axis = b - a
        length = np.linalg.norm(axis)
        t = (self.v - a) @ axis / length ** 2
        side = 1 if bone.startswith("Left") else -1
        family = ("Shoulder", "UpperArm", "LowerArm", "Hand", "Thumb", "Index", "Middle", "Ring", "Little") if "Arm" in bone or "Hand" in bone else ("UpperLeg", "LowerLeg", "Foot", "Toes")
        share = sum(self.held[:, i] for i, n in enumerate(rig.names) if n.startswith("Left" if side > 0 else "Right") and any(f in n for f in family))
        field = np.maximum(start - t, t - end) * length
        return np.where(share > side_mask, field, 0.2)

    def polar(self, bone):
        """Where each point lies around a limb: the angle (0 in front, 90 on the outer side) and how far down it is."""
        a, b = self.joint[bone], self.joint[rig.aims[bone]]
        axis = b - a
        t = (self.v - a) @ axis / (axis @ axis)
        d = self.v - a - t[:, None] * axis
        side = 1 if bone.startswith("Left") else -1
        return np.degrees(np.arctan2(d[:, 0] * side, d[:, 2])), t, np.linalg.norm(d, axis=1)

    def hole(self, bone, angle, t, wide, high, seed=0, rough=0.35, both=False):
        """A torn hole on a limb, as a field that is positive inside: cut it out with np.maximum."""
        a, s, r = self.polar(bone)
        length = np.linalg.norm(self.joint[bone] - self.joint[rig.aims[bone]])
        d = np.radians((a - angle + 180) % 360 - 180) * np.maximum(r, 0.03)
        x, y = d / wide, (s - t) * length / high
        noise = Noise(seed + 40)
        ragged = noise(np.stack([a * 0.11, s * 9, s * 0 + seed], 1)) * rough + noise(np.stack([a * 0.31, s * 21, s * 0 + seed + 3], 1)) * rough * 0.7
        field = (1 - np.hypot(x, y) + ragged) * min(wide, high)
        return np.where(self.limb(bone, -0.5, 1.5) < 0.19, field, -1.0)

    def limb_body(self, side, kind):
        """The arm or the leg of one side by itself, for fitting things around it."""
        key = (side, kind)
        if key not in self.bodies:
            family = ("UpperArm", "LowerArm", "Hand", "Thumb", "Index", "Middle", "Ring", "Little") if kind == "arm" else ("UpperLeg", "LowerLeg", "Foot", "Toes") if kind == "leg" else ("Foot", "Toes")
            if kind == "torso":
                share = self.torso_share + sum(self.held[:, rig.index[f"{s}Shoulder"]] for s in ("Left", "Right"))
            elif kind == "torso_legs":
                share = self.torso_share + sum(self.held[:, rig.index[f"{s}{b}"]] for s in ("Left", "Right") for b in ("UpperLeg", "LowerLeg"))
            elif kind == "head":
                share = self.held[:, rig.index["Head"]] + self.held[:, rig.index["Neck"]]
            else:
                share = sum(self.held[:, i] for i, n in enumerate(rig.names) if n.startswith(side) and any(f in n for f in family))
            keep = (share[self.quads] > 0.35).all(1)
            used, inverse = np.unique(self.quads[keep], return_inverse=True)
            self.bodies[key] = Body(self.v[used], inverse.reshape(-1, 4), self.vw[used])
        return self.bodies[key]

    # Making things.

    def add(self, piece):
        if piece.w is None:
            piece.w = self.body.nearest(piece.v)[2]
        self.pieces.append(piece)
        return piece

    def hide(self, field, margin=0.012):
        """Leaves out the skin well inside a region, since it lies under cloth."""
        base = field[: len(self.body_vertices)]
        self.hidden[self.body_vertices[base < -margin]] = True

    def shell(self, field, offset=0.006, smooth=0, least=0.003, shape=None, fit=None, hide=True, rim=True, body=None, taut=0.5, even=3, upright=False, **looks):
        """Cuts a piece of clothing out of the body along a field and lifts it off the skin. Even smooths the line of the cut; upright drops the rim straight under the edge."""
        if even:
            field = self.evened(field, even)
        extra = [self.n, self.vw, self.soft] + ([fit] if fit is not None else [])
        v, f, carried = clip(self.v, self.tris, field, extra)
        n, w = unit(carried[0]), carried[1]
        fits = carried[3] if fit is not None else None
        o = offset(v, n) if callable(offset) else offset
        lift = unit(carried[2]) if callable(offset) else n
        piece = Piece(v + lift * np.reshape(o, (-1, 1) if np.ndim(o) else 1), f, w, None, fits, **looks)
        if smooth:
            piece.smooth(smooth, taut)
            short = np.maximum(least - ((piece.v - v) * n).sum(1), 0)
            piece.v += n * short[:, None]
        if shape is not None:
            piece.v = shape(piece.v, piece.normals(), v)
        if hide:
            self.hide(field)
        nn = piece.normals()
        piece.loops = [dict(p=piece.v[l], n=nn[l], w=w[l], skin=v[l], closed=closed) for l, closed in rims(piece.f[:, :3])]
        if rim:
            count = len(piece.v)
            vs, fs, ws, ft = [piece.v], [piece.f], [w], [piece.fit]
            for l, closed in rims(piece.f[:, :3]):
                depth = ((piece.v[l] - v[l]) * n[l]).sum(1, keepdims=True) + 0.004
                inner = piece.v[l] - n[l] * depth if upright else v[l] - n[l] * 0.004
                k = len(l)
                a = np.arange(k if closed else k - 1)
                b = (a + 1) % k
                # The rim gets corners of its own, so that the edge is drawn crisp.
                vs += [piece.v[l], inner]
                ws += [w[l], w[l]]
                ft += [piece.fit[l], piece.fit[l]]
                fs.append(np.stack([count + b, count + a, count + k + a, count + k + b], 1))
                count += 2 * k
            piece = self._rebuilt(piece, np.concatenate(vs), np.concatenate(fs), np.concatenate(ws), np.concatenate(ft))
        return self.add(piece)

    def evened(self, field, rounds):
        """A field spread a little over the skin, so that its edge runs smoothly."""
        if not hasattr(self, "links"):
            f = self.quads
            e = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 3]], f[:, [3, 0]]]), 1), axis=0)
            count = np.zeros(len(self.v))
            np.add.at(count, e.reshape(-1), 1)
            self.links = e, np.maximum(count, 1)
        e, count = self.links
        out = np.clip(field, -0.03, 0.03)
        for _ in range(rounds):
            total = np.zeros(len(out))
            np.add.at(total, e[:, 0], out[e[:, 1]])
            np.add.at(total, e[:, 1], out[e[:, 0]])
            out = (out + total / count) / 2
        return np.where(np.abs(field) > 0.029, np.where(np.sign(out) == np.sign(field), field, out), out)

    def _rebuilt(self, piece, v, f, w, fit):
        new = Piece(v, f, w, None, fit, piece.material, piece.surface, **piece.looks)
        new.loops, new.sharp = piece.loops, piece.sharp
        return new

    def trim(self, piece, width=0.012, thick=0.006, select=None, every=0.008, lift=0.0, profile=None, **looks):
        """Lays a cord or a band along the edges of a cut piece."""
        out = []
        for loop in piece.loops:
            if select is not None and not select(loop):
                continue
            p, closed = loop["p"], loop["closed"]
            q = np.concatenate([p, p[:1]]) if closed else p
            along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
            count = max(int(along[-1] / every), 6)
            want = np.linspace(0, along[-1], count + 1)[:-1] if closed else np.linspace(0, along[-1], count)
            pick = lambda a: np.stack([np.interp(want, along, np.concatenate([a, a[:1]])[:, k] if closed else a[:, k]) for k in range(a.shape[1])], 1)
            path, normal, w = pick(p), unit(pick(loop["n"])), pick(loop["w"])
            for _ in range(2):
                m = path.copy()
                if closed:
                    path = (np.roll(m, 1, 0) + np.roll(m, -1, 0) + 2 * m) / 4
                else:
                    path[1:-1] = (m[:-2] + m[2:] + 2 * m[1:-1]) / 4
            shape = profile if profile is not None else surface.circle(6, 0.5, 1.0) * (width, thick) + (0, thick * 0.25)
            out.append(self.add(sweep(path + normal * lift, shape, normal, closed=closed, weights=w, **looks)))
        return out

    def rings(self, body, path, up=(0, 0, 1), columns=28, offset=0.01, reach=0.45, least=0.02, tilt=None):
        """Rings around a limb along a path: for each point of the path how far the surface lies in each direction."""
        path = np.asarray(path, float)
        t = unit(np.gradient(path, axis=0)) if tilt is None else unit(tilt)
        up = np.broadcast_to(np.asarray(up, float), path.shape)
        side = unit(np.cross(up, t))
        front = np.cross(t, side)
        a = np.linspace(0, 2 * math.pi, columns, endpoint=False)
        r = np.full((len(path), columns), np.nan)
        for i in range(len(path)):
            for k in range(columns):
                d = front[i] * math.cos(a[k]) + side[i] * math.sin(a[k])
                hit = body.outer(path[i], d, reach)
                if hit is not None:
                    r[i, k] = max(hit, least)
        for i in range(len(path)):
            bad = np.isnan(r[i])
            if bad.all():
                r[i] = least
            elif bad.any():
                r[i, bad] = np.interp(a[bad], a[~bad], r[i, ~bad], period=2 * math.pi)
        return path, front, side, a, r + (np.asarray(offset)[:, None] if np.ndim(offset) == 1 else offset)

    def loft(self, body, path, offset=0.01, columns=28, up=(0, 0, 1), even=0, wrinkle=None, squash=None, hide=None, shape=None, ends=True, weights_from=None, tilt=None, least=0.02, reach=0.45, closed_end=False, **looks):
        """Something wrapped around a limb: a boot shaft, a sleeve, a bracer, a belt."""
        path, front, side, a, r = self.rings(body, path, up, columns, offset, reach, least, tilt)
        for _ in range(even):
            r = (np.roll(r, 1, 1) + np.roll(r, -1, 1) + 2 * r) / 4
            m = r.copy()
            r[1:-1] = (m[:-2] + m[2:] + 2 * m[1:-1]) / 4
        s = np.linspace(0, 1, len(path))
        if shape is not None:
            r = shape(r, s[:, None], a[None])
        if wrinkle is not None:
            r = r + wrinkle(s[:, None] * np.ones_like(r), np.broadcast_to(a[None], r.shape))
        v = path[:, None] + front[:, None] * (r * np.cos(a))[..., None] + side[:, None] * (r * np.sin(a))[..., None]
        if squash is not None:
            v = squash(v)
        rows, columns = r.shape
        inner = v[[0, -1]] * 0.0
        flat = v.reshape(-1, 3)
        length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        fit = np.stack([np.tile(a / (2 * math.pi), rows), np.repeat(s, columns)], 1)
        f = surface.grid_faces(rows, columns, True)
        uv = surface.grid_uv(rows, columns, True)
        uv = np.stack([uv[..., 0] * r.mean() * 2 * math.pi, np.interp(uv[..., 1], s, length)], -1)
        w = (weights_from or body).nearest(flat)[2]
        piece = Piece(flat, f, w, uv, fit, **looks)
        n = piece.normals().reshape(rows, columns, 3)
        if ((v - path[:, None]) * n).sum() < 0:
            piece.flip()
            n = -n
        piece.loops = [dict(p=v[k], n=n[k], w=w.reshape(rows, columns, -1)[k], skin=v[k], closed=True) for k in (0, -1)]
        if ends:
            # Both ends are turned inward to the limb, so that the cloth looks thick.
            vs, fs, ws, us, ft, count = [piece.v], [piece.f], [w], [piece.uv], [piece.fit], len(piece.v)
            for k in (0, -1):
                edge = v[k]
                mid = path[k]
                if k == -1 and closed_end:
                    # The tip of a shoe or a glove is closed.
                    n0 = len(edge)
                    i = np.arange(n0)
                    g = np.stack([i, (i + 1) % n0, np.full(n0, n0), -np.ones(n0, int)], 1)
                    tip = Piece(np.concatenate([edge, edge.mean(0, keepdims=True) + unit(path[-1] - path[-2]) * 0.002]), g)
                    if tip.normals()[-1] @ unit(path[-1] - path[-2]) < 0:
                        g = g[:, [1, 0, 2, 3]]
                    vs.append(tip.v)
                    fs.append(np.where(g >= 0, g + count, -1))
                    ws.append(np.concatenate([w.reshape(rows, columns, -1)[k], w.reshape(rows, columns, -1)[k][:1]]))
                    us.append(np.zeros((n0, 4, 2)))
                    ft.append(np.ones((n0 + 1, 2)))
                    count += n0 + 1
                    continue

                thick = min(ends if not isinstance(ends, bool) else 0.012, 0.03)
                rings = [edge, mid + (edge - mid) * (1 - thick / np.maximum(np.linalg.norm(edge - mid, axis=1, keepdims=True), 1e-3)), mid + (edge - mid) * 0.75 + (path[min(1, rows - 1)] - path[0] if k == 0 else path[-2] - path[-1]) * 0.6]
                ring = np.concatenate(rings)
                g = surface.grid_faces(3, columns, True)
                part = Piece(ring, g)
                pn = part.normals()[columns:2 * columns]
                outward = -unit(path[1] - path[0]) if k == 0 else unit(path[-1] - path[-2])
                if (pn @ outward).sum() < 0:
                    g = g[:, ::-1]
                vs.append(ring)
                fs.append(g + count)
                ws.append(np.tile(w.reshape(rows, columns, -1)[k], (3, 1)))
                us.append(surface.grid_uv(3, columns, True) * (r[k].mean() * 6.28, 0.03))
                ft.append(np.stack([np.tile(a / (2 * math.pi), 3), np.full(3 * columns, 0.0 if k == 0 else 1.0)], 1))
                count += len(ring)
            loops, sharp = piece.loops, piece.sharp
            piece = Piece(np.concatenate(vs), np.concatenate(fs), np.concatenate(ws), np.concatenate(us), np.concatenate(ft), piece.material, piece.surface, **piece.looks)
            piece.loops, piece.sharp = loops, sharp
        if hide is not None:
            self.hide(hide)
        return self.add(piece)

    def path(self, bones, stops):
        """Points along a chain of joints: (index of the bone, share of the way to the next)."""
        out = []
        for i, t in stops:
            a = self.joint[bones[i]]
            b = self.joint[rig.aims.get(bones[i], bones[min(i + 1, len(bones) - 1)])]
            out.append(lerp(a, b, t))
        return np.array(out)

    def strap(self, points, width=0.03, thick=0.007, body=None, closed=False, every=0.012, lift=0.003, tight=True, w=None, profile=None, relax=2, **looks):
        """A strap or cord that follows the body between the points given."""
        body = body or self.body
        line = surface.catmull(points, max(int(sum(np.linalg.norm(np.diff(np.asarray(points, float), axis=0), axis=1)) / every), 8), closed)
        spots, normals, weights = body.nearest(line)
        if tight:
            line = spots + normals * lift
            for _ in range(relax):
                m = line.copy()
                if closed:
                    line = (np.roll(m, 1, 0) + np.roll(m, -1, 0) + 2 * m) / 4
                else:
                    line[1:-1] = (m[:-2] + m[2:] + 2 * m[1:-1]) / 4
                spots, normals, weights = body.nearest(line)
                line += normals * np.maximum(lift - ((line - spots) * normals).sum(1), 0)[:, None]
        for _ in range(3):
            normals = unit((np.roll(normals, 1, 0) + np.roll(normals, -1, 0) + normals) if closed else np.concatenate([normals[:1], normals[:-2] + normals[1:-1] + normals[2:], normals[-1:]]))
        shape = profile if profile is not None else surface.strap_profile(width, thick)
        return self.add(sweep(line, shape, normals, closed=closed, weights=weights if w is None else np.tile(w, (len(line), 1)), **looks))

    def place(self, piece, point, up=None, out=None, body=None, lift=0.0, w=None, snap=True):
        """Puts a small thing onto the body: its Z axis looks away from the skin, its Y axis goes up."""
        body = body or self.body
        spot, normal, weights = (x[0] for x in body.nearest(np.asarray(point, float)[None]))
        z = unit(np.asarray(out, float)) if out is not None else normal
        y = np.asarray(up if up is not None else (0, 1, 0), float)
        x = unit(np.cross(y, z))
        r = np.stack([x, np.cross(z, x), z], 1)
        new = piece.moved(r, (spot if snap else np.asarray(point, float)) + z * lift)
        new.w = np.tile(weights if w is None else w, (len(new.v), 1))
        return self.add(new)

    def only(self, bone):
        """Weights that bind to one bone alone."""
        w = np.zeros(len(self.sk.names))
        w[self.sk.names.index(bone)] = 1
        return w

    def in_bone(self, piece, bone, matrix=None, offset=(0, 0, 0), **more):
        """Adds a thing made in the space of a bone, such as a weapon in the space of the hand that holds it."""
        i = self.sk.names.index(bone)
        r = self.sk.shaped_rotation(i)
        new = piece.moved(matrix, offset) if matrix is not None or np.any(offset) else piece.copy()
        new.v = new.v @ r.T + self.sk.shaped[i]
        new.w = np.tile(self.only(bone), (len(new.v), 1))
        for k, x in more.items():
            setattr(new, k, x)
        self.pieces.append(new)
        return new

    def weapon_bones(self, aslant=0.0):
        """A bone in each fist: Y runs along what is held, on the side of the thumb, and Z points where the knuckles do. Aslant leans what the right hand holds forward by some degrees, as a sword lies in a hand."""
        self.aslant = aslant
        for side, s in (("Right", -1), ("Left", 1)):
            hand, finger = self.joint[f"{side}Hand"], self.joint[f"{side}MiddleProximal"]
            turn = self.sk.turn[rig.index[f"{side}Hand"]]
            down = turn.T @ np.array([0, -1.0, 0])
            place = lerp(hand, finger, 0.86) + down * 0.03 * (np.linalg.norm(finger - hand) / 0.095)
            z = np.array([float(s), 0, 0])
            y = np.array([0, 0, 1.0])
            if side == "Right" and aslant:
                c, k = math.cos(math.radians(aslant)), math.sin(math.radians(aslant))
                y, z = y * c + z * k, z * c - y * k
            self.sk.add(f"Weapon{side[0]}", f"{side}Hand", place, np.stack([np.cross(y, z), y, z], 1))

    def eye_bones(self):
        for side, s in (("Left", "l"), ("Right", "r")):
            self.sk.add(f"{side}Eye", "Head", self.eye_ball(s)[0])

    # Finishing.

    def pad(self, w):
        count = len(self.sk.names)
        return w if w.shape[1] == count else np.concatenate([w, np.zeros((len(w), count - w.shape[1]))], 1)

    def eye_ball(self, s):
        """The ball that fits behind the lids of one eye, as they lie on this face."""
        center = self.h.joint(f"joint-{s}-eye")
        spots = self.h.v[self.body_vertices]
        far = np.linalg.norm(spots - center, axis=1)
        rim = spots[np.argsort(far)[:26]]
        # The ball through the edges of the lids, by least squares, held near the joint.
        a = np.c_[2 * (rim - center), np.ones(len(rim))]
        a, b = np.r_[a, np.c_[np.eye(3) * 0.02, np.zeros(3)]], np.r_[((rim - center) ** 2).sum(1), np.zeros(3)]
        x = np.linalg.lstsq(a, b, rcond=None)[0]
        shift = x[:3]
        radius = math.sqrt(max(x[3] + shift @ shift, 1e-6))
        return center + shift, radius * 0.97

    def eyeballs(self):
        """Two eyes with the iris painted on their front."""
        out = []
        for side, s in (("Left", "l"), ("Right", "r")):
            center, radius = self.eye_ball(s)
            a = np.linspace(0, math.pi * 0.62, 13)
            piece = surface.lathe(np.stack([np.sin(a), np.cos(a)], 1), 24)
            v = piece.v[:, [0, 2, 1]] * (1, -1, 1)
            # The cornea bulges a little.
            v = v * (1 + 0.025 * np.exp(-((1 - v[:, 2]) / 0.12) ** 2))[:, None]
            uv = np.stack([v[:, 0] * 0.5 + 0.5, 0.5 - v[:, 1] * 0.5], 1)
            w = np.tile(self.only(f"{side}Eye"), (len(v), 1))
            p = Piece(v * radius + center, piece.f, w, None, uv, surface="Eyes")
            n = p.normals()
            if (n * (p.v - center)).sum() < 0:
                p.flip()
            out.append(p)
        return out

    def morphs(self):
        out = {}
        # A character may have expressions of its own besides those everybody has.
        for name, parts in {**expressions, **getattr(self, "own_expressions", {})}.items():
            d = np.zeros_like(self.h.v)
            for unit_name, share in parts.items():
                i, delta = self.source.target(f"expression/units/caucasian/{unit_name}")
                np.add.at(d, i, delta * share * 0.1 * self.expression_scale)
            if self.sculpted:
                # What a face does is carried through the same field as the face itself, so that lids still meet.
                field, before = self.sculpted
                moved = np.nonzero(np.abs(d).sum(1) > 0)[0]
                d[moved] += field.move(before[moved] + d[moved]) - field.move(before[moved])
                field.follow(d)
            if self.mouth:
                self.mouth.follow(d)
            out[name] = d
        return out

    @property
    def face_scale(self):
        """How much bigger the face is than the one the expressions were made for."""
        base = np.linalg.norm(skin.source_joint(self.source, "joint-l-eye") - skin.source_joint(self.source, "joint-r-eye")) * 0.1
        return np.linalg.norm(self.h.joint("joint-l-eye") - self.h.joint("joint-r-eye")) / base

    def finish(self, folder, skin_size=2048, outfit_size=2048, hair_look=None, quality=90, scale=1.0, draft=False):
        """Bakes, paints and writes everything."""
        os.makedirs(folder, exist_ok=True)
        if draft:
            skin_size, outfit_size = skin_size // 2, outfit_size // 2
        base = f"{folder}/{self.name}"
        source, h = self.source, self.h
        visible = ~self.hidden[source.faces[self.body_faces]].all(1)
        faces = self.body_faces[visible]
        normals = h.normals(self.body_faces)
        worn = [p for p in self.pieces if p.surface in ("Outfit", "Cloth", "Weapon")]
        strands = [p for p in self.pieces if p.surface in ("Hair", "Fur")]
        glows = [p for p in self.pieces if p.surface == "Glow"]
        for p in self.pieces:
            p.w = self.pad(p.w)
        # What is worn becomes objects in the scene, each with its material.
        objects, unwrapped = [], set()
        for i, p in enumerate(worn):
            p.material_object = bake.painted(p.material, p.looks)
            o = bake.add_object(f"part{i}", p.v, p.f, [p.material_object], sharp=p.sharp)
            bake.set_uv(o.data, "Atlas", bake.corner_values(p, per_corner=p.uv) if p.uv is not None else np.zeros((len(o.data.loops), 2)))
            bake.set_uv(o.data, "Meters", bake.corner_values(p, per_corner=p.uv) if p.uv is not None else bake.corner_values(p, per_vertex=p.v[:, :2]))
            bake.set_uv(o.data, "Fit", bake.corner_values(p, per_vertex=p.fit))
            if p.uv is None:
                unwrapped.add(o.name)
            p.object = o
            objects.append(o)
        body = self.skin_object(faces)
        hair_objects = [bake.add_object("Hair", surface.join([Piece(p.v, p.f) for p in strands]).v, surface.join([Piece(p.v, p.f) for p in strands]).f)] if strands else []
        if hair_objects and getattr(self, "loose_below", None) is not None:
            # Hair that swings leaves no shadow on the shoulders it lies on: only what is above this height darkens the skin.
            kept = [Piece(p.v, p.f if p.surface != "Hair" else p.f[p.v[p.f[:, :3]].mean(1)[:, 1] > self.loose_below]) for p in strands]
            whole = surface.join([q for q in kept if len(q.f)])
            bpy.data.objects.remove(hair_objects[0])
            hair_objects = [bake.add_object("Hair", whole.v, whole.f)]
        cost = dict(skin=16 if draft else 48, outfit=8 if draft else 32)
        if objects:
            for o in hair_objects:
                o.hide_render = True
            bake.lay_out(objects, unwrapped, outfit_size)
            for p in worn:
                p.baked = self.object_surface(p)
            # As one object, since every object costs the baker seconds.
            bake.select(objects)
            bpy.ops.object.join()
            maps = bake.bake(objects[:1], outfit_size, samples=cost["outfit"])
            skin.save(maps["color"], f"{base}_Outfit.webp", quality)
            skin.save(maps["surface"], f"{base}_Outfit_S.webp", quality)
            skin.save(maps["normal"], f"{base}_Outfit_N.webp", 95)
            for o in hair_objects:
                o.hide_render = False
        # Cloth that swings away must leave no shade painted on the skin.
        if any(p.looks.get("sways") for p in worn):
            objects[0].hide_render = True
            still = surface.join([Piece(p.v, p.f) for p in worn if not p.looks.get("sways")])
            bake.add_object("Still", still.v, still.f)
        canvas = skin.Canvas(source, skin_size)
        open_sky = bake.plain_ao(body, skin_size, "Skin", samples=cost["skin"])
        occlusion = open_sky[..., 0] * 0.6 + open_sky[..., 2] * 0.4
        occlusion = skin.spotless(np.where(open_sky.sum(-1) < 0.01, 1, occlusion), 0.12)
        lit = hollow = None
        if self.flesh is None:
            relief = np.clip((open_sky[..., 1] - 0.5) * 9, -1, 1)
            if self.look.get("form"):
                lit = self.painted_light(body, canvas, normals, cost["skin"] * 2)
        else:
            form = bake.values(body, skin_size, "Skin", **self.form)
            relief, hollow = form["Relief"][..., 0], form["Relief"][..., 1]
            lit = skin.spotless(bake.daylight(body, skin_size, "Skin", self.flesh.v, unit(self.flesh.even(self.flesh.soft, 22)), cost["skin"] * 4, high=self.look.get("sun", 45)), 0.25)
        painter = skin.Painter(canvas, self.look, occlusion, relief, lit, hollow).paint()
        self.painted = canvas.bleed(painter.color)
        skin.save(self.painted, f"{base}_Skin.webp", quality)
        skin.save(canvas.bleed(np.stack([painter.bare, painter.rough, painter.hair_mask], -1)), f"{base}_Skin_S.webp", 85)
        if self.flesh is not None:
            skin.save(skin.sculpted_map(canvas, painter.height, form["Spots"], form["Drawn"], form["Sculpted"]), f"{base}_Skin_N.webp", 95)
        elif np.abs(painter.height).max() > 0:
            skin.save(skin.normal_map(canvas, painter.height, h.v), f"{base}_Skin_N.webp", 95)
        eyes = self.eyes if isinstance(self.eyes, dict) else dict(iris=self.eyes)
        skin.save(skin.eye_texture(**eyes), f"{base}_Eyes.webp", 95)
        self.write(f"{base}.glb", faces, normals, worn, strands, glows)
        return self

    def painted_light(self, body, canvas, normals, samples):
        """The light from above that is painted into a skin nothing was sculpted on. The arms, which are stretched out while it is made, would catch it where they never do later: they stay as they are."""
        quads, ways = self.source.faces[self.body_faces], normals.copy()
        links = np.unique(np.sort(np.concatenate([quads[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0)
        for _ in range(8):
            total = ways.copy()
            np.add.at(total, links[:, 0], ways[links[:, 1]])
            np.add.at(total, links[:, 1], ways[links[:, 0]])
            ways = unit(total)
        lit = skin.spotless(bake.daylight(body, canvas.size, "Skin", self.h.v, ways, samples, high=self.look.get("sun", 45)), 0.25)
        arms = sum(self.source.weights[:, i] for i, n in enumerate(self.source.bones) if n.startswith(("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")))
        return lerp(lit, 1.0, canvas.bleed(canvas.of(arms)))

    def skin_object(self, faces):
        """The skin as an object in the scene that pictures are baked from, without what lies under clothes."""
        source = self.source
        if self.flesh is None:
            body = bake.add_object("Body", self.h.v, source.faces[faces])
            uv = source.uvs[source.face_uvs[faces]]
            same = source.faces[faces][:, 2] == source.faces[faces][:, 3]
            bake.set_uv(body.data, "Skin", uv.reshape(-1, 2) if not same.any() else np.concatenate([u[:3] if s else u for u, s in zip(uv, same)]))
            return body
        # The finest skin, with what the game draws of it: its normals are those of the coarser one, spread between them.
        finest = len(self.flesh.meshes) - 1
        v, quads, _, lies_on = self.flesh.level(finest)
        seen = np.isin(self.body_faces[lies_on], faces)
        body = bake.add_object("Body", v, quads[seen])
        corners = source.uvs[source.face_uvs[self.body_faces]]
        for _ in range(finest):
            corners = surface.quartered(corners)
        bake.set_uv(body.data, "Skin", corners[seen].reshape(-1, 2))
        coarse, coarse_quads, _, _ = self.flesh.level(1)
        drawn = Piece(coarse, coarse_quads).normals()
        for k in range(1, finest):
            drawn = refine(drawn, self.flesh.meshes[k][1], drawn)[2]
        near, wide = self.flesh.curves(14, 40)
        # Only the narrow folds are painted dark, not all of what lies between two muscles, or he would seem to be striped.
        relief = np.clip((near - 0.0002) / 0.0020, 0, 1) * 0.72 - np.clip((-near - 0.0003) / 0.0014, 0, 1) ** 1.3
        hollow = 1 - np.exp(-np.maximum(-wide - 0.0001, 0) / 0.0009)
        self.form = dict(Spots=v, Drawn=drawn, Sculpted=Piece(v, quads).normals(), Relief=np.stack([relief, hollow, hollow], 1))
        return body

    def drawn_skin(self, faces, normals, morphs, shifted):
        """The skin that the game draws, as vertices, faces, their corners in the texture, normals, weights and expressions."""
        source, h = self.source, self.h
        if self.flesh is None:
            return h.v, source.faces[faces], source.uvs[source.face_uvs[faces]], normals, self.pad(self.w), {m: (morphs[m], shifted[m]) for m in morphs}
        v, quads, w, lies_on = self.flesh.level(1)
        seen = np.isin(self.body_faces[lies_on], faces)
        n = Piece(v, quads).normals()
        coarse = self.flesh.meshes[0][1]
        moves = {}
        for m, d in morphs.items():
            d = refine(d[self.body_vertices], coarse)[0]
            moves[m] = d, Piece(v + d, quads).normals() - n
        return v, quads[seen], surface.quartered(source.uvs[source.face_uvs[self.body_faces]])[seen], n, self.pad(w), moves

    def write(self, path, faces, normals, worn, strands, glows):
        source, h = self.source, self.h
        out = glb.Glb(self.stature)
        out.skeleton(self.sk)
        w = self.pad(self.w)
        morphs = self.morphs()
        shifted = {}
        for name, d in morphs.items():
            v = h.v
            h.v = v + d
            shifted[name] = h.normals(self.body_faces) - normals
            h.v = v

        def surface_from(v, quads, uv, n, w, material, moves=None, colors=None):
            tri = np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]]).reshape(-1)
            tuv = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]]).reshape(-1, 2)
            keys = np.concatenate([tri[:, None], np.round(tuv * 8192)], 1).astype(np.int64)
            _, first, inverse = np.unique(keys, axis=0, return_index=True, return_inverse=True)
            vi, tuv = tri[first], tuv[first]
            t = inverse.reshape(-1, 3)
            t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
            s = dict(positions=v[vi], normals=n[vi], uvs=np.stack([tuv[:, 0], 1 - tuv[:, 1]], 1), triangles=t, material=out.material(material), **self.influences(w[vi]))
            if colors is not None:
                s["colors"] = colors[vi]
            if moves is not None:
                s["morphs"] = [(way[vi], normal[vi]) for way, normal in moves.values()]
            return s

        still = np.zeros((len(h.v), 3))

        def part_of_face(faces, material, colors=None):
            return surface_from(h.v, source.faces[faces], source.uvs[source.face_uvs[faces]], h.normals(faces), w, material, {m: (morphs[m], still) for m in morphs}, colors)

        skin_v, skin_quads, skin_uv, skin_n, skin_w, moves = self.drawn_skin(faces, normals, morphs, shifted)
        head = (skin_w[:, rig.index["Head"]] > 0.02)[skin_quads].any(1)
        surfaces = [surface_from(skin_v, skin_quads[head], skin_uv[head], skin_n, skin_w, "Skin", moves)]
        mouth = np.concatenate([source.faces_of(g) for g in ("helper-upper-teeth", "helper-lower-teeth", "helper-tongue")])
        colors = np.ones((len(h.v), 4))
        colors[source.vertices_of("helper-upper-teeth"), :3] = colors[source.vertices_of("helper-lower-teeth"), :3] = skin.rgb("#efe6d6")
        colors[source.vertices_of("helper-tongue"), :3] = skin.rgb("#b0524e")
        for g in ("helper-upper-teeth", "helper-lower-teeth"):
            i = source.vertices_of(g)
            z = h.v[i, 2]
            colors[i, :3] *= (0.35 + 0.65 * smoothstep(np.percentile(z, 5), np.percentile(z, 80), z))[:, None]
            # Teeth at the sides can lie in the shadow of the cheeks, where they would otherwise glint at the corners of the mouth.
            colors[i, :3] *= lerp(1.0, self.look.get("side_teeth", 1.0), smoothstep(0.006, 0.018, np.abs(h.v[i, 0])))[:, None]
        if self.sculpted or self.mouth:
            # The tongue sinks into the dark of the mouth as the teeth do.
            i = source.vertices_of("helper-tongue")
            z = h.v[i, 2]
            colors[i, :3] *= (0.15 + 0.4 * smoothstep(np.percentile(z, 40), np.percentile(z, 98), z))[:, None]
            # Nothing inside glints: no light reaches there from behind (the alpha of the colors, see CharacterMouth).
            colors[source.vertices_of("helper-upper-teeth"), 3] = colors[source.vertices_of("helper-lower-teeth"), 3] = colors[i, 3] = 0
        surfaces.append(part_of_face(mouth, "Mouth", colors))
        if self.lashes:
            lash = np.concatenate([source.faces_of(f"helper-{s}-eyelashes-{k}") for s in "lr" for k in self.lashes])
            surfaces.append(part_of_face(lash, "Lashes"))
        for piece in (q for q in self.pieces if q.surface == "Face"):
            # Things that grow out of the face, such as tusks, move with one place of it.
            t = np.concatenate([piece.f[:, :3], piece.f[piece.f[:, 3] >= 0][:, [0, 2, 3]]])
            surfaces.append(dict(positions=piece.v, normals=piece.normals(), uvs=piece.fit, triangles=t, material=out.material("Mouth"), colors=np.c_[np.broadcast_to(piece.looks["colors"], (len(piece.v), 3)), np.ones(len(piece.v))],
                                 morphs=[(np.tile(morphs[m][piece.follows], (len(piece.v), 1)), np.zeros((len(piece.v), 3))) for m in morphs], **self.influences(piece.w)))
        self.shade_strands(strands)
        follows = [q for q in strands if q.looks.get("moves")]
        if follows:
            # A beard goes with what the mouth does.
            surfaces.append(self.merged([self.with_face(self.strand_surface(q), q, morphs, shifted) for q in follows], out.material("Hair")))
        strands = [q for q in strands if not q.looks.get("moves")]
        out.mesh("Face", surfaces, morph_names=list(morphs))
        plain = ~head
        if self.bends:
            # Only the skin around the shoulders has these shapes, one of each kind for each arm.
            shapes = {f"{side}{name}": tuple(x * (skin_v[:, :1] * s > 0) for x in (way, normal)) for name, (way, normal, _) in self.bends.items() for side, s in (("Left", 1), ("Right", -1))}
            bent = (sum(np.abs(way).sum(1) for way, _ in shapes.values()) > 1e-6)[skin_quads].any(1) & ~head
            out.mesh("Shoulders", [surface_from(skin_v, skin_quads[bent], skin_uv[bent], skin_n, skin_w, "Skin", shapes, self.opened(skin_v, skin_quads, skin_uv))], morph_names=list(shapes))
            plain &= ~bent
        if plain.any():
            out.mesh("Body", [surface_from(skin_v, skin_quads[plain], skin_uv[plain], skin_n, skin_w, "Skin")])
        eyes = self.eyeballs()
        out.mesh("Eyes", [self.surface_of(surface.join(eyes), out.material("Eyes"), uv="fit")])
        for mesh_name, kinds in (("Outfit", ("Outfit", "Cloth")), ("Weapon", ("Weapon",))):
            parts = []
            for kind in kinds:
                chosen = [p for p in worn if p.surface == kind]
                if chosen:
                    parts.append(self.merged([p.baked for p in chosen], out.material("Cloth" if kind == "Cloth" else "Outfit", double=kind == "Cloth")))
            if parts:
                out.mesh(mesh_name, parts)
        if strands:
            parts = []
            for kind in ("Hair", "Fur"):
                chosen = [p for p in strands if p.surface == kind]
                if chosen:
                    parts.append(self.merged([self.strand_surface(p) for p in chosen], out.material(kind)))
            out.mesh("Hair", parts)
        for in_hand in (False, True):
            chosen = [p for p in glows if bool(p.looks.get("held")) == in_hand]
            if chosen:
                out.mesh("WeaponGlow" if in_hand else "Glow", [self.merged([self.strand_surface(p) for p in chosen], out.material("Glow"))])
        if self.clips:
            self.clips.write(out)
        out.save(path)
        self.report(path, out)

    def opened(self, v, quads, uv, share=0.85):
        """How the skin around the shoulders is painted once an arm is spread or raised, when what is dark between arm and chest lies in the open: in the color of what surrounds it. The last value tells how much that counts, upward from a half for the left arm and downward for the right one."""
        where = np.max([where for _, _, where in self.bends.values()], 0) * share
        size = self.painted.shape[0] // 256
        coarse = self.painted.reshape(256, size, 256, size, 3).mean((1, 3))
        column, row = np.clip((np.stack([uv[..., 0], 1 - uv[..., 1]]) * 256).astype(int), 0, 255)
        i, color = quads.reshape(-1), coarse[row, column].reshape(-1, 3)
        color = np.stack([np.bincount(i, c, len(v)) for c in color.T], 1) / np.maximum(np.bincount(i, minlength=len(v)), 1)[:, None]
        return np.c_[self.flesh.filled(color, where), 0.5 + 0.5 * where * np.sign(v[:, 0])]

    def report(self, path, out):
        total = 0
        lines = []
        for m in out.json["meshes"]:
            count = sum(out.json["accessors"][p["indices"]]["count"] // 3 for p in m["primitives"])
            total += count
            lines.append(f"{m['name']} {count}")
        print(f"{self.name}: {total} triangles ({', '.join(lines)}), {len(self.sk.names)} bones, {os.path.getsize(path) // 1024} KiB")

    def influences(self, w):
        order = np.argsort(-w, 1)[:, :4]
        share = np.take_along_axis(w, order, 1)
        share[share < 0.004] = 0
        order[share == 0] = 0
        return dict(joints=order, weights=share / np.maximum(share.sum(1, keepdims=True), 1e-9))

    def surface_of(self, piece, material, uv="fit"):
        f = piece.f
        tri = np.concatenate([f[:, :3], f[f[:, 3] >= 0][:, [0, 2, 3]]])
        return dict(positions=piece.v, normals=piece.normals(), uvs=piece.fit, triangles=tri, material=material, **self.influences(piece.w))

    def object_surface(self, piece):
        """A baked part, read back from the scene with its layout and its hard edges."""
        mesh = piece.object.data
        mesh.calc_loop_triangles()
        loops = np.empty(len(mesh.loop_triangles) * 3, np.int32)
        mesh.loop_triangles.foreach_get("loops", loops)
        vertex = np.empty(len(mesh.loops), np.int32)
        mesh.loops.foreach_get("vertex_index", vertex)
        uv = np.empty(len(mesh.loops) * 2, np.float32)
        mesh.uv_layers["Atlas"].data.foreach_get("uv", uv)
        n = np.empty(len(mesh.loops) * 3, np.float32)
        mesh.corner_normals.foreach_get("vector", n)
        n = n.reshape(-1, 3)[loops]
        n = np.stack([n[:, 0], n[:, 2], -n[:, 1]], 1)
        uv = uv.reshape(-1, 2)[loops]
        return self.unique(vertex[loops], n, np.stack([uv[:, 0], 1 - uv[:, 1]], 1), piece)

    def strand_surface(self, piece):
        quads = piece.f[:, 3] >= 0
        corners = np.concatenate([piece.f[:, :3], piece.f[quads][:, [0, 2, 3]]]).reshape(-1)
        if piece.uv is not None:
            uv = np.concatenate([piece.uv[:, :3], piece.uv[quads][:, [0, 2, 3]]]).reshape(-1, 2)
        else:
            uv = piece.fit[corners]
        return self.unique(corners, piece.normals()[corners], uv, piece)

    def unique(self, vertex, n, uv, piece):
        keys = np.concatenate([vertex[:, None], np.round(n * 200), np.round(uv * 8192)], 1).astype(np.int64)
        _, first, inverse = np.unique(keys, axis=0, return_index=True, return_inverse=True)
        v = vertex[first]
        colors = piece.looks.get("colors")
        out = dict(positions=piece.v[v], normals=n[first], uvs=uv[first], triangles=inverse.reshape(-1, 3), w=piece.w[v])
        if colors is not None:
            c = np.broadcast_to(np.asarray(colors, float), (len(piece.v), np.shape(colors)[-1]))[v]
            out["colors"] = c if c.shape[1] == 4 else np.c_[c, np.ones(len(c))]
        if piece.surface in ("Hair", "Fur"):
            along = piece.along if piece.along is not None else np.tile((0, -1.0, 0), (len(piece.v), 1))
            t, k = along[v], n[first]
            t = unit(t - k * (t * k).sum(1, keepdims=True) + 1e-9)
            out["tangents"] = np.c_[t, np.ones(len(t))]
        return out

    def with_face(self, part, piece, morphs, shifted):
        """Gives a part of the hair the expressions of the skin below it. A lock goes with the place it grows from (its anchor), and one that lies along the face with every place of a line below it."""
        if not hasattr(self, "face_tree"):
            index = self.body_vertices[self.w[self.body_vertices, rig.index["Head"]] > 0.3]
            self.face_tree = KDTree(len(index)), index
            for i, k in enumerate(index):
                self.face_tree[0].insert(Vector(self.h.v[k]), i)
            self.face_tree[0].balance()
        tree, index = self.face_tree
        spots = part["positions"] if piece.anchor is None else np.atleast_2d(piece.anchor)
        moved = {m: np.zeros((len(spots), 3)) for m in morphs}
        for i, q in enumerate(spots):
            found = tree.find_n(Vector(q), 6)
            share = np.array([1 / (f[2] + 0.002) ** 2 for f in found])
            at = index[[f[1] for f in found]]
            for m in morphs:
                moved[m][i] = share @ morphs[m][at] / share.sum()
        count = len(part["positions"])
        if len(spots) not in (1, count):
            # All that lies across a lock goes the same way, and what follows it goes nearly that way.
            near = np.linalg.norm(part["positions"][:, None] - spots, axis=2).argmin(1)
            for d in moved.values():
                for _ in range(6):
                    d[1:-1] = (d[:-2] + d[2:] + 2 * d[1:-1]) / 4
            moved = {m: d[near] for m, d in moved.items()}
        part["morphs"] = [(np.broadcast_to(moved[m], (count, 3)).copy(), np.zeros((count, 3))) for m in morphs]
        return part

    def merged(self, parts, material):
        count, tris = 0, []
        for p in parts:
            tris.append(p["triangles"] + count)
            count += len(p["positions"])
        out = {k: np.concatenate([p[k] for p in parts]) for k in ("positions", "normals", "uvs")}
        if all("colors" in p for p in parts):
            out["colors"] = np.concatenate([p["colors"] for p in parts])
        if all("tangents" in p for p in parts):
            out["tangents"] = np.concatenate([p["tangents"] for p in parts])
        if all("morphs" in p for p in parts):
            out["morphs"] = [tuple(np.concatenate([p["morphs"][k][j] for p in parts]) for j in (0, 1)) for k in range(len(parts[0]["morphs"]))]
        return dict(**out, triangles=np.concatenate(tris), material=material, **self.influences(np.concatenate([p["w"] for p in parts])))

    def shade_strands(self, strands):
        """Darkens hair and fur where it lies deep among the rest, into its vertex colors."""
        everything = surface.join([Piece(p.v, p.f) for p in self.pieces] + [Piece(self.h.v[self.body_vertices], self.lookup[self.source.faces[self.body_faces]])])
        polygons = [[i for i in f if i >= 0] for f in everything.f.tolist()]
        tree = BVHTree.FromPolygons([Vector(p) for p in everything.v], polygons)
        rng = np.random.default_rng(2)
        rays = unit(rng.normal(size=(20, 3)))
        for p in strands:
            n = p.normals()
            shade = np.ones(len(p.v))
            for i in range(len(p.v)):
                d = unit(rays + n[i] * 1.1)
                o = p.v[i] + n[i] * 0.003
                open_rays = 0.0
                for r in d:
                    hit = tree.ray_cast(Vector(o), Vector(r), 0.16)[3]
                    open_rays += 1 if hit is None else hit / 0.16 * 0.8
                shade[i] = open_rays / len(d)
            c = np.asarray(p.looks["colors"], float)
            c = np.array(np.broadcast_to(c, (len(p.v), c.shape[-1])))
            low = p.looks.get("least_light", 0.32)
            c[:, :3] *= (low + (1.07 - low) * smoothstep(0.0, 0.8, shade))[:, None]
            p.looks["colors"] = c
