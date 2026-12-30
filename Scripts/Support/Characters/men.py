"""What makes the strong men of the game look like men: a frame wide enough for their arms, and a hard, broad face.

Supports build.py and is not run directly. Everything here moves the body before clothes are cut from it.
"""
import numpy as np

import groom
import rig
from surface import lerp, smoothstep

arm_bones = ("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")


def widen(p, aim, wide, waist, high, lift=0.0):
    """Carries the shoulders and the arms outward by so many meters, and draws the ribs out with them, from nothing at the waist to all of it below the shoulders. Lift raises the shoulders with them.
    Without this, thick arms hang inside of a broad chest. The joints go along, so the skeleton is made anew."""
    h = p.h
    v = h.v
    arms = np.clip(sum(h.source.weights[:, k] for k, b in enumerate(h.source.bones) if b.startswith(arm_bones)), 0, 1)
    x = np.abs(v[:, 0])
    trunk = smoothstep(0.02, p.joint["LeftUpperArm"][0], x) * smoothstep(waist, high, v[:, 1])
    v[:, 0] += np.sign(v[:, 0]) * wide * lerp(trunk, 1.0, arms)
    v[:, 1] += lift * lerp(trunk * smoothstep(0.10, 0.20, x), 1.0, arms)
    p.sk = rig.Skeleton(h, aim)
    p.prepare()


def harden(p, brow=1.0, jaw=1.0, chin=1.0, cheeks=1.0, nose=1.0, neck=1.0, head=1.04, slope=1.0):
    """Gives a face the bones of a man: a ridge above deep eyes, a forehead that leans back, a broad jaw with corners, a square chin, and a neck as wide as the jaw. All are shares of what suits a strong man."""
    h, source = p.h, p.source
    v = h.v
    eye = groom.source_joint(source, "joint-l-eye")
    base = source.vertices
    size = np.linalg.norm(h.joint("joint-l-eye") - h.joint("joint-r-eye")) / 2 / 0.032
    side = np.where(base[:, 0] < 0, -1.0, 1.0)
    u, high, deep = np.abs(base[:, 0]) / eye[0], (base[:, 1] - eye[1]) / eye[0], base[:, 2]
    angle = np.degrees(np.arctan2(np.abs(base[:, 0]), deep - 0.35))
    share, throat = h.weight("head"), h.weight("neck_01")
    front = smoothstep(0.35, 0.75, deep)
    bell = lambda q, at, wide: np.exp(-((q - at) / wide) ** 2)
    middle = np.clip(u / 0.35, 0, 1)
    move = np.zeros_like(v)
    # The ridge above the eyes, heaviest toward the nose; the lids stay where they are.
    ridge = bell(high, 0.72, 0.30) * (1 - smoothstep(1.35, 1.95, u)) * front * brow
    move[:, 2] += 0.0075 * ridge * lerp(1.0, 0.75, smoothstep(0.2, 1.4, u))
    move[:, 1] -= 0.0026 * ridge
    move[:, 2] -= 0.0080 * smoothstep(1.3, 2.9, high) * front * slope
    # The jaw: its corners below the ears, its lower edge, and the chin.
    corner = bell(high, -2.35, 0.95) * smoothstep(34, 58, angle) * (1 - smoothstep(84, 104, angle))
    move[:, 0] += side * 0.0125 * corner * jaw
    move[:, 1] -= 0.0030 * bell(high, -2.9, 0.7) * smoothstep(34, 58, angle) * (1 - smoothstep(84, 104, angle)) * jaw
    edge = bell(high, -3.05, 0.60) * bell(u, 1.15, 0.60) * front
    move[:, 0] += side * 0.0070 * edge * jaw
    square = bell(high, -3.35, 0.48) * front
    move[:, 0] += side * 0.0050 * square * bell(u, 0.62, 0.42) * middle * chin
    move[:, 2] += 0.0055 * square * bell(u, 0.0, 0.85) * chin
    move[:, 1] -= 0.0035 * square * bell(u, 0.0, 1.0) * chin
    # High hard cheekbones, and the cheeks below them drawn in.
    move[:, 0] += side * 0.0045 * bell(high, -0.62, 0.36) * bell(angle, 44, 16) * cheeks
    move[:, 2] += 0.0020 * bell(high, -0.62, 0.34) * bell(u, 1.35, 0.45) * front * cheeks
    move[:, 0] -= side * 0.0032 * bell(high, -1.65, 0.42) * bell(u, 1.45, 0.38) * front * cheeks
    # A strong straight nose.
    move[:, 2] += 0.0024 * bell(high, -0.25, 0.55) * bell(u, 0.0, 0.26) * front * nose
    move[:, 0] += side * 0.0016 * bell(high, -0.75, 0.75) * bell(u, 0.30, 0.20) * front * nose
    v += move * size * share[:, None]
    # The whole head in breadth, ears and all, and the neck.
    v[:, 0] *= 1 + (head - 1) * share
    root = p.joint["Neck"]
    top = p.joint["Head"]
    behind = lerp(root[2], top[2], np.clip((v[:, 1] - root[1]) / (top[1] - root[1]), 0, 1)) - 0.012
    v[:, 0] *= 1 + 0.26 * neck * throat
    v[:, 2] += (v[:, 2] - behind) * 0.14 * neck * throat
    p.prepare()


def face_paint(shade="#7a4028", hollow=0.13, shadow=0.36):
    """A layer for the skin: shadow below the brow and under the cheekbones, a line from the nose to the corner of the mouth, and the split of the chin. Nothing of it looks like makeup."""
    def paint(skin):
        u, v, front = skin.u, skin.v, skin.front

        def soft(cu, cv, ru, rv):
            return np.exp(-(((u - cu) / ru) ** 2 + ((v - cv) / rv) ** 2)) * front

        # u runs out from the middle of the eye (-1 is the middle of the face), v up from it, both in half the distance between the eyes.
        skin.tint(soft(-0.10, 0.36, 0.62, 0.17) * shadow, shade)
        skin.tint(soft(-0.62, 0.16, 0.20, 0.34) * shadow * 0.8, shade)
        across = (v + 1.35) - (u - 0.45) * 0.55
        skin.tint(np.exp(-((across / 0.26) ** 2 + ((u - 0.55) / 0.50) ** 2)) * front * hollow, shade)
        fold = (v + 1.95) + (u + 0.42) * 1.9
        skin.tint(np.exp(-((fold / 0.10) ** 2 + ((v + 1.85) / 0.36) ** 2)) * front * 0.20, shade)
        skin.tint(soft(-1.0, 0.62, 0.10, 0.20) * 0.18, shade)
        skin.tint(soft(-1.0, -2.78, 0.42, 0.10) * 0.24, shade)
    return paint


def lump(q, center, radii, turn=0.0):
    """How much of a round mass is at each point, from 0 to 1. Turn leans it, in degrees, from its height towards its breadth."""
    d = q - np.asarray(center, float)
    a = np.radians(turn)
    x, y = d[:, 0] * np.cos(a) + d[:, 1] * np.sin(a), d[:, 1] * np.cos(a) - d[:, 0] * np.sin(a)
    return np.exp(-(x / radii[0]) ** 2 - (y / radii[1]) ** 2 - (d[:, 2] / radii[2]) ** 2)
