"""What the women of the kingdom share: a tall and shapely figure, a young face that each of them varies, makeup, long hair that lies close to the head, and what is worn below their skirts.

Supports build.py and is not run directly. The characters in cast/ change what makes each of them herself.
"""
import math

import numpy as np

import tresses
from decals import Decal
from fitting import fine_lashes, lift_bust, round_bust, tuck
from person import Person
from skin import curve_distance, spline
from surface import lerp, smoothstep, unit


def woman(source, aim, name, shape=None, look=None, **more):
    """A young woman of the kingdom; the characters change what they need."""
    details = {**{"eyes/eye-scale": 0.75, "mouth/mouth-lowerlip-volume": 0.45, "mouth/mouth-upperlip-volume": 0.45, "mouth/mouth-scale-horiz": 0.1, "nose/nose-scale-vert": -0.15, "nose/nose-width2": -0.3, "nose/nose-point-width": -0.3,
                  "chin/chin-width": -0.2, "cheek/cheek-bones": 0.35, "breast/nipple-point": -1.0, "breast/nipple-size": -1.0, "hip/hip-waist": 0.25, "neck/neck-scale-horiz": -0.2}, **(shape or {}).pop("details", {})}
    shape = {**dict(gender="female", muscle=0.55, weight=0.46, height=0.55, proportions=1.0, cup=0.85, firmness=0.9), **(shape or {}), "details": details}
    look = {**dict(skin="#e2aa86", lips="#bf5a58", lips_amount=0.85, eyeshadow="#8a5a50", eyeshadow_amount=0.35, blush=0.34, nose=0.12, liner=0.95, lower_liner=0.4, roughness=0.5, cavity=0.55, shine=0.4, muscle=0.22, muscle_parts=("collar", "belly", "back", "limbs"),
                   brow=dict(color="#6a4522", width=0.1)), **(look or {})}
    return Person(name, source, aim, shape, look, **{**dict(eyes="#4a86c8", head=1.1, hands=1.0, tall=1.72), **more})


# Tall and long-legged, narrow in the waist and full above and below it. The face is slim and young; each woman gets hers by changing some of it.
figure = {
    "torso/torso-scale-horiz": -0.05, "breast/breast-trans": 1.1, "breast/breast-volume-vert": 0.7, "torso/measure-waist-circ": -0.7, "torso/measure-underbust-circ": -0.2, "torso/measure-hips-circ": 0.2, "stomach/stomach-tone": 0.4,
    "hip/hip-scale-horiz": 0.45, "buttocks/buttocks-volume": 0.3, "arms/measure-upperarm-circ": -0.2,
    "legs/measure-thigh-circ": 0.15, "legs/measure-knee-circ": -0.3, "legs/measure-calf-circ": -0.15, "legs/measure-upperleg-height": 0.55, "legs/measure-lowerleg-height": 0.7,
    "neck/neck-scale-vert": 0.2, "neck/neck-scale-horiz": -0.35,
}
face = {
    "head/head-oval": 0.22, "head/head-fat": -0.18, "head/head-invertedtriangular": 0.2, "head/head-scale-horiz": -0.17, "head/head-scale-vert": -0.05, "head/head-age": -0.5,
    "forehead/forehead-scale-vert": -0.35, "forehead/forehead-temple": -0.1,
    "cheek/cheek-volume": 0.1, "cheek/cheek-inner": 0.15, "cheek/cheek-bones": 0.02, "cheek/cheek-trans": -0.06,
    "chin/chin-width": -0.45, "chin/chin-height": -0.1, "chin/chin-prominent": 0.05, "chin/chin-bones": -0.08, "chin/chin-jaw-drop": -0.12,
    "eyes/eye-scale": 0.86, "eyes/eye-height2": 0.42, "eyes/eye-height3": 0.08, "eyes/eye-corner2": 0.18, "eyes/eye-trans": 0.06, "eyes/eye-trans-out": 0.1, "eyes/eye-bag": -0.7,
    "eyebrows/eyebrows-angle": 0.26, "eyebrows/eyebrows-trans": -0.2,
    "nose/nose-scale-horiz": -0.22, "nose/nose-width2": -0.3, "nose/nose-volume": -0.18,
    "mouth/mouth-lowerlip-volume": 0.45, "mouth/mouth-upperlip-volume": 0.34, "mouth/mouth-upperlip-height": -0.05, "mouth/mouth-cupidsbow": 0.45,
    "mouth/mouth-scale-horiz": 0.25, "mouth/mouth-scale-vert": -0.07, "mouth/mouth-scale-depth": -0.35, "mouth/mouth-trans": 0.07, "mouth/mouth-angles": -0.38,
    "ears/ear-scale": -0.5, "ears/ear-wing": -0.8,
}

