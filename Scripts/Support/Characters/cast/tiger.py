"""Sigrun's great white tiger: a heavy body on chunky paws, a broad head in a thick ruff, dark stripes, pale blue eyes, and the studded collar she gave the cub."""
import math
import os

import numpy as np

import bake
import garments as g
import glb
import skin
import surface
from act import Keys, change, rotation
from person import Person
from sculpt import Bones, Clay, Reel, Strokes, aimed, along, reduced, spread, two_bones
from skin import rgb
from surface import Noise, Piece, catmull, lerp, smoothstep, sweep, unit

# The middle of the skull, how much larger the head is than it is drawn up below, how far the mouth stands open in the sculpted body, and how big the paws are.
skull, grown = np.array([0, 1.060, 0.77]), 1.15
gape = 27.0
paw_size = 1.09


def place(*q):
    """A place in the head, given from the middle of the skull."""
    return skull + np.array(q if len(q) > 1 else q[0], float) * grown


hinge = place(0, -0.050, -0.015)
eye_at, eye_size = np.array([0.074, 0.037, 0.092]), 0.034 * grown
tail = np.array([(0, 0.865, -0.665), (0, 0.81, -0.785), (0, 0.72, -0.885), (0, 0.61, -0.96), (0, 0.495, -1.02), (0, 0.39, -1.09), (0, 0.305, -1.18), (0, 0.255, -1.29), (0, 0.245, -1.41), (0, 0.28, -1.53)])

table = [("Hips", None, (0, 0.82, -0.46)), ("Spine", "Hips", (0, 0.84, -0.20)), ("Chest", "Spine", (0, 0.84, 0.06)), ("UpperChest", "Chest", (0, 0.82, 0.28)), ("Neck", "UpperChest", (0, 0.87, 0.45)),
         ("Head", "Neck", place(0, -0.045, -0.115)), ("Jaw", "Head", hinge), *((f"Tail_{i}", f"Tail_{i - 1}" if i else "Hips", q) for i, q in enumerate(tail[:-1])),
         ("LeftEar", "Head", place(0.118, 0.092, -0.058)), ("LeftEye", "Head", place(eye_at)), ("LeftLid", "Head", place(eye_at)),
         ("LeftShoulder", "UpperChest", (0.110, 0.88, 0.25)), ("LeftUpperArm", "LeftShoulder", (0.145, 0.63, 0.41)), ("LeftLowerArm", "LeftUpperArm", (0.162, 0.465, 0.235)), ("LeftHand", "LeftLowerArm", (0.156, 0.17, 0.295)), ("LeftFingers", "LeftHand", (0.158, 0.045, 0.405)),
         ("LeftUpperLeg", "Hips", (0.110, 0.755, -0.52)), ("LeftLowerLeg", "LeftUpperLeg", (0.162, 0.495, -0.345)), ("LeftFoot", "LeftLowerLeg", (0.156, 0.250, -0.645)), ("LeftToes", "LeftFoot", (0.158, 0.045, -0.535))]
bones = Bones(table)


def dropped(q, angle=gape):
    """A place on the lower jaw when the mouth stands open."""
    return (np.asarray(q, float) - hinge) @ rotation(0, angle, 0).T + hinge


# The body.

def sculpted():
    """The whole beast from simple volumes."""
    c = Clay()
    trunk = along([(-0.50, "Hips"), (-0.20, "Spine"), (0.07, "Chest"), (0.30, "UpperChest")])
    c.ball((0, 0.745, 0.19), (0.205, 0.250, 0.34), trunk, 0.08)
    c.ball((0, 0.715, -0.15), (0.178, 0.205, 0.34), trunk, 0.10)
    c.ball((0, 0.765, -0.46), (0.170, 0.205, 0.245), "Hips", 0.10)
    c.limb((0, 0.90, 0.28), (0, 0.905, -0.50), 0.085, 0.080, trunk, 0.10)
    c.ball((0, 0.70, 0.42), (0.155, 0.215, 0.155), "UpperChest", 0.08)
    c.limb((0, 0.80, 0.36), (0, 0.96, 0.64), 0.205, 0.175, along([(0.34, "UpperChest"), (0.52, "Neck"), (0.68, "Head")]), 0.09)
    c.ball((0, 0.80, 0.56), (0.135, 0.17, 0.12), along([(0.42, "UpperChest"), (0.58, "Neck")]), 0.07)
    # Shoulders and forelegs.
    c.ball((0.125, 0.79, 0.29), (0.095, 0.200, 0.150), "LeftShoulder", 0.07, rotation(0, 12, 0))
    c.limb((0.142, 0.64, 0.40), (0.160, 0.485, 0.245), 0.118, 0.098, "LeftUpperArm", 0.06)
    c.limb((0.162, 0.480, 0.240), (0.156, 0.19, 0.295), 0.098, 0.072, "LeftLowerArm", 0.05)
    c.ball((0.166, 0.40, 0.250), (0.070, 0.12, 0.085), "LeftLowerArm", 0.05)
    c.limb((0.156, 0.18, 0.295), (0.157, 0.075, 0.375), 0.072, 0.066, "LeftHand", 0.04)
    paw(c, (0.158, 0, 0.405), paw_size, "LeftHand", "LeftFingers")
    # Haunches and hind legs.
    c.limb((0.112, 0.745, -0.50), (0.158, 0.51, -0.365), 0.168, 0.104, "LeftUpperLeg", 0.08)
    c.limb((0.160, 0.505, -0.36), (0.156, 0.270, -0.625), 0.100, 0.057, "LeftLowerLeg", 0.05)
    c.ball((0.158, 0.44, -0.455), (0.062, 0.095, 0.095), "LeftLowerLeg", 0.05)
    c.limb((0.156, 0.255, -0.640), (0.157, 0.080, -0.560), 0.058, 0.058, "LeftFoot", 0.035)
    paw(c, (0.158, 0, -0.535), paw_size * 0.93, "LeftFoot", "LeftToes")
    for i in range(9):
        r = np.interp([i, i + 1], [0, 1, 3, 8, 9], [0.066, 0.050, 0.042, 0.040, 0.030])
        c.limb(tail[i], tail[i + 1], r[0], r[1], f"Tail_{i}", 0.05 if i == 0 else 0.02)
    # The floor flattens the soles.
    c.volumes.append(dict(distance=lambda p: p[:, 1], bone=None, blend=0.012, carve=True, both=False))
    head(c)
    return c


def paw(c, at, size, bone, toes):
    """A big round paw with four toes."""
    x, _, z = at
    c.ball((x, 0.058, z - 0.012), (0.092 * size, 0.062, 0.110 * size), bone, 0.04)
    for k, (side, ahead) in enumerate(((-0.064, 0.050), (-0.023, 0.076), (0.023, 0.076), (0.064, 0.050))):
        c.ball((x + side * size, 0.046, z + ahead * size), (0.032 * size, 0.046, 0.052 * size), toes, 0.012)


def head(c):
    """Broad and heavy: strong cheeks, a square muzzle, small round ears."""
    ball = lambda at, radii, bone, blend, turn=None, carve=False: c.ball(place(at), np.array(radii) * grown, bone, blend * grown, turn, carve)
    limb = lambda a, b, ra, rb, bone, blend, carve=False: c.limb(place(a), place(b), ra * grown, rb * grown, bone, blend * grown, carve)
    ball((0, 0.036, -0.030), (0.154, 0.124, 0.165), "Head", 0.06)
    ball((0, 0.072, 0.058), (0.116, 0.066, 0.075), "Head", 0.05)
    ball((0.108, -0.022, 0.030), (0.080, 0.078, 0.085), "Head", 0.05)
    ball((0.108, -0.085, -0.030), (0.076, 0.085, 0.090), "Head", 0.05)
    limb((0, 0.058, 0.095), (0, 0.006, 0.205), 0.054, 0.040, "Head", 0.045)
    ball((0, -0.036, 0.160), (0.084, 0.052, 0.080), "Head", 0.04)
    limb((0.042, 0.064, 0.133), (0.118, 0.092, 0.082), 0.020, 0.019, "Head", 0.040)
    limb((0.062, -0.010, 0.140), (0.122, 0.002, 0.090), 0.026, 0.026, "Head", 0.03)
    # The ruff.
    ball((0.156, -0.060, -0.060), (0.080, 0.158, 0.070), "Head", 0.05, rotation(0, 0, -10))
    ball((0.095, -0.165, -0.045), (0.082, 0.075, 0.070), "Head", 0.05)
    # Ears.
    turn = rotation(26, -10, 34)
    ball((0.136, 0.124, -0.066), (0.047, 0.052, 0.020), "LeftEar", 0.020, turn)
    ball((0.145, 0.131, -0.042), (0.032, 0.037, 0.026), None, 0.008, turn, carve=True)
    # Whisker pads and nose.
    ball((0.041, -0.045, 0.200), (0.051, 0.044, 0.050), "Head", 0.018)
    ball((0, 0.001, 0.240), (0.037, 0.019, 0.021), "Head", 0.012)
    ball((0.019, -0.004, 0.262), (0.0085, 0.0060, 0.010), None, 0.005, carve=True)
    limb((0, -0.016, 0.262), (0, -0.075, 0.252), 0.0032, 0.0040, None, 0.008, carve=True)
    # The lower jaw, made with the mouth open.
    low = lambda *q: dropped(place(q))
    c.limb(low(0.078, -0.082, -0.020), low(0.032, -0.108, 0.145), 0.044 * grown, 0.034 * grown, "Jaw", 0.03)
    c.ball(low(0, -0.107, 0.158), np.array((0.048, 0.036, 0.046)) * grown, "Jaw", 0.03, rotation(0, gape, 0))
    # The mouth between them, and the slits of the eyes.
    c.ball(dropped(place(mouth_at), gape * 0.48), np.array(mouth_size) * grown, None, 0.014, rotation(0, gape * 0.48, 0), carve=True)
    ball(eye_at + (0.004, -0.001, 0.032), (0.0310, 0.0150, 0.040), None, 0.005, rotation(20, 0, -19), carve=True)


mouth_at, mouth_size = (0, -0.086, 0.114), (0.054, 0.027, 0.136)


