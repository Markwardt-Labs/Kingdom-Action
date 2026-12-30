"""Paints skin, faces and eyes as textures in the way of hand-painted game art.

Supports build.py and is not run directly. What to paint is found by where a texel lies on the unshaped base mesh, so it fits every face.
"""
import math
import os

import numpy as np
from PIL import Image, ImageFilter

from surface import Noise, lerp, smoothstep

here = os.path.dirname(os.path.abspath(__file__))


def rgb(text):
    """A color written as hex, as numbers from 0 to 1."""
    text = text.lstrip("#")
    return np.array([int(text[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0


class Canvas:
    """The skin texture's layout: for every texel the face it belongs to and where that lies on the base mesh."""

    def __init__(self, source, size=2048):
        self.size, self.source = size, source
        cache = os.environ.get("HUMAN_CACHE", "/tmp") + f"/canvas_{size}.npz"
        if os.path.exists(cache):
            pack = np.load(cache)
            self.corners, self.shares = pack["corners"], pack["shares"]
        else:
            self.corners, self.shares = self.raster(source, size)
            np.savez(cache, corners=self.corners, shares=self.shares)
        self.filled = self.corners[..., 0] >= 0
        # Everything is painted on the used texels alone, as flat lists of them.
        self.flat_corners = self.corners[self.filled]
        self.flat_shares = self.shares[self.filled]
        self.p = self.of(source.vertices)

    def raster(self, source, size):
        corners = -np.ones((size, size, 3), np.int32)
        shares = np.zeros((size, size, 3), np.float32)
        faces = source.faces_of("body")
        for face in faces:
            uv = source.uvs[source.face_uvs[face]] * size
            uv[:, 1] = size - uv[:, 1]
            index = source.faces[face]
            for t in ((0, 1, 2), (0, 2, 3)):
                a, b, c = uv[list(t)]
                det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
                if abs(det) < 1e-9:
                    continue
                x0, y0 = np.floor(np.minimum(np.minimum(a, b), c) - 1).astype(int)
                x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c) + 1).astype(int)
                x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, size), min(y1, size)
                if x1 <= x0 or y1 <= y0:
                    continue
                X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
                s = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / det
                u = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / det
                inside = (s >= -0.02) & (u >= -0.02) & (s + u <= 1.02)
                part = corners[y0:y1, x0:x1]
                part[inside] = index[list(t)]
                shares[y0:y1, x0:x1][inside] = np.stack([1 - s - u, s, u], -1)[inside]
        return corners, shares

    def of(self, values):
        """Values given per vertex, for every used texel."""
        s = self.flat_shares.reshape(self.flat_shares.shape + (1,) * (values.ndim - 1))
        return (values.astype(np.float32)[self.flat_corners] * s).sum(1)

    def sheet(self, values, empty=0.0):
        """A list over the used texels as a picture."""
        out = np.full((self.size, self.size) + values.shape[1:], empty, np.float32)
        out[self.filled] = values
        return out

    def bleed(self, image, rounds=8):
        """A list over the used texels as a picture, with colors carried past the edges of the islands so that no seam shows."""
        known = self.filled.copy()
        out = self.sheet(image)
        flat = out.ndim == 2
        if flat:
            out = out[..., None]
        for _ in range(rounds):
            total, count = np.zeros_like(out), np.zeros(known.shape)
            for axis, step in ((0, 1), (0, -1), (1, 1), (1, -1)):
                k = np.roll(known, step, axis)
                total += np.roll(out, step, axis) * k[..., None]
                count += k
            new = ~known & (count > 0)
            out[new] = total[new] / count[new][:, None]
            known |= new
        out[~known] = out[self.filled].mean(0)
        return out[..., 0] if flat else out


def curve_distance(x, y, points):
    """Distance to a line through points in the plane, and how far along it the nearest place is."""
    p = np.asarray(points, float)
    best, along = np.full(x.shape, 1e9), np.zeros(x.shape)
    lengths = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    for i in range(len(p) - 1):
        a, e = p[i], p[i + 1] - p[i]
        t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / (e @ e), 0, 1)
        d = np.hypot(x - a[0] - t * e[0], y - a[1] - t * e[1])
        near = d < best
        best = np.where(near, d, best)
        along = np.where(near, (lengths[i] + t * (lengths[i + 1] - lengths[i])) / lengths[-1], along)
    return best, along


