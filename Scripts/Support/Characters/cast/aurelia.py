"""Princess Aurelia: long golden waves, a blue, white and gold bodice, a silver shoulder plate, tall cuffed boots and the banner of the sun on a spear."""
import math

import numpy as np

import finery
import garments as g
import surface
import waves
from decals import Decal
from fitting import bust_tips, even_cups, jiggle_bones, soften, tuck
from surface import Piece, lerp, smoothstep, sweep, unit
from women import dressed, face, figure, makeup, shape_of_face, small_cloth, thong, woman

blue, white, gold, silver, brown = "#1f45a8", "#ece6da", "#d9a13a", "#b9bfca", "#3c2014"


# What the resting face shows: the brows drawn down, the lids narrowed and the corners of the mouth a little low.
resolve = {"eyebrows-left-down": 0.22, "eyebrows-right-down": 0.22, "eye-left-slit": 0.19, "eye-right-slit": 0.19, "mouth-compression": 0.2, "mouth-corner-puller": -0.16}


def make(source, aim):
    p = woman(source, aim, "aurelia",
              dict(muscle=0.57, weight=0.43, height=0.65, cup=1.0, firmness=1.0, details={**figure, **face}),
              dict(skin="#e0a27a", brow=dict(color="#3a1f0e", width=0.128, amount=1.0, grain=0.006, tail=0.30, head=0.7, line=((-0.68, 0.53), (-0.22, 0.63), (0.34, 0.74), (0.96, 0.56))),
                   lips="#b84a48", lips_amount=0.9, lips_rough=0.55, blush=0.12, nose=0.12, eyeshadow="#7a4a3a", eyeshadow_amount=0.3, liner=1.0, lower_liner=0.5, side_teeth=0.2, socket=0.05, face_shine=0.18,
                   face_cavity=0.4, layers=[makeup(lid="#5c3428", brow_bone="#8e5c48", below="#6a4034", smoke=0.62)]),
              eyes=dict(iris="#3c7cb4", radius=0.58, sclera="#ddd2cc"), head=1.14, tall=1.83, heel=0.085, sole=0.014, mood=resolve, sculpt=shape_of_face)
    p.own_expressions = {"Wink": {"eye-left-closure": 1.12, "mouth-corner-puller": 0.7}}
    p.eye_bones()
    p.weapon_bones()
    dressed(p)
    bodice(p)
    skirt(p)
    boots(p)
    metal(p)
    mane(p)
    banner(p)
    jiggle_bones(p)
    return p


def mane(p):
    """A great mane of golden waves from a parting in the middle: smooth over the crown, close to temple and cheek, falling to the waist behind her, more of it to her left, and on her right a part of it over the collarbone."""
    m = waves.Waves(p, ("#a8701f", "#dfa234", "#f9da8a"), seed=21)
    p.loose_below = p.y("chin")
    waist, bust = p.y("waist"), p.y("bust")
    # The foremost of it is the shortest.
    back = lambda s, x, up, short=0.0: m.falls_behind(s, x, up, lerp(bust - 0.16, waist - 0.05, smoothstep(0.05, 0.7, x)) + short, wind=0.13 if s > 0 else 0.02)
    front = lambda s, x, up, short=0.0: m.falls_before(s, x, up, bust + 0.03 + short)

    for up, thick, clump, shade, short, detail in ((0.002, 0.012, 0.064, 0.80, 0.02, dict(strand=0.018, rows=52)), (0.011, 0.022, 0.060, 1.0, 0.0, dict(strand=0.0115, rows=78))):
        detail |= dict(bent=1.6, first=0.26, thin=1.3, loose=0.25)
        for s in (1, -1):
            if s < 0:
                ways = [front(s, x, up, short) for x in (0.0, 0.25, 0.5, 0.75, 1.0)]
                m.hanging += ways[1::2]
                m.sheet(ways, clump * 0.75, thick * 0.9, wave=0.018, length=0.20, phase=0.6 + up * 160, turn=1.2, split=0.50, point=0.40, ragged=0.22, calm=0.06, blunt=1.6, shade=shade, **detail)
            first = 0.0 if s > 0 else 0.20
            for start, last in ((first, 0.56), (0.48, 1.0)):
                ways = [back(s, x, up, short) for x in np.linspace(start, last, 6)]
                m.hanging += ways[1::2]
                m.sheet(ways, clump, thick, wave=0.032, length=0.215, phase=s * 0.9 + up * 160, turn=2.0, split=0.52, point=0.38, ragged=0.24, calm=0.06 if start == 0 else 0.0, blunt=1.7, flick=0.02, shade=shade * (1.0 if start == first else 0.95), **detail)
    # Loose locks over it, which the wind plays with.
    for s in (1, -1):
        for x in np.linspace(0.04 if s > 0 else 0.26, 0.97, 8 if s > 0 else 6):
            m.waved(back(s, x, 0.013, m.r.uniform(-0.05, 0.12)), m.r.uniform(0.018, 0.030), 0.029, 0.21, start=0.22, thick=0.008, point=0.65, strand=0.008, segments=60, shade=m.r.uniform(0.96, 1.12))
    m.crowned(lambda s, x: back(s, x, 0.014, 0.04), 0.024, 0.215)
    m.add((180, 150, -150, 118, -118, 88, -88, -40), 6, m.shoulder + 0.01, loose=0.16, share=0.92, soft=0.3)


