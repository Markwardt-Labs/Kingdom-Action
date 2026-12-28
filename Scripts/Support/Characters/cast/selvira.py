"""Selvira, the sorceress: a mass of black curls, a flared collar, a violet and black bodice worked in gold, thigh boots and a staff with a glowing crystal."""
import math

import numpy as np

import finery
import garments as g
import surface
import tresses
from cast.aurelia import briefs, woman
from decals import Decal
from fitting import tuck
from surface import catmull, lerp, smoothstep, sweep, unit

black, violet, gold, pale = "#1d1820", "#6a2590", "#d6a03c", "#e2b252"


def make(source, aim):
    p = woman(source, aim, "selvira",
              dict(cup=1.0, weight=0.52, muscle=0.55, height=0.6, details={
                  "torso/torso-scale-horiz": 0.1, "hip/hip-scale-horiz": 0.45, "torso/measure-hips-circ": 0.35, "legs/measure-thigh-circ": 0.4, "torso/measure-waist-circ": -0.25,
                  "eyes/eye-scale": 0.95, "eyes/eye-height2": 0.1, "eyes/eye-corner2": 0.45, "nose/nose-scale-horiz": -0.25, "nose/nose-point": 0.1, "nose/nose-volume": -0.25, "mouth/mouth-lowerlip-volume": 1.0, "mouth/mouth-upperlip-volume": 1.0, "mouth/mouth-scale-horiz": 0.25, "mouth/mouth-cupidsbow": 0.4,
                  "chin/chin-width": -0.35, "chin/chin-height": 0.0, "cheek/cheek-bones": 0.7, "cheek/cheek-volume": 0.1, "head/head-oval": 0.4, "forehead/forehead-scale-vert": -0.3, "eyebrows/eyebrows-angle": 0.7}),
              dict(skin="#d59466", brow=None, layers=[finery.brow("#1a1110", 0.10), finery.bare_thighs()], lips="#a8141f", lips_amount=1.0, lips_rough=0.22, blush=0.4, eyeshadow="#5a2a4a", eyeshadow_amount=0.62, socket=0.2, liner=1.0, liner_color="#120a0c", lower_liner=0.65, nails="#8e1626"),
              eyes="#5a3018", heel=0.1, sole=0.014, tall=1.73, mood={"Smirk": 0.4, "Smile": 0.2, "Blink": 0.16})
    p.own_expressions = {"Wink": {"eye-right-closure": 1.12, "mouth-corner-puller": 0.6}, "Haughty": {"eye-left-slit": 0.35, "eye-right-slit": 0.35, "eyebrows-left-up": 0.7, "eyebrows-right-up": 0.35, "mouth-corner-puller": 0.35}}
    p.eye_bones()
    p.weapon_bones()
    bodice(p)
    collar(p)
    skirt(p)
    boots(p)
    arms(p)
    for s in (1, -1):
        finery.drop(p, s, "#6212a8", "#b050f0", gold=gold, size=1.15, glow=True)
    mane(p)
    staff(p)
    return p


def bodice(p):
    """Open in a plunge that ends in a point, violet over the bust and black at sides and shoulders."""
    v = p.v
    low = lambda y=0.0: p.y("under-0.05") + y
    a = np.abs(p.angle)
    body = p.torso([(0, "neck-0.02"), (55, "neck-0.002"), (84, "shoulder+0.03"), (82, "pit+0.035"), (87, "pit-0.02"), (100, "pit-0.03"), (124, "pit+0.02"), (127, "shoulder+0.026"), (118, "neck-0.004"), (180, "neck+0.002"), (180, "under-0.1"), (0, "under-0.1")])
    hem = low() - 0.016 * np.exp(-(a / 13) ** 2) + 0.012 * smoothstep(40, 110, a)
    body = np.maximum(body, hem - v[:, 1])
    ys = [low(0.002), p.y("under+0.01"), p.y("bust"), p.y("pit+0.01"), p.y("shoulder"), p.y("neck")]
    half = np.interp(v[:, 1], ys, [0.0, 0.031, 0.056, 0.089, 0.107, 0.100])
    front = v[:, 2] > p.spine(p.y("bust"))[2] - 0.0
    plunge = np.where(front & (v[:, 1] > ys[0]), half - np.abs(v[:, 0]), -0.05)
    arms = sum(p.vw[:, p.sk.names.index(f"{s}UpperArm")] for s in ("Left", "Right"))
    reach = np.interp(v[:, 1], [p.y("pit"), p.y("pit+0.03"), p.y("shoulder")], [0.25, 0.165, 0.168])
    field = np.maximum(np.maximum(body, plunge), np.maximum((arms - 0.42) * 0.12, np.abs(v[:, 0]) - reach))
    top = p.y("neck+0.01")
    fit = np.stack([a / 180, np.clip((v[:, 1] - low(-0.02)) / (top - low(-0.02)), 0, 1)], 1)
    d = Decal("selvira_bodice", black, 2048, 1024)
    at = lambda angle, y: (angle / 180, (p.y(y) - low(-0.02)) / (top - low(-0.02)))
    cup = [at(-5, "under-0.08"), at(14, "under-0.048"), at(24, "under-0.022"), at(40, "under-0.004"), at(54, "under+0.022"), at(62, "bust-0.02"), at(64, "bust+0.03"), at(60, "bust+0.06"), at(50, "bust+0.082"), at(30, "bust+0.088"), at(-5, "bust+0.088")]
    d.polygon(cup, "#5e1f74")
    d.line(cup[1:-1], gold, 0.017, metal=True)
    for angle, y, size, turn, way in ((30, "under-0.03", 0.085, 1, 200), (47, "under-0.022", 0.105, -1, 20), (66, "under-0.016", 0.115, 1, 180), (72, "under+0.03", 0.085, -1, 60), (86, "under-0.022", 0.09, -1, 10), (70, "bust+0.05", 0.06, 1, 120), (104, "under-0.02", 0.085, 1, 180), (122, "under-0.022", 0.08, -1, 0), (140, "under-0.02", 0.08, 1, 180), (160, "under-0.022", 0.08, -1, 0)):
        d.scroll(at(angle, y), size, gold, turn=turn, angle=math.radians(way), width=0.0135)
    s = p.shell(field, offset=0.0065, smooth=10, least=0.004, fit=fit, material="gloss", decal=d.save(), rough=0.36, contrast=0.35, wear=0.2)
    tuck(p, field + 0.003, 0.008)
    finery.dome(s, p.apex)
    finery.sink(p, s, field)
    finery.piping(p, s, width=0.0125, thick=0.015, material="gold", color=gold)
    p.bodice = s


