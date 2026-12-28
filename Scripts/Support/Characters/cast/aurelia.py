"""Princess Aurelia: long golden waves, a blue, white and gold bodice, a silver shoulder plate, tall cuffed boots and the banner of the sun on a spear."""
import math

import numpy as np

import garments as g
import hair as hairs
import surface
import tresses
from decals import Decal
from fitting import soften, tuck
from person import Person
from surface import Piece, catmull, lerp, smoothstep, sweep, unit

blue, white, gold, silver, brown = "#1f45a8", "#ece6da", "#d9a13a", "#b9bfca", "#3c2014"


def woman(source, aim, name, shape=None, look=None, **more):
    """A young woman of the kingdom; the characters change what they need."""
    details = {**{"eyes/eye-scale": 0.75, "mouth/mouth-lowerlip-volume": 0.45, "mouth/mouth-upperlip-volume": 0.45, "mouth/mouth-scale-horiz": 0.1, "nose/nose-scale-vert": -0.15, "nose/nose-width2": -0.3, "nose/nose-point-width": -0.3,
                  "chin/chin-width": -0.2, "cheek/cheek-bones": 0.35, "breast/nipple-point": -1.0, "breast/nipple-size": -1.0, "hip/hip-waist": 0.25, "neck/neck-scale-horiz": -0.2}, **(shape or {}).pop("details", {})}
    shape = {**dict(gender="female", muscle=0.55, weight=0.46, height=0.55, proportions=1.0, cup=0.85, firmness=0.9), **(shape or {}), "details": details}
    look = {**dict(skin="#e2aa86", lips="#bf5a58", lips_amount=0.85, eyeshadow="#8a5a50", eyeshadow_amount=0.35, blush=0.34, nose=0.12, liner=0.95, lower_liner=0.4, roughness=0.5, cavity=0.55, shine=0.4, muscle=0.22, muscle_parts=("collar", "belly", "back", "limbs"),
                   brow=dict(color="#6a4522", width=0.1)), **(look or {})}
    return Person(name, source, aim, shape, look, **{**dict(eyes="#4a86c8", head=1.1, hands=1.0, tall=1.72), **more})


def make(source, aim):
    p = woman(source, aim, "aurelia",
              dict(cup=1.0, weight=0.5, details={"torso/torso-scale-horiz": 0.1, "hip/hip-scale-horiz": 0.3, "torso/measure-hips-circ": 0.25, "legs/measure-thigh-circ": 0.35, "eyes/eye-scale": 1.15, "eyes/eye-height2": 0.35, "nose/nose-scale-horiz": -0.3, "nose/nose-point": 0.25, "nose/nose-volume": -0.25, "mouth/mouth-lowerlip-volume": 0.8, "mouth/mouth-upperlip-volume": 0.85,
                                                "chin/chin-width": -0.45, "chin/chin-height": -0.2, "cheek/cheek-volume": 0.25, "head/head-oval": 0.4, "forehead/forehead-scale-vert": -0.35, "eyebrows/eyebrows-angle": 0.3}),
              dict(skin="#e0a27a", brow=dict(color="#6e4218", width=0.135, slant=0.4), lips="#c4504e", lips_amount=0.95, blush=0.42, eyeshadow="#8a5038", eyeshadow_amount=0.4, socket=0.14), eyes="#3f7fc4", heel=0.085, sole=0.014, mood={"Smile": 0.22})
    p.own_expressions = {"Wink": {"eye-left-closure": 1.12, "mouth-corner-puller": 0.7}}
    p.eye_bones()
    p.weapon_bones()
    bodice(p)
    skirt(p)
    boots(p)
    metal(p)
    p.loose_below = p.y("chin")
    mane(p)
    banner(p)
    return p


def mane(p):
    """Golden waves from a parting in the middle, clear of the face, falling over back and shoulders to the hips."""
    shoulder = p.joint["LeftUpperArm"]
    t = tresses.Tresses(p, "#dca53c", tip="#f8d987", root="#b07c2e", seed=21, cap=0.85, line=((0, 25, 45, 60, 72, 80, 92, 105, 130, 180), (41, 40, 33, 20, 4, -10, 4, -14, -36, -42)),
                        obstacles=[(shoulder + (0.01, 0.0, 0.0), (0.11, 0.11, 0.115))])
    t.grown(66, 0.74, tresses.parted(side=0.7, back=0.75), lift=0.42, volume=0.036, gravity=0.3, front=34, layers=0.42, messy=0.25)
    # The hair that frames the face leaves the parting, swings out past the temples and falls back over the shoulders.
    for s in (1, -1):
        for a, start, out, end in ((5, 80, 0.012, 0.66), (10, 66, 0.014, 0.6), (14, 55, 0.014, 0.52), (22, 47, 0.012, 0.44), (32, 40, 0.010, 0.36)):
            path = t.on_head([(s * a, start, 0.0), (s * (a + 16), start - 1, out + 0.006), (s * (a + 40), start - 18, out + 0.014), (s * (a + 58), start - 42, out + 0.018), (s * (a + 70), start - 66, out + 0.02)])
            last = path[-1]
            path = np.concatenate([path, [last + (s * 0.022, -0.09, -0.025), last + (s * 0.045, -0.09 - end * 0.35, -0.07), last + (s * 0.07, -0.09 - end * 0.8, -0.09)]])
            t.guide(path, size=0.9, spread=0.028, start=0.45)
    t.swing((180, 145, -145, 100, -100), joints=6, least=0.4)
    t.clumps(children=(1, 2, 2), widths=(0.07, 0.038, 0.013), wave=0.03, wave_length=0.27, sides=(5, 4, 3), segments=(24, 24, 18), taper=(0.22, 0.12))
    t.add()


