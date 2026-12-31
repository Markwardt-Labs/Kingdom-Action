"""Ser Aldous Fenn, knight of Highcrown: tall, broad and calm, about forty, with a short beard, a steel breastplate over plain linen, a faded blue cloak and the only good boots."""
import math

import numpy as np

import faces
import flesh
import garments as g
import groom
import mane
import men
import squad
import surface
import whiskers
from cast import soldier
from finery import chain
from fitting import press, rigid, thinned
from skin import curve_distance, spline
from surface import lerp, smoothstep, sweep, unit

steel, dull, blue, faded, gold, dark = "#9ea3ac", "#6d727b", "#3a5784", "#5f7ba6", "#b08c46", "#2f221a"


def shaped(source, aim):
    """His body and the bones of his face: that of a man of forty who was handsome at twenty and has only gained by it. A long strong nose that was broken once, eyes that lie deep, high cheekbones and a square chin."""
    p = soldier.body(source, aim, "fenn",
                     dict(muscle=0.86, weight=0.56, height=0.66, proportions=0.85, age=0.10, details={
                         "torso/torso-vshape": 0.55, "torso/torso-scale-horiz": 0.6, "torso/torso-scale-depth": 0.35, "torso/measure-shoulder-dist": 0.6, "arms/upperarm-muscle": 0.5, "arms/upperarm-shoulder-muscle": 0.4, "neck/neck-scale-horiz": 0.8, "neck/neck-scale-depth": 0.4,
                         "head/head-diamond": 0.25, "forehead/forehead-temple": -0.35, "ears/ear-scale": -0.25,
                         "chin/chin-height": 0.30, "chin/chin-width": 0.10, "chin/chin-bones": 0.6, "chin/chin-prominent": 0.45, "chin/chin-jaw-drop": 0.25, "cheek/cheek-bones": 0.55, "cheek/cheek-volume": -0.15, "cheek/cheek-inner": -0.15,
                         "nose/nose-hump": 0.50, "nose/nose-greek": 0.35, "nose/nose-scale-vert": -0.10, "nose/nose-point": -0.05, "nose/nose-width1": 0.25, "nose/nose-width3": -0.15, "nose/nose-scale-depth": 0.10,
                         "eyes/eye-scale": 0.40, "eyes/eye-height2": 0.15, "eyes/eye-bag": 0.15, "eyebrows/eyebrows-trans": -0.20,
                         "mouth/mouth-scale-horiz": 0.15, "mouth/mouth-angles": 0.05, "mouth/mouth-upperlip-volume": 0.35, "mouth/mouth-upperlip-height": 0.15, "mouth/mouth-lowerlip-volume": 0.45, "mouth/mouth-lowerlip-height": 0.15}),
                     dict(skin="#c4875f", stubble=0.34, stubble_color="#4f3423", stubble_grain=0.45, blush=0.10, nose=0.10, flush=0.12, liner=0.30, lower_liner=0.10, socket=0.32, lips="#a5634f", lips_amount=0.32, roughness=0.50, shade="#7c4128",
                          face_shine=0.45, cavity=0.8, face_cavity=0.6, shine=0.18, matte=0.9, sun=28, hollow=0.3, form=0.9, face_form=1.0, form_shade="#7a5648",
                          brow=dict(color="#2c1b10", width=0.150, line=[(-0.64, 0.56), (-0.2, 0.65), (0.42, 0.75), (1.02, 0.56)], slant=0.9, grain=0.040, tufts=11, head=0.64, tail=0.42, fade=0.5, amount=0.92),
                          layers=[weathered, squad.wrinkled(0.42, 0.20), whiskers.shadow("#2e1d0e"), roots, scar, men.lids, men.folds, men.matte]),
                     eyes=dict(iris="#4f7089", sclera="#c4b8ac"), head=1.05, hands=1.12, feet=1.04, tall=1.94, seed=3, sole=0.026, lashes="", mood={"eyebrows-left-down": 0.05, "eyebrows-right-down": 0.05})
    p.mouth = faces.Mouth(source, p.h.v, ahead=0.0030)
    men.harden(p, jaw=0.4, chin=0.4, neck=0.8)
    skin = flesh.Flesh(p, loose=0)
    skin.finer(settled=False)
    face(skin)
    skin.done()
    p.eye_bones()
    return p


def face(f):
    """What makes his face his own, on a finer skin than the base mesh has."""
    skin = f.share("Head")
    # The brow, from which the forehead runs up smoothly.
    f.plate([("face", -0.30, 0.42), ("face", 0.30, 0.44), ("face", 0.72, 0.52), ("face", 1.25, 0.58), ("face", 1.75, 0.55), ("face", 2.15, 0.60), ("face", 2.15, 1.00), ("face", 1.30, 1.75), ("face", -0.30, 1.75)], (-0.024, 0.012, 0.009, 0.010, 0.016, -0.026, -0.036, -0.040, -0.001), 0.0032, where=skin)
    # The jaw muscle, and the jaw down to a square chin.
    f.plate([("side", -0.80, -2.85), ("side", -1.95, -2.35), ("side", -2.00, -1.05), ("side", -0.95, -1.10)], (0.014, 0.014, -0.022, -0.026), 0.0028, where=skin)
    f.plate([("face", 0.30, -3.55), ("side", -0.60, -3.05), ("side", -1.60, -2.60), ("side", -1.40, -2.10), ("face", 1.20, -2.60), ("face", 0.40, -2.95)], (0.010, 0.010, -0.016, -0.026, -0.026, -0.016), 0.0022, where=skin, facing=-0.3)
    f.lay(14)
    # Cheekbones that run back to the ears, the cheeks drawn in below them, and the temples above.
    for spot, radii, high in ((("face", 1.20, -0.72), (0.015, 0.009, 0.020), 0.0014), (("side", -0.35, -0.62), (0.018, 0.010, 0.017), 0.0030), (("side", -1.00, -0.50), (0.018, 0.010, 0.018), 0.0024), (("side", -1.65, -0.42), (0.018, 0.009, 0.016), 0.0012),
                              (("side", -0.55, -1.75), (0.022, 0.015, 0.024), -0.0030), (("side", -0.85, 0.75), (0.022, 0.018, 0.020), -0.0022)):
        f.lump(spot, radii, high, skin)
    # The chin is a round ball below a soft dip under the lip.
    f.furrow([("face", 0.60, -2.68), ("face", 0.30, -2.56), ("face", 0.0, -2.52)], (0.007, 0.010, 0.011), (0.0002, 0.0014, 0.0018), where=skin, power=1.8)
    f.lump(("face", 0.0, -3.05), (0.022, 0.015, 0.022), 0.0026, skin)
    f.lay(8)
    f.furrow([("side", -2.05, -2.60), ("side", -1.10, -3.30), ("side", -0.20, -3.75)], (0.008, 0.013, 0.008), (0.0008, 0.0026, 0.0010), where=f.share("Head", "Neck"))
    # The years have left a fold beside the nose, which the beard ends.
    f.furrow([("face", 0.50, -1.35), ("face", 0.78, -1.72), ("face", 0.98, -2.20), ("face", 1.02, -2.50)], (0.005, 0.008, 0.008, 0.006), (0.0004, 0.0010, 0.0008, 0.0001), where=skin)
    f.lay(8)
    for upper, lower in ((2.30, 1.40), (1.40, 0.60)):
        f.bridge(f.m[f.place(("face", 0.0, upper))], f.m[f.place(("face", 0.0, lower))], 0.005, 0.015, 160)
    broken(f)


def broken(f):
    """His nose was broken once and has healed a little to his left: the only thing about his face that is not alike on both sides."""
    x, y, z = ((f.base - f.eye * (0, 1, 1)) / f.eye[0]).T
    much = np.exp(-(x / 0.42) ** 2) * smoothstep(-0.05, 0.35, z) * f.share("Head")
    f.v[:, 0] += much * (0.0021 * np.exp(-((y + 0.55) / 0.42) ** 2) - 0.0008 * np.exp(-((y + 1.45) / 0.35) ** 2))
    f.measure()


def scar(painter):
    """A layer for the skin: an old cut that a blade left on his left side, through the brow and, where the lid was spared, on over the cheekbone."""
    side = smoothstep(0.0, 0.05, painter.x) * painter.front
    line = spline([(0.62, 1.22), (0.50, 0.86), (0.44, 0.48), (0.46, 0.00), (0.52, -0.52), (0.46, -0.92), (0.30, -1.34)], 60)
    far, along = curve_distance(painter.u + 0.015 * painter.noise(painter.c.p, 9), painter.v, line)
    there = side * np.maximum(smoothstep(0.0, 0.06, along) * smoothstep(0.32, 0.26, along), smoothstep(0.63, 0.70, along) * smoothstep(1.0, 0.86, along))
    painter.tint(np.exp(-(far / 0.085) ** 2) * there * 0.35, "#a8553f")
    painter.tint(np.exp(-(far / 0.032) ** 2) * there * 0.75, "#e2ab8a")
    painter.height -= np.exp(-(far / 0.040) ** 2) * there * 0.0009


