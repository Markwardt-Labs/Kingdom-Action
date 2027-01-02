"""Kessa, champion of the forge clans: a mountain of red curls, freckles, two cups of steel scales, a lion on her belt, fur cuffed boots and a great axe."""
import math

import numpy as np

import garments as g
import surface
import waves
from fitting import both_sides, buckled, bump, fluff, hanging, hoop, jiggle_bones, nape, relief, scales, soften, tuck
from surface import catmull, lerp, polygon_field, smoothstep, sweep
from women import dressed, face, figure, grinning, makeup, small_cloth, thong, woman

leather, dark, steel, brass = "#6e3b20", "#4c2715", "#b4b6bd", "#c8963c"


def freckles(painter):
    """Freckles over shoulders, chest and upper arms; those of the face come with the look."""
    r = np.random.default_rng(8)
    m = np.zeros_like(painter.x)
    spots = [(r.normal(0, 0.75), r.normal(4.75, 0.38)) for _ in range(330)]
    front = smoothstep(-0.2, 0.3, painter.z)
    for x, y in spots:
        size = r.uniform(0.014, 0.032)
        near = np.abs(painter.y - y) < 0.05
        d = np.hypot(painter.x[near] - x, painter.y[near] - y)
        m[near] = np.maximum(m[near], (1 - smoothstep(size * 0.5, size, d)) * r.uniform(0.5, 1))
    painter.tint(m * 0.42 * front * (1 - painter.head), "#9a4a24")


def make(source, aim):
    p = woman(source, aim, "kessa",
              dict(muscle=0.8, weight=0.46, height=0.66, cup=1.0, firmness=1.0, details={
                  **figure, "torso/torso-scale-horiz": 0.15, "torso/measure-shoulder-dist": 0.25, "arms/upperarm-muscle": 0.55, "arms/upperarm-shoulder-muscle": 0.45, "arms/lowerarm-muscle": 0.4, "arms/measure-upperarm-circ": 0.0, "legs/upperleg-muscle": 0.3, "legs/lowerleg-muscle": 0.25,
                  "legs/measure-thigh-circ": 0.25, "legs/measure-calf-circ": 0.0, "stomach/stomach-tone": 1.0, "neck/neck-scale-horiz": -0.2,
                  **face, "chin/chin-width": -0.3, "chin/chin-prominent": 0.15, "head/head-scale-horiz": -0.12, "nose/nose-point": 0.15, "nose/nose-curve": -0.2, "eyes/eye-corner2": 0.12, "eyebrows/eyebrows-angle": 0.16,
                  "mouth/mouth-scale-horiz": 0.3, "mouth/mouth-angles": 0.1, "cheek/cheek-bones": 0.1}),
              dict(skin="#e0a37e", brow=dict(color="#4e1c0a", width=0.130, amount=1.0, grain=0.008, tail=0.30, head=0.7, line=((-0.66, 0.55), (-0.22, 0.68), (0.34, 0.80), (0.95, 0.60))), lips="#b84a40", lips_amount=0.88, lips_rough=0.5, blush=0.16, nose=0.2, freckles=0.5, freckle_color="#a04e26",
                   eyeshadow="#8a5038", eyeshadow_amount=0.28, liner=1.0, lower_liner=0.45, side_teeth=0.6, socket=0.05, face_shine=0.2, face_cavity=0.35, muscle=0.5, muscle_parts=("collar", "belly", "ribs", "back", "limbs"), cavity=0.5,
                   layers=[freckles, makeup(lid="#5e3020", brow_bone="#945a40", below="#7a4632", lip="#6a2018", lip_edge="#8a342c", smoke=0.5, wing=0.6)]),
              eyes=dict(iris="#4f9a48", radius=0.58, sclera="#ddd2cc"), head=1.15, tall=1.87, sole=0.024, hands=1.04, mood={"mouth-corner-puller": 0.48, "mouth-open": 0.20, "mouth-elevation": 0.22, "eyebrows-left-up": 0.35, "eye-left-slit": 0.08, "eye-right-slit": 0.08}, sculpt=grinning)
    p.own_expressions = {"Wink": {"eye-left-closure": 1.12, "mouth-corner-puller": 0.7}}
    p.eye_bones()
    p.weapon_bones()
    p.bust_ball = 0.066
    dressed(p)
    top(p)
    skirt(p)
    arms(p)
    boots(p)
    for s in (1, -1):
        hoop(p, s, 0.031, 0.0038, 0.002, color="#e0a840")
    mane(p)
    axe(p)
    jiggle_bones(p)
    return p