# The shape of the face, fitted to reference pictures: vertices of the base mesh and how far each goes (faces.py). The mouth is set for talking.
# The nose is held where the targets put it: fitted to pictures it came out long, pinched and unreal.
shape_of_face = dict(reach=0.022, smooth=8,
                     lower={"raise": [(-0.13, 0), (-0.09, 0.006), (-0.067, 0.0075), (-0.042, 0.0045), (-0.024, 0.0035), (-0.006, 0)],
                            "narrow": [(-0.11, 0), (-0.075, 0.23), (-0.05, 0.19), (-0.024, 0.085), (0, 0.02), (0.02, 0)]},
                     mouth={"upper-teeth": (0, -0.0023, 0), "lower-teeth": (0, -0.003, -0.002), "tongue": (0, -0.004, -0.012), "follow": 1.0},
                     still=(881, 5379, 941, 7644, 944, 7582, 877, 797, 7489, 770, 857, 11979, 5378), moves={
    "eye_inner": (6847, (0.0008, -0.0003, -0.0012)), "eye_outer": (7962, (0.0032, 0.0018, -0.0004)), "lid_top": (6785, (0.0019, 0, 0)), "lid_bottom": (8009, (0.002, -0.0005, -0.0002)),
    "bridge": (134, (0, 0, 0)), "nose_tip": (302, (0, 0, 0)), "nose_wing": (7099, (0, 0, 0)), "subnasale": (312, (0, 0, 0)),
    "mouth_corner": (7249, (0.0021, -0.0027, -0.0003)), "cupid": (7210, (0.0004, -0.0025, -0.0003)), "upper_center": (455, (0, -0.0023, -0.0003)), "stomion": (474, (0, -0.0013, -0.0002)),
    "lower_bottom": (492, (0, -0.0005, -0.0006)), "chin_bottom": (5225, (0, -0.0024, -0.0007)), "chin_side": (7628, (0.0009, -0.0047, -0.0002)), "jaw_front": (7619, (0.0016, -0.0016, -0.0005)),
    "jaw_mid": (7457, (0.0029, -0.0002, -0.0004)), "jaw_angle": (11850, (0.0033, -0.0008, -0.0003)), "cheek_low": (11847, (0.0028, -0.0006, 0.0006)), "cheek_side": (11844, (0.0006, -0.0011, 0.0002)),
    "temple": (7576, (0, -0.0014, -0.0002)), "cheek_front": (11909, (0.0022, -0.0005, 0.0026)), "cheek_hollow": (11906, (0.0028, -0.0006, 0.002)), "nose_side": (11864, (0, 0, 0)),
    "brow_ridge": (6996, (0.001, 0.0016, -0.0006)), "forehead": (3750, (0, -0.0006, -0.0003)), "forehead_side": (11808, (-0.0006, -0.001, -0.0002)), "chin_front": (5162, (0, -0.0015, -0.0007)),
    "jaw_under": (7501, (0.0009, -0.0035, -0.0002)),
})