def spline(points, count=40):
    """More points on a smooth curve through a few in the plane."""
    from surface import catmull
    return catmull(np.asarray(points, float), count)


# Where muscles meet on the base mesh: grooves on the torso as (distance from the middle, height), on limbs as (degrees around, share of the way down).
torso_front = {
    "chest": [([(0, 5.45), (0, 4.5), (0, 3.7)], 0.12, 0.75), ([(0.1, 3.7), (0.45, 3.47), (0.9, 3.47), (1.2, 3.85), (1.42, 4.5), (1.62, 4.95)], 0.10, 1.0), ([(1.22, 5.45), (1.5, 5.12), (1.66, 4.85)], 0.09, 0.7)],
    "collar": [([(0.18, 5.42), (0.7, 5.44), (1.25, 5.38)], 0.08, 0.6)],
    "belly": [([(0, 3.65), (0, 2.6), (0, 1.0)], 0.08, 0.75), ([(0.03, 3.12), (0.35, 3.1), (0.64, 3.2)], 0.065, 0.8), ([(0.03, 2.58), (0.35, 2.55), (0.66, 2.62)], 0.065, 0.8), ([(0.03, 2.03), (0.35, 2.0), (0.64, 2.05)], 0.065, 0.7),
              ([(0.7, 3.38), (0.76, 2.7), (0.74, 2.0), (0.58, 1.2), (0.38, 0.6)], 0.085, 0.9), ([(1.4, 1.95), (1.02, 1.4), (0.62, 0.72), (0.38, 0.25)], 0.09, 0.8)],
    "ribs": [([(0.84, 3.2), (1.05, 3.28), (1.3, 3.5)], 0.055, 0.7), ([(0.84, 2.85), (1.05, 2.9), (1.26, 3.08)], 0.055, 0.65), ([(0.86, 2.48), (1.05, 2.52), (1.22, 2.66)], 0.055, 0.55)],
}
torso_back = [([(0, 5.8), (0, 4.0), (0, 1.3)], 0.12, 1.0), ([(0.1, 3.2), (0.42, 4.2), (0.95, 4.95), (1.4, 5.25)], 0.10, 0.75), ([(0.5, 4.5), (0.95, 4.2), (1.45, 4.35)], 0.09, 0.7),
              ([(0.22, 2.2), (0.68, 2.65), (1.05, 3.3), (1.32, 4.05)], 0.10, 0.7), ([(0.36, 3.3), (0.42, 2.5), (0.28, 1.9)], 0.08, 0.6)]
limb_lines = {
    "upperarm": [([(15, 0.02), (45, 0.25), (85, 0.46)], 0.07, 1.0), ([(165, 0.02), (135, 0.25), (95, 0.46)], 0.07, 0.9), ([(88, 0.46), (80, 0.75), (70, 0.98)], 0.06, 0.8), ([(-75, 0.18), (-80, 0.6), (-75, 0.98)], 0.07, 0.8),
                 ([(150, 0.42), (165, 0.62), (150, 0.86)], 0.055, 0.6), ([(-30, 0.9), (0, 0.97), (40, 0.92)], 0.055, 0.5)],
    "lowerarm": [([(75, -0.05), (60, 0.3), (40, 0.72)], 0.055, 0.8), ([(-30, 0.05), (-20, 0.4), (-5, 0.8)], 0.055, 0.6), ([(140, 0.0), (130, 0.35), (110, 0.7)], 0.055, 0.7), ([(-110, 0.05), (-100, 0.4), (-90, 0.7)], 0.055, 0.5)],
    "thigh": [([(55, 0.0), (0, 0.3), (-55, 0.75)], 0.09, 0.7), ([(45, 0.2), (35, 0.55), (25, 0.86)], 0.08, 0.8), ([(-15, 0.5), (-22, 0.75), (-10, 0.9)], 0.075, 0.8), ([(100, 0.08), (98, 0.5), (95, 0.86)], 0.09, 0.7), ([(180, 0.2), (180, 0.6), (180, 0.92)], 0.09, 0.6)],
    "calf": [([(180, 0.1), (180, 0.28), (180, 0.44)], 0.07, 0.7), ([(125, 0.36), (155, 0.44), (180, 0.42)], 0.06, 0.7), ([(-125, 0.4), (-155, 0.48), (180, 0.46)], 0.06, 0.6), ([(18, 0.08), (15, 0.4), (8, 0.85)], 0.055, 0.6), ([(75, 0.08), (72, 0.35), (80, 0.6)], 0.06, 0.6)],
}
limb_joints = {"upperarm": ("shoulder", "elbow"), "lowerarm": ("elbow", "hand"), "thigh": ("upper-leg", "knee"), "calf": ("knee", "ankle")}