def top(p):
    """Two cups of steel scales on leather, held by straps around neck and back and laced in the middle."""
    shape = [(9.5, "under+0.012"), (10.5, "bust-0.005"), (17, "bust+0.038"), (26, "bust+0.072"), (32, "bust+0.084"), (41, "bust+0.064"), (57, "bust+0.018"), (76, "bust-0.024"), (86, "under+0.008"), (66, "under-0.006"), (30, "under-0.008")]
    field = p.torso(shape)
    points = [(math.radians(a) * 0.15, p.y(b)) for a, b in shape]
    s = p.shell(field, offset=0.0075, smooth=12, least=0.004, material="steel", color="#5e626c", wear=0.2)
    tuck(p, field, 0.008)
    soften(p, s, p.apex, 0.034, 140)
    inside = lambda a, y: float(polygon_field(points, np.radians([a]) * 0.15, np.array([y]))[0])
    scales(p, s, inside, step=11, row=0.0190, tall=2.25, wide=1.16, tilt=0.15, bulge=0.0045, margin=0.0045, lift=0.0015, material="steel", color="#9b9ea6", contrast=0.8, wear=0.85, dirt=0.8, span=0.25)
    p.trim(s, width=0.019, thick=0.013, lift=0.0065, material="leather", color=leather, wear=0.7)
    # From the upper tip of each cup a strap runs around the neck, with a ring where it is fastened.
    for sign in (1, -1):
        a = math.radians(32) * sign
        tip = p.spine(p.y("bust+0.080"))
        tip = tip + np.array([math.sin(a), 0, math.cos(a)]) * p.body.outer(tip, (math.sin(a), 0, math.cos(a)), 0.4)
        shoulder = np.array([0.074 * sign, p.y("neck-0.005"), 0.012])
        p.strap([tip + (0, 0.018, 0), lerp(tip, shoulder, 0.5) + (0, 0.012, 0.05), shoulder, *nape(p, sign, p.y("neck+0.012"))], width=0.018, thick=0.0055, lift=0.003, material="leather", color=leather, wear=0.7)
        ring = np.stack([np.cos(np.linspace(0, 6.283, 18, endpoint=False)) * 0.0135, np.sin(np.linspace(0, 6.283, 18, endpoint=False)) * 0.0135, np.zeros(18)], 1)
        p.place(sweep(ring, surface.circle(7, 0.0034), (0, 0, 1), closed=True, material="gold", color=brass), tip + (0, 0.006, 0), lift=0.011)
        # Below the arms a strap goes on around the back.
        path, out = g.around(p, lambda d: p.y("under+0.002") + 0.014 * smoothstep(75, 100, np.abs(d)), 0.003, 96)
        turn = np.degrees(np.arctan2(path[:, 0], path[:, 2])) * sign
        keep = np.argsort(turn)
        keep = keep[(turn[keep] > 78) & (turn[keep] < 179.9)]
        p.add(sweep(np.concatenate([path[keep], [path[keep][-1] * (0, 1, 1)]]), surface.strap_profile(0.017, 0.0055), np.concatenate([out[keep], [(0, 0, -1.0)]]), weights=p.body.nearest(np.concatenate([path[keep], [path[keep][-1] * (0, 1, 1)]]))[2], material="leather", color=leather, wear=0.7))
    # The lacing between the cups.
    left = []
    for y in ("bust-0.006", "under+0.034", "under+0.014"):
        a = math.radians(11.5)
        c = p.spine(p.y(y))
        d = np.array([math.sin(a), 0, math.cos(a)])
        left.append(c + d * (p.body.outer(c, d, 0.4) + 0.012))
    left = np.array(left)
    right = left * (-1, 1, 1)
    weights = p.body.nearest(left[1:2])[2][0]
    weights = both_sides(weights)
    for (a, b), high in zip([(left[0], right[1]), (right[0], left[1]), (left[1], right[2]), (right[1], left[2]), (left[2], right[2])], (0, 1, 0, 1, 0)):
        middle = (a + b) / 2 + (0, 0, 0.004 + 0.004 * high)
        p.add(surface.tube(catmull([a, middle, b], 9), 0.0026, 6, (0, 0, 1), weights=np.tile(weights, (9, 1)), material="leather", color="#7a4022"))
    for q in np.concatenate([left, right]):
        p.place(g.stand(surface.lathe([(0.003, 0), (0.0068, 0.0006), (0.0068, 0.0028), (0.003, 0.0028)], 12, material="gold", color=brass)), q, out=(q[0] * 0.8, 0, 1), snap=False, w=weights)
    knot = (left[2] + right[2]) / 2 + (0, 0, 0.008)
    for sign in (1, -1):
        bow = [knot, knot + (0.014 * sign, 0.007, 0.004), knot + (0.022 * sign, -0.003, 0.003), knot + (0.010 * sign, -0.006, 0.004), knot]
        p.add(surface.tube(catmull(bow, 14), 0.0022, 5, (0, 0, 1), weights=np.tile(weights, (14, 1)), material="leather", color="#7a4022"))
        p.add(surface.tube(catmull([knot, knot + (0.006 * sign, -0.02, 0.002), knot + (0.013 * sign, -0.043, 0.0)], 9), 0.0022, 5, (0, 0, 1), weights=np.tile(weights, (9, 1)), material="leather", color="#7a4022"))


def lion(x, y):
    """The head of a lion with an open mouth."""
    r, a = np.hypot(x, y), np.arctan2(y, x)
    rim = np.exp(-((r - 0.93) / 0.06) ** 2) * 0.9
    locks = 0.5 + 0.5 * np.sin(a * 13 + 2.2 * np.sin(r * 9 + a * 3))
    mane = smoothstep(0.86, 0.74, r) * smoothstep(0.36, 0.55, np.hypot(x * 1.1, y + 0.02)) * (0.30 + 0.38 * locks * smoothstep(0.88, 0.5, r))
    ax = np.abs(x)
    face = 0.85 * bump(x, y, 0, 0.05, 0.42, 0.5, power=3)
    brow = 0.32 * bump(ax, y, 0.19, 0.25, 0.17, 0.07, 0.35) + 0.2 * bump(x, y, 0, 0.36, 0.1, 0.2)
    eyes = -0.42 * bump(ax, y, 0.18, 0.125, 0.085, 0.05, 0.3) + 0.2 * bump(ax, y, 0.18, 0.12, 0.035)
    nose = 0.55 * bump(x, y, 0, 0.02, 0.085, 0.24) + 0.3 * bump(x, y, 0, -0.12, 0.11, 0.055)
    muzzle = 0.5 * bump(ax, y, 0.115, -0.2, 0.13, 0.1)
    mouth = -1.0 * bump(x, y, 0, -0.4, 0.16, 0.12, power=3)
    jaw = 0.42 * bump(x, y, 0, -0.6, 0.2, 0.09)
    fangs = 0.75 * bump(ax, y, 0.105, -0.36, 0.028, 0.09) + 0.45 * bump(ax, y, 0.075, -0.48, 0.025, 0.05)
    ears = 0.4 * bump(ax, y, 0.42, 0.45, 0.11, 0.1)
    return (0.25 + rim + np.maximum(mane, 0) + face + brow + eyes + nose + muzzle + mouth + jaw + fangs + ears) * 0.0115


