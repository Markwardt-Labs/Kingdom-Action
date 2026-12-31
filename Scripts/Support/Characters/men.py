"""What makes the strong men of the game look like men: a frame wide enough for their arms, and a hard, broad face.

Supports build.py and is not run directly. Everything here moves the body before clothes are cut from it.
"""
import numpy as np
from PIL import Image, ImageFilter

import groom
import rig
from skin import curve_distance, spline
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


def harden(p, jaw=1.0, chin=1.0, neck=1.0):
    """Gives a face the lower half of a man's: a broad jaw with corners, a square chin, and a neck as wide as the jaw. All are shares of the most a face can take before it looks like a brick."""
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
    move = np.zeros_like(v)
    # The jaw: its corners below the ears, its lower edge, and the chin.
    corner = bell(high, -2.35, 0.95) * smoothstep(34, 58, angle) * (1 - smoothstep(84, 104, angle))
    move[:, 0] += side * 0.0125 * corner * jaw
    move[:, 1] -= 0.0030 * bell(high, -2.9, 0.7) * smoothstep(34, 58, angle) * (1 - smoothstep(84, 104, angle)) * jaw
    edge = bell(high, -3.05, 0.60) * bell(u, 1.15, 0.60) * front
    move[:, 0] += side * 0.0070 * edge * jaw
    square = bell(high, -3.35, 0.48) * front
    move[:, 0] += side * 0.0050 * square * bell(u, 0.62, 0.42) * np.clip(u / 0.35, 0, 1) * chin
    move[:, 2] += 0.0055 * square * bell(u, 0.0, 0.85) * chin
    move[:, 1] -= 0.0035 * square * bell(u, 0.0, 1.0) * chin
    v += move * size * share[:, None]
    root = p.joint["Neck"]
    top = p.joint["Head"]
    behind = lerp(root[2], top[2], np.clip((v[:, 1] - root[1]) / (top[1] - root[1]), 0, 1)) - 0.012
    v[:, 0] *= 1 + 0.26 * neck * throat
    v[:, 2] += (v[:, 2] - behind) * 0.14 * neck * throat
    p.prepare()


def lids(painter):
    """A layer for the skin: what an upper lid shows only while it is closed has the color of the skin around it, with a dark line along its edge. It lies folded away when the light is baked, and would be a dark hole at every blink."""
    source = painter.c.source
    share, far = np.zeros(len(source.vertices)), np.full(len(source.vertices), 9.0)
    for side in ("left", "right"):
        moved, by = source.target(f"expression/units/caucasian/eye-{side}-closure")
        share[moved] = np.maximum(share[moved], np.linalg.norm(by, axis=1))
        # Lashes grow from the edge.
        for lash in source.vertices[source.vertices_of(f"helper-{side[0]}-eyelashes-2")]:
            far[moved] = np.minimum(far[moved], np.linalg.norm(source.vertices[moved] - lash, axis=1))
    closing = painter.c.of(share)
    lid = smoothstep(0.08, 0.40, closing / closing.max())
    painter.tint(lid * 0.85, "#b2734f")
    painter.tint(smoothstep(0.35, 0.90, painter.c.of((far < 0.007).astype(float))) * 0.75, "#3a1c12")
    if painter.occlusion is not None:
        painter.occlusion = lerp(painter.occlusion, np.maximum(painter.occlusion, 0.85), lid)


def folds(painter):
    """A layer for the skin: where it is folded, no light from behind is caught. The joints of a raised arm turn what lies between arm and chest so far that it would shine all over, in a roar the mouth would glint inside, in its corners and along the folds beside it, and the edges of the lids would be bright lines around the eyes."""
    far = lambda x, y, z: np.sqrt((painter.ax - x) ** 2 + (painter.y - y) ** 2 + (painter.z - z) ** 2)
    painter.bare *= 1 - smoothstep(1.25, 0.75, far(1.48, 4.60, 0.30)) * smoothstep(0.55, 0.15, painter.lit)
    corner = smoothstep(0.10, 0.05, far(0.26, 6.615, 1.43))
    painter.bare *= 1 - corner
    # The corners of the mouth never close quite. As dark as the rest of its inside they would be two holes.
    painter.tint(corner * 0.85, "#a4644b")
    if painter.occlusion is not None:
        painter.occlusion = lerp(painter.occlusion, np.maximum(painter.occlusion, 0.72), corner)
    inside = Image.fromarray((painter.c.sheet(painter.mask("inside-mouth")) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(painter.c.size / 500))
    painter.bare *= 1 - np.maximum(smoothstep(0.05, 0.35, np.array(inside)[painter.c.filled] / 255), painter.mask("eyelids"))
    # A throat that shines looks wet.
    source = painter.c.source
    painter.bare *= 1 - 0.65 * smoothstep(0.35, 0.85, painter.c.of(source.weights[:, source.bones.index("neck_01")])) * smoothstep(-0.2, 0.3, painter.z)
    beside, _ = curve_distance(painter.ax / painter.eye[0], painter.v, spline([(0.52, -1.35), (0.82, -1.78), (1.02, -2.25), (1.04, -2.70)]))
    painter.bare *= 1 - 0.5 * smoothstep(0.75, 0.05, beside) * painter.front


def matte(painter):
    """A layer for the skin: the face shines less than the body. His hair shades one part of a cheek and leaves another in the light, which would gleam there like a wet patch."""
    painter.rough = np.maximum(painter.rough, lerp(painter.rough, 0.68, painter.front))
    painter.bare *= 1 - 0.45 * painter.front


def lump(q, center, radii, turn=0.0):
    """How much of a round mass is at each point, from 0 to 1. Turn leans it, in degrees, from its height towards its breadth."""
    d = q - np.asarray(center, float)
    a = np.radians(turn)
    x, y = d[:, 0] * np.cos(a) + d[:, 1] * np.sin(a), d[:, 1] * np.cos(a) - d[:, 0] * np.sin(a)
    return np.exp(-(x / radii[0]) ** 2 - (y / radii[1]) ** 2 - (d[:, 2] / radii[2]) ** 2)
