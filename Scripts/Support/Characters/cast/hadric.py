"""Hadric, the smith: a broad man in his middle years with long grey streaked hair and a grizzled beard, in a frayed shirt and a long scarred apron, his sledgehammer across the shoulders."""
import math

import numpy as np

import garments as g
import hair as hairs
import surface
import tresses
from cast import soldier
from fitting import follow, fringe, lips, sheet
from surface import catmull, lerp, smoothstep, sweep, unit

hide, dark, olive, linen, brass, iron = "#5a2f1d", "#40210f", "#6b6538", "#cdbd9b", "#c0903c", "#5f6067"


def body_hair(painter):
    """Dark hair on the chest and the forearms, drawn as short strokes."""
    r = np.random.default_rng(4)
    x, y, z = painter.x, painter.y, painter.z
    grain = np.abs(np.sin((x * 1.0 + 0.35 * np.sin(y * 9)) * 95 + 2.2 * np.sin(y * 31)))
    chest = np.exp(-(x / 0.62) ** 2 - ((y - 4.45) / 0.55) ** 2) * smoothstep(0.2, 0.7, z) * (1 - painter.head)
    painter.tint(chest * (0.25 + 0.75 * grain ** 3) * 0.75, "#2e2019")


def years(painter):
    """Lines across the forehead and at the corners of the eyes, and skin weathered by the fire."""
    x, y, eye = painter.ax, painter.y, painter.eye
    lines = np.zeros_like(x)
    for k, up in enumerate((0.40, 0.49, 0.58)):
        bend = eye[1] + up + 0.025 * np.sin(x * 7 + k) - 0.10 * x ** 2
        lines = np.maximum(lines, np.exp(-((y - bend) / 0.009) ** 2) * smoothstep(0.42 - 0.05 * k, 0.2, x))
    for k in range(3):
        slope = (0.30, 0.0, -0.34)[k]
        far = x - (eye[0] + 0.17)
        lines = np.maximum(lines, np.exp(-((y - eye[1] - 0.01 - slope * far) / 0.007) ** 2) * smoothstep(0.0, 0.03, far) * smoothstep(0.15, 0.07, far))
    painter.tint(lines * painter.front * 0.42, "#7a3f28")


def make(source, aim):
    p = soldier.body(source, aim, "hadric",
                     dict(muscle=0.88, weight=0.86, height=0.42, proportions=0.6, age=0.46, details={
                         "torso/torso-vshape": 0.2, "torso/torso-scale-horiz": 0.85, "torso/torso-scale-depth": 0.5, "torso/measure-waist-circ": 0.6, "stomach/stomach-pregnant": 0.3, "hip/hip-scale-horiz": 0.5, "torso/measure-shoulder-dist": 0.5, "arms/measure-upperarm-circ": 0.5, "arms/upperarm-muscle": 0.9, "arms/upperarm-shoulder-muscle": 0.6, "arms/lowerarm-muscle": 0.9, "arms/lowerarm-fat": 0.3,
                         "hands/hand-scale": 0.4, "chin/chin-jaw-drop": 0.1, "chin/chin-width": 0.5, "head/head-square": 0.35, "neck/neck-scale-horiz": 0.45, "nose/nose-width2": 0.4, "nose/nose-point-width": 0.5, "nose/nose-volume": 0.35, "nose/nose-hump": 0.15,
                         "cheek/cheek-bones": 0.35, "cheek/cheek-volume": 0.3, "eyes/eye-scale": 0.85, "eyes/eye-height2": 0.7, "eyes/eye-eyefold-angle": 0.3, "eyes/eye-bag": 0.15, "eyebrows/eyebrows-trans": 0.1, "eyebrows/eyebrows-angle": -0.2, "forehead/forehead-scale-vert": 0.05, "mouth/mouth-scale-horiz": 0.2}),
                     dict(skin="#c98a62", muscle=0.7, muscle_parts=("limbs", "collar"), cavity=0.8, roughness=0.55, shade="#8a4a2c", stubble=1.0, stubble_color="#5c524b", blush=0.35, nose=0.4, lips="#a9634f", lips_amount=0.5,
                          brow=dict(color="#2a1d16", width=0.21, line=[(-0.62, 0.72), (-0.2, 0.84), (0.35, 0.86), (0.95, 0.52)]), layers=[body_hair, years]),
                     eyes="#5f4326", head=1.14, hands=1.16, feet=1.08, sole=0.024, seed=6, tall=1.82, mood={"Smile": 0.5})
    p.own_expressions = {"Wink": {"eye-left-closure": 1.12, "mouth-corner-puller": 0.7}}
    p.eye_bones()
    p.weapon_bones()
    t = soldier.trousers(p, olive, bag=0.040, end=0.44, wrinkle=0.019, wear=0.7)
    s = shirt(p)
    boots(p)
    apron(p, s, t)
    guards(p)
    p.loose_below = p.y("chin")
    mane(p)
    beard(p)
    hammer(p)
    return p


