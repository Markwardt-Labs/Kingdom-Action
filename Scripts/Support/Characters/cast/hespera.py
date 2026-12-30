"""Hespera, the poisoner: tousled acid green hair, a patched leather vest with a hood, vials of glowing poison at belt and thigh, and a curved dagger that drips."""
import math

import numpy as np

import finery
import garments as g
import juggle
import surface
import tresses
from decals import Decal
from fitting import buckled, jiggle_bones, tuck
from skin import rgb
from surface import Noise, Piece, catmull, lerp, smoothstep, sweep, unit
from women import dressed, face, figure, makeup, shape_of_face, small_cloth, thong, woman

brown, dark, light, brass, steel = "#6a3f22", "#3c2415", "#8a5830", "#c09038", "#8f959c"
bright, deep = "#c8ff30", "#4aa010"


def make(source, aim):
    p = woman(source, aim, "hespera",
              dict(cup=1.0, firmness=1.0, weight=0.4, muscle=0.62, height=0.6, details={
                  **figure, "hip/hip-scale-horiz": 0.38, "stomach/stomach-tone": 0.6, "legs/measure-thigh-circ": 0.0,
                  **face, "head/head-invertedtriangular": 0.34, "head/head-scale-horiz": -0.22, "chin/chin-width": -0.55, "cheek/cheek-bones": 0.12, "cheek/cheek-volume": 0.04, "eyes/eye-corner2": 0.42, "eyes/eye-scale": 0.9, "eyebrows/eyebrows-angle": 0.45, "nose/nose-point": 0.3, "nose/nose-scale-horiz": -0.28,
                  "mouth/mouth-scale-horiz": 0.3, "mouth/mouth-angles": 0.0, "mouth/mouth-upperlip-volume": 0.4}),
              dict(skin="#d69a70", brow=dict(color="#2c2a10", width=0.088, amount=0.96, grain=0.004, tail=0.24, line=((-0.66, 0.56), (-0.2, 0.74), (0.36, 0.94), (0.98, 0.76))), lips="#6a2432", lips_amount=0.92, lips_rough=0.4, blush=0.1, nose=0.14, eyeshadow="#4a3a22", eyeshadow_amount=0.5, socket=0.06, liner=1.0,
                   lower_liner=0.8, side_teeth=0.2, face_shine=0.2, face_cavity=0.38, layers=[makeup(lid="#2e3016", brow_bone="#56602a", below="#3c3a20", lip="#38101a", lip_edge="#481822", lip_light="#c07a80"), finery.bare_thighs(0.9, 0.55)],
                   muscle=0.32, muscle_parts=("collar", "belly", "ribs", "back", "limbs"), nails="#3a4a1a"),
              eyes=dict(iris="#6cc41e", radius=0.58, sclera="#ddd4c8"), head=1.02, sole=0.014, tall=1.76, mood={"Smirk": 0.9, "Smile": 0.12, "eye-left-slit": 0.2, "eye-right-slit": 0.28, "eyebrows-right-down": 0.35}, sculpt={**shape_of_face, "unfold": 14})
    p.own_expressions = {"Wink": {"eye-left-closure": 1.12, "mouth-corner-puller": 0.7}, "Sly": {"mouth-corner-puller": 0.7, "mouth-part-later": 0.2, "eye-left-slit": 0.3, "eye-right-slit": 0.3, "eyebrows-left-up": 0.8}}
    p.eye_bones()
    p.weapon_bones()
    dressed(p)
    vest(p)
    hood(p)
    skirt(p)
    boots(p)
    arms(p)
    crop(p)
    dagger(p)
    jiggle_bones(p)
    return p


def vest(p):
    """A cropped vest of stitched patches, open in front and held by one buckled strap under the bust."""
    v = p.v
    a = np.abs(p.angle)
    noise = Noise(14)
    body = p.torso([(0, "neck-0.02"), (55, "neck-0.002"), (84, "shoulder+0.03"), (82, "pit+0.035"), (87, "pit-0.025"), (100, "pit-0.035"), (124, "pit+0.015"), (127, "shoulder+0.026"), (118, "neck-0.004"), (180, "neck+0.0"), (180, "under-0.16"), (0, "under-0.16")])
    tear = noise(v * 30 + 5) * 0.011 + noise(v * 75) * 0.005
    hem = p.y("under-0.062") + 0.016 * smoothstep(40, 120, a) + tear - 0.02 * np.exp(-((a - 24) / 10) ** 2)
    body = np.maximum(body, hem - v[:, 1])
    ys = [p.y("under-0.11"), p.y("under-0.028"), p.y("under-0.004"), p.y("under+0.016"), p.y("bust"), p.y("pit+0.01"), p.y("shoulder"), p.y("neck")]
    half = np.interp(v[:, 1], ys, [0.085, 0.010, 0.008, 0.024, 0.050, 0.086, 0.103, 0.094]) + noise(v * 40) * 0.0015
    front = v[:, 2] > p.spine(p.y("bust"))[2]
    opening = np.where(front, half - np.abs(v[:, 0]), -0.05)
    arms = sum(p.vw[:, p.sk.names.index(f"{s}UpperArm")] for s in ("Left", "Right"))
    reach = np.interp(v[:, 1], [p.y("pit"), p.y("pit+0.03"), p.y("shoulder")], [0.25, 0.163, 0.166])
    field = np.maximum(np.maximum(body, opening), np.maximum((arms - 0.42) * 0.12, np.abs(v[:, 0]) - reach))
    low, high = p.y("under-0.1"), p.y("neck+0.01")
    fit = np.stack([a / 180, np.clip((v[:, 1] - low) / (high - low), 0, 1)], 1)
    s = p.shell(field, offset=0.0065, smooth=9, least=0.004, fit=fit, even=1, material="leather", decal=patches("hespera_vest"), contrast=0.9, wear=0.5, bump=0.5)
    tuck(p, field + 0.003, 0.008)
    finery.dome(s, p.apex)
    finery.sink(p, s, field)
    finery.piping(p, s, width=0.0085, thick=0.011, rounds=3, material="leather", color=dark)
    for loop in s.loops:
        finery.stitches(p, loop, every=0.021, size=0.013, radius=0.0015)
    # The strap below the bust.
    b = g.belt(p, p.y("under-0.017"), width=0.029, thick=0.006, lift=0.0125, material="leather", color="#5c3820", wear=0.9)
    front = b.path[np.argmax(b.path[:, 2])]
    p.place(g.buckle(0.046, 0.042, 0.0048, material="gold", color=brass), front, out=(0, 0, 1), snap=False, w=b.path_w[int(np.argmax(b.path[:, 2]))])
    turn = np.degrees(np.arctan2(b.path[:, 0], b.path[:, 2]))
    for angle in (-62, -48, -34, 26, 40, 54):
        k = int(np.argmin(np.abs(turn - angle)))
        p.place(g.stud(0.0045, material="gold", color=brass), b.path[k], out=b.out[k], snap=False, w=b.path_w[k])