def gore(p, s):
    """Draws the cloth at the foot of the window straight across between the cups. Left in the valley, the skin of both sides would close over it as she moves."""
    under, bust = p.y("under"), p.y("bust")
    # How far forward the skin beside the valley comes, at each height.
    beside = p.v[(np.abs(np.abs(p.v[:, 0]) - 0.064) < 0.012) & (p.v[:, 2] > p.apex[2] - 0.14) & (np.abs(p.v[:, 1] - (under + bust) / 2) < 0.12)]
    heights = np.linspace(under - 0.03, bust, 24)
    heights = [y for y in heights if (np.abs(beside[:, 1] - y) < 0.014).any()]
    depth = [beside[np.abs(beside[:, 1] - y) < 0.014, 2].max() for y in heights]

    def across(q):
        share = smoothstep(0.07, 0.024, np.abs(q[:, 0])) * smoothstep(bust, bust - 0.04, q[:, 1]) * (q[:, 2] > p.apex[2] - 0.14)
        out = q.copy()
        out[:, 2] += np.maximum(np.interp(q[:, 1], heights, depth) + 0.008 - q[:, 2], 0) * share
        return out

    s.v = across(s.v)
    for loop in s.loops:
        loop["p"] = across(loop["p"])
    # The bridge stands off the skin, so that one can look in behind it: the skin there has to stay.
    body = p.h.v[p.body_vertices]
    p.hidden[p.body_vertices[(np.abs(body[:, 0]) < 0.075) & (body[:, 1] > under - 0.02) & (body[:, 1] < bust + 0.02) & (body[:, 2] > p.apex[2] - 0.14)]] = False