def roots(painter):
    """A layer for the skin: short hairs along the hairline, or the swept back hair would end like a cap, and the close cropped hair around the ears."""
    x, high = painter.ax / painter.eye[0], painter.v
    angle = np.degrees(np.arctan2(painter.ax, painter.z - 0.35))
    front = np.interp(x, (0.0, 0.35, 0.9, 1.35, 1.65, 1.95, 2.1), (2.42, 2.60, 2.66, 2.45, 2.05, 1.35, 0.80))
    beside = np.interp(angle, (46, 54, 62, 84, 98, 108, 122, 180), (1.90, 1.00, 0.40, 0.40, 0.10, -0.80, -2.00, -2.40))
    edge = lerp(front, beside, smoothstep(46, 54, angle))
    rough = 0.10 * painter.noise(painter.c.p * (34, 6, 6), 1.0)
    painter.tint(smoothstep(-0.16, 0.14, high - edge + rough) * painter.head * (1 - painter.mask("ears")) * 0.82, "#33210f")


def weathered(painter):
    """A layer for the skin: the pores and the uneven color of a face that has been out in every weather."""
    p, noise = painter.c.p, painter.noise
    painter.height += painter.front * (0.00010 * noise(p, 34) + 0.00007 * noise(p, 71))
    painter.color *= (1 + painter.front * (0.030 * noise(p, 3.4) + 0.022 * noise(p, 26)))[:, None]
    # A little shade below the eyes, as of one who has the last watch.
    painter.tint(np.exp(-((painter.u + 0.12) / 0.55) ** 2 - ((painter.v + 0.46) / 0.10) ** 2) * painter.front * 0.20, "#7c4a3a")


def make(source, aim):
    p = shaped(source, aim)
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
    beard(p)
    g.hold(p, g.sword())
    return p


tones = ("#170e08", "#3d2817", "#6b4c31")


def hair(p):
    """Thick brown hair swept back from the brow: full on top, close at the sides, and over the ears down to the nape. It is grey at the temples, and one lock never stays where he combs it."""
    line = ((0, 8, 18, 28, 37, 46, 55, 62, 69, 76, 84, 92, 100, 108, 116, 130, 180), (38, 41, 44, 43, 37, 28, 17, 6, -3, 1, 6, 6, 2, -8, -20, -34, -38))
    m = mane.Mane(p, tones, line, seed=9, cap=0.90)
    edge = lambda a: float(np.interp(abs(a), *line))

    def back(t, up, end=1.0):
        """From the hairline to the nape: t is 0 in the middle, 1 right above the ears and negative on the right."""
        s, k = np.sign(t) or 1.0, abs(t)
        a = 66 * k ** 0.92
        # Full above the brow, where it is combed a little to his right, and close at the sides.
        full, aside = lerp(1.0, 0.0, smoothstep(0.25, 0.85, k)), -9 * (1 - k)
        stops = [(s * a, edge(a) - 2, -0.004), (s * a + aside * 0.3, edge(a) + lerp(8, 5, k), lerp(0.004, 0.017, full) + up), (s * lerp(a, 90, 0.42) + aside, lerp(edge(a) + 28, 9, k), lerp(0.005, 0.024, full) + up),
                 (s * 90, 90 - 80 * k, lerp(0.005, 0.020, full) + up), (s * (180 - 62 * k), 38 - 33 * k, lerp(0.006, 0.012, full) + up * 0.8), (s * (180 - 60 * k), 4 - 14 * k, 0.007 + up * 0.7), (s * (180 - 56 * k), -19 - 4 * k, 0.006 + up * 0.6), (s * (180 - 54 * k), -35 + 4 * k, 0.007 + up * 0.8)]
        if k < 0.02:
            stops.pop(3)
        q = m.over(stops)
        return q[: int(round(end * (len(q) - 1))) + 1]

    # Close to the neck, so that nothing shows below the ends of the rest.
    m.sheet([m.over([(a, 8, -0.003), (a, -14, 0.004), (a, -38, 0.005)]) for a in (118, 138, 159, 180, 201, 222, 242)], 0.017, 0.008, strand=0.006, rows=20, split=0.55, point=0.40, ragged=0.20, blunt=1.6, dark=0.04, shade=0.70)
    detail = dict(carve=0.46, hook=0.006, dark=0.045, loose=0.30, root=0.016)
    # Three coats, each shorter than the one below it, so that their ends lie over each other like feathers.
    for up, end, shade in ((0.000, 1.0, 0.80), (0.0045, 0.84, 0.92), (0.0090, 0.66, 1.0)):
        for s in (1, -1):
            silver(m.sheet([back(s * t, up * 0.5, end) for t in (0.44, 0.58, 0.72, 0.86, 1.0)], 0.017, 0.0085, strand=0.0060, rows=38, split=0.50, point=0.40, ragged=0.16, blunt=1.6, first=0.70, flick=0.003, shade=shade, **detail), 0.80)
        m.sheet([back(t, up, end) for t in (-0.52, -0.39, -0.26, -0.13, 0.0, 0.13, 0.26, 0.39, 0.52)], 0.027, 0.013, strand=0.0082, rows=46, split=0.52, point=0.34, ragged=0.16, blunt=1.7, first=0.65, wave=0.004, length=0.20, turn=2.0, flick=0.004, shade=shade, **detail)
    # The lock that falls into his forehead.
    for a, to, low, up, wide in ((14, -9, 24, 0.024, 0.014), (19, -1, 29, 0.022, 0.011), (8, -15, 30, 0.023, 0.009)):
        m.lock(m.over([(a + 6, 74, 0.014), (a + 3, 62, up), (a - 2, 52, up + 0.003), (lerp(a, to, 0.55), 44, up - 0.002), (to, low + 8, 0.011), (to + 2, low, 0.005)]), wide, 0.008, start=0.35, point=0.6, segments=24, strand=0.005, carve=0.40, dark=0.02)
    # Combed hair as short as this gleams less than a mane.
    m.dulled(0.5)
    m.h.add()
    groom.rounded(p, m.h.pieces, 0.45)


def silver(pieces, most, seed=4):
    """Turns some of the locks grey, one more than the other."""
    r = np.random.default_rng(seed)
    for piece in pieces:
        c = piece.looks["colors"]
        grey = c[:, :3].mean(1, keepdims=True) * np.array([1.55, 1.50, 1.45])
        c[:, :3] = lerp(c[:, :3], np.clip(grey, 0, 1), most * r.uniform(0.0, 1.0))


def beard(p):
    """A short full beard, kept as well as a camp allows, with some grey beside the chin, and heavy brows."""
    w = whiskers.Whiskers(p, tones, seed=5)
    whiskers.trimmed(w)
    chin = [q for q in w.h.pieces if 0.016 < abs(q.path[0, 0]) < 0.034 and q.path[0, 1] < w.eye[1] - 2.3 * w.size]
    silver(chin, 0.35)
    whiskers.brows(w, ((-0.64, 0.57), (-0.20, 0.66), (0.42, 0.76), (1.04, 0.56)), gap=(0.64, 0.68))
    w.add()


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
    # Hammered steel spans the breast in one even plane on each side of the ridge and shows nothing of what lies below it.
    q = plate.v.copy()
    x, y = np.abs(q[:, 0]), q[:, 1] - p.y("bust")
    even = smoothstep(0.012, 0.045, x) * smoothstep(0.215, 0.165, x) * smoothstep(-0.20, -0.12, y) * smoothstep(0.17, 0.09, y) * smoothstep(0.0, 0.05, q[:, 2] - p.joint["UpperChest"][2])
    plate.smooth(500, 0.6, even)
    plate.v[:, 2] += 0.014 * even
    spots, normals, _ = p.body.nearest(plate.v)
    plate.v += normals * np.maximum(0.007 - ((plate.v - spots) * normals).sum(1), 0)[:, None] * smoothstep(0, 0.3, even)[:, None]
    plate.smooth(6, 0.5, even)
    # The skin's mesh is so narrow at the tips of the breast that smoothing leaves a point there, so the plate gets the even curve of what lies around them.
    moved, by = p.source.target("breast/nipple-point-decr")
    tip = np.average(np.abs(p.h.v[moved]), axis=0, weights=np.linalg.norm(by, axis=1))
    for sign in (1, -1):
        x, y = plate.v[:, 0] * sign - tip[0], plate.v[:, 1] - tip[1]
        far = np.where(plate.v[:, 2] > p.joint["UpperChest"][2], np.hypot(x, y), 1.0)
        curve = np.stack([(x / 0.07) ** i * (y / 0.07) ** j for i in range(4) for j in range(4 - i)], 1)
        ring = (far > 0.030) & (far < 0.070)
        plate.v[:, 2] = lerp(plate.v[:, 2], curve @ np.linalg.lstsq(curve[ring], plate.v[ring, 2], rcond=None)[0], smoothstep(0.050, 0.032, far))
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
    fold = squad.scarf(p, blue, (path, out), thick=0.019, wide=2.0, turns=4, deep=2.0, tilt=-24, around=26, seed=4, material="cloth", color2=faded)
    ring = squad.neck_ring(p, -0.118, 0.018, (0.160, 0.158, 0.112), side=0.004, lift=0.040, count=96)
    # It hangs over the armor and never through it.
    under = p.limb_body("", "torso_legs")
    around = surface.join([surface.Piece(q.v, q.f, p.pad(q.w)) for q in (under, *armor)])
    around = surface.Body(around.v, around.f, around.w)
    r = np.random.default_rng(2)
    worn = np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, 14), r.uniform(0, 0.045, 14))
    g.panel(p, "Cloak", (94, 266), 0, 1.29 * p.grown, flare=1.0, cut=lambda v: np.interp(v, [0, 0.10, 0.22, 0.5, 1], [1.02, 1.16, 1.30, 1.66, 2.15]), columns=45, rows=26, chains=7, joints=6, folds=4.0, fold_depth=0.034, clear=0.046, still=0.24, clings=True, out=0.13, path=ring, parent="UpperChest", body=around, seed=2,
            hem=lambda u: np.interp(u, np.linspace(0, 1, 40), worn), material="cloth", color=blue, color2=faded, fade=(0.0, 0.5), wear=0.5, dirt=0.8)
    pins = []
    for sign in (1, -1):
        k = int(np.argmin(np.where(path[:, 2] > p.joint["Neck"][2], np.abs(path[:, 0] - sign * 0.072), 9)))
        w = p.body.nearest(path[k:k + 1])[2][0]
        away = unit(out[k] * 0.8 + np.array([0, 0.2, 0.6]))
        p.place(g.disc(0.023, 0.009, material="gold", color=gold, wear=0.8), path[k] + away * 0.026, out=away, lift=0.0, snap=False, w=w)
        pins.append((path[k] + away * 0.034, w))
    (a, wa), (b, wb) = pins
    cloth = surface.Body(fold.v, fold.f, fold.w)
    t = np.linspace(0, 1, 25)
    for deep in (0.018, 0.040):
        line = np.array([lerp(a, b, x) + np.array([0, -deep, 0.012]) * math.sin(math.pi * x) for x in t])
        # It lies on the folds of the cloth and never in them.
        over = np.array([(cloth.outer(q - (0, 0, 0.1), np.array([0, 0, 1.0]), 0.3) or 0.0) - 0.1 + 0.009 for q in line])
        over = np.maximum(over, 0) * smoothstep(0, 0.08, np.minimum(t, 1 - t))
        line[:, 2] += np.maximum(mane.even(np.max([np.roll(over, k) for k in (-1, 0, 1)], axis=0), 3), over)
        chain(p, line, np.array([lerp(wa, wb, x) for x in t]), link=0.012, wire=0.0019, material="gold", color=gold)