def collar(p):
    """Two tall wings that rise from the plunge over the shoulders and meet low behind the neck."""
    grow = p.grown
    chin = p.marks["chin"]
    base, tip = [], []
    for s in (1, -1):
        points = np.array([finery.ahead(p, 0.093, "pit+0.008"), finery.ahead(p, 0.106, "shoulder+0.0"), (0.106, p.y("neck-0.018"), 0.018), (0.088, p.y("neck+0.004"), -0.055), (0.045, p.y("neck+0.004"), -0.2)])
        line = catmull(points, 40)
        line, normal, weight = finery.on_skin(p, line, 0.010)
        tall = catmull(np.array([(0.250, chin + 0.036, 0.095), (0.196, chin + 0.012, 0.03), (0.148, chin - 0.016, -0.035), (0.10, chin - 0.055, -0.088), (0.045, p.y("neck+0.034"), -0.125)]) * (1, 1, 1), 40)
        rows = []
        for t in np.linspace(0, 1, 12):
            q = lerp(line, tall, t)
            out = unit((line - np.array([0, 0, -0.03])) * (1, 0, 1))
            # The wings are hollowed a little, and their front edge bends outward.
            q = q + out * (0.022 * math.sin(t * math.pi) * -1)
            q[:, 1] += 0.012 * math.sin(t * math.pi)
            rows.append(q)
        grid = np.array(rows) * (s, 1, 1)
        w = np.stack([lerp(weight, p.only("UpperChest")[: weight.shape[1]], smoothstep(0, 0.35, t)) for t in np.linspace(0, 1, 12)])
        if s < 0:
            w = mirror(w)
        look = dict(material="silk", color="#6b2596", contrast=0.6, wear=0.1, dirt=0.5)
        finery.sheet(p, grid, w.reshape(12 * 40, -1), ("from", (0.42 * s, chin, -0.25)), thick=0.005, front=look, back={**look, "color": "#4a1a68"}, rim=dict(material="gold", color=gold), rim_size=0.0058)


def mirror(w):
    import rig
    swap = [rig.index[n.replace("Left", "#").replace("Right", "Left").replace("#", "Right")] for n in rig.names]
    out = np.asarray(w).copy()
    out[..., : len(swap)] = out[..., swap]
    return out


