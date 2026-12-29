"""Ser Aldous Fenn, knight of Highcrown: tall, broad and calm, about forty, with a short beard, a steel breastplate over plain linen, a faded blue cloak and the only good boots."""
import math

import numpy as np

import garments as g
import groom
import squad
import surface
from cast import soldier
from finery import chain
from fitting import press, rigid, soften, thinned
from surface import lerp, smoothstep, sweep, unit

steel, dull, blue, faded, gold, dark = "#9ea3ac", "#6d727b", "#3a5784", "#5f7ba6", "#b08c46", "#2f221a"


def make(source, aim):
    p = soldier.body(source, aim, "fenn",
                     dict(muscle=0.80, weight=0.60, height=0.66, proportions=0.85, age=0.40, details={
                         "torso/torso-vshape": 0.4, "torso/torso-scale-horiz": 0.6, "torso/torso-scale-depth": 0.35, "torso/measure-shoulder-dist": 0.4, "arms/upperarm-muscle": 0.4, "neck/neck-scale-horiz": 0.4,
                         "chin/chin-jaw-drop": 0.35, "chin/chin-width": 0.7, "chin/chin-prominent": 0.3, "head/head-square": 0.5, "head/head-rectangular": 0.4, "nose/nose-hump": 0.12, "nose/nose-scale-vert": -0.05, "nose/nose-point": 0.25, "nose/nose-width2": 0.1, "nose/nose-scale-depth": -0.15, "cheek/cheek-bones": 0.5, "cheek/cheek-volume": -0.15, "chin/chin-bones": 0.3,
                         "eyes/eye-scale": 0.55, "eyes/eye-height2": 0.25, "eyes/eye-eyefold-angle": 0.2, "eyes/eye-bag": 0.1, "eyebrows/eyebrows-trans": -0.1, "forehead/forehead-scale-vert": 0.05}),
                     dict(skin="#c78c66", stubble=0.8, stubble_color="#4a3426", blush=0.18, brow=soldier.male_brow("#402a1a", 0.165, 0.02, 0.2), layers=[squad.wrinkled(0.30, 0.18)]),
                     eyes="#456382", head=1.08, hands=1.12, feet=1.04, tall=1.94, seed=3, sole=0.026)
    p.eye_bones()
    p.weapon_bones(squad.aslant)
    legs = soldier.trousers(p, "#5b4a3a", bag=0.018, top="hip+0.09", end=0.42, wrinkle=0.012)
    worn = soldier.shirt(p, "#b3a68a", bag=0.019, chest=0.30, sleeve=0.40, slit=False, neck=[(0, "neck-0.045"), (35, "neck-0.022"), (80, "neck+0.006"), (140, "neck+0.018"), (180, "neck+0.016")])
    squad.neckline(p, worn, "#a39675")
    thinned(p, legs, 0.35)
    thinned(p, worn, 0.4)
    before = len(p.pieces)
    boots(p)
    press(p, legs, p.pieces[before:], 0.007)
    before = len(p.pieces)
    breastplate(p)
    armor = p.pieces[before:]
    before = len(p.pieces)
    guards(p)
    press(p, worn, p.pieces[before:], 0.007)
    press(p, worn, armor, 0.006)
    press(p, legs, armor, 0.006)
    cloak(p, armor)
    hair(p)
    groom.beard(p, tones, cheeks=0.10, thick=0.0055, chin=0.0095, long=0.008, lock=0.0085, depth=0.0024, tips=30, tip_length=0.022, seed=5)
    g.hold(p, g.sword())
    return p


tones = ("#1d120b", "#4a321f", "#8a6a48")


