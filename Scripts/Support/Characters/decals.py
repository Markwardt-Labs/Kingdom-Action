"""Pictures for cloth and leather that carries a pattern: borders, stripes, suns, scrolls. Transparent places of a picture are metal.

Supports build.py and is not run directly. Pictures are saved below a folder of their own while a character is being made.
"""
import math
import os
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

folder = tempfile.mkdtemp(prefix="decals-")
clear = 0


def color(text, metal=False):
    text = text.lstrip("#")
    return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4)) + (0 if metal else 255,)


class Decal:
    """A drawing on a piece of cloth. Places are given from 0 to 1 across and from 0 at the bottom to 1 at the top."""

    def __init__(self, name, base, width=1024, height=1024):
        self.name, self.w, self.h, self.s = name, width, height, 3
        self.image = Image.new("RGBA", (width * self.s, height * self.s), color(base))
        self.pen = ImageDraw.Draw(self.image)
        self.unit = min(width, height) * self.s

    def at(self, points):
        return [(x * self.w * self.s, (1 - y) * self.h * self.s) for x, y in points]

    def polygon(self, points, fill, metal=False):
        self.pen.polygon(self.at(points), fill=color(fill, metal))
        return self

    def line(self, points, fill, width=0.01, metal=False):
        """The width counts in shares of the shorter side."""
        p = self.at(points)
        w = max(int(width * self.unit), 1)
        self.pen.line(p, fill=color(fill, metal), width=w, joint="curve")
        for x, y in (p[0], p[-1]):
            self.pen.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=color(fill, metal))
        return self

    def disc(self, center, radius, fill, metal=False, outline=None):
        (x, y), = self.at([center])
        r = radius * self.unit
        self.pen.ellipse([x - r, y - r, x + r, y + r], fill=color(fill, metal) if fill else None, outline=color(*outline[:2]) if outline else None, width=int((outline[2] if outline else 0) * self.unit))
        return self

    def border(self, fill, width=0.05, metal=True, inset=0.0, sides="lrtb"):
        """Bands along the edges. The width counts in shares of the shorter side."""
        wx, wy = width * self.unit / (self.w * self.s), width * self.unit / (self.h * self.s)
        ix, iy = inset * self.unit / (self.w * self.s), inset * self.unit / (self.h * self.s)
        boxes = {"l": (ix, iy, ix + wx, 1 - iy), "r": (1 - ix - wx, iy, 1 - ix, 1 - iy), "b": (ix, iy, 1 - ix, iy + wy), "t": (ix, 1 - iy - wy, 1 - ix, 1 - iy)}
        for s in sides:
            a, b, c, d = boxes[s]
            self.polygon([(a, b), (c, b), (c, d), (a, d)], fill, metal)
        return self

    def sun(self, center, radius, fill="#e8b040", rays=16, metal=True, wavy=True):
        cx, cy = center
        k = self.unit / (self.w * self.s), self.unit / (self.h * self.s)
        self.disc(center, radius * 0.58, fill, metal)
        for i in range(rays):
            a = 2 * math.pi * i / rays
            long = radius * (1.0 if i % 2 == 0 else 0.82)
            half = math.pi / rays * 0.85
            points = []
            for s in np.linspace(0, 1, 10):
                sway = 0.16 * math.sin(s * math.pi * 1.6) * (1 if wavy else 0)
                r = radius * 0.62 + (long - radius * 0.62) * s
                points.append((r, a + sway - half * (1 - s) ** 0.8))
            for s in np.linspace(1, 0, 10):
                sway = 0.16 * math.sin(s * math.pi * 1.6) * (1 if wavy else 0)
                r = radius * 0.62 + (long - radius * 0.62) * s
                points.append((r, a + sway + half * (1 - s) ** 0.8))
            self.polygon([(cx + r * math.sin(t) * k[0], cy + r * math.cos(t) * k[1]) for r, t in points], fill, metal)
        return self

    def scroll(self, start, size, fill, turn=1, angle=0.0, width=0.012, metal=True, leaves=True):
        """A curling tendril."""
        k = self.unit / (self.w * self.s), self.unit / (self.h * self.s)
        points = []
        for s in np.linspace(0, 1, 60):
            a = angle + turn * s * 2.6 * math.pi
            r = size * (1 - s) ** 1.1
            points.append((r * math.cos(a), r * math.sin(a)))
        points = np.array(points) - points[0]
        path = [(start[0] + x * k[0], start[1] + y * k[1]) for x, y in points]
        for i in range(0, 58, 3):
            self.line(path[i:i + 5], fill, width * (1.15 - 0.6 * i / 58), metal)
        self.disc(path[-1], width * 1.3, fill, metal)
        if leaves:
            for i, side in ((14, 1), (26, -1), (38, 1)):
                x, y = path[i]
                d = np.array(points[i + 2]) - np.array(points[i - 2])
                d = d / max(np.linalg.norm(d), 1e-9)
                n = np.array([-d[1], d[0]]) * side * turn
                a, b = d * width * 1.6 + n * width * 3.6, n * width * 1.2 - d * width
                self.polygon([(x, y), (x + b[0] * k[0], y + b[1] * k[1]), (x + a[0] * k[0], y + a[1] * k[1]), (x + d[0] * width * 2.2 * k[0], y + d[1] * width * 2.2 * k[1])], fill, metal)
        return self

    def shade(self, seams, strength=0.35, width=0.02):
        """Soft darker lines, for painted folds and seams: a list of lines."""
        layer = Image.new("L", self.image.size, 0)
        pen = ImageDraw.Draw(layer)
        for line in seams:
            pen.line(self.at(line), fill=255, width=max(int(width * self.unit), 1), joint="curve")
        layer = layer.filter(ImageFilter.GaussianBlur(width * self.unit * 0.6))
        a = np.asarray(layer, np.float32)[..., None] / 255 * strength
        data = np.asarray(self.image, np.float32).copy()
        data[..., :3] *= 1 - a
        self.image = Image.fromarray(data.astype(np.uint8), "RGBA")
        self.pen = ImageDraw.Draw(self.image)
        return self

    def save(self):
        """The path of the finished picture, to be given as the decal of a piece."""
        path = os.path.join(folder, f"{self.name}.png")
        # Color and transparency are made smaller apart, or else the color would vanish where the picture is transparent.
        rgb = self.image.convert("RGB").resize((self.w, self.h), Image.LANCZOS)
        rgb.putalpha(self.image.getchannel("A").resize((self.w, self.h), Image.LANCZOS))
        rgb.save(path)
        return path