def skirt(p):
    """The golden belt with its stone and the two pointed panels."""
    briefs(p, "#17131a", "hip+0.088", material="gloss", rough=0.4)
    top = lambda a: p.y("hip+0.08") - 0.05 * np.cos(np.radians(a)) ** 3 * (np.abs(a) < 90) + 0.014 * smoothstep(60, 100, np.abs(a))
    d = finery.filigree("selvira_belt", "#1b161c", gold, 2048, 256, size=0.26, step=0.8, line=0.06, seed=2)
    b = g.belt(p, top, width=0.052, thick=0.0085, lift=0.007, count=96, material="gloss", wear=0.6)
    belt_fit(b, d.save(), 3)
    for edge in (-1, 1):
        p.add(sweep(b.path + np.array([0, 0.0275 * edge, 0]), surface.circle(6, 0.0062), b.out, closed=True, weights=b.path_w, material="gold", color=gold))
    turn = np.degrees(np.arctan2(b.path[:, 0], b.path[:, 2]))
    # Golden leaves along the belt, thickest toward the stone.
    front = b.path[np.argmax(b.path[:, 2])]
    hips = p.only("Hips")
    for i, angle in enumerate(np.arange(-170, 181, 20)):
        if abs(angle) < 15:
            continue
        k = int(np.argmin(np.abs(turn - angle)))
        p.place(g.disc(0.0125, 0.007, rings=((1.0, 0.3), (0.75, 1.0), (0.45, 0.5), (0.0, 1.0)), sides=10, material="gold", color=pale), b.path[k], out=b.out[k], snap=False, w=b.path_w[k])
    frame = g.disc(0.040, 0.016, rings=((1.0, 0.45), (0.93, 1.0), (0.78, 0.9), (0.70, 0.5), (0.0, 0.5)), sides=32, material="gold", color=gold)
    frame.v[:, 1] *= 1.28
    p.place(frame, front, out=(0, 0.05, 1), snap=False, w=hips, lift=0.004)
    p.place(finery.stone(0.028, 0.02, 10, 1.3, "#5a0e96", "#c25cf2"), front, out=(0, 0.05, 1), snap=False, w=hips, lift=0.010)
    for a in np.radians(np.arange(0, 360, 30)):
        q = front + np.array([math.sin(a) * 0.041, math.cos(a) * 0.052, 0.008])
        p.place(g.stud(0.0075, 0.007, sides=8, material="gold", color=pale), q, out=(math.sin(a) * 0.5, math.cos(a) * 0.5, 1), snap=False, w=hips)
    d = Decal("selvira_panel", black, 512, 1024)
    d.border(violet, 0.18, metal=False, sides="lrb")
    d.border(gold, 0.065, sides="lrb")
    d.line([(0.18, 0.11), (0.18, 1)], gold, 0.012, metal=True).line([(0.82, 0.11), (0.82, 1)], gold, 0.012, metal=True)
    picture = d.save()
    path = (b.path - np.array([0, 0.018, 0]) - b.out * 0.011, b.out)
    look = dict(material="silk", decal=picture, contrast=0.4, rough=0.55)
    g.panel(p, "Front", (-31, 31), None, 0.37 * p.grown, flare=1.12, columns=21, rows=18, chains=2, joints=4, folds=1.5, fold_depth=0.008, path=path, hem=lambda u: 0.062 * np.abs(2 * u - 1), seed=1, **look)
    g.panel(p, "Back", (131, 229), None, 0.66 * p.grown, flare=1.35, columns=27, rows=22, chains=3, joints=5, folds=2.4, fold_depth=0.018, path=path, hem=lambda u: 0.055 * np.abs(2 * u - 1), seed=2, **look)


def belt_fit(piece, picture, times):
    """Lays a picture along a belt, repeated around it."""
    count = len(piece.path)
    columns = len(piece.v) // count
    u = np.repeat(np.arange(count) / count * times * 2, columns)
    # The picture runs forth and back, so that it has no seam.
    u = 1 - np.abs(u % 2 - 1)
    profile = np.array([0.02, 0.98, 0.98, 0.92, 0.08, 0.02])
    piece.fit = np.stack([u, np.tile(profile, count)], 1)
    piece.looks["decal"] = picture


def boots(p):
    """Glossy black boots far over the knee, with stiletto heels."""
    g.boots(p, top=1.47, offset=0.007, rows=50, columns=28, wrinkle=0.013, color="#1f1b21", material="gloss", rough=0.13, sole=0.010, heel=0.1, heel_size=0.019, heel_tip=0.4, point=0.8, sole_color="#0f0c10", wear=0.5, ridge=(2.6, 2.5, 2.8), folds=0.9, light=0.35)
    for side, _ in g.sides:
        g.cuff_ring(p, side, "UpperLeg", 0.532, width=0.024, thick=0.007, lift=0.0085, material="gloss", color="#262029", rough=0.16)


def arms(p):
    """Long black bracers with golden scrolls."""
    d = Decal("selvira_bracer", "#1a161c", 1024, 1024)
    for x in (0.0, 0.5, 1.0):
        for y, turn, size in ((0.2, 1, 0.15), (0.5, -1, 0.17), (0.8, 1, 0.15)):
            for way in (1, -1):
                d.scroll((x + 0.03 * way, y), size, gold, turn=turn * way, angle=math.radians(90 + 70 * way), width=0.017)
        d.line([(x, 0.05), (x + 0.05, 0.2), (x - 0.05, 0.5), (x + 0.05, 0.8), (x, 0.95)], gold, 0.018, metal=True)
    picture = d.save()
    for side, _ in g.sides:
        g.bracer(p, side, 0.16, 0.95, offset=0.008, flare=0.012, rows=14, trim=dict(width=0.011, thick=0.011, material="gold", color=gold), material="gloss", decal=picture, rough=0.2, wear=0.4)