def studded(d):
    """Rows of small brass studs on the leather, as on her belt."""
    for y in np.linspace(0.08, 0.92, 9):
        for x in (0.36, 0.5, 0.64) if y > 0.4 else (0.5,):
            d.disc((x, y), 0.026, "#2c150b")
            d.disc((x, y + 0.004), 0.019, brass, metal=True)


def skirt(p):
    """The studded belt with the lion and the straps in front and behind."""
    top = lambda a: p.y("hip+0.078") - 0.05 * np.cos(np.radians(a)) ** 3 * (np.abs(a) < 90) + 0.012 * smoothstep(60, 100, np.abs(a))
    thong(p, top, small_cloth("kessa_thong", dark, leather, brass, patterned=studded), dict(material="leather", color="#7a4325"), material="leather", contrast=0.9)
    b = g.belt(p, top, width=0.074, thick=0.009, lift=0.004, count=96, snug=True, material="leather", color=leather, wear=0.8)
    for edge, size, tone in ((0.039, 0.011, dark), (0.0, 0.006, "#3a1d10"), (-0.039, 0.011, dark)):
        p.add(sweep(b.path + b.up * edge - b.out * 0.002, surface.circle(6, size * 0.5), b.out, closed=True, weights=b.path_w, material="leather", color=tone))
    turn = np.degrees(np.arctan2(b.path[:, 0], b.path[:, 2]))
    for row in (0.019, -0.019):
        g.studs(p, b.path + b.up * row, b.out, b.path_w, radius=0.0078, every=0.031, closed=True, material="gold", color="#b99a62")
    front = b.path[np.argmax(b.path[:, 2])]
    p.place(relief(lion, 0.066, rings=30, sides=72, rim=0.012, material="gold", color="#c08a34", contrast=0.7, wear=1.0, dirt=1.0, folds=0.9), front, out=(0, 0.06, 1), lift=0.011, snap=False, w=p.only("Hips"))
    pick = lambda d, values: np.stack([np.interp(d, np.sort(turn), values[np.argsort(turn), k]) for k in range(3)], 1)
    for name, spread, lengths, flare, away in (("Front", np.array([-34, -17.5, 0, 17.5, 34.0]), (0.28, 0.375, 0.43, 0.375, 0.28), 0.10, 0.03), ("Back", np.array([138, 159, 180.0, 201, 222]), (0.38, 0.46, 0.52, 0.46, 0.38), 0.06, 0.012)):
        d = np.where(spread > 180, spread - 360, spread)
        d = np.where(d == 180, 179.9, d)
        starts, outs = pick(d, b.path) - (0, 0.03, 0) - pick(d, b.out) * 0.006, pick(d, b.out)
        tall = np.array(lengths) * p.grown
        looks = dict(material="leather", color=leather if name == "Front" else "#5e321c", wear=0.8)
        k = dict(studs=dict(count=[int(x / 0.066) for x in tall], radius=0.0098, material="gold", color="#a9a49a"), flare=flare, clear=away, joints=3, width=0.052 if name == "Front" else 0.060, thick=0.007, rows=14)
        # Every second strap lies below its neighbors.
        order = [i for i in range(5)]
        lift = np.array([0.0, 0.0045, 0.009, 0.0045, 0.0])
        hanging(p, name, starts + outs * lift[:, None], outs, tall[order], **k, **looks)


def arms(p):
    """Studded bracers of thick leather with two bands."""
    for side, _ in g.sides:
        g.bracer(p, side, 0.40, 0.95, offset=0.009, flare=0.014, rows=12, trim=dict(width=0.012, thick=0.013, material="leather", color=dark), material="leather", color=leather, wear=0.8)
        for t in (0.47, 0.675, 0.88):
            ring = g.cuff_ring(p, side, "LowerArm", t, width=0.03, thick=0.005, lift=0.0095, material="leather", color="#7a4325", wear=0.8)
            body = p.limb_body(side, "arm")
            a, b = p.joint[side + "LowerArm"], p.joint[side + "Hand"]
            path, front, across, angle, r = p.rings(body, np.stack([lerp(a, b, t - 0.02), lerp(a, b, t), lerp(a, b, t + 0.02)]), (0, 0, 1), 28, 0.0145)
            out = front[1] * np.cos(angle)[:, None] + across[1] * np.sin(angle)[:, None]
            line = path[1] + out * r[1][:, None]
            g.studs(p, line, out, body.nearest(line)[2], radius=0.0078, every=0.034, start=0.5 if t != 0.675 else 0.0, closed=True, material="steel", color="#b7b2a6")