# Paint.

def stripes(c):
    """The dark strokes, a little different on both sides."""
    r = np.random.default_rng(11)
    s = Strokes()
    snap = lambda q: c.snapped(np.asarray(q, float), 12)

    def round_trunk(z, start, end, lean=0.0, width=0.014, side=1, bow=0.0, height=0.76):
        """A stroke down the flank, from an angle at the back to one near the belly."""
        a = np.radians(np.linspace(start, end, 7))
        t = np.linspace(0, 1, 7)
        d = np.stack([np.sin(a) * side, np.cos(a), a * 0], 1)
        o = np.stack([a * 0, np.full(7, height), z + lean * t + bow * np.sin(t * math.pi) + r.normal(size=7) * 0.004], 1)
        s.add(c.struck(o, d), 0.006, width * 1.55, 0.001, 22)

    for side in (1, -1):
        for k, z in enumerate(np.arange(0.17, -0.66, -0.092)):
            z = z + r.normal() * 0.008
            # Over the thighs they stop where the strokes of the legs begin.
            end = r.uniform(88, 128) if z > -0.42 else r.uniform(46, 58)
            lean = -0.05 + r.normal() * 0.02
            wide = r.uniform(0.011, 0.0165)
            round_trunk(z, r.uniform(3, 10), end, lean, wide, side, r.normal() * 0.012)
            if k % 2 == 0 and z > -0.42:
                # Two that meet at their ends.
                round_trunk(z - 0.036, 26, end * r.uniform(0.72, 0.86), lean, wide * 0.66, side, -0.016)
            if k % 3 == 1 and 0.0 > z > -0.42:
                round_trunk(z - 0.046 + lean, 158, r.uniform(104, 118), 0.02, 0.010, side)
        # Over the shoulder and down the neck.
        for z, end, wide in ((0.255, 104, 0.012), (0.335, 96, 0.013), (0.415, 100, 0.012)):
            round_trunk(z, r.uniform(4, 9), end, 0.02, wide, side, 0.018, 0.78 if z < 0.4 else 0.84)
        for t, end, wide in ((0.30, 88, 0.017), (0.72, 74, 0.015), (1.05, 62, 0.014)):
            a = np.radians(np.linspace(r.uniform(3, 8), end, 7))
            o = lerp(bones["Neck"], bones["Head"], t) - np.outer(np.linspace(0, 1, 7), (0, 0.02, 0.03))
            s.add(c.struck(o, np.stack([np.sin(a) * side, np.cos(a) * 0.80, np.cos(a) * -0.58], 1)), 0.005, wide, 0.001, 18)
        # The chest: strokes that point down to the middle.
        for y, out, wide in ((0.80, 0.165, 0.014), (0.715, 0.165, 0.016), (0.635, 0.145, 0.015), (0.56, 0.11, 0.012)):
            y += r.normal() * 0.008
            t = np.linspace(0, 1, 5)
            q = np.stack([side * lerp(out, 0.022, t), y - 0.055 * t ** 1.4 + 0.02 * np.sin(t * 3), np.full(5, 0.35)], 1)
            s.add(c.struck(q, np.tile((0, 0.0, 1.0), (5, 1))), 0.002, wide, 0.001)
    legs = (("UpperArm", "LowerArm", [(0.10, 150, -80, 0.012), (0.62, 160, -60, 0.011)]), ("LowerArm", "Hand", [(0.02, 170, -30, 0.012), (0.30, 165, -40, 0.010), (0.56, 150, 0, 0.009), (0.80, 160, 10, 0.008)]),
            ("UpperLeg", "LowerLeg", [(-0.02, 172, 5, 0.013), (0.26, 174, -2, 0.013), (0.54, 172, -6, 0.012), (0.80, 172, 0, 0.011), (1.00, 170, 20, 0.010)]),
            ("LowerLeg", "Foot", [(0.26, 172, 15, 0.012), (0.48, 172, 8, 0.011), (0.70, 172, 0, 0.011), (0.90, 172, -10, 0.010)]), ("Foot", "Toes", [(0.18, 165, 20, 0.009), (0.46, 160, 30, 0.008)]))
    for side in (1, -1):
        name = "Left" if side > 0 else "Right"
        for start, end, bars in legs:
            a, b = bones[name + start], bones[name + end]
            for t, begin, stop, wide in bars:
                # Angles go around the leg from the back (180) over the outside (90) to the front (0).
                turn = np.radians(np.linspace(begin, stop + r.normal() * 14, 7))
                line = np.linspace(0, 1, 7)
                o = lerp(a, b, t + r.normal() * 0.02) + np.outer(line, (0, 0.030 + r.normal() * 0.012, 0))
                d = np.stack([np.sin(turn) * side, turn * 0, np.cos(turn)], 1)
                q = c.struck(o, d, 0.32)
                # A stroke ends where it would run on over the ribs or the belly.
                near = np.linalg.norm((q - o)[:, [0, 2]], axis=1) < (0.125 if "Arm" in start else 0.165)
                own = q[near | (start == "UpperArm") & (q[:, 2] > o[:, 2])]
                if len(own) > 2:
                    s.add(own, 0.008, wide * 1.5, 0.001, 18)
                if r.uniform() < 0.45:
                    s.add(c.struck(o[:5] - (0, 0.034, 0), d[:5], 0.32), 0.004, wide * 0.85, 0.001, 12)
            # Fewer on the inside.
            for t in (0.25, 0.62):
                turn = np.radians(np.linspace(200, 285, 5))
                o = lerp(a, b, t) + np.zeros((5, 3))
                s.add(c.struck(o, np.stack([np.sin(turn) * side, turn * 0, np.cos(turn)], 1), 0.13), 0.004, 0.011, 0.001)
    # The tail is ringed.
    at = catmull(tail, 60)
    for t in np.linspace(0.10, 0.90, 9):
        k = int(t * 59)
        o, way = at[k], unit(at[min(k + 1, 59)] - at[k - 1])
        x = np.array([1.0, 0, 0])
        up = np.cross(way, x)
        turn = np.linspace(0, 2 * math.pi, 13)
        wide = lerp(0.010, 0.022, t)
        s.add(c.struck(np.tile(o, (13, 1)), np.outer(np.cos(turn), up) + np.outer(np.sin(turn), x), 0.12), wide, wide, wide, 26)
    # The face.
    face = [([(0.000, 0.125, 0.115), (0.003, 0.150, 0.075), (0.002, 0.175, 0.020)], 0.002, 0.0065, 0.002),
            ([(0.012, 0.112, 0.130), (0.036, 0.122, 0.118), (0.066, 0.122, 0.098)], 0.002, 0.0075, 0.001), ([(0.010, 0.136, 0.098), (0.040, 0.148, 0.080), (0.080, 0.142, 0.055)], 0.002, 0.0085, 0.001),
            ([(0.010, 0.160, 0.060), (0.045, 0.170, 0.035), (0.088, 0.160, 0.010)], 0.002, 0.0090, 0.001), ([(0.012, 0.178, 0.015), (0.045, 0.180, -0.020), (0.075, 0.170, -0.060)], 0.002, 0.0095, 0.001),
            ([(0.014, 0.176, -0.050), (0.050, 0.165, -0.090), (0.090, 0.140, -0.120)], 0.002, 0.0100, 0.001), ([(0.008, 0.148, -0.115), (0.058, 0.136, -0.140), (0.112, 0.090, -0.140)], 0.002, 0.0100, 0.001), ([(0.008, 0.108, -0.165), (0.062, 0.086, -0.175), (0.110, 0.030, -0.150)], 0.002, 0.0095, 0.001),
            ([(0.010, 0.090, 0.150), (0.024, 0.098, 0.148), (0.040, 0.100, 0.140)], 0.002, 0.0062, 0.002),
            ([(0.012, 0.074, 0.168), (0.026, 0.082, 0.162), (0.040, 0.084, 0.150)], 0.002, 0.0058, 0.002), ([(0.030, 0.103, 0.138), (0.060, 0.106, 0.122), (0.090, 0.100, 0.104)], 0.002, 0.0080, 0.002),
            ([(0.094, 0.128, 0.040), (0.118, 0.112, 0.020), (0.138, 0.085, 0.005)], 0.001, 0.0085, 0.001), ([(0.094, 0.144, -0.010), (0.112, 0.128, -0.030), (0.120, 0.110, -0.040)], 0.001, 0.0085, 0.001),
            # Above and beside the eyes.
            ([(0.078, 0.108, 0.115), (0.108, 0.108, 0.090), (0.132, 0.085, 0.060)], 0.001, 0.0080, 0.002), ([(0.108, 0.056, 0.110), (0.135, 0.050, 0.080), (0.155, 0.030, 0.050)], 0.004, 0.0060, 0.001),
            ([(0.052, 0.022, 0.150), (0.044, 0.006, 0.165), (0.040, -0.006, 0.180)], 0.005, 0.0040, 0.001),
            # Cheeks: long bows that frame the face.
            ([(0.150, 0.075, 0.030), (0.180, 0.020, 0.012), (0.182, -0.040, 0.010), (0.160, -0.095, 0.020)], 0.002, 0.0100, 0.001), ([(0.125, 0.020, 0.095), (0.150, -0.010, 0.070), (0.160, -0.045, 0.050)], 0.001, 0.0070, 0.001),
            ([(0.100, -0.030, 0.115), (0.128, -0.052, 0.080), (0.138, -0.085, 0.050)], 0.001, 0.0060, 0.001), ([(0.165, 0.095, -0.025), (0.215, 0.010, -0.040), (0.215, -0.090, -0.040), (0.170, -0.180, -0.030)], 0.003, 0.0120, 0.001),
            ([(0.075, -0.002, 0.135), (0.100, -0.012, 0.118), (0.118, -0.016, 0.100)], 0.001, 0.0045, 0.001), ([(0.172, 0.060, 0.000), (0.200, 0.000, -0.012), (0.196, -0.070, -0.010), (0.165, -0.130, 0.000)], 0.002, 0.0090, 0.001),
            ([(0.120, -0.120, 0.040), (0.135, -0.165, 0.005), (0.110, -0.215, -0.010)], 0.001, 0.0080, 0.001), ([(0.200, -0.020, -0.085), (0.205, -0.110, -0.095), (0.150, -0.200, -0.090)], 0.002, 0.0110, 0.001)]
    for side in (1, -1):
        for points, start, middle, end in face:
            q = np.array(points) * (side, 1, 1) + r.normal(size=(len(points), 3)) * 0.003
            s.add(snap(catmull(place(q), 16)), start * 1.5, middle * r.uniform(1.25, 1.55), end, 16)
    # The dots the whiskers grow from.
    dots = Strokes()
    for q, _ in whisker_roots(c):
        dots.add([q, q + (0, 0.0005, 0), q + (0, 0.001, 0)], 0.0026, 0.0030, 0.0026, 3)
    return s, dots