def mane(p):
    """Black curls in a great mass around face and shoulders, down to the waist."""
    shoulder = p.joint["LeftUpperArm"]
    nape = np.array([0, p.y("neck+0.012"), -0.075])
    t = tresses.Tresses(p, "#1c1614", tip="#40302a", root="#0b0808", seed=8, cap=0.8, vary=0.12, line=((0, 25, 45, 60, 72, 80, 92, 105, 130, 180), (37, 36, 30, 19, 4, -10, 4, -14, -36, -42)),
                        obstacles=[(shoulder + (0.0, 0.0, 0.0), (0.105, 0.105, 0.115)), (nape, (0.13, 0.05, 0.085))])
    comb = tresses.parted(part=0.02, side=0.7, back=0.9, down=0.15)
    chin = p.marks["chin"]

    def behind(path):
        # At the height of the collar the hair lies behind its wings.
        q = path.copy()
        low = smoothstep(chin + 0.09, chin + 0.02, q[:, 1]) * smoothstep(0.07, 0.115, np.abs(q[:, 0]))
        q[:, 2] -= np.maximum(q[:, 2] + 0.045, 0) * low
        return tresses.even(q, 2)

    def settle():
        t.guides = [(behind(q), more) for q, more in t.guides]

    t.grown(58, 0.74, comb, lift=0.5, volume=0.052, gravity=0.34, front=34, layers=0.38, messy=0.25, spread=0.2)
    for s in (1, -1):
        for a, start, out, end in ((6, 70, 0.030, 0.60), (14, 56, 0.032, 0.5), (24, 47, 0.028, 0.42), (34, 40, 0.022, 0.32)):
            path = t.on_head([(s * a, start, 0.0), (s * (a + 14), start + 4, out), (s * (a + 38), start - 14, out * 1.5), (s * (a + 60), start - 42, out * 1.7), (s * (a + 76), start - 66, out * 1.7)])
            last = path[-1]
            path = np.concatenate([path, [last + (s * 0.025, -0.09, -0.04), last + (s * 0.045, -0.09 - end * 0.4, -0.07), last + (s * 0.06, -0.09 - end * 0.85, -0.07)]])
            t.guide(path, size=0.95, spread=0.032, start=0.4)
    settle()
    t.swing((180, 145, -145, 105, -105), joints=6, least=0.4)
    t.clumps(children=(1, 2, 0), widths=(0.078, 0.042, 0), wave=0.034, wave_length=0.16, sides=(5, 4, 3), segments=(26, 26, 1), taper=(0.25, 0.12), loose=0.015)
    # Over it single curls that wind and stand off.
    t.guides = []
    t.grown(48, 0.74, comb, lift=0.3, volume=0.058, gravity=0.34, front=30, layers=0.42, messy=0.35, spread=0.25)
    settle()
    t.curls(count=1, width=0.040, radius=0.022, pitch=0.125, sides=4, flat=0.55, vary=0.3, shades=(0.9, 1.35), least=0.0)
    # Some curls fall over the brow and in front of the ears.
    t.guides = []
    for s, a, start, end in ((1, 58, 24, 0.20), (-1, 58, 24, 0.24), (-1, 50, 32, 0.15), (1, 46, 36, 0.11)):
        path = t.on_head([(s * a, start, 0.0), (s * (a + 6), start - 12, 0.02), (s * (a + 10), start - 30, 0.024)])
        last = path[-1]
        t.guide(np.concatenate([path, [last + (s * 0.006, -0.06, 0.006), last + (s * 0.002, -0.06 - end * 0.5, 0.02), last + (s * -0.004, -0.06 - end, 0.03)]]))
    t.curls(count=1, width=0.024, radius=0.014, pitch=0.085, sides=4, flat=0.6, vary=0.2, shades=(0.9, 1.2))
    t.guides = []
    for a, points in ((6, ((-12, 50, 0.020), (-27, 40, 0.020), (-37, 24, 0.018), (-43, 10, 0.020))), (10, ((-6, 52, 0.026), (-22, 45, 0.026), (-34, 33, 0.022), (-46, 22, 0.024)))):
        t.guide(t.on_head([(a, 52, 0.0), *points]))
    t.curls(count=1, width=0.026, radius=0.008, pitch=0.09, sides=4, flat=0.5, vary=0.1, shades=(0.95, 1.1), least=0.002)
    t.add()