def boots(p):
    """Heavy boots, four buckled straps on each, below thick cuffs of fur."""
    g.boots(p, top=0.74, offset=0.019, rows=30, columns=28, wrinkle=0.010, color="#5b2f1a", material="leather", sole=0.024, heel_size=0.036, heel_tip=1.0, bulk=0.005, sole_color="#2a1a12", wear=0.8)
    for side, sign in g.sides:
        for t, tilt in ((0.40, 0.004), (0.555, -0.004), (0.71, 0.005), (0.865, -0.006)):
            buckled(p, side, "LowerLeg", t, width=0.027, thick=0.006, lift=0.0255, turn=18, tilt=tilt, buckle=(0.044, 0.04, 0.0042), leather="#7a4325", metal=brass)
        leg = p.limb_body(side, "leg")
        a, b = p.joint[side + "LowerLeg"], p.joint[side + "Foot"]
        for t, wide, long, low in ((0.225, 0.115, 0.06, 0.036),):
            path, front, across, angle, r = p.rings(leg, np.stack([lerp(a, b, t - 0.03), lerp(a, b, t), lerp(a, b, t + 0.03)]), (0, 0, 1), 30, 0.02)
            out = front[1] * np.cos(angle)[:, None] + across[1] * np.sin(angle)[:, None]
            ring = path[1] + out * r[1][:, None]
            fluff(p, ring, out, leg.nearest(ring)[2], height=wide, core=low * 0.8, length=long * 0.8, width=0.0105, step=0.0082, rows=9, sag=0.7, wild=0.24, soft=0.75, sides=3, blunt=0.08, tones=(0.88, 1.08), color="#ab9069", tip="#d8c6a2", root="#7a6040", seed=3 + sign)


def mane(p):
    """A mountain of red curls: they spring from the crown, tumble over her brow, stand out beside the face and fall behind the arms to the waist and before the shoulders to the bust."""
    m = waves.Waves(p, ("#6a1d09", "#b53a10", "#dc6a26"), seed=5, vary=0.10, part=(-10, 43), crown=(176, 62), full=3.0)
    p.loose_below = p.y("chin")
    waist, bust, r = p.y("waist"), p.y("bust"), m.r
    back = lambda s, x, up, short=0.0: m.falls_behind(s, x, up, lerp(bust - 0.10, waist + 0.02, smoothstep(0.05, 0.7, x)) + short, wide=(0.215, 0.280, 0.285), wind=0.03, beside=0.100)
    front = lambda s, x, up, short=0.0: m.falls_before(s, x, up, bust + 0.04 + short, near=(0.092, 0.118, 0.142), spread=(0.036, 0.052, 0.058))
    # Coat over coat of waves, each thinner and more ragged than the one below it. The lower ones hardly show and are coarser.
    for up, thick, shade, short, clump, ragged in ((0.002, 0.012, 0.58, 0.03, 0.050, 0.25), (0.009, 0.016, 0.78, 0.02, 0.046, 0.30), (0.016, 0.016, 0.92, 0.03, 0.038, 0.38), (0.022, 0.013, 1.06, 0.06, 0.028, 0.55)):
        for s in (1, -1):
            detail = dict(**(dict(strand=0.018, rows=48) if up < 0.012 else dict(strand=0.0115, rows=64)), bent=1.4, first=0.35, shade=shade, blunt=1.5, split=0.42, point=0.44, ragged=ragged * 0.85, loose=0.35, thin=1.2, hook=0.02, flick=0.015)
            ways = [front(s, x, up * 0.8, short) for x in (0.0, 0.33, 0.67, 1.0)]
            m.hanging += ways[1::2]
            m.sheet(ways, clump * 0.8, thick * 0.9, wave=0.015, length=0.150, phase=s + up * 200, turn=2.5, calm=0.03, **{**detail, "hook": 0.006, "flick": 0.006})
            for start, last in ((0.18, 0.60), (0.50, 1.0)):
                ways = [back(s, x, up, short) for x in np.linspace(start, last, 5)]
                m.hanging += ways[1::2]
                m.sheet(ways, clump, thick, wave=0.029, length=0.140, phase=s * 0.9 + up * 200, turn=4.0, swell=(0.0, 0.26), **detail)

    def curl(path, x, size=1.0, **more):
        """A single one. Those that lie side by side wind alike, or they would look woven."""
        m.curl(path, r.uniform(0.012, 0.019) * size, r.uniform(0.012, 0.018) * size, r.uniform(0.128, 0.142) * size, phase=7 * x + r.normal() * 0.35, **{**dict(thick=0.006, shade=r.uniform(0.95, 1.18)), **more})

    for s in (1, -1):
        for x in np.linspace(0.05, 0.95, 4):
            m.waved(front(s, x, r.uniform(0.018, 0.022), r.uniform(-0.03, 0.08)), r.uniform(0.016, 0.024), 0.013, 0.150, start=0.20, phase=3 * x, thick=0.008, point=0.60, strand=0.008, segments=56, shade=r.uniform(1.0, 1.15))
        for x in np.linspace(0.14, 0.97, 13) + r.uniform(-0.02, 0.02, 13):
            curl(back(s, x, r.uniform(0.018, 0.024), r.uniform(-0.06, 0.20)), x, turns=s, start=0.10)
    # From the crown some of it tumbles over the brow, more of it to her left.
    for up, shade, places in ((0.003, 0.84, ((-46, -52, 4), (-32, -38, 15), (-19, -24, 21), (-7, -9, 24))), (0.010, 1.04, ((-50, -58, -8), (-36, -45, 9), (-22, -29, 18), (-9, -14, 20)))):
        ways = [m.over([(-10 + first * 0.10, 72, 0.006 + up * 0.5), (-10 + first * 0.45, 60, 0.009 + up), (first, 43, 0.009 + up), (lerp(first, tip, 0.6), lerp(43, low, 0.55), 0.006 + up * 0.8), (tip, low, 0.007)], step=5) for first, tip, low in places]
        m.sheet(ways, 0.021, 0.010, strand=0.0065, rows=34, split=0.30, point=0.60, ragged=0.35, wave=0.011, length=0.085, phase=up * 200, turn=1.5, loose=0.4, hook=0.016, first=0.6, blunt=1.2, dark=0.03, shade=shade)
    for up, shade, places in ((0.003, 0.84, ((-4, 0, 27), (8, 15, 24), (21, 30, 17), (35, 44, 7))), (0.010, 1.04, ((-6, -2, 25), (8, 20, 20), (22, 36, 11), (36, 52, -4)))):
        ways = [m.over([(-10 + first * 0.10, 72, 0.006 + up * 0.5), (-10 + (first + 10) * 0.5, 60, 0.009 + up), (first, 44, 0.009 + up), (lerp(first, tip, 0.6), lerp(44, low, 0.55), 0.006 + up * 0.8), (tip, low, 0.007)], step=5) for first, tip, low in places]
        m.sheet(ways, 0.021, 0.010, strand=0.0065, rows=34, split=0.30, point=0.60, ragged=0.35, wave=0.011, length=0.085, phase=up * 200 + 2, turn=1.5, loose=0.4, hook=0.016, first=0.6, blunt=1.2, dark=0.03, shade=shade)
    m.add((180, 145, -145, 112, -112, 80, -80, 40, -40), 5, m.shoulder + 0.01, loose=0.16, share=0.92, soft=0.25, before=0.35)