def whisker_roots(c):
    """Four rows on both sides of the muzzle: places on the skin and which way they grow."""
    out = []
    for side in (1, -1):
        for row in range(4):
            for k in range(4):
                q = place(side * (0.036 + 0.014 * k), -0.026 - 0.013 * row + 0.004 * k, 0.258 - 0.013 * k - 0.004 * row)
                out.append((c.snapped(q[None])[0], unit(np.array([side * (0.75 + 0.12 * k), 0.10 - 0.16 * row, 0.35 - 0.28 * k]))))
    return out


class Coat:
    """Tells the color of the fur, how high it stands and how it shines, at any place of the skin."""

    white, cream, grey = rgb("#d9d3c9"), rgb("#c8b48f"), rgb("#9d9794")
    black, brown = rgb("#221f1f"), rgb("#6d645d")

    def __init__(self, c):
        self.clay = c
        self.strokes, self.dots = stripes(c)
        self.noise, self.other = Noise(5), Noise(9)

    def lay(self, p):
        """Which way the fur lies."""
        h = (p - skull) / grown
        on_head = smoothstep(-0.16, -0.06, h[:, 2] + np.minimum(h[:, 1], 0) * -0.2) * smoothstep(-0.30, -0.22, h[:, 1])
        low = smoothstep(0.58, 0.42, p[:, 1]) * (p[:, 2] > -0.80)
        trunk = unit(np.stack([p[:, 0] * 0, -0.25 - 0.8 * smoothstep(0.85, 0.55, p[:, 1]), np.full(len(p), -1.0)], 1))
        leg = np.tile((0, -1.0, 0.05), (len(p), 1))
        face = unit(np.stack([h[:, 0] * 3.2, h[:, 1] * 3.0 - 0.1, np.full(len(p), -0.75)], 1))
        back = p[:, 2] < -0.70
        k = np.argmin(((p[:, None] - tail[None, :-1]) ** 2).sum(-1), 1) if len(p) < 4000 else np.clip(np.searchsorted(-tail[:, 2], -p[:, 2]) - 1, 0, 8)
        along_tail = unit(tail[k + 1] - tail[k])
        way = lerp(trunk, leg, low[:, None])
        way = np.where((back & (np.abs(p[:, 0]) < 0.09))[:, None], along_tail, way)
        return unit(lerp(way, face, on_head[:, None]))

    def fibers(self, p, way, across=150.0, down=17.0):
        """Fine streaks along the fur."""
        q = p * across - way * ((p * way).sum(1) * (across - down))[:, None]
        return self.noise(q) * 0.65 + self.other(q * 2.1) * 0.35

    def __call__(self, p, n):
        way = self.lay(p)
        fine = self.fibers(p, way)
        broad = self.fibers(p, way, 48.0, 9.0)
        h = (p - skull) / grown
        side = h * (1, 1, 1)
        side[:, 0] = np.abs(side[:, 0])
        # White above, cream where the fur is long, grey along the back.
        warm = 0.65 * smoothstep(0.35, -0.8, n[:, 1]) + 0.40 * smoothstep(0.42, 0.10, p[:, 1]) + 0.80 * smoothstep(0.13, 0.20, side[:, 0]) * (h[:, 2] > -0.16) * smoothstep(0.04, -0.06, h[:, 1])
        color = lerp(self.white, self.cream, np.clip(warm + 0.25 * broad, 0, 0.85)[:, None])
        color = lerp(color, self.grey, (0.45 * smoothstep(0.84, 0.97, p[:, 1]) * (h[:, 2] < -0.14) * smoothstep(0.3, 0.9, n[:, 1]))[:, None])
        color = color * (1 + 0.15 * fine + 0.12 * broad)[:, None]
        # Dark strokes with ragged edges.
        far = self.strokes.distance(p) + 0.0075 * broad + 0.0050 * fine
        ink = smoothstep(0.0025, -0.0035, far)
        color = lerp(color, lerp(self.brown, self.black, smoothstep(0.0, -0.006, far)[:, None]) * (1 + 0.25 * fine)[:, None], ink[:, None])
        color = lerp(color, self.black, smoothstep(0.86, 0.96, np.clip((-p[:, 2] - 0.6) / 0.95, 0, 1))[:, None] * (p[:, 1] < 0.40)[:, None])
        rough, height = np.full(len(p), 0.82), 0.5 + 0.35 * fine + 0.15 * broad
        color, rough, height = self.face(p, n, side, color, rough, height, fine)
        # Pads under the paws.
        pad = smoothstep(0.010, 0.003, p[:, 1]) * (n[:, 1] < -0.5)
        color = lerp(color, rgb("#3a3030"), pad[:, None])
        return color, rough, height

    def face(self, p, n, h, color, rough, height, fine):
        ball = lambda at, radii: np.linalg.norm((h - at) / np.asarray(radii, float), axis=1)
        near = h[:, 2] > -0.12
        dot = smoothstep(0.0012, -0.0008, self.dots.distance(p, 0.01)) * near
        color = lerp(color, self.black, (dot * 0.85)[:, None])
        # Bright patches over the eyes and on the muzzle, below the strokes.
        bare = smoothstep(0.42, 0.62, color.mean(1))
        light = np.maximum(smoothstep(1.0, 0.6, ball((0.092, 0.080, 0.110), (0.032, 0.013, 0.05))), 0.8 * smoothstep(1.1, 0.7, ball((0.04, -0.045, 0.215), (0.055, 0.045, 0.055)))) * near
        color = lerp(color, rgb("#ece7df"), (light * (1 - dot) * bare * 0.75)[:, None])
        # Dark rims around the eyes.
        q = (h - eye_at - (0.004, -0.001, 0.032)) @ rotation(20, 0, -19) / (0.0310, 0.0150, 0.040)
        rim = np.hypot(q[:, 0], q[:, 1]) + 0.05 * fine
        color = lerp(color, rgb("#171213"), (smoothstep(1.62, 1.36, rim) * smoothstep(0.075, 0.095, h[:, 2]))[:, None])
        # Ears: dark behind, pale and downy inside.
        ear = smoothstep(0.092, 0.112, h[:, 1]) * smoothstep(0.092, 0.106, h[:, 0]) * smoothstep(0.02, 0.0, h[:, 2])
        behind = ear * smoothstep(0.1, -0.3, n[:, 2])
        color = lerp(color, self.black, behind[:, None])
        spot = behind * smoothstep(1.0, 0.7, ball((0.142, 0.132, -0.085), (0.021, 0.019, 0.05)))
        color = lerp(color, self.white, spot[:, None])
        inner = ear * smoothstep(1.0, 0.75, ball((0.145, 0.131, -0.044), (0.031, 0.036, 0.030)))
        color = lerp(color, rgb("#a98682"), (inner * 0.8)[:, None])
        # Nose.
        q = (h - (0, 0.001, 0.240)) / (0.037, 0.019, 0.021)
        nose = smoothstep(1.24, 1.12, np.linalg.norm(q, axis=1)) * smoothstep(0.222, 0.234, h[:, 2] + 0.35 * np.maximum(h[:, 1], 0))
        edge = smoothstep(1.55, 1.24, np.linalg.norm(q, axis=1)) * smoothstep(0.212, 0.230, h[:, 2])
        color = lerp(color, rgb("#4a3233"), (edge * 0.75)[:, None])
        color = lerp(color, rgb("#b57771") * (1 + 0.05 * fine)[:, None], nose[:, None])
        holes = smoothstep(1.35, 0.95, np.linalg.norm((h - (0.019, -0.004, 0.258)) / (0.0085, 0.0060, 0.012), axis=1))
        color = lerp(color, rgb("#3a1c1e"), holes[:, None])
        split = smoothstep(0.0065, 0.0035, np.hypot(h[:, 0], (h[:, 2] - 0.256) * 0.25)) * (h[:, 1] < -0.012) * (h[:, 1] > -0.085) * (h[:, 2] > 0.2)
        color = lerp(color, rgb("#3a2526"), split[:, None])
        # The mouth: dark lips, red inside.
        turn = rotation(0, gape * 0.48, 0)
        m = (p - dropped(place(mouth_at), gape * 0.48)) @ turn / (np.array(mouth_size) * grown)
        deep = np.linalg.norm(m, axis=1)
        inside = smoothstep(1.10, 1.04, deep) * near
        lip = smoothstep(1.36, 1.18, deep) * near * smoothstep(-0.10, 0.02, h[:, 2])
        color = lerp(color, rgb("#241a1b"), lip[:, None])
        color = lerp(color, lerp(rgb("#a5524f"), rgb("#3a1518"), smoothstep(0.5, -0.5, m[:, 2])[:, None]), inside[:, None])
        rough = np.where(inside > 0.5, 0.35, np.where(nose > 0.5, 0.55, rough))
        height = lerp(height, 0.5, np.clip(inside + nose + lip, 0, 1))
        return color, rough, height


# What grows out of the skin and what she wears.