def patches(name):
    """Leather sewn together from many pieces."""
    d = Decal(name, "#6e4325", 1024, 1024)
    r = np.random.default_rng(4)
    tones = ["#7e4a24", "#5a3620", "#8c5a34", "#4c2e1c", "#744020", "#63422c"]
    shapes = [[(0.02, 0.36), (0.24, 0.34), (0.27, 0.52), (0.2, 0.6), (0.03, 0.62)], [(0.24, 0.1), (0.4, 0.12), (0.42, 0.34), (0.25, 0.36)], [(0.27, 0.5), (0.42, 0.44), (0.5, 0.62), (0.44, 0.8), (0.3, 0.74)], [(0.42, 0.12), (0.62, 0.1), (0.6, 0.4), (0.44, 0.42)],
              [(0.62, 0.3), (0.82, 0.26), (0.85, 0.56), (0.66, 0.6)], [(0.8, 0.6), (1.0, 0.56), (1.0, 0.86), (0.84, 0.88)], [(0.02, 0.05), (0.2, 0.06), (0.22, 0.3), (0.03, 0.32)], [(0.05, 0.66), (0.24, 0.62), (0.3, 0.8), (0.2, 0.96), (0.06, 0.94)], [(0.84, 0.06), (1.0, 0.06), (1.0, 0.3), (0.86, 0.28)]]
    for i, shape in enumerate(shapes):
        shape = [(x + r.normal() * 0.008, y + r.normal() * 0.008) for x, y in shape]
        d.polygon(shape, tones[i % len(tones)])
        ring = shape + shape[:1]
        d.line(ring, "#2c1a10", 0.007)
        for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
            long = math.hypot(x1 - x0, y1 - y0)
            nx, ny = -(y1 - y0) / long, (x1 - x0) / long
            for t in np.arange(0.12, 0.95, 0.034 / long):
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                d.line([(x - nx * 0.012, y - ny * 0.012), (x + nx * 0.012, y + ny * 0.012)], "#c09a68", 0.0045)
    return d.save()


def hood(p):
    """The hood lies folded around the neck and hangs down behind."""
    body = p.body
    noise = Noise(31)
    columns, rows = 64, 15
    angles = np.radians(np.linspace(33, 327, columns))
    grid = np.zeros((rows, columns, 3))
    y0 = p.y("neck+0.004")
    middle = p.spine(y0) + np.array([0, 0, 0.004])
    neck = p.limb_body("", "head")
    for c, a in enumerate(angles):
        d = np.array([math.sin(a), 0, math.cos(a)])
        behind = smoothstep(0.1, 1.0, -math.cos(a))
        front = smoothstep(0.2, 0.84, math.cos(a))
        end = 1 - smoothstep(0.0, 0.22, min(c, columns - 1 - c) / columns)
        r = neck.outer(middle, d, 0.3) or 0.06
        r = min(r, 0.085)
        swell = 1 - 0.95 * end
        torn = g.ragged(np.array([c / (columns - 1)]), 0.026, 15, 6, 0.9)[0]
        inner = middle + d * (r + 0.012 + 0.03 * front) + np.array([0, 0.012 - 0.055 * front, 0])
        ridge = middle + d * (r + 0.024 + 0.020 * swell + 0.022 * behind + 0.03 * front) + np.array([0, (0.040 + 0.020 * behind) * swell - 0.064 * front, 0])
        outer = middle + d * (r + 0.038 + 0.050 * swell + 0.012 * behind + 0.012 * front) + np.array([0, 0.006 * swell - 0.055 * front - 0.022 * behind, 0])
        fall = middle + d * (r + 0.050 + 0.040 * swell - 0.012 * behind + 0.012 * front) + np.array([0, -0.045 - 0.085 * front - 0.105 * behind + torn, 0])
        line = catmull(np.stack([inner, ridge, outer, fall]), rows)
        s = np.linspace(0, 1, rows)[:, None]
        fold = noise(np.stack([np.full(rows, c * 0.17), s[:, 0] * 3.2, s[:, 0] * 0 + 1.3], 1)) + 0.6 * np.sin(s[:, 0] * 9 + c * 0.35)
        line = line + (d + np.array([0, 0.5, 0])) * (fold * 0.0095 * np.sin(s[:, 0] * math.pi))[:, None]
        grid[:, c] = line
    flat = grid.reshape(-1, 3)
    spots, normals, weights = body.nearest(flat)
    away = ((flat - spots) * normals).sum(1)
    flat += normals * np.maximum(0.0125 - away, 0)[:, None]
    chest = p.only("UpperChest")[: weights.shape[1]]
    w = lerp(weights, chest, 0.55)
    look = dict(material="leather", color="#644024", contrast=1.0, wear=0.45, bump=0.5)
    one, _ = finery.sheet(p, flat.reshape(rows, columns, 3), w, ("from", (0, p.y("neck-0.06"), middle[2])), thick=0.0045, front=look, back={**look, "color": "#42291a"}, rim=dict(material="leather", color=dark), rim_size=0.0042)
    line = flat.reshape(rows, columns, 3)[-1]
    finery.stitches(p, dict(p=line, n=one.normals().reshape(rows, columns, 3)[-1], w=w.reshape(rows, columns, -1)[-1], closed=False), every=0.022, size=-0.013, radius=0.0016)
    # The blowpipe is slung across her back.
    back = finery.ahead(p, 0.03, "bust", behind=True)[2] - 0.034
    top, low = np.array([-0.215, p.y("chin+0.055"), back - 0.018]), np.array([0.105, p.y("waist-0.03"), back + 0.012])
    way = unit(top - low)
    long = np.linalg.norm(top - low)
    w = np.tile(p.only("UpperChest"), (12, 1))
    p.add(sweep(np.linspace(low, top, 12), surface.circle(10, 0.0135), (0, 0, 1), weights=w, material="wood", color="#5e3a20"))
    m = np.stack([unit(np.cross(way, (0, 0, 1))), way, np.cross(unit(np.cross(way, (0, 0, 1))), way)], 1)
    for t, r, h, look in ((0.985, 0.019, 0.018, dict(material="gold", color=brass)), (0.93, 0.0165, 0.006, dict(material="gold", color=brass)), (0.80, 0.0165, 0.010, dict(material="leather", color=dark)), (0.64, 0.0158, 0.006, dict(material="gold", color=brass)), (0.45, 0.0158, 0.012, dict(material="leather", color=dark)), (0.24, 0.0158, 0.006, dict(material="gold", color=brass)), (0.02, 0.018, 0.016, dict(material="gold", color=brass))):
        ring = surface.lathe([(0.012, -h), (r, -h * 0.7), (r, h * 0.7), (0.012, h)], 14, **look).moved(m, low + way * long * t)
        ring.w = np.tile(p.only("UpperChest"), (len(ring.v), 1))
        p.add(ring)
    for t in (0.33, 0.58):
        c = low + way * long * t
        spot, normal, weight = (x[0] for x in p.body.nearest(c[None]))
        loop = np.stack([spot + way * 0.0 + normal * 0.004 - m[:, 0] * 0.03, c + m[:, 0] * -0.02 + normal * 0.004, c + normal * 0.020, c + m[:, 0] * 0.02 + normal * 0.004, spot + normal * 0.004 + m[:, 0] * 0.03])
        p.add(sweep(catmull(loop, 12), surface.strap_profile(0.016, 0.004), normal, weights=np.tile(p.only("UpperChest"), (12, 1)), material="leather", color=dark))