def shirt(p):
    """A linen shirt without collar, its sleeves torn off at the shoulders."""
    v = p.v
    low = p.y("hip+0.075")
    noise = surface.Noise(5)
    field = p.torso([(0, "neck-0.10"), (8, "neck-0.088"), (30, "neck-0.045"), (80, "neck-0.002"), (140, "neck+0.012"), (180, "neck+0.01"), (180, low), (0, low)])
    field = np.where(p.torso_share > 0.1, field, 1.0)
    sleeve = np.minimum(p.limb("LeftUpperArm", -0.7, 0.10, 0.05), p.limb("RightUpperArm", -0.7, 0.10, 0.05)) + noise(v * 26) * 0.012
    field = np.where(v[:, 1] > p.y("pit-0.03"), np.minimum(np.where(p.torso_share > 0.5, field, 1.0), np.where(v[:, 1] < p.y("neck-0.012"), sleeve, 1.0)), field)
    slit = 0.036 * smoothstep(p.y("neck-0.22"), p.y("neck-0.08"), v[:, 1]) - np.abs(v[:, 0])
    field = np.maximum(field, np.where((v[:, 2] > p.joint["UpperChest"][2]) & (v[:, 1] > p.y("neck-0.22")), slit, -1))
    fold = g.creases(p, 1.0, 5)

    def loose(q, n):
        y = q[:, 1]
        return 0.007 + 0.028 * np.interp(y, [low, low + 0.03, low + 0.07, low + 0.13, p.y("pit-0.13"), p.y("pit"), p.y("neck")], [0.1, 0.35, 1.0, 0.95, 0.5, 0.25, 0.08]) + fold(q, (1.1, 1, 1), 9) * np.interp(y, [low, p.y("pit-0.08"), p.y("neck")], [0.013, 0.009, 0.002])

    s = p.shell(field, offset=loose, smooth=4, least=0.004, material="linen", color=linen, wear=0.5)
    sleeves = lambda l: np.abs(l["p"][:, 0]).mean() > 0.13
    p.trim(s, width=0.011, thick=0.006, select=lambda l: np.abs(l["p"][:, 0]).mean() < 0.1 and l["p"][:, 1].mean() > p.y("pit-0.08"), material="linen", color="#b8a684")
    for loop in filter(sleeves, s.loops):
        fringe(p, loop, length=0.03, every=0.0075, material="linen", color="#c2b18d", seed=int(loop["p"][0, 0] > 0))
    return s


def boots(p):
    """Worn boots, wrinkled at the ankles, with wide cuffs turned down."""
    g.boots(p, top=0.6, offset=0.018, rows=28, columns=28, wrinkle=0.015, color="#573019", material="leather", sole=0.024, heel_size=0.04, heel_tip=1.0, bulk=0.007, sole_color="#3a2415", wear=0.9)
    for side, _ in g.sides:
        cuff = g.fold_over(p, side, "LowerLeg", 0.37, 0.115, flare=0.022, offset=0.029, wave=0.004, dip=0.012, rows=7, thick=0.008, material="leather", color="#64351d", wear=0.9)
        for piece in cuff if isinstance(cuff, list) else [cuff]:
            piece.sharp = 1.0


def apron(p, shirt_piece, trouser_piece):
    """The long apron of thick hide: a bib on two straps, a belt with tools, and the skirt that swings on bones."""
    low, high = p.y("hip+0.06"), p.y("pit-0.022")
    below = surface.Body(shirt_piece.v, shirt_piece.f, shirt_piece.w)
    wide = lambda y: np.interp(y, [low, lerp(low, high, 0.22), lerp(low, high, 0.55), lerp(low, high, 0.85), high], [80, 72, 50, 37, 34])
    noise = surface.Noise(12)
    crumple = lambda angle, y: 0.007 * np.sin((y - low) * 120 + 2 * np.sin(np.radians(angle) * 3)) * smoothstep(0.16, 0.03, y - low) + 0.004 * noise(np.stack([np.radians(angle) * 3, y * 9, y * 0], -1))
    bib = sheet(p, below, low, high, wide, rows=26, columns=27, gap=0.007, wrinkle=crumple, material="leather", color=hide, wear=1.0, dirt=1.0, contrast=0.7)
    edge = np.concatenate([bib.grid[:, 0], bib.grid[-1, 1:-1], bib.grid[::-1, -1]])
    out = np.concatenate([bib.out[:, 0], bib.out[-1, 1:-1], bib.out[::-1, -1]])
    p.add(sweep(edge, surface.circle(6, 0.5) * (0.012, 0.009), out, weights=p.body.nearest(edge)[2], material="leather", color=dark, wear=0.8))
    around_all = surface.join([surface.Piece(q.v, q.f, p.pad(q.w)) for q in (shirt_piece, bib)])
    around_all = surface.Body(around_all.v, around_all.f, around_all.w)

    # Two straps, each hung in a brass ring, cross on the back.
    for sign in (1, -1):
        corner = bib.grid[-1, -3 if sign > 0 else 2]
        ring_at = corner + (0.004 * sign, 0.030, 0.004)
        ring = np.stack([np.cos(np.linspace(0, 6.283, 22, endpoint=False)) * 0.030, np.sin(np.linspace(0, 6.283, 22, endpoint=False)) * 0.030, np.zeros(22)], 1)
        w = p.body.nearest(corner[None])[2][0]
        facing = unit(np.array([0.25 * sign, 0.12, 1.0]))
        p.place(sweep(ring, surface.circle(8, 0.006), (0, 0, 1), closed=True, material="gold", color=brass, wear=0.9), ring_at, out=facing, lift=0.012, snap=False, w=w)
        tab = np.array([corner + (0, -0.052, 0.008), corner + (0, -0.02, 0.012), ring_at + (0, -0.032, 0.021), ring_at + (0, -0.022, 0.018), ring_at + (0, -0.024, 0.008)])
        p.add(sweep(catmull(tab, 12), surface.strap_profile(0.030, 0.006), facing, weights=np.tile(w, (12, 1)), material="leather", color="#6b3a20", wear=0.9))
        p.place(g.stud(0.0075, material="gold", color=brass), corner + (0, -0.036, 0.013), out=facing, snap=False, w=w)
        path = [ring_at + (0, 0.024, 0.006), ring_at + (0.0, 0.06, 0.006), (0.108 * sign, p.y("neck-0.03"), 0.03), (0.105 * sign, p.y("neck-0.02"), -0.05), (0.075 * sign, p.y("pit-0.02"), -0.2), (0.0, p.y("pit-0.15"), -0.2), (-0.085 * sign, low + 0.02, -0.2)]
        p.strap(path, width=0.038, thick=0.007, body=around_all, lift=0.006 if sign > 0 else 0.010, material="leather", color="#6b3a20", wear=0.9)
        rest = np.array([ring_at + (0, 0.075, 0), ring_at + (0.002 * sign, 0.105, 0)])
        on, up, _ = around_all.nearest(rest)
        loop = np.array([ring_at + (0, 0.026, 0.010), ring_at + (0, 0.032, 0.021), on[0] + up[0] * 0.014, on[1] + up[1] * 0.011])
        p.add(sweep(catmull(loop, 8), surface.strap_profile(0.038, 0.007), facing, weights=np.tile(w, (8, 1)), material="leather", color="#6b3a20", wear=0.9))
        p.place(g.stud(0.0075, material="gold", color=brass), (ring_at + (0, 0.032, 0.021)) * 0.5 + (on[0] + up[0] * 0.014) * 0.5 + facing * 0.004, out=facing, snap=False, w=w)

    # The belt goes over everything.
    b = g.belt(p, p.y("hip+0.085"), width=0.058, thick=0.010, lift=0.006, body=around_all, count=96, material="leather", color="#4f2a17", wear=0.9)
    front = b.path[np.argmax(b.path[:, 2])] * (0, 1, 1) + (-0.02, 0, 0)
    p.place(g.buckle(0.088, 0.080, 0.0095, material="gold", color=brass, wear=1.0), front, lift=0.004, snap=False, out=(0, 0.05, 1), w=p.only("Hips"))
    # The skirt of the apron, longest a little to his right.
    legs = surface.Body(trouser_piece.v, trouser_piece.f, trouser_piece.w)
    ragged = surface.Noise(3)

    def hem(u):
        teeth = ragged(np.stack([u * 14, u * 0, u * 0], 1)) * 0.012 + ragged(np.stack([u * 33, u * 0 + 4, u * 0], 1)) * 0.007
        return np.interp(u, [0, 0.12, 0.35, 0.6, 1.0], [0.085, 0.04, 0.0, 0.03, 0.115]) + teeth

    path = g.around(p, p.y("hip+0.075"), 0.0025, 96, around_all)
    skirt = g.panel(p, "Apron", (-74, 74), p.y("hip+0.075"), 0.60 * p.grown, flare=1.22, columns=29, rows=24, chains=5, joints=5, folds=2.2, fold_depth=0.017, clear=0.028, out=0.03, lift=0.006, hem=hem, path=path, body=legs, seed=2, material="leather", color=hide, wear=1.0, dirt=1.0, contrast=0.7)
    follow(p, skirt, 0.88, (0.0, 0.32), 0.10)
    rim = np.concatenate([skirt.grid[:, 0], skirt.grid[-1, 1:-1], skirt.grid[::-1, -1]])
    where = np.concatenate([np.arange(24) * 29, 23 * 29 + np.arange(1, 28), np.arange(24)[::-1] * 29 + 28])
    p.add(sweep(rim, surface.circle(5, 0.5) * (0.010, 0.0075), skirt.normals()[where], weights=skirt.w[where], material="leather", color=dark, wear=0.8))
    tools(p, skirt)