def makeup(lid="#3a2026", brow_bone="#57303a", below="#4a2a2e", blush="#d0524e", light="#ffd9c4", shade="#86402f", lip="#5a1820", lip_edge="#6e2430", lip_light="#e59a92", smoke=1.0, wing=1.0, liner=1.0, cheeks=1.0, crease="#8a4a30"):
    """A layer for the skin: a face painted as boldly as the drawings it follows. Matte, a winged line and smoked lids around the eyes, and soft color high on the cheeks. The amounts say how much of it she wears."""
    def paint(skin):
        u, v, front = skin.u, skin.v, skin.front
        # u runs out from the middle of the eye (-1 is the middle of the face), v up from it, both in half the distance between the eyes.
        def soft(cu, cv, ru, rv):
            return np.exp(-(((u - cu) / ru) ** 2 + ((v - cv) / rv) ** 2)) * front

        def along(points, width):
            d, t = curve_distance(u, v, spline(points, 24))
            return np.exp(-(d / width) ** 2) * front, t

        # A young face: no shade under the cheekbones, only light and warmth high on the cheeks, and a little under the lip.
        # The nose is left as it is modelled, with its creases as deep as anywhere on the body, so that its wings stand off the cheeks.
        if skin.relief is not None:
            nose = np.exp(-(((u + 1) / 0.75) ** 4 + ((v + 1.15) / 0.55) ** 4)) * front
            skin.tint(np.clip(-skin.relief, 0, 1) * 0.33 * nose, crease, True)
        skin.tint(soft(0.25, -0.7, 0.5, 0.26) * 0.14, light)
        skin.tint(soft(-1.0, -2.82, 0.34, 0.13) * 0.13, shade)
        skin.tint(soft(-1.0, -3.2, 0.3, 0.2) * 0.14, light)
        skin.tint(soft(0.55, -1.0, 0.6, 0.42) * 0.15 * cheeks, blush)
        # Smoked lids: dark at the lashes, thinning towards the brow and drawn out past the corner.
        smoked, _ = along([(-0.28, 0.09), (-0.05, 0.24), (0.3, 0.24), (0.66, 0.3)], 0.15)
        skin.tint(smoked * 0.82 * smoke, lid)
        skin.tint(soft(0.32, 0.36, 0.42, 0.2) * 0.5 * smoke, brow_bone)
        skin.tint(soft(0.02, -0.27, 0.45, 0.11) * 0.42 * smoke, below)
        # The lines along the lashes: heavy above, swept up into a wing, and firm below.
        for points, thin, thick, strength in (([(-0.44, -0.01), (-0.27, 0.11), (0.0, 0.16), (0.27, 0.14), (0.47, 0.05)], 0.026, 0.062, 0.98),
                                              ([(0.38, 0.05), (0.56, 0.12), (0.72, 0.27)], 0.06, 0.006, 0.98 * wing),
                                              ([(-0.4, -0.04), (-0.15, -0.145), (0.18, -0.16), (0.48, -0.01)], 0.022, 0.05, 0.9)):
            d, t = curve_distance(u, v, spline(points, 24))
            half = thin + (thick - thin) * t
            skin.tint((1 - smoothstep(half * 0.6, half * 1.25, d)) * strength * liner * front, "#140a09")
        # A smile folds the cheeks beside the mouth: what lies dark in these folds would make her look old.
        fold = np.exp(-(((u + 0.3) / 0.42) ** 4 + ((v + 1.85) / 0.75) ** 4)) * front
        if skin.occlusion is not None:
            skin.occlusion = lerp(skin.occlusion, np.maximum(skin.occlusion, 0.85), fold)
        lips = skin.mask("lips") * front
        skin.tint(lips * (1 - lips) * 2.0, lip_edge)
        # The upper lip turns away from the light; the fullness of the lower catches it.
        skin.tint(lips * smoothstep(-2.24, -2.12, v) * 0.3, lip)
        skin.tint(soft(-1.0, -2.4, 0.22, 0.075) * lips * 0.45, lip_light)
        skin.rough = lerp(skin.rough, 0.72, front * (1 - lips))
    return paint


def dressed(p, rise=0.03):
    """Gets the body ready before anything is cut from it: a bust that is carried high and even, and full lashes."""
    lift_bust(p, rise)
    round_bust(p)
    fine_lashes(p, 1.12)


def drape(t, comb, framing, left=0.0, length=1.0, body=66, bloom=0.07, volume=1.0):
    """The guides of a long mane that lies close to the skull and stays clear of the face: its body, a second coat that closes the crown, and the locks that frame the face. Left is how much more of it falls to her left."""
    t.grown(body, 0.98 * length, comb, lift=0.2, volume=0.013 * volume, gravity=0.34, front=40, layers=0.34, messy=0.1, spread=0.14, bloom=bloom, start=0.14)
    t.grown(18, 0.62 * length, comb, lift=0.24, volume=0.016 * volume, gravity=0.4, front=30, low=42, layers=0.25, messy=0.1, spread=0.14, bloom=0.03, start=0.12)
    # The hair that frames the face leaves the parting, follows the temples down and opens out in front of the shoulders.
    for s in (1, -1):
        more = left if s > 0 else 0.0
        for a, start, out, end, wide in ((4, 80, 0.008, 0.72, 0.05), (9, 68, 0.012, 0.66, 0.085), (14, 57, 0.011, 0.56, 0.12), (24, 48, 0.011, 0.48, 0.15), (34, 40, 0.009, 0.42, 0.18)):
            path = t.on_head([(s * a, start, 0.003), (s * (a + 16), start, out), (s * (a + 38), start - 17, out + 0.003), (s * (a + 54), start - 42, out + 0.004), (s * (a + 64), start - 66, out + 0.008)])
            last = path[-1]
            wide += 0.05 + 0.04 * more
            end *= length
            path = np.concatenate([path, [last + (s * wide * 0.15, -0.09, -0.035), last + (s * wide * 0.7, -0.09 - end * 0.34, -0.09), last + (s * wide, -0.09 - end * 0.7, -0.11), last + (s * wide * 1.3, -0.09 - end, -0.1)]])
            t.guide(path, size=1.0, spread=0.038, start=0.18, **framing)
        # Two locks sweep from the parting over the corners of the forehead, which gives the hairline its shape.
        for out, low, end, wide in ((0.011, 0, 0.6, 0.07), (0.016, 8, 0.5, 0.12)):
            path = t.on_head([(s * 3, 74 - low, 0.004), (s * 17, 55 - low, out), (s * 32, 42 - low, out), (s * 50, 31 - low, out), (s * 66, 10 - low, out + 0.004), (s * 78, -22, out + 0.008)])
            last = path[-1]
            wide += 0.05 + 0.04 * more
            end *= length
            path = np.concatenate([path, [last + (s * wide * 0.3, -0.09, -0.02), last + (s * wide * 0.8, -0.09 - end * 0.45, -0.05), last + (s * wide * 1.1, -0.09 - end, -0.06)]])
            t.guide(path, size=0.8, spread=0.022, start=0.14, **framing)
    hairline(t, framing)