def vial(size=1.0):
    """A round bottle that hangs from its neck: the glowing glass, and what it is closed with."""
    glass = surface.lathe([(0.0, -0.050), (0.009, -0.0485), (0.0165, -0.043), (0.0195, -0.034), (0.0175, -0.024), (0.011, -0.0165), (0.0082, -0.012), (0.0082, 0.0)], 12, surface="Glow")
    t = smoothstep(-0.052, -0.008, glass.v[:, 1:2])
    glass.looks["colors"] = lerp(rgb("#5aa80a"), rgb("#1c4a06"), t)
    glass.looks["colors"][glass.v[:, 1] < -0.044] = rgb("#a4e01c")
    # A light in the glass where the drawing has its shine.
    shine = np.linalg.norm(glass.v - (0.012, -0.030, 0.014), axis=1) < 0.008
    glass.looks["colors"][shine] = rgb("#d8ff7a")
    neck = surface.lathe([(0.0085, -0.006), (0.0105, -0.005), (0.0105, 0.001), (0.0085, 0.002)], 12, material="gold", color=brass)
    rim = surface.lathe([(0.008, 0.007), (0.0102, 0.008), (0.0102, 0.012), (0.008, 0.013)], 12, material="gold", color=brass)
    cork = surface.lathe([(0.0078, 0.0), (0.0084, 0.012), (0.009, 0.019), (0.0, 0.0205)], 10, material="wood", color="#7a5230")
    return [x.moved(scale=size) for x in (glass, neck, rim, cork)]


def hang(p, spot, out, w, size=1.0, tilt=0.12):
    """A vial at a place, leaning away from the body at its foot."""
    out = unit(np.asarray(out, float) * (1, 0, 1))
    y = unit(np.array([0, 1.0, 0]) - out * tilt)
    x = unit(np.cross(y, out))
    m = np.stack([x, y, np.cross(x, y)], 1)
    for piece in vial(size):
        one = piece.moved(m, spot)
        one.w = np.tile(w, (len(one.v), 1))
        p.pieces.append(one)


def sewn(d):
    """Scraps of leather in several browns, held together by pale stitches, as her vest is."""
    for shape, tone in (([(0, 0.0), (1, 0.0), (1, 0.3), (0, 0.42)], "#744020"), ([(0, 0.42), (0.55, 0.36), (0.6, 0.72), (0, 0.78)], "#8a5834"), ([(0.6, 0.72), (1, 0.66), (1, 1), (0.52, 1)], "#6e4325")):
        d.polygon(shape, tone)
    for line in ([(0.0, 0.42), (1.0, 0.3)], [(0.55, 0.36), (0.6, 0.72), (0.52, 1.0)], [(0, 0.78), (0.6, 0.72), (1, 0.66)]):
        d.line(line, "#2c1a10", 0.014)
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            way = unit(np.array([x1 - x0, y1 - y0]))
            for t in np.arange(0.06, 1.0, 0.13):
                x, y = lerp(x0, x1, t), lerp(y0, y1, t)
                d.line([(x + way[1] * 0.035, y - way[0] * 0.035), (x - way[1] * 0.035, y + way[0] * 0.035)], "#c09a68", 0.013)


def skirt(p):
    """The belt with its vials, the ragged panels and the strap around the thigh."""
    top = lambda a: p.y("hip+0.066") - 0.036 * np.cos(np.radians(a)) ** 3 * (np.abs(a) < 90) + 0.012 * smoothstep(60, 100, np.abs(a)) - 0.006 * np.sin(np.radians(a))
    thong(p, top, small_cloth("hespera_thong", "#5a3620", dark, light, metal=False, patterned=sewn), dict(material="leather", color=dark), material="suede", contrast=1.0)
    b = g.belt(p, top, width=0.042, thick=0.0085, lift=0.008, count=96, material="leather", color=brown, wear=0.9)
    turn = np.degrees(np.arctan2(b.path[:, 0], b.path[:, 2]))
    at = lambda angle: int(np.argmin(np.abs(turn - angle)))
    for edge in (0.0145, -0.0145):
        g.studs(p, b.path + np.array([0, edge, 0]) - b.out * 0.0008, b.out, b.path_w, radius=0.0036, every=0.033, closed=True, material="gold", color=brass)
    hips = p.only("Hips")
    k = at(6)
    p.place(g.buckle(0.074, 0.068, 0.0078, material="gold", color=brass), b.path[k], out=b.out[k], snap=False, w=hips, lift=0.001)
    # The end of the belt sticks out of its loop.
    tail = [b.path[at(a)] + b.out[at(a)] * 0.006 + np.array([0, dy, 0]) for a, dy in ((14, 0.0), (26, -0.002), (38, -0.008))]
    p.add(sweep(catmull(tail, 8), surface.strap_profile(0.036, 0.006), b.out[at(26)], scale=np.stack([np.interp(np.linspace(0, 1, 8), [0, 0.8, 1], [1, 1, 0.25]), np.ones(8)], 1), weights=np.tile(hips, (8, 1)), material="leather", color="#754a2a", wear=0.9))
    for angle, size in ((-104, 1.08), (-84, 1.15), (-62, 1.15), (82, 1.12)):
        k = at(angle)
        spot = b.path[k] + b.out[k] * 0.017 + np.array([0, -0.004, 0])
        hang(p, spot, b.out[k], hips, size)
        loop = np.stack([b.path[k] + b.out[k] * 0.002 + np.array([0, 0.018, 0]), spot + b.out[k] * 0.013 + np.array([0, 0.012, 0]), spot + b.out[k] * 0.013 + np.array([0, -0.004, 0]), b.path[k] + b.out[k] * 0.002 + np.array([0, -0.018, 0])])
        p.add(sweep(catmull(loop, 9), surface.strap_profile(0.013, 0.003), b.out[k], weights=np.tile(hips, (9, 1)), material="leather", color=dark))
    # One vial at her left is the one she throws; it hangs on bones of its own.
    k = at(60)
    spot = b.path[k] + b.out[k] * 0.017 + np.array([0, -0.004, 0])
    juggle.carrier(p, "Vial", "Hips", spot, 1.25, (1, 0, 0))
    hang(p, spot, b.out[k], p.only("Vial"), 1.15)
    loop = np.stack([b.path[k] + b.out[k] * 0.002 + np.array([0, 0.018, 0]), spot + b.out[k] * 0.013 + np.array([0, 0.012, 0]), spot + b.out[k] * 0.013 + np.array([0, -0.004, 0]), b.path[k] + b.out[k] * 0.002 + np.array([0, -0.018, 0])])
    p.add(sweep(catmull(loop, 9), surface.strap_profile(0.013, 0.003), b.out[k], weights=np.tile(p.only("Hips"), (9, 1)), material="leather", color=dark))
    # Ragged cloth in front and behind.
    path = (b.path - np.array([0, 0.012, 0]) - b.out * 0.010, b.out)

    def angle(x, ahead):
        k = np.nonzero((b.path[:, 2] > 0) == ahead)[0]
        k = k[np.argmin(np.abs(b.path[k, 0] - x))]
        return math.degrees(math.atan2(b.out[k, 0], b.out[k, 2])) % 360

    look = dict(material="suede", color="#a06030", color2="#5c402a", fade=(0.0, 0.42), contrast=1.0, bump=0.5)
    r = lambda u, seed, teeth: g.ragged(u * 0.96, 0.075, teeth, seed, 0.9)
    g.panel(p, "Front", (angle(-0.082, True) - 360, angle(0.112, True)), None, 0.46 * p.grown, flare=1.15, columns=39, rows=20, chains=2, joints=4, folds=1.6, fold_depth=0.012, path=path, hem=lambda u: 0.27 * np.abs(2 * u - 1.05) ** 1.15 + r(u, 5, 9), seed=1, out=0.012, sways=True, **look)
    g.panel(p, "Back", (angle(0.128, False), angle(-0.128, False)), None, 0.66 * p.grown, flare=1.2, columns=51, rows=24, chains=3, joints=5, folds=2.4, fold_depth=0.018, path=path, hem=lambda u: 0.25 * np.abs(2 * u - 1.0) ** 1.2 + r(u, 8, 13), seed=2, out=0.05, sways=True, **{**look, "color": "#8a5630", "color2": "#4a3524"})
    # The strap around her right thigh, with vials of its own.
    leg = p.limb_body("Right", "leg")
    for t, wide in ((0.385, 0.026), (0.465, 0.026)):
        buckled(p, "Right", "UpperLeg", t, width=wide, thick=0.006, lift=0.004, turn=-10, tilt=0.012, buckle=None, leather=brown, studs=dict(radius=0.0036, every=0.03, material="gold", color=brass))
    a, c = p.joint["RightUpperLeg"], p.joint["RightLowerLeg"]
    axis = unit(c - a)
    for angle in (18, 48, 76):
        d = unit(np.array([-math.sin(math.radians(angle)), 0, math.cos(math.radians(angle))]))
        o = lerp(a, c, 0.425)
        radius = leg.outer(o, d, 0.3) + 0.010
        q = o + d * radius
        w = leg.nearest(q[None])[2][0]
        band = np.stack([lerp(a, c, 0.36) + d * (radius + 0.002), q - axis * 0.012 + d * 0.016, q + axis * 0.012 + d * 0.016, lerp(a, c, 0.49) + d * (radius - 0.001)])
        p.add(sweep(catmull(band, 9), surface.strap_profile(0.016, 0.0035), d, weights=np.tile(w, (9, 1)), material="leather", color=dark, wear=0.8))
        hang(p, q + d * 0.010 + axis * -0.004, d, w, 1.0, tilt=0.05)