def hair(p):
    """Thick brown hair swept back from the brow, cut short at the sides and the neck."""
    line = ((0, 2.42), (12, 2.55), (22, 2.50), (30, 2.05), (36, 1.45), (41, 1.05), (45, 0.45), (48, -0.9), (56, -0.95), (59, 0.25), (68, 0.80), (86, 0.80), (97, 0.0), (106, -1.2), (119, -2.4), (150, -2.8), (180, -2.9))

    def comb(q):
        behind, top = smoothstep(95, 150, q.angle), smoothstep(1.6, 2.9, q.high)
        sweep = np.stack([q.side * (0.18 + 0.30 * smoothstep(0.0, 0.8, q.across)) * top, 0.55 * smoothstep(2.9, 2.3, q.high) * smoothstep(40, 20, q.angle) - 0.32 * (1 - top), -1.0 + 0 * q.x], 1)
        return lerp(sweep, np.stack([0.10 * q.side, -1.0 + 0 * q.x, -0.15 + 0 * q.x], 1), (behind * (1 - 0.5 * top))[:, None])

    def height(q):
        top = smoothstep(1.5, 3.0, q.high)
        front = smoothstep(48, 18, q.angle) * smoothstep(2.2, 2.9, q.high)
        return 0.0060 + 0.012 * top + 0.011 * front + 0.004 * smoothstep(110, 160, q.angle) * smoothstep(-3.0, 0.5, q.high)

    mass = groom.crop(p, tones, line, comb, height, lock=0.013, depth=0.0042, reach=0.085, seed=9)
    groom.layers(p, mass, groom.swept(p), tones, ((2.45, 9, 58, 0.090, 0.0115, 0.0010), (1.1, 2.3, 22, 0.050, 0.0085, 0.0003), (-2.8, 0.9, 24, 0.042, 0.010, 0.0005)), seed=3)


def boots(p):
    """Riding boots that were made for him: dark, polished, turned down below the knee."""
    g.boots(p, top=0.80, offset=0.012, wrinkle=0.004, rows=26, columns=28, color="#38241a", sole=0.026, heel_size=0.036, heel_tip=1.0, bulk=0.004, wear=0.35, rough=0.38, sole_color="#1c120c")
    for side, _ in g.sides:
        g.fold_over(p, side, "LowerLeg", 0.185, 0.075, flare=0.013, offset=0.018, wave=0.002, dip=0.008, rows=7, thick=0.007, material="leather", color="#55341d", wear=0.6)
        g.cuff_ring(p, side, "LowerLeg", 0.86, width=0.022, thick=0.007, lift=0.017, material="leather", color="#2a1a12", wear=0.5)