def tools(p, skirt):
    """Tongs in loops on his right, three chisels in a strip on his left. They are sewn to the apron and move with it."""
    rows, columns = skirt.grid.shape[:2]
    normals = skirt.normals().reshape(rows, columns, 3)

    def on(u, v):
        """A place on the apron: point, outward direction, weights."""
        r, c = v * (rows - 1), u * (columns - 1)
        i, k = int(round(r)), int(round(c))
        return skirt.grid[i, k], normals[i, k], skirt.w[i * columns + k]

    top, out, w = on(0.17, 0.12)
    side = unit(np.cross((0, 1, 0), out))
    frame = np.stack([side, np.cross(out, side), out], 1)
    # The two arms of the tongs cross at a rivet; the jaws look up.
    for s in (1, -1):
        arm = np.array([(0.020 * s, -0.36, 0.0), (0.021 * s, -0.20, 0.0), (0.016 * s, -0.06, 0.003 * s), (-0.004 * s, 0.0, 0.004 * s), (-0.026 * s, 0.035, 0.003 * s), (-0.030 * s, 0.07, 0.0), (-0.010 * s, 0.098, 0.0)])
        bar = sweep(catmull(arm, 26), surface.circle(8, 0.5, 1.0, 3) * (0.013, 0.010), (0, 0, 1), scale=np.interp(np.linspace(0, 1, 26), [0, 0.1, 0.6, 0.78, 1], [0.7, 0.85, 1.0, 1.55, 0.95]), material="iron", color=iron, wear=0.9)
        q = bar.moved(frame, top + out * 0.022)
        q.w = np.tile(w, (len(q.v), 1))
        p.add(q)
        band = surface.circle(12, 1.0, 1.0, 4) * (0.017, 0.014)
        ring = sweep(np.concatenate([band, np.zeros((12, 1))], 1), surface.strap_profile(0.034, 0.005), np.concatenate([band, np.zeros((12, 1))], 1), closed=True, material="leather", color="#6b3a20", wear=0.9)
        ring = ring.moved(np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]]).T).moved(frame, top + out * 0.018 + frame[:, 1] * -0.07 + side * 0.0185 * s)
        ring.w = np.tile(w, (len(ring.v), 1))
        p.add(ring)
    rivet = g.stud(0.009, material="iron", color="#8a8b92").moved(frame, top + out * 0.031)
    rivet.w = np.tile(w, (len(rivet.v), 1))
    p.add(rivet)
    strip = sweep(catmull(np.array([(0, 0.0, 0.004), (0, 0.05, 0.004), (0, 0.10, 0.0)]), 6), surface.strap_profile(0.03, 0.005), (0, 0, 1), material="leather", color="#6b3a20", wear=0.9).moved(frame, top + out * 0.006)
    strip.w = np.tile(w, (len(strip.v), 1))
    p.add(strip)

    top, out, w = on(0.76, 0.17)
    side = unit(np.cross((0, 1, 0), out))
    frame = np.stack([side, np.cross(out, side), out], 1)
    line = np.array([(x, 0.0, 0.006 + 0.014 * abs(math.sin(k * math.pi / 2))) for k, x in enumerate(np.linspace(-0.066, 0.066, 7))])
    line = catmull(np.array([(-0.082, 0, 0.004), *line, (0.082, 0, 0.004)]), 40)
    band = sweep(line, surface.strap_profile(0.034, 0.005), np.gradient(line, axis=0)[:, [2, 1, 0]] * (-1, 0, 1), material="leather", color="#6b3a20", wear=0.9).moved(frame, top)
    band.w = np.tile(w, (len(band.v), 1))
    p.add(band)
    for x in (-0.076, 0.076):
        q = g.stud(0.0065, material="gold", color=brass).moved(frame, top + frame @ np.array([x, 0, 0.008]))
        q.w = np.tile(w, (len(q.v), 1))
        p.add(q)
    for x, high, low, size, flat in ((-0.044, 0.085, -0.125, 0.0155, True), (0.0, 0.075, -0.10, 0.0125, False), (0.044, 0.068, -0.07, 0.0105, False)):
        s = np.array([low, lerp(low, 0, 0.5), 0.0, high - 0.032, high - 0.030, high - 0.004, high])
        wide = np.array([1.25 if flat else 0.18, 1.1 if flat else 0.7, 0.95, 0.9, 1.35, 1.35, 1.05]) * size
        deep = np.array([0.18, 0.55 if flat else 0.7, 0.95, 0.9, 1.35, 1.35, 1.05]) * size
        q = sweep(np.stack([s * 0, s, s * 0], 1), surface.circle(8, 0.72, 1.0, 5), (0, 0, 1), scale=np.stack([wide, deep], 1), material="steel", color="#7e8088", wear=1.0).moved(frame, top + frame @ np.array([x, 0, 0.013]))
        q.w = np.tile(w, (len(q.v), 1))
        p.add(q)