def boots(p):
    """Soft boots, bound crosswise, with ragged turned down tops."""
    first = len(p.pieces)
    shafts = g.boots(p, top=0.70, offset=0.010, rows=30, columns=28, wrinkle=0.014, color="#64402a", material="suede", sole=0.014, heel_size=0.0, bulk=0.004, toe=0.75, point=0.25, sole_color="#2c1a10", folds=0.8, bump=0.5)
    soles = [x for x in p.pieces[first:] if not any(x is y for y in shafts)]
    for (side, sign), shaft, sole in zip(g.sides, shafts, soles):
        ball = p.joint[side + "Toes"]
        finery.calm(shaft, np.exp(-((shaft.v[:, 2] - ball[2] + 0.004) / 0.035) ** 2) * (shaft.v[:, 1] > ball[1] - 0.004) * (shaft.v[:, 1] < p.joint[side + "Foot"][1] + 0.02), 14)
        finery.flat_sole(p, shaft, sole)
    for side, sign in g.sides:
        for way in (1, -1):
            finery.wound(p, side, "LowerLeg", 0.36, 0.80, 2.0 * way, width=0.012, thick=0.004, lift=0.0185, phase=180, color=dark, wear=0.8)
        for t in (0.355, 0.81):
            g.cuff_ring(p, side, "LowerLeg", t, width=0.015, thick=0.005, lift=0.0185, material="leather", color=dark)
        # The turned down top is torn at its lower edge.
        leg = p.limb_body(side, "leg")
        a, b = p.joint[side + "LowerLeg"], p.joint[side + "Foot"]
        axis = unit(b - a)
        columns, rows = 44, 6
        path, front, across, angle, r = p.rings(leg, np.array([lerp(a, b, t) for t in (0.27, 0.285, 0.30)]), (0, 0, 1), columns, 0.013)
        out = front[1] * np.cos(angle)[:, None] + across[1] * np.sin(angle)[:, None]
        long = 0.062 - g.ragged(angle / (2 * math.pi), 0.030, 9, 3 + sign, 0.9) + 0.012 * np.cos(angle)
        grid = []
        for s in np.linspace(0, 1, rows):
            flare = 0.004 + 0.016 * math.sin(s * math.pi * 0.55) + 0.004 * s * np.sin(angle * 4 + sign)
            grid.append(path[1] - axis * 0.005 * (1 - s) + out * (r[1] + flare)[:, None] + axis * (long * s)[:, None])
        grid = np.array(grid)
        w = leg.nearest(grid.reshape(-1, 3))[2]
        look = dict(material="suede", color="#74502f", wear=0.6, bump=0.5)
        finery.sheet(p, np.concatenate([grid, grid[:, :1]], 1), np.concatenate([w.reshape(rows, columns, -1), w.reshape(rows, columns, -1)[:, :1]], 1).reshape(rows * (columns + 1), -1), ("from", lerp(a, b, 0.3)), thick=0.004, front=look)
        # The leather gathers above the foot in two thick folds, and a strap holds it at the instep.
        for t, thick, seed in ((0.865, 0.020, 1), (0.945, 0.023, 2)):
            slouch(p, side, t, thick, seed)


def slouch(p, side, t, thick, seed):
    """A roll of soft leather around the ankle."""
    leg = p.limb_body(side, "leg")
    a, b = p.joint[side + "LowerLeg"], p.joint[side + "Foot"]
    axis = unit(b - a)
    columns = 40
    path, front, across, angle, r = p.rings(leg, np.array([lerp(a, b, t + d) for d in (-0.01, 0.0, 0.01)]), (0, 0, 1), columns, 0.012)
    out = front[1] * np.cos(angle)[:, None] + across[1] * np.sin(angle)[:, None]
    wave = np.sin(angle * 2 + seed * 1.9) * 0.006 + np.sin(angle * 5 + seed) * 0.0025
    grid = []
    for turn in np.linspace(math.radians(-100), math.radians(110), 8):
        grid.append(path[1] + out * (r[1] + math.cos(turn) * thick * 0.55 + 0.002 + 0.25 * wave)[:, None] + axis * (math.sin(turn) * thick * 0.95 + wave)[:, None])
    grid = np.array(grid)
    w = leg.nearest(grid.reshape(-1, 3))[2]
    ring = lambda x: np.concatenate([x, x[:, :1]], 1)
    finery.sheet(p, ring(grid), ring(w.reshape(len(grid), columns, -1)).reshape(len(grid) * (columns + 1), -1), ("from", lerp(a, b, t)), thick=0.003, front=dict(material="suede", color="#64402a", wear=0.7, bump=0.5))


def arms(p):
    """Wrapped leather around the forearms."""
    for side, sign in g.sides:
        g.bracer(p, side, 0.30, 0.95, offset=0.0085, flare=0.006, rows=16, trim=dict(width=0.009, thick=0.009, material="leather", color=dark), material="suede", color="#5a3824", wear=0.6, bump=0.5)
        for t, wide in ((0.355, 0.034), (0.80, 0.026)):
            buckled(p, side, "LowerArm", t, width=wide, thick=0.006, lift=0.0105, turn=60, tilt=0.004, buckle=None, leather=brown, studs=dict(radius=0.0042, every=0.026, material="gold", color=brass))
        for way in (1, -1):
            finery.wound(p, side, "LowerArm", 0.42, 0.78, 1.5 * way, width=0.011, thick=0.0038, lift=0.0105, phase=60, color=dark, wear=0.8)
        # Torn ends hang from the wrist.
        a, b = p.joint[side + "LowerArm"], p.joint[side + "Hand"]
        arm = p.limb_body(side, "arm")
        axis = unit(b - a)
        for i, angle in enumerate((20, 110, 200, 290)):
            d = np.array([math.sin(math.radians(angle)), 0, math.cos(math.radians(angle))])
            d = unit(d - axis * (d @ axis))
            o = lerp(a, b, 0.95)
            q = o + d * ((arm.outer(o, d, 0.2) or 0.03) + 0.008)
            g.flap(p, [q, q + axis * 0.022 + d * 0.003, q + axis * (0.045 + 0.01 * (i % 2)) + d * 0.004], 0.026, torn=0.6, tail=0.2, seed=i + 5, up=d, bone=side + "LowerArm", material="suede", color="#6a452b")


