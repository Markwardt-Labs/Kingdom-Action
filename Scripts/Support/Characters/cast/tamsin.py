"""Tamsin, captain of the river pirates: long dark braids with gold beads below a mustard headscarf, a teal bodice, a striped rag of a skirt, a coral sash with a chain of coins, a cutlass and a harpoon on its line."""
import math

import numpy as np

import finery
import garments as g
import juggle
import surface
import tresses
from decals import Decal
from fitting import even_cups, hoop, jiggle_bones, tuck, tuck_below
from skin import rgb
from surface import Noise, catmull, lerp, smoothstep, sweep, unit
from women import dressed, face, figure, grinning, makeup, small_cloth, thong, woman

teal, coral, mustard, gold, cream = "#17464c", "#b83c28", "#cf8d16", "#d8a238", "#c9bd9c"
# How far the harpoon can fly from the hand, in meters.
reach = 3.6


def plain(look):
    """A look without its painted folds, for strips of cloth that have folds of their own."""
    return {k: v for k, v in look.items() if k != "folds"}


def make(source, aim):
    p = woman(source, aim, "tamsin",
              dict(cup=1.0, firmness=1.0, weight=0.43, muscle=0.58, height=0.63, details={
                  **figure, "hip/hip-scale-horiz": 0.52, "stomach/stomach-tone": 0.45,
                  **face, "head/head-oval": 0.3, "cheek/cheek-bones": 0.12, "chin/chin-width": -0.42, "eyes/eye-corner2": 0.24, "nose/nose-scale-horiz": 0.02, "nose/nose-width2": 0.0, "nose/nose-width3": 0.15, "nose/nose-volume": -0.1, "nose/nose-point": 0.1, "eyebrows/eyebrows-angle": 0.24,
                  "mouth/mouth-lowerlip-volume": 0.95, "mouth/mouth-upperlip-volume": 0.9, "mouth/mouth-scale-horiz": 0.25, "mouth/mouth-angles": 0.1}),
              dict(skin="#995a34", shade="#5a2a14", form_shade="#6e3a22", brow=dict(color="#130b08", width=0.122, amount=1.0, grain=0.005, tail=0.26, head=0.68, line=((-0.66, 0.54), (-0.2, 0.70), (0.36, 0.84), (0.98, 0.60))), lips="#9a4036", lips_amount=0.9, lips_rough=0.4, blush=0.20, blush_color="#b04a26", nose=0.08, eyeshadow="#3a1c12",
                   eyeshadow_amount=0.34, socket=0.05, liner=1.0, liner_color="#0e0806", lower_liner=0.5, side_teeth=0.6, face_shine=0.3, face_cavity=0.38, muscle=0.24, muscle_parts=("collar", "belly", "back", "limbs"), nails="#c8902c", shine=0.4,
                   layers=[makeup(lid="#24100c", brow_bone="#7a4a1e", below="#2c140e", blush="#a83c24", light="#d08a5c", shade="#4a2212", lip="#4a1812", lip_edge="#4e1c16", lip_light="#c8786a", crease="#5a2c1a", smoke=0.6), finery.bare_thighs()]),
              eyes=dict(iris="#6a4020", radius=0.6, sclera="#ddd4cc"), head=1.14, heel=0.052, sole=0.014, tall=1.79, mood={"mouth-corner-puller": 0.48, "mouth-open": 0.20, "mouth-elevation": 0.25, "eye-left-slit": 0.08, "eye-right-slit": 0.08, "eyebrows-left-up": 0.3, "eyebrows-right-up": 0.2}, sculpt=grinning)
    p.own_expressions = {"Wink": {"eye-left-closure": 1.12, "mouth-corner-puller": 0.7}, "Laugh": {"mouth-open": 0.7, "mouth-corner-puller": 0.35, "eye-left-slit": 0.35, "eye-right-slit": 0.35, "eyebrows-left-up": 0.4, "eyebrows-right-up": 0.4}}
    p.eye_bones()
    p.weapon_bones()
    dressed(p)
    armed(p)
    bodice(p)
    skirt(p)
    boots(p)
    for s in (1, -1):
        hoop(p, s, radius=0.033, wire=0.0044, color=gold)
    p.loose_below = p.y("chin")
    braids(p)
    jiggle_bones(p)
    return p