def guards(p, start=0.50, end=0.97, color="#4e2918", edge=dark, cord="#a5713e", offset=0.0095, rows=5, angles=(18, 48)):
    """Wrist guards of dark hide, laced on their outer side."""
    for side, sign in g.sides:
        g.bracer(p, side, start, end, offset=offset, flare=0.012, rows=11, trim=dict(width=0.012, thick=0.012, material="leather", color=edge), material="leather", color=color, wear=0.9)
        body = p.limb_body(side, "arm")
        a, e = p.joint[side + "LowerArm"], p.joint[side + "Hand"]
        stops = np.linspace(start + 0.06, end - 0.06, rows)
        path, front, across, _, _ = p.rings(body, np.array([lerp(a, e, t) for t in stops]), (0, 0, 1), 28, 0.0)
        lines = []
        for angle in angles:
            out = front * math.cos(math.radians(angle)) + across * math.sin(math.radians(angle)) * (1 if (across[0] @ np.array([sign, 0, 0])) > 0 else -1)
            reach = np.array([body.outer(q, d, 0.3) or 0.03 for q, d in zip(path, out)])
            lines.append(path + out * (reach + 0.002)[:, None])
        g.lacing(p, lines[0], lines[1], radius=0.0023, lift=offset + 0.004, w=p.only(side + "LowerArm"), color=cord, tails=0.0)
        for q in np.concatenate(lines):
            spot, normal, _ = (x[0] for x in body.nearest(q[None]))
            p.place(g.stud(0.0045, material="gold", color=brass), spot + normal * (offset + 0.001), out=normal, snap=False, w=p.only(side + "LowerArm"))


def mane(p):
    """Dark hair with grey streaks, parted in the middle, down to the shoulders."""
    t = tresses.Tresses(p, "#3d2f28", tip="#665a51", root="#2a1f1a", seed=9, cap=0.75, vary=0.12, line=((0, 25, 45, 60, 72, 80, 92, 105, 130, 180), (41, 42, 36, 22, 4, -8, 4, -14, -36, -42)))
    comb = tresses.parted(side=0.8, back=0.62, down=0.2)
    t.grown(58, 0.325, comb, lift=0.36, volume=0.026, gravity=0.62, front=2, layers=0.32, messy=0.4, spread=0.25)
    for s in (1, -1):
        for a, start, out, end in ((5, 78, 0.010, 0.30), (9, 64, 0.012, 0.28), (14, 53, 0.012, 0.25), (24, 46, 0.010, 0.22)):
            path = t.on_head([(s * a, start, 0.0), (s * (a + 18), start - 2, out + 0.006), (s * (a + 42), start - 20, out + 0.012), (s * (a + 58), start - 44, out + 0.014), (s * (a + 66), start - 66, out + 0.014)])
            last = path[-1]
            t.guide(np.concatenate([path, [last + (s * 0.012, -0.07, -0.004), last + (s * 0.030, -0.07 - end * 0.4, -0.012), last + (s * 0.045, -0.07 - end * 0.7, -0.012)]]), size=0.8, start=0.45)
    t.swing((180, 130, -130, 75, -75), joints=4, least=0.2)
    t.clumps(children=(1, 2, 1), widths=(0.074, 0.036, 0.013), spread=0.030, wave=0.019, wave_length=0.18, segments=(11, 12, 11), sides=(5, 4, 4), shades=(0.75, 1.0, 1.1), loose=0.016)
    # The grey streaks lie over the dark hair.
    guides = t.guides
    t.guides = [guides[i] for i in range(0, len(guides), 3)]
    t.h.color, t.h.tip, t.h.root = (hairs.rgb(c) if hasattr(hairs, "rgb") else c for c in ("#675d55", "#857b72", "#443a33"))
    t.clumps(children=(0, 1, 2), widths=(0, 0.017, 0.009), spread=0.034, wave=0.018, wave_length=0.17, segments=(1, 13, 12), sides=(4, 4, 4), shades=(1, 1.0, 1.1), loose=0.018, least=0.012)
    t.add()