beats = {"Swing": 0.41, "BlockHit": 0.05, "Point": 0.5, "Fall": (0.09, 0.8, 1.12, 2.95), "LeapCut": 0.86, "SpinCut": (0.52, 0.80), "SlideCut": 0.52, "Riposte": (0.12, 0.42), "Flurry": (0.30, 0.64, 1.02, 1.44), "LockBreak": 0.32, "Flung": (0.06, 0.54), "LastBlow": (0.10, 1.06, 2.52)}


def acts(p, libraries):
    """A man who has long stopped being in a hurry: upright, no wasted movement, and nobody gets past him."""
    import brawls
    from act import breathe, change
    from brawls import told
    from fights import Fighter, nudge, shake
    from gestures import bump
    from moves import wave
    from squad import free, stood_easy

    f = Fighter(p, libraries, 0.775, squad.held_up)
    on_belt = free((0.158, 0.606, 0.092), (-0.62, -0.45, 0.62), (-0.55, 0.1, -0.8), (1.0, 0.05, -0.55), 0.45, hips=1.0)
    stand = change(f.rest, slant=squad.aslant, hips=(-0.008, -0.010, 0.0), turn=(5, 0, 2), spine=(-3, 1, -3), look=(1, 3, 0), shoulders=(-5, -5), left=on_belt,
                   left_foot=dict(at=(0.098, 0.045), yaw=24), right_foot=dict(at=(-0.078, -0.022), yaw=-13))
    stand["shaft"] = stood_easy(f, stand, out=9.0)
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
    dead = fallen(f, ready)
    knees = dict(left_foot=dict(at=(0.088, -0.250), lift=0.0, yaw=-8, pitch=79, pole=(0.35, -0.6, 1)), right_foot=dict(at=(-0.088, -0.260), lift=0.0, yaw=10, pitch=80, pole=(-0.35, -0.6, 1)))
    planted = lambda y, z, lean=0.16: dict(at=(-0.004, y, z), along=(0.02, -1.0, lean), edge=(0, -lean, -1.0), on="world", left=-0.072, right_pole=(-0.9, -0.38, -0.30), left_pole=(0.9, -0.38, -0.30))
    struck = told(f, change(ready, hips=(-0.010, -0.075, -0.075), turn=(18, 24, -3), spine=(-4, 30, -4), look=(4, 34, 4), shoulders=(10, 10), shaft=dict(at=(-0.190, 0.600, 0.190), along=(-0.25, 0.10, 0.95), edge=(0, -0.95, 0.1)), left=free((0.075, 0.600, 0.130), (-0.85, -0.1, 0.4), (-0.4, 0.0, -0.9), (0.9, -0.4, -0.3), 0.3), right_foot=dict(pitch=-16, lift=0.004)))
    back = told(f, change(struck, hips=(-0.004, -0.105, -0.095), turn=(16, 18, -5), spine=(-2, 26, -6), look=(2, 12, 0), shaft=dict(at=(-0.165, 0.560, 0.200), along=(0.0, -0.55, 0.83)), left_foot=dict(at=(a["at"][0], a["at"][1] - 0.075), pitch=14), right_foot=dict(pitch=0)))
    one = change(ready, hips=(0.004, -0.255, -0.060), turn=(10, 20, 0), spine=(-2, 26, 0), look=(0, 14, 0), shoulders=(8, 8), clasp=1.0, shaft=planted(0.455, 0.255, 0.30), left_foot=dict(at=(0.088, -0.270), yaw=14, pitch=74, lift=0.0, pole=(0.25, -0.5, 1)), right_foot=dict(at=b["at"], yaw=-4, pitch=0, lift=0.0, pole=(-0.25, 0, 1)))
    both = change(one, hips=(0.0, -0.310, -0.085), turn=(4, 16, 0), spine=(0, 22, 0), look=(0, 10, 0), shaft=planted(0.408, 0.215, 0.20), **knees)
    last = change(both, hips=(0.0, -0.285, -0.070), turn=(4, 8, 0), spine=(0, 8, 0), look=(0, -12, 2), shaft=planted(0.412, 0.205, 0.20))
    slump = change(both, hips=(0.003, -0.356, -0.110), turn=(3, 14, 2), spine=(0, 27, 3), look=(4, 58, 9), shoulders=(8, 8), shaft=planted(0.388, 0.170, 0.10))
    between = lambda t: brawls.mixed(last, slump, t)
    slack = change(slump, look=(3, 50, 6), spine=(0, 29, 3))
    keys = [(0, ready), (0.09, struck, "snap"), (0.42, back, "flow"), (0.78, one, "flow"), (1.12, both, "flow"), (1.52, last, "hold"), (1.72, between(0.35), "flow"), (1.92, between(0.75), "flow"), (2.12, slack, "flow"), (2.45, slump, "hold")]
    f.flail("Fall", keys + topple(f, slump, dead, 2.45), hips=0, spine=0, look=0, floor=lambda t: ("knees", "legs") if t < 2.6 else ("trunk", "legs", "arms"), free=0.52,
            steps=[("left_foot", 0.12, 0.40, a["at"], (a["at"][0], a["at"][1] - 0.075), a["yaw"], a["yaw"], 0.03)], tune=lambda t, q: nudge(q, spine=(0, shake(t, 0.09, 3) + shake(t, 0.80, 3) + shake(t, 2.95, 2), 0)))
    duel(f, ready)
    p.clips = f.clips