def tufts(c, coat):
    """Long fur where a tiger has it: the ruff, the chest, the belly, behind the legs, in the ears and along the tail."""
    r = np.random.default_rng(4)
    spots, ways, sizes, parts = [], [], [], []

    def grow(points, way, length, width, lift=0.012, wild=0.2, strands=2):
        """Tufts from places near the skin. Lift is how far their tips stand off it, and strands how many ends they part into."""
        points = np.asarray(points, float)
        way = np.broadcast_to(np.asarray(way, float), points.shape)
        for q, d in zip(points, way):
            spots.append(q)
            ways.append(unit(unit(d) + r.normal(size=3) * wild))
            sizes.append((length * r.uniform(0.75, 1.25), width * r.uniform(0.85, 1.2), lift * r.uniform(0.6, 1.4)))
            parts.append(strands)

    for side in (1, -1):
        for depth, long, lift, count in ((0.024, 0.052, 0.008, 20), (-0.004, 0.060, 0.012, 24), (-0.032, 0.068, 0.020, 27), (-0.062, 0.076, 0.030, 29), (-0.092, 0.076, 0.026, 26)):
            a = np.radians(np.linspace(66, 206, count) + r.normal(size=count) * 3)
            d = np.stack([np.sin(a) * side, np.cos(a), a * 0], 1)
            q = c.struck(np.tile(place(0, -0.035, depth), (count, 1)), d, 0.5)
            grow(q, d * (0.55, 0.25, 0) + (0, -0.55, -0.60), long * 1.12, 0.0185, lift, 0.12, 3)
        # Down in the ears.
        q = place(0, 0, 0) + np.stack([side * r.uniform(0.122, 0.142, 6), r.uniform(0.098, 0.120, 6), np.full(6, -0.040)], 1) * grown
        grow(q, (side * 0.35, 0.8, 0.25), 0.034, 0.011, 0.010, 0.2)
        # Behind the forelegs and the thighs.
        for t in np.linspace(-0.05, 0.85, 10):
            q = lerp(bones["LeftLowerArm"], bones["LeftHand"], t) * (side, 1, 1)
            grow(c.struck(q[None] + r.normal(size=(3, 3)) * (0.022, 0.01, 0), np.tile((0, 0, -1.0), (3, 1)), 0.2), (side * 0.05, -0.95, -0.25), 0.046, 0.022, 0.012)
        for t in np.linspace(0.1, 0.95, 10):
            q = lerp(bones["LeftLowerLeg"], bones["LeftFoot"], t) * (side, 1, 1) + (0, 0.10 * (1 - t), 0)
            grow(c.struck(q[None] + r.normal(size=(3, 3)) * (0.022, 0.01, 0), np.tile((0, 0.0, -1.0), (3, 1)), 0.32), (0, -0.92, -0.3), 0.048, 0.023, 0.012)
    # The beard of the chin, the chest and the belly.
    q = np.array([dropped(place(x, -0.150, z)) for x in (-0.034, -0.012, 0.012, 0.034) for z in (0.075, 0.105, 0.130)])
    grow(q, (0, -0.75, -0.55), 0.034, 0.018, 0.012, 0.16)
    n = 130
    high = r.uniform(0, 1, n)
    q = c.struck(np.stack([r.uniform(-1, 1, n) * lerp(0.07, 0.115, high), lerp(0.53, 0.86, high), np.full(n, 0.36)], 1), np.tile((0, 0, 1.0), (n, 1)), 0.35)
    grow(q, np.stack([q[:, 0] * -1.2, np.full(n, -0.95), np.full(n, 0.06)], 1), 0.066, 0.023, 0.016, 0.10)
    n = 60
    grow(c.struck(np.stack([r.normal(size=n) * 0.050, np.full(n, 0.72), r.uniform(-0.42, 0.24, n)], 1), np.tile((0, -1.0, 0), (n, 1)), 0.4), (0, -0.25, -0.95), 0.060, 0.028, 0.022, 0.14)
    line = catmull(tail, 80)
    for k in range(6, 80):
        way = unit(line[min(k + 1, 79)] - line[k - 1])
        x = np.array([1.0, 0, 0])
        up = np.cross(way, x)
        for a in np.arange(3) * 2.09 + k * 1.1:
            d = up * math.cos(a) + x * math.sin(a)
            grow(c.struck(line[k][None], d[None], 0.10), way + d * 0.1, 0.048, 0.025, lerp(0.008, 0.016, k / 80), 0.08)
    spots, ways, sizes = c.snapped(np.array(spots)), np.array(ways), np.array(sizes)
    n = c.normals(spots)
    ways = unit(ways - n * np.minimum((ways * n).sum(1), 0)[:, None])
    # Each tuft parts into narrow strands.
    count = np.array(parts)
    which = np.repeat(np.arange(len(spots)), count)
    place_in = np.concatenate([np.arange(k) - (k - 1) / 2 for k in count])
    m = len(which)
    across = unit(np.cross(n, ways))[which]
    length, width, lift = sizes[which].T * (r.uniform(0.72, 1.22, m), r.uniform(0.52, 0.74, m), r.uniform(0.6, 1.4, m))
    roots = spots[which] + across * (place_in * width * 0.80)[:, None] - ways[which] * (r.uniform(0, 0.30, m) * length)[:, None]
    ways = unit(ways[which] + across * (place_in * 0.24 + r.normal(size=m) * 0.10)[:, None])
    roots = c.snapped(roots)
    n = c.normals(roots)
    # They follow the skin: every ring is found above it.
    rings, outs = [roots - n * 0.003], [n]
    for t, high in ((0.36, 0.42), (0.70, 0.85), (1.0, 1.0)):
        q = c.snapped(roots + ways * (length * t)[:, None])
        outs.append(c.normals(q))
        rings.append(q + outs[-1] * (lift * high + 0.0025)[:, None])
    w = sided_weights(c, roots)
    # Single hairs of a dark stroke would look like splinters, so the strokes only shine through.
    color = coat(roots, n)[0]
    color = lerp(color, lerp(coat.white, coat.cream, 0.45), 0.30 * (smoothstep(0.45, 0.25, color.mean(1)) * (roots[:, 2] > -0.70))[:, None])
    color = color * r.uniform(0.87, 1.02, m)[:, None]
    # A flat strand: three pairs of points and a tip.
    faces = np.array([(0, 2, 3, 1), (2, 4, 5, 3), (4, 6, 5, -1)])
    v, normals, colors, uv = [], [], [], []
    shift = r.uniform(0, 1, m)
    for k, (breadth, bright) in enumerate(((0.75, 0.74), (1.0, 0.91), (0.66, 1.0), (0.0, 1.03))):
        ahead = unit(rings[min(k + 1, 3)] - rings[max(k - 1, 0)])
        side = unit(np.cross(outs[k], ahead))
        for sign in (-1, 1) if breadth else (0,):
            v.append(rings[k] + side * (sign * breadth * width / 2)[:, None])
            # Lit like the skin they grow from, a little rounded.
            normals.append(unit(lerp(outs[k], n, 0.5) + side * sign * 0.38 - ahead * 0.10))
            colors.append(color * bright)
            uv.append(np.stack([shift + sign * breadth * width / 2, length * (0, 0.36, 0.70, 1.0)[k]], 1))
    v, normals, colors, uv = (np.stack(x, 1) for x in (v, normals, colors, uv))
    f = (faces[None] + np.arange(m)[:, None, None] * 7).reshape(-1, 4)
    f[np.tile(faces[:, 3] < 0, m), 3] = -1
    whole = Piece(v.reshape(-1, 3), f, np.repeat(w, 7, 0), uv[:, np.maximum(faces, 0)].reshape(-1, 4, 2), material="fur", surface="Fur", colors=np.clip(colors.reshape(-1, 3), 0, 1))
    whole.along = np.repeat(ways, 7, 0)
    shaded = normals.reshape(-1, 3)
    whole.normals = lambda: shaded
    return whole


def whiskers(c):
    pieces = []
    r = np.random.default_rng(8)
    for q, d in whisker_roots(c):
        long = r.uniform(0.11, 0.19)
        line = catmull(np.stack([q - d * 0.004, q + d * long * 0.5 + (0, 0.004, 0), q + d * long + (0, -0.030, -0.010)]), 6)
        one = sweep(line, surface.circle(3, 1.0), (0, 1, 0), scale=np.interp(np.arange(6), [0, 5], [0.0009, 0.0003]), caps=False, surface="Fur", material="fur", colors=rgb("#f2efe8"))
        one.w = np.tile(bones.only("Head"), (len(one.v), 1))
        one.along = np.tile(d, (len(one.v), 1))
        pieces.append(one)
    whole = surface.join(pieces)
    whole.along = np.concatenate([q.along for q in pieces])
    whole.surface, whole.material, whole.looks = "Fur", "fur", dict(colors=np.tile(rgb("#f2efe8"), (len(whole.v), 1)))
    return whole


def sided_weights(c, p):
    return c.weights(p, bones.names)


def cone(line, radius, sides=7, **looks):
    """A claw or a tooth."""
    c = catmull(np.asarray(line, float), 5)
    return sweep(c, surface.circle(sides, 1.0, 0.8), (1, 0, 0), scale=radius * np.interp(np.linspace(0, 1, 5), [0, 0.3, 0.7, 1], [0.9, 1.0, 0.62, 0.06]), caps=False, **looks)