def breastplate(p):
    """A plain breastplate with a ridge in the middle, dented by years of use, and two lames over the hips."""
    v = p.v
    low, waist = p.y("hip+0.115"), p.y("hip+0.17")
    field = p.torso([(0, "neck-0.075"), (20, "neck-0.068"), (45, "neck-0.045"), (80, "neck-0.012"), (140, "neck-0.004"), (180, "neck-0.010"), (180, low), (0, low)])
    field = np.where(p.torso_share > 0.1, field, 1.0)
    arm = np.array([p.joint["LeftUpperArm"][0] - 0.012, p.joint["LeftUpperArm"][1] - 0.015])
    hole = 0.088 - np.hypot((np.abs(v[:, 0]) - arm[0] - 0.02) / 0.95, (v[:, 1] - arm[1]) / 1.25)
    field = np.maximum(field, hole)
    noise = surface.Noise(8)

    def off(q, n):
        y = q[:, 1]
        return np.interp(y, [low, low + 0.02, waist, p.y("under"), p.y("bust"), p.y("neck-0.1"), p.y("neck")], [0.036, 0.030, 0.026, 0.026, 0.024, 0.020, 0.016])

    def forge(q, n, skin):
        front = smoothstep(0.02, 0.10, q[:, 2] - p.joint["UpperChest"][2])
        y = q[:, 1]
        ridge = 0.016 * np.exp(-(np.abs(q[:, 0]) / 0.045)) * front * smoothstep(low, waist, y) * smoothstep(p.y("neck-0.07"), p.y("neck-0.16"), y)
        belly = 0.012 * np.exp(-((y - p.y("under")) / 0.09) ** 2) * front
        dent = 0.0022 * noise(q * 14)
        flange = 0.016 * smoothstep(waist - 0.015, low, y)
        return q + np.stack([ridge * 0, ridge * 0, ridge + belly], 1) + n * (dent + flange)[:, None]

    plate = p.shell(field, offset=off, smooth=30, least=0.013, shape=forge, material="steel", color=steel, wear=0.8, dirt=0.7)
    for high in (0.0, -0.05):
        soften(p, plate, (0.085, p.y("bust") + high, p.apex[2] + 0.02), 0.095, 60)
    rigid(plate, "UpperChest")
    p.trim(plate, width=0.016, thick=0.011, material="steel", color=dull, wear=0.9)
    body = surface.Body(plate.v, plate.f, plate.w)
    # A strap with a buckle on each side holds front and back together.
    for sign in (1, -1):
        y = p.y("under-0.035")
        line = []
        for a in np.radians(np.linspace(48, 132, 11)):
            d = np.array([math.sin(a) * sign, 0, math.cos(a)])
            far = body.outer(p.spine(y), d, 0.6)
            line.append(p.spine(y) + d * (far + 0.003))
        line = np.array(line)
        p.add(sweep(line, surface.strap_profile(0.026, 0.006, 0.3), unit(line - p.spine(y)), weights=body.nearest(line)[2], material="leather", color="#4b2d1a", wear=0.7))
        for end in (0, -1):
            away = line[end] - p.spine(y)
            p.place(g.stud(0.0085, material="steel", color=dull), line[end] + unit(away) * 0.003, out=away, snap=False, w=p.only("UpperChest"))
        k = 5
        p.place(g.buckle(0.034, 0.036, 0.0045, color="#b9b2a2"), line[k] + unit(line[k] - p.spine(y)) * 0.004, out=line[k] - p.spine(y), lift=0.002, snap=False, w=body.nearest(line[k:k + 1])[2][0])
    # The lames.
    ring, out = g.around(p, p.y("hip+0.115"), 0.022, 72, p.limb_body("", "torso_legs"))
    noise_free = p.only("Hips") * 0.8 + p.only("Spine") * 0.2
    for k, (drop, wide) in enumerate(((0.0, 0.020), (0.040, 0.030))):
        rows = 5
        t = np.linspace(0, 1, rows)
        grid = np.stack([ring + out * (wide + 0.016 * x ** 1.4) + np.array([0, -drop - 0.052 * x, 0]) for x in t])
        w = np.tile(noise_free, (rows * len(ring), 1))
        band = surface.Piece(grid.reshape(-1, 3), surface.grid_faces(rows, len(ring), True), w, None, np.stack([np.tile(np.linspace(0, 1, len(ring)), rows), np.repeat(1 - t, len(ring))], 1), surface="Outfit", material="steel", color=steel, wear=0.8, dirt=0.7)
        if (band.normals() * np.tile(out, (rows, 1))).sum() < 0:
            band.flip()
        p.add(band)
        p.add(sweep(grid[-1], surface.strap_profile(0.012, 0.010, 0.35), out, closed=True, weights=w[: len(ring)], material="steel", color=dull, wear=0.9))
    squad.girdle(p, "hip+0.118", width=0.040, lift=0.044, thick=0.009, color="#3d2415", metal=gold, size=(0.056, 0.050, 0.006))
    thinned(p, plate, 0.3)
    # The tower of Highcrown on the breast, no bigger than a hand.
    y = p.y("bust+0.045")
    at = np.array([0.082, y, 0.0])
    at[2] = p.spine(y)[2] + body.outer((at[0], y, p.spine(y)[2]), (0, 0, 1), 0.6)
    spot, normal, w = body.nearest(at[None])
    p.place(g.disc(0.026, 0.006, material="gold", color=gold, wear=0.8), spot[0], out=normal[0], lift=0.001, snap=False, w=w[0])
    tower = surface.join([surface.box((0.013, 0.022, 0.004), 0.3, material="steel", color=dull)] + [surface.box((0.0045, 0.006, 0.004), 0.2, material="steel", color=dull).moved(offset=(x, 0.013, 0)) for x in (-0.0058, 0, 0.0058)])
    p.place(tower, spot[0], out=normal[0], up=(0, 1, 0), lift=0.008, snap=False, w=w[0])