def bodice(p):
    """The top: a high collar, a great open window over the middle of the chest and white cups between blue flanks, edged with gold."""
    under = p.y("under-0.045")
    apex = p.apex
    # The window is wide from the upper chest down over the inner half of each breast, and closes in a point below them. Its edge stays well inside the tips, so that the cups cover them however the body moves.
    v = p.v
    top, bust, bottom = p.y("neck-0.028"), p.y("bust"), p.y("bust-0.072")
    wide = min(abs(tip[0]) for tip in bust_tips(p)) - 0.027
    heights = [bottom, bottom + 0.018, bust - 0.032, bust, bust + 0.045, top - 0.04, top - 0.014, top]
    half = np.interp(v[:, 1], heights, [0, 0.032, wide * 0.84, wide, wide * 0.93, wide * 0.66, wide * 0.4, 0])
    hole = np.where((v[:, 2] > 0) & (v[:, 1] > bottom) & (v[:, 1] < top), half - np.abs(v[:, 0]), -0.05)
    body = p.torso([(0, "neck+0.012"), (40, "neck+0.012"), (70, "neck+0.0"), (76, "shoulder+0.005"), (72, "pit+0.035"), (84, "pit-0.02"), (100, "pit-0.03"), (125, "pit+0.02"), (128, "shoulder+0.02"), (120, "neck+0.0"), (180, "neck+0.015"), (180, under), (34, under), (0, under - 0.032)])
    neck = np.where((p.vw[:, p.sk.names.index("Neck")] > 0.2) & (v[:, 1] < p.y("neck+0.03")), v[:, 1] - p.y("neck+0.03"), 1.0)
    field = np.maximum(np.minimum(body, neck), hole)
    # A halter: from the sides of the neck straight down to below the arms, the shoulders stay bare.
    reach = np.interp(v[:, 1], [p.y("pit-0.02"), p.y("pit+0.03"), p.y("shoulder"), p.y("neck"), p.y("neck+0.05")], [0.25, 0.142, 0.108, 0.07, 0.07])
    field = np.maximum(field, np.where(v[:, 1] > p.y("pit-0.02"), np.abs(v[:, 0]) - reach, -1.0))
    arms = sum(p.vw[:, p.sk.names.index(f"{s}UpperArm")] for s in ("Left", "Right"))
    field = np.maximum(field, (arms - 0.3) * 0.12)
    fit = np.stack([np.clip(np.abs(p.angle) / 180, 0, 1), np.clip((v[:, 1] - under) / (p.y("neck+0.03") - under), 0, 1)], 1)
    d = Decal("aurelia_bodice", blue)
    edge = [(0.17, 0.0), (0.19, 0.2), (0.285, 0.40), (0.3, 0.52), (0.25, 0.64), (0.13, 0.76), (0.0, 0.8), (0, 0)]
    d.polygon(edge, white)
    d.line(edge[:6], gold, 0.012, metal=True)
    # The edge of the window is gold on its inner side as well, where the cords on it do not reach.
    rim = (np.abs(hole) < 0.008) & (v[:, 2] > 0) & (v[:, 1] > bottom) & (v[:, 1] < top)
    steps = np.linspace(bottom, top, 14)
    levels = [(rim & (np.abs(v[:, 1] - y) < 0.012)) for y in steps]
    foot = np.clip((bottom - 0.004 - under) / (p.y("neck+0.03") - under), 0, 1)
    d.line([(0, foot), *((fit[near, 0].mean(), fit[near, 1].mean()) for near in levels if near.any())], gold, 0.030, metal=True)
    s = p.shell(field, offset=0.0075, smooth=10, least=0.0045, fit=fit, material="cloth", decal=d.save(), span=0.3, contrast=0.5, wear=0.15)
    tuck(p, field, 0.007)
    edge = even_cups(p, s)
    finery.dome(s, p.apex)
    finery.sink(p, s, field)
    gore(p, s)
    cups = s
    # Below the breasts the cloth is stretched and does not fold.
    under_cups = cups.v[np.argmin(np.abs(cups.v[:, 0] - 0.05) + np.abs(cups.v[:, 1] - p.y("under+0.004")) - 0.2 * cups.v[:, 2])]
    soften(p, cups, under_cups, radius=0.045, rounds=14, hold=edge)
    p.trim(s, width=0.0105, thick=0.0085, material="gold", color=gold)
    # A stiff collar stands around the neck; it is closed at the throat and opens upward.
    path, out = g.around(p, p.y("neck+0.02"), 0.004, 96, p.limb_body("", "head"), center=p.spine(p.y("neck+0.02")))
    turn = np.radians(np.mod(np.degrees(np.arctan2(path[:, 0], path[:, 2])), 360))
    order = np.argsort(turn)
    rise = 0.056 * p.grown
    rows, outs = [], []
    for s in np.linspace(0, 1, 6):
        gap = math.radians(lerp(3, 25, s ** 0.8))
        a = np.linspace(gap, 2 * math.pi - gap, 48)
        ring, o = (np.stack([np.interp(a, turn[order], values[order, k], period=2 * math.pi) for k in range(3)], 1) for values in (path, out))
        rows.append(ring + o * (0.006 + 0.014 * s ** 1.5) + np.array([0, rise * (s - 0.35), 0]))
        outs.append(o)
    hold = np.tile(p.only("Neck") * 0.8 + p.only("UpperChest") * 0.2, (6 * 48, 1))
    for depth, flip in ((0.0, False), (-0.005, True)):
        grid = np.stack([r + o * depth for r, o in zip(rows, outs)])
        c = Piece(grid.reshape(-1, 3), surface.grid_faces(6, 48), hold, None, None, material="cloth", color=blue)
        if ((c.normals() * np.concatenate(outs)).sum() < 0) != flip:
            c.flip()
        p.add(c)
    line = np.concatenate([[r[0] for r in rows[:-1]], rows[-1], [r[-1] for r in rows[-2::-1]]])
    ups = np.concatenate([[o[0] for o in outs[:-1]], outs[-1], [o[-1] for o in outs[-2::-1]]])
    p.add(sweep(line, surface.circle(6, 0.0052), ups, weights=hold[: len(line)], material="gold", color=gold))
    for y in ("neck-0.03", "under-0.01"):
        q = np.array([0, p.y(y), 0.0])
        cloth = cups.v[(np.abs(cups.v[:, 0]) < 0.02) & (np.abs(cups.v[:, 1] - q[1]) < 0.012) & (cups.v[:, 2] > 0), 2]
        q[2] = max(p.body.outer((0, q[1], 0), (0, 0, 1)) + 0.008, cloth.max(initial=0) + 0.004)
        p.place(g.gem(0.011, 0.007, 4, 1.4, material="gold", color=gold), q, out=(0, 0, 1), snap=False)