def hard_parts(c):
    """Claws, teeth, tongue, lids and the collar."""
    out = []

    def add(piece, bone):
        piece.w = np.tile(bones.only(bone), (len(piece.v), 1)) if isinstance(bone, str) else bone
        out.append(piece)

    horn = dict(material="bone", color="#8d8173", color2="#d9ccb4", fade=(0.7, 0.1), wear=0.2)
    ivory = dict(material="bone", color="#e8dcc2", color2="#b79a6c", fade=(0.45, 0.0), wear=0.2, dirt=0.15)
    for side, name in ((1, "Left"), (-1, "Right")):
        for z, size, bone in ((0.405, paw_size, "Fingers"), (-0.535, paw_size * 0.93, "Toes")):
            for x, ahead in ((-0.064, 0.050), (-0.023, 0.076), (0.023, 0.076), (0.064, 0.050)):
                q = np.array([side * (0.158 + x * size), 0.046, z + (ahead + 0.040) * size])
                add(cone([q + (0, 0.008, -0.004), q + (0, 0.004, 0.022), q + (0, -0.014, 0.042), q + (0, -0.038, 0.048)], 0.0095, **horn), name + bone)
        s = lambda *q: place(np.array(q) * (side, 1, 1))
        add(cone([s(0.031, -0.066, 0.222), s(0.032, -0.092, 0.230), s(0.031, -0.108, 0.228), s(0.029, -0.125, 0.221)], 0.0113, 8, **ivory), "Head")
        add(cone([dropped(s(0.026, -0.098, 0.190)), dropped(s(0.028, -0.078, 0.198)), dropped(s(0.028, -0.062, 0.198)), dropped(s(0.026, -0.048, 0.192))], 0.0094, 8, **ivory), "Jaw")
        for k in range(3):
            add(cone([s(0.005 + 0.0085 * k, -0.068, 0.234 - 0.002 * k), s(0.005 + 0.0085 * k, -0.077, 0.236 - 0.002 * k), s(0.005 + 0.0085 * k, -0.086, 0.234 - 0.002 * k)], 0.0048, 5, **ivory), "Head")
            add(cone([dropped(s(0.004 + 0.0070 * k, -0.092, 0.200)), dropped(s(0.004 + 0.0070 * k, -0.084, 0.203)), dropped(s(0.004 + 0.0070 * k, -0.076, 0.202))], 0.0041, 5, **ivory), "Jaw")
            # Back teeth.
            add(cone([s(0.044 + 0.002 * k, -0.074, 0.180 - 0.026 * k), s(0.045 + 0.002 * k, -0.088, 0.180 - 0.026 * k), s(0.045 + 0.002 * k, -0.100, 0.178 - 0.026 * k)], 0.0098, 6, **ivory), "Head")
            add(cone([dropped(s(0.038 + 0.004 * k, -0.092, 0.160 - 0.026 * k)), dropped(s(0.038 + 0.004 * k, -0.080, 0.160 - 0.026 * k)), dropped(s(0.038 + 0.004 * k, -0.070, 0.158 - 0.026 * k))], 0.0090, 6, **ivory), "Jaw")
        # The upper lid waits inside the brow and turns down over the eye.
        e = bones[name + "Eye"]
        a = np.radians(np.linspace(-78, 78, 13))
        b = np.radians(np.linspace(0, 100, 9))
        grid = np.stack([np.sin(a)[None] * np.ones((9, 1)), np.cos(a)[None] * np.sin(b)[:, None], np.cos(a)[None] * np.cos(b)[:, None]], -1).reshape(-1, 3) * eye_size * 1.065
        lid = Piece(grid @ rotation(0, -52, 0).T + e, surface.grid_faces(9, 13, False), fit=np.stack([np.tile(np.linspace(0, 1, 13), 9), np.repeat(np.linspace(0, 1, 9), 13)], 1), material="skin", color="#171213", color2="#857a71", fade=(0.20, 0.44), dirt=0.2)
        if (lid.normals() * (lid.v - e)).sum() < 0:
            lid.flip()
        add(lid, name + "Lid")
    # The tongue lies in the lower jaw.
    line = catmull(np.array([dropped(place(q)) for q in ((0, -0.092, 0.010), (0, -0.078, 0.060), (0, -0.074, 0.120), (0, -0.080, 0.172), (0, -0.090, 0.196))]), 11)
    tongue = sweep(line, surface.circle(9, 1.0, 0.36), rotation(0, gape, 0) @ np.array([0, 1.0, 0]), scale=np.interp(np.linspace(0, 1, 11), [0, 0.5, 0.85, 1], [0.032, 0.035, 0.029, 0.011]), material="skin", color="#c4696a", dirt=0.9, rough=0.3)
    add(tongue, "Jaw")
    collar(c, out)
    return out


def collar(c, out):
    """Broad leather with two rows of studs, like the one Sigrun wears, and a silver ring in front."""
    middle, way = np.array([0, 0.885, 0.505]), unit(np.array([0, 0.62, 0.86]))
    x = np.array([1.0, 0, 0])
    up = np.cross(way, x)
    a = np.linspace(0, 2 * math.pi, 72, endpoint=False)
    d = np.outer(np.cos(a), up) + np.outer(np.sin(a), x)
    path = c.struck(np.tile(middle, (72, 1)), d, 0.5)
    far = ((path - middle) * d).sum(1)
    for _ in range(6):
        far = np.maximum(far, (np.roll(far, 1) + np.roll(far, -1)) / 2)
    path = middle + d * (far + 0.010)[:, None]
    w = sided_weights(c, path)
    for _ in range(6):
        w = (np.roll(w, 1, 0) + np.roll(w, -1, 0) + 2 * w) / 4

    def keep(piece):
        out.append(piece)

    keep(sweep(path, surface.strap_profile(0.066, 0.011), d, closed=True, weights=w, material="leather", color="#5f3622", wear=0.8))
    for e in (1, -1):
        keep(sweep(path + way * 0.0325 * e, surface.circle(5, 0.0058), d, closed=True, weights=w, material="leather", color="#3f2418", wear=0.6))
        q = np.concatenate([path, path[:1]]) + way * 0.0150 * e + np.concatenate([d, d[:1]]) * 0.009
        size = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        count = 30
        studs = []
        for k in range(count):
            s = (k + 0.25 + 0.25 * e) / count * size[-1]
            i = min(int(np.searchsorted(size, s)), 71)
            z = d[i]
            y = way - z * (way @ z)
            y = unit(y)
            one = g.stud(0.0115, sides=7).moved(np.stack([np.cross(y, z), y, z], 1), lerp(q[i - 1], q[i], (s - size[i - 1]) / max(size[i] - size[i - 1], 1e-9)))
            one.w = np.tile(w[i], (len(one.v), 1))
            studs.append(one)
        whole = surface.join(studs)
        whole.material, whole.surface, whole.looks = "steel", "Outfit", dict(color="#b9bbc0", wear=0.4)
        keep(whole)
    # The ring hangs at the throat.
    i = int(np.argmax(-d[:, 1] + d[:, 2] * 0.2))
    b = np.linspace(0, 2 * math.pi, 18, endpoint=False)
    o = path[i] + d[i] * 0.012 - (0, 0.040, 0)
    front = unit(np.array([0, 0.35, 1.0]))
    ring = o + np.outer(np.cos(b), np.cross(front, x)) * 0.040 + np.outer(np.sin(b), x) * 0.040
    keep(sweep(ring, surface.circle(6, 0.0068), front, closed=True, weights=np.tile(w[i], (18, 1)), material="steel", color="#b9bbc0"))


def eyes():
    out = []
    for name in ("Left", "Right"):
        a = np.linspace(0, math.pi * 0.62, 12)
        ball = surface.lathe(np.stack([np.sin(a), np.cos(a)], 1), 20)
        v = ball.v[:, [0, 2, 1]] * (1, -1, 1)
        v = v * (1 + 0.03 * np.exp(-((1 - v[:, 2]) / 0.12) ** 2))[:, None]
        uv = np.stack([v[:, 0] * 0.5 + 0.5, 0.5 - v[:, 1] * 0.5], 1)
        turn = rotation(13 if name == "Left" else -13, -2, 0)
        p = Piece(v * eye_size @ turn.T + bones[name + "Eye"], ball.f, np.tile(bones.only(name + "Eye"), (len(v), 1)), None, uv, surface="Eyes")
        if (p.normals() * (p.v - bones[name + "Eye"])).sum() < 0:
            p.flip()
        out.append(p)
    return surface.join(out)


# Putting it together.

class Beast(Person):
    """Uses what a person has for writing parts, without being one."""

    def __init__(self, name, skeleton):
        self.name, self.sk, self.pieces = name, skeleton, []


def build(folder, draft=False):
    """Sculpts, paints and writes everything."""
    import bpy
    os.makedirs(folder, exist_ok=True)
    base, size = f"{folder}/tiger", 1024 if draft else 2048
    clay = sculpted()
    fine = clay.mesh(0.0075 if draft else 0.0050, (0, -0.02, -1.62), (0.40, 1.36, 1.14))
    fine.w = sided_weights(clay, fine.v)
    spread(fine, 10 if draft else 22)
    small = reduced(fine, 20700)
    small.w = np.maximum(small.w - 0.01, 0)
    small.w /= small.w.sum(1, keepdims=True)
    normals = clay.normals(small.v, 0.003)
    # Head and body are laid out apart: the face gets a greater share of the picture. The collar covers where they meet.
    middle = small.v[small.f[:, :3]].mean(1)
    ahead = (middle - (0, 0.90, 0.53)) @ unit(np.array([0, 0.62, 0.86])) > 0
    # The hollows of mouth and eyes and the ears too, or they would lie on top of the chin, the cheeks and the crown in the picture.
    m = (middle - dropped(place(mouth_at), gape * 0.48)) @ rotation(0, gape * 0.48, 0) / (np.array(mouth_size) * grown)
    h = (middle - skull) / grown
    h[:, 0] = np.abs(h[:, 0])
    e = (h - eye_at - (0.004, -0.001, 0.032)) @ rotation(20, 0, -19) / (0.0310, 0.0150, 0.040)
    ear = (h[:, 1] > 0.104) & (h[:, 0] > 0.098) & (h[:, 2] < 0.012)
    apart = (np.linalg.norm(m, axis=1) < 1.06) | (np.linalg.norm(e, axis=1) < 1.06) | ear
    skins = []
    for chosen in (ahead & ~apart, ~ahead & ~apart, apart):
        used, f = np.unique(small.f[chosen][:, :3], return_inverse=True)
        p = Piece(small.v[used], f.reshape(-1, 3), small.w[used])
        p.own_normals = normals[used]
        skins.append(p)
    beast = Beast("tiger", bones)
    hard = hard_parts(clay)
    objects, unwrapped, sizes = [], set(), {}
    for i, p in enumerate([*skins, *hard]):
        materials = [] if i < len(skins) else [bake.painted(p.material, p.looks)]
        o = bake.add_object(f"part{i}", p.v, p.f, materials, sharp=p.sharp)
        bake.set_uv(o.data, "Atlas", bake.corner_values(p, per_corner=p.uv) if p.uv is not None else np.zeros((len(o.data.loops), 2)))
        bake.set_uv(o.data, "Meters", bake.corner_values(p, per_corner=p.uv) if p.uv is not None else bake.corner_values(p, per_vertex=p.v[:, :2]))
        bake.set_uv(o.data, "Fit", bake.corner_values(p, per_vertex=p.fit))
        if p.uv is None:
            unwrapped.add(o.name)
        if i < len(skins):
            o.data.normals_split_custom_set_from_vertices(bake.to_blender(p.own_normals).tolist())
        sizes[o.name] = (1.75, 1.0, 1.4)[i] if i < len(skins) else 2.6 if p.material == "bone" else 1.3
        p.object = o
        objects.append(o)
    bake.lay_out(objects, unwrapped, size, sizes=sizes)
    coat = Coat(clay)
    paint(objects[:len(skins)], coat, size)
    for p in (*skins, *hard):
        p.baked = beast.object_surface(p)
    bake.select(objects)
    bpy.ops.object.join()
    maps = bake.bake(objects[:1], size, samples=8 if draft else 32)
    skin.save(maps["color"], f"{base}_Outfit.webp", 92)
    skin.save(maps["surface"], f"{base}_Outfit_S.webp", 88)
    skin.save(maps["normal"], f"{base}_Outfit_N.webp", 95)
    skin.save(skin.eye_texture("#9fd0f2", dark="#2c5f8e", pupil=0.30, sclera="#cfc8c0"), f"{base}_Eyes.webp", 95)
    fur = [tufts(clay, coat), whiskers(clay)]
    out = glb.Glb()
    out.skeleton(bones)
    out.mesh("Body", [beast.merged([p.baked for p in (*skins, *hard)], out.material("Outfit"))])
    out.mesh("Eyes", [beast.surface_of(eyes(), out.material("Eyes"))])
    out.mesh("Hair", [beast.merged([beast.strand_surface(p) for p in fur], out.material("Fur"))])
    acts().write(out)
    out.save(f"{base}.glb")
    beast.report(f"{base}.glb", out)