def duel(f, ready):
    """His last fight: nothing hurried and nothing wasted, against somebody twice his weight."""
    import brawls
    from act import breathe, change
    from fights import nudge, shake, tremble
    from gestures import bump
    from limbs import Grip, Limbs, legs, wheeled
    from moves import wave

    arms = Limbs(f)
    grip = Grip(arms, -0.095, (0.8, -0.7, -0.1))
    both, alone, kept = grip.both, grip.alone, grip.kept
    ready = {**ready, "far": -0.095, "share": 0.0, "elbow": (0.8, -0.7, -0.1)}
    (lx, lz), (rx, rz) = ready["left_foot"]["at"], ready["right_foot"]["at"]
    foot = lambda x, z, yaw=0, lift=0.0, pitch=0, pole=None: dict(at=(x, z), yaw=yaw, lift=lift, pitch=pitch, **({"pole": pole} if pole else {}))
    balance = dict(swing=20, out=42, turn=10, bend=55, palm=50, flex=4, grip=0.35)
    guarding = dict(swing=30, out=20, turn=44, bend=88, palm=20, flex=8, grip=0.4)

    # The salute, and then the point of the blade: you.
    upright = change(ready, hips=(0.0, -0.008, -0.010), turn=(12, -2, 0), spine=(-6, -3, 0), look=(0, 0, 0), shoulders=(0, 2), left_foot=foot(0.078, -0.030, 34), right_foot=foot(-0.060, 0.035, -4))
    salute = alone(upright, dict(swing=42, out=2, turn=52, bend=118, along=(0.10, 0.99, 0.10)), dict(swing=-4, out=14, turn=26, bend=22, palm=25, flex=10, grip=0.5))
    bowed = nudge(salute, look=(0, 13, 0), spine=(0, 5, 0))
    swept = alone(nudge(upright, turn=(-12, 0, 0), spine=(-10, 0, 0), look=(4, -4, 0)), dict(swing=12, out=46, turn=-8, bend=24, along=(-0.55, -0.35, 0.76)), dict(swing=4, out=16, turn=28, bend=34, palm=25, flex=10, grip=0.5))
    pointed = alone(change(ready, hips=(0.0, -0.040, 0.028), turn=(34, 3, 0), spine=(14, 0, 0), look=(0, -9, 0), shoulders=(0, 8), right_foot=foot(-0.060, 0.150, 0)), dict(swing=74, out=-2, turn=0, bend=6, along=(0.04, 0.20, 0.98)), dict(swing=-14, out=24, turn=24, bend=42, palm=25, flex=8, grip=0.6), "world")
    f.flail("Challenge", [(0, ready), (0.50, salute, "flow"), (0.72, bowed), (1.02, salute), (1.30, swept, "flow"), (1.62, pointed, "snap"), (1.78, nudge(pointed, hips=(0, 0.003, -0.004), look=(0, 2, 0))), (2.12, nudge(pointed, look=(0, -2, 0))), (2.5, ready)], hips=0.05, spine=0.03, look=0.03, tune=kept(lambda t, q: nudge(q, spine=(0, 1.2 * wave(t, 1.25), 0))),
            steps=[("right_foot", 0.12, 0.40, (rx, rz), (-0.060, 0.035), 0, -4, 0.03), ("left_foot", 0.20, 0.50, (lx, lz), (0.078, -0.030), 54, 34, 0.03), ("right_foot", 1.34, 1.60, (-0.060, 0.035), (-0.060, 0.150), -4, 0, 0.045), ("left_foot", 1.30, 1.52, (0.078, -0.030), (lx, lz), 34, 54, 0.03), ("right_foot", 2.18, 2.38, (-0.060, 0.150), (rx, rz), 0, 0, 0.02)])

    # Out of the way: low, to his left, the blade drawn after him. The feet leave the ground while the body is carried.
    dip = alone(change(ready, hips=(0.030, -0.120, -0.010), turn=(14, 12, 6), spine=(-6, 12, 6), look=(-6, 2, 0), left_foot=foot(lx, lz, 60), right_foot=foot(rx, rz, 0, 0, 12)), dict(swing=20, out=30, turn=10, bend=52, along=(-0.55, 0.10, 0.83)), guarding)
    fly = alone(change(ready, hips=(0.045, -0.105, 0.0), turn=(-26, 18, 16), spine=(-16, 16, 10), look=(-14, 2, 4), left_foot=foot(0.180, 0.010, 40, 0.055, 4), right_foot=foot(-0.090, 0.030, -20, 0.030, 40)), dict(swing=2, out=52, turn=4, bend=16, along=(-0.72, -0.18, 0.67)), balance)
    caught = alone(change(ready, hips=(0.075, -0.170, 0.0), turn=(-32, 20, 10), spine=(-14, 18, 4), look=(-10, 2, 0), left_foot=foot(0.190, 0.020, 30, 0, 0, (0.4, 0, 1)), right_foot=foot(-0.105, -0.030, -40, 0, 26)), dict(swing=-14, out=44, turn=8, bend=18, along=(-0.60, -0.25, 0.76)), dict(balance, swing=48, bend=70))
    f.flail("Evade", [(0, ready), (0.10, dip, "flow"), (0.25, fly, "flow"), (0.40, caught, "flow"), (0.50, nudge(caught, hips=(-0.012, 0.012, 0)), "flow"), (0.70, ready)], hips=0.0, spine=0.02, look=0.03, tune=kept(),
            steps=[("left_foot", 0.10, 0.38, (lx, lz), (0.190, 0.020), 60, 30, 0.02), ("right_foot", 0.14, 0.42, (rx, rz), (-0.105, -0.030), 0, -40, 0.02), ("left_foot", 0.56, 0.69, (0.190, 0.020), (lx, lz), 30, 54, 0.03), ("right_foot", 0.46, 0.60, (-0.105, -0.030), (rx, rz), -40, 0, 0.035)])

    crouched = alone(change(ready, hips=(0.0, -0.135, 0.020), turn=(22, 16, 0), spine=(-8, 14, 0), look=(0, 0, 0), right_foot=foot(rx, rz, 0, 0, 14)), dict(swing=34, out=20, turn=28, bend=86, along=(0.10, 0.62, 0.78)), guarding)
    sprung = alone(change(ready, hips=(0.0, -0.010, -0.040), turn=(20, 16, 0), spine=(-8, 10, 0), look=(0, 6, 0), left_foot=foot(0.095, -0.115, 40, 0.085, 28), right_foot=foot(-0.070, 0.165, 0, 0.075, -14)), dict(swing=58, out=18, turn=24, bend=44, along=(0.05, 0.45, 0.89)), dict(balance, swing=52, out=36, bend=40))
    skid = alone(change(ready, hips=(0.0, -0.150, 0.010), turn=(24, 26, 0), spine=(-8, 20, 0), look=(0, -4, 0), left_foot=foot(lx, lz - 0.075, 50, 0, 22), right_foot=foot(rx, rz, 0)), dict(swing=48, out=16, turn=30, bend=62, along=(0.05, 0.40, 0.92)), dict(balance, swing=-10, out=34, bend=40))
    f.flail("EvadeBack", [(0, ready), (0.11, crouched, "flow"), (0.26, sprung, "flow"), (0.43, skid, "flow"), (0.52, nudge(skid, hips=(0, 0.010, 0)), "flow"), (0.70, ready)], hips=0.0, spine=0.02, look=0.02, tune=kept(),
            steps=[("left_foot", 0.54, 0.67, (lx, lz - 0.075), (lx, lz), 50, 54, 0.03)])

    # The leap: two strides, up with both hands behind the head, and everything into the cut.
    stride = both(change(ready, hips=(0.0, -0.055, 0.050), turn=(-8, 14, 0), spine=(-6, 12, 0), look=(0, 0, 0), left_foot=foot(0.055, 0.165, 6, 0.020, -8), right_foot=foot(-0.060, -0.140, -12, 0, 44)), dict(swing=18, out=26, turn=26, bend=92, along=(-0.20, 0.96, 0.15)))
    gathered = both(change(ready, hips=(0.0, -0.135, 0.015), turn=(8, 18, 0), spine=(-2, 18, 0), look=(0, -8, 0), left_foot=foot(0.060, -0.070, 10, 0.045, 38), right_foot=foot(-0.055, 0.075, 0, 0, 6)), dict(swing=22, out=26, turn=24, bend=84, along=(-0.20, 0.80, -0.56)))
    risen = both(change(ready, hips=(0.0, 0.030, 0.030), turn=(-10, -4, 0), spine=(-6, -14, 0), look=(0, 6, 0), shoulders=(12, 14), left_foot=foot(0.070, 0.115, 6, 0.190, 26, (0.2, 0.2, 1)), right_foot=foot(-0.060, -0.050, -8, 0.045, 58)), dict(swing=134, out=14, turn=14, bend=70, along=(0.05, 0.25, -0.97)), pole=(0.7, 0.2, 0.6))
    peak = both(change(risen, hips=(0.0, 0.050, 0.020), turn=(-12, -8, 0), spine=(-6, -22, 0), look=(0, 18, 0), left_foot=foot(0.080, 0.120, 6, 0.250, 24, (0.3, 0.3, 1)), right_foot=foot(-0.070, -0.170, -10, 0.190, 70)), dict(swing=152, out=12, turn=14, bend=96, along=(0.05, -0.45, -0.89)), pole=(0.7, 0.3, 0.6))
    falling = both(change(peak, hips=(0.0, 0.010, 0.035), turn=(-4, 10, 0), spine=(-2, 4, 0), look=(0, 22, 0), left_foot=foot(0.085, 0.175, 6, 0.070, -8), right_foot=foot(-0.075, -0.150, -14, 0.070, 50)), dict(swing=132, out=4, turn=14, bend=46, along=(0.0, 0.92, 0.10)), pole=(0.8, -0.2, 0.4))
    cloven = both(change(ready, hips=(0.0, -0.190, 0.055), turn=(6, 26, 0), spine=(2, 30, 0), look=(0, 0, 0), shoulders=(0, 0), left_foot=foot(0.090, 0.200, 8, 0, 0, (0.3, 0, 1)), right_foot=foot(-0.085, -0.165, -26, 0, 42)), dict(swing=56, out=2, turn=26, bend=16, along=(0.0, -0.10, 0.99)), pole=(0.8, -0.6, 0.0))
    sunk = both(change(cloven, hips=(0.0, -0.225, 0.050), spine=(2, 36, 0)), dict(swing=36, out=3, turn=30, bend=16, along=(0.0, -0.45, 0.89)))
    up = both(change(ready, hips=(0.0, -0.110, 0.020), turn=(12, 14, 0), spine=(-2, 18, 0), look=(0, 2, 0), left_foot=foot(0.090, 0.200, 8), right_foot=foot(-0.085, -0.165, -26, 0, 14)), dict(swing=22, out=14, turn=36, bend=62, along=(0.0, 0.42, 0.90)))
    # He comes down on the other foot than he began with, so the last steps change them back.
    f.flail("LeapCut", [(0, ready), (0.16, stride, "flow"), (0.34, gathered, "flow"), (0.46, risen, "flow"), (0.62, peak, "flow"), (0.78, falling, "flow"), (0.86, cloven, "flow"), (0.93, sunk), (1.02, nudge(sunk, hips=(0, 0.006, 0)), "flow"), (1.16, up, "flow"), (1.4, ready)], hips=0.0, spine=0.02, look=0.02,
            tune=kept(lambda t, q: nudge(q, spine=(0, shake(t, 0.87, 3), 0))),
            steps=[("left_foot", 1.06, 1.24, (0.090, 0.200), (lx, lz), 8, 54, 0.04), ("right_foot", 1.18, 1.37, (-0.085, -0.165), (rx, rz), -26, 0, 0.04)])

    # Once around with the blade behind him, the cut out of the turn, and the back of it on the way home.
    wound = both(change(ready, hips=(-0.010, -0.090, 0.0), turn=(-26, 8, 0), spine=(-26, 8, 0), look=(4, 2, 0), left_foot=foot(lx, lz, 20, 0, 12), right_foot=foot(rx, rz, -8)), dict(swing=14, out=36, turn=26, bend=80, along=(-0.55, 0.62, -0.56)))
    spun = lambda degrees, low=-0.085: both(wheeled(change(ready, hips=(0.0, low, 0.030), turn=(-10, 8, 0), spine=(-26, 6, 0), look=(26, 2, 0), left_foot=foot(0.060, -0.030, 6), right_foot=foot(-0.050, 0.120, 0)), degrees, (-0.02, 0.06)), dict(swing=20, out=48, turn=14, bend=46, along=(-0.78, 0.20, -0.59)))
    first, second = spun(120, -0.070), spun(240)
    first = change(first, left_foot=dict(lift=0.05, pitch=18), right_foot=dict(pitch=26))
    second = change(second, left_foot=dict(lift=0.0, pitch=20), right_foot=dict(lift=0.05, pitch=20))
    whole = lambda q: {**q, "turn": (q["turn"][0] + 360, *q["turn"][1:]), "look": (q["look"][0] + 360, *q["look"][1:]), "left_foot": {**q["left_foot"], "yaw": q["left_foot"]["yaw"] + 360}, "right_foot": {**q["right_foot"], "yaw": q["right_foot"]["yaw"] + 360}}
    wide = change(ready, hips=(0.0, -0.130, 0.050), turn=(14, 14, 2), spine=(6, 14, 2), look=(0, 2, 0), left_foot=foot(lx, lz - 0.010, 50, 0, 20), right_foot=foot(rx - 0.010, rz + 0.075, 4))
    cut = both(whole(wide), dict(swing=66, out=20, turn=30, bend=14, along=(-0.20, -0.02, 0.98)))
    across = both(whole(change(wide, turn=(40, 14, 3), spine=(28, 14, 4), hips=(0.012, -0.132, 0.045))), dict(swing=62, out=-16, turn=50, bend=44, along=(0.80, 0.10, 0.60)))
    cocked = both(whole(change(wide, turn=(48, 10, 3), spine=(30, 8, 3), hips=(0.014, -0.110, 0.025), right_foot=foot(rx - 0.010, rz + 0.075, 10))), dict(swing=58, out=-20, turn=56, bend=84, along=(0.72, 0.52, -0.46)))
    back = both(whole(change(wide, turn=(16, 14, 0), spine=(-6, 14, 0), hips=(-0.002, -0.140, 0.058))), dict(swing=68, out=10, turn=30, bend=18, along=(0.16, 0.06, 0.98)))
    beyond = alone(whole(change(wide, turn=(-6, 12, -2), spine=(-26, 12, -2), hips=(-0.014, -0.125, 0.045))), dict(swing=48, out=52, turn=-6, bend=20, along=(-0.88, 0.10, 0.46)), balance)
    f.flail("SpinCut", [(0, ready), (0.12, wound, "flow"), (0.27, first, "flow"), (0.40, second, "flow"), (0.52, cut, "flow"), (0.60, across, "flow"), (0.69, cocked, "flow"), (0.80, back, "snap"), (0.88, beyond, "flow"), (1.1, whole(ready))], hips=0.0, spine=0.0, look=0.0, tune=kept(),
            steps=[("right_foot", 0.94, 1.07, (rx - 0.010, rz + 0.075), (rx, rz), 364, 360, 0.02)])

    # Below the axe: down on both knees, far back, and the blade goes through the leg beside him.
    dive = both(change(ready, hips=(0.0, -0.110, 0.045), turn=(-10, 18, 0), spine=(-6, 14, 0), look=(0, 4, 0), left_foot=foot(0.070, 0.050, 6, 0.045, 30), right_foot=foot(-0.070, -0.110, -8, 0, 46)), dict(swing=16, out=34, turn=22, bend=78, along=(-0.62, 0.60, 0.50)))
    shins = dict(left_foot=foot(0.105, -0.200, -6, 0, 82, (0.45, -0.6, 1)), right_foot=foot(-0.105, -0.205, 6, 0, 82, (-0.45, -0.6, 1)))
    slide = alone(change(ready, hips=(0.0, -0.350, -0.030), turn=(-14, -38, 0), spine=(-8, -20, 0), look=(-6, -26, 0), shoulders=(4, 4), **shins), dict(swing=30, out=70, turn=-6, bend=26, along=(-0.90, 0.10, 0.40)), dict(swing=-20, out=48, turn=4, bend=30, palm=60, flex=-14, grip=0.1))
    under = alone(nudge(slide, turn=(10, -4, 0), hips=(0, -0.004, 0)), dict(swing=44, out=62, turn=6, bend=14, along=(-0.72, 0.02, 0.70)), dict(swing=-26, out=46, turn=4, bend=26, palm=60, flex=-14, grip=0.1))
    sliced = alone(change(slide, turn=(18, -28, 0), spine=(18, -10, 0), look=(10, -12, 0)), dict(swing=60, out=2, turn=34, bend=22, along=(0.35, -0.02, 0.94)), dict(swing=-22, out=48, turn=4, bend=30, palm=60, flex=-14, grip=0.1))
    rise = alone(change(ready, hips=(0.0, -0.235, -0.010), turn=(30, 14, 4), spine=(14, 14, 4), look=(30, 0, 0), left_foot=foot(0.100, -0.200, 30, 0, 72, (0.3, -0.5, 1)), right_foot=foot(-0.085, 0.110, 10)), dict(swing=46, out=8, turn=42, bend=62, along=(0.40, 0.30, 0.86)), balance)
    turning = alone(change(ready, hips=(0.0, -0.120, 0.0), turn=(34, 12, 2), spine=(10, 12, 2), look=(26, 2, 0), left_foot=foot(lx, lz, 60, 0.045, 14), right_foot=foot(rx, rz, 10, 0, 16)), dict(swing=34, out=18, turn=32, bend=80, along=(0.05, 0.62, 0.78)), guarding)
    f.flail("SlideCut", [(0, ready), (0.16, dive, "flow"), (0.30, slide, "flow"), (0.44, under, "flow"), (0.54, sliced, "snap"), (0.66, nudge(sliced, turn=(4, 16, 0), hips=(0, 0.010, 0)), "flow"), (0.82, rise, "flow"), (0.98, turning, "flow"), (1.2, ready)], hips=0.0, spine=0.02, look=0.02, tune=kept(), floor=("knees",))

    # The blow glances off upward, and the point is already on its way.
    swat = alone(change(ready, hips=(0.0, -0.045, -0.020), turn=(14, 0, 0), spine=(-10, -4, 0), look=(0, 0, 0), shoulders=(2, 10), right_foot=foot(rx, rz, 0, 0.02, -8)), dict(swing=84, out=18, turn=10, bend=62, along=(0.52, 0.85, 0.05)), guarding)
    ox = alone(change(ready, hips=(0.0, -0.085, -0.050), turn=(-12, 2, 0), spine=(-18, 0, 0), look=(4, 2, 0), shoulders=(2, 12), right_foot=foot(rx, rz + 0.040, 0, 0.045, 0)), dict(swing=66, out=50, turn=-22, bend=112, along=(0.12, -0.06, 0.99)), dict(swing=62, out=10, turn=34, bend=52, palm=60, flex=0, grip=0.15))
    lunge = alone(change(ready, hips=(0.0, -0.205, 0.120), turn=(46, 14, 0), spine=(24, 6, 0), look=(0, -2, 0), shoulders=(0, 8), left_foot=foot(lx, lz - 0.040, 62, 0, 6), right_foot=foot(-0.062, 0.330, 0)), dict(swing=57, out=0, turn=0, bend=5, along=(0.04, 0.04, 1.0)), dict(swing=-30, out=56, turn=6, bend=16, palm=40, flex=-6, grip=0.3), "world")
    f.flail("Riposte", [(0, ready), (0.12, swat, "snap"), (0.27, ox, "flow"), (0.42, lunge, "snap"), (0.58, nudge(lunge, hips=(0, -0.006, 0.004)), "hold"), (0.74, change(ready, hips=(0.0, -0.110, 0.030), left_foot=foot(lx, lz, 56)), "flow"), (0.95, ready)], hips=0.03, spine=0.02, look=0.0, tune=kept(lambda t, q: nudge(q, spine=(shake(t, 0.12, 2), 0, 0))),
            steps=[("right_foot", 0.28, 0.42, (rx, rz + 0.040), (-0.062, 0.330), 0, 0, 0.0), ("right_foot", 0.62, 0.82, (-0.062, 0.330), (rx, rz), 0, 0, 0.035)])

    # Four cuts, none like the one before: down from the right, up from the left, low across, and both hands from above.
    base = change(ready, hips=(0.0, -0.090, 0.030), turn=(26, 10, 0), spine=(-6, 10, 0), look=(0, 3, 0), right_foot=foot(rx, rz + 0.040, 0))
    high_right = alone(change(base, turn=(2, 0, -2), spine=(-24, -4, -2), hips=(-0.010, -0.050, -0.010)), dict(swing=102, out=40, turn=-14, bend=82, along=(-0.20, 0.62, -0.76)), dict(guarding, swing=46))
    down_left = alone(change(base, turn=(40, 14, 2), spine=(20, 18, 4), hips=(0.006, -0.110, 0.050)), dict(swing=60, out=2, turn=30, bend=14, along=(0.10, -0.10, 0.99)), dict(balance, swing=-8))
    low_left = alone(change(base, turn=(54, 14, 4), spine=(34, 20, 6), hips=(0.014, -0.120, 0.045), look=(4, 4, 0)), dict(swing=38, out=-18, turn=58, bend=50, along=(0.72, -0.52, 0.45)), dict(balance, swing=-24))
    up_right = alone(change(base, turn=(28, 6, 0), spine=(-2, 2, -2), hips=(-0.004, -0.085, 0.060)), dict(swing=84, out=12, turn=16, bend=12, along=(0.02, 0.30, 0.95)), dict(balance, swing=-16))
    flown = alone(change(base, turn=(4, -2, -4), spine=(-26, -8, -6), hips=(-0.014, -0.060, 0.030)), dict(swing=98, out=62, turn=-20, bend=40, along=(-0.72, 0.68, 0.10)), dict(balance, swing=22))
    low_wind = both(change(base, turn=(-14, 10, -2), spine=(-28, 14, -4), hips=(-0.016, -0.125, 0.015)), dict(swing=6, out=50, turn=10, bend=52, along=(-0.76, 0.18, -0.62)))
    reaped = both(change(base, turn=(30, 22, 2), spine=(10, 24, 2), hips=(0.004, -0.185, 0.045), look=(0, 0, 0)), dict(swing=48, out=8, turn=30, bend=14, along=(-0.06, -0.26, 0.96)))
    gone = both(change(base, turn=(52, 18, 4), spine=(32, 20, 4), hips=(0.014, -0.160, 0.035)), dict(swing=42, out=-18, turn=56, bend=56, along=(0.86, 0.16, 0.48)))
    lofty = both(change(base, turn=(14, -6, 0), spine=(-2, -16, 0), hips=(0.0, -0.025, -0.015), look=(0, 2, 0), shoulders=(10, 12), right_foot=foot(rx, rz + 0.080, 0, 0.060, -8)), dict(swing=142, out=12, turn=14, bend=82, along=(0.05, 0.05, -1.0)), pole=(0.7, 0.2, 0.6))
    felled = both(change(base, turn=(22, 24, 0), spine=(2, 28, 0), hips=(0.0, -0.170, 0.100), look=(0, 2, 0), left_foot=foot(lx, lz, 50, 0, 30), right_foot=foot(rx, 0.255, 0)), dict(swing=62, out=-6, turn=26, bend=12, along=(0.04, 0.08, 1.0)), frame="world")
    low = both(change(felled, spine=(2, 34, 0), hips=(0.0, -0.185, 0.098)), dict(swing=38, out=3, turn=30, bend=16, along=(0.0, -0.36, 0.93)))
    f.flail("Flurry", [(0, ready), (0.17, high_right, "flow"), (0.30, down_left, "snap"), (0.40, low_left, "flow"), (0.50, nudge(low_left, turn=(4, 0, 0)), "flow"), (0.64, up_right, "snap"), (0.75, flown, "flow"), (0.88, low_wind, "flow"), (1.02, reaped, "snap"), (1.12, gone, "flow"), (1.29, lofty, "flow"), (1.44, felled, "snap"), (1.51, low), (1.62, nudge(low, hips=(0, 0.008, -0.004)), "flow"), (1.95, ready)], hips=0.03, spine=0.02, look=0.0,
            tune=kept(lambda t, q: nudge(q, spine=(shake(t, 0.30, 1.5) + shake(t, 0.64, 1.5), shake(t, 1.45, 2.5), 0))),
            steps=[("right_foot", 0.10, 0.26, (rx, rz), (rx, rz + 0.040), 0, 0, 0.035), ("left_foot", 0.70, 0.86, (lx, lz), (lx, lz + 0.020), 54, 50, 0.03), ("right_foot", 1.12, 1.42, (rx, rz + 0.040), (rx, 0.255), 0, 0, 0.03), ("left_foot", 1.40, 1.46, (lx, lz + 0.020), (lx, lz), 50, 50, 0.0), ("right_foot", 1.62, 1.84, (rx, 0.255), (rx, rz), 0, 0, 0.035)])

    # The axe on his blade, and all of the giant behind it.
    lock = both(change(ready, hips=(0.0, -0.150, 0.010), turn=(4, -4, -3), spine=(0, -6, -4), look=(4, -14, 5), shoulders=(16, 18), left_foot=foot(0.105, -0.165, 40, 0, 26, (0.4, 0, 1)), right_foot=foot(-0.090, 0.130, -10, 0, 0, (-0.35, 0, 1))), dict(swing=98, out=26, turn=20, bend=66, along=(0.92, 0.34, 0.20)), pole=(0.5, -0.8, 0.3))

    def straining(t, q):
        s = [tremble(t, 1.2, 1.0, k) for k in range(5)]
        give = 0.5 + 0.5 * wave(t, 1.2, 0.1)
        return nudge(q, hips=(0.003 * s[0], -0.016 * give + 0.002 * s[1], 0.004 * wave(t, 1.2, 0.3)), spine=(1.0 * s[2], 3 * give + 0.8 * s[3], 1.5 * wave(t, 1.2)), look=(1.6 * s[4], -2 * give, 1.2 * s[0]), shaft=(0.003 * s[1], -0.008 * give + 0.004 * s[2], 0.002 * s[3]))
    f.loop("Lock", 1.2, lock, tune=kept(straining))
    sink = both(change(lock, hips=(0.0, -0.200, 0.000), spine=(0, 2, -4)), dict(swing=88, out=26, turn=22, bend=88, along=(0.92, 0.36, 0.15)), pole=(0.5, -0.8, 0.3))
    heaved = both(change(lock, hips=(-0.010, -0.030, 0.055), turn=(-16, -4, -4), spine=(-20, -10, -6), look=(4, -6, 0), left_foot=foot(0.105, -0.165, 34, 0, 34)), dict(swing=128, out=40, turn=0, bend=24, along=(0.10, 0.96, 0.26)), pole=(0.5, -0.5, 0.5))
    aside = both(change(lock, hips=(-0.018, -0.080, 0.050), turn=(-34, 6, -4), spine=(-28, 4, -4), look=(8, 0, 0), left_foot=foot(0.105, -0.165, 24, 0, 30)), dict(swing=66, out=54, turn=0, bend=26, along=(-0.66, 0.42, 0.62)))
    f.flail("LockBreak", [(0, lock), (0.14, sink, "flow"), (0.32, heaved, "snap"), (0.44, aside, "flow"), (0.56, nudge(aside, hips=(0, 0.004, -0.006)), "flow"), (0.85, ready)], hips=0.03, spine=0.02, look=0.0, tune=kept(),
            steps=[("left_foot", 0.60, 0.78, (0.105, -0.165), (lx, lz), 24, 54, 0.03), ("right_foot", 0.52, 0.66, (-0.090, 0.130), (rx, rz), -10, 0, 0.02)])
    wounds(f, ready, arms, grip)