class Painter:
    """One skin being painted. Colors are in the space of the screen."""

    def __init__(self, canvas, look, occlusion=None, relief=None, lit=None, hollow=None):
        self.c, self.look = canvas, look
        self.noise = Noise(look.get("seed", 1))
        p = canvas.p
        self.x, self.y, self.z = p[:, 0], p[:, 1], p[:, 2]
        self.ax = np.abs(self.x)
        size = len(p)
        self.color = np.zeros((size, 3), np.float32) + rgb(look["skin"]).astype(np.float32)
        self.rough = np.full(size, look.get("roughness", 0.55), np.float32)
        self.height = np.zeros(size, np.float32)
        self.hair_mask = np.zeros(size, np.float32)
        # How much of the gloss and of the light from behind each place catches.
        self.bare = np.ones(size, np.float32)
        self.occlusion = None if occlusion is None else occlusion[canvas.filled]
        self.relief = None if relief is None else relief[canvas.filled]
        self.lit = None if lit is None else lit[canvas.filled]
        self.hollow = None if hollow is None else hollow[canvas.filled]
        joint = lambda n: source_joint(canvas.source, n)
        self.eye = joint("joint-l-eye")
        self.head = canvas.of(canvas.source.weights[:, canvas.source.bones.index("head")])
        self.front = self.head * smoothstep(0.35, 0.75, self.z)

    def mask(self, name):
        """One of the painted masks that come with the base mesh."""
        m = Image.fromarray(self.c.source.masks[name]).resize((self.c.size, self.c.size), Image.LANCZOS)
        return (np.array(m) / 255.0).astype(np.float32)[self.c.filled]

    def tint(self, amount, color, multiply=False):
        """Lays a color over what is there, as strongly as the amount says at each texel."""
        color = rgb(color) if isinstance(color, str) else np.asarray(color, float)
        a = np.clip(amount, 0, 1)[..., None]
        self.color = self.color * (1 - a + a * color) if multiply else self.color * (1 - a) + color * a

    def spot(self, center, radius, power=1.0):
        """A soft round spot on the base mesh, on both sides of the body."""
        c = np.asarray(center, float)
        d = np.sqrt((self.ax - abs(c[0])) ** 2 + (self.y - c[1]) ** 2 + (self.z - c[2]) ** 2)
        return np.clip(1 - d / radius, 0, 1) ** power

    def paint(self):
        k, p = self.look, self.c.p
        n = self.noise
        deep = rgb(k.get("shade", "#8a4a30"))
        base = rgb(k["skin"])
        large = n.rough(p, 0.9, 3)
        fine = n.rough(p, 9.0, 3)
        self.color *= (1 + 0.035 * large + 0.018 * fine)[..., None]
        flush = k.get("flush", 0.16)
        warm = k.get("blush_color", "#c8553d")
        weight = lambda b: self.c.of(self.c.source.weights[:, self.c.source.bones.index(b)])
        for a, b in (("upperarm_l", "lowerarm_l"), ("upperarm_r", "lowerarm_r"), ("thigh_l", "calf_l"), ("thigh_r", "calf_r")):
            m = weight(a) * weight(b) * 4
            self.tint(m * flush * 1.1, warm)
        for s in "lr":
            fingers = sum(weight(f"{f}_0{i}_{s}") for f in ("thumb", "index", "middle", "ring", "pinky") for i in (2, 3))
            self.tint(fingers * flush * 1.3, warm)
            self.tint(weight(f"hand_{s}") * flush * 0.5, warm)
        self.tint(self.mask("ears") * flush * 1.6, warm)
        if k.get("muscle"):
            self.muscles(k["muscle"], k.get("muscle_parts", ("chest", "collar", "belly", "ribs", "back", "limbs")))
        if self.relief is not None:
            r = np.clip(self.relief, -1.3, 1)
            self.tint(np.clip(-r, 0, 1) * k.get("cavity", 0.6) * lerp(1.0, k.get("face_cavity", 1.0), self.front), deep, True)
            shine = k.get("shine", 0.3) * lerp(1.0, k.get("face_shine", 1.0), self.front)
            self.tint(np.clip(r, 0, 1) * shine, np.minimum(base * 1.28 + 0.05, 1))
        if self.hollow is not None:
            self.tint(self.hollow * k.get("hollow", 0.0) * (1 - self.front), deep, True)
        if self.lit is not None:
            # A light from above that is painted into the skin keeps its forms where the light of the game is flat. An upright place that lies open gets 1 of it and stays as it is.
            form = k.get("form", 0.5) * lerp(1.0, k.get("face_form", 1.0), self.front)
            # It never gets quite dark, or what lies in the shade would be one flat patch.
            self.tint(0.92 - 0.92 * np.exp((np.clip(self.lit, 0, 1) ** 1.25 - 1) * form * 1.4), k.get("form_shade", deep), True)
            self.tint(np.clip((self.lit - 1) / 0.8, 0, 1) * form * 0.55, np.minimum(base * 1.24 + 0.04, 1))
        self.face()
        for layer in k.get("layers", []):
            layer(self)
        nails = np.maximum(self.mask("fingernails"), self.mask("toenails"))
        self.tint(nails * 0.8, k.get("nails", "#e0a890"))
        self.rough = lerp(self.rough, 0.3, nails)
        if self.occlusion is not None:
            o = np.clip(self.occlusion, 0, 1)
            self.color *= lerp(np.maximum(deep * 0.75, 0.12), 1, smoothstep(0.05, 0.85, o)[..., None])
            # What lies deep does not shine, so that light catches on what stands out.
            buried = smoothstep(0.95, 0.55, o) if self.relief is None else np.maximum(smoothstep(0.95, 0.55, o), np.clip(-1.5 * self.relief, 0, 1))
            self.rough = lerp(self.rough, 0.9, buried * k.get("matte", 0.0))
        if self.hollow is not None:
            # A hollow that shone would seem to stand out.
            self.bare *= 1 - self.hollow * (1 - self.front)
        self.color = np.clip(self.color, 0, 1)
        return self

    def muscles(self, amount, parts):
        """Carves and paints the lines between the muscles."""
        source, groove, bulge = self.c.source, np.zeros_like(self.x), np.zeros_like(self.x)
        weight = lambda b: self.c.of(source.weights[:, source.bones.index(b)])

        def line(d, width, strength, where):
            nonlocal groove, bulge
            groove = np.maximum(groove, np.exp(-(d / width) ** 2) * strength * where)
            bulge = np.maximum(bulge, np.exp(-((d - 2.4 * width) / (1.5 * width)) ** 2) * strength * where)

        torso = sum(weight(b) for b in ("pelvis", "spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r"))
        wobble = 0.03 * self.noise(self.c.p, 2.2)
        front, back = torso * smoothstep(-0.05, 0.35, self.z), torso * smoothstep(0.05, -0.35, self.z)
        for part, lines in torso_front.items():
            if part in parts:
                for points, width, strength in lines:
                    d, t = curve_distance(self.ax + wobble, self.y + wobble, spline(points, 24))
                    line(d, width, strength * (1 - smoothstep(0.75, 1.0, np.abs(t * 2 - 1)) * 0.6), front)
        if "back" in parts:
            for points, width, strength in torso_back:
                d, t = curve_distance(self.ax + wobble, self.y + wobble, spline(points, 24))
                line(d, width, strength * (1 - smoothstep(0.75, 1.0, np.abs(t * 2 - 1)) * 0.6), back)
        if "limbs" in parts:
            for limb, lines in limb_lines.items():
                a, b = (source_joint(source, f"joint-l-{j}") for j in limb_joints[limb])
                axis = b - a
                length = np.linalg.norm(axis)
                q = np.stack([self.ax, self.y, self.z], 1) - a
                along = q @ axis / length ** 2
                outward = np.array([-axis[1], axis[0], 0.0]) / np.hypot(axis[0], axis[1])
                rest = q - along[:, None] * axis
                angle = np.arctan2(rest @ outward, rest[:, 2])
                radius = np.linalg.norm(rest, axis=1)
                own = weight(f"{limb}_l") + weight(f"{limb}_r")
                size = np.average(radius, weights=own + 1e-9)
                own = own * smoothstep(0.02, 0.3, own)
                for points, width, strength in lines:
                    middle = math.radians(np.mean([p[0] if p[0] > -100 else p[0] + 360 for p in points]))
                    turn = (angle - middle + math.pi) % (2 * math.pi) - math.pi
                    flat = [((math.radians(p[0]) - middle + math.pi) % (2 * math.pi) - math.pi, p[1]) for p in points]
                    d, t = curve_distance(turn * size + wobble, along * length + wobble, spline([(x * size, y * length) for x, y in flat], 24))
                    line(d, width, strength * self.look.get("limb_muscle", 1.0) * (1 - smoothstep(0.7, 1.0, np.abs(t * 2 - 1)) * 0.7), own)
        self.height += (bulge * 0.35 - groove) * 0.0045 * amount
        extra = (bulge * 0.6 - groove * 0.62) * amount
        self.relief = extra if self.relief is None else np.clip(self.relief + extra, -1.4, 1.2)

    def face(self):
        k, ex, ey, ez = self.look, *self.eye
        front, ax, y = self.front, self.ax, self.y
        warm = k.get("blush_color", "#c8553d")
        u = (ax - ex) / ex
        v = (y - ey) / ex
        sides = 1 + 0.25 * self.noise(self.c.p, 6)
        self.u, self.v = u, v
        blush = k.get("blush", 0.3)
        self.tint(np.exp(-(((u - 0.42) / 0.55) ** 2 + ((v + 1.05) / 0.45) ** 2)) * blush * front * sides, warm)
        self.tint(np.exp(-((ax / ex / 0.38) ** 2 + ((v + 1.25) / 0.36) ** 2)) * k.get("nose", 0.14) * front, warm)
        self.tint(np.exp(-((ax / ex / 0.5) ** 2 + ((v + 3.5) / 0.4) ** 2)) * 0.1 * front, warm)
        # Eye sockets, shadow on the lids and a dark line along the lashes.
        lids = self.mask("eyelids")
        self.tint(np.exp(-((u / 0.62) ** 2 + ((v - 0.1) / 0.42) ** 2)) * k.get("socket", 0.22) * front, k.get("shade", "#8a4a30"))
        if "eyeshadow" in k:
            up = smoothstep(-0.05, 0.15, v) * (1 - smoothstep(0.34, 0.62, v)) * np.exp(-(np.maximum(np.abs(u - 0.04) - 0.36, 0) / 0.2) ** 2)
            self.tint(up * k.get("eyeshadow_amount", 0.6) * front, k["eyeshadow"])
        self.tint(lids * k.get("liner", 0.75) * front * lerp(k.get("lower_liner", 0.35), 1, smoothstep(-0.12, 0.02, v)), k.get("liner_color", "#2a130c"))
        # Brows: many short strokes along a curve.
        brow = k.get("brow", {})
        if brow is not None:
            line = spline(np.array(brow.get("line", [(-0.62, 0.66), (-0.2, 0.86), (0.3, 0.95), (0.86, 0.68)])), 40)
            d, t = curve_distance(u, v, line)
            half = brow.get("width", 0.115) * np.interp(t, [0, 0.12, 0.55, 1], [brow.get("head", 0.75), 1.0, 0.85, brow.get("tail", 0.18)])
            way = u * brow.get("slant", 0.9) + v * 0.75
            grain = 0.5 + 0.5 * np.sin(way * 62 + 3.0 * self.noise(self.c.p, 7))
            if "tufts" in brow:
                # Hairs that gather as unevenly as a brush would leave them.
                grain = np.clip(0.5 + 0.7 * self.noise(way * brow["tufts"]) + 0.35 * self.noise(way * brow["tufts"] * 2.3 + 9), 0, 1)
            body = (1 - smoothstep(half * 0.45, half * 1.15, d + brow.get("grain", 0.028) * grain)) * (1 - brow.get("fade", 0.0) * smoothstep(0.72, 0.97, t))
            self.hair_mask = np.maximum(self.hair_mask, body * front)
            self.tint(body * brow.get("amount", 0.9) * front, brow.get("color", k.get("hair_dark", "#3a2214")))
        # Lips.
        lips = self.mask("lips") * front
        soft = np.array(Image.fromarray((self.c.sheet(lips) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(self.c.size / 900)))[self.c.filled] / 255.0
        amount = k.get("lips_amount", 0.75)
        self.tint(soft * amount, k.get("lips", "#b5594a"))
        self.rough = lerp(self.rough, k.get("lips_rough", 0.35), soft)
        self.color *= (1 + 0.05 * self.noise(self.c.p * np.array([30, 3, 3.0]), 1.0) * soft)[..., None]
        inside = self.mask("inside-mouth")
        self.tint(inside, "#3a0f10")
        nostrils = np.exp(-(((ax / ex - 0.2) / 0.13) ** 2 + ((v + 1.62) / 0.1) ** 2)) * front * smoothstep(0, 1, 1)
        self.tint(nostrils * k.get("nostrils", 0.0), "#3a160e")
        beard = k.get("stubble", 0)
        if beard:
            jaw = smoothstep(-1.55, -2.0, v) * smoothstep(-6.4, -4.6, v) * self.head
            up = smoothstep(1.25, 1.75, u) * smoothstep(-0.1, -1.2, v) * self.head * smoothstep(-0.25, 0.1, self.z)
            m = np.maximum(jaw * smoothstep(-0.3, 0.25, self.z), up) * (1 - soft)
            m = m * (1 - np.exp(-((u + 0.1) / 0.5) ** 2 - ((v + 1.4) / 0.5) ** 2))
            grain = np.clip(0.75 + k.get("stubble_grain", 0.5) * self.noise(self.c.p, 45), 0, 1)
            self.tint(m * beard * grain, k.get("stubble_color", "#4a3226"))
        freckles = k.get("freckles", 0)
        if freckles:
            rng = np.random.default_rng(5)
            m = np.zeros_like(u)
            for _ in range(150):
                a, b = rng.normal(0, 0.95), -0.95 + rng.normal(0, 0.42)
                r = rng.uniform(0.022, 0.05)
                m = np.maximum(m, 1 - smoothstep(r * 0.6, r, np.hypot(self.x / ex - a * 1.4, v - b)))
            self.tint(m * freckles * front, k.get("freckle_color", "#9a4a24"))


def source_joint(source, name):
    c = source.cubes[name]
    index = c if isinstance(c[0], int) else [i for a, b in c for i in range(a, b + 1)]
    return source.vertices[index].mean(0)


def eye_texture(iris, dark=None, size=512, sclera="#e2d6cc", pupil=0.36, glow=0.0, radius=0.5):
    """The front half of an eyeball, seen from the front: the white, the iris with its rays, and light painted into it."""
    y, x = np.mgrid[0:size, 0:size]
    x, y = (x + 0.5) / size * 2 - 1, 1 - (y + 0.5) / size * 2
    r, a = np.hypot(x, y), np.arctan2(y, x)
    iris = rgb(iris)
    dark = rgb(dark) if dark else iris * 0.3
    noise = Noise(3)
    white = np.zeros((size, size, 3)) + rgb(sclera)
    white *= (1 - 0.32 * smoothstep(0.5, 1.0, r))[..., None]
    white = lerp(white, np.array([0.82, 0.55, 0.5]), (0.22 * smoothstep(0.55, 1.0, r))[..., None])
    R = radius
    q = r / R
    rays = 0.5 + 0.5 * noise(np.stack([np.cos(a) * 9, np.sin(a) * 9, q * 1.3], -1))
    color = lerp(iris * 1.15, dark, smoothstep(0.62, 1.0, q)[..., None])
    color = color * (0.72 + 0.6 * rays * smoothstep(0.3, 0.6, q))[..., None]
    # The lower half of an iris catches the light, the upper lies in the shadow of the lid.
    color *= (1.0 - 0.42 * smoothstep(-0.2, 0.75, y / R))[..., None]
    color += (iris * 0.55 + 0.1)[None, None] * (np.exp(-((x / R) ** 2 / 0.3 + (y / R + 0.52) ** 2 / 0.05)) * (q < 1))[..., None]
    color = lerp(color, np.array([0.015, 0.01, 0.015]), (1 - smoothstep(pupil - 0.03, pupil + 0.04, q))[..., None])
    out = lerp(color, white, smoothstep(0.96, 1.05, q)[..., None])
    out *= (1 - 0.35 * smoothstep(0.25, 0.75, y))[..., None]
    iris_share = 1 - smoothstep(0.94, 1.02, q)
    for cx, cy, cr, ca in ((0.17, 0.2, 0.105, 1.0), (-0.16, -0.17, 0.05, 0.7)):
        light = ca * (1 - smoothstep(cr * 0.75, cr, np.hypot(x - cx, y - cy)))
        out = lerp(out, 1.0, light[..., None])
        iris_share = iris_share * (1 - light)
    # The transparency is where the iris is not, which lets the game give it another color.
    return np.clip(np.dstack([out, 1 - iris_share * 0.98]), 0, 1)


def save(image, path, quality=92):
    """Writes numbers from 0 to 1 as a picture."""
    data = (np.clip(image, 0, 1) * 255 + 0.5).astype(np.uint8)
    picture = Image.fromarray(data)
    if path.endswith(".webp"):
        picture.save(path, quality=quality, method=5, exact=True)
    else:
        picture.save(path)


def spotless(image, much):
    """A picture without the small spots that are quite unlike everything around them: there the rays of the baker were caught in a fold. Lines stay as they are, for they go on."""
    x = image.reshape(image.shape[0], image.shape[1], -1).copy()
    far = max(2, len(x) // 512)
    ways = {(round(far * math.sin(math.tau * i / 16)), round(far * math.cos(math.tau * i / 16))) for i in range(16)}
    ring = np.stack([np.roll(x, way, (0, 1)) for way in ways])
    odd = ((x < ring.min(0) - much) | (x > ring.max(0) + much)).any(-1)
    x[odd] = np.median(ring[:, odd], 0)
    return x.reshape(image.shape)


def slopes(canvas, sheet):
    """How a picture changes from texel to texel, to the right and downward, looking no further than each island reaches."""
    out = []
    for axis in (1, 0):
        after, before = np.roll(canvas.filled, -1, axis), np.roll(canvas.filled, 1, axis)
        up, low = after & canvas.filled, before & canvas.filled
        shape = canvas.filled.shape + (1,) * (sheet.ndim - 2)
        step = np.where(up.reshape(shape), np.roll(sheet, -1, axis), sheet) - np.where(low.reshape(shape), np.roll(sheet, 1, axis), sheet)
        out.append(step / np.maximum(up.astype(float) + low, 1).reshape(shape))
    return out


def sculpted_map(canvas, height, spots, drawn, sculpted):
    """The normal map that makes a skin drawn with some normals look like the finer one it was sculpted as, with a height in meters on top. Pictures say for every texel where it is, the normal it is drawn with and the one it was sculpted with.
    The game works out the frame of the map from how the texture lies on the skin (bend in CharacterLight), so this does too."""
    unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)
    dot = lambda a, b: (a * b).sum(-1, keepdims=True)
    n, true = unit(drawn), unit(sculpted)
    right, down = slopes(canvas, spots)
    area = dot(n, np.cross(right, down))
    area = np.where(np.abs(area) < 1e-12, 1e-12, area)
    along, below = np.cross(down, n) / area, np.cross(n, right) / area
    # Where the skin is folded, one looks quite another way than the other. That is no form a light could show.
    true = unit(lerp(n, true, smoothstep(0.30, 0.65, dot(true, n))))
    rise, fall = slopes(canvas, canvas.sheet(height))
    true = unit(true - along * rise[..., None] - below * fall[..., None])
    most = np.sqrt(np.maximum(dot(along, along), dot(below, below)))
    flat = true - n * dot(true, n)
    m = unit(np.concatenate([dot(flat, right) * most, -dot(flat, down) * most, np.maximum(dot(true, n), 0.05)], -1))
    m = np.where(canvas.filled[..., None] & np.isfinite(m).all(-1, keepdims=True), m, (0, 0, 1.0))
    return spotless(canvas.bleed(m[canvas.filled]) * 0.5 + 0.5, 0.10)


def normal_map(canvas, height, shaped):
    """A normal map in the skin's layout from a height in meters and where each texel lies on the shaped body."""
    p, height = canvas.sheet(canvas.of(shaped)), canvas.sheet(height)
    du = (np.roll(p, -1, 1) - np.roll(p, 1, 1)) / 2
    dv = (np.roll(p, 1, 0) - np.roll(p, -1, 0)) / 2
    ok = canvas.filled & np.roll(canvas.filled, 1, 0) & np.roll(canvas.filled, -1, 0) & np.roll(canvas.filled, 1, 1) & np.roll(canvas.filled, -1, 1)
    hu = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / 2 / np.maximum(np.linalg.norm(du, axis=-1), 1e-5)
    hv = (np.roll(height, 1, 0) - np.roll(height, -1, 0)) / 2 / np.maximum(np.linalg.norm(dv, axis=-1), 1e-5)
    n = np.stack([-hu * ok, -hv * ok, np.ones_like(hu)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5