def paint(objects, coat, size):
    """Paints the skin: every place in the picture is asked where on the body it lies."""
    import bpy
    where = bpy.data.materials.new("where")
    n = bake.Nodes(where)
    geometry = n.new("ShaderNodeNewGeometry")
    shift = lambda socket, scale: n.mix(1.0, n.mix(1.0, socket, (scale,) * 3, "MULTIPLY"), (0.5,) * 3, "ADD")
    out, emission = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeEmission")
    diffuse = n.new("ShaderNodeBsdfDiffuse")
    target = n.new("ShaderNodeTexImage")
    bake.material_sockets[where.name] = dict(color=shift(geometry.outputs["Position"], 0.2), surface=shift(geometry.outputs["Normal"], 0.5), diffuse=diffuse.outputs[0], emission=emission, out=out, target=target, n=n)
    for o in objects:
        o.data.materials.append(where)
    maps = bake.bake(objects, size, passes=("color", "surface"), samples=1, margin=0)
    mask = maps["color"].sum(-1) > 0.05
    game = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
    p = game((maps["color"][mask].astype(float) - 0.5) / 0.2)
    normal = unit(game((maps["surface"][mask].astype(float) - 0.5) / 0.5))
    open_sky = sum(bake.plain_ao(o, size, "Atlas", distance=0.16, samples=16 if size < 2048 else 48) for o in objects)[mask]
    color, rough, height = (np.concatenate(x) for x in zip(*(coat(a, b) for a, b in zip(np.array_split(p, 24), np.array_split(normal, 24)))))
    # Light from above and shadow in the hollows, as a painter would put them in.
    sky = open_sky[:, 0] * 0.6 + open_sky[:, 2] * 0.4
    color = color * lerp(0.80, 1.06, smoothstep(-0.9, 0.8, normal[:, 1]))[:, None]
    color = lerp(color * (0.44, 0.38, 0.42), color, smoothstep(0.10, 0.85, sky)[:, None])
    color = color * (1 + 0.5 * np.clip((open_sky[:, 1] - 0.5) * 4, -0.3, 0.3))[:, None]
    surface_values = np.stack([smoothstep(0, 0.9, sky), rough, rough * 0], 1)
    pictures = {}
    for name, values in (("color", color), ("surface", surface_values), ("height", np.repeat(height[:, None], 3, 1))):
        sheet = np.zeros((size, size, 3), np.float32)
        sheet[mask] = np.clip(values, 0, 1)
        filled = mask.copy()
        for _ in range(4):
            total, count = np.zeros_like(sheet), np.zeros((size, size, 1), np.float32)
            for axis, by in ((0, 1), (0, -1), (1, 1), (1, -1)):
                total += np.roll(sheet * filled[..., None], by, axis)
                count += np.roll(filled, by, axis)[..., None]
            fresh = ~filled & (count[..., 0] > 0)
            sheet[fresh] = (total / np.maximum(count, 1))[fresh]
            filled |= fresh
        image = bpy.data.images.new(f"coat_{name}", size, size, alpha=False, float_buffer=True)
        image.colorspace_settings.name = "Non-Color"
        image.pixels.foreach_set(np.dstack([sheet, np.ones((size, size), np.float32)])[::-1].astype(np.float32).reshape(-1))
        pictures[name] = image
    m = bpy.data.materials.new("coat")
    n = bake.Nodes(m)
    atlas = n.new("ShaderNodeUVMap", uv_map="Atlas").outputs[0]
    texture = {}
    for name, image in pictures.items():
        node = n.new("ShaderNodeTexImage", image=image)
        n.set(node.inputs[0], atlas)
        texture[name] = node.outputs[0]
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.006
    n.set(bump.inputs["Height"], texture["height"])
    diffuse = n.new("ShaderNodeBsdfDiffuse")
    n.set(diffuse.inputs["Normal"], bump.outputs[0])
    bake.material_sockets[m.name] = dict(color=texture["color"], surface=texture["surface"], diffuse=diffuse.outputs[0], emission=n.new("ShaderNodeEmission"), out=n.new("ShaderNodeOutputMaterial"), target=n.new("ShaderNodeTexImage"), n=n)
    for o in objects:
        o.data.materials.clear()
        o.data.materials.append(m)


# Movement.

beats = {"Pounce": 1.13, "Strike": 0.50, "Roar": 0.62}
# How fast she goes when a loop plays at its own speed, in meters per second.
paces = {"Walk": 0.87, "Run": 6.0}


def solve(pose):
    """The turns of all bones and the place of the hips. Head and neck are given as they stand in the world, paws by where their balls touch the ground, everything else as a turn against the bone before."""
    D, P = {}, {}
    ask = lambda k, d=(0, 0, 0): pose.get(k, d)
    P["Hips"] = bones["Hips"] + np.asarray(ask("hips"), float)
    D["Hips"] = rotation(*ask("turn"))

    def hang(name, parent):
        P[name] = P[parent] + D[parent] @ (bones[name] - bones[parent])

    before = "Hips"
    for name, share in (("Spine", 0.36), ("Chest", 0.36), ("UpperChest", 0.28)):
        hang(name, before)
        D[name] = D[before] @ rotation(*(np.asarray(ask("spine"), float) * share))
        before = name
    hang("Neck", "UpperChest")
    D["Neck"] = rotation(*ask("neck"))
    hang("Head", "Neck")
    D["Head"] = rotation(*ask("head"))
    hang("Jaw", "Head")
    D["Jaw"] = D["Head"] @ rotation(0, ask("jaw", 0) - gape - 8.0, 0)
    gaze = ask("gaze", (0, 0))
    lids = ask("lids", 0.0)
    for side, k, s in (("Left", 0, 1), ("Right", 1, -1)):
        for name, turn in (("Ear", rotation(s * ask("ears", (0, 0))[k] * 0.5, -ask("ears", (0, 0))[k], 0)), ("Eye", rotation(*gaze, 0)), ("Lid", rotation(0, lerp(0, 84, lids), 0))):
            hang(side + name, "Head")
            D[side + name] = D["Head"] @ turn
        # Forelegs. The shoulder blade goes along with the leg.
        foot = ask(("lf", "rf")[k], {})
        ball = bones[side + "Fingers"] + np.maximum(foot.get("at", (0, 0, 0)), (-9, 0, -9))
        hand = rotation(foot.get("yaw", 0) * s, foot.get("pitch", 0), foot.get("roll", 0) * s)
        wrist = ball - hand @ (bones[side + "Fingers"] - bones[side + "Hand"])
        hang(side + "Shoulder", "UpperChest")
        rest = bones[side + "Hand"] - bones[side + "Shoulder"]
        now = D["UpperChest"].T @ (wrist - P[side + "Shoulder"])
        swing = math.degrees(math.atan2(rest[2], -rest[1]) - math.atan2(now[2], -now[1]))
        swing = (swing + 180) % 360 - 180
        D[side + "Shoulder"] = D["UpperChest"] @ rotation(0, float(np.clip(swing * 0.38, -30, 26)), 0)
        hang(side + "UpperArm", side + "Shoulder")
        limb(D, P, side + "UpperArm", side + "LowerArm", side + "Hand", wrist, bend(D["UpperChest"], wrist - P[side + "UpperArm"], -1, s, foot), hand)
        P[side + "Fingers"] = P[side + "Hand"] + D[side + "Hand"] @ (bones[side + "Fingers"] - bones[side + "Hand"])
        D[side + "Fingers"] = rotation(foot.get("yaw", 0) * s, foot.get("toes", 0), foot.get("roll", 0) * s)
        # Hind legs.
        foot = ask(("lh", "rh")[k], {})
        ball = bones[side + "Toes"] + np.maximum(foot.get("at", (0, 0, 0)), (-9, 0, -9))
        hock = rotation(foot.get("yaw", 0) * s, foot.get("pitch", 0), foot.get("roll", 0) * s)
        ankle = ball - hock @ (bones[side + "Toes"] - bones[side + "Foot"])
        hang(side + "UpperLeg", "Hips")
        limb(D, P, side + "UpperLeg", side + "LowerLeg", side + "Foot", ankle, bend(D["Hips"], ankle - P[side + "UpperLeg"], 1, s, foot), hock)
        P[side + "Toes"] = P[side + "Foot"] + D[side + "Foot"] @ (bones[side + "Toes"] - bones[side + "Foot"])
        D[side + "Toes"] = rotation(foot.get("yaw", 0) * s, foot.get("toes", 0), foot.get("roll", 0) * s)
    lift, aside, curl, curve = ask("tail", (0, 0, 0, 0))
    amount, phase = ask("sway", (0, 0))
    before = "Hips"
    for i in range(9):
        name = f"Tail_{i}"
        hang(name, before)
        wave = amount * math.sin(math.radians(phase) - i * 0.62) * (0.5 + 0.1 * i)
        D[name] = D[before] @ (rotation(aside + wave, lift, 0) if i == 0 else rotation(curve / 8 + wave, curl / 8, 0))
        before = name
    return [D[n] for n in bones.names], P["Hips"]