def fallen(f, ready):
    """How he lies in the end: on his left side, the face to whoever stands before him, one arm stretched out below his head and the sword under the other hand."""
    from act import change
    from brawls import weapon
    from limbs import legs

    fist = dict(at=(0.525, 0.030, 0.150), fingers=(0.72, -0.02, 0.69), thumb=(0.69, 0.05, -0.72), pole=(0.2, 0.1, -1), grip=0.35, on="world")
    q = change(ready, hips=(0.115, -0.42, -0.020), turn=(0, 18, 84), spine=(2, 6, -2), look=(4, 16, 80), shoulders=(4, 8), left=fist, slant=20,
               shaft={**weapon((0.265, -0.062, 0.330), (0.80, -0.045, 0.60), (0.60, 0, -0.80), pole=(-0.3, 0.9, 0.3)), "right_roll": None})
    q = legs(q, dict(swing=26, out=0, turn=0, bend=36, point=40, toes=10), dict(swing=46, out=-25, turn=-16, bend=72, point=34, toes=10))
    return f.lying(q, 0.004, ("trunk", "legs", "left_arm"))


def topple(f, kneeling, dead, start):
    """From his knees over to his left side, like a tree: what follows on a key in which he kneels."""
    from act import change
    from brawls import weapon
    from fights import nudge
    from limbs import legs

    bent = dict(swing=30, out=6, turn=4, bend=100, point=50, toes=0)
    lean = legs(change(kneeling, hips=(0.050, kneeling["hips"][1] + 0.010, -0.080), turn=(4, 8, 24), spine=(2, 20, 10), look=(4, 44, 34)), bent, dict(bent, swing=26, out=2))
    lean = change(lean, left=dict(at=(0.230, 0.300, 0.170), fingers=(0.4, -0.75, 0.5), thumb=(-0.4, 0.3, 0.8), pole=(0.9, 0.2, -0.4), grip=0.2, on="world", hips=0.0, head=0.0), shaft={**weapon((0.030, 0.240, 0.280), (0.35, -0.45, 0.82), (0.9, 0, -0.4), pole=(-0.8, 0.4, 0.0)), "right_roll": None, "left": None})
    lean["shaft"] = {k: v for k, v in lean["shaft"].items() if not k.startswith("left")}
    dead = {**dead, "shaft": {k: v for k, v in dead["shaft"].items() if not k.startswith("left")}}
    over = legs(change(dead, hips=(0.098, -0.360, -0.045), turn=(2, 8, 60), spine=(4, 14, 6), look=(4, 30, 52), left=dict(at=(0.415, 0.100, 0.200)), shaft=dict(at=(0.195, 0.090, 0.330), along=(0.72, -0.10, 0.68))), dict(bent, swing=10, out=2, bend=94), dict(bent, swing=20, out=0, bend=86))
    over = f.lying(over, 0.004, ("trunk", "legs"))
    slap = legs(nudge(dead, hips=(0, 0.008, 0), spine=(0, 2, 6), look=(0, 4, 14)), dict(swing=24, out=0, turn=0, bend=50, point=40, toes=10), dict(swing=42, out=-8, turn=-10, bend=80, point=34, toes=10))
    slap = f.lying(slap, 0.006, ("trunk", "legs", "left_arm"))
    return [(start + 0.26, lean, "flow"), (start + 0.44, over, "flow"), (start + 0.52, slap, "flow"), (start + 0.72, dead, "hold"), (start + 1.0, dead)]