def bodice(p):
    """The top: a high collar, a keyhole and a white middle between blue flanks, edged with gold."""
    under = p.y("under-0.045")
    apex = p.apex
    # The keyhole is a pointed oval from the collar down between the breasts.
    v = p.v
    top, bottom = p.y("neck-0.022"), p.y("under+0.005")
    t = np.clip((v[:, 1] - bottom) / (top - bottom), 0, 1)
    half = np.interp(t, [0, 0.12, 0.3, 0.5, 0.7, 0.88, 0.97, 1], [0, 0.022, 0.05, 0.066, 0.062, 0.04, 0.018, 0])
    hole = np.where((v[:, 2] > 0) & (v[:, 1] > bottom) & (v[:, 1] < top), half - np.abs(v[:, 0]), -0.05)
    body = p.torso([(0, "neck+0.012"), (40, "neck+0.012"), (70, "neck+0.0"), (76, "shoulder+0.005"), (72, "pit+0.035"), (84, "pit-0.02"), (100, "pit-0.03"), (125, "pit+0.02"), (128, "shoulder+0.02"), (120, "neck+0.0"), (180, "neck+0.015"), (180, under), (0, under)])
    neck = np.where((p.vw[:, p.sk.names.index("Neck")] > 0.2) & (v[:, 1] < p.y("neck+0.03")), v[:, 1] - p.y("neck+0.03"), 1.0)
    field = np.maximum(np.minimum(body, neck), hole)
    # A halter: from the sides of the neck straight down to below the arms, the shoulders stay bare.
    reach = np.interp(v[:, 1], [p.y("pit-0.02"), p.y("pit+0.03"), p.y("shoulder"), p.y("neck"), p.y("neck+0.05")], [0.25, 0.142, 0.108, 0.07, 0.07])
    field = np.maximum(field, np.where(v[:, 1] > p.y("pit-0.02"), np.abs(v[:, 0]) - reach, -1.0))
    arms = sum(p.vw[:, p.sk.names.index(f"{s}UpperArm")] for s in ("Left", "Right"))
    field = np.maximum(field, (arms - 0.3) * 0.12)
    fit = np.stack([np.clip(np.abs(p.angle) / 180, 0, 1), np.clip((v[:, 1] - under) / (p.y("neck+0.03") - under), 0, 1)], 1)
    d = Decal("aurelia_bodice", blue)
    edge = [(0.155, 0.0), (0.165, 0.2), (0.235, 0.40), (0.24, 0.50), (0.19, 0.62), (0.1, 0.72), (0.0, 0.76), (0, 0)]
    d.polygon(edge, white)
    d.line(edge[:6], gold, 0.012, metal=True)
    s = p.shell(field, offset=0.006, smooth=10, least=0.0035, fit=fit, material="cloth", decal=d.save(), span=0.3, contrast=0.5, wear=0.15)
    tuck(p, field, 0.008)
    soften(p, s, p.apex, 0.035, 140)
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
    for y in ("neck-0.026", "under+0.0"):
        q = np.array([0, p.y(y), 0.0])
        q[2] = p.body.outer((0, q[1], 0), (0, 0, 1)) + 0.008
        p.place(g.gem(0.011, 0.007, 4, 1.4, material="gold", color=gold), q, out=(0, 0, 1), snap=False)