def bend(body, way, ahead, side, foot):
    """Where an elbow (ahead -1) or a knee (ahead 1) points: square to the leg, or with fold straight along the body, as when she lies on the ground."""
    square = np.cross(way, body[:, 0]) * ahead
    fold = foot.get("fold", 0.0)
    return lerp(square / max(np.linalg.norm(square), 1e-6), body @ np.array([0, 0.1, ahead]), fold) + body[:, 0] * side * foot.get("out", 0.14)


def limb(D, P, upper, lower, end, goal, pole, turn):
    """Bends two bones so that the third stands at a goal."""
    a, b = bones[lower] - bones[upper], bones[end] - bones[lower]
    joint, reached = two_bones(P[upper], goal, pole, np.linalg.norm(a), np.linalg.norm(b))
    axis = np.cross(a, b)
    new = np.cross(joint - P[upper], reached - joint)
    if np.linalg.norm(new) < 1e-6:
        new = axis
    P[lower], P[end] = joint, reached
    D[upper] = aimed(a, joint - P[upper], axis, new)
    D[lower] = aimed(b, reached - joint, axis, new)
    D[end] = turn


def acts():
    """All her clips."""
    reel = Reel(bones, solve)
    wave = lambda t, length, shift=0.0, times=1: math.sin(2 * math.pi * (t / length * times + shift))
    flick = lambda t, at, long=0.32: math.sin(np.clip((t - at) / long, 0, 1) * math.pi) ** 2
    blink = lambda t, *at: max(max(0.0, 1 - abs(t - a) / 0.10) for a in at)
    paws = lambda **k: {n: {**dict(at=(0, 0, 0), pitch=0.0, yaw=0.0, roll=0.0, toes=0.0, fold=0.0, out=0.16 if n in ("lh", "rh") else 0.12), **k.get(n, {})} for n in ("lf", "rf", "lh", "rh")}
    stand = dict(hips=(0, -0.018, 0), turn=(0, 0, 0), spine=(0, 0, 0), neck=(0, 6, 0), head=(0, 4, 0), jaw=0.0, ears=(0, 0), lids=0.0, gaze=(0, 0), tail=(4, 0, 18, 0), sway=(0, 0), **paws(lf=dict(at=(0.004, 0, 0.055)), rf=dict(at=(0, 0, -0.045)), lh=dict(at=(0, 0, -0.050)), rh=dict(at=(0, 0, 0.060))))

    def idle(t):
        a = wave(t, 5)
        look = 13 * wave(t, 5, 0.05) + 5 * wave(t, 5, 0.3, 2)
        return change(stand, hips=(0.010 * a, -0.018 + 0.004 * wave(t, 5, 0, 2), 0), turn=(0, 0, 0.8 * a), spine=(look * 0.12, -1.0 * wave(t, 5, 0.1, 2), -0.8 * a), neck=(look * 0.5, 6 + 1.5 * wave(t, 5, 0.12, 2), 0), head=(look, 4 + 2.0 * wave(t, 5, 0.2, 2), 3 * wave(t, 5, 0.4)), jaw=2 + 2 * wave(t, 5, 0.1, 2),
                      ears=(26 * flick(t, 1.3) + 20 * flick(t, 1.6, 0.25), 24 * flick(t, 3.5)), lids=blink(t, 0.9, 3.2, 3.45), gaze=(5 * wave(t, 5, 0.1), 0), tail=(6 + 2 * wave(t, 5, 0.2), 0, 22 + 8 * wave(t, 5, 0.35), 0), sway=(7.5, 360 * t / 5 * 2))

    reel.add("Idle", 5, idle)

    # Sitting upright, the tail around her paws.
    folded = dict(at=(0.050, 0, 0.470), pitch=-56, yaw=12, toes=0, fold=1.0, out=0.55)
    sit = change(stand, hips=(0, -0.505, 0.205), turn=(0, -55, 0), spine=(0, 27, 0), neck=(0, -12, 0), head=(0, 5, 0), tail=(-46, 14, -8, 150), lf=dict(at=(-0.020, 0, -0.02)), rf=dict(at=(-0.020, 0, -0.05)), lh=folded, rh=dict(folded, at=(-0.050, 0, 0.470)))

    def sitting(t):
        look = 15 * wave(t, 6, 0.0) + 5 * wave(t, 6, 0.2, 2)
        a = wave(t, 6, 0.1, 2)
        return change(sit, turn=(0, -55 - 0.6 * a, 0), spine=(look * 0.1, 27 + 0.8 * a, 0), neck=(look * 0.45, -12 + 1.2 * a, 0), head=(look, 5 + 2 * wave(t, 6, 0.2, 2), 5 * wave(t, 6, 0.55)), jaw=3 + 3 * a, ears=(24 * flick(t, 4.2), 26 * flick(t, 1.5) + 22 * flick(t, 1.8, 0.25)), lids=blink(t, 1.0, 2.9, 5.0), tail=(-46, 14, -8, 150 + 10 * wave(t, 6, 0, 2)))

    reel.add("Sit", 6, sitting)

    # On her belly, the paws ahead.
    ahead = dict(at=(-0.015, 0, 0.300), pitch=-44, fold=1.0, out=0.45)
    lie = change(stand, hips=(0, -0.525, 0), turn=(0, 0, 0), spine=(0, -9, 0), neck=(0, -8, 0), head=(0, 6, 0), tail=(-34, 16, 26, 95), lf=ahead, rf=dict(ahead, at=(0.015, 0, 0.240)), lh=dict(at=(0.085, 0, 0.200), pitch=-57, yaw=10, fold=1.0, out=0.45), rh=dict(at=(-0.085, 0, 0.200), pitch=-57, yaw=10, fold=1.0, out=0.45))

    def lying(t):
        look = 16 * wave(t, 6, 0.1) + 6 * wave(t, 6, 0.0, 2)
        a = wave(t, 6, 0, 2)
        return change(lie, spine=(look * 0.08, -9 - 1.0 * a, 0), neck=(look * 0.4, -8 + 1.0 * a, 0), head=(look, 6 + 2 * wave(t, 6, 0.15, 2), 4 * wave(t, 6, 0.4)), jaw=4 + 4 * a, ears=(24 * flick(t, 2.1), 22 * flick(t, 4.6)), lids=blink(t, 1.6, 3.9), tail=(-34, 16, 26, 95 + 30 * wave(t, 6, 0.2)), sway=(4, 360 * t / 6 * 2))

    reel.add("Lie", 6, lying)
    asleep = change(lie, spine=(-6, 8, 0), neck=(-6, 35, 0), head=(-10, 9, 8), jaw=0.0, lids=1.0, ears=(16, 16), tail=(-34, 16, 20, 150))
    reel.add("Sleep", 5, lambda t: change(asleep, hips=(0, -0.525 + 0.004 * wave(t, 5), 0), spine=(-6, 8 - 2.2 * wave(t, 5), 0), neck=(-6, 35 + 1.6 * wave(t, 5, -0.05), 0), ears=(16, 16 + 20 * flick(t, 3.1)), tail=(-34, 16, 20, 150 + 5 * wave(t, 5, 0.3))))

    # Low, slow and ready.
    prowl = change(stand, hips=(0, -0.105, -0.015), turn=(0, 3, 0), spine=(0, 4, 0), neck=(0, 34, 0), head=(0, 4, 0), jaw=9.0, ears=(30, 30), lids=0.16, tail=(2, 0, 4, 0), lf=dict(at=(0, 0, 0.10)), rf=dict(at=(0, 0, -0.06)), lh=dict(at=(0.005, 0, -0.03)), rh=dict(at=(-0.005, 0, 0.10)))
    reel.add("Ready", 2.4, lambda t: change(prowl, hips=(0.008 * wave(t, 2.4), -0.105 + 0.006 * wave(t, 2.4, 0, 2), -0.015), spine=(0, 4 + 1.2 * wave(t, 2.4, 0.1, 2), 0), head=(3 * wave(t, 2.4, 0.2), 4 + 1.5 * wave(t, 2.4, 0.1, 2), 3 * wave(t, 2.4)), jaw=9 + 4 * wave(t, 2.4, 0.2, 2), sway=(8, 360 * t / 2.4 * 2)))

    def step(phase, duty, length, high, roll, curl, reach=0.0):
        """One paw through a stride: on the ground from ahead to behind, then lifted, folded and set down again."""
        phase %= 1
        if phase < duty:
            s = phase / duty
            return dict(at=(0, 0, length * (0.5 - s) + reach), pitch=roll * smoothstep(0.55, 1.0, s), toes=0)
        s = (phase - duty) / (1 - duty)
        go = lerp(s, smoothstep(0, 1, s), 0.75)
        up = math.sin(math.pi * s ** 0.85)
        return dict(at=(0, high * up, length * (go - 0.5) + reach), pitch=float(lerp(roll, 0, s) + curl * math.sin(math.pi * min(s * 1.15, 1))), toes=float(curl * 0.8 * math.sin(math.pi * min(s * 1.2, 1))))

    def walk(t):
        T = 1.1
        f = t / T
        paw = lambda shift, fore: step(f - shift, 0.64, 0.61, 0.085 if fore else 0.070, 34 if fore else 26, 52 if fore else 34, 0.015 if fore else -0.01)
        narrow = lambda foot, side: {**foot, "at": (foot["at"][0] - 0.035 * side, *foot["at"][1:])}
        return change(stand, hips=(0.013 * wave(t, T, 0.12), -0.034 + 0.010 * wave(t, T, 0.05, 2), 0), turn=(4 * wave(t, T, 0.30), 1.0 * wave(t, T, 0.2, 2), 3.0 * wave(t, T, 0.10)), spine=(-7 * wave(t, T, 0.30), -0.8 * wave(t, T, 0.4, 2), -4.0 * wave(t, T, 0.05)), neck=(2 * wave(t, T, 0.1), 16 + 3.0 * wave(t, T, 0.1, 2), 0), head=(1.5 * wave(t, T, 0.1), 5 + 2.0 * wave(t, T, 0.2, 2), 0), jaw=4.0,
                      tail=(4, 0, 20, 0), sway=(6, 360 * f), lh=narrow(paw(0.0, False), 1), lf=narrow(paw(0.25, True), 1), rh=narrow(paw(0.5, False), -1), rf=narrow(paw(0.75, True), -1))

    reel.add("Walk", 1.1, walk)

    def run(t):
        T = 0.60
        f = t / T
        fore = lambda shift: step(f - shift, 0.21, 0.76, 0.20, 40, 70, 0.10)
        hind = lambda shift: step(f - shift, 0.21, 0.76, 0.17, 34, 40, 0.09)
        # The spine opens when the hind legs push and closes when they reach under the belly.
        bend = math.cos(2 * math.pi * (f - 0.33))
        return change(stand, hips=(0, -0.045 + 0.050 * math.cos(4 * math.pi * (f - 0.36)) + 0.02 * bend, 0.05 * bend), turn=(0, 8 * math.cos(2 * math.pi * (f - 0.62)) + 7 * bend, 0), spine=(0, 5 - 17 * bend, 0), neck=(0, 28 + 6 * math.cos(2 * math.pi * (f - 0.72)), 0), head=(0, 8 + 4 * math.cos(2 * math.pi * (f - 0.78)), 0), jaw=12 + 5 * bend, ears=(34, 34), lids=0.1,
                      tail=(26 + 22 * math.cos(2 * math.pi * (f - 0.75)), 0, 40 * math.cos(2 * math.pi * (f - 0.95)), 0), sway=(3, 360 * f), lh=hind(0.0), rh=hind(0.11), rf=fore(0.47), lf=fore(0.60))

    reel.add("Run", 0.60, run)

    # She gathers breath, throws her head up and lets the mountain hear it.
    base = change(idle(0.0), sway=(7.5, 0))
    fade = lambda t, length: 7.5 * (1 - math.sin(math.pi * t / length)) + 5
    inhale = change(base, hips=(0, -0.055, -0.045), turn=(0, 2, 0), spine=(0, 6, 0), neck=(0, 30, 0), head=(0, 26, 0), jaw=8.0, ears=(18, 18), lids=0.35)
    roar = change(base, hips=(0, -0.045, 0.045), turn=(0, -3, 0), spine=(0, -9, 0), neck=(0, -8, 0), head=(0, -20, 0), jaw=44.0, ears=(38, 38), lids=0.45, tail=(30, 0, -10, 0))
    shaken = lambda yaw, roll: change(roar, neck=(yaw * 0.5, -5, 0), head=(yaw, -17, roll), jaw=46.0)
    growl = change(roar, hips=(0, -0.05, 0.03), neck=(0, 12, 0), head=(0, 2, 0), jaw=22.0)
    keys = Keys([(0, base), (0.38, inhale, "flow"), (0.62, roar, "flow"), (0.86, shaken(9, 6), "flow"), (1.12, shaken(-9, -6), "flow"), (1.38, shaken(6, 4), "flow"), (1.66, growl, "flow"), (2.6, base)])
    reel.add("Roar", 2.6, lambda t: change(keys(t), sway=(fade(t, 2.6), 360 * t / 2.6)))

    # The pounce goes where the prey stands, far ahead of her.
    leap = 2.55
    there = lambda q, by=leap: change(q, hips=tuple(np.add(q["hips"], (0, 0, by))), **{n: dict(at=tuple(np.add(q[n]["at"], (0, 0, by)))) for n in ("lf", "rf", "lh", "rh")})
    crouch = change(prowl, hips=(0, -0.265, -0.085), turn=(0, 5, 0), spine=(0, 3, 0), neck=(0, 38, 0), head=(0, -2, 0), jaw=6.0, tail=(16, 0, 10, 0), lf=dict(at=(0, 0, 0.14), out=0.35), rf=dict(at=(0, 0, 0.09), out=0.35), lh=dict(at=(0.01, 0, 0.13), pitch=-20, out=0.4), rh=dict(at=(-0.01, 0, 0.18), pitch=-20, out=0.4))
    wiggle = lambda s: change(crouch, hips=(0.022 * s, -0.270, -0.095), turn=(3 * s, 5, 5 * s), spine=(-3 * s, 3, -5 * s))
    reach_up = lambda z, y, pitch: dict(at=(0.02, y, z), pitch=pitch, toes=pitch * 0.6, out=0.2)
    push = change(crouch, hips=(0, 0.02, 0.42), turn=(0, -27, 0), spine=(0, -14, 0), neck=(0, 2, 0), head=(0, -4, 0), jaw=24.0, ears=(36, 36), tail=(-6, 0, -20, 0), lf=reach_up(0.86, 0.50, 20), rf=reach_up(0.78, 0.44, 20), lh=dict(at=(0, 0, 0.13), pitch=44, toes=0, out=0.16), rh=dict(at=(0, 0, 0.18), pitch=44, toes=0, out=0.16))
    fly = change(push, hips=(0, 0.30, 1.30), turn=(0, -8, 0), spine=(0, -17, 0), neck=(0, 14, 0), head=(0, 0, 0), jaw=38.0, tail=(30, 0, 10, 0), lf=reach_up(2.02, 0.44, -34), rf=reach_up(1.94, 0.50, -34), lh=dict(at=(0, 0.36, 0.66), pitch=78, toes=60), rh=dict(at=(0, 0.32, 0.74), pitch=78, toes=60))
    strike = change(there(crouch), hips=(0, 0.07, leap - 0.36), turn=(0, 13, 0), spine=(0, 2, 0), neck=(0, 34, 0), head=(0, 14, 0), jaw=30.0, tail=(46, 0, 30, 0), lf=dict(at=(0.03, 0, leap + 0.26), pitch=0, toes=0, out=0.4), rf=dict(at=(-0.03, 0, leap + 0.17), pitch=0, toes=0, out=0.4), lh=dict(at=(0, 0.30, leap - 0.52), pitch=60, toes=50, out=0.16), rh=dict(at=(0, 0.24, leap - 0.42), pitch=60, toes=50, out=0.16))
    land = change(strike, hips=(0, -0.20, leap - 0.05), turn=(0, 6, 0), spine=(0, 4, 0), neck=(0, 40, 0), head=(0, 16, 0), jaw=16.0, tail=(30, 0, 30, 0), lh=dict(at=(0.01, 0, leap + 0.16), pitch=-12, toes=0, out=0.35), rh=dict(at=(-0.01, 0, leap + 0.22), pitch=-12, toes=0, out=0.35))
    end = there(change(base))
    rise = change(end, hips=(0, -0.07, leap), neck=(0, 18, 0), head=(0, 8, 0), jaw=8.0, lf=dict(at=(0, 0.035, leap + 0.17), pitch=16), rf=dict(at=(0, 0, leap + 0.17)), lh=dict(at=(0, 0, leap + 0.16)), rh=dict(at=(0, 0.03, leap + 0.15), pitch=14))
    settle = change(end, hips=(0, -0.04, leap), lh=dict(at=(0, 0.03, leap + 0.06), pitch=14), rf=dict(at=(0, 0.03, leap + 0.06), pitch=16))
    keys = Keys([(0, base), (0.28, crouch, "flow"), (0.40, wiggle(1), "flow"), (0.52, wiggle(-1), "flow"), (0.64, change(wiggle(0.4), hips=(0.01, -0.290, -0.125)), "flow"), (0.80, push, "flow"), (0.98, fly, "flow"), (1.13, strike, "flow"), (1.27, land, "flow"), (1.44, change(land, hips=(0, -0.17, leap - 0.03)), "flow"), (1.68, rise, "flow"), (1.86, settle, "flow"), (2.10, end)])
    reel.add("Pounce", 2.10, lambda t: change(keys(t), sway=(fade(t, 2.1), 0)))

    # A blow with the right paw.
    cocked = change(prowl, hips=(0.045, -0.090, -0.01), turn=(-9, -4, -5), spine=(-12, -5, -8), neck=(-8, 12, 0), head=(-4, 4, -8), jaw=16.0, lf=dict(at=(-0.03, 0, 0.10)), rf=dict(at=(-0.09, 0.52, 0.17), pitch=30, toes=25, out=0.5))
    swipe = change(cocked, hips=(0.02, -0.095, 0.075), turn=(9, 5, 4), spine=(16, 4, 9), neck=(8, 30, 0), head=(6, 6, 9), jaw=36.0, rf=dict(at=(0.20, 0.30, 0.44), pitch=-24, toes=-10, roll=-30, out=0.7))
    through = change(swipe, hips=(0.015, -0.110, 0.07), turn=(12, 7, 5), spine=(20, 6, 9), rf=dict(at=(0.27, 0.02, 0.27), pitch=0, toes=0, roll=0, out=0.4))
    ready = change(prowl, sway=(8, 0))
    keys = Keys([(0, ready), (0.32, cocked, "flow"), (0.40, change(cocked, rf=dict(at=(-0.10, 0.55, 0.16))), "flow"), (0.50, swipe, "flow"), (0.62, through, "flow"), (0.80, change(through, jaw=20.0), "flow"), (1.04, change(ready, rf=dict(at=(0.05, 0.05, 0.05), pitch=24), jaw=12.0), "flow"), (1.3, ready)])
    reel.add("Strike", 1.3, lambda t: change(keys(t), sway=(8, 360 * t / 1.3)))
    return reel
