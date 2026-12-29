"""Old Wat: broad and stocky, grey from top to bottom, one ear short, with a leather cap, a quilted jerkin that has outlived three captains, and a belt as wide as a hand."""
import math

import numpy as np

import garments as g
import groom
import hair as hairs
import squad
import surface
from cast import soldier
from finery import head_cloth
from fitting import press, soften, thinned
from surface import smoothstep, sweep, unit

grey, leather, dark = "#6f7075", "#5b3a22", "#33200f"


def make(source, aim):
    p = soldier.body(source, aim, "wat",
                     dict(muscle=0.72, weight=0.86, height=0.22, proportions=0.2, age=0.74, details={
                         "torso/torso-vshape": 0.0, "torso/torso-scale-horiz": 1.0, "torso/torso-scale-depth": 0.7, "torso/measure-shoulder-dist": 0.5, "stomach/stomach-pregnant": 0.25, "hip/hip-scale-horiz": 0.4, "arms/lowerarm-muscle": 0.6, "arms/upperarm-muscle": 0.5, "neck/neck-scale-horiz": 0.7, "neck/neck-scale-vert": -0.5,
                         "legs/measure-upperleg-height": -0.4, "legs/measure-lowerleg-height": -0.3, "head/head-square": 0.7, "head/head-round": 0.3, "chin/chin-width": 0.8, "chin/chin-jaw-drop": 0.2, "cheek/cheek-bones": 0.5, "cheek/cheek-volume": 0.2, "nose/nose-width2": 0.45, "nose/nose-point-width": 0.55, "nose/nose-volume": 0.35, "nose/nose-hump": 0.25, "nose/nose-flaring": 0.2,
                         "eyes/eye-scale": 0.4, "eyes/eye-bag": 0.45, "eyes/eye-eyefold-angle": 0.5, "eyebrows/eyebrows-trans": -0.35, "eyebrows/eyebrows-angle": -0.15, "ears/ear-scale": 0.5, "ears/r-ear-scale": -2.6, "ears/r-ear-wing": -1.0, "mouth/mouth-angles": -0.2}),
                     dict(skin="#b87f5e", stubble=1.0, stubble_color="#77736c", blush=0.28, nose=0.4, lips="#9a6351", muscle=0.4, brow=dict(color="#6b5b4a", width=0.15, line=[(-0.74, 0.54), (-0.2, 0.72), (0.35, 0.86), (1.02, 0.50)]), layers=[squad.wrinkled(0.6, 0.45), scars]),
                     eyes="#6d7a84", head=1.15, hands=1.18, feet=1.12, tall=1.71, seed=8, sole=0.02)
    # His belly reaches further ahead than his chest does.
    p.marks["bust"], p.marks["under"] = p.y("pit-0.09"), p.y("pit-0.13")
    p.eye_bones()
    p.weapon_bones(squad.aslant)
    legs = soldier.trousers(p, "#54483c", bag=0.030, end=0.46, wrinkle=0.017)
    worn = soldier.shirt(p, "#a79c84", chest=0.35, bag=0.022, sleeve=0.42, slit=False, neck=[(0, "neck-0.045"), (35, "neck-0.022"), (80, "neck+0.004"), (140, "neck+0.016"), (180, "neck+0.014")])
    thinned(p, legs, 0.35)
    thinned(p, worn, 0.4)
    before = len(p.pieces)
    for side, _ in g.sides:
        guard(p, side)
    press(p, worn, p.pieces[before:], 0.006)
    before = len(p.pieces)
    jerkin(p)
    press(p, worn, p.pieces[before:], 0.006)
    press(p, legs, p.pieces[before:], 0.008)
    belt(p)
    before = len(p.pieces)
    squad.boots(p, "#4a3222", top=0.56, wrinkle=0.012, bulk=0.007)
    press(p, legs, p.pieces[before:], 0.004)
    p.loose_below = p.y("chin")
    hair(p)
    groom.brows(p, ("#4a443b", "#857d70", "#b3aa9a"))
    groom.beard(p, tones, cheeks=0.22, thick=0.0095, chin=0.015, long=0.042, ahead=0.30, lock=0.0115, depth=0.0036, tips=46, tip_length=0.045, seed=4, low=0.1, mustache=1.5, reach=0.08)
    cap(p)
    g.hold(p, g.sword())
    return p