def guards(p):
    """Rounded shoulder pieces and plain steel on the forearms."""
    for side, sign in g.sides:
        shoulder = p.joint[side + "UpperArm"]
        g.plate(p, side, shoulder + np.array([0.004 * sign, 0.012, 0.002]), (0.108, 0.104, 0.110), angles=(-86, 86), reach=(-16, 112), lames=3, step=0.013, tilt=16, ridge=0.004, trim=dict(width=0.010, thick=0.009, material="steel", color=dull), material="steel", color=steel, wear=0.8, dirt=0.7)
        g.bracer(p, side, 0.26, 0.92, offset=0.013, flare=0.014, trim=dict(width=0.011, thick=0.009, material="steel", color=dull), material="steel", color=steel, wear=0.8, dirt=0.7)


def cloak(p, armor):
    """A cloak that was once the blue of the king's guard: a thick fold over the shoulders held by a chain, and long behind."""
    path, out = squad.neck_ring(p, -0.118, 0.020, (0.160, 0.158, 0.112), side=0.004, lift=0.036, count=60)
    squad.scarf(p, blue, (path, out), thick=0.019, wide=2.0, turns=4, deep=2.0, tilt=-24, around=26, seed=4, material="cloth", color2=faded)
    ring = squad.neck_ring(p, -0.118, 0.018, (0.160, 0.158, 0.112), side=0.004, lift=0.040, count=96)
    # It hangs over the armor and never through it.
    under = p.limb_body("", "torso_legs")
    around = surface.join([surface.Piece(q.v, q.f, p.pad(q.w)) for q in (under, *armor)])
    around = surface.Body(around.v, around.f, around.w)
    r = np.random.default_rng(2)
    worn = np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, 14), r.uniform(0, 0.045, 14))
    g.panel(p, "Cloak", (94, 266), 0, 1.29 * p.grown, flare=1.0, cut=lambda v: np.interp(v, [0, 0.10, 0.22, 0.5, 1], [1.02, 1.16, 1.30, 1.66, 2.15]), columns=45, rows=26, chains=7, joints=6, folds=4.0, fold_depth=0.034, clear=0.036, still=0.24, out=0.13, path=ring, parent="UpperChest", body=around, seed=2,
            hem=lambda u: np.interp(u, np.linspace(0, 1, 40), worn), material="cloth", color=blue, color2=faded, fade=(0.0, 0.5), wear=0.5, dirt=0.8)
    pins = []
    for sign in (1, -1):
        k = int(np.argmin(np.where(path[:, 2] > p.joint["Neck"][2], np.abs(path[:, 0] - sign * 0.072), 9)))
        w = p.body.nearest(path[k:k + 1])[2][0]
        away = unit(out[k] * 0.8 + np.array([0, 0.2, 0.6]))
        p.place(g.disc(0.023, 0.009, material="gold", color=gold, wear=0.8), path[k] + away * 0.026, out=away, lift=0.0, snap=False, w=w)
        pins.append((path[k] + away * 0.034, w))
    (a, wa), (b, wb) = pins
    for deep in (0.018, 0.040):
        line = np.array([lerp(a, b, t) + np.array([0, -deep, 0.012]) * math.sin(math.pi * t) for t in np.linspace(0, 1, 12)])
        chain(p, line, np.array([lerp(wa, wb, t) for t in np.linspace(0, 1, 12)]), link=0.012, wire=0.0019, material="gold", color=gold)


beats = {"Swing": 0.41, "BlockHit": 0.05, "Point": 0.5, "Fall": (0.09, 0.8, 1.12)}