def hairline(t, framing):
    """Short locks that leave the hairline at the parting and are swept back, so that no cover shows above the forehead."""
    for s in (1, -1):
        for low, out in ((40, 0.007), (47, 0.012)):
            # The roots lie under the skin, so that their darker ends do not show on the forehead.
            path = t.on_head([(s * 2, low + 4, -0.005), (s * 12, low + 9, out), (s * 32, low + 11, out), (s * 56, low, out), (s * 76, low - 22, out + 0.004), (s * 92, -16, out + 0.008)])
            last = path[-1]
            path = np.concatenate([path, [last + (s * 0.02, -0.13, -0.05), last + (s * 0.05, -0.32, -0.08)]])
            t.guide(path, size=0.62, spread=0.016, start=0.22, **framing)
        # Right at the parting they rise straight up from the forehead before they fall to their side.
        for a, low, out in ((0.4, 43, 0.004), (3.0, 42, 0.005), (5.5, 41.5, 0.006)):
            path = t.on_head([(s * a, low, -0.004), (s * (a + 1.5), low + 7, out), (s * (a + 8), low + 20, out + 0.004), (s * (a + 30), low + 24, out + 0.005), (s * 66, low - 4, out + 0.007), (s * 88, -10, out + 0.010)])
            last = path[-1]
            path = np.concatenate([path, [last + (s * 0.02, -0.12, -0.05), last + (s * 0.04, -0.28, -0.08)]])
            t.guide(path, size=0.45, spread=0.014, start=0.3, **framing)


def crown(t, count=30, wave=1.0, width=1.0, fall=1.0):
    """Fine locks in light and darker shades from the parting over the top of the head, which draw the hair there strand by strand. Fall is how far they hang on below the head."""
    h, r = t.h, t.h.random

    def way(azimuth, elevation):
        a, e = math.radians(azimuth), math.radians(elevation)
        return np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])

    def over(d, lift):
        spot = h.spot(math.degrees(math.atan2(d[0], d[2])), math.degrees(math.asin(np.clip(d[1], -1, 1))))
        return spot + unit(spot - h.center) * lift

    for s in (1, -1):
        for k in np.linspace(0, 1, count):
            # The roots follow the parting from the forehead over the top to the back of the head.
            back = lerp(47, 134, k) + r.uniform(-3.5, 3.5)
            first = unit((way(0, back) if back <= 90 else way(180, 180 - back)) + (s * 0.035, 0, 0))
            last = way(s * (lerp(72, 154, k) + r.uniform(-11, 11)), lerp(16, -6, k) + r.uniform(-10, 10))
            lift = r.uniform(0.014, 0.023)
            # On the way down the lock bows upward, which keeps it clear of the face.
            path = [over(unit(lerp(first, last, u) + (0, 0.24 * math.sin(math.pi * u), 0)), lift * share if share else -0.005) for u, share in ((0, 0), (0.07, 0.6), (0.2, 1.0), (0.42, 1.05), (0.7, 1.0), (1, 1.1))]
            end, out, drop = path[-1], s * r.uniform(0.02, 0.1), r.uniform(0.18, 0.46) * fall
            path = np.array(path + [end + (out * 0.3, -0.08, -0.025), end + (out * 0.8, -drop * 0.6, -0.06), end + (out, -drop, -0.07)])
            path = tresses.clear(h, path, 0.014, t.obstacles, skip=3)
            h.lock(path, r.uniform(0.007, 0.013) * width, flat=0.4, segments=30, sides=4, taper=(0.12, 0.2), wave=r.uniform(0.004, 0.009) * wave, waves=r.uniform(2.4, 3.8), shade=r.choice((0.84, 0.95, 1.06, 1.17)), crowd=1.5)