def axe(p):
    """The double bladed great axe. She holds it a hand's width above its end."""
    low, neck = -0.27, 0.80
    s = np.linspace(low, neck + 0.09, 14)
    pieces = [sweep(np.stack([s * 0, s, s * 0], 1), surface.circle(10, 0.0165), (1, 0, 0), material="wood", color="#5a3420")]
    pieces += g.handle(low + 0.02, 0.44, 0.0185, "#6b3a22", turns=17, flat=1.0)
    ring = lambda y, r, h, color=brass, material="gold": surface.lathe([(0.012, -h), (r, -h * 0.8), (r, h * 0.8), (0.012, h)], 16, material=material, color=color).moved(offset=(0, y, 0))
    pieces.append(surface.lathe([(0.0, -0.062), (0.014, -0.058), (0.026, -0.04), (0.030, -0.022), (0.026, -0.008), (0.034, -0.004), (0.034, 0.006), (0.021, 0.012)], 18, material="gold", color=brass).moved(offset=(0, low + 0.01, 0)))
    pieces += [ring(0.455, 0.024, 0.012), ring(0.50, 0.0235, 0.009, "#6b3a22", "leather"), ring(0.53, 0.0235, 0.009, "#6b3a22", "leather"), ring(neck - 0.13, 0.026, 0.02, "#8d9098", "steel")]
    # The blades: hollowed toward the handle, drawn out to horns, with a ground edge.
    y0 = neck
    inner = [(0.012, 0.082), (0.05, 0.088), (0.085, 0.108), (0.112, 0.145), (0.128, 0.19), (0.135, 0.245)]
    arc = [(0.172, 0.205), (0.202, 0.15), (0.221, 0.085), (0.229, 0.0)]
    upper = catmull(inner, 12).tolist() + catmull([inner[-1]] + arc, 12).tolist()[1:]
    half = np.array(upper)
    outline = np.concatenate([half, (half * (1, -1))[::-1][1:]])
    for sign in (1, -1):
        shape = outline * (sign, 1)
        pieces.append(g.turned(surface.blade(shape, 0.034, 0.026, material="steel", color="#c3c6ce", wear=1.0, contrast=0.8, span=0.3)).moved(offset=(0, y0, 0)))
        # The dark face of the blade inside its bright edge.
        c = np.array([0.105 * sign, 0.0])
        face = c + (shape - c) * (0.72, 0.68)
        pieces.append(g.turned(surface.blade(face, 0.0375, 0.006, material="iron", color="#6d7079", wear=0.6, contrast=1.1)).moved(offset=(0, y0, 0)))
    block = surface.box((0.062, 0.17, 0.084), 0.2, material="iron", color="#7b7d86", wear=1.0)
    pieces.append(block.moved(offset=(0, y0, 0)))
    for x in (1, -1):
        band = surface.box((0.012, 0.052, 0.20), 0.2, material="steel", color="#8d9098", wear=1.0)
        pieces.append(band.moved(offset=(0.029 * x, y0, 0)))
        for z in (-0.078, -0.03, 0.03, 0.078):
            pieces.append(g.stud(0.0105, material="gold", color=brass).moved(np.array([[0, 0, x], [0, 1.0, 0], [-x, 0, 0.0]]), (0.035 * x, y0, z)))
        for y in (0.062, -0.062):
            pieces.append(g.stud(0.008, material="gold", color=brass).moved(np.array([[0, 0, x], [0, 1.0, 0], [-x, 0, 0.0]]), (0.031 * x, y0 + y, 0)))
    pieces.append(surface.lathe([(0.02, 0.0), (0.027, 0.006), (0.027, 0.02), (0.016, 0.034), (0.0, 0.04)], 16, material="gold", color=brass).moved(offset=(0, y0 + 0.084, 0)))
    g.hold(p, pieces)


beats = {"Strike": (0.66, 1.26), "Cheer": (0.62, 1.12)}
# Expressions that belong to a clip: from, to (seconds), name, amount.
faces = {"Strike": ((0.3, 1.5, "Anger", 0.7), (0.5, 1.4, "Teeth", 0.7)), "Charm": ((0.4, 2.7, "Grin", 0.6), (1.75, 2.25, "Wink", 1.0)), "Greet": ((0.2, 1.8, "Grin", 0.6),), "Cheer": ((0.4, 1.9, "Open", 0.7), (0.4, 2.1, "Smile", 0.8)), "Talk": ((1.9, 3.0, "Grin", 0.5),)}