def crop(p):
    """Short layered hair, swept from the crown to her left, its ends flicking out at the cheeks and the nape."""
    t = tresses.Tresses(p, "#5c8e14", tip="#93c832", root="#2c4c0a", seed=12, vary=0.07, cap=0.9, line=((0, 25, 45, 60, 72, 80, 92, 105, 130, 180), (42, 40, 32, 18, 2, -8, 2, -14, -34, -40)))
    t.cover.looks["least_light"] = 0.6
    h, r = t.h, t.r

    def layer(count, low, end, high, size):
        """Locks from the roots above a height down to where this layer ends, first along the skull and then flicked out at their tips."""
        for q in h.roots(count, low=low, jitter=0.3, margin=2):
            az, el = (float(x[0]) for x in h.angles(q[None]))
            az = az if q[0] > 0 else -az
            front = smoothstep(80, 35, abs(az))
            # It is parted above her right eye: in front it is swept over from there to her left, elsewhere it falls away from the crown.
            side = 1 if az > -24 else -1
            goal = az + side * lerp(10, 44 if side > 0 else 30, front) * r.uniform(0.8, 1.1) if abs(az) < 150 else az + r.normal() * 8
            stop = np.interp(abs(goal), (0, 30, 50, 66, 84, 110, 180), (20, 17, 6, -20, -34, -38, -46)) + end + r.normal() * 4
            if el < stop + 12 + 16 * front:
                continue
            lift = high * r.uniform(0.8, 1.2)
            out, flick = r.uniform(0.002, 0.012), side * r.uniform(0, 9)
            path = [(lerp(az, goal, s ** 0.8), lerp(el, stop, s) + 7 * front * math.sin(s * math.pi), lift * rise) for s, rise in ((0.0, -0.3), (0.12, 0.6), (0.38, 1.0), (0.64, 1.05), (0.85, 1.0))]
            path.append((goal + flick, stop, lift + out))
            t.guide(t.on_head(path), size=size)

    layer(80, None, 0, 0.009, 1.0)
    layer(72, 30, 10, 0.014, 0.8)
    layer(52, 45, 20, 0.018, 0.62)
    t.clumps(children=(1, 3, 2), widths=(0.038, 0.020, 0.010), spread=0.032, wave=0.0045, wave_length=0.11, swell=0.08, flat=(0.34, 0.42, 0.55), sides=(6, 5, 4), segments=(12, 11, 10), least=0.004, close=0.7, pinch=0.5, loose=0.008, shades=(0.88, 1.0, 1.1), taper=(0.3, 0.2))
    # Loose strands at the brow, before the ears and on top.
    loose = [((-8, 56), ((8, 44, 0.020), (22, 30, 0.021), (32, 16, 0.024))), ((-20, 52), ((-12, 40, 0.018), (-2, 28, 0.020), (8, 16, 0.023))), ((-46, 36), ((-56, 20, 0.016), (-62, 0, 0.014), (-60, -28, 0.017))), ((50, 34), ((60, 18, 0.016), (65, -4, 0.016), (62, -34, 0.022))),
             ((150, 72), ((100, 70, 0.022), (85, 52, 0.026), (80, 38, 0.038))), ((-140, 66), ((-110, 60, 0.022), (-95, 44, 0.026), (-88, 30, 0.038)))]
    for (a, e), points in loose:
        path = [h.spot(a, e)] + [h.spot(x, y) + unit(h.spot(x, y) - h.center) * z for x, y, z in points]
        for k in range(3):
            h.lock(np.array(path) + r.normal(size=(len(path), 3)) * np.linspace(0.002, 0.006, len(path))[:, None], 0.010, flat=0.45, segments=9, taper=(0.4, 0.3), shade=1.15)
    t.add()


def blade(length=0.30):
    """The curved blade, drawn along Y with its edge toward +X, and the poison that runs down it."""
    spine = catmull([(-0.014, 0.05), (-0.022, 0.05 + length * 0.3), (-0.008, 0.05 + length * 0.65), (0.040, 0.05 + length * 1.0)], 14)
    edge = catmull([(0.016, 0.05), (0.013, 0.05 + length * 0.12), (0.024, 0.05 + length * 0.36), (0.032, 0.05 + length * 0.66), (0.040, 0.05 + length * 1.0)], 14)
    outline = np.concatenate([spine, edge[::-1][1:]])
    metal = surface.blade(outline, 0.0095, 0.009, material="steel", color=steel, wear=1.0)
    # Notches near the hilt.
    count = 9
    part = edge[-count:]
    inner = lerp(part, spine[-count:], np.linspace(0.18, 0.62, count)[:, None] + 0.10 * np.sin(np.arange(count) * 2.4)[:, None])
    wet = np.concatenate([inner[:-1], (part + (0.0025, 0))[::-1]])
    venom = surface.blade(wet, 0.0125, 0.0035, surface="Glow")
    t = np.clip((venom.v[:, 1:2] - 0.15) / (length * 0.75), 0, 1)
    venom.looks["colors"] = lerp(rgb("#356e08"), rgb("#93d818"), t)
    drops = []
    for x, y, size in ((edge[6][0], edge[6][1], 0.9), (edge[8][0], edge[8][1], 1.2), (edge[10][0], edge[10][1], 0.8), (edge[-1][0], edge[-1][1], 1.3)):
        drop = surface.lathe([(0.0, -0.014), (0.003, -0.011), (0.0042, -0.006), (0.0026, 0.0), (0.0008, 0.008), (0.0, 0.010)], 7, surface="Glow", colors=rgb("#8ed018")).moved(np.array([[0.0, -1.0, 0], [1.0, 0.0, 0], [0, 0, 1.0]]), (x + 0.010 * size, y, 0), size)
        drops.append(drop)
    return metal, [venom] + drops


def hilt():
    pieces = [surface.lathe([(0.0135, 0.028), (0.019, 0.032), (0.0165, 0.046), (0.020, 0.052), (0.010, 0.060)], 12, material="gold", color=brass)]
    bar = catmull([(0, 0.030, -0.040), (0, 0.040, -0.030), (0, 0.036, 0.0), (0, 0.036, 0.030), (0, 0.050, 0.046)], 11)
    pieces.append(sweep(bar, surface.circle(7, 1.0, 0.8), (1, 0, 0), scale=np.interp(np.linspace(-1, 1, 11), [-1, -0.6, 0, 0.6, 1], [0.0075, 0.0055, 0.008, 0.0055, 0.0075]), material="gold", color=brass))
    pieces += g.handle(-0.058, 0.030, 0.0135, "#2a1a12", turns=8)
    pieces.append(surface.lathe([(0.0, -0.082), (0.010, -0.081), (0.0165, -0.075), (0.0165, -0.066), (0.011, -0.060), (0.0135, -0.056), (0.012, -0.050)], 14, material="gold", color=brass))
    return pieces