def bodice(p):
    """A cropped bodice of teal leather edged in gold, laced in front, with loose bands around the upper arms."""
    v = p.v
    a = np.abs(p.angle)
    body = p.torso([(0, "under+0.012"), (12, "under+0.030"), (26, "bust+0.018"), (42, "bust+0.052"), (62, "bust+0.060"), (82, "pit-0.022"), (120, "pit-0.040"), (180, "pit-0.050"), (180, "under-0.075"), (90, "under-0.066"), (34, "under-0.070"), (8, "under-0.094"), (0, "under-0.094")])
    gap = np.interp(v[:, 1], [p.y("under-0.09"), p.y("under-0.04"), p.y("under+0.01"), p.y("bust")], [0.009, 0.013, 0.022, 0.05])
    front = v[:, 2] > p.spine(p.y("under"))[2]
    field = np.maximum(body, np.where(front, gap - np.abs(v[:, 0]), -0.05))
    low, high = p.y("under-0.1"), p.y("bust+0.07")
    fit = np.stack([a / 180, np.clip((v[:, 1] - low) / (high - low), 0, 1)], 1)
    s = p.shell(field, offset=0.0062, smooth=10, least=0.004, fit=fit, even=1, material="leather", decal=panels("tamsin_bodice"), contrast=0.6, wear=0.3, dirt=0.4, rough=0.36, bump=0.3)
    tuck(p, field + 0.003, 0.008)
    even_cups(p, s)
    finery.dome(s, p.apex)
    finery.sink(p, s, field)
    finery.piping(p, s, width=0.0075, thick=0.010, rounds=4, material="leather", color="#103236")
    # A flat gold ribbon runs along the upper edge.
    for loop in s.loops:
        q, n, w = loop["p"], loop["n"], loop["w"]
        upper = (q[:, 1] > p.y("under+0.022")) & (np.abs(q[:, 0]) > 0.012)
        if loop["closed"]:
            k = int(np.argmin(np.where(upper, 1, 0)))
            q, n, w, upper = (np.roll(x, -k, 0) for x in (q, n, w, upper))
        run = np.nonzero(upper)[0]
        for part in np.split(run, np.nonzero(np.diff(run) > 1)[0] + 1):
            if len(part) < 12:
                continue
            line, out, bind = q[part], n[part], w[part]
            for _ in range(6):
                line[1:-1] = (line[:-2] + line[2:] + 2 * line[1:-1]) / 4
                out[1:-1] = unit(out[:-2] + out[2:] + 2 * out[1:-1])
            step = max(len(part) // 90, 1)
            down = line - np.array([0, 0.004, 0]) + out * 0.0022
            p.add(sweep(down[::step], surface.strap_profile(0.013, 0.004), out[::step], weights=bind[::step], material="gold", color=gold))
    rows = np.linspace(p.y("under+0.014"), p.y("under-0.070"), 5)
    x = np.interp(rows, [p.y("under-0.09"), p.y("under-0.04"), p.y("under+0.01")], [0.009, 0.013, 0.022]) + 0.011
    left = np.array([finery.ahead(p, q, y, 0.0) for q, y in zip(x, rows)])
    right = left * (-1, 1, 1)
    chest = p.body.nearest(np.array([[0, p.y("under-0.02"), left[2][2]]]))[2][0]
    g.lacing(p, left, right, radius=0.0022, lift=0.0125, eyelets=dict(material="gold", color=gold), color="#3a2216")
    # The bow at its end.
    knot = finery.ahead(p, 0.0, float(rows[-1]) - 0.004, 0.017)
    for s in (1, -1):
        loop = catmull(knot + np.array([(0, 0, 0), (0.016 * s, 0.008, 0.004), (0.026 * s, -0.002, 0.002), (0.012 * s, -0.006, 0.003), (0, 0, 0.001)]), 12)
        end = catmull(knot + np.array([(0, 0, 0), (0.007 * s, -0.018, 0.004), (0.010 * s, -0.050, 0.0)]), 8)
        for path in (loop, end):
            p.add(surface.tube(path, 0.0021, 6, (0, 0, 1), weights=np.tile(chest, (len(path), 1)), material="leather", color="#3a2216"))
    for side, sign in g.sides:
        finery.gathered(p, side, "UpperArm", 0.40, 0.066, 0.009, seed=2 + sign, offset=0.0065, wave=0.011, rows=12, columns=40, turn=(-88, 88), crease=0.20, material="cloth", color="#1a4e54", folds=0.7, bump=0.5)


def panels(name):
    """Seams that run up to the cups."""
    d = Decal(name, "#184a50", 1024, 512)
    for line in ([(0.10, 0.0), (0.13, 0.35), (0.17, 0.66), (0.19, 1.0)], [(0.30, 0.0), (0.32, 0.4), (0.34, 1.0)], [(0.52, 0.0), (0.54, 1.0)], [(0.78, 0.0), (0.77, 1.0)], [(0.0, 0.42), (0.13, 0.36), (0.32, 0.40)]):
        q = catmull(np.array(line), 24)
        d.line([tuple(x) for x in q], "#0d2c30", 0.010)
        for k in range(1, len(q) - 1):
            t = unit(q[k + 1] - q[k - 1])
            c = q[k] + np.array([-t[1], t[0]]) * 0.012
            d.line([tuple(c - t * 0.008), tuple(c + t * 0.008)], "#4a8080", 0.005)
    return d.save()


def stripes(name):
    d = Decal(name, cream, 2048, 512)
    r = np.random.default_rng(5)
    count = 11
    for i in range(count):
        x = (i + 0.25) / count
        w = 0.5 / count
        left = [(x + r.normal() * 0.0012, y) for y in np.linspace(0, 1, 9)]
        right = [(x + w + r.normal() * 0.0012, y) for y in np.linspace(1, 0, 9)]
        d.polygon(left + right, "#1b5157")
    # Worn and dirty toward the hem.
    for _ in range(420):
        x, y = r.uniform(0, 1), r.uniform(0, 1) ** 2.2 * 0.7
        d.line([(x, y), (x + r.normal() * 0.004, y + r.uniform(0.02, 0.10))], ["#85785c", "#123a3e", "#a0926e"][r.integers(3)], r.uniform(0.002, 0.007))
    return d.save()


def low(a):
    """The line of the sash: high on her right hip, low in front of the left one."""
    x = math.radians(a)
    return 0.052 - 0.034 * math.sin(x + 0.35) - 0.010 * math.cos(x)


def skirt(p):
    """The striped rag, the coral sash with its knot at the left hip, and the chain of coins and anchors."""
    line = lambda a: p.y("hip") + low(a)
    thong(p, lambda a: p.y("hip+0.030") * np.ones(np.shape(a)), small_cloth("tamsin_thong", cream, teal, gold, patterned=lambda d: [d.polygon([(0, y), (1, y), (1, y + 0.075), (0, y + 0.075)], "#1b5157") for y in np.arange(0.02, 1.0, 0.15)]), dict(material="gold", color=gold), material="cloth", contrast=0.7)
    look = dict(material="linen", decal=stripes("tamsin_skirt"), contrast=0.5, bump=0.35, folds=0.5)

    def length(u):
        torn = g.ragged(u * 0.98, 0.060, 27, 11, 0.9) + 0.012 * np.abs(np.sin(u * 190)) * np.sin(u * 53)
        # It hangs longest before the slit and is cut away on both sides of it.
        return 0.205 * p.grown + 0.030 * np.exp(-((u - 0.90) / 0.09) ** 2) + 0.03 * np.exp(-((u - 0.12) / 0.12) ** 2) - torn - 0.10 * smoothstep(0.035, 0.0, u) - 0.09 * smoothstep(0.97, 1.0, u)

    rag, _ = finery.wrap(p, lambda a: line(a) + 0.030, (52, 393), length, flare=0.012, folds=9, fold_depth=0.006, lift=0.007, rows=13, columns=160, legs=0.7, cling=True, seed=2, front=look, back={**look, "contrast": 0.3}, thick=0.0028)
    tuck_below(p, rag, 0.007)
    cloth = dict(material="cloth", color=coral, contrast=0.8, folds=0.8, bump=0.5)
    under = finery.Over(p.limb_body("", "torso_legs"), rag)
    path, out, w, angles = finery.sash(p, line, wide=0.066, lift=0.003, thick=0.014, pleats=3, twist=2.2, rows=14, count=100, seed=1, body=under, **cloth)
    hips = p.only("Hips")
    k = int(np.argmin(np.abs(angles - 36)))
    knot, away = path[k] + out[k] * 0.017, out[k]
    side = unit(np.cross((0, 1, 0), away))
    # The knot: a band across two bunches of cloth.
    for turn, size, shift in ((0.5, 0.030, (0.026, 0.006)), (-0.6, 0.027, (-0.020, 0.012)), (0.1, 0.024, (0.012, -0.016))):
        bunch = catmull(np.array([knot + side * (shift[0] + size * x) + np.array([0, shift[1] + size * y, 0]) + away * z for x, y, z in ((-1.0, 0.2, 0.000), (-0.3, 0.5, 0.014), (0.5, 0.35, 0.015), (1.0, -0.4, 0.004))]), 10)
        p.add(sweep(bunch, surface.circle(10, 1.0, 0.75), away, scale=0.019 * (0.75 + 0.35 * np.sin(np.linspace(0.3, 2.9, 10))), weights=np.tile(hips, (10, 1)), **cloth))
    band = catmull(np.array([knot + away * 0.004 + np.array([0, 0.032, 0]), knot + away * 0.030 + np.array([0, 0.012, 0]) + side * 0.004, knot + away * 0.030 - np.array([0, 0.012, 0]) - side * 0.004, knot + away * 0.004 - np.array([0, 0.034, 0])]), 10)
    p.add(sweep(band, surface.circle(10, 0.017, 0.5), side, weights=np.tile(hips, (10, 1)), **cloth))
    # Its long torn ends.
    for name, start, drift, long, wide, seed in (("SashA", 0.024, 0.16, 0.50, 0.100, 3), ("SashB", -0.020, 0.02, 0.38, 0.085, 6)):
        spots = []
        for t in np.linspace(0, 1, 6):
            q = knot + side * (start + drift * t * 0.55) - np.array([0, 0.016 + long * t, 0]) + away * 0.010
            hit = under.outer(q - away * 0.16, away, 0.5)
            if hit is not None:
                q = q + away * max(hit - 0.16 + 0.022 + 0.045 * smoothstep(0, 0.5, t), 0)
            spots.append(q)
        flap = g.flap(p, spots, wide, bone="Hips", name=name, chain_joints=4, tail=0.35, columns=9, folds=0.012, torn=0.55, up=away, seed=seed, **{**plain(cloth), "color": "#b43a26"})
    coins(p, path, out, angles, under, rag)


def coins(p, path, out, angles, body, rag):
    """A chain that hangs in bows below the sash, with coins and small anchors."""
    at = lambda a: int(np.argmin(np.abs(angles - a)))
    stops = [(-112, 0.0), (-88, 0.030), (-66, 0.058), (-44, 0.074), (-22, 0.078), (-2, 0.062), (14, 0.034), (24, 0.004)]
    line = []
    for a, drop in stops:
        k = at(a)
        line.append(path[k] + out[k] * 0.023 - np.array([0, 0.030 + drop, 0]))
    line = catmull(np.array(line), 40)
    away = []
    for i, q in enumerate(line):
        d = unit((q - p.spine(q[1])) * (1, 0, 1))
        r = body.outer(p.spine(q[1]), d, 0.4)
        have = np.linalg.norm((q - p.spine(q[1])) * (1, 0, 1))
        line[i] = q + d * (r + 0.012 - have)
        away.append(d)
    away = np.array(away)
    line[1:-1] = (line[:-2] + line[2:] + 2 * line[1:-1]) / 4
    # It rides on the skirt.
    cloth = surface.Body(rag.v, rag.f, rag.w)
    w = cloth.nearest(line)[2]
    finery.chain(p, line, w, link=0.0072, wire=0.0015, color=gold)
    count = 11
    for i in range(count):
        t = (i + 0.35) / count
        k = int(t * (len(line) - 1))
        d = unit(away[k] + np.array([0, 0.10, 0]))
        hangs = i in (3, 6, 8)
        size = 0.0185 + 0.002 * math.sin(i * 2.1)
        spot = line[k] - np.array([0, size + 0.004, 0]) + away[k] * 0.002
        if hangs:
            for piece in finery.anchor(0.066 if i == 6 else 0.058, color=gold):
                p.place(piece, line[k] - np.array([0, 0.004, 0]) + away[k] * 0.004, out=away[k], snap=False, w=cloth.nearest((line[k] - np.array([0, 0.03, 0]))[None])[2][0])
        else:
            p.place(finery.coin(size), spot, out=d, snap=False, w=cloth.nearest(spot[None])[2][0], lift=0.003)


def boots(p):
    """Sea boots with wide cuffs, wrinkled at the ankles."""
    look = dict(color="#143a3f", material="leather", rough=0.34, wear=0.35, dirt=0.4, contrast=0.7, bump=0.35, folds=0.9)
    g.boots(p, top=0.80, offset=0.011, rows=36, columns=28, wrinkle=0.010, sole=0.014, heel=0.052, heel_size=0.030, heel_tip=0.85, bulk=0.002, toe=0.9, point=0.3, sole_color="#1a1c1c", **look)
    for side, sign in g.sides:
        g.fold_over(p, side, "LowerLeg", 0.170, 0.105, flare=0.013, offset=0.016, columns=36, wave=0.003, dip=0.035, rows=8, thick=0.007, **{**look, "color": "#164046"})


def braids(p):
    """The scarf over her head, and the many thin braids that come out from under it."""
    t = tresses.Tresses(p, "#1f130d", tip="#3a2216", root="#0e0806", seed=4, cap=0.7, vary=0.12, line=((0, 25, 45, 60, 72, 80, 92, 105, 130, 180), (44, 43, 36, 22, 4, -10, 4, -14, -36, -42)),
                        obstacles=[(p.joint["LeftUpperArm"], (0.095, 0.095, 0.10)), (p.joint["RightUpperArm"], (0.095, 0.095, 0.10))])
    h, r = t.h, t.r
    # The arms are left out of what the braids lie on.
    h.body = finery.Bodies(p.limb_body("", "torso"), p.limb_body("", "head"), p.limb_body("", "torso_legs"))
    comb = tresses.parted(part=0.0, side=0.55, back=0.9, down=0.4)
    t.grown(96, 0.94, comb, lift=0.06, volume=0.010, gravity=0.60, front=62, back=180, high=26, layers=0.12, messy=0.25, spread=0.25)
    # Some fall forward over the shoulders and beside the face.
    for s in (1, -1):
        for a, e, x, z, end in ((58, 22, 0.105, 0.125, 0.36), (66, 14, 0.125, 0.105, 0.52), (74, 6, 0.140, 0.085, 0.44), (52, 30, 0.088, 0.115, 0.22)):
            path = t.on_head([(s * a, e, 0.004), (s * (a + 3), e - 18, 0.010), (s * (a + 4), e - 40, 0.012)])
            y = p.y("shoulder")
            # They are laid over her step by step, or they would take the straight way through her bust. Below it they come back in only slowly.
            fall = []
            for down in np.linspace(0.02, end, max(int(end / 0.028), 4)):
                out = s * (x + 0.012 * smoothstep(0.02, 0.2, down))
                # Over the sash and its coins they stand farther off.
                ahead = finery.ahead(p, out, y - down, 0.024 + 0.026 * smoothstep(p.y("hip+0.15"), p.y("hip+0.07"), y - down))[2]
                fall.append(np.array([out, y - down, max(ahead, fall[-1][2] - 0.007) if fall else ahead]))
            t.guide(np.concatenate([path, np.array(fall)]))
    # They begin below the edge of the scarf.
    for k, (q, more) in enumerate(t.guides):
        turn = np.degrees(np.arctan2(q[:, 0] - h.center[0], q[:, 2] - h.center[2]))
        first = int(np.argmax(h.angles(q)[1] < np.array([scarf_edge(a) for a in turn]) + 7))
        t.guides[k] = (q[max(first, 0):], more)
    def laid(path):
        q = tresses.even(tresses.clear(h, surface.catmull(path, max(int(len(path) * 1.2), 16)), 0.010, t.obstacles), 8)
        # Evening takes the bow out of what lies over her bust, which would leave it inside.
        front = (q[:, 2] > 0.04) & (q[:, 1] < p.y("shoulder"))
        q[front] = tresses.clear(h, q, 0.024, t.obstacles)[front]
        return q

    # The bones run where the braids are drawn, so that what keeps a bone out of her keeps its braid out.
    t.guides = [(laid(path), more) for path, more in t.guides]
    t.swing((180, 145, -145, 105, -105, 35, -35), joints=6, least=0.3, below=p.joint["LeftUpperArm"][1] + 0.02, parent="UpperChest")
    beads = []
    for q, _ in t.guides:
        width = 0.0125 * r.uniform(0.85, 1.15)
        c, wide = finery.plait(h, q, width=width, lump=0.0120, sides=6, shade=r.uniform(0.85, 1.25), flat=0.75)
        long = len(c)
        for share in sorted(r.uniform(0.35, 0.97, 2)):
            k = min(int(share * (long - 3)), long - 3)
            beads.append((c[k], unit(c[k + 2] - c[k]), wide[k] * 0.74 + 0.0016))
    swung, neck = h.hang(t.chains, hold="UpperChest"), p.joint["Neck"][1]

    def bind(piece):
        """The chest carries what hangs, or the braids would pass through her whenever she leans forward and keeps her head up. They pass over to the head along the neck."""
        on_head = smoothstep(neck - 0.02, h.eye[1] - 0.05, piece.v[:, 1])[:, None]
        return swung(piece) * (1 - on_head) + p.only("Head") * on_head

    for c, way, size in beads:
        side = unit(np.cross(way, (0.3, 0.1, 0.9)))
        bead = surface.lathe([(size * 0.72, -0.0085), (size * 1.05, -0.006), (size * 1.05, 0.006), (size * 0.72, 0.0085)], 7, surface="Hair", colors=rgb("#c98c22")).moved(np.stack([side, way, np.cross(side, way)], 1), c)
        bead.w = bind(bead)
        p.pieces.append(bead)
    h.add(bind)
    scarf(p, h)


def scarf_edge(a):
    """How high the edge of the scarf lies for each direction, in degrees."""
    return np.interp(abs(a), (0, 30, 50, 70, 90, 120, 150, 180), (34, 32, 26, 18, 10, 0, -9, -12)) - 6 * math.exp(-((a + 130) / 26) ** 2)


def scarf(p, h):
    """A cloth bound over the hair and knotted behind her right ear."""
    pin = h.spot(-128, -2)
    axis = unit(pin - h.center)
    one = unit(np.cross(axis, (0, 1, 0)))
    two = np.cross(axis, one)
    noise = Noise(8)

    def offset(q, v):
        # All folds run to the knot.
        d = q - h.center
        turn = np.arctan2(d @ two, d @ one)
        away = np.linalg.norm(q - pin, axis=1)
        deep = np.sin(turn * 7 + 2.2 * noise(q * 8)) + 0.7 * np.sin(turn * 15 + 2.6 * noise(q * 13 + 4)) + 0.35 * np.sin(turn * 29 + 2 * noise(q * 20))
        hem = -0.007 * np.exp(-(v / 0.05) ** 2)
        return 0.0105 + hem + 0.0030 * deep * lerp(0.35, 1.2, smoothstep(0.30, 0.10, away)) + 0.016 * smoothstep(0.14, 0.02, away)

    look = dict(material="cloth", color=mustard, contrast=0.9, folds=0.25, bump=0.45)
    finery.head_cloth(p, h, scarf_edge, offset, **look)
    w = p.only("Head")
    knot = pin + axis * 0.028
    side = unit(np.cross((0, 1, 0), axis))
    ball = catmull(np.array([knot + np.array([0, 0.020, 0]) - axis * 0.012, knot + np.array([0, 0.010, 0]) + axis * 0.012, knot + axis * 0.012 - np.array([0, 0.010, 0]), knot - np.array([0, 0.022, 0]) - axis * 0.010]), 10)
    p.add(sweep(ball, surface.circle(10, 0.019, 0.7), side, weights=np.tile(w, (10, 1)), **look))
    # The bunched corner of the cloth above the knot and its two ends.
    for lift, wide, long, color in ((0.030, 0.095, 0.105, "#cf8f1c"), (0.012, 0.080, 0.085, "#dca228")):
        spots = [knot + np.array([0, 0.010, 0]) + (axis * a + np.array([0, b, 0]) + side * c) * long for a, b, c in ((0.0, 0.0, 0.0), (0.45, 0.30 + lift * 4, -0.05), (0.85, 0.28, -0.15), (1.05, -0.12, -0.25))]
        g.flap(p, spots, wide, bone="Head", tail=1.25, columns=9, folds=0.010, up=(0, 1, 0), seed=int(wide * 100), w=w, **{**plain(look), "color": color})
    for name, shift, long, seed in (("ScarfA", -0.10, 0.25, 4), ("ScarfB", 0.25, 0.18, 9)):
        spots = [knot + axis * a + side * (shift * 0.5 * b) - np.array([0, b * long, 0]) for a, b in ((0.0, 0.0), (0.030, 0.12), (0.044, 0.40), (0.050, 0.70), (0.048, 1.0))]
        g.flap(p, spots, 0.050, bone="Head", name=name, chain_joints=3, tail=1.7, columns=9, folds=0.008, torn=0.35, up=axis, seed=seed, **plain(look))


def cutlass():
    """A broad curved blade with a gilded guard."""
    top, long = 0.055, 0.66
    back = catmull([(-0.019, top), (-0.030, top + long * 0.30), (-0.018, top + long * 0.62), (0.032, top + long * 0.88), (0.078, top + long)], 16)
    edge = catmull([(0.017, top), (0.010, top + long * 0.26), (0.030, top + long * 0.58), (0.062, top + long * 0.84), (0.078, top + long)], 16)
    outline = np.concatenate([back, edge[::-1][1:]])
    pieces = [g.turned(surface.blade(outline, 0.0105, 0.012, material="steel", color="#a8abb0", wear=1.0))]
    groove = np.concatenate([lerp(back, edge, 0.24)[1:12], lerp(back, edge, 0.40)[1:12][::-1]])
    pieces.append(g.turned(surface.blade(groove, 0.0118, 0.002, material="steel", color="#6c7078", wear=0.2)))
    look = dict(material="gold", color="#c89430")
    pieces.append(surface.lathe([(0.013, 0.026), (0.022, 0.030), (0.020, 0.040), (0.024, 0.048), (0.017, 0.062), (0.010, 0.078)], 12, **look).moved(np.diag([0.62, 1, 1])))
    for s in (1, -1):
        curl = catmull(np.array([(0, 0.038, 0.004), (0, 0.040, 0.036), (0, 0.040 + 0.018 * s, 0.064), (0, 0.040 + 0.040 * s, 0.062), (0, 0.040 + 0.036 * s, 0.044)]) * (1, 1, s), 16)
        pieces.append(sweep(curl, surface.circle(7, 1.0, 0.8), (1, 0, 0), scale=np.interp(np.linspace(0, 1, 16), [0, 0.4, 0.85, 1], [0.0115, 0.0085, 0.0070, 0.0105]), **look))
    pieces += g.handle(-0.062, 0.028, 0.0145, "#4a2a18", turns=9)
    pieces.append(surface.lathe([(0.0, -0.094), (0.011, -0.092), (0.0195, -0.083), (0.0195, -0.072), (0.012, -0.064), (0.015, -0.060)], 14, **look))
    return pieces


# The harpoon runs along Y of the hand that holds it, its point on the side of the little finger, as it lies in a hand raised to throw.
butt, iron, point = 0.86, -0.42, -0.90


def harpoon():
    wood, rope, metal = dict(material="wood", color="#4e2f1c"), dict(material="rope", color="#b08a58"), dict(material="iron", color="#83868c", wear=1.0)
    n = Noise(2)
    y = np.linspace(iron, butt, 15)
    wobble = np.stack([0.004 * np.sin(y * 5), y, 0.003 * np.cos(y * 7)], 1)
    wobble[np.abs(y) < 0.12, 0] = 0
    pieces = [sweep(wobble, surface.circle(10, 0.0155), (1, 0, 0), scale=1 + 0.05 * np.sin(y * 19), **wood)]
    pieces.append(surface.lathe([(0.016, iron + 0.06), (0.021, iron + 0.055), (0.021, iron + 0.02), (0.017, iron - 0.02), (0.012, iron - 0.10), (0.0105, iron - 0.22), (0.0, iron - 0.23)], 10, **metal))
    pieces.append(surface.lathe([(0.02, iron + 0.012), (0.0265, iron + 0.018), (0.0265, iron + 0.034), (0.02, iron + 0.040)], 12, **metal))
    # The ring the line is tied to.
    a = np.linspace(0, 2 * math.pi, 12, endpoint=False)
    pieces.append(sweep(np.stack([np.cos(a) * 0.016, iron + 0.026 + a * 0, -0.036 + np.sin(a) * 0.016], 1), surface.circle(6, 0.0038), (0, 1, 0), closed=True, **metal))
    head = np.array([(0, point), (0.030, point + 0.085), (0.062, point + 0.175), (0.030, point + 0.140), (0.013, point + 0.130), (0.012, point + 0.24), (-0.012, point + 0.24), (-0.013, point + 0.130), (-0.030, point + 0.140), (-0.062, point + 0.175), (-0.030, point + 0.085)])
    pieces.append(surface.blade(head, 0.015, 0.012, **metal).moved(np.array([[0, 0, 1.0], [0, 1.0, 0], [-1.0, 0, 0]])))
    barb = np.array([(0.004, iron - 0.185), (0.030, iron - 0.130), (0.052, iron - 0.085), (0.024, iron - 0.105), (0.004, iron - 0.095)])
    pieces.append(surface.blade(barb, 0.011, 0.008, **metal).moved(np.array([[0, 0, 1.0], [0, 1.0, 0], [-1.0, 0, 0]])))
    # Rope wound around its end, and a loop.
    a = np.linspace(0, 2 * math.pi * 6, 73)
    pieces.append(surface.tube(np.stack([np.cos(a) * 0.0195, butt - 0.03 - a / a[-1] * 0.062, np.sin(a) * 0.0195], 1), 0.0058, 6, (0, 1, 0), **rope))
    loop = catmull(np.array([(0.004, butt - 0.035, -0.02), (0.012, butt + 0.012, -0.05), (0.016, butt + 0.020, -0.13), (0, butt + 0.016, -0.175), (-0.016, butt + 0.012, -0.13), (-0.010, butt + 0.004, -0.05), (-0.004, butt - 0.045, -0.02)]), 22)
    pieces.append(surface.tube(loop, 0.0055, 6, (0, 1, 0), **rope))
    return pieces


def armed(p):
    """The cutlass in the right hand, the harpoon in the left one with its coiled line, and a coin."""
    joint = lambda bone: p.sk.shaped[p.sk.names.index(bone)]
    for name, hand, long, pieces in (("Cutlass", "Right", 0.9, cutlass()), ("Harpoon", "Left", reach / 2, harpoon())):
        first = len(p.pieces)
        g.hold(p, pieces, hand)
        juggle.carrier(p, name, f"Weapon{hand[0]}", joint(f"Weapon{hand[0]}"), long, (1, 0, 0))
        for piece in p.pieces[first:]:
            piece.w = np.tile(p.only(name), (len(piece.v), 1))
    # The coil hangs over the fist and swings.
    rope = dict(material="rope", color="#b48e5c")
    r = np.random.default_rng(3)
    turn = p.sk.shaped_rotation(p.sk.names.index("WeaponL"))
    place = lambda q: np.asarray(q, float) @ turn.T + joint("WeaponL")
    chain = [f"Cloth_Coil_0_{k}" for k in range(3)]
    last = "WeaponL"
    for k, bone in enumerate(chain):
        p.sk.add(bone, last, place((0, -0.085, -0.02 - 0.11 * k)))
        last = bone
    for i in range(8):
        y = -0.062 - 0.012 * i + r.normal() * 0.002
        deep, wide = r.uniform(0.25, 0.36), r.uniform(0.045, 0.062)
        loop = np.array([(0.0, y, 0.022), (wide * 0.6, y - 0.004, 0.004), (wide, y - 0.006, -deep * 0.35), (wide * 0.7, y + r.normal() * 0.012, -deep * 0.85), (0.0, y + r.normal() * 0.012, -deep), (-wide * 0.7, y + r.normal() * 0.012, -deep * 0.85), (-wide, y, -deep * 0.35), (-wide * 0.6, y, 0.004)])
        q = catmull(np.concatenate([loop, loop[:1]]), 27)[:-1]
        w = np.zeros((len(q), len(p.sk.names)))
        down = np.clip(-q[:, 2] / 0.115, 0, 2.999)
        w[:, p.sk.names.index("WeaponL")] = smoothstep(0.35, 0.0, down)
        for k, bone in enumerate(chain):
            w[:, p.sk.names.index(bone)] = np.maximum(1 - np.abs(down - 0.35 - k * 0.9), 0) * (1 if k < 2 else 1) * smoothstep(0.0, 0.35, down) + (0.3 * smoothstep(1.8, 3, down) if k == 2 else 0)
        w /= w.sum(1, keepdims=True)
        p.add(sweep(place(q), surface.circle(6, 0.0062), place((0, 1, 0)) - place((0, 0, 0)), closed=True, weights=w, surface="Weapon", **rope))
    # The line from the coil to the ring at the iron: it lies along the shaft and stretches when the harpoon flies.
    first = len(p.pieces)
    finery.line_between(p, place((0.0, -0.10, -0.022)), place((0, iron + 0.026, -0.050)), "WeaponL", "Harpoon", radius=0.0062, count=30, sag=0.012, down=place((0, 0, -1)) - place((0, 0, 0)), **rope)
    for piece in p.pieces[first:]:
        piece.surface = "Weapon"
    # The coin is hidden in the right fist until it is flipped.
    spot = joint("WeaponR")
    juggle.carrier(p, "Coin", "WeaponR", spot, 0.6, (1, 0, 0))
    piece = finery.coin(0.0150, 0.0034)
    piece = piece.moved(offset=spot - np.array([0, 0, 0.0017]))
    piece.w = np.tile(p.only("Coin"), (len(piece.v), 1))
    p.add(piece)


beats = {"Strike": 0.60, "Cheer": 0.60}
faces = {"Strike": ((0.2, 0.7, "Anger", 0.5), (1.6, 2.3, "Laugh", 0.4)), "Charm": ((1.72, 2.14, "Wink", 1.0),), "Greet": ((0.35, 1.4, "Laugh", 0.6),), "Talk": ((2.3, 3.4, "Laugh", 0.6), (0.4, 1.2, "Raise", 0.6)), "Cheer": ((0.35, 1.9, "Laugh", 0.9),)}


def acts(p, libraries):
    """How she moves: loose hips, big gestures, the harpoon on her shoulder as if it weighed nothing."""
    from act import Clips, Keys, breathe, change
    from gestures import hand
    from moves import firm, fist, strut, wave

    c = Clips(p, libraries)
    who = firm(c.actor)
    rest = who.rest_pose()
    long = lambda clip: who.library_of(clip).length(clip)
    grip = lambda side, at, along, edge, pole=None, on="chest", **more: fist(who, side, at, along, edge, pole=pole or ((0.7 if side == "Left" else -0.7), -0.3, -0.9), on=on, **more)
    blade = lambda *a, **k: grip("Right", *a, **k)
    # What the left hand is told is where the butt of the harpoon points.
    shaft = lambda *a, **k: grip("Left", *a, **k)
    shoulder = shaft((0.196, 0.862, 0.040), (-0.93, -0.26, -0.26), (-0.22, 0.95, -0.15), (0.75, -1.0, 0.1))
    stand = change(rest, hips=(-0.016, -0.034, 0), turn=(-6, 0, 5), spine=(4, -5, -9), look=(4, -7, -7), shoulders=(6, -2), left=shoulder,
                   right=blade((-0.218, 0.470, 0.040), (-0.34, -0.66, 0.67), (-0.10, -0.74, -0.66), (-0.5, 0.0, -1.0)),
                   left_foot=dict(at=(0.128, 0.020), yaw=20, pitch=0, lift=0), right_foot=dict(at=(-0.112, 0.0), yaw=-20, pitch=0, lift=0))

    def idle(t, q):
        q = breathe(q, t, 5.2, 1.1, 0.6)
        h, l, s = q["hips"], q["look"], q["spine"]
        a = wave(t, 5.2, 0.15)
        x, y, z = q["right"]["at"]
        d = q["right"]["thumb"]
        return change(q, hips=(h[0] - 0.010 * a, h[1] - 0.003 * a * a, h[2]), turn=(-6 + 2 * a, 0, 5 + 1.8 * a), spine=(s[0], s[1], s[2] - 2.4 * a), look=(l[0] + 11 * wave(t, 5.2, 0.4), l[1] + 1.5 * wave(t, 5.2, 0.1, 2), l[2] + 3 * wave(t, 5.2, 0.25)),
                      right=dict(at=(x, y + 0.006 * wave(t, 5.2, 0.1), z), thumb=(d[0] + 0.10 * wave(t, 5.2, 0, 2), d[1], d[2] + 0.06 * wave(t, 5.2, 0.2, 2))))

    c.add("Idle", 5.2, stand, tune=idle)
    # The cutlass wards, the harpoon is cocked over the shoulder.
    ready = change(rest, hips=(0, -0.070, -0.010), turn=(32, 4, 0), spine=(4, 3, 3), look=(0, 2, 3), shoulders=(10, 2),
                   right=blade((-0.115, 0.640, 0.245), (0.02, 0.64, 0.77), (0.0, -0.77, 0.64), (-0.8, -0.8, -0.1)), left=shaft((0.115, 0.945, -0.115), (0.03, -0.06, -1.0), (0.10, 1.0, -0.06), (0.9, -0.3, -0.4), on="world"),
                   left_foot=dict(at=(0.100, -0.140), yaw=60, pitch=6, lift=0), right_foot=dict(at=(-0.070, 0.135), yaw=2, pitch=0, lift=0))

    def ready_tune(t, q):
        q = breathe(q, t, 2.4, 1.5, 0.6)
        h = q["hips"]
        x, y, z = q["left"]["at"]
        a, b, d = q["right"]["at"]
        e = q["right"]["thumb"]
        return change(q, hips=(h[0], h[1] - 0.005 * wave(t, 2.4, 0, 2), h[2] + 0.008 * wave(t, 2.4, 0.2)), left=dict(at=(x, y + 0.008 * wave(t, 2.4, 0.1), z - 0.008 * wave(t, 2.4, 0.3))), right=dict(at=(a, b + 0.008 * wave(t, 2.4, 0.3), d), thumb=(e[0] + 0.10 * wave(t, 2.4, 0.1), e[1], e[2])))

    c.add("Ready", 2.4, ready, tune=ready_tune)

    def swing(length, far, lift, sway=0.0):
        def more(t, q):
            a = -wave(t, length, 0.75)
            x, y, z = q["right"]["at"]
            u, v, w = q["left"]["at"]
            return change(q, right=dict(at=(x, y + lift * a * a, z + far * a)), left=dict(at=(u, v + sway * wave(t, length, 0.1, 2), w)))
        return more

    walk = dict(hips=(0, -0.004, 0), turn=(0, -1, 0), spine=(0, -4, 0), look=(0, -4, 0), left=shoulder, right=blade((-0.215, 0.480, 0.03), (-0.26, -0.52, 0.82), (-0.10, -0.84, -0.53), (-0.5, 0.0, -1.0)))
    c.add("Walk", 1.1, walk, base="Walk_Formal_Loop", base_time=lambda t: t * long("Walk_Formal_Loop") / 1.1, tune=strut(1.1, 10, 7, 6, 0.014, line=0.4, more=swing(1.1, 0.075, 0.010, 0.004)))
    run = dict(hips=(0, -0.012, 0), turn=(0, -5, 0), spine=(4, -6, 0), look=(0, 2, 0), left=shaft((0.215, 0.925, 0.010), (0.06, -0.52, -0.85), (0.10, 0.85, -0.52), (0.9, -0.4, -0.4)), right=blade((-0.215, 0.570, 0.06), (-0.30, -0.10, 0.95), (-0.15, -0.98, -0.15), (-0.7, 0.0, -1.0)))
    c.add("Run", 0.7, run, base="Jog_Fwd_Loop", base_time=lambda t: t * long("Jog_Fwd_Loop") / 0.7, tune=strut(0.7, 6, 3, 3, 0.006, line=0.6, more=swing(0.7, 0.10, 0.02, 0.006)))

    # She talks with the cutlass, as others do with a hand.
    boast = change(stand, turn=(-4, 0, 4), spine=(-4, -6, -7), look=(-6, -8, 5), right=blade((-0.215, 0.640, 0.185), (-0.35, 0.70, 0.62), (-0.25, -0.70, 0.66), (-0.7, -0.9, -0.2)))
    wide = change(boast, spine=(-12, -7, -5), look=(-14, -9, 7), right=blade((-0.300, 0.720, 0.105), (-0.55, 0.80, 0.25), (-0.75, -0.42, 0.50), (-0.6, -1.0, -0.3)))
    aim = change(boast, hips=(-0.010, -0.040, 0.008), spine=(10, 2, -5), look=(4, 0, -4), right=blade((-0.125, 0.700, 0.290), (0.08, 0.16, 0.98), (0.05, -0.98, 0.16), (-0.8, -0.9, 0.0)))
    laugh = change(stand, hips=(-0.010, -0.030, -0.004), spine=(0, -13, -6), look=(-4, -20, 4), right=blade((-0.225, 0.590, 0.130), (-0.40, 0.35, 0.85), (-0.25, -0.92, 0.28), (-0.7, -0.6, -0.4)))
    c.add("Talk", 5.4, Keys([(0, boast, "flow"), (0.6, wide, "flow"), (1.1, change(wide, look=(-10, -7, 4), right=dict(at=(-0.290, 0.705, 0.120))), "flow"), (1.75, aim, "flow"), (2.1, change(aim, right=dict(at=(-0.130, 0.680, 0.280), thumb=(0.05, 0.26, 0.97))), "flow"), (2.65, laugh, "flow"), (3.2, change(laugh, look=(-2, -15, 7), spine=(0, -9, -6)), "flow"), (4.2, change(boast, look=(8, -5, -6), right=dict(at=(-0.205, 0.610, 0.200))), "flow"), (5.4, boast, "flow")], loop=True),
          tune=lambda t, q: breathe(q, t, 2.7, 0.7, 0.4))

    # Arms wide, as for an old friend, then the guard of the cutlass goes to her scarf.
    open_ = change(stand, hips=(-0.012, -0.030, -0.006), turn=(-4, -2, 4), spine=(-10, -10, -6), look=(-2, -13, 6), shoulders=(8, 4), right=blade((-0.318, 0.735, 0.085), (-0.42, 0.88, 0.22), (-0.85, -0.32, 0.40), (-0.6, -1.0, -0.3)))
    tip = change(stand, hips=(-0.016, -0.044, 0.004), spine=(4, 4, -7), look=(2, 5, -8), right=blade((-0.105, 0.905, 0.140), (-0.10, 0.96, 0.25), (0.80, -0.05, 0.60), (-1.0, -0.4, 0.2)))
    c.add("Greet", 2.2, Keys([(0, stand), (0.5, open_, "flow"), (0.85, change(open_, look=(2, -10, 8)), "flow"), (1.3, tip, "flow"), (1.55, change(tip, look=(2, 7, -10)), "flow"), (2.2, stand)]))

    # The cutlass goes into the ground, a coin goes up, and while it is in the air nobody watches her; then she winks and takes the blade again.
    plant = change(stand, hips=(-0.022, -0.052, 0.004), spine=(4, 4, -10), look=(-14, 12, -4), right=blade((-0.262, 0.408, 0.075), (-0.20, -0.86, 0.46), (-0.10, -0.46, -0.88), (-0.6, 0.0, -1.0), on="world"))
    free = lambda at, fingers, palm, pole, hold, **k: hand("Right", at, fingers, palm, pole, hold, **k)
    thumb = change(stand, spine=(4, -2, -7), look=(-4, 4, -5), right=free((-0.150, 0.655, 0.200), (0.30, 0.10, 0.95), (0.85, 0.50, -0.20), (-0.8, -0.9, -0.2), 0.85, on="world"))
    flick = change(thumb, look=(-6, -16, -4), right=free((-0.150, 0.695, 0.205), (0.30, 0.22, 0.93), (0.85, 0.50, -0.25), (-0.8, -0.9, -0.2), 0.70, on="world"))
    await_ = change(flick, look=(-6, -20, -4), right=free((-0.155, 0.640, 0.210), (0.30, 0.05, 0.95), (0.35, 0.93, 0.0), (-0.8, -0.9, -0.2), 0.12, on="world"))
    caught = change(flick, look=(-3, 2, -8), right=free((-0.155, 0.630, 0.215), (0.30, 0.15, 0.95), (0.60, 0.80, -0.10), (-0.8, -0.9, -0.2), 0.95, on="world"))
    wink = change(stand, hips=(-0.024, -0.040, 0.010), turn=(2, 2, 7), spine=(8, 2, -12), look=(0, 0, -13), right=free((-0.120, 0.735, 0.190), (0.35, 0.75, 0.55), (0.75, -0.05, -0.65), (-0.9, -0.8, 0.1), 0.95, on="world"))
    lowered = change(stand, look=(-8, 4, -5), right=free((-0.225, 0.490, 0.120), (0.0, -0.93, 0.36), (1.0, 0.0, 0.0), (-0.7, -0.3, -0.8), 0.5, on="world"))
    begin = {**stand, "right": respace_fist(who, stand)}
    c.add("Charm", 3.4, Keys([(0, begin), (0.42, plant, "flow"), (0.54, plant), (0.72, lowered, "flow"), (0.92, thumb, "flow"), (1.02, flick, "snap"), (1.28, await_, "flow"), (1.52, caught, "flow"), (1.86, wink, "flow"), (2.22, change(wink, look=(2, -1, -15)), "flow"), (2.50, change(lowered, look=(-8, 6, -8)), "flow"), (2.74, plant, "flow"), (2.84, plant), (3.4, begin)]))
    kept = {}

    def planted(t, at):
        if t < 0.50 or t > 2.80:
            return None
        spot, turn = at("rest")
        spot, turn = kept.setdefault("cutlass", (spot, turn))
        along = turn @ p.sk.rest[p.sk.names.index("WeaponR")][:, 1]
        deep = spot + along * 0.715
        return spot - np.array([0, (deep[1] + 0.018) * float(smoothstep(0.50, 0.60, t) * smoothstep(2.80, 2.70, t)), 0]), turn

    def flipped(t, at):
        if not 0.94 < t < 1.56:
            return None
        spot, turn = at("rest")
        if t < 1.02:
            return spot + np.array([0, 0.045 * (t - 0.94) / 0.08, 0]), turn
        s = min((t - 1.02) / 0.50, 1.0)
        top = spot + np.array([0, 0.045 * (1 - s), 0])
        return top + np.array([0, 4 * 0.42 * s * (1 - s), 0]), juggle.turned_about((1, 0, 0.3), 360 * 5 * s) @ turn

    juggle.fly(c, "Charm", "Cutlass", planted)
    juggle.fly(c, "Charm", "Coin", flipped)

    # The harpoon flies on its line, bites, and is torn back into her hand.
    aimed = lambda *a, **k: shaft(*a, on="world", **k)
    palm = lambda at, fingers, look, pole, hold: hand("Left", at, fingers, look, pole, hold, on="world")
    back = change(ready, hips=(0, -0.060, -0.055), turn=(46, -4, 0), spine=(12, -8, 5), look=(0, 0, 2), left=aimed((0.150, 0.965, -0.215), (0.02, -0.02, -1.0), (0.10, 1.0, -0.02), (0.9, -0.2, -0.5)), right=blade((-0.120, 0.720, 0.290), (-0.05, 0.50, 0.86), (0.0, -0.86, 0.50), (-0.8, -0.8, 0.0)), left_foot=dict(pitch=0), right_foot=dict(pitch=0))
    throw = change(back, hips=(0, -0.110, 0.050), turn=(-10, 14, 0), spine=(-20, 14, -2), look=(0, 0, 0), shoulders=(14, 0), left=aimed((0.095, 0.890, 0.300), (0.02, 0.02, -1.0), (0.05, 1.0, 0.02), (0.9, 0.0, -0.2)), right=blade((-0.262, 0.585, -0.020), (-0.80, 0.05, 0.60), (-0.50, -0.62, -0.60), (-0.8, 0.0, -0.9)), left_foot=dict(pitch=36))
    after = change(throw, hips=(0, -0.120, 0.055), spine=(-26, 18, -2), left=palm((0.070, 0.800, 0.330), (0.0, 0.05, 1.0), (-0.45, -0.9, 0.05), (0.9, -0.2, -0.1), 0.15))
    hold = change(after, hips=(0, -0.105, 0.030), turn=(0, 8, 0), spine=(-12, 8, 0), look=(0, 0, 2), left=palm((0.085, 0.735, 0.300), (0.0, 0.10, 1.0), (-0.95, -0.2, 0.05), (0.9, -0.5, -0.2), 0.95), left_foot=dict(pitch=26))
    yank = change(hold, hips=(0, -0.090, -0.055), turn=(42, -6, 0), spine=(18, -10, 6), look=(0, -4, 2), left=palm((0.205, 0.690, -0.060), (0.10, 0.25, 0.95), (-0.95, -0.2, 0.15), (0.9, -0.1, -0.9), 0.95), left_foot=dict(pitch=0), right=blade((-0.150, 0.640, 0.240), (-0.15, 0.55, 0.82), (0.0, -0.83, 0.55), (-0.8, -0.8, -0.1)))
    reachup = change(yank, hips=(0, -0.065, -0.030), turn=(36, -2, 0), spine=(8, -4, 4), look=(4, -8, 4), left=palm((0.120, 0.930, -0.040), (0.10, 0.95, 0.30), (-0.80, 0.25, 0.55), (0.9, -0.3, -0.3), 0.10))
    catch = change(ready, hips=(0, -0.078, -0.030), spine=(8, 0, 4), left=dict(at=tuple(np.array(ready["left"]["at"]) - (0, 0, 0.035))))
    c.add("Strike", 2.5, Keys([(0, ready), (0.40, back, "flow"), (0.60, throw, "snap"), (0.74, after, "flow"), (1.02, hold, "flow"), (1.12, hold), (1.32, yank, "snap"), (1.54, reachup, "flow"), (1.72, catch, "flow"), (2.5, ready)]))
    seen = {}

    def away(t, at):
        if t < 0.605 or t > 1.70:
            return None
        spot, turn = at("rest")
        start, straight = seen.setdefault("start", (spot, turn))
        far = start + np.array([-start[0] * 0.6, -0.20, reach - 0.35])
        if t < 1.16:
            s = min((t - 0.605) / 0.20, 1.0)
            shake = 0.02 * math.exp(-max(t - 0.80, 0) * 18) * math.sin((t - 0.80) * 90) if t > 0.80 else 0.0
            return start + (far - start) * s + np.array([0, 0.10 * 4 * s * (1 - s) + shake, 0]), straight
        s = (t - 1.16) / 0.54
        return juggle.thrown(far, spot, s ** 1.15, 0.45), juggle.turned_about((1, 0, 0), -360 * float(smoothstep(0, 1, s))) @ juggle.blended(straight, turn, s)

    juggle.fly(c, "Strike", "Harpoon", away)

    # Harpoon and cutlass go up, twice.
    dip = change(stand, hips=(-0.004, -0.075, 0), turn=(0, 4, 2), spine=(0, 8, -3), look=(0, 2, 0), left=shaft((0.215, 0.800, 0.080), (-0.93, -0.22, -0.30), (-0.22, 0.95, -0.10), (0.75, -1.0, 0.1)), right=blade((-0.205, 0.620, 0.190), (-0.15, 0.75, 0.65), (0.0, -0.65, 0.75), (-0.8, -0.7, -0.3)))
    up = change(stand, hips=(-0.004, 0.006, 0), turn=(0, -3, 0), spine=(0, -10, 0), look=(0, -17, 3), shoulders=(16, 16), left=shaft((0.185, 1.075, 0.060), (-0.96, -0.20, -0.20), (-0.20, 0.97, 0.0), (1.0, -0.3, 0.2)), right=blade((-0.215, 1.015, 0.080), (0.55, 0.78, 0.30), (-0.76, 0.62, -0.18), (-1.0, -0.3, 0.1)), left_foot=dict(pitch=16), right_foot=dict(pitch=16))
    half = change(up, hips=(-0.006, -0.040, 0), spine=(0, -7, -3), look=(-4, -12, 5), left=dict(at=(0.198, 0.985, 0.066)), right=blade((-0.255, 0.930, 0.095), (0.35, 0.89, 0.30), (-0.86, 0.38, -0.10), (-1.0, -0.4, 0.0)), left_foot=dict(pitch=0), right_foot=dict(pitch=0))
    middle = dict(right=blade((-0.185, 0.800, 0.225), (0.05, 0.97, 0.05), (0.02, -0.05, 1.0), (-1.0, -0.4, 0.0)))
    rise = change(dip, hips=(-0.004, -0.030, 0), spine=(0, 0, 0), look=(0, -6, 0), left_foot=dict(pitch=8), right_foot=dict(pitch=8), **middle)
    c.add("Cheer", 2.4, Keys([(0, stand), (0.30, dip, "flow"), (0.45, rise, "flow"), (0.60, up, "flow"), (0.88, half, "flow"), (1.14, up, "flow"), (1.42, half, "flow"), (1.74, change(stand, look=(0, -8, 0), **middle), "flow"), (1.98, change(dip, hips=(-0.008, -0.042, 0), look=(0, -4, 0)), "flow"), (2.4, stand)]))
    juggle.settle(c, "Cutlass", "Harpoon", "Coin")
    p.clips = c


def respace_fist(who, pose):
    """The right hand of a pose, told in the world instead of on the chest."""
    from moves import respace
    return respace(who, pose, "Right", "world")