def acts(p, libraries):
    """How she moves: broad, loose and sure of her strength, the axe across her shoulders like a yoke."""
    from act import Clips, Keys, breathe, change
    from moves import firm, pivot, respace, rolled, settled, strut, wave, with_shaft

    c = Clips(p, libraries)
    who = firm(c.actor)
    rest = who.rest_pose()
    # The axe lies behind her neck, its head beyond the left shoulder, one fist near its end.
    yoke = dict(at=(-0.215, 0.822, 0.004), along=(0.97, 0.14, -0.13), edge=(-0.14, 1, 0), on="chest", right_pole=(-0.55, -1, 0.15), right_roll=0)
    stand = change(rest, hips=(-0.012, -0.014, 0), turn=(5, -1, 4), spine=(-5, -5, -5), look=(-2, -5, 4), shoulders=(2, 6),
                   shaft=yoke, left=dict(at=(0.215, 0.478, 0.035), pole=(0.7, 0.1, -1), fingers=(0.10, -1, 0.1), thumb=(-0.35, 0.05, 1), grip=1.0),
                   left_foot=dict(at=(0.128, 0.03), yaw=26), right_foot=dict(at=(-0.105, -0.012), yaw=-22))
    held = with_shaft(who)

    def idle(t, q):
        q = breathe(q, t, 5, 1.4, 0.8)
        a = wave(t, 5)
        look, hips, turn = q["look"], q["hips"], q["turn"]
        return change(q, hips=(hips[0] + 0.007 * a, hips[1], hips[2]), look=(look[0] + 8 * wave(t, 5, 0.35), look[1] + 2 * wave(t, 5, 0.6), look[2] - 3 * a), turn=(turn[0], turn[1], turn[2] + 1.2 * a))

    c.add("Idle", 5, stand, tune=with_shaft(who, idle))

    # Both fists on the end of the handle, the head of the axe up behind the right shoulder.
    ready = change(rest, hips=(0, -0.05, -0.012), turn=(-36, 5, 0), spine=(-6, 9, 0), look=(2, 3, 0),
                   shaft=dict(at=(-0.074, 0.670, 0.151), along=(-0.64, 0.735, -0.23), edge=(-0.2, 0.3, 0.9), on="chest", left=-0.17, right_pole=(-0.9, -0.6, -0.2), left_pole=(0.6, -0.9, 0.0)),
                   left_foot=dict(at=(0.085, 0.135), yaw=2, pitch=0, lift=0.0), right_foot=dict(at=(-0.075, -0.125), yaw=-52, pitch=4, lift=0.0))
    ready = settled(who, ready)
    c.add("Ready", 2.4, ready, tune=with_shaft(who, lambda t, q: breathe(q, t, 2.4, 1.8, 0.8)))

    def carry(length, rise):
        def more(t, q):
            x, y, z = q["shaft"]["at"]
            u, v, w = q["shaft"]["along"]
            return change(q, shaft=dict(at=(x, y + rise * wave(t, length, 0.1, 2), z), along=(u, v + 0.03 * wave(t, length, 0.05), w)))
        return more

    walk = dict(hips=(0, 0, 0), turn=(0, 0, 0), spine=(0, -5, 0), look=(0, -3, 0), shoulders=(0, 5), shaft=yoke, weapon_r=(0, 0, 0))
    c.add("Walk", 1.1, walk, base="Walk_Loop", base_time=lambda t: t * 1.3333 / 1.1, tune=with_shaft(who, strut(1.1, 7, 5, 6, 0.013, line=0.65, more=carry(1.1, 0.003))))
    slung = dict(at=(-0.145, 0.712, 0.125), along=(-0.16, 0.68, -0.72), edge=(0, 0.72, 0.68), on="chest", right_pole=(-0.6, -1, 0.0))
    run = dict(hips=(0, 0, 0), turn=(0, 0, 0), spine=(0, -4, 0), look=(0, -3, 0), shaft=slung, weapon_r=(0, 0, 0))
    pace = 22 / 30
    c.add("Run", pace, run, base="Jog_Fwd_Loop", base_time=lambda t: t * 0.9333 / pace, tune=with_shaft(who, strut(pace, 5, 3, 4, 0.006, line=0.75, more=carry(pace, 0.008))))

    # She speaks with the free hand: at ease, open, a fist against her chest, a laugh with the head thrown back.
    loose = change(stand, left=respace(who, stand, "Left", "chest", point=0.0))
    offer = change(loose, spine=(4, -3, -3), look=(3, -2, 5), left=dict(at=(0.195, 0.61, 0.165), pole=(0.8, -0.9, -0.3), fingers=(0.4, 0.05, 0.9), thumb=(0.8, 0.5, -0.4), grip=0.2))
    shrug = change(offer, spine=(8, -2, -4), look=(8, -1, 7), shoulders=(8, 6), left=dict(at=(0.24, 0.645, 0.125), pole=(0.6, -1, -0.4), fingers=(0.65, 0.25, 0.7), thumb=(0.45, 0.75, -0.6), grip=0.15))
    chest = change(loose, spine=(-2, -7, -3), look=(-3, -5, -3), left=dict(at=(0.095, 0.70, 0.142), pole=(1, -0.7, 0.1), fingers=(-0.93, 0.12, -0.1), thumb=(0.12, 1, 0.1), grip=1.0))
    thump = change(chest, left=dict(at=(0.115, 0.695, 0.172)))
    laugh = change(loose, hips=(-0.008, -0.018, 0.008), spine=(2, -13, -2), look=(6, -16, 7), shoulders=(6, 6), left=dict(at=(0.215, 0.585, 0.155), pole=(0.8, -0.9, -0.3), fingers=(0.45, -0.1, 0.85), thumb=(0.7, 0.6, -0.3), grip=0.35))
    shake = change(laugh, spine=(2, -9, -2), look=(5, -12, 6), left=dict(at=(0.215, 0.575, 0.155)))
    count = change(loose, spine=(6, 2, -2), look=(0, 3, -5), left=dict(at=(0.155, 0.665, 0.185), pole=(0.8, -0.9, -0.2), fingers=(0.0, 0.55, 0.85), thumb=(-0.5, 0.75, -0.4), grip=0.8, point=1.0))
    talk = Keys([(0, offer, "flow"), (0.75, shrug, "flow"), (1.25, chest), (1.42, thump, "flow"), (1.58, chest), (2.1, laugh, "flow"), (2.35, shake, "flow"), (2.6, laugh, "flow"), (2.85, shake, "flow"), (3.5, count, "flow"), (3.8, change(count, left=dict(at=(0.155, 0.64, 0.2))), "flow"), (4.15, count, "flow"), (5, offer, "flow")], loop=True)
    c.add("Talk", 5, talk, tune=with_shaft(who, lambda t, q: breathe(q, t, 2.5, 0.7, 0.3)))

    # A fist raised in greeting, shaken once, and a nod.
    salute = change(loose, hips=(-0.006, -0.008, 0.004), spine=(5, -7, -4), look=(5, -7, 6), left=dict(at=(0.235, 0.86, 0.08), pole=(1, -0.7, -0.2), fingers=(-0.05, 1, 0.1), thumb=(-1, -0.05, 0.2), grip=1.0))
    pump = change(salute, spine=(6, -9, -5), left=dict(at=(0.245, 0.915, 0.075)))
    nod = change(salute, spine=(4, 2, -3), look=(3, 9, 3), left=dict(at=(0.225, 0.82, 0.10)))
    c.add("Greet", 2.1, Keys([(0, loose), (0.42, salute, "flow"), (0.62, pump, "flow"), (0.84, salute, "flow"), (1.04, pump, "flow"), (1.4, nod, "flow"), (2.1, loose)]), tune=held)

    # She shows her arm, admires it and winks at you.
    lift = change(loose, left=dict(at=(0.30, 0.66, 0.09), pole=(1, -0.5, -0.4), fingers=(0.75, 0.2, 0.5), thumb=(-0.4, 0.3, 1), grip=1.0))
    flex = change(loose, hips=(-0.022, -0.012, 0.004), turn=(10, 0, 6), spine=(10, -4, -9), look=(30, -2, 4), shoulders=(6, 4),
                  left=dict(at=(0.243, 0.905, 0.02), pole=(1, -0.12, 0.15), fingers=(-0.55, 0.8, 0.05), thumb=(-0.1, -0.1, -1), grip=1.0))
    harder = change(flex, spine=(11, -6, -11), look=(34, 0, 7), left=dict(at=(0.222, 0.90, 0.02), fingers=(-0.85, 0.5, 0.05)))
    wink = change(harder, spine=(7, -4, -8), look=(-4, 2, 12), left=dict(at=(0.228, 0.90, 0.025)))
    c.add("Charm", 3.0, Keys([(0, loose), (0.33, lift, "flow"), (0.66, flex, "flow"), (0.98, harder), (1.4, change(harder, look=(33, 1, 8)), "flow"), (1.75, wink, "flow"), (2.3, change(wink, look=(-3, 1, 14)), "flow"), (2.62, lift, "flow"), (3.0, loose)]), tune=held)

    # Two sweeps: from behind the right shoulder through to the left with a long step, and back again.
    wind = change(ready, hips=(-0.012, -0.075, -0.05), turn=(-62, 4, 0), spine=(-22, 8, 0), look=(4, 4, 0),
                  shaft=dict(at=(-0.177, 0.650, 0.092), along=(-0.916, 0.218, -0.337), edge=(-0.35, 0.1, 0.93), left_pole=(0.41, -0.87, -0.26)), left_foot=dict(pitch=10), right_foot=dict(pitch=0))
    coil = change(wind, hips=(-0.014, -0.092, -0.056), turn=(-66, 6, 0), spine=(-25, 10, 0), shaft=dict(at=(-0.175, 0.649, 0.089), along=(-0.909, 0.084, -0.408), left_pole=(0.37, -0.88, -0.29)))
    free = change(coil, hips=(-0.008, -0.085, -0.02), turn=(-58, 7, 0), right_foot=dict(pitch=30))
    step = change(ready, hips=(0.0, -0.065, 0.03), turn=(-34, 8, 0), spine=(-26, 8, 0), look=(2, 4, 0),
                  shaft=dict(at=(-0.162, 0.630, 0.130), along=(-0.999, -0.05, -0.008), edge=(-0.01, 0.0, 1), left_pole=(0.46, -0.87, -0.16)), left_foot=dict(pitch=0), right_foot=dict(at=(-0.10, 0.12), yaw=-20, pitch=-6, lift=0.06))
    hit = change(ready, hips=(0.0, -0.105, 0.105), turn=(22, 12, 0), spine=(4, 12, 0), look=(0, -2, 0),
                 shaft=dict(at=(-0.03, 0.635, 0.185), along=(-0.36, 0.2, 0.92), edge=(0.92, 0.0, 0.36), right_pole=(-0.8, -0.7, 0.0), left_pole=(0.8, -0.6, 0.0)), left_foot=pivot(who, "Left", ready["left_foot"], 12, pitch=26), right_foot=dict(at=(-0.095, 0.30), yaw=2, pitch=0, lift=0.0))
    through = change(hit, hips=(0.012, -0.10, 0.11), turn=(50, 8, 0), spine=(16, 6, 0), look=(-6, 0, 0),
                     shaft=dict(at=(0.0, 0.655, 0.158), along=(0.74, 0.16, 0.66), edge=(0.66, 0.0, -0.74), right_pole=(-0.63, -0.69, 0.37), left_pole=(1, -0.4, -0.2)), left_foot=pivot(who, "Left", ready["left_foot"], 30, pitch=32))
    around = change(through, hips=(0.018, -0.085, 0.10), turn=(60, 3, 0), spine=(24, 2, 0), look=(-6, 2, 0),
                    shaft=dict(at=(0.031, 0.690, 0.136), along=(0.873, 0.478, -0.094), edge=(-0.11, 0.0, -0.99), right_pole=(-0.46, -0.88, 0.07), left_pole=(0.86, -0.41, -0.32)))
    load = change(around, hips=(0.018, -0.105, 0.09), turn=(64, 5, 0), spine=(25, 6, 0), shaft=dict(at=(0.037, 0.673, 0.134), along=(0.926, 0.361, -0.109)))
    back = change(hit, hips=(0.0, -0.105, 0.10), turn=(10, 10, 0), spine=(-4, 8, 0),
                  shaft=dict(at=(-0.03, 0.645, 0.185), along=(0.10, 0.22, 1), edge=(1, 0, -0.10), right_pole=(-0.8, -0.7, 0.0), left_pole=(0.8, -0.6, 0.0)), left_foot=pivot(who, "Left", ready["left_foot"], 10, pitch=22))
    across = change(back, hips=(-0.008, -0.09, 0.075), turn=(-26, 4, 0), spine=(-18, 2, 0), look=(4, -2, 0),
                    shaft=dict(at=(-0.078, 0.664, 0.181), along=(-0.871, 0.222, 0.438), edge=(0.42, 0.0, 0.86), right_pole=(-0.9, -0.5, -0.1), left_pole=(0.6, -0.9, 0.2)), left_foot=dict(ready["left_foot"], pitch=8))
    rise = change(across, hips=(-0.004, -0.06, 0.04), turn=(-38, 4, 0), spine=(-14, 4, 0), look=(4, 0, 0), shaft=dict(at=(-0.095, 0.690, 0.156), along=(-0.746, 0.661, -0.085), edge=(-0.05, 0.1, 0.95)), left_foot=dict(ready["left_foot"]))
    retreat = change(ready, hips=(0.0, -0.05, 0.0), right_foot=dict(at=(-0.085, 0.07), yaw=-28, lift=0.05, pitch=-4))
    leave = change(rise, hips=(-0.003, -0.055, 0.03), right_foot=dict(pitch=26))
    landed = change(ready, hips=(0.0, -0.06, -0.012))
    c.add("Strike", 2.3, Keys(rolled(who, [(0, ready), (0.32, wind, "flow"), (0.44, coil, "flow"), (0.49, free, "flow"), (0.57, step, "flow"), (0.66, hit, "flow"), (0.76, through, "flow"), (0.90, around, "flow"), (1.04, load, "flow"), (1.26, back, "flow"), (1.38, across, "flow"), (1.60, rise, "flow"), (1.68, leave, "flow"), (1.86, retreat, "flow"), (2.02, landed), (2.3, ready)])), tune=held)

    # The axe goes up over her head, twice, her other fist with it.
    dip = change(loose, hips=(0.0, -0.05, 0.0), spine=(0, 6, 0), look=(0, 0, 0), shaft=dict(at=(-0.225, 0.81, 0.055), along=(0.60, 0.78, -0.16), edge=(-0.78, 0.6, 0)), left=dict(at=(0.205, 0.70, 0.13), pole=(0.9, -0.8, -0.1), fingers=(-0.1, 0.9, 0.4), thumb=(-0.9, 0.0, 0.3), grip=1.0))
    up = change(loose, hips=(0.0, 0.006, 0.006), turn=(0, -3, 0), spine=(0, -11, 0), look=(0, -13, 0), shoulders=(10, 14), shaft=dict(at=(-0.20, 1.01, 0.045), along=(0.45, 0.88, -0.08), edge=(-0.88, 0.45, 0), right_pole=(-1, -0.2, -0.1)),
                left=dict(at=(0.225, 0.93, 0.05), pole=(1, -0.3, 0.1), fingers=(-0.1, 1, 0.1), thumb=(-1, -0.1, 0.1), grip=1.0), left_foot=dict(pitch=14), right_foot=dict(pitch=14))
    low = change(dip, shaft=dict(at=(-0.22, 0.86, 0.075), along=(0.5, 0.86, -0.12), edge=(-0.86, 0.5, 0)))
    c.add("Cheer", 2.3, Keys([(0, loose), (0.34, dip, "flow"), (0.62, up, "flow"), (0.86, low, "flow"), (1.12, change(up, look=(10, -13, 4), shaft=dict(along=(0.25, 0.96, -0.05), edge=(-0.96, 0.25, 0))), "flow"), (1.45, change(up, hips=(0, -0.004, 0), look=(-8, -9, -4), left_foot=dict(pitch=0), right_foot=dict(pitch=0)), "flow"), (1.9, change(dip, hips=(0, -0.02, 0), spine=(-2, 0, -2)), "flow"), (2.3, loose)]), tune=held)
    p.clips = c