def scars(painter):
    """What is left of the right ear, and an old cut that goes from there across the cheek."""
    x, y, eye = painter.x, painter.y, painter.eye
    start, end = np.array([-0.72, eye[1] - 0.30]), np.array([-0.30, eye[1] - 0.72])
    d = end - start
    q = np.stack([x, y], 1) - start
    t = np.clip(q @ d / (d @ d), 0, 1)
    far = np.linalg.norm(q - t[:, None] * d + 0.02 * np.stack([np.sin(t * 17), np.cos(t * 13)], 1) * 0, axis=1)
    wide = 0.020 * np.sin(np.pi * np.clip(t, 0.05, 0.95))
    painter.tint(np.exp(-(far / 0.045) ** 2) * painter.front * 0.45, "#8a4c38")
    painter.tint(smoothstep(wide + 0.008, wide, far) * painter.front * 0.75, "#e0b299")
    stump = np.where(x < 0, painter.mask("ears"), 0)
    painter.tint(stump * 0.6, "#a5604a")


def guard(p, side):
    """Leather around the forearms, laced long ago and never opened since."""
    g.bracer(p, side, 0.28, 0.92, offset=0.014, flare=0.008, material="leather", color=leather, wear=0.9)
    for t in (0.42, 0.62, 0.82):
        g.cuff_ring(p, side, "LowerArm", t, width=0.012, thick=0.006, lift=0.018, material="leather", color=dark)


def jerkin(p):
    """A sleeveless jerkin, quilted in upright rolls and as grey as he is."""
    v = p.v
    low = p.y("hip-0.035")
    field = p.torso([(0, "neck-0.075"), (12, "neck-0.070"), (35, "neck-0.045"), (80, "neck-0.004"), (140, "neck+0.006"), (180, "neck+0.004"), (180, low), (0, low)])
    field = np.where(p.torso_share > 0.02, field, 1.0)
    arm = np.array([p.joint["LeftUpperArm"][0] + 0.012, p.joint["LeftUpperArm"][1] - 0.008])
    field = np.maximum(field, 0.082 - np.hypot((np.abs(v[:, 0]) - arm[0] - 0.02) / 0.9, (v[:, 1] - arm[1]) / 1.25))
    waist = p.y("hip+0.088")
    ring = lambda q: np.arctan2(q[:, 0], q[:, 2] - p.spine(waist)[2])

    def padded(q, n):
        y = q[:, 1]
        return np.interp(y, [low, waist - 0.05, waist, waist + 0.06, p.y("under"), p.y("bust"), p.y("neck")], [0.042, 0.032, 0.020, 0.030, 0.040, 0.030, 0.014])

    def quilt(q, n, skin):
        y = q[:, 1]
        roll = np.abs(np.sin(ring(q) * 13)) ** 0.55 - 0.7
        tied = np.exp(-((y - waist) / 0.030) ** 2)
        return q + n * (0.010 * roll * (1 - 0.6 * tied) * np.interp(y, [p.y("pit"), p.y("neck-0.04")], [1, 0.3]))[:, None]

    s = p.shell(field, offset=padded, smooth=34, least=0.012, shape=quilt, material="cloth", color=grey, wear=0.8, dirt=1.0)
    soften(p, s, (0.112, p.y("pit-0.075"), p.joint["UpperChest"][2] + 0.14), 0.055, 30)
    for down in (0.0, 0.045):
        soften(p, s, p.apex + (0, -down, 0.03), 0.075, 60)
    p.trim(s, width=0.016, thick=0.010, material="leather", color=leather, wear=0.8)
    body = surface.Body(s.v, s.f, s.w)
    # It opens in front with four toggles, one of them lost.
    seam = []
    for y in np.linspace(p.y("neck-0.08"), low + 0.01, 24):
        c = p.spine(y)
        seam.append(np.array([0.0, y, c[2] + (body.outer(c, (0, 0, 1), 0.6) or 0.2)]))
    seam = np.array(seam)
    p.add(sweep(seam, surface.circle(5, 0.6) * (0.010, 0.006), (0, 0, 1), weights=body.nearest(seam)[2], material="leather", color=dark, wear=0.5))
    for k, t in enumerate((0.08, 0.25, 0.42, 0.93)):
        if k == 1:
            continue
        q = seam[int(t * 23)]
        w = body.nearest(q[None])[2][0]
        p.place(surface.lathe([(0.0, -0.022), (0.0062, -0.018), (0.0045, 0), (0.0062, 0.018), (0.0, 0.022)], 7, material="wood", color="#8a6238", wear=0.8).moved(np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]])), q + (0, 0, 0.010), out=(0, 0, 1), snap=False, w=w)
    thinned(p, s, 0.45)
    return body