def staff(p):
    """A black rod as tall as she is, with golden thorns, a crown of horns and the crystal."""
    low, high = -1.14, 0.40
    s = np.linspace(low + 0.02, high, 14)
    pieces = [sweep(np.stack([s * 0, s, s * 0], 1), surface.circle(10, 0.0125), (1, 0, 0), material="gloss", color="#241d26", rough=0.25)]
    turned = lambda y, profile, sides=14: surface.lathe(profile, sides, material="gold", color=gold, wear=0.9).moved(offset=(0, y, 0))
    knot = [(0.0125, -0.075), (0.017, -0.06), (0.0155, -0.045), (0.022, -0.036), (0.0165, -0.026), (0.0195, 0.0), (0.0165, 0.026), (0.022, 0.036), (0.0155, 0.045), (0.017, 0.06), (0.0125, 0.075)]
    for y, size in ((-0.24, 1.0), (-0.62, 0.62), (high - 0.10, 0.7)):
        pieces.append(turned(y, [(r, h * size) for r, h in knot]))
        for way in (1, -1):
            for a in np.radians((0, 90, 180, 270)):
                pieces.append(thorn((math.sin(a) * 0.0155, y + 0.034 * size * way, math.cos(a) * 0.0155), (math.sin(a) * 0.5, way, math.cos(a) * 0.5), 0.05 * size, 0.0065))
    # The foot is wrought all over and ends in a spike.
    pieces.append(turned(low, [(0.0, -0.05), (0.006, -0.02), (0.012, 0.012), (0.019, 0.03), (0.013, 0.045), (0.0165, 0.07), (0.013, 0.095), (0.0175, 0.12), (0.013, 0.145), (0.0205, 0.165), (0.0145, 0.18), (0.0125, 0.20)]))
    for a in np.radians((0, 90, 180, 270)):
        pieces.append(thorn((math.sin(a) * 0.0145, low + 0.17, math.cos(a) * 0.0145), (math.sin(a) * 0.45, 1, math.cos(a) * 0.45), 0.055, 0.007))
    # The crown.
    pieces.append(turned(high, [(0.0125, -0.05), (0.02, -0.04), (0.021, -0.025), (0.0155, -0.012), (0.018, 0.015), (0.029, 0.03), (0.031, 0.045), (0.024, 0.055), (0.030, 0.08), (0.040, 0.10), (0.030, 0.112), (0.0, 0.112)], 18))
    for a in np.radians((0, 90, 180, 270)):
        d = np.array([math.sin(a), 0, math.cos(a)])
        main = abs(d[2]) > 0.5
        big = 1.0 if main else 0.66
        up = np.array([0, 1.0, 0])
        o = np.array([0, high, 0])
        horn = [o + d * 0.02 + up * 0.075, o + d * 0.055 * big + up * 0.082, o + d * 0.09 * big + up * 0.12, o + d * 0.092 * big + up * 0.175 * (0.6 + 0.4 * big), o + d * 0.066 * big + up * 0.225 * (0.6 + 0.4 * big)]
        pieces.append(sweep(catmull(horn, 14), surface.circle(7, 1.0, 0.8), np.cross(d, up), scale=np.interp(np.linspace(0, 1, 14), [0, 0.4, 1], [0.013, 0.0115, 0.0012]), material="gold", color=gold, wear=0.9))
        # A barb that turns down and out, and a leaf below it.
        pieces.append(sweep(catmull([o + d * 0.06 * big + up * 0.088, o + d * 0.10 * big + up * 0.092, o + d * 0.125 * big + up * 0.068, o + d * 0.118 * big + up * 0.045], 9), surface.circle(6, 1.0, 0.8), np.cross(d, up), scale=np.interp(np.linspace(0, 1, 9), [0, 0.4, 1], [0.010, 0.008, 0.001]), material="gold", color=gold, wear=0.9))
        pieces.append(sweep(catmull([o + d * 0.027 + up * 0.05, o + d * 0.05 * big + up * 0.035, o + d * 0.05 * big + up * 0.008, o + d * 0.034 * big + up * -0.008], 9), surface.circle(6, 1.0, 0.8), np.cross(d, up), scale=np.interp(np.linspace(0, 1, 9), [0, 0.4, 1], [0.010, 0.0075, 0.001]), material="gold", color=gold, wear=0.9))
        pieces.append(thorn(o + d * 0.026 + up * 0.10, d * 0.22 + up, 0.055, 0.011))
    g.hold(p, pieces)
    glow = [finery.crystal(0.205, 0.044, 6, 0.30, 0.42, bottom="#c070f8", top="#4c12b4").moved(offset=(0, high + 0.092, 0))]
    for i, a in enumerate(np.radians((30, 95, 160, 215, 280, 340))):
        lean = np.array([math.sin(a) * 0.34, 1, math.cos(a) * 0.34])
        turn = surface.frames(np.array([[0, 0, 0], lean, lean * 2.0]), (0, 0, 1))
        m = np.stack([turn[1][0], turn[0][0], turn[2][0]], 1)
        if np.linalg.det(m) < 0:
            m[:, 0] *= -1
        glow.append(finery.crystal((0.085, 0.065, 0.095, 0.07, 0.09, 0.06)[i], 0.0165, 5, 0.3, 0.45, bottom="#a050f0", top="#4a10ac").moved(m, (math.sin(a) * 0.022, high + 0.098, math.cos(a) * 0.022)))
    for piece in glow:
        piece.looks["held"] = True
    g.hold(p, glow, surface_name="Glow")


def thorn(start, way, length, radius):
    """A golden thorn that lies along the rod and stands off at its point."""
    start, way = np.asarray(start, float), unit(way)
    side = unit(way * (1, 0, 1)) if np.linalg.norm(way * (1, 0, 1)) > 1e-3 else np.array([1.0, 0, 0])
    line = catmull([start, start + way * length * 0.5 - side * length * 0.05, start + way * length + side * length * 0.04], 6)
    return sweep(line, surface.circle(5, 1.0, 0.7), np.cross(way, side), scale=np.interp(np.linspace(0, 1, 6), [0, 0.3, 1], [radius * 0.8, radius, radius * 0.08]), material="gold", color=gold, wear=0.9)


beats = {"Strike": (0.80, 1.14, 1.58), "Cheer": 0.62}
faces = {"Strike": ((0.6, 1.8, "Anger", 0.6), (0.7, 1.7, "Teeth", 0.35)), "Charm": ((0.4, 2.7, "Smirk", 0.7), (0.9, 2.5, "Haughty", 0.8), (1.75, 2.15, "Wink", 1.0)), "Greet": ((0.3, 1.7, "Haughty", 0.6), (0.2, 1.8, "Smirk", 0.5)), "Cheer": ((0.4, 1.7, "Open", 0.5), (0.3, 1.9, "Smile", 0.9))}