def dagger(p):
    """A dagger in either hand, on bones that let them be tossed and put away, and a sheath behind the left hip for one of them."""
    for hand in ("Right", "Left"):
        metal, venom = blade()
        joint = p.sk.shaped[p.sk.names.index(f"Weapon{hand[0]}")]
        first = len(p.pieces)
        g.hold(p, [g.turned(metal)] + hilt(), hand)
        wet = [g.turned(x) for x in venom]
        for x in wet:
            x.looks["held"] = True
        g.hold(p, wet, hand, surface_name="Glow")
        juggle.carrier(p, f"Dagger{hand[0]}", f"Weapon{hand[0]}", joint, 0.6, (1, 0, 0))
        for piece in p.pieces[first:]:
            piece.w = np.tile(p.only(f"Dagger{hand[0]}"), (len(piece.v), 1))
    p.notes = dict(sheath=sheath_place(p))
    spot, m = p.notes["sheath"]
    w = p.only("Hips")
    path = catmull([(0.0, 0.038, 0.0), (0.0, 0.10, 0.010), (0, 0.19, 0.006), (0, 0.28, -0.014), (0, 0.365, -0.046)], 12)
    case = [sweep(path, surface.circle(10, 1.0, 0.42), (1, 0, 0), scale=np.interp(np.linspace(0, 1, 12), [0, 0.3, 0.8, 1], [0.026, 0.029, 0.023, 0.008])[:, None] * np.array([[1.0, 1.0]]), material="leather", color="#553420", wear=0.9)]
    for y in (0.055, 0.20):
        k = np.array([np.interp(y, path[:, 1], path[:, i]) for i in range(3)])
        case.append(surface.lathe([(0.02, -0.007), (0.031, -0.005), (0.031, 0.005), (0.02, 0.007)], 12, material="gold", color=brass).moved(np.diag([0.5, 1.0, 1.0]), k))
    for piece in case:
        one = piece.moved(m, spot)
        one.w = np.tile(w, (len(one.v), 1))
        p.pieces.append(one)


def sheath_place(p):
    """Where a dagger rests in its sheath: the place of its grip, and its turn as columns (across the blade, along it, to its edge)."""
    out = unit(np.array([0.70, 0, -0.70]))
    o = p.spine(p.y("hip+0.075"))
    spot = o + out * (p.limb_body("", "torso_legs").outer(o, out, 0.4) + 0.034)
    along = unit(np.array([-0.50, -0.80, -0.30]))
    along = unit(along - out * (along @ out) + out * 0.10)
    x = -unit(out - along * (out @ along))
    return spot + along * -0.03, np.stack([x, along, np.cross(x, along)], 1)


beats = {"Strike": 1.56, "Cheer": 0.68}
faces = {"Strike": ((0.72, 1.3, "Smirk", 0.8), (1.36, 1.8, "Anger", 0.5), (1.36, 1.75, "Teeth", 0.4)), "Charm": ((0.2, 2.8, "Sly", 0.7), (1.72, 2.12, "Wink", 1.0), (1.5, 2.7, "Smile", 0.5)), "Greet": ((0.2, 1.8, "Sly", 0.8),), "Talk": ((1.0, 2.4, "Sly", 0.6), (3.4, 4.6, "Smile", 0.5)), "Cheer": ((0.4, 1.8, "Open", 0.5), (0.3, 1.9, "Smile", 0.9))}