def skirt(p):
    """Belt, briefs and the long panels in front and behind."""
    top = lambda a: p.y("hip+0.075") - 0.045 * np.cos(np.radians(a)) ** 3 * (np.abs(a) < 90) + 0.012 * smoothstep(60, 100, np.abs(a))
    briefs(p, blue, "hip+0.085")
    b = g.belt(p, top, width=0.05, thick=0.008, lift=0.007, material="gold", color="#c08a30", image="filigree", span=0.12, contrast=1.0, wear=0.9)
    for edge in (-1, 1):
        ring = b.path + np.array([0, 0.024 * edge, 0])
        p.add(sweep(ring, surface.circle(6, 0.0058), b.out, closed=True, weights=b.path_w, material="gold", color=gold))
    front = b.path[np.argmax(b.path[:, 2])]
    for piece in (g.disc(0.052, 0.018, sides=32, material="gold", color=gold), g.gem(0.024, 0.026, 12, material="gold", color="#e8b850")):
        p.place(piece, front, out=(0, 0.05, 1), snap=False, w=p.only("Hips"))
    d = Decal("aurelia_panel", blue, 512, 1024)
    for s in (0, 1):
        x = lambda q: q if s == 0 else 1 - q
        d.polygon([(x(0), 0), (x(0.2), 0), (x(0.17), 1), (x(0), 1)], white)
        d.line([(x(0.2), 0), (x(0.17), 1)], gold, 0.034, metal=True)
    d.border(gold, 0.045, sides="lrb")
    path = (b.path - np.array([0, 0.012, 0]), b.out)
    picture = d.save()
    hem = lambda u: 0.05 * np.sin(u * math.pi) * -1 + 0.03 * np.sin(u * 9)
    g.panel(p, "Front", (-27, 27), None, 0.76 * p.grown, flare=2.0, columns=25, rows=22, chains=3, joints=5, folds=2.6, fold_depth=0.026, path=path, hem=hem, seed=1, material="cloth", decal=picture, contrast=0.45, folds_paint=0)
    g.panel(p, "Back", (142, 218), None, 0.78 * p.grown, flare=1.6, columns=27, rows=22, chains=3, joints=5, folds=3.2, fold_depth=0.028, path=path, hem=hem, seed=2, material="cloth", decal=picture, contrast=0.45)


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


def boots(p):
    """Glossy brown boots over the knee, with wide turned down cuffs and heels."""
    g.boots(p, top=1.42, offset=0.007, rows=44, columns=28, wrinkle=0.015, color=brown, material="gloss", sole=0.012, heel=0.085, heel_size=0.026, heel_tip=0.45, point=0.55, sole_color="#24140c")
    for side, _ in g.sides:
        cuff = g.fold_over(p, side, "UpperLeg", 0.52, 0.10, flare=0.024, offset=0.012, wave=0.003, material="gloss", color="#452617")
        g.cuff_ring(p, side, "LowerLeg", 0.06, width=0.016, thick=0.006, lift=0.010, material="gloss", color="#472818")


def metal(p):
    """Circlet, shoulder plate and bracers."""
    look = dict(material="gold", color="#c8923a", image="filigree", span=0.16, contrast=0.9)
    for side, _ in g.sides:
        g.bracer(p, side, 0.36, 0.92, offset=0.008, flare=0.012, trim=dict(width=0.012, thick=0.013, material="gold", color=gold), **look)
    shoulder = p.joint["LeftUpperArm"]
    g.plate(p, "Left", shoulder + np.array([0.0, 0.004, 0.002]), (0.112, 0.108, 0.114), angles=(-84, 84), reach=(-22, 104), lames=3, step=0.014, tilt=14, ridge=0.008, material="steel", color=silver, trim=dict(width=0.009, thick=0.009, material="gold", color=gold))
    p.place(g.stud(0.012, 0.009, sides=12, material="gold", color=gold), shoulder + np.array([0.004, 0.036, 0.107]), out=(0.2, 0.2, 1), snap=False, w=p.only("LeftUpperArm") * 0.75 + p.only("LeftShoulder") * 0.25)
    # The circlet crosses the forehead below the hairline and hides in the hair.
    eye = p.h.joint("joint-l-eye")
    y = eye[1] + 0.052 * p.grown
    path, out = g.around(p, lambda a: y + 0.012 * smoothstep(20, 120, np.abs(a)), 0.003, 64, p.limb_body("", "head"), center=(0, y, eye[2] - 0.09))
    p.add(sweep(path, surface.strap_profile(0.0085, 0.0045), out, closed=True, weights=np.tile(p.only("Head"), (64, 1)), material="gold", color=gold))
    front = path[np.argmax(path[:, 2])]
    p.place(g.gem(0.0105, 0.007, 4, 1.9, material="gold", color="#e8bc58"), front, out=(0, 0.15, 1), lift=0.003, snap=False, w=p.only("Head"))


def banner(p):
    """The spear with the banner of the sun, in her right hand. The cloth hangs on bones of its own."""
    low, high = -1.14, 0.78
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
faces = {"Strike": ((0.5, 1.15, "Open", 0.9),), "Charm": ((0.3, 2.5, "Smile", 0.8), (1.0, 1.5, "Wink", 1.0)), "Greet": ((0.2, 1.8, "Smile", 0.7),), "Cheer": ((0.4, 1.8, "Open", 0.6), (0.4, 2.0, "Smile", 0.8))}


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
                   left=dict(at=(0.123, 0.572, -0.022), pole=(1, 0.12, -0.45), fingers=(-0.42, -0.5, 0.76), thumb=(-0.75, 0.3, -0.45), grip=0.22, thumb_grip=0.4, on="hips"),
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
    from moves import two_hands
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