def skirt(p):
    """Belt, briefs and the long panels in front and behind."""
    top = lambda a: p.y("hip+0.075") - 0.045 * np.cos(np.radians(a)) ** 3 * (np.abs(a) < 90) + 0.012 * smoothstep(60, 100, np.abs(a))
    thong(p, top, small_cloth("aurelia_thong", blue, white, gold, patterned=lambda d: d.sun((0.5, 0.74), 0.15, gold)), dict(material="gold", color=gold), material="cloth", contrast=0.6)
    b = g.belt(p, top, width=0.05, thick=0.008, lift=0.004, count=96, snug=True, material="gold", color="#a8742a", wear=0.5)
    finery.scrolls(p, b.path, b.out, b.up, b.path_w, 0.0175, 12, 0.0030, skip=0.056, material="gold", color=gold, wear=0.5)
    for edge in (-1, 1):
        ring = b.path + b.up * 0.024 * edge
        p.add(sweep(ring, surface.circle(6, 0.0058), b.out, closed=True, weights=b.path_w, material="gold", color=gold))
    front = b.path[np.argmax(b.path[:, 2])]
    for piece in (g.disc(0.052, 0.018, sides=32, material="gold", color=gold), g.gem(0.024, 0.026, 12, material="gold", color="#e8b850")):
        p.place(piece, front, out=(0, 0.05, 1), snap=False, w=p.only("Hips"))
    d = Decal("aurelia_panel", blue, 512, 1024)
    for s in (0, 1):
        x = lambda q: q if s == 0 else 1 - q
        d.polygon([(x(0), 0), (x(0.17), 0), (x(0.15), 1), (x(0), 1)], white)
        d.line([(x(0.17), 0), (x(0.15), 1)], gold, 0.034, metal=True)
    d.border(gold, 0.045, sides="lrb")
    path = (b.path - np.array([0, 0.022, 0]) - b.around * 0.006, b.around)
    picture = d.save()
    hem = lambda u: 0.05 * np.sin(u * math.pi) * -1 + 0.03 * np.sin(u * 9)
    g.panel(p, "Front", (-41, 41), None, 0.78 * p.grown, flare=1.85, columns=31, rows=22, chains=4, joints=5, folds=2.6, fold_depth=0.026, path=path, hem=hem, clear=lambda v: lerp(0.016, 0.052, smoothstep(0.08, 0.24, v)), seed=1, material="cloth", decal=picture, contrast=0.45, sways=True)
    g.panel(p, "Back", (126, 234), None, 0.79 * p.grown, flare=1.7, columns=35, rows=22, chains=4, joints=5, folds=3.2, fold_depth=0.028, path=path, hem=hem, seed=2, material="cloth", decal=picture, contrast=0.45, sways=True)


def boots(p):
    """Glossy brown boots over the knee, with wide turned down cuffs and heels."""
    g.boots(p, top=1.42, offset=0.007, rows=44, columns=28, wrinkle=0.009, color=brown, material="gloss", sole=0.012, heel=0.085, heel_size=0.026, heel_tip=0.45, point=0.55, sole_color="#24140c")
    for side, _ in g.sides:
        g.fold_over(p, side, "UpperLeg", 0.50, 0.125, flare=0.006, offset=0.0105, wave=0.002, dip=0.03, rows=8, hug=0.85, material="gloss", color="#452617")
        g.cuff_ring(p, side, "LowerLeg", 0.06, width=0.016, thick=0.006, lift=0.010, material="gloss", color="#472818")


def metal(p):
    """Circlet, shoulder plate and bracers."""
    for side, _ in g.sides:
        g.bracer(p, side, 0.36, 0.92, offset=0.008, flare=0.012, trim=dict(width=0.012, thick=0.013, material="gold", color=gold), material="gold", color="#a8742a", wear=0.5)
        for t in (0.53, 0.75):
            finery.scrolls(p, *finery.ring(p, side, t, 0.0085), 0.0185, 4, 0.0028, material="gold", color=gold, wear=0.5)
    pauldron(p)
    # The circlet crosses the forehead below the hairline and hides in the hair.
    eye = p.h.joint("joint-l-eye")
    y = eye[1] + 0.052 * p.grown
    path, out = g.around(p, lambda a: y + 0.012 * smoothstep(20, 120, np.abs(a)), 0.003, 64, p.limb_body("", "head"), center=(0, y, eye[2] - 0.09))
    p.add(sweep(path, surface.strap_profile(0.0085, 0.0045), out, closed=True, weights=np.tile(p.only("Head"), (64, 1)), material="gold", color=gold))
    front = path[np.argmax(path[:, 2])]
    p.place(g.gem(0.0105, 0.007, 4, 1.9, material="gold", color="#e8bc58"), front, out=(0, 0.15, 1), lift=0.003, snap=False, w=p.only("Head"))


def pauldron(p):
    """Three small overlapping plates on the left shoulder, shaped from the arm they lie on."""
    shoulder = p.joint["LeftUpperArm"]
    along = unit(p.joint["LeftLowerArm"] - shoulder)
    up = unit(np.array([0.0, 1.0, 0.0]) - along * along[1])
    v = p.v
    reach = (v - shoulder) @ along
    off = v - shoulder - reach[:, None] * along
    turn = np.abs(np.arctan2(off[:, 2], off @ up))
    arm = sum(p.vw[:, p.sk.names.index(f"Left{b}")] for b in ("UpperArm", "Shoulder"))
    # Metal follows the skin only half way, so that it bends less than the arm does.
    rigid = p.only("LeftUpperArm") * 0.75 + p.only("LeftShoulder") * 0.25
    stiff = lambda w: (p.pad(np.atleast_2d(w)) + rigid) / 2
    for low, high, around, lift in ((-0.036, 0.058, 1.75, 0.0135), (0.038, 0.082, 1.55, 0.01), (0.064, 0.102, 1.35, 0.0068)):
        # The lower edge comes down to a soft point over the middle of the arm.
        end = high - 0.012 * (turn / around) ** 2
        field = np.maximum(np.maximum(low - reach, reach - end), (turn - around) * 0.055)
        field = np.maximum.reduce([field, (0.4 - arm) * 0.05, 0.11 - v[:, 0]])
        s = p.shell(field, offset=lift, smooth=24, least=lift * 0.8, hide=False, upright=True, material="steel", color=silver)
        s.w = stiff(s.w)
        for loop in s.loops:
            loop["w"] = stiff(loop["w"])
        p.trim(s, width=0.0065, thick=0.006, material="gold", color=gold)
    spot = shoulder + along * 0.004 + np.array([0.0, 0.01, 0.08])
    p.place(g.stud(0.009, 0.007, sides=12, material="gold", color=gold), spot, out=(0.2, 0.3, 1), lift=0.0135, w=stiff(p.body.nearest(spot[None])[2])[0])