def acts(p, libraries):
    """A man who has long stopped being in a hurry: upright, no wasted movement, and nobody gets past him."""
    import brawls
    from act import breathe, change
    from brawls import told
    from fights import Fighter, nudge, shake
    from gestures import bump
    from moves import wave
    from squad import carried_low, free

    f = Fighter(p, libraries, 0.775, squad.held_up)
    on_belt = free((0.158, 0.606, 0.092), (-0.62, -0.45, 0.62), (-0.55, 0.1, -0.8), (1.0, 0.05, -0.55), 0.45, hips=1.0)
    stand = change(f.rest, slant=squad.aslant, hips=(-0.008, -0.010, 0.0), turn=(5, 0, 2), spine=(-3, 1, -3), look=(1, 3, 0), shoulders=(-5, -5), shaft=carried_low(f, (-0.06, -0.75, 0.66)), left=on_belt,
                   left_foot=dict(at=(0.098, 0.045), yaw=24), right_foot=dict(at=(-0.078, -0.022), yaw=-13))
    stand = f.touching(f.settled(stand), "trunk")

    def calm(t, q):
        q = breathe(q, t, 3.0, 1.4)
        left, right, deep = bump(t, 0.8, 2.7, 0.35), bump(t, 3.2, 4.9, 0.35), bump(t, 4.7, 5.9, 0.45)
        return nudge(q, hips=(0.004 * wave(t, 6.0, 0.6), 0, 0), turn=(1.5 * wave(t, 6.0, 0.9), 0, 0.6 * wave(t, 6.0, 0.6)), spine=(7 * left - 6 * right, -2.5 * deep, 0), look=(30 * left - 26 * right, 2 * left - 3 * deep, 0), shaft=(0, 0.006 * deep, 0.004 * deep))
    f.add("Idle", 6.0, stand, tune=calm)

    ready = change(f.rest, hips=(0.0, -0.050, -0.012), turn=(26, 2, 0), spine=(-10, 3, 0), look=(0, 5, 0), shoulders=(0, 2), shaft=dict(at=(-0.092, 0.632, 0.262), along=(-0.04, 0.56, 0.83), edge=(0, -0.83, 0.56), on="chest", right_pole=(-0.7, -0.9, -0.2)),
                   left=free((0.215, 0.575, 0.050), (0.10, -0.55, 0.80), (-0.9, 0.2, 0.2), (0.7, -0.2, -0.9), 0.55), left_foot=dict(at=(0.092, -0.125), yaw=54), right_foot=dict(at=(-0.062, 0.130), yaw=0))
    ready = f.settled(ready)
    f.add("Ready", 2.8, ready, tune=lambda t, q: nudge(breathe(q, t, 2.8, 1.6), hips=(0, 0.003 * wave(t, 2.8), 0.004 * wave(t, 2.8, 0.2)), shaft=(0.003 * wave(t, 2.8, 0.3), 0.005 * wave(t, 2.8, 0.1), 0)))
    open_hand = lambda out=0.0, up=0.0: free((0.165 + out, 0.655 + up, 0.215), (0.25, 0.10, 0.95), (-0.25, 0.95, 0.0), (0.7, -0.8, -0.3), 0.12)
    # A hand laid on the breastplate: on my word.
    sworn = f.touching(change(stand, left=free((0.070, 0.690, 0.175), (-0.80, 0.42, 0.30), (-0.25, 0.0, -1.0), (0.8, -0.7, -0.2), 0.2), look=(0, 8, 0), spine=(-2, 4, -2)), "trunk")
    squad.talking(f, "Talk", 4.0, stand, [(0.6, dict(left=open_hand(), look=(6, 5, 2), spine=(3, 4, -2)), "flow"), (1.05, dict(left=open_hand(0.035, -0.015), look=(5, 9, 2), spine=(4, 5, -2)), "hold"), (1.7, dict(left=open_hand(0.01, 0.01), look=(-5, 2, -2), spine=(0, 2, -2)), "flow"),
                                          (2.3, dict(left=sworn["left"], look=(0, 9, 0), spine=(-2, 4, -2)), "hold"), (3.0, dict(left=sworn["left"], look=(2, 2, 1), spine=(-1, 2, -2)), "hold")],
                  tune=lambda t, q: breathe(q, t, 2.0, 1.0))
    soldier.gaits(f, walk=1.26667, run=0.8, stoop=2, sway=3, twist=6, chest=2, line=0.9)
    soldier.swing(f, ready, wide=1.1, stumble=0.25)
    soldier.struck(f, ready, 0.8)
    soldier.guard(f, change(ready, clasp=1.0, hips=(0.0, -0.062, -0.010), turn=(20, 2, 0), spine=(-6, 6, 0), look=(2, 6, 4), shoulders=(4, 4),
                            shaft=dict(at=(-0.088, 0.735, 0.245), along=(0.62, 0.77, 0.10), edge=(-0.05, 0.0, 1), left=-0.072, right_pole=(-0.9, -0.7, 0.0), left_pole=(0.7, -0.9, -0.2))), length=2.0, push=0.55)

    # On the stair: the sword over his head, and everybody else behind his arm.
    hold = change(f.rest, slant=squad.outstretched, hips=(0.0, -0.068, 0.012), turn=(30, 3, 0), spine=(4, 0, -3), look=(-2, 6, 0), shoulders=(4, 16), shaft=dict(at=(-0.205, 0.985, 0.010), along=(0.12, 0.62, -0.78), edge=(0, 0.78, 0.62), on="world", right_pole=(-0.95, -0.2, 0.25)),
                  left=free((0.335, 0.705, -0.165), (0.80, 0.42, -0.40), (0.15, 0.10, -1), (0.5, -0.9, 0.2), 0.05, on="world"), left_foot=dict(at=(0.105, -0.165), yaw=62, pole=(0.5, 0, 1)), right_foot=dict(at=(-0.080, 0.170), yaw=-2))
    hold = f.settled(hold)

    def holding(t, q):
        q = breathe(q, t, 2.6, 2.0)
        push = bump(t, 1.2, 2.1, 0.3)
        return nudge(q, hips=(0, 0.004 * wave(t, 2.6), 0.005 * wave(t, 2.6, 0.2)), look=(4 * wave(t, 2.6, 0.1), 0, 0), left=(0.010 * push, 0.004 * wave(t, 2.6), -0.016 * push), shaft=(0.003 * wave(t, 2.6, 0.3), 0.006 * wave(t, 2.6, 0.15), 0.005 * wave(t, 2.6)))
    f.add("Hold", 2.6, hold, tune=holding)

    # Down there: go.
    draw = told(f, change(stand, turn=(-6, -2, 2), spine=(-14, -4, -3), look=(6, 0, 4), shoulders=(0, 10), hips=(-0.012, -0.014, -0.012), shaft=dict(at=(-0.215, 0.730, 0.120), along=(0.10, 0.80, 0.55), edge=(0, -0.55, 0.8), right_pole=(-0.9, -0.5, -0.2)), left=dict(at=(0.170, 0.590, 0.085))))
    point = told(f, change(stand, slant=squad.outstretched, turn=(10, 4, 0), spine=(16, 7, 3), look=(0, 2, -3), shoulders=(0, 8), hips=(0.006, -0.024, 0.022), shaft=dict(at=(-0.105, 0.735, 0.325), along=(0.10, -0.42, 0.90), edge=(0, -0.9, -0.42), right_pole=(-0.8, -0.8, 0.0)), left=dict(at=(0.175, 0.600, 0.060)), right_foot=dict(pitch=10)))
    f.flail("Point", [(0, stand), (0.28, draw, "flow"), (0.50, point, "snap"), (0.70, nudge(point, look=(0, 9, 0)), "flow"), (0.95, nudge(point, look=(0, -1, 0), hips=(0, 0.002, -0.003)), "hold"), (1.5, stand)], hips=0.04, spine=0.02, look=0.03, tune=lambda t, q: nudge(q, spine=(shake(t, 0.50, 1.2), 0, 0)))

    # He goes down on his sword, slowly, and does not lie down.
    a, b = ready["left_foot"], ready["right_foot"]
    knees = dict(left_foot=dict(at=(0.088, -0.250), lift=0.0, yaw=-8, pitch=79, pole=(0.35, -0.6, 1)), right_foot=dict(at=(-0.088, -0.260), lift=0.0, yaw=10, pitch=80, pole=(-0.35, -0.6, 1)))
    planted = lambda y, z, lean=0.16: dict(at=(-0.004, y, z), along=(0.02, -1.0, lean), edge=(0, -lean, -1.0), on="world", left=-0.072, right_pole=(-0.7, -0.8, -0.1), left_pole=(0.7, -0.8, -0.1))
    struck = told(f, change(ready, hips=(-0.010, -0.075, -0.075), turn=(18, 24, -3), spine=(-4, 30, -4), look=(4, 34, 4), shoulders=(10, 10), shaft=dict(at=(-0.190, 0.600, 0.190), along=(-0.25, 0.10, 0.95), edge=(0, -0.95, 0.1)), left=free((0.075, 0.600, 0.130), (-0.85, -0.1, 0.4), (-0.4, 0.0, -0.9), (0.9, -0.4, -0.3), 0.3), right_foot=dict(pitch=-16, lift=0.004)))
    back = told(f, change(struck, hips=(-0.004, -0.105, -0.095), turn=(16, 18, -5), spine=(-2, 26, -6), look=(2, 12, 0), shaft=dict(at=(-0.165, 0.560, 0.200), along=(0.0, -0.55, 0.83)), left_foot=dict(at=(a["at"][0], a["at"][1] - 0.075), pitch=14), right_foot=dict(pitch=0)))
    one = change(ready, hips=(0.004, -0.255, -0.060), turn=(10, 20, 0), spine=(-2, 26, 0), look=(0, 14, 0), shoulders=(8, 8), clasp=1.0, shaft=planted(0.455, 0.255, 0.30), left_foot=dict(at=(0.088, -0.270), yaw=14, pitch=74, lift=0.0, pole=(0.25, -0.5, 1)), right_foot=dict(at=b["at"], yaw=-4, pitch=0, lift=0.0, pole=(-0.25, 0, 1)))
    both = change(one, hips=(0.0, -0.310, -0.085), turn=(4, 16, 0), spine=(0, 22, 0), look=(0, 10, 0), shaft=planted(0.408, 0.215, 0.20), **knees)
    last = change(both, hips=(0.0, -0.285, -0.070), turn=(4, 8, 0), spine=(0, 8, 0), look=(0, -12, 2), shaft=planted(0.412, 0.205, 0.20))
    slump = change(both, hips=(0.003, -0.356, -0.110), turn=(3, 14, 2), spine=(0, 27, 3), look=(4, 58, 9), shoulders=(8, 8), shaft=planted(0.388, 0.170, 0.10))
    between = lambda t: brawls.mixed(last, slump, t)
    f.flail("Fall", [(0, ready), (0.09, struck, "snap"), (0.42, back, "flow"), (0.78, one, "flow"), (1.12, both, "flow"), (1.52, last, "hold"), (1.72, between(0.35), "flow"), (1.92, between(0.75), "flow"), (2.12, change(slump, look=(3, 50, 6), spine=(0, 29, 3)), "flow"), (2.5, slump)], hips=0, spine=0, look=-0.03, floor=("knees", "legs"), free=0.52,
            steps=[("left_foot", 0.12, 0.40, a["at"], (a["at"][0], a["at"][1] - 0.075), a["yaw"], a["yaw"], 0.03)], tune=lambda t, q: nudge(q, spine=(0, shake(t, 0.09, 3) + shake(t, 0.80, 3), 0)))
    p.clips = f.clips