def wounds(f, ready, arms, grip):
    """What the axe does to him, and that he gets up again until he cannot."""
    from act import breathe, change
    from fights import nudge, shake, tremble
    from gestures import bump
    from limbs import legs
    from moves import wave

    both, alone, kept = grip.both, grip.alone, grip.kept
    (lx, lz), (rx, rz) = ready["left_foot"]["at"], ready["right_foot"]["at"]
    foot = lambda x, z, yaw=0, lift=0.0, pitch=0, pole=None: dict(at=(x, z), yaw=yaw, lift=lift, pitch=pitch, **({"pole": pole} if pole else {}))
    planted = lambda y, z, lean, x=-0.010: dict(at=(x, y, z), along=(0.02, -1.0, lean), edge=(0, -lean, -1.0), on="world", left=-0.072, right_pole=(-0.9, -0.38, -0.30), left_pole=(0.9, -0.38, -0.30))
    start = {k: v for k, v in ready.items() if k not in ("far", "share", "elbow")}

    # On one knee behind the sword that holds him up.
    knelt = change(start, hips=(0.0, -0.268, -0.050), turn=(4, 20, 0), spine=(0, 26, 2), look=(0, 34, 4), shoulders=(10, 10), clasp=1.0, shaft=planted(0.366, 0.262, 0.12), left_foot=foot(0.080, 0.130, 8, pole=(0.3, 0, 1)), right_foot=foot(-0.085, -0.270, -10, 0, 74, (-0.3, -0.5, 1)))
    back = lambda q, n=360: {**q, "turn": (q["turn"][0], q["turn"][1] - n, q["turn"][2]), "look": (q["look"][0], q["look"][1] - n, q["look"][2])}
    folded = alone(change(ready, hips=(0.0, -0.030, -0.070), turn=(10, 6, 0), spine=(-4, 34, 0), look=(0, 16, 0), shoulders=(14, 14), left_foot=foot(lx, lz, 50, 0, 0), right_foot=foot(rx, rz, 0, 0.030, -20)), dict(swing=74, out=30, turn=10, bend=34, along=(-0.35, 0.40, 0.85)), dict(swing=78, out=24, turn=14, bend=28, palm=70, flex=20, grip=0.1))
    limp = dict(swing=60, out=12, turn=8, bend=34, point=24)
    flying = legs(alone(change(ready, hips=(0.0, -0.040, -0.020), turn=(8, -34, 4), spine=(-4, 14, 4), look=(0, -14, 0), shoulders=(14, 14)), dict(swing=78, out=52, turn=-6, bend=26, along=(-0.60, 0.50, 0.62)), dict(swing=74, out=48, turn=0, bend=30, palm=60, flex=16, grip=0.1), "chest"), limp, dict(limp, swing=44, bend=22))
    tilted = legs(change(flying, hips=(0.0, -0.200, 0.0), turn=(4, -66, 2), look=(0, -44, 0)), dict(limp, swing=66, bend=40), dict(limp, swing=56, bend=36))
    crashed = f.lying(legs(alone(change(ready, hips=(0.0, -0.420, 0.0), turn=(2, -92, 0), spine=(0, 4, 0), look=(0, -82, 0), shoulders=(12, 12)), dict(swing=60, out=72, turn=-20, bend=30, along=(-0.80, 0.40, 0.44)), dict(swing=56, out=70, turn=-20, bend=30, palm=60, flex=0, grip=0.1), "chest"), dict(limp, swing=74, bend=52), dict(limp, swing=62, bend=60)), 0.004)
    # The legs carry him on over his shoulder.
    ball = dict(swing=122, out=12, turn=10, bend=112, point=30)
    tucked = f.lying(legs(alone(change(crashed, turn=(0, -140, 0), spine=(0, 34, 0), look=(0, -92, 0)), dict(swing=64, out=44, turn=0, bend=50, along=(-0.80, 0.50, 0.30)), dict(swing=70, out=36, turn=10, bend=60, palm=70, flex=-10, grip=0.1), "chest"), ball, dict(ball, bend=104)), 0.004)
    above = f.lying(legs(alone(change(crashed, turn=(0, -214, 0), spine=(0, 46, 0), look=(0, -168, 0)), dict(swing=40, out=62, turn=0, bend=40, along=(-0.90, -0.40, -0.15)), dict(swing=44, out=50, turn=10, bend=88, palm=70, flex=-20, grip=0.1), "chest"), dict(ball, swing=112), dict(ball, swing=104, bend=104)), 0.004)
    crawling = back(alone(change(ready, hips=(0.0, -0.235, -0.060), turn=(2, 52, 0), spine=(0, 26, 0), look=(0, 58, 0), left_foot=foot(0.085, 0.060, 6, 0.0, 34, (0.4, 0, 1)), right_foot=foot(-0.090, -0.250, -10, 0, 66, (-0.35, -0.4, 1))), dict(swing=84, out=36, turn=6, bend=40, along=(-0.60, 0.42, 0.68)), dict(swing=88, out=14, turn=20, bend=20, palm=88, flex=-60, grip=0.0)))
    f.flail("Flung", [(0, start), (0.06, folded, "snap"), (0.24, flying, "flow"), (0.42, tilted, "flow"), (0.54, crashed, "flow"), (0.68, tucked, "flow"), (0.82, above, "flow"), (1.00, crawling, "flow"), (1.32, back(knelt)), (1.5, back(nudge(knelt, spine=(0, 3, 0), look=(0, 5, 0))))], hips=0, spine=0, look=0, free=[(0.06, 1.00)], floor=lambda t: ("trunk", "legs", "arms", "left_arm") if 0.3 < t < 1.1 else ("knees",))

    pressed = nudge(knelt, spine=(0, 3, 0), look=(0, 5, 0))
    slipping = change(knelt, hips=(-0.008, -0.215, -0.035), turn=(6, 26, 3), spine=(0, 26, 4), look=(2, 14, 4), shoulders=(14, 14), shaft=planted(0.376, 0.264, 0.08), right_foot=foot(-0.085, -0.270, -10, 0, 60, (-0.3, -0.2, 1)))
    halfway = change(knelt, hips=(0.010, -0.130, -0.010), turn=(8, 34, 0), spine=(0, 24, 0), look=(0, 6, 0), shoulders=(12, 12), shaft=planted(0.384, 0.272, 0.05), right_foot=foot(-0.080, -0.170, -16, 0, 34, (-0.3, 0, 1)))
    held = dict(at=(0.120, 0.575, 0.115), pole=(0.9, 0.0, -0.8), fingers=(-0.85, -0.15, 0.40), thumb=(0.05, 0.95, 0.35), grip=0.35, on="chest", hips=0.0, head=0.0)
    propped = change(start, hips=(-0.014, -0.070, -0.010), turn=(16, 20, 4), spine=(-2, 20, 4), look=(2, 4, 2), shoulders=(4, 6), left=held, shaft=dict(at=(-0.115, 0.373, 0.215), along=(-0.05, -0.99, 0.10), edge=(0, -0.10, -1), on="world", right_pole=(-0.9, -0.2, -0.4)), left_foot=foot(0.095, 0.085, 20), right_foot=foot(-0.085, -0.130, -24))
    reeling = nudge(change(propped, right_foot=foot(-0.090, -0.090, -24)), hips=(-0.022, -0.012, -0.020), turn=(-6, -4, -5), spine=(-4, -8, -4), look=(4, 10, -6))
    f.flail("RiseWorn", [(0, pressed), (0.34, nudge(knelt, spine=(0, -3, 0), look=(0, -12, 0)), "flow"), (0.58, slipping, "flow"), (0.76, nudge(slipping, hips=(0.004, -0.018, 0), look=(0, 14, 0)), "flow"), (1.12, halfway, "flow"), (1.45, propped, "flow"), (1.66, reeling, "flow"), (1.98, change(start, hips=(0.0, -0.050, -0.015), turn=(24, 8, 0), spine=(-6, 12, 0), look=(0, 6, 0), left=held, shaft=dict(at=(-0.120, 0.560, 0.240), along=(-0.10, 0.10, 0.98))), "flow"), (2.4, start)], hips=0, spine=0, look=0, floor=("knees",),
            tune=lambda t, q: nudge(q, hips=(0, 0.003 * tremble(t, 2.4, bump(t, 0.35, 1.5)), 0), spine=(1.2 * tremble(t, 2.4, bump(t, 0.35, 1.9), 1), 3 * wave(t, 0.8) * bump(t, 0.0, 2.3), 0)),
            steps=[("left_foot", 1.62, 1.86, (0.095, 0.085), (lx, lz), 20, 54, 0.04), ("right_foot", 1.80, 2.02, (-0.090, -0.090), (rx, rz), -24, 0, 0.045)])

    # The others are behind him: go, whatever it costs. The point of the sword does not leave the giant.
    warding = dict(swing=52, out=62, turn=0, bend=24, along=(-0.88, 0.20, 0.43))
    turned = alone(change(ready, hips=(0.0, -0.055, -0.010), turn=(48, 0, 0), spine=(24, -2, 0), look=(118, -4, 0), shoulders=(8, 4), left_foot=foot(lx, lz, 80), right_foot=foot(rx, rz, 14)), warding, dict(swing=70, out=34, turn=16, bend=84, palm=30, flex=0, grip=0.2))
    roared = alone(change(turned, hips=(0.010, -0.075, -0.030), turn=(54, 8, 3), spine=(30, 8, 4), look=(130, -10, 0), shoulders=(14, 4)), warding, dict(swing=88, out=46, turn=8, bend=8, palm=62, flex=-14, grip=0.02))
    drawn = alone(change(turned, spine=(26, -4, 0), look=(124, 2, 0)), warding, dict(swing=78, out=36, turn=14, bend=62, palm=40, flex=0, grip=0.2))
    f.flail("Shoutout", [(0, ready), (0.38, turned, "flow"), (0.62, roared, "snap"), (1.10, nudge(roared, look=(0, -3, 0))), (1.34, drawn, "flow"), (1.56, nudge(roared, spine=(3, 3, 0), hips=(0.004, -0.006, -0.006)), "snap"), (2.35, roared), (3.0, ready)], hips=0.03, spine=0.02, look=0.06, tune=kept(lambda t, q: nudge(q, look=(3 * wave(t, 0.21) * (bump(t, 0.62, 1.15) + bump(t, 1.56, 2.4)), 0, 2.5 * wave(t, 0.17) * (bump(t, 0.62, 1.15) + bump(t, 1.56, 2.4))), spine=(0, 1.5 * wave(t, 0.25) * bump(t, 0.62, 2.4), 0))))

    # The last one comes from above and nothing is left to meet it. Two steps, the knees, a look at nothing, and the floor.
    dead = fallen(f, start)
    knees = dict(left_foot=foot(0.088, -0.250, -8, 0, 79, (0.35, -0.6, 1)), right_foot=foot(-0.088, -0.260, 10, 0, 80, (-0.35, -0.6, 1)))
    plain = lambda q: {k: v for k, v in q.items() if k not in ("far", "share", "elbow")}
    reach = lambda *a, **k: plain(alone(*a, **k))
    cleft = reach(change(ready, hips=(0.0, -0.110, -0.050), turn=(6, 20, -4), spine=(-14, 34, -8), look=(-6, 30, -8), shoulders=(14, 4), right_foot=foot(rx, rz, 0, 0.0, -10)), dict(swing=30, out=70, turn=-10, bend=24, along=(-0.90, -0.10, 0.42)), dict(swing=46, out=42, turn=0, bend=40, palm=40, flex=10, grip=0.05))
    gasp = reach(change(ready, hips=(-0.010, -0.080, -0.085), turn=(2, -4, -4), spine=(-10, -8, -6), look=(-4, -14, -8), shoulders=(8, -4), left_foot=foot(lx, lz - 0.080, 50), right_foot=foot(rx, rz, 0, 0, -6)), dict(swing=-8, out=44, turn=-4, bend=18, along=(-0.55, -0.50, 0.67)), dict(swing=34, out=20, turn=52, bend=96, palm=20, flex=20, grip=0.2))
    weak = reach(change(ready, hips=(0.018, -0.140, -0.070), turn=(4, 14, 5), spine=(-2, 18, 6), look=(4, 22, 10), shoulders=(-4, -8), left_foot=foot(lx, lz - 0.080, 40, 0, 10), right_foot=foot(-0.080, -0.090, -10, 0, 20)), dict(swing=4, out=20, turn=6, bend=16, along=(-0.20, -0.60, 0.77)), dict(swing=24, out=14, turn=50, bend=88, palm=20, flex=20, grip=0.2))
    down = reach(change(ready, hips=(0.0, -0.318, -0.080), turn=(4, 14, 0), spine=(0, 26, 2), look=(0, 34, 4), shoulders=(-6, -6), **knees), dict(swing=10, out=16, turn=8, bend=30, along=(-0.22, 0.02, 0.97)), dict(swing=20, out=16, turn=36, bend=50, palm=30, flex=16, grip=0.2))
    gaze = reach(change(down, hips=(0.0, -0.288, -0.070), turn=(4, -2, 0), spine=(0, -4, 0), look=(0, -24, 2)), dict(swing=0, out=16, turn=6, bend=22, along=(-0.24, 0.03, 0.97)), dict(swing=4, out=14, turn=24, bend=16, palm=30, flex=12, grip=0.15))
    empty = reach(change(down, hips=(0.010, -0.312, -0.080), turn=(4, 6, 6), spine=(0, 14, 4), look=(2, 34, 14)), dict(swing=6, out=16, turn=8, bend=24, along=(-0.22, 0.05, 0.97)), dict(swing=6, out=14, turn=24, bend=16, palm=30, flex=12, grip=0.15))
    f.flail("LastBlow", [(0, start), (0.10, cleft, "snap"), (0.36, gasp, "flow"), (0.80, weak, "flow"), (1.06, down, "snap"), (1.48, gaze, "hold"), (1.72, nudge(gaze, hips=(0.003, 0, 0), look=(0, 3, 2))), (2.02, empty, "flow")] + topple(f, empty, dead, 2.02) + [(3.3, dead)], hips=0, spine=0, look=0, free=[(1.06, 9)], floor=lambda t: () if t < 0.9 else ("knees", "legs") if t < 2.2 else ("trunk", "legs", "arms"),
            tune=lambda t, q: nudge(q, spine=(shake(t, 0.10, 3), shake(t, 1.06, 3) + shake(t, 2.52, 2), 0)), steps=[("left_foot", 0.14, 0.34, (lx, lz), (lx, lz - 0.080), 54, 50, 0.04), ("right_foot", 0.46, 0.76, (rx, rz), (-0.080, -0.090), 0, -10, 0.03)])