def small_cloth(name, base, edge, line, metal=True, patterned=None):
    """The picture of a thong: cloth or leather with a band and a fine line along both edges. Patterned draws more on it, below the bands."""
    d = Decal(name, base, 512, 512)
    if patterned:
        patterned(d)
    for s in (0, 1):
        x = lambda q: q if s == 0 else 1 - q
        d.polygon([(x(0), 0), (x(0.17), 0), (x(0.17), 1), (x(0), 1)], edge)
        d.line([(x(0.19), 0), (x(0.19), 1)], line, 0.035, metal=metal)
    return d.save()


def thong(p, waist, picture, trim, **looks):
    """A small triangle in front and a strip between the legs and behind, which end under the belt, in the cloth of her outfit. It covers the groin however the skirt swings."""
    v = p.v
    high = waist(p.angle)
    low = p.y("crotch")
    h = np.clip((v[:, 1] - low) / (high - low), 0, 1)
    ahead = v[:, 2] > p.joint["Hips"][2]
    front = 0.029 + 0.058 * smoothstep(0.15, 1.0, h) ** 1.3
    back = 0.02 - 0.008 * smoothstep(0.0, 0.2, h) + 0.04 * smoothstep(0.72, 1.0, h)
    half = np.where(ahead, front, back)
    field = np.maximum(np.abs(v[:, 0]) - half, v[:, 1] - high)
    legs = sum(p.vw[:, p.sk.names.index(f"{s}{b}")] for s in ("Left", "Right") for b in ("LowerLeg", "Foot"))
    arms = sum(p.vw[:, p.sk.names.index(f"{s}{b}")] for s in ("Left", "Right") for b in ("LowerArm", "Hand", "UpperArm"))
    field = np.where((legs < 0.01) & (arms < 0.01) & (v[:, 1] > low - 0.01), field, 1.0)
    # The picture is as wide as the cloth at every height, so that its bands follow the edges.
    fit = np.stack([np.clip(0.5 + 0.5 * v[:, 0] / half, 0, 1), h], 1)
    s = p.shell(field, offset=0.0045, smooth=4, least=0.003, even=1, fit=fit, decal=picture, **looks)
    tuck(p, field)
    p.trim(s, **{**dict(width=0.0055, thick=0.0045), **trim})
    return s


def briefs(p, color, top="hip+0.08", side=0.05, front=0.052, back=0.085, material="cloth", trim=None, **looks):
    """What is worn below a skirt: cut high at the legs, always there however the cloth above it swings."""
    v = p.v
    high = p.y(top)
    low = p.y("crotch")
    h = np.clip((v[:, 1] - low) / (high - low), 0, 1)
    ahead = v[:, 2] > p.joint["Hips"][2]
    # Narrow between the legs, full width at the belt.
    half = np.where(ahead, front + (0.2 - front) * smoothstep(0.35, 1.0, h) ** 1.4, back + (0.2 - back) * smoothstep(0.45, 1.0, h))
    half = np.where(v[:, 1] < low + 0.03, np.minimum(half, 0.036 + 0.6 * np.maximum(v[:, 1] - low, 0)), half)
    field = np.maximum(np.abs(v[:, 0]) - half, v[:, 1] - high)
    legs = sum(p.vw[:, p.sk.names.index(f"{s}{b}")] for s in ("Left", "Right") for b in ("LowerLeg", "Foot"))
    field = np.where((legs < 0.01) & (v[:, 1] > low - 0.01) & (np.abs(v[:, 0]) < 0.26) & (sum(p.vw[:, p.sk.names.index(f"{s}{b}")] for s in ("Left", "Right") for b in ("LowerArm", "Hand", "UpperArm")) < 0.01), field, 1.0)
    s = p.shell(field, offset=0.005, smooth=8, least=0.003, material=material, color=color, **looks)
    tuck(p, field)
    if trim:
        p.trim(s, **trim)
    return s