def belt(p):
    """A belt as wide as a hand with an iron buckle, and what an old soldier carries on it."""
    b = squad.girdle(p, "hip+0.088", width=0.082, thick=0.011, lift=0.030, color=leather, metal="#7d7f84", size=(0.086, 0.094, 0.0085))
    g.studs(p, b.path + b.out * 0.012 + (0, 0.026, 0), b.out, b.path_w, radius=0.0062, every=0.05, start=0.5, closed=True, sides=6, material="iron", color="#85868a", wear=0.8)
    g.studs(p, b.path + b.out * 0.012 - (0, 0.026, 0), b.out, b.path_w, radius=0.0062, every=0.05, start=0.5, closed=True, sides=6, material="iron", color="#85868a", wear=0.8)
    at = lambda angle: int(np.argmax(b.out @ np.array([math.sin(math.radians(angle)), 0, math.cos(math.radians(angle))])))
    k = at(62)
    pouch = surface.box((0.085, 0.095, 0.040), 0.35, material="leather", color="#6b4526", wear=0.9)
    p.place(pouch, b.path[k] + b.out[k] * 0.034 + (0, -0.028, 0), out=b.out[k], snap=False, w=b.path_w[k])
    p.place(surface.box((0.090, 0.045, 0.046), 0.3, material="leather", color="#54351d", wear=0.9), b.path[k] + b.out[k] * 0.036 + (0, 0.004, 0), out=b.out[k], snap=False, w=b.path_w[k])
    p.place(g.stud(0.006, material="gold", color="#a8843e"), b.path[k] + b.out[k] * 0.060 + (0, -0.012, 0), out=b.out[k], snap=False, w=b.path_w[k])


tones = ("#3b3833", "#7d776d", "#b9b2a4")


def hair(p):
    """Grey hair that hangs out under the cap to the collar."""
    line = ((0, 2.60), (22, 2.55), (30, 2.0), (37, 1.35), (42, 0.95), (45, 0.35), (48, -0.75), (56, -0.80), (59, 0.35), (68, 0.80), (86, 0.80), (97, 0.0), (106, -1.2), (119, -2.4), (150, -3.0), (180, -3.15))
    comb = lambda q: np.stack([0.15 * q.side, -1.0 + 0 * q.x, -0.45 * smoothstep(130, 60, q.angle)], 1)
    below = lambda q: smoothstep(1.7, 0.9, q.high)
    mass = groom.crop(p, tones, line, comb, lambda q: 0.002 + 0.0085 * below(q) * smoothstep(40, 62, q.angle), lock=0.012, depth=0.0036, reach=0.08, seed=6)
    way = lambda q, m: unit(np.stack([np.sign(q[:, 0]) * 0.12, -1.0 + 0 * q[:, 0], -0.25 + 0 * q[:, 0]], 1))
    eye = p.h.joint("joint-l-eye")
    groom.layers(p, mass, way, tones, ((-0.4, 1.2, 40, 0.085, 0.0135, 0.0015, dict(where=lambda v: v[:, 2] < eye[2] - 0.115)), (-2.8, -0.4, 34, 0.070, 0.0125, 0.0012, dict(away=0.10))), seed=6)