def banner(p):
    """The spear with the banner of the sun, in her right hand. The cloth hangs on bones of its own."""
    low, high = -1.14, 0.9
    s = np.linspace(low, high, 12)
    pieces = [sweep(np.stack([s * 0, s, s * 0], 1), surface.circle(10, 0.0135), (1, 0, 0), material="wood", color="#6a4326")]
    head = [(0, 0.30), (0.034, 0.10), (0.022, 0.045), (0.012, 0.0), (-0.012, 0.0), (-0.022, 0.045), (-0.034, 0.10)]
    pieces.append(g.turned(surface.blade(head, 0.022, 0.018, material="steel", color=silver)).moved(offset=(0, high + 0.03, 0)))
    pieces.append(surface.lathe([(0.0135, -0.06), (0.022, -0.05), (0.018, -0.03), (0.024, 0.0), (0.019, 0.02), (0.014, 0.06)], 14, material="gold", color=gold).moved(offset=(0, high, 0)))
    pieces.append(surface.lathe([(0.0, -0.05), (0.012, -0.03), (0.017, 0.0), (0.0145, 0.05)], 12, material="gold", color=gold).moved(offset=(0, low, 0)))
    for y in (high - 0.075, high - 0.72):
        pieces.append(surface.lathe([(0.0135, -0.018), (0.02, -0.014), (0.02, 0.014), (0.0135, 0.018)], 14, material="gold", color=gold).moved(offset=(0, y, 0)))
    g.hold(p, pieces)
    d = Decal("aurelia_banner", blue, 1024, 1024)
    d.border(gold, 0.035)
    d.sun((0.5, 0.52), 0.33)
    tall, long, columns, rows = 0.60, 0.98, 26, 13
    u, v = np.linspace(0, 1, columns), np.linspace(0, 1, rows)
    U, V = np.meshgrid(u, v)
    # The cloth leaves the pole straight and then hangs, its lower corner drawn out to a long tail.
    angle = np.radians(12 + 58 * u ** 1.3)
    step = long / (columns - 1)
    far = np.concatenate([[0], np.cumsum(np.cos(angle[1:]) * step)])
    drop = np.concatenate([[0], np.cumsum(np.sin(angle[1:]) * step)])
    reach = 1 - 0.34 * smoothstep(0.35, 1.0, U) * V
    X = np.interp(U * reach, u, far)
    Y = np.interp(U * reach, u, drop) + tall * (1 - V) * (1 - 0.3 * U)
    wave = 0.055 * np.sin(U * 8.5 + (1 - V) * 2.2) * U ** 0.6 + 0.02 * np.sin(V * 9 + U * 4) * U
    # In the space of the weapon bone Y runs along the pole; the cloth flies to the outside.
    grid = np.stack([-(X + 0.012), high - 0.1 - Y, wave], -1)
    joints = 5
    names = []
    i = p.sk.names.index("WeaponR")
    r = p.sk.shaped_rotation(i)
    for row in range(2):
        last = "WeaponR"
        for j in range(joints):
            q = grid[int((row + 0.5) / 2 * (rows - 1)), int(j / joints * (columns - 1))]
            bone = f"Cloth_Banner_{row}_{j}"
            p.sk.add(bone, last, q @ r.T + p.sk.shaped[i])
            last = bone
            names.append(p.sk.names.index(bone))
    w = np.zeros((rows * columns, len(p.sk.names)))
    uu, vv = U.reshape(-1), V.reshape(-1)
    js = uu * joints - 0.5
    j0 = np.floor(js).astype(int)
    share_row = smoothstep(0.25, 0.75, vv)
    for row, sr in ((0, 1 - share_row), (1, share_row)):
        for j, sj in ((j0, 1 - (js - j0)), (j0 + 1, js - j0)):
            index = np.where(j < 0, i, np.array(names)[np.clip(row * joints + np.clip(j, 0, joints - 1), 0, len(names) - 1)])
            np.add.at(w, (np.arange(len(uu)), index), sr * sj)
    q = grid.reshape(-1, 3)
    cloth = Piece(q @ r.T + p.sk.shaped[i], surface.grid_faces(rows, columns), w, surface.grid_uv(rows, columns) * (long, tall), np.stack([uu, vv], 1), material="cloth", surface="Cloth", decal=d.save(), contrast=0.5)
    cloth.looks["held"] = True
    p.pieces.append(cloth)