def beard(p, count=700, region=None, tones=("#3a2f29", "#635a52", "#978e84"), below=("#33291f", "#574e47"), size=1.0, seed=12, sides=4, width=1.0, rise=1.0):
    """A short full beard: grizzled on cheeks and jaw, lighter at the chin, with a moustache over the mouth. Region (distance from the middle, height above the lips) can leave parts out; without below nothing lies under the locks."""
    from skin import rgb
    h = hairs.Hair(p, "#8f8780", seed=seed, vary=0.2)
    r = h.random
    mouth = lips(p)
    chin = p.y("chin")
    head = p.limb_body("", "head")
    spots, cells = [], {}
    for _ in range(90000):
        if len(spots) >= count:
            break
        a, e = math.radians(r.uniform(-92, 92)), r.uniform(chin - 0.030, mouth[1] + 0.055)
        c, d = np.array([0, e, mouth[2] - 0.085]), np.array([math.sin(a), 0, math.cos(a)])
        hit = head.outer(c, d, 0.2)
        if hit is None:
            continue
        q = c + d * hit
        x, y = abs(q[0]), q[1] - mouth[1]
        upper = np.interp(x, [0.0, 0.012, 0.028, 0.042, 0.055, 0.068, 0.082, 0.095], [0.016, 0.017, 0.009, -0.004, 0.0, 0.016, 0.046, 0.055])
        near = [o for i in (-1, 0, 1) for j in (-1, 0, 1) for o in cells.get((int(q[0] // 0.006) + i, int(q[1] // 0.006) + j), ())]
        if (x / 0.030) ** 2 + ((y + 0.003) / 0.0115) ** 2 < 1 or y > upper + r.normal() * 0.002 or any(np.linalg.norm(q - o) < 0.006 for o in near) or (region is not None and not region(x, y)):
            continue
        spots.append(q)
        cells.setdefault((int(q[0] // 0.006), int(q[1] // 0.006)), []).append(q)
    if below:
        # Below the locks lies a soft mass of hair.
        v, (x, y) = p.v, (np.abs(p.v[:, 0]), p.v[:, 1] - mouth[1])
        edge = np.interp(x, [0.0, 0.012, 0.028, 0.042, 0.055, 0.068, 0.082, 0.095], [0.013, 0.014, 0.006, -0.008, -0.005, 0.010, 0.040, 0.050])
        field = np.maximum(np.maximum(y - edge, chin - 0.022 - v[:, 1]), np.where(v[:, 2] < mouth[2] - 0.115, 0.01, -1))
        field = np.maximum(field, (1 - np.hypot(x / 0.027, (y + 0.003) / 0.0105)) * 0.012)
        field = np.where(p.vw[:, p.sk.names.index("Head")] + p.vw[:, p.sk.names.index("Neck")] > 0.9, field, 1.0)
        mass = p.shell(field, offset=lambda q, n: 0.0015 + 0.010 * smoothstep(0.0, 0.03, mouth[1] - 0.006 - q[:, 1]) * smoothstep(0.085, 0.04, np.abs(q[:, 0])) + 0.003 * smoothstep(0.004, 0.012, q[:, 1] - mouth[1]) * smoothstep(0.04, 0.02, np.abs(q[:, 0])), smooth=3, least=0.0008, hide=False, rim=False, surface="Hair", material="plain")
        grey = smoothstep(0.075, 0.03, np.abs(mass.v[:, 0]))[:, None]
        mass.looks["colors"] = lerp(rgb(below[0]), rgb(below[1]), grey)
    on, normals, _ = head.nearest(np.array(spots))
    deep, middle, light = map(rgb, tones)
    for q, n in zip(on, normals):
        x, y = q[0], q[1] - mouth[1]
        s = np.sign(x) if abs(x) > 0.003 else r.choice((-1, 1))
        side = smoothstep(0.035, 0.08, abs(x))
        if y > 0.004 and abs(x) < 0.038:
            # The moustache is combed to both sides and hangs over the corners of the mouth.
            way, long, wide, lift = unit(np.array([s * (0.7 + 8 * abs(x)), -0.75, 0.15])), 0.027, 0.0095, 0.22
            tone = lerp(deep, middle, r.uniform(0.3, 1.0))
        else:
            way = unit(np.array([x * 1.5, -1.0, 0.10 * (1 - side) - 0.30 * side]))
            long, wide, lift = lerp(0.044, 0.024, side) * lerp(1, 0.75, smoothstep(-0.02, 0.01, y)), 0.0115, lerp(0.26, 0.14, side)
            chinward = smoothstep(0.045, 0.01, abs(x)) * smoothstep(-0.005, -0.03, y)
            tone = lerp(lerp(middle, deep, smoothstep(0.3, 1.0, side) * r.uniform(0.4, 1.0)), light, np.clip(chinward * 0.8 + r.uniform(-0.15, 0.35), 0, 1))
        long *= r.uniform(0.7, 1.2) * size
        wide, lift = wide * width, lift * rise
        way = unit(way + r.normal(size=3) * 0.16)
        # They stand on the mass, not in it.
        a = q + n * 0.008 * smoothstep(0.0, 0.03, -0.006 - y) * smoothstep(0.085, 0.04, abs(x)) - n * 0.001
        b = q + unit(way + n * lift * 1.6) * long * 0.38
        c = b + unit(way + n * lift * 0.2) * long * 0.36
        path = np.array([a, b, c, c + unit(way * (1, 1, 0.6) - n * lift * 0.5 + (-x * 2.0, 0, 0)) * long * 0.34])
        h.color, h.root, h.tip = tone, tone * 0.6, np.minimum(tone * 1.18, 1)
        h.lock(path, wide * r.uniform(0.75, 1.3), flat=0.42, segments=4, sides=sides, taper=(0.75, 0.2), grow=0.1, out=n)
    h.add()


def hammer(p):
    """The sledgehammer: a long handle of ash, a heavy block of iron."""
    low, high = -0.215, 0.79
    s = np.linspace(low, high + 0.085, 18)
    wobble = np.sin(s * 9) * 0.0012
    pieces = [sweep(np.stack([wobble, s, s * 0], 1), surface.circle(12, 0.0185, 0.9), (1, 0, 0), scale=np.interp(s, [low, low + 0.03, 0.2, high - 0.08, high + 0.085], [1.12, 1.12, 1.0, 1.1, 1.0]), material="wood", color="#8a5a30", wear=0.8)]
    # A square block, a little narrower in the middle, with worn corners at both faces.
    core = surface.box((0.112, 0.112, 0.15), 0.14, material="iron", color="#47474d", wear=0.9, contrast=0.9)
    pieces.append(core.moved(offset=(0, high, 0)))
    for z in (-0.103, 0.103):
        face = surface.box((0.130, 0.130, 0.080), 0.2, material="iron", color="#515159", wear=1.0, contrast=0.9)
        pieces.append(face.moved(offset=(0, high, z)))
    for y in (high - 0.062, high + 0.060):
        pieces.append(surface.lathe([(0.010, -0.008), (0.033, -0.006), (0.033, 0.006), (0.010, 0.008)], 14, material="iron", color="#4c4d54", wear=0.9).moved(offset=(0, y, 0)))
    pieces.append(surface.box((0.007, 0.012, 0.024), 0.2, material="steel", color="#8f9098").moved(offset=(0, high + 0.083, 0)))
    g.hold(p, pieces)


beats = {"Strike": 1.02, "Forge": 0.78, "Cheer": (0.54, 0.95)}
# Expressions that belong to a clip: from, to (seconds), name, amount.
faces = {"Strike": ((0.4, 1.3, "Anger", 0.7), (0.75, 1.2, "Teeth", 0.7)), "Charm": ((0.3, 2.9, "Smile", 0.7), (1.7, 2.2, "Wink", 1.0)), "Greet": ((0.2, 1.9, "Smile", 0.7),), "Cheer": ((0.3, 1.8, "Open", 0.6), (0.3, 2.0, "Smile", 0.8)), "Talk": ((3.0, 4.3, "Smile", 0.8),)}


def acts(p, libraries):
    """How he moves: heavy, calm and good-humored, the hammer lies across his shoulders as if it weighed nothing."""
    from act import Clips, Keys, breathe, change
    from moves import consistent, firm, pivot, respace, rolled, settled, strut, wave, with_shaft

    c = Clips(p, libraries)
    who = firm(c.actor)
    rest = who.rest_pose()
    held = with_shaft(who)
    yoke = dict(at=(-0.232, 0.826, 0.012), along=(0.965, 0.15, -0.16), edge=(-0.15, 1, 0), on="chest", right_pole=(-0.6, -1, 0.1), right_roll=0)
    stand = change(rest, hips=(0.010, -0.012, 0), turn=(-4, -2, -3), spine=(4, 0, 4), look=(2, -4, -3), shoulders=(2, 6), shaft=yoke,
                   left=dict(at=(0.232, 0.482, 0.03), pole=(0.8, 0.1, -1), fingers=(0.12, -1, 0.1), thumb=(-0.4, 0.05, 1), grip=1.0),
                   left_foot=dict(at=(0.118, 0.025), yaw=24), right_foot=dict(at=(-0.112, -0.005), yaw=-24))

    def idle(t, q):
        q = breathe(q, t, 5, 1.8, 0.7)
        a = wave(t, 5)
        look, hips, turn = q["look"], q["hips"], q["turn"]
        return change(q, hips=(hips[0] - 0.008 * a, hips[1], hips[2]), look=(look[0] + 7 * wave(t, 5, 0.15), look[1] + 2.5 * wave(t, 5, 0.4, 2), look[2] + 2 * a), turn=(turn[0], turn[1], turn[2] - 1.0 * a))

    c.add("Idle", 5, stand, tune=with_shaft(who, idle))

    # Both fists at the end of the handle, the block low beside him, ready to be thrown up.
    ready = settled(who, change(rest, hips=(-0.006, -0.055, 0.0), turn=(-30, 8, 0), spine=(-6, 12, 0), look=(2, 1, 0),
                    shaft=dict(at=(-0.055, 0.580, 0.212), along=(-0.74, 0.40, 0.30), edge=(0.45, 0.1, 0.9), on="chest", left=-0.135, right_pole=(-0.9, -0.6, -0.3), left_pole=(0.8, -0.8, -0.1)),
                    left_foot=dict(at=(0.092, 0.12), yaw=6, pitch=0, lift=0.0), right_foot=dict(at=(-0.092, -0.115), yaw=-50, pitch=4, lift=0.0)), ease=True)
    c.add("Ready", 2.6, ready, tune=with_shaft(who, lambda t, q: breathe(q, t, 2.6, 2.2, 0.8)))

    def carry(length, rise):
        def more(t, q):
            x, y, z = q["shaft"]["at"]
            u, v, w = q["shaft"]["along"]
            return change(q, shaft=dict(at=(x, y + rise * wave(t, length, 0.1, 2), z), along=(u, v + 0.02 * wave(t, length, 0.05), w)))
        return more

    walk = dict(hips=(0, 0, 0), turn=(0, 0, 0), spine=(0, -3, 0), look=(0, -2, 0), shoulders=(0, 5), shaft=yoke, weapon_r=(0, 0, 0))
    c.add("Walk", 1.1, walk, base="Walk_Loop", base_time=lambda t: t * 1.3333 / 1.1, tune=with_shaft(who, strut(1.1, 4, 4, 6, 0.012, line=1.15, more=carry(1.1, 0.003))))
    slung = dict(at=(-0.150, 0.712, 0.130), along=(-0.14, 0.70, -0.70), edge=(0, 0.70, 0.70), on="chest", right_pole=(-0.6, -1, 0.0))
    run = dict(hips=(0, 0, 0), turn=(0, -2, 0), spine=(0, -3, 0), look=(0, -2, 0), shaft=slung, weapon_r=(0, 0, 0))
    pace = 22 / 30
    c.add("Run", pace, run, base="Jog_Fwd_Loop", base_time=lambda t: t * 0.9333 / pace, tune=with_shaft(who, strut(pace, 3, 3, 4, 0.006, line=1.1, more=carry(pace, 0.008))))

    # His free hand explains, weighs, strokes the beard, and slaps the apron when he laughs.
    loose = change(stand, left=respace(who, stand, "Left", "chest", point=0.0))
    weigh = change(loose, spine=(8, 2, 3), look=(5, 2, -3), left=dict(at=(0.185, 0.60, 0.195), pole=(0.8, -0.9, -0.3), fingers=(0.1, 0.1, 1), thumb=(0.9, 0.3, 0.0), grip=0.35))
    weigh_low = change(weigh, left=dict(at=(0.185, 0.575, 0.195)), look=(5, 4, -3))
    broad = change(loose, spine=(13, -1, 4), look=(9, -2, 2), left=dict(at=(0.27, 0.62, 0.135), pole=(0.6, -1, -0.4), fingers=(0.7, 0.15, 0.7), thumb=(0.5, 0.7, -0.5), grip=0.15))
    stroke = change(loose, spine=(3, 4, 2), look=(-6, 5, 5), left=dict(at=(0.046, 0.768, 0.118), pole=(0.8, -1, 0.1), fingers=(-0.55, 0.80, -0.05), thumb=(0.80, 0.55, -0.15), grip=0.38, thumb_grip=0.15))
    stroke_low = change(stroke, look=(-7, 7, 6), left=dict(at=(0.046, 0.738, 0.126)))
    laugh = change(loose, hips=(0.008, -0.018, 0.006), spine=(3, -9, 2), look=(4, -12, -4), shoulders=(4, 6), left=dict(at=(0.115, 0.585, 0.205), pole=(1, -0.6, -0.2), fingers=(-0.92, -0.2, 0.1), thumb=(-0.2, 0.95, 0.2), grip=0.2))
    shake = change(laugh, hips=(0.008, -0.024, 0.006), spine=(3, -5, 2), look=(4, -8, -4))
    talk = Keys([(0, weigh, "flow"), (0.4, weigh_low, "flow"), (0.8, weigh, "flow"), (1.4, broad, "flow"), (2.1, stroke, "flow"), (2.45, stroke_low, "flow"), (2.75, stroke, "flow"), (3.35, laugh, "flow"), (3.6, shake, "flow"), (3.85, laugh, "flow"), (4.1, shake, "flow"), (5, weigh, "flow")], loop=True)
    c.add("Talk", 5, talk, tune=with_shaft(who, lambda t, q: breathe(q, t, 2.5, 0.7, 0.3)))

    raised = change(loose, hips=(0.008, -0.008, 0), spine=(9, -3, 2), look=(6, -4, 3), left=dict(at=(0.262, 0.845, 0.105), pole=(0.9, -0.9, -0.2), fingers=(0.12, 1, 0.12), thumb=(-1, 0.1, 0.1), grip=0.08))
    out = change(raised, left=dict(at=(0.285, 0.835, 0.10), fingers=(0.38, 0.92, 0.1)))
    nod = change(loose, spine=(5, 7, 2), look=(3, 12, 0), left=dict(at=(0.21, 0.68, 0.175), pole=(0.8, -0.9, -0.1), fingers=(0.05, 0.75, 0.65), thumb=(-0.9, 0.2, -0.1), grip=0.2))
    c.add("Greet", 2.2, Keys([(0, loose), (0.48, raised, "flow"), (0.72, out, "flow"), (0.95, raised, "flow"), (1.4, nod, "flow"), (2.2, loose)]), tune=held)

    # He strokes his beard, considers you, winks, and opens his hand.
    muse = change(stroke, turn=(-8, 0, -4), look=(4, 3, 8))
    muse_low = change(stroke_low, turn=(-8, 0, -4), look=(3, 5, 9))
    wink = change(muse_low, spine=(6, 0, 4), look=(-2, -2, 12), left=dict(at=(0.058, 0.735, 0.142)))
    give = change(loose, spine=(9, 3, 4), look=(3, 3, 4), left=dict(at=(0.205, 0.64, 0.215), pole=(0.8, -0.9, -0.1), fingers=(0.15, 0.2, 0.95), thumb=(0.9, 0.2, -0.2), grip=0.12))
    lift = change(loose, spine=(6, 1, 3), left=dict(at=(0.215, 0.61, 0.185), pole=(0.9, -0.8, -0.3), fingers=(-0.1, 0.35, 0.95), thumb=(-0.6, 0.7, -0.3), grip=0.5))
    c.add("Charm", 3.2, Keys([(0, loose), (0.33, lift, "flow"), (0.68, muse, "flow"), (1.0, muse_low, "flow"), (1.3, muse, "flow"), (1.7, wink, "flow"), (2.05, change(wink, look=(-2, 0, 13)), "flow"), (2.45, give, "flow"), (3.2, loose)]), tune=held)

    # The overhead blow: swung back low, thrown up behind the head, down to the ground with the weight of the whole man.
    back = change(ready, hips=(-0.018, -0.085, -0.035), turn=(-52, 10, 0), spine=(-14, 14, 0), look=(2, 2, 0),
                  shaft=dict(at=(-0.108, 0.585, 0.198), along=(-0.95, -0.24, -0.12), edge=(0.2, -0.55, 0.75)), left_foot=dict(pitch=8))
    rising = change(ready, hips=(-0.006, -0.03, -0.03), turn=(-34, -2, 0), spine=(-8, -6, 0), look=(2, -4, 0),
                    shaft=dict(at=(-0.13, 0.84, 0.13), along=(-0.62, 0.74, -0.25), edge=(0.55, 0.55, 0.25), right_pole=(-1, -0.3, 0.1), left_pole=(1, -0.3, 0.2)), left_foot=dict(pitch=12))
    over = change(ready, hips=(0.0, 0.004, -0.035), turn=(-14, -10, 0), spine=(-2, -20, 0), look=(0, -6, 0), shoulders=(10, 10),
                  shaft=dict(at=(-0.03, 1.015, 0.055), along=(-0.10, 0.18, -0.98), edge=(0.0, 0.98, 0.18), right_pole=(-1, 0.1, 0.35), left_pole=(1, 0.1, 0.35)), left_foot=dict(at=(0.092, 0.135), lift=0.045, pitch=-8), right_foot=dict(pitch=10))
    drop = change(ready, hips=(0.004, -0.04, 0.035), turn=(-4, 6, 0), spine=(0, 2, 0), look=(0, 2, 0), shoulders=(6, 6),
                  shaft=dict(at=(-0.015, 0.92, 0.22), along=(-0.02, 0.88, 0.42), edge=(0.0, -0.42, 0.88), right_pole=(-1, -0.2, 0.1), left_pole=(1, -0.2, 0.1)), left_foot=dict(at=(0.092, 0.20), lift=0.02, pitch=-6), right_foot=dict(pitch=22))
    hit = change(ready, hips=(0.004, -0.175, 0.10), turn=(4, 22, 0), spine=(2, 30, 0), look=(0, 14, 0), shoulders=(0, 0),
                 shaft=dict(at=(-0.01, 0.385, 0.315), along=(0.0, -0.735, 0.678), edge=(0.0, -0.678, -0.735), on="world", right_pole=(-1, -0.2, -0.2), left_pole=(1, -0.2, -0.2)), left_foot=dict(at=(0.095, 0.225), lift=0.0, pitch=0, yaw=6), right_foot=pivot(who, "Right", ready["right_foot"], -36, pitch=34))
    from moves import shaft_of
    world = lambda q: {**q, "shaft": {**shaft_of(who, q), "left": q["shaft"]["left"], "right_pole": q["shaft"]["right_pole"], "left_pole": q["shaft"]["left_pole"]}}
    begin = world(ready)
    bounce = change(hit, hips=(0.004, -0.165, 0.095), spine=(2, 27, 0), shaft=dict(at=(-0.01, 0.395, 0.312), along=(0.0, -0.700, 0.714), edge=(0.0, -0.714, -0.700)))
    stay = change(hit, hips=(0.004, -0.170, 0.095), look=(0, 6, 0))
    heave = change(ready, hips=(-0.004, -0.09, 0.03), turn=(-16, 12, 0), spine=(-4, 18, 0), look=(2, 2, 0), left_foot=dict(at=(0.093, 0.17), lift=0.03, pitch=-4),
                   shaft=dict(at=(-0.045, 0.535, 0.225), along=(-0.50, -0.25, 0.80), edge=(0.3, -0.8, -0.2)))
    edge_end = begin["shaft"]["edge"]
    keys = [(0, begin), (0.34, world(back), "flow"), (0.44, world(change(back, hips=(-0.02, -0.092, -0.038))), "flow"), (0.62, world(rising), "flow"), (0.80, world(over), "flow"), (0.88, world(change(over, hips=(0.0, 0.006, -0.03), spine=(-2, -22, 0))), "flow"), (0.96, world(drop), "flow"), (1.02, hit, "flow"),
            (1.09, bounce, "flow"), (1.18, stay), (1.42, change(stay, look=(0, 0, 0))), (1.74, world(heave), "flow"), (2.08, begin), (2.3, begin)]
    c.add("Strike", 2.3, Keys(rolled(who, consistent(keys), ease=True)), tune=held)

    # The same hammer at the anvil: a loop for the smithy.
    set_feet = dict(left_foot=dict(at=(0.10, 0.10), yaw=10, pitch=0, lift=0.0), right_foot=dict(at=(-0.10, -0.09), yaw=-40, pitch=4, lift=0.0))
    raise_up = change(ready, hips=(-0.006, -0.03, -0.012), turn=(-22, -2, 0), spine=(-6, -4, 0), look=(0, 9, 0), shaft=dict(at=(-0.10, 0.86, 0.165), along=(-0.42, 0.84, -0.32), edge=(0.2, 0.3, 0.9)), **set_feet)
    blow = change(raise_up, hips=(0.0, -0.06, 0.03), turn=(0, 10, 0), spine=(2, 14, 0), look=(0, 16, 0), shaft=dict(at=(-0.02, 0.50, 0.27), along=(-0.10, 0.02, 1.0), edge=(0.0, -1, 0.02), right_pole=(-1, -0.4, -0.2), left_pole=(1, -0.4, -0.2), on="world"))
    lift = change(blow, hips=(0.0, -0.05, 0.02), spine=(1, 11, 0), shaft=dict(at=(-0.03, 0.545, 0.262), along=(-0.15, 0.22, 0.95), edge=(0.0, -0.95, 0.2)))
    raise_up = world(raise_up)
    c.add("Forge", 1.6, Keys(rolled(who, consistent([(0, raise_up), (0.42, change(raise_up, hips=(-0.006, -0.026, -0.016)), "flow"), (0.78, blow, "snap"), (0.92, lift, "flow"), (1.6, raise_up)]), ease=True)), tune=held)

    # The hammer goes up twice, his other fist with it.
    dip = change(loose, hips=(0.0, -0.05, 0.0), spine=(0, 7, 0), look=(0, 0, 0), shaft=dict(at=(-0.24, 0.81, 0.06), along=(0.62, 0.76, -0.18), edge=(-0.76, 0.62, 0)), left=dict(at=(0.215, 0.70, 0.155), pole=(0.9, -0.8, -0.1), fingers=(-0.1, 0.85, 0.5), thumb=(-0.9, 0.0, 0.3), grip=1.0))
    up = change(loose, hips=(0.0, 0.004, 0.006), turn=(0, -3, 0), spine=(0, -10, 0), look=(0, -12, 0), shoulders=(10, 14), shaft=dict(at=(-0.215, 1.0, 0.05), along=(0.42, 0.90, -0.08), edge=(-0.90, 0.42, 0), right_pole=(-1, -0.2, -0.1)),
                left=dict(at=(0.245, 0.90, 0.07), pole=(1, -0.4, 0.1), fingers=(-0.1, 1, 0.1), thumb=(-1, -0.1, 0.1), grip=1.0))
    low = change(dip, shaft=dict(at=(-0.235, 0.86, 0.08), along=(0.5, 0.85, -0.12), edge=(-0.85, 0.5, 0)), left=dict(at=(0.225, 0.74, 0.14), pole=(0.9, -0.8, -0.1), fingers=(-0.1, 0.9, 0.4), thumb=(-0.9, 0.0, 0.3)))
    c.add("Cheer", 2.3, Keys([(0, loose), (0.28, dip, "flow"), (0.41, change(low, left=dict(at=(0.225, 0.80, 0.16)), shaft=dict(at=(-0.235, 0.92, 0.075))), "flow"), (0.54, up, "flow"), (0.74, low, "flow"), (0.95, change(up, look=(8, -12, 3)), "flow"), (1.35, change(up, hips=(0, -0.004, 0), look=(-8, -8, -3)), "flow"), (1.85, change(dip, hips=(0, -0.02, 0), spine=(2, 0, 2), left=dict(at=(0.225, 0.62, 0.15), pole=(0.9, -0.8, -0.3), fingers=(0.0, 0.1, 1), thumb=(-0.6, 0.6, 0))), "flow"), (2.3, loose)]), tune=held)
    p.clips = c