def cap(p):
    """A leather cap sewn from four pieces, pulled down to the brows and a little to the left."""
    h = hairs.Hair(p, "#808080", seed=1)
    edge = lambda a: np.interp(abs(a), [0, 40, 75, 100, 130, 180], [30, 29, 27, 25, 12, 4]) + 4 * math.sin(math.radians(a))
    ridge = lambda q: np.exp(-(np.abs(q[:, 0] - h.center[0]) / 0.007) ** 2) + np.exp(-(np.abs(q[:, 2] - h.center[2]) / 0.007) ** 2)
    head_cloth(p, h, edge, lambda q, v: 0.011 + 0.009 * np.sin(np.pi * v) + 0.0035 * ridge(q), rows=16, columns=72, thick=0.005, material="leather", color=leather, wear=0.9, dirt=0.9)
    a = np.linspace(-180, 180, 64, endpoint=False)
    rim, out = [], []
    for x in a:
        e, y = math.radians(edge(x) + 1.5), math.radians(x)
        d = np.array([math.sin(y) * math.cos(e), math.sin(e), math.cos(y) * math.cos(e)])
        rim.append(h.center + d * ((h.head.outer(h.center, d, 0.4) or 0.1) + 0.012))
        out.append(d)
    rim, out = np.array(rim), np.array(out)
    for _ in range(3):
        rim = (np.roll(rim, 1, 0) + np.roll(rim, -1, 0) + 2 * rim) / 4
    w = np.tile(p.only("Head"), (len(rim), 1))
    p.add(sweep(rim, surface.strap_profile(0.024, 0.010, 0.3), unit(out * (1, 0.2, 1)), closed=True, weights=w, material="leather", color=dark, wear=0.9))


beats = {"Swing": 0.41, "BlockHit": 0.05, "Overrun": (0.26, 0.96, 1.76), "Fall": (0.1, 0.44, 0.98, 1.3), "Kindle": (1.04, 1.60, 1.90)}