def acts(p, libraries):
    """How she moves: low and quick like a cat, both daggers always playing."""
    from act import Clips, Keys, breathe, change
    from gestures import hand
    from moves import firm, fist, strut, wave

    c = Clips(p, libraries)
    who = firm(c.actor)
    rest = who.rest_pose()
    knife = lambda side, at, along, edge, pole=None, on="chest", **more: fist(who, side, at, along, edge, pole=pole or ((0.7 if side == "Left" else -0.7), -0.3, -0.9), on=on, **more)
    right = lambda *a, **k: knife("Right", *a, **k)
    left = lambda *a, **k: knife("Left", *a, **k)
    long = lambda clip: who.library_of(clip).length(clip)
    # Legs wide, one hip out, the daggers held low and away from her.
    stand = change(rest, hips=(0.016, -0.042, 0), turn=(12, 0, -4), spine=(2, -1, 7), look=(-3, 5, -6), shoulders=(-2, 3),
                   right=right((-0.255, 0.500, 0.050), (-0.50, -0.52, 0.70), (-0.25, -0.85, -0.45)), left=left((0.262, 0.500, 0.045), (0.55, -0.50, 0.67), (0.25, -0.85, -0.45)),
                   left_foot=dict(at=(0.128, 0.040), yaw=34, pitch=0, lift=0), right_foot=dict(at=(-0.128, -0.035), yaw=-26, pitch=0, lift=0))

    def play(q, t, length, much=1.0):
        """The tips of the blades are never quite still."""
        out = {}
        for side, s, shift in (("right", -1, 0.0), ("left", 1, 0.37)):
            x, y, z = q[side]["at"]
            a, b, d = q[side]["thumb"]
            out[side] = dict(at=(x + 0.005 * much * wave(t, length, shift, 2), y + 0.006 * much * wave(t, length, shift + 0.2), z), thumb=(a + 0.10 * much * wave(t, length, shift, 2), b + 0.08 * much * wave(t, length, shift + 0.3), d))
        return change(q, **out)

    def idle(t, q):
        q = play(breathe(q, t, 4.8, 1.1, 0.9), t, 4.8)
        h, l, s = q["hips"], q["look"], q["spine"]
        a = wave(t, 4.8, 0.1)
        return change(q, hips=(h[0] + 0.010 * a, h[1] - 0.004 * a * a, h[2]), turn=(12 + 2 * a, 0, -4 - 1.6 * a), spine=(s[0], s[1], s[2] + 2.0 * a), look=(l[0] + 10 * wave(t, 4.8, 0.35), l[1] + 1.5 * wave(t, 4.8, 0.1, 2), l[2] + 3 * wave(t, 4.8, 0.2)))

    c.add("Idle", 4.8, stand, tune=idle)
    # Low, one blade ahead, the other drawn back beside the vials.
    ready = change(rest, hips=(0, -0.085, 0.0), turn=(30, 10, 0), spine=(-2, 14, 0), look=(0, 6, 4), shoulders=(4, 4),
                   right=right((-0.085, 0.690, 0.270), (0.10, 0.62, 0.78), (0.10, -0.78, 0.62), (-0.8, -0.8, 0.0)), left=left((0.225, 0.560, 0.075), (0.10, 0.10, 0.99), (0.25, -0.95, 0.10), (0.8, 0.0, -0.9)),
                   left_foot=dict(at=(0.105, -0.135), yaw=58, pitch=8), right_foot=dict(at=(-0.075, 0.130), yaw=0))

    def ready_tune(t, q):
        q = play(breathe(q, t, 2.2, 1.6, 0.8), t, 2.2, 1.3)
        h = q["hips"]
        return change(q, hips=(h[0] + 0.012 * wave(t, 2.2, 0.1), h[1] - 0.006 * wave(t, 2.2, 0, 2), h[2] + 0.006 * wave(t, 2.2, 0.3)))

    c.add("Ready", 2.2, ready, tune=ready_tune)

    def swing(length, far, lift, shift):
        def more(t, q):
            out = {}
            for side, s in (("right", -1), ("left", 1)):
                a = s * wave(t, length, shift)
                x, y, z = q[side]["at"]
                out[side] = dict(at=(x, y + lift * a * a, z + far * a))
            return change(q, **out)
        return more

    walk = dict(hips=(0, -0.012, 0), turn=(0, 2, 0), spine=(0, 2, 0), look=(0, 2, 0), right=right((-0.222, 0.505, 0.03), (-0.30, -0.35, 0.88), (-0.2, -0.92, -0.33)), left=left((0.222, 0.505, 0.03), (0.30, -0.35, 0.88), (0.2, -0.92, -0.33)))
    c.add("Walk", 1.05, walk, base="Walk_Loop", base_time=lambda t: t * long("Walk_Loop") / 1.05, tune=strut(1.05, 8, 5, 6, 0.012, line=0.45, more=swing(1.05, 0.075, 0.012, 0.75)))
    # Bent forward, the blades trailing behind her.
    run = dict(hips=(0, -0.03, 0), turn=(0, 6, 0), spine=(0, 10, 0), look=(0, 0, 0), right=right((-0.215, 0.545, -0.06), (-0.35, -0.55, -0.75), (-0.1, -0.75, 0.65), (-0.8, 0.2, -0.9)), left=left((0.215, 0.545, -0.06), (0.35, -0.55, -0.75), (0.1, -0.75, 0.65), (0.8, 0.2, -0.9)))
    c.add("Run", 0.66, run, base="Jog_Fwd_Loop", base_time=lambda t: t * long("Jog_Fwd_Loop") / 0.66, tune=strut(0.66, 6, 3, 4, 0.006, line=0.6, more=swing(0.66, 0.055, 0.01, 0.75)))

    # She talks with the point of a dagger, the other fist on her hip.
    hip = left((0.178, 0.565, 0.030), (0.42, -0.52, 0.74), (-0.55, -0.80, -0.25), (1.0, 0.1, -0.45))
    talk = change(stand, turn=(6, 0, -5), spine=(6, 0, 8), look=(-4, 4, -5), left=hip, right=right((-0.190, 0.640, 0.200), (0.10, 0.75, 0.65), (0.30, -0.60, 0.70), (-0.8, -0.9, -0.1)))
    point = change(talk, spine=(12, 5, 6), look=(-2, 6, -7), right=right((-0.130, 0.690, 0.285), (0.05, 0.12, 0.99), (0.1, -0.98, 0.1), (-0.8, -0.9, 0.0)))
    circle = change(point, look=(4, 5, -3), right=right((-0.165, 0.720, 0.265), (-0.30, 0.45, 0.84), (0.0, -0.88, 0.45), (-0.8, -0.9, 0.0)))
    shrug = change(talk, hips=(0.004, -0.040, 0), spine=(-4, -4, 2), look=(-8, 0, 8), shoulders=(10, 12), right=right((-0.265, 0.660, 0.140), (-0.65, 0.45, 0.60), (-0.35, -0.85, 0.30), (-0.6, -1.0, -0.3)), left=left((0.262, 0.655, 0.140), (0.65, 0.45, 0.60), (0.35, -0.85, 0.30), (0.6, -1.0, -0.3)))
    think = change(talk, look=(10, -4, -9), right=right((-0.075, 0.775, 0.165), (0.12, 0.98, 0.10), (0.75, -0.1, 0.65), (-0.8, -0.9, 0.1)))
    c.add("Talk", 5.0, Keys([(0, talk, "flow"), (0.55, point, "flow"), (0.95, circle, "flow"), (1.3, point, "flow"), (1.9, change(talk, look=(6, 3, -4)), "flow"), (2.5, shrug, "flow"), (2.95, change(shrug, look=(-6, 2, 9)), "flow"), (3.65, think, "flow"), (4.25, change(think, look=(-4, 2, -8), right=dict(thumb=(0.05, 0.98, 0.18))), "flow"), (5.0, talk, "flow")], loop=True),
          tune=lambda t, q: breathe(q, t, 2.5, 0.7, 0.4))

    # A salute with the blade at her brow that ends in a sweep to the side.
    brow = change(stand, hips=(0.012, -0.036, 0), spine=(-6, -2, 6), look=(2, 4, -9), right=right((-0.105, 0.830, 0.165), (0.30, 0.90, 0.30), (0.75, -0.35, 0.55), (-1.0, -0.4, 0.1)))
    sweep_ = change(stand, hips=(0.010, -0.066, 0.004), turn=(16, 6, -4), spine=(6, 14, 4), look=(-2, 10, -8), right=right((-0.315, 0.665, 0.130), (-0.80, 0.10, 0.60), (-0.45, -0.75, 0.40), (-0.6, -0.8, -0.5)), left=left((0.275, 0.520, -0.02), (0.86, -0.42, 0.28), (0.40, -0.85, -0.10)))
    c.add("Greet", 2.0, Keys([(0, stand), (0.45, brow, "flow"), (0.75, change(brow, look=(2, 6, -11)), "flow"), (1.1, sweep_, "flow"), (1.4, change(sweep_, look=(-2, 7, -10)), "flow"), (2.0, stand)]))

    # A dagger goes up, turns twice and lands in her hand again; then she leans in and winks along the blade.
    low = change(stand, spine=(4, 6, 6), look=(-4, 10, -4), right=right((-0.180, 0.600, 0.210), (0.05, 0.50, 0.86), (0.05, -0.86, 0.50), (-0.8, -0.7, -0.4)))
    up = change(low, hips=(0.014, -0.034, 0), spine=(2, -3, 7), look=(-8, -16, -4), right=right((-0.180, 0.690, 0.215), (0.05, 0.55, 0.83), (0.05, -0.83, 0.55), (-0.8, -0.7, -0.4)))
    under = change(up, look=(-8, -10, -5), right=dict(at=tuple(np.array(up["right"]["at"]) - (0, 0.030, 0))))
    caught = change(low, look=(-6, 6, -5), right=dict(at=tuple(np.array(low["right"]["at"]) - (0, 0.012, 0))))
    lean = change(stand, hips=(0.022, -0.055, 0.02), turn=(24, 8, -6), spine=(10, 14, 10), look=(-4, 6, -13), right=right((-0.060, 0.760, 0.235), (0.62, 0.72, 0.30), (0.45, -0.60, 0.65), (-1.0, -0.6, 0.0)), left=left((0.260, 0.530, -0.035), (0.84, -0.45, 0.30), (0.40, -0.85, -0.10)), left_foot=dict(yaw=40), right_foot=dict(pitch=10))
    c.add("Charm", 3.0, Keys([(0, stand), (0.36, low, "flow"), (0.56, up, "snap"), (0.82, under, "flow"), (1.12, change(up, right=dict(at=tuple(np.array(up["right"]["at"]) - (0, 0.012, 0)))), "flow"), (1.26, caught, "flow"), (1.66, lean, "flow"), (2.2, change(lean, look=(-2, 4, -15), hips=(0.024, -0.058, 0.024)), "flow"), (3.0, stand)]))

    def tossed(t, at):
        if not 0.56 < t < 1.14:
            return None
        s = (t - 0.56) / 0.58
        spot, turn = at("rest")
        across = turn[:, 0]
        return spot + np.array([0, 4 * 0.40 * s * (1 - s), 0]), juggle.turned_about(across, -720 * s) @ turn

    juggle.fly(c, "Charm", "DaggerR", tossed)

    # The left dagger goes into its sheath, the hand comes away with a vial, throws it up, catches it beside her ear and flings it.
    free = lambda at, fingers, palm, pole, grip, **k: hand("Left", at, fingers, palm, pole, grip, **k)
    away = change(ready, hips=(0, -0.07, -0.005), spine=(-6, 10, 2), look=(0, 6, 4), left=left((0.182, 0.575, -0.060), (-0.45, -0.80, -0.30), (0.70, -0.30, 0.65), (0.9, 0.3, -0.8)))
    take = change(away, turn=(24, 8, 0), spine=(-2, 10, 0), left=free((0.175, 0.560, 0.075), (-0.15, -0.90, 0.40), (-0.95, 0.10, -0.10), (1.0, 0.2, -0.6), 0.75))
    dip = change(ready, hips=(0, -0.095, 0), turn=(14, 8, 0), spine=(0, 10, 0), look=(4, 10, 2), left=free((0.165, 0.590, 0.200), (0.05, -0.05, 1.0), (0.05, 1.0, 0.05), (0.7, -0.9, -0.4), 0.60), right=right((-0.170, 0.640, 0.215), (-0.05, 0.62, 0.78), (0.0, -0.78, 0.62), (-0.9, -0.7, -0.1)))
    toss = change(dip, hips=(0, -0.045, -0.01), turn=(16, 0, 0), spine=(4, -3, 0), look=(8, -16, 0), left=free((0.170, 0.730, 0.205), (0.05, 0.25, 0.95), (0.05, 0.95, -0.25), (0.7, -0.9, -0.4), 0.10))
    wait = change(toss, hips=(0, -0.04, -0.03), turn=(-2, -2, 0), spine=(-2, -5, 0), look=(14, -20, 0), left=free((0.225, 0.840, 0.085), (0.20, 0.85, 0.45), (0.0, 0.45, 0.85), (0.9, -0.5, -0.3), 0.10))
    catch = change(wait, hips=(0, -0.055, -0.045), turn=(-14, -3, 0), spine=(-14, -6, -2), look=(6, -4, 0), left=free((0.255, 0.865, -0.020), (0.15, 0.85, -0.30), (-0.1, 0.40, 0.90), (1.0, -0.1, -0.5), 0.70), right=right((-0.130, 0.700, 0.285), (0.05, 0.45, 0.89), (0.0, -0.89, 0.45), (-0.9, -0.7, 0.0)))
    wind = change(catch, hips=(0, -0.065, -0.055), turn=(-26, -4, 0), spine=(-24, -8, -4), look=(0, 2, 0), left=free((0.265, 0.870, -0.085), (0.10, 0.70, -0.70), (-0.1, 0.70, 0.70), (1.0, 0.0, -0.4), 0.75))
    fling = change(wind, hips=(0, -0.095, 0.045), turn=(30, 14, 0), spine=(26, 14, 2), look=(0, 0, 0), shoulders=(12, 0), left=free((0.140, 0.800, 0.335), (-0.05, 0.25, 0.97), (-0.1, -0.95, 0.25), (0.9, -0.4, 0.0), 0.25), right=right((-0.275, 0.600, -0.03), (-0.86, 0.12, 0.45), (-0.45, -0.60, -0.62), (-0.8, 0.0, -0.9)), left_foot=dict(pitch=34))
    follow = change(fling, hips=(0, -0.105, 0.050), turn=(36, 18, 0), spine=(32, 18, 2), left=free((0.020, 0.690, 0.330), (-0.45, -0.35, 0.80), (-0.4, -0.75, -0.55), (0.9, -0.4, 0.1), 0.15))
    c.add("Strike", 2.5, Keys([(0, ready), (0.28, away, "flow"), (0.50, take, "flow"), (0.66, dip, "flow"), (0.80, toss, "snap"), (1.02, wait, "flow"), (1.26, catch, "flow"), (1.42, wind, "flow"), (1.56, fling, "snap"), (1.70, follow, "flow"), (2.06, away, "flow"), (2.5, ready)]))
    shaped, sheath = p.notes["sheath"]
    hips = p.sk.shaped[p.sk.names.index("Hips")]

    def put_away(t, at):
        if t < 0.16 or t > 2.22:
            return None
        spot, turn = at("rest")
        base, around = at("Hips")
        home, inside = base + around @ (shaped - hips), around @ sheath @ p.sk.rest[p.sk.names.index("WeaponL")].T
        s = float(smoothstep(0.16, 0.30, t) * smoothstep(2.22, 2.08, t))
        return lerp(spot, home, s), juggle.blended(turn, inside, s)

    juggle.fly(c, "Strike", "DaggerL", put_away)
    left_at = {}

    def vial_way(t, at):
        if t < 0.50 or t > 2.12:
            return None
        spot, still = at("rest")
        place, turn = at("WeaponL")
        held = place + np.array([0, 0.030, 0])
        if t < 0.80:
            s = float(smoothstep(0.50, 0.58, t))
            return lerp(spot, held, s), still
        if t < 1.26:
            s = (t - 0.80) / 0.46
            return juggle.thrown(left_at.setdefault("toss", held), held, s, 0.30), juggle.turned_about((1, 0, 0.2), 360 * s)
        if t <= 1.56:
            return held, np.eye(3)
        if t < 1.67:
            s = t - 1.56
            return left_at.setdefault("fling", held) + np.array([-0.4 * s, 0.4 * s, 13.0 * s]), juggle.turned_about((1, 0, 0), 900 * s)
        # The next one is ready at the belt.
        base, around = at("Hips")
        return lerp(base + around @ np.array([0.03, 0.03, 0.0]), spot, float(smoothstep(2.02, 2.12, t))), still

    juggle.fly(c, "Strike", "Vial", vial_way)

    # Both blades go up and cross above her with a hop.
    dip2 = change(stand, hips=(0.004, -0.085, 0), turn=(4, 4, 0), spine=(0, 12, 0), look=(0, 6, 0), right=right((-0.200, 0.560, 0.150), (-0.30, 0.30, 0.90), (-0.1, -0.92, 0.30)), left=left((0.200, 0.560, 0.150), (0.30, 0.30, 0.90), (0.1, -0.92, 0.30)))
    cross = change(stand, hips=(0.004, 0.030, 0), turn=(0, -4, 0), spine=(0, -10, 0), look=(0, -14, 0), shoulders=(16, 16), right=right((-0.110, 1.035, 0.115), (0.76, 0.62, 0.18), (-0.62, 0.76, 0.0), (-1.0, -0.1, 0.1)), left=left((0.110, 1.035, 0.090), (-0.76, 0.62, 0.18), (0.62, 0.76, 0.0), (1.0, -0.1, 0.1)), left_foot=dict(pitch=30, lift=0.03), right_foot=dict(pitch=30, lift=0.03))
    wide = change(cross, hips=(0.008, -0.030, 0), spine=(4, -9, 4), look=(-4, -10, -6), right=right((-0.270, 0.955, 0.080), (0.32, 0.90, 0.30), (-0.88, 0.36, -0.10), (-1.0, -0.4, 0.0)), left=left((0.270, 0.955, 0.080), (-0.32, 0.90, 0.30), (0.88, 0.36, -0.10), (1.0, -0.4, 0.0)), left_foot=dict(pitch=0, lift=0), right_foot=dict(pitch=0, lift=0))
    ahead = dict(shoulders=(6, 6), right=right((-0.170, 0.800, 0.235), (0.10, 0.95, -0.10), (0.10, 0.10, 0.99), (-1.0, -0.4, 0.0)), left=left((0.170, 0.800, 0.235), (-0.10, 0.95, -0.10), (-0.10, 0.10, 0.99), (1.0, -0.4, 0.0)))
    rise = change(dip2, hips=(0.004, -0.02, 0), spine=(0, 0, 0), look=(0, -6, 0), left_foot=dict(pitch=14), right_foot=dict(pitch=14), **ahead)
    fall = change(stand, spine=(2, 2, 6), **ahead)
    c.add("Cheer", 2.3, Keys([(0, stand), (0.34, dip2, "flow"), (0.52, rise, "flow"), (0.68, cross, "flow"), (0.92, change(wide, hips=(0.008, -0.05, 0)), "flow"), (1.2, change(wide, look=(4, -13, 4)), "flow"), (1.5, wide, "flow"), (1.86, fall, "flow"), (2.3, stand)]))
    juggle.settle(c, "DaggerR", "DaggerL", "Vial")
    p.clips = c