beats = {"Strike": 1.2, "Cheer": (0.62, 1.12)}
# Expressions that belong to a clip: from, to (seconds), name, amount.
faces = {"Strike": ((0.5, 1.15, "Open", 0.9), (0.3, 1.7, "Anger", 0.5)), "Charm": ((0.3, 2.5, "Smile", 0.25), (1.0, 1.5, "Wink", 0.8)), "Greet": ((0.2, 1.8, "Smile", 0.15),), "Cheer": ((0.4, 1.8, "Open", 0.6), (0.4, 2.0, "Anger", 0.55))}


def acts(p, libraries):
    """How she moves: upright, calm and proud, the banner always in her right hand."""
    from act import Clips, Keys, breathe, change
    from moves import firm, respace, strut, wave, with_shaft

    c = Clips(p, libraries)
    who = firm(c.actor)
    rest = who.rest_pose()
    tall = who.tall
    butt = (1.14 + 0.05 - 0.004) / tall
    # The spear stands on the ground beside her, her left hand rests on the hip.
    stand = change(rest, hips=(0.022, -0.006, 0), turn=(-7, 0, -5), spine=(5, -4, 8), look=(3, -3, -3), shoulders=(3, 0),
                   left=dict(at=(0.136, 0.572, -0.022), pole=(1, 0.12, -0.45), fingers=(-0.42, -0.5, 0.76), thumb=(-0.75, 0.3, -0.45), grip=0.22, thumb_grip=0.4, on="hips"),
                   shaft=dict(at=(-0.215, butt, 0.095), along=(-0.015, 1, -0.01), edge=(0, 0, 1), on="world", right_pole=(-0.75, -0.75, -0.25)),
                   left_foot=dict(at=(0.092, 0.03), yaw=24), right_foot=dict(at=(-0.052, -0.012), yaw=-12))

    def idle(t, q):
        q = breathe(q, t, 5, 1.1, 0.6)
        a = wave(t, 5)
        look = q["look"]
        return change(q, look=(look[0] + 9 * wave(t, 5, 0.1) + 3 * wave(t, 5, 0.3, 2), look[1] + 1.5 * a, look[2] + 2 * wave(t, 5, 0.2)), turn=(-7 + 1.5 * a, 0, -5 - 0.8 * a))

    held = with_shaft(who)
    c.add("Idle", 5, stand, tune=with_shaft(who, idle))
    # Right hand ahead below the cloth, left hand at the back hip, the point toward the enemy.
    ready = change(rest, hips=(0, -0.045, 0.004), turn=(34, 5, 0), spine=(-4, 7, 0), look=(4, 2, 0),
                   shaft=dict(at=(-0.045, 0.628, 0.205), along=(-0.52, 0.52, 0.74), edge=(0, -0.8, 0.5), on="chest", left=-0.36, right_pole=(-0.8, -0.8, -0.1), left_pole=(0.8, -0.2, -0.9)),
                   left_foot=dict(at=(0.085, -0.115), yaw=58, pitch=5), right_foot=dict(at=(-0.06, 0.135), yaw=0))
    c.add("Ready", 2.4, ready, tune=with_shaft(who, lambda t, q: breathe(q, t, 2.4, 1.7, 0.7)))

    def carry(length, swing):
        # The spear leans on her shoulder and nods with each step.
        def more(t, q):
            k = q["shaft"]
            x, y, z = k["at"]
            return change(q, shaft=dict(at=(x, y + 0.004 * wave(t, length, 0.1, 2), z + swing * wave(t, length, 0.2, 2)), along=(k["along"][0] + 0.012 * wave(t, length), k["along"][1], k["along"][2] + 0.02 * wave(t, length, 0.3, 2))))
        return more

    walk = dict(hips=(0, 0, 0), turn=(0, 0, 0), spine=(0, -3, 0), look=(0, -2, 0), shaft=dict(at=(-0.125, 0.60, 0.115), along=(-0.13, 1, -0.24), edge=(0, 0.24, 1), on="chest", right_pole=(-0.7, -0.8, -0.3)), weapon_r=(0, 0, 0))
    c.add("Walk", 1.067, walk, base="Walk_Formal_Loop", base_time=lambda t: t * 1.3333 / 1.0667, tune=with_shaft(who, strut(1.0667, 7, 5, 5, 0.012, line=0.45, more=carry(1.0667, 0.004))))
    run = dict(hips=(0, 0, 0), turn=(0, -5, 0), spine=(0, -12, 0), look=(0, 0, 0), shaft=dict(at=(-0.165, 0.605, 0.11), along=(-0.16, 0.80, 0.55), edge=(0, -0.55, 0.8), on="chest", right_pole=(-0.6, -0.6, -0.9)), weapon_r=(0, 0, 0))
    c.add("Run", 0.7, run, base="Jog_Fwd_Loop", base_time=lambda t: t * 0.9333 / 0.7, tune=with_shaft(who, strut(0.7, 5, 3, 3, 0.006, line=0.6, more=carry(0.7, 0.012))))

    # The free hand leaves the hip and speaks along.
    from_hip = change(stand, left=respace(who, stand, "Left", "chest", grip=0.22, point=0.0))
    offer = change(from_hip, spine=(9, -1, 6), look=(6, 0, 5), left=dict(at=(0.175, 0.60, 0.175), pole=(0.8, -0.9, -0.3), fingers=(0.35, 0.05, 0.9), thumb=(0.9, 0.35, -0.3), grip=0.15))
    near = change(from_hip, spine=(2, -2, 5), look=(-4, -2, -5), left=dict(at=(0.115, 0.655, 0.165), pole=(0.8, -0.8, -0.2), fingers=(-0.55, 0.35, 0.6), thumb=(0.15, 0.95, -0.2), grip=0.3))
    wide = change(from_hip, spine=(14, -3, 7), look=(12, -3, 3), left=dict(at=(0.235, 0.63, 0.135), pole=(0.6, -1, -0.4), fingers=(0.6, 0.3, 0.7), thumb=(0.45, 0.75, -0.6), grip=0.1))
    count = change(from_hip, spine=(6, 1, 5), look=(2, 3, 7), left=dict(at=(0.14, 0.67, 0.18), pole=(0.8, -0.9, -0.2), fingers=(0.0, 0.8, 0.6), thumb=(-0.6, 0.5, -0.6), grip=0.75, point=1.0))
    offered = change(offer, left=dict(at=(0.185, 0.585, 0.18)))
    talk = Keys([(0, offer, "flow"), (0.7, offered, "flow"), (1.3, near, "flow"), (2.0, wide, "flow"), (2.7, change(wide, look=(-6, 0, -4)), "flow"), (3.4, count, "flow"), (3.75, change(count, left=dict(at=(0.14, 0.645, 0.195))), "flow"), (4.1, count, "flow"), (5, offer, "flow")], loop=True)
    c.add("Talk", 5, talk, tune=with_shaft(who, lambda t, q: breathe(q, t, 2.5, 0.7, 0.3)))

    raised = change(from_hip, hips=(0.018, -0.002, 0), spine=(8, -4, 3), look=(8, -5, 6), left=dict(at=(0.215, 0.855, 0.115), pole=(0.8, -0.9, -0.1), fingers=(0.05, 1, 0.12), thumb=(-1, 0.05, 0.1), grip=0.05))
    out = change(raised, left=dict(at=(0.255, 0.85, 0.105), fingers=(0.42, 0.9, 0.1)))
    nod = change(raised, spine=(6, 4, 4), look=(4, 9, 4), left=dict(at=(0.19, 0.80, 0.14), fingers=(0.0, 0.95, 0.3)))
    c.add("Greet", 2.1, Keys([(0, from_hip), (0.45, raised, "flow"), (0.68, out, "flow"), (0.9, change(raised, left=dict(fingers=(-0.2, 1, 0.12))), "flow"), (1.12, out, "flow"), (1.42, nod, "flow"), (2.1, from_hip)]), tune=held)

    # A hand to the heart, the head to one side, and a wink (which the game lays over it).
    heart = change(from_hip, hips=(0.03, -0.01, 0.004), turn=(-10, 2, -8), spine=(10, 0, 12), look=(2, 3, 11), shoulders=(6, 0),
                   left=dict(at=(0.092, 0.708, 0.122), pole=(0.9, -0.8, 0.1), fingers=(-0.94, 0.27, -0.06), thumb=(0.27, 0.92, 0.12), grip=0.12, thumb_grip=0.5))
    wink = change(heart, look=(-1, 5, 15), spine=(11, 1, 13), left=dict(at=(0.092, 0.705, 0.119)))
    give = change(from_hip, hips=(0.024, -0.006, 0.004), spine=(12, 2, 8), look=(5, 1, 6), left=dict(at=(0.165, 0.655, 0.215), pole=(0.8, -0.9, -0.1), fingers=(0.1, 0.25, 0.95), thumb=(0.9, 0.2, -0.2), grip=0.08))
    c.add("Charm", 2.9, Keys([(0, from_hip), (0.65, heart, "flow"), (1.05, wink), (1.55, change(wink, look=(0, 3, 13)), "flow"), (2.0, give, "flow"), (2.9, from_hip)]), tune=held)

    # The rallying cry: down and back, up with the whole body, then the foot of the spear into the ground.
    set_feet = dict(left_foot=dict(at=(0.085, -0.115), yaw=58, pitch=5), right_foot=dict(at=(-0.06, 0.135), yaw=0))
    gather = change(ready, hips=(0, -0.10, -0.012), turn=(48, 16, 0), spine=(14, 14, 0), look=(10, 12, 0),
                    shaft=dict(at=(-0.03, 0.575, 0.205), along=(-0.62, 0.02, 0.78), edge=(0, -1, 0), left=-0.36))
    free = lambda q: change({**q, "shaft": {k: v for k, v in q["shaft"].items() if not k.startswith("left")}}, left=respace(who, q, "Left", "chest"))
    ready_free, gather_free = free(ready), free(gather)
    high = change(ready_free, hips=(0, 0.006, 0.03), turn=(12, -5, 0), spine=(-8, -15, -5), look=(0, -20, 0), shoulders=(4, 16), left_foot=dict(pitch=28),
                  shaft=dict(at=(-0.185, 1.0, 0.09), along=(-0.05, 1, 0.06), edge=(0, -0.06, 1), right_pole=(-0.9, -0.5, 0.1)),
                  left=dict(at=(0.235, 0.60, 0.01), pole=(0.8, 0.1, -0.8), fingers=(0.25, -0.75, 0.55), thumb=(-0.2, 0.55, 0.8), grip=1.0))
    higher = change(high, hips=(0, 0.014, 0.034), spine=(-10, -18, -6), look=(-4, -23, 0), shaft=dict(at=(-0.185, 1.015, 0.085), along=(0.04, 1, 0.0)), left_foot=dict(pitch=34))
    lifted = change(high, shaft=dict(at=(-0.18, 1.02, 0.11), along=(-0.03, 1, 0.03)), left_foot=dict(pitch=30))
    plant = change(high, hips=(0, -0.085, 0.045), turn=(20, 14, 0), spine=(4, 12, 0), look=(0, -3, 0), shoulders=(0, 0),
                   left_foot=dict(pitch=24), left=dict(at=(0.215, 0.60, -0.06), pole=(0.8, 0.0, -0.8), fingers=(0.5, -0.8, 0.1), thumb=(-0.2, 0.0, 1), grip=0.1))
    world = lambda q, **more: change({**q, "shaft": {**q["shaft"], **more}})
    # Everything of this clip that the spear does is told in the world, so that its foot meets the ground and stays there.
    from moves import shaft_of
    as_world = lambda q: {**q, "shaft": {**shaft_of(who, q), "right_pole": q["shaft"]["right_pole"]}}
    poses = {k: as_world(q) for k, q in dict(ready=ready_free, gather=gather_free, high=high, higher=higher, lifted=lifted).items()}
    swing = change(poses["high"], hips=(0, -0.04, 0.01), turn=(28, 6, 0), spine=(2, -2, -2), look=(4, -6, 0), left_foot=dict(pitch=14), shaft=dict(at=(-0.17, 0.74, 0.15), along=(-0.25, 0.9, 0.3), edge=(0.05, -0.3, 0.95), right_pole=(-0.8, -0.7, -0.2)))
    stuck = dict(at=(-0.105, butt - 0.012, 0.265), along=(-0.03, 1, 0.02), edge=(0, 0, 1), on="world", right_pole=(-0.8, -0.7, -0.1))
    plant = change({**plant, "shaft": stuck})
    settle = change(plant, hips=(0, -0.055, 0.035), turn=(16, 6, 0), spine=(0, 0, 0), look=(4, -4, 0))
    keys = [(0, poses["ready"]), (0.32, poses["gather"], "flow"), (0.40, change(poses["gather"], hips=(0, -0.106, -0.012)), "flow"), (0.51, swing, "flow"), (0.62, poses["high"], "flow"), (0.78, poses["higher"], "flow"), (0.98, poses["lifted"], "flow"), (1.2, plant, "snap"), (1.34, change(plant, hips=(0, -0.09, 0.045), spine=(4, 14, 0))), (1.75, settle, "flow"), (2.3, poses["ready"])]
    c.add("Strike", 2.3, Keys(keys), tune=held)

    # Twice the banner goes up, her fist with it.
    up = change(from_hip, hips=(0.0, 0.008, 0.006), turn=(-4, -3, 0), spine=(4, -12, 2), look=(0, -14, 0), shoulders=(10, 14), shaft=dict(at=(-0.20, 0.99, 0.10), along=(-0.10, 1, 0.02), right_pole=(-1, -0.2, -0.2)),
                left=dict(at=(0.215, 0.90, 0.06), pole=(1, -0.3, 0.1), fingers=(-0.2, 0.9, 0.4), thumb=(-0.9, -0.1, -0.2), grip=1.0), left_foot=dict(pitch=16), right_foot=dict(pitch=16))
    dip = change(from_hip, hips=(0.0, -0.045, 0.0), spine=(4, 7, 2), look=(0, 0, 0), shaft=dict(at=(-0.205, 0.74, 0.125), along=(-0.04, 1, 0.04)), left=dict(at=(0.19, 0.68, 0.14), pole=(0.9, -0.8, -0.1), fingers=(-0.1, 0.8, 0.6), thumb=(-0.9, 0.1, 0.0), grip=1.0))
    c.add("Cheer", 2.2, Keys([(0, from_hip), (0.34, dip, "flow"), (0.62, up, "flow"), (0.86, dip, "flow"), (1.12, change(up, look=(8, -14, 3), shaft=dict(along=(0.04, 1, -0.02))), "flow"), (1.45, change(up, hips=(0.0, 0.0, 0.0), look=(10, -10, 4), left_foot=dict(pitch=0), right_foot=dict(pitch=0)), "flow"), (2.2, from_hip)]), tune=held)
    p.clips = c