def acts(p, libraries):
    """Feet apart, square on both of them, nothing to prove. When it starts he is lower, closer and quicker than anybody expects."""
    import brawls
    import stands
    from act import breathe, change
    from brawls import told
    from fights import Fighter, nudge, shake
    from gestures import bump
    from limbs import Limbs
    from moves import wave
    from squad import carried_low, free

    f = Fighter(p, libraries, 0.775, squad.held_up)
    thumb_in_belt = free((0.172, 0.590, 0.135), (-0.62, -0.60, 0.50), (-0.6, 0.1, -0.8), (1.0, 0.0, -0.45), 0.55, hips=1.0)
    stand = change(f.rest, slant=squad.aslant, hips=(0.0, -0.007, 0.0), turn=(6, 1, 0), spine=(-3, 7, 0), look=(-2, 4, -3), shoulders=(-2, -2), shaft=carried_low(f, (-0.05, -0.78, 0.62), out=0.20, pole=(-0.8, 0, -0.8)), left=thumb_in_belt,
                   left_foot=dict(at=(0.100, 0.022), yaw=24, pole=(0.2, 0, 1)), right_foot=dict(at=(-0.094, 0.0), yaw=-22, pole=(-0.2, 0, 1)))
    stand = f.touching(f.settled(stand), "trunk")
    # The hand goes with the head while it is in the beard.
    in_beard = f.touching(change(stand, left=free((0.062, 0.782, 0.170), (-0.72, 0.62, -0.10), (-0.25, 0.10, -0.95), (0.8, -0.8, 0.1), 0.35, head=1.0), look=(3, 5, 5)), "head", deep=0.008, grips=(0.2, 0.8))["left"]

    def waits(t, q):
        q = breathe(q, t, 3.0, 2.0)
        rock = bump(t, 0.3, 1.9, 0.35)
        scratch = bump(t, 2.95, 3.85, 0.15)
        look = bump(t, 4.6, 5.7, 0.3)
        return nudge(q, hips=(0.004 * wave(t, 6.0) + 0.010 * rock * wave(t, 1.6), 0, 0.004 * rock * wave(t, 0.8)), turn=(0, 0.6 * rock * wave(t, 0.8), 1.2 * rock * wave(t, 1.6)), look=(24 * look, 2 * scratch, 4 * scratch - 3 * look), left=(0.002 * scratch * wave(t, 0.4), 0.006 * scratch * wave(t, 0.4, 0.25), 0))
    f.add("Idle", 6.0, squad.round_of([(0, stand, "flow"), (2.15, stand, "hold"), (2.80, change(stand, left=in_beard, look=(4, 3, 5)), "hold"), (4.05, change(stand, left=in_beard, look=(-2, 5, 4)), "hold"), (4.6, stand, "hold"), (6.0, stand, "flow")]), tune=waits)

    fist_up = free((0.195, 0.725, 0.215), (-0.35, 0.60, 0.70), (-0.75, 0.05, -0.65), (0.8, -0.8, -0.1), 1.0)
    ready = change(f.rest, hips=(0.0, -0.088, -0.004), turn=(28, 12, 0), spine=(-12, 14, 0), look=(0, 4, 4), shoulders=(8, 6), shaft=dict(at=(-0.128, 0.610, 0.235), along=(0.10, 0.62, 0.78), edge=(0, -0.78, 0.62), on="chest", right_pole=(-0.9, -0.6, -0.3)), left=fist_up,
                   left_foot=dict(at=(0.118, -0.115), yaw=56, pole=(0.5, 0, 1)), right_foot=dict(at=(-0.095, 0.120), yaw=-8, pole=(-0.25, 0, 1)))
    ready = f.settled(ready)
    f.add("Ready", 2.0, ready, tune=lambda t, q: nudge(breathe(q, t, 2.0, 1.4), hips=(0.010 * wave(t, 2.0), 0.005 * wave(t, 2.0, 0.1, 2), 0), turn=(0, 0, 1.2 * wave(t, 2.0)), spine=(2 * wave(t, 2.0, -0.05), 0, 0), shaft=(0.004 * wave(t, 2.0, 0.2), 0.006 * wave(t, 2.0, 0.3), 0), left=(0, 0.006 * wave(t, 2.0, 0.6), 0.004 * wave(t, 2.0, 0.4))))
    palm = lambda x, y, z=0.215: free((x, y, z), (0.05, 0.05, 1.0), (-0.65, 0.75, 0.0), (0.9, -0.6, -0.3), 0.25)
    finger = lambda y, z: free((0.110, y, z), (-0.20, 0.10, 0.98), (-0.80, -0.55, 0.0), (0.9, -0.6, -0.2), 0.45)
    squad.talking(f, "Talk", 3.6, stand, [(0.45, dict(left=palm(0.205, 0.625), look=(4, 4, -4), spine=(2, 3, 0)), "flow"), (0.75, dict(left=palm(0.215, 0.595), look=(4, 14, -4), spine=(2, 6, 0)), "hold"), (1.25, dict(left=palm(0.200, 0.630), look=(-12, 6, 2)), "flow"), (1.45, dict(left=palm(0.205, 0.620), look=(10, 6, 2)), "flow"), (1.65, dict(left=palm(0.200, 0.620), look=(-6, 6, 0)), "flow"),
                                          (2.10, dict(left=finger(0.690, 0.215), look=(0, 0, -6), spine=(-4, 2, 0)), "flow"), (2.30, dict(left=finger(0.665, 0.270), look=(0, 10, -4), spine=(-5, 7, 0)), "hold"), (2.55, dict(left=finger(0.690, 0.235), look=(0, 3, -4), spine=(-4, 3, 0)), "flow"), (2.75, dict(left=finger(0.665, 0.265), look=(0, 10, -4), spine=(-5, 6, 0)), "hold")],
                  tune=lambda t, q: breathe(q, t, 1.8, 1.4))
    soldier.gaits(f, walk=1.2, run=0.76667, stoop=0, sway=8, twist=8, chest=4, line=0.25, bounce=0.005, knees=0.05, more=lambda t, q: nudge(q, turn=(0, 0, 2.5 * wave(t, 1.2 if q["shaft"]["at"][1] < 0.52 else 0.76667, 0.5)), spine=(0, 0, 0)))
    soldier.swing(f, ready, wide=0.95, stumble=0.35, crouch=0.03)
    soldier.struck(f, ready, 0.75)
    block = change(ready, clasp=1.0, hips=(0.0, -0.105, 0.0), turn=(18, 12, 0), spine=(-6, 16, 0), look=(4, 4, 6), shoulders=(8, 8), shaft=dict(at=(-0.098, 0.725, 0.250), along=(0.66, 0.74, 0.10), edge=(-0.05, 0.0, 1), left=-0.072, right_pole=(-0.9, -0.7, 0.0), left_pole=(0.7, -0.9, -0.2)))
    soldier.guard(f, block, length=1.8, push=0.45)

    # From the left, from the right, from above, and round again.
    a, b = ready["left_foot"], ready["right_foot"]
    (lx, lz), (rx, rz) = a["at"], b["at"]
    low = change(ready, hips=(0.0, -0.105, 0.0), turn=(20, 10, 0), spine=(-6, 13, 0), look=(0, 4, 0), shaft=dict(at=(-0.120, 0.660, 0.235), along=(0.25, 0.80, 0.55), edge=(0, -0.55, 0.8)))
    from_left = change(low, hips=(0.022, -0.118, 0.004), turn=(44, 8, 4), spine=(14, 12, 5), look=(62, 2, 0), shaft=dict(at=(0.045, 0.665, 0.250), along=(0.10, 0.98, 0.10), edge=(1, -0.1, 0.1), right_pole=(-0.7, -0.8, 0.2)), left=dict(at=(0.230, 0.665, 0.140)))
    from_right = change(low, hips=(-0.026, -0.112, 0.0), turn=(-8, 8, -5), spine=(-30, 12, -6), look=(-64, 2, 0), shaft=dict(at=(-0.225, 0.665, 0.185), along=(-0.10, 0.96, 0.20), edge=(-1, -0.1, 0.1), right_pole=(-0.8, -0.8, -0.2)), left=dict(at=(0.150, 0.720, 0.225)))
    from_above = change(low, hips=(0.0, -0.150, -0.012), turn=(20, 8, 0), spine=(-6, 4, 0), look=(0, -16, 0), shoulders=(10, 18), shaft=dict(at=(-0.165, 0.930, 0.165), along=(0.93, 0.25, 0.20), edge=(-0.2, 0.9, 0.3), right_pole=(-0.9, -0.5, 0.1)), left=dict(at=(0.150, 0.800, 0.190)))
    give = lambda pose, push: nudge(pose, hips=(push[0], -0.020, push[1]), spine=(0, 5, 0), shaft=(push[0] * 1.6, -0.012, push[1] * 1.6))
    rounds = [(0, low, "flow"), (0.26, from_left, "snap"), (0.36, give(from_left, (-0.020, -0.004)), "flow"), (0.62, change(low, turn=(16, 10, 0)), "flow"), (0.96, from_right, "snap"), (1.06, give(from_right, (0.020, -0.004)), "flow"), (1.36, low, "flow"), (1.76, from_above, "snap"), (1.86, give(from_above, (0.0, -0.022)), "flow"), (2.05, give(from_above, (0.0, -0.006)), "flow"), (2.4, low, "flow")]
    looped = f.loose([(t, told(f, q), how) for t, q, how in rounds])
    hits = lambda t: shake(t, 0.26, 1) + shake(t, 0.96, 1) + shake(t, 1.76, 1)
    f.add("Overrun", 2.4, squad.round_of([(t, {**q, "limbs": {k: v for k, v in q["limbs"].items() if not any(x in k for x in ("Leg", "Foot", "Toes"))}}, how) for t, q, how in looped]), tune=lambda t, q: nudge(q, spine=(2.5 * hits(t), 2.0 * hits(t), 0)),
          steps=[("left_foot", 0.06, 0.24, (lx, lz), (lx + 0.045, lz + 0.030), a["yaw"], a["yaw"] + 14, 0.035), ("right_foot", 0.72, 0.92, (rx, rz), (rx - 0.045, rz - 0.030), b["yaw"], b["yaw"] - 22, 0.035), ("left_foot", 1.22, 1.42, (lx + 0.045, lz + 0.030), (lx, lz), a["yaw"] + 14, a["yaw"], 0.035), ("right_foot", 2.06, 2.28, (rx - 0.045, rz - 0.030), (rx, rz), b["yaw"] - 22, b["yaw"], 0.035)])

    # The first blow he blocks, the second one drives him to his knee, the third one lays him down. The sword stays on his chest.
    start = told(f, block)
    beaten = told(f, change(from_above, hips=(0.0, -0.165, -0.030), spine=(-4, 10, 0), left_foot=dict(pitch=20)))
    knee = told(f, change(from_above, hips=(0.0, -0.255, -0.050), turn=(14, 14, -4), spine=(-4, 14, -6), look=(0, 4, 8), shaft=dict(at=(-0.175, 0.800, 0.205), along=(0.90, 0.05, 0.40)), left_foot=dict(at=(lx, -0.255), yaw=12, pitch=72, pole=(0.3, -0.5, 1)), right_foot=dict(at=(rx, rz), yaw=-8, pitch=0)))
    lying = dict(shaft=dict(at=(-0.075, 0.205, -0.545), along=(0.10, 0.02, 1.0), edge=(1, 0, -0.1), on="world", right_pole=(-0.95, 0.05, 0.2)), left=dict(at=(0.375, 0.030, -0.560), fingers=(0.75, 0.0, 0.65), thumb=(0.65, 0.05, -0.75), pole=(0.3, 0.1, -0.95), grip=0.35, on="world"))
    down = brawls.flat_back(f, ready, -0.24, hands=lying, look=(-26, -84, 0))
    thrown = change(brawls.mix(f, knee, down, 0.35), hips=(0.0, -0.315, -0.130), turn=(6, -24, 0), spine=(0, -10, 0), look=(4, -14, 0), left_foot=dict(at=(0.120, 0.020), lift=0.05, yaw=24, pitch=-10, pole=(0.35, 0.3, 1)), right_foot=dict(at=(-0.110, 0.150), lift=0.02, yaw=-18, pitch=-20, pole=(-0.35, 0.3, 1)))
    seat = change(brawls.mix(f, thrown, down, 0.55), hips=(0.0, down["hips"][1] + 0.012, -0.22), turn=(2, -56, 0), spine=(0, 12, 0), look=(0, -36, 0), left_foot=dict(at=(0.120, 0.140), lift=0.10, yaw=22, pitch=-26, pole=(0.4, 0.3, 1)), right_foot=dict(at=(-0.105, 0.190), lift=0.07, yaw=-22, pitch=-30, pole=(-0.45, 0.4, 1)))
    f.flail("Fall", [(0, start), (0.10, told(f, give(block, (0.0, -0.035))), "snap"), (0.26, told(f, block), "flow"), (0.44, beaten, "snap"), (0.62, knee, "flow"), (0.86, nudge(knee, hips=(0, 0.004, 0.006), spine=(0, -4, 0), look=(0, -6, 0)), "hold"), (0.98, thrown, "snap"), (1.22, seat, "flow"), (1.42, change(down, hips=(0, down["hips"][1] + 0.012, down["hips"][2]), look=(-4, -96, 0), right_foot=dict(lift=0.05)), "flow"), (1.75, change(down, look=(-12, -86, 0)), "flow"), (2.3, down)], hips=0, spine=0, look=0,
            floor=lambda t: ("trunk", "arms", "legs") if t > 0.95 else ("knees",), free=0.64, tune=lambda t, q: nudge(q, spine=(0, shake(t, 0.10, 3) + shake(t, 0.44, 3) + shake(t, 0.98, 3), 0)))
    stands.kindles(f, Limbs(f), stand, ready)
    p.clips = f.clips