def acts(p, libraries):
    """How she moves: slow, tall and sure of herself, the staff in her right hand, the left one open as if it held fire."""
    from act import Clips, Keys, breathe, change
    from gestures import hand, rolled, step
    from moves import firm, respace, shaft_of, strut, wave, with_shaft

    c = Clips(p, libraries)
    who = firm(c.actor)
    rest = who.rest_pose()
    tall = who.tall
    butt = 1.186 / tall
    held = with_shaft(who)
    # The staff stands on the ground, in the raised left hand burns the violet fire.
    fire = hand("Left", (0.262, 0.752, 0.125), (0.78, 0.22, 0.6), (-0.1, 1, 0.1), (0.75, -1, -0.45), 0.2)
    stand = change(rest, hips=(-0.014, -0.022, 0), turn=(4, 0, 4), spine=(-4, -5, -6), look=(-5, -7, 6), shoulders=(2, 2), left=fire,
                   shaft=dict(at=(-0.262, butt, 0.085), along=(-0.02, 1, -0.01), edge=(0, 0, 1), on="world", right_pole=(-0.8, -0.8, -0.3)),
                   left_foot=dict(at=(0.128, 0.022), yaw=26, pitch=0), right_foot=dict(at=(-0.112, -0.008), yaw=-16, pitch=0))

    def idle(t, q):
        q = breathe(q, t, 5, 1.1, 0.8)
        x, y, z = q["left"]["at"]
        l = q["look"]
        return change(q, look=(l[0] + 11 * wave(t, 5, 0.05) + 4 * wave(t, 5, 0.3, 2), l[1] + 2 * wave(t, 5, 0.2), l[2] + 2.5 * wave(t, 5, 0.12)), turn=(4 + 2 * wave(t, 5), 0, 4 + 0.8 * wave(t, 5)),
                      left=dict(at=(x + 0.006 * wave(t, 5, 0.2, 2), y + 0.012 * wave(t, 5, 0, 2), z), grip=0.22 + 0.13 * wave(t, 5, 0.1, 3)))

    c.add("Idle", 5, stand, tune=with_shaft(who, idle))
    # The crystal is held toward the enemy, the free hand is drawn back and ready to throw.
    ready = change(rest, hips=(0, -0.05, -0.004), turn=(32, 4, 0), spine=(-6, 4, -2), look=(2, 0, 3), shoulders=(4, 0),
                   shaft=dict(at=(-0.150, 0.690, 0.225), along=(0.22, 0.80, 0.56), edge=(0, -0.56, 0.8), on="chest", right_pole=(-0.8, -0.9, -0.1)),
                   left=hand("Left", (0.262, 0.79, 0.045), (0.3, 0.75, 0.6), (-0.25, 0.4, 0.9), (0.9, -0.7, -0.5), 0.35),
                   left_foot=dict(at=(0.095, -0.12), yaw=56, pitch=6), right_foot=dict(at=(-0.06, 0.135), yaw=2))

    def ready_tune(t, q):
        q = breathe(q, t, 2.4, 1.6, 0.8)
        x, y, z = q["left"]["at"]
        k = q["shaft"]
        return change(q, left=dict(at=(x + 0.006 * wave(t, 2.4, 0.25), y + 0.01 * wave(t, 2.4), z), grip=0.35 + 0.1 * wave(t, 2.4, 0.3)), shaft=dict(along=(k["along"][0] + 0.03 * wave(t, 2.4, 0.25), k["along"][1], k["along"][2] + 0.02 * wave(t, 2.4))))

    c.add("Ready", 2.4, ready, tune=with_shaft(who, ready_tune))

    def carry(length, swing):
        def more(t, q):
            k = q["shaft"]
            x, y, z = k["at"]
            return change(q, shaft=dict(at=(x, y + 0.004 * wave(t, length, 0.1, 2), z + swing * wave(t, length, 0.2, 2)), along=(k["along"][0] + 0.012 * wave(t, length), k["along"][1], k["along"][2] + 0.02 * wave(t, length, 0.3, 2))))
        return more

    # She walks with one foot before the other, the staff leaning at her shoulder.
    walk = dict(hips=(0, 0, 0), turn=(0, -1, 0), spine=(0, -5, 0), look=(0, -5, 0), shaft=dict(at=(-0.198, 0.662, 0.115), along=(-0.03, 1, -0.20), edge=(0, 0.2, 1), on="chest", right_pole=(-0.8, -0.8, -0.3)), weapon_r=(0, 0, 0))
    c.add("Walk", 1.1, walk, base="Walk_Formal_Loop", base_time=lambda t: t * 1.3333 / 1.1, tune=with_shaft(who, strut(1.1, 9, 6, 6, 0.014, line=0.35, more=carry(1.1, 0.004))))
    run = dict(hips=(0, 0, 0), turn=(0, -5, 0), spine=(0, -12, 0), look=(0, 0, 0), shaft=dict(at=(-0.18, 0.61, 0.10), along=(-0.16, 0.72, 0.62), edge=(0, -0.62, 0.72), on="chest", right_pole=(-0.6, -0.6, -0.9)), weapon_r=(0, 0, 0))
    c.add("Run", 0.7, run, base="Jog_Fwd_Loop", base_time=lambda t: t * 0.9333 / 0.7, tune=with_shaft(who, strut(0.7, 6, 3, 3, 0.006, line=0.6, more=carry(0.7, 0.012))))

    left = lambda at, fingers, palm, pole=(0.8, -0.9, -0.3), grip=0.15, **k: hand("Left", at, fingers, palm, pole, grip, **k)
    bored = change(stand, spine=(0, -4, -5), look=(4, -6, 4), left=left((0.235, 0.685, 0.155), (0.75, 0.0, 0.65), (0.1, 1, 0.0)))
    lifted = change(bored, look=(-3, -8, 7), left=left((0.215, 0.735, 0.165), (0.25, 0.85, 0.45), (-0.5, 0.1, 0.85), grip=0.3))
    brushed = change(bored, spine=(6, -4, -4), look=(10, -4, 0), left=left((0.275, 0.70, 0.115), (0.92, 0.1, 0.35), (-0.1, -0.5, 0.85), grip=0.1))
    told = change(bored, spine=(-6, -2, -6), look=(-8, -3, 8), left=left((0.13, 0.715, 0.17), (-0.25, 0.85, 0.45), (-0.8, -0.1, 0.5), grip=0.8, point=1.0))
    heart = change(bored, spine=(-2, -7, -5), look=(0, -9, 5), left=left((0.115, 0.70, 0.128), (-0.9, 0.3, -0.05), (0, 0.1, -1), grip=0.15))
    c.add("Talk", 5.4, Keys([(0, bored, "flow"), (0.7, lifted, "flow"), (1.25, change(lifted, look=(2, -6, 5)), "flow"), (1.8, brushed, "flow"), (2.4, change(brushed, look=(4, -6, 4)), "flow"), (3.05, told, "flow"), (3.35, change(told, left=dict(at=(0.135, 0.69, 0.185))), "flow"), (3.65, told, "flow"), (4.4, heart, "flow"), (5.4, bored, "flow")], loop=True),
          tune=with_shaft(who, lambda t, q: breathe(q, t, 2.7, 0.7, 0.4)))

    # A hand to the chest, then it is offered as if to be kissed, with the smallest of nods.
    offer = change(stand, spine=(8, -2, -4), look=(-2, -4, 9), left=left((0.165, 0.70, 0.245), (0.12, -0.12, 1), (0, -1, -0.1), (0.9, -0.5, -0.2), grip=0.28))
    c.add("Greet", 2.2, Keys([(0, stand), (0.5, change(heart, spine=(-4, -3, -6), look=(-6, 2, 7)), "flow"), (0.95, offer, "flow"), (1.35, change(offer, look=(0, 3, 9), left=dict(at=(0.165, 0.71, 0.245))), "flow"), (2.2, stand)]), tune=held)

    # She turns her shoulder, looks back over it with a slow smile and crooks a finger.
    away = change(stand, hips=(-0.022, -0.016, 0.002), turn=(-30, 0, 6), spine=(-22, -5, -5), look=(2, -2, -9), shoulders=(8, 2),
                  left=dict(hand("Left", (0.205, 0.80, 0.25), (0.08, 0.75, 0.65), (-0.15, 0.62, -0.75), (0.7, -1, 0.1), 0.85, on="world"), point=0.95), left_foot=dict(yaw=12, pitch=10), right_foot=dict(yaw=-22))
    crook = change(away, look=(3, 0, -12), left=dict(point=0.1, at=(0.205, 0.80, 0.235)))
    c.add("Charm", 3.2, Keys([(0, {**stand, "left": respace(who, stand, "Left", "world", point=0.0)}), (0.75, change(away, look=(-34, -6, 0)), "flow"), (1.15, away, "flow"), (1.45, crook, "flow"), (1.75, away, "flow"), (2.05, crook, "flow"), (2.4, change(away, look=(3, -3, -11)), "flow"), (3.2, {**stand, "left": respace(who, stand, "Left", "world", point=0.0)})]), tune=held)

    # The staff goes up and gathers light, then come three bolts: from the staff, from the hand, and from both with a step. The staff aims in the world here.
    aim = lambda at, along, edge, pole: dict(at=at, along=along, edge=edge, on="world", right_pole=pole)
    begin = {**ready, "shaft": {**shaft_of(who, ready), "right_pole": ready["shaft"]["right_pole"]}}
    raise_ = change(begin, hips=(0, -0.035, -0.04), turn=(34, -5, 0), spine=(2, -11, -4), look=(-2, -10, 0), shoulders=(4, 12),
                    shaft=aim((-0.160, 0.935, 0.135), (0.05, 1, 0.04), (0, -0.04, 1), (-0.95, -0.6, 0.2)), left=left((0.155, 0.90, 0.13), (0.0, 0.95, 0.3), (-0.9, -0.1, 0.3), (0.9, -0.5, 0.1), 0.3), left_foot=dict(pitch=0))
    full = change(raise_, hips=(0, -0.03, -0.045), look=(-2, -16, 0), shaft=dict(at=(-0.155, 0.955, 0.12), along=(0.04, 1, -0.06)), left=dict(grip=0.5))
    first = change(begin, hips=(0, -0.075, 0.03), turn=(12, 9, 0), spine=(14, 9, 2), look=(0, 0, 0), shoulders=(0, 10),
                   shaft=aim((-0.165, 0.700, 0.325), (0.07, 0.15, 0.98), (0, -0.98, 0.16), (-0.9, -0.8, 0)), left=left((0.265, 0.70, -0.08), (0.6, 0.05, -0.6), (0.6, 0.1, 0.6), (0.8, 0.1, -0.9), 0.35), left_foot=dict(pitch=22))
    # The free hand has gone back, now it sweeps ahead with the palm open.
    between = change(first, turn=(6, 6, 0), spine=(4, 3, 0), shaft=aim((-0.185, 0.735, 0.255), (-0.12, 0.70, 0.68), (0, -0.7, 0.7), (-0.9, -0.8, -0.1)), left=left((0.262, 0.80, 0.02), (0.45, 0.75, 0.0), (-0.1, 0.0, 0.9), (0.9, 0.0, -0.7), 0.45))
    second = change(first, hips=(0, -0.065, 0.02), turn=(-14, 6, 0), spine=(-26, 4, 0), look=(0, 0, 0), shoulders=(10, 0), shaft=aim((-0.262, 0.68, 0.03), (-0.22, 0.95, 0.12), (0, -0.12, 0.95), (-0.9, -0.6, -0.5)),
                    left=left((0.115, 0.80, 0.325), (0.05, 0.5, 0.85), (0.0, -0.45, 0.9), (0.9, -0.5, 0.1), 0.05), left_foot=dict(pitch=30))
    after = change(second, spine=(-30, 5, 0), left=left((0.035, 0.775, 0.325), (-0.45, 0.4, 0.75), (-0.4, -0.45, 0.75), (0.9, -0.4, 0.1), 0.1))
    wind = change(second, hips=(0, -0.03, -0.03), turn=(44, -4, 0), spine=(16, -8, -4), look=(0, -4, 0), shoulders=(4, 14),
                  shaft=aim((-0.185, 0.945, -0.02), (-0.08, 0.86, -0.50), (0, 0.5, 0.86), (-1, -0.3, -0.2)), left=left((0.15, 0.80, 0.27), (0.1, 0.6, 0.8), (0, -0.5, 0.85), (0.9, -0.6, 0), 0.1), left_foot=dict(pitch=0))
    third = change(first, hips=(0, -0.125, 0.085), turn=(4, 14, 0), spine=(12, 13, 2), look=(0, -2, 0), shoulders=(0, 12),
                   shaft=aim((-0.145, 0.665, 0.405), (0.07, 0.08, 1.0), (0, -1, 0.1), (-0.9, -0.7, 0)), left=left((0.285, 0.77, -0.10), (0.75, 0.2, -0.55), (0.55, -0.2, 0.6), (0.7, 0.0, -0.9), 0.15), left_foot=dict(pitch=36), right_foot=dict(at=(-0.06, 0.215)))
    hold = change(third, hips=(0, -0.13, 0.09), spine=(12, 15, 2), shaft=dict(at=(-0.145, 0.655, 0.41), along=(0.07, 0.03, 1.0)))
    back = change(begin, hips=(0, -0.06, 0.01))

    def strike(t, q):
        # The right foot steps out for the last bolt and comes back at the end.
        a, lift_a = step(t, 1.36, 1.56, 0.035)
        b, lift_b = step(t, 1.98, 2.3, 0.03)
        return change(q, right_foot=dict(at=(-0.06, 0.135 + 0.08 * (a - b)), lift=lift_a + lift_b, pitch=0))

    keys = [(0, begin), (0.40, raise_, "flow"), (0.60, full, "flow"), (0.80, first, "snap"), (0.90, change(first, spine=(16, 11, 2))), (1.0, between, "flow"), (1.14, second, "snap"), (1.24, after, "flow"), (1.42, wind, "flow"), (1.58, third, "snap"), (1.78, hold), (2.06, back, "flow"), (2.4, begin)]
    c.add("Strike", 2.4, Keys(rolled(who, keys)), tune=with_shaft(who, strike))

    # The staff goes up, her head falls back and she laughs.
    up = change(stand, hips=(-0.006, 0.0, 0.004), turn=(2, -3, 2), spine=(-2, -12, 0), look=(-4, -20, 5), shoulders=(12, 12), shaft=dict(at=(-0.205, butt + 0.23, 0.10), along=(-0.10, 1, 0.03), right_pole=(-1, -0.3, -0.2)),
                left=left((0.235, 0.94, 0.05), (0.25, 0.95, 0.1), (-0.5, 0.2, 0.8), (1, -0.3, 0), 0.2), left_foot=dict(pitch=8), right_foot=dict(pitch=8))
    laugh = change(up, spine=(-4, -9, 1), look=(2, -15, 7), left=left((0.262, 0.85, 0.08), (0.55, 0.8, 0.2), (-0.4, 0.5, 0.75), (1, -0.5, -0.1), 0.25))
    dip = change(stand, hips=(-0.01, -0.045, 0.0), spine=(-4, 6, -4), look=(-4, 4, 4), left=left((0.2, 0.68, 0.16), (0.4, 0.4, 0.8), (-0.3, 0.8, -0.3), grip=0.5), shaft=dict(at=(-0.25, butt + 0.004, 0.1)))
    c.add("Cheer", 2.4, Keys([(0, stand), (0.34, dip, "flow"), (0.62, up, "flow"), (0.95, laugh, "flow"), (1.2, change(laugh, look=(4, -19, 4), shaft=dict(at=(-0.205, butt + 0.215, 0.10))), "flow"), (1.5, laugh, "flow"), (2.4, stand)]), tune=held)
    p.clips = c
