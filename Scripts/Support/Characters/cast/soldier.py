"""The hero before the relic: a common soldier of ordinary build in a laced linen shirt, baggy trousers and slouched boots."""
import math

import numpy as np

import garments as g
import groom
import hair as hairs
import squad
from person import Person
from surface import lerp, smoothstep, unit


def male_brow(color, width=0.17, drop=0.0, calm=0.0):
    """Straight heavy brows close above the eyes. Calm lifts their inner ends, which otherwise look stern."""
    return dict(color=color, width=width, line=[(-0.68, 0.58 - drop + 0.20 * calm), (-0.2, 0.7 - drop + 0.07 * calm), (0.35, 0.8 - drop - 0.04 * calm), (0.95, 0.52 - drop)])


def body(source, aim, name="soldier", shape=None, look=None, **more):
    shape = {**dict(gender="male", muscle=0.56, weight=0.46, height=0.5, proportions=0.8, details={"chin/chin-jaw-drop": 0.2, "chin/chin-width": 0.35, "eyes/eye-scale": 0.35, "torso/torso-vshape": 0.05, "torso/measure-shoulder-dist": -0.35, "arms/upperarm-shoulder-muscle": -0.4, "arms/upperarm-muscle": -0.2, "nose/nose-scale-vert": -0.1, "cheek/cheek-bones": 0.25}), **(shape or {})}
    look = {**dict(skin="#cf9068", stubble=0.35, stubble_color="#5a4030", liner=0.45, lips="#b9705a", lips_amount=0.45, blush=0.22, nose=0.2, cavity=0.5, brow=male_brow("#3a2416", calm=0.15)), **(look or {})}
    # The lips of the body everybody is made from stand a little open.
    more["mood"] = {"mouth-open": -0.06, **more.get("mood", {})}
    return Person(name, source, aim, shape, look, **{**dict(even_chest=True, eyes="#7a5230", head=1.1, hands=1.1, sole=0.018, tall=1.78), **more})


def trousers(p, color="#6d4c30", bag=0.024, top="hip+0.09", end=0.56, cloth="linen", wrinkle=0.015, hem=None, seat=False, **looks):
    """Baggy trousers from the belt down into the boots, in one piece. With a seat the cloth hangs straight across behind instead of clinging to what is under it."""
    fold = g.creases(p, 1.0, 9)
    high = p.y(top)
    lower = np.minimum(p.limb("LeftLowerLeg", -0.6, end), p.limb("RightLowerLeg", -0.6, end))
    upper = np.minimum(p.limb("LeftUpperLeg", -0.6, 1.3), p.limb("RightUpperLeg", -0.6, 1.3))
    hips = np.where(p.torso_share > 0.02, p.v[:, 1] - high, 1.0)
    field = np.minimum(np.minimum(lower, upper), np.where(p.torso_share > 0.5, hips, 1.0))
    field = np.maximum(field, p.v[:, 1] - high)
    if hem is not None:
        field = np.maximum(field, hem(p))
    knee, ankle, hip = p.joint["LeftLowerLeg"][1], p.joint["LeftFoot"][1], p.joint["LeftUpperLeg"][1]

    def offset(v, n):
        y = v[:, 1]
        low = lerp(knee, ankle, end)
        loose = np.interp(y, [low, low + 0.02, low + 0.06, knee, lerp(knee, hip, 0.6), hip, high - 0.02, high], [0.3, 1.0, 1.3, 0.95, 0.8, 0.5, 0.3, 0.12])
        # Between the legs the cloth has to stay on its own side.
        room = np.clip(np.abs(v[:, 0]) / 0.05, 0.12, 1)
        folds = fold(v, (0.8, 1.9, 0.8), 8.5)
        deep = np.interp(y, [low, low + 0.05, knee, lerp(knee, hip, 0.5), hip, high], [0.8, 1.5, 1.2, 0.8, 0.7, 0.4])
        return 0.007 + bag * loose * room + folds * wrinkle * deep * room

    def across(v, n, skin):
        x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]
        back = p.joint["LeftUpperLeg"][2]
        behind = (z < back) & (x < 0.2)
        rows = np.arange(hip - 0.16, high - 0.004, 0.01)
        rear, wide = np.zeros(len(rows)), np.zeros(len(rows))
        for k, row in enumerate(rows):
            near = np.flatnonzero(behind & (np.abs(y - row) < 0.016))
            k_rear = near[np.argmin(z[near])]
            rear[k], wide[k] = z[k_rear], x[k_rear]
        soft = np.ones(5) / 5
        rear, wide = (np.convolve(np.pad(a, 2, mode="edge"), soft, "valid") for a in (rear, wide))
        # Below the seat it goes over into the two legs again.
        share = smoothstep(hip - 0.125, hip - 0.055, y) * smoothstep(high + 0.01, high - 0.02, y) * behind * smoothstep(1.25, 0.85, x / np.interp(y, rows, wide))
        flat = np.interp(y, rows, rear) + 0.45 * fold(skin, (0.6, 1.5, 0.6), 8.5) * wrinkle
        v[:, 2] = np.where(z > flat, lerp(z, flat, share), z)
        return v

    return p.shell(field, offset=offset, smooth=5, least=0.004, shape=across if seat else None, material=cloth, color=color, **looks)


def shirt(p, color="#cdbb98", bag=0.026, neck=None, sleeve=0.86, tuck="hip+0.085", wrinkle=0.013, slit=True, hem=None, cloth="linen", chest=1.0, hanging=False, **looks):
    """A wide linen shirt that blouses over the belt. Chest makes it closer or wider around the torso alone; hanging lets its hem hang free instead."""
    fold = g.creases(p, 1.0, 5)
    low = p.y(tuck)
    collar = neck or [(0, "neck-0.085"), (7, "neck-0.07"), (35, "neck-0.035"), (80, "neck-0.0"), (140, "neck+0.012"), (180, "neck+0.01")]
    body_part = p.torso([(0, collar[0][1])] + list(collar[1:]) + [(180, low), (0, low)])
    if slit:
        v = p.v
        cut = (0.032 * smoothstep(p.y("neck-0.24"), p.y("neck-0.06"), v[:, 1])) - np.abs(v[:, 0])
        cut = np.where((v[:, 2] > p.joint["UpperChest"][2]) & (v[:, 1] > p.y("neck-0.24")), cut, -1)
        body_part = np.maximum(body_part, cut)
    arms = np.minimum(np.minimum(p.limb("LeftUpperArm", -0.6, 1.4, 0.35), p.limb("RightUpperArm", -0.6, 1.4, 0.35)), np.minimum(p.limb("LeftLowerArm", -0.6, sleeve), p.limb("RightLowerArm", -0.6, sleeve)))
    shoulders = np.where(p.torso_share < 0.999, np.where(p.v[:, 1] > p.y("pit-0.08"), -0.01, 1.0), 1.0)
    neckline = p.torso([(0, collar[0][1])] + list(collar[1:]) + [(180, low - 0.3), (0, low - 0.3)])
    arm_share = sum(p.vw[:, p.sk.names.index(f"{s}{b}")] for s in ("Left", "Right") for b in ("Shoulder", "UpperArm", "LowerArm"))
    field = np.minimum(body_part, arms)
    field = np.minimum(field, np.where((arm_share > 0.02) & (p.v[:, 1] < p.y("neck-0.02")), -0.01, 1.0))
    if slit:
        field = np.maximum(field, cut)
    if hem is not None:
        field = np.maximum(field, hem(p))
    elbow, hand = p.joint["LeftLowerArm"], p.joint["LeftHand"]

    def offset(v, n):
        y = v[:, 1]
        arm = np.clip((np.abs(v[:, 0]) - p.joint["LeftUpperArm"][0] * 1.02) / 0.08, 0, 1)
        t = np.clip(((v * (np.sign(v[:, :1]) * (1, 0, 0) + (0, 1, 1))) - elbow) @ unit(hand - elbow) / np.linalg.norm(hand - elbow), -1, 1)
        loose = np.interp(y, [low, low + 0.024, low + 0.05, low + 0.09, low + 0.18, p.y("bust"), p.y("neck")], [0.05, 0.12, 0.95, 1.3, 0.95, 0.45, 0.1])
        sleeve_loose = np.interp(t, [-1, -0.2, 0.3, sleeve - 0.12, sleeve - 0.03, sleeve], [0.55, 0.9, 1.1, 1.35, 0.5, 0.2])
        if hanging:
            loose = np.interp(y, [low, low + 0.012, low + 0.18, p.y("bust"), p.y("neck")], [1.25, 1.2, 0.85, 0.45, 0.1])
        folds = fold(v, (1.1, 1.0, 1.0), 9)
        return 0.006 + bag * lerp(loose * chest, sleeve_loose, arm) + lerp(chest, 1.0, arm) * folds * wrinkle * lerp(np.interp(y, [low, low + 0.1, p.y("bust"), p.y("neck")], [1.1, 1.2, 0.7, 0.2]), np.interp(t, [-1, 0, 1], [0.6, 1.2, 1.2]), arm)

    return p.shell(field, offset=offset, smooth=5, least=0.004, material=cloth, color=color, **looks)


def short_hair(p, color="#4a2c18", length=0.075, count=230, volume=0.012, messy=0.5, seed=4, tip=None, fringe=0.05, cap=True, back=1.0, width=0.024, root=None, line=None, segments=7, sides=6, temples=1.0):
    """Short untidy hair, combed forward and to one side. Temples makes it shorter around the ears."""
    h = hairs.Hair(p, color, tip=tip, root=root, seed=seed, line=line)
    if cap:
        h.cap(shade=0.62)
    roots = h.roots(count, jitter=0.5, margin=2)
    az, el = h.angles(roots)
    r = h.random

    def comb(q, n):
        a, e = h.angles(q)
        front = smoothstep(75, 20, a)
        d = np.stack([0.75 * np.ones(len(q)) * front + np.sign(q[:, 0]) * 0.35 * (1 - front), -0.35 - 0.5 * (1 - front), 1.0 * front - 0.55 * (1 - front)], 1)
        return unit(d - n * (d * n).sum(1, keepdims=True))

    def start(q, n):
        return comb(q, n) * 0.7 + n * 0.75 + r.normal(size=q.shape) * 0.38 * messy

    size = length * r.uniform(0.7, 1.25, len(roots)) * np.where(az < 40, 1 + fringe * 6, 1.0) * np.where(az > 120, back, 1.0) * np.where((az > 42) & (az <= 125) & (el < 48), temples, 1.0)
    paths = h.grow(roots, size, start, comb, gravity=0.16, clearance=volume * (0.35 + 0.9 * smoothstep(0, 70, el)) + 0.004, stiff=0.72, step=0.007, face=False, spread=0.8 * messy)
    h.locks(paths, width, flat=0.42, segments=segments, sides=sides, wave=0.0025, waves=1.2, taper=(0.55, 0.2), tip=0.0)
    h.add()
    return h


def untidy(p, colors, seed=4, length=1.0, volume=0.015, tousled=0.22, fringe=11, brow=1.0, lock=0.013):
    """Short thick hair that nobody has combed today: it falls forward from the crown, over the brow, and lies close at the sides."""
    line = ((0, 2.30), (12, 2.42), (22, 2.35), (30, 1.95), (37, 1.35), (42, 0.95), (46, 0.35), (49, -0.55), (56, -0.60), (59, 0.35), (68, 0.85), (86, 0.85), (97, 0.05), (106, -1.2), (119, -2.4), (150, -2.75), (180, -2.85))

    def comb(q):
        ahead = smoothstep(75, 30, q.angle)
        top = smoothstep(1.2, 2.8, q.high)
        return np.stack([0.35 * ahead * top, lerp(-0.75 + 0.5 * top, 1.0, smoothstep(105, 150, q.angle)), 1.0 + 0 * q.x], 1)

    mass = groom.crop(p, colors, line, comb, lambda q: 0.0055 + volume * smoothstep(0.9, 3.0, q.high) + 0.004 * smoothstep(110, 160, q.angle) * smoothstep(-3.0, 0.5, q.high), lock=lock, depth=0.0042, reach=0.06, seed=seed)
    eye, size = p.h.joint("joint-l-eye"), np.linalg.norm(p.h.joint("joint-l-eye") - p.h.joint("joint-r-eye")) / 2

    def way(q, m):
        up = smoothstep(1.4, 2.8, (q[:, 1] - eye[1]) / size)
        ahead = smoothstep(eye[2] - 0.13, eye[2] - 0.05, q[:, 2])
        d = lerp(np.stack([np.sign(q[:, 0]) * 0.25, -1.0 + 0.3 * up, -0.35 + 0 * up], 1), np.stack([0.60 + 0 * up, -0.35 - 0.5 * (1 - up), 1.0 + 0 * up], 1), (up * ahead)[:, None])
        return unit(d - m * (d * m).sum(1, keepdims=True))
    before = lambda v: (np.abs(v[:, 0]) < 1.5 * size) & (v[:, 2] > eye[2] - 0.055)
    groom.layers(p, mass, way, colors, ((2.2, 9, 70, 0.066 * length, 0.0150, 0.0016, dict(messy=tousled, away=0.10, cling=0.65, fall=0.35)), (0.9, 2.2, 24, 0.042 * length, 0.0100, 0.0006, dict(messy=tousled * 0.4, away=0.06, where=lambda v: v[:, 2] < eye[2] - 0.07)), (-2.8, 0.9, 24, 0.040 * length, 0.0105, 0.0006, dict(messy=tousled * 0.5, away=0.10)),
                                         (2.45, 3.1, fringe, 0.052 * brow, 0.0115, 0.0030, dict(where=before, messy=tousled * 0.6, away=0.06, fall=0.25))), seed=seed)
    return mass


def dress(p, shirt_color="#cdbb98", trouser_color="#6d4c30", boot_color="#6a4022"):
    """The clothes of the hero before the relic."""
    trousers(p, trouser_color, seat=True)
    s = shirt(p, shirt_color, bag=0.017, chest=1.3)
    # The hem around neck and slit, and the wrists.
    wrist = p.y("pit")
    p.trim(s, width=0.014, thick=0.007, select=lambda l: np.abs(l["p"][:, 0]).mean() < 0.12 and l["p"][:, 1].mean() > p.y("bust"), material="linen", color="#bda982")
    for side, _ in g.sides:
        g.cuff_ring(p, side, "LowerArm", 0.86, width=0.03, thick=0.007, lift=0.007, material="linen", color="#c2af8a")
    top = p.y("neck-0.095")
    rows = np.linspace(0, 1, 5)
    line = lambda sign: np.array([[sign * lerp(0.03, 0.012, t), lerp(top, p.y("neck-0.225"), t), 0.3] for t in rows])
    left, _, _ = p.body.nearest(np.array([[q[0], q[1], p.body.outer((q[0], q[1], -0.05), (0, 0, 1)) - 0.05] for q in line(1)]))
    right = left * (-1, 1, 1)
    g.lacing(p, left + (0.008, 0, 0.012), right + (-0.008, 0, 0.012), radius=0.0024, tails=0.07, color="#5a3a24")
    b = g.belt(p, p.y("hip+0.088"), width=0.044, thick=0.008, lift=0.014, material="leather", color="#6b3a1e", wear=0.8)
    front = b.path[np.argmax(b.path[:, 2])]
    p.place(g.buckle(0.052, 0.046, 0.0055, color="#b0a894"), front, lift=0.0, snap=False, out=(0, 0, 1), w=b.path_w[0])
    g.boots(p, top=0.66, offset=0.013, wrinkle=0.009, color=boot_color, sole=0.018, heel_size=0.031, heel_tip=1.0, bulk=0.004)


def make(source, aim):
    p = body(source, aim)
    p.eye_bones()
    p.weapon_bones(squad.aslant)
    dress(p)
    # The game lays the color the player has chosen over this neutral grey, as it does with the hair of the champion.
    untidy(p, ("#585858", "#b4b4b4", "#eeeeee"))
    g.hold(p, g.sword())
    return p


beats = {"Swing": 0.41, "BlockHit": 0.05, "Seize": (0.42, 1.2), "Struck": 0.06}


def gaits(f, walk=1.16667, run=0.73333, stoop=4, sway=4, twist=8, along=(-0.09, -0.68, 0.73), carried=(-0.40, 0.10, 0.91), chest=0, line=None, bounce=0.0, left=None, knees=0.0, more=None):
    """Walk and Run with the sword in the hand, as every soldier does them; each gives them a bearing of his own. Stoop bends the back forward, knees (0.05) keeps short legs from bending the wrong way in the run."""
    from fights import gait

    fist = left or dict(at=(0.185, 0.505, 0.055), pole=(0.7, 0.05, -1), fingers=(-0.06, -1, 0.25), thumb=(-0.35, 0.2, 1), grip=0.5, on="chest")
    q = dict(slant=squad.aslant, hips=(0, 0, 0), turn=(0, 0, 0), spine=(0, stoop - 13, 0), look=(0, chest, 0), shoulders=(-3, -3), left=fist,
             shaft=squad.carried_low(f, along, out=0.12, ahead=0.05, straight=0.96))
    f.loop("Walk", walk, q, base="Walk_Loop", base_time=lambda t: t * 1.33333 / walk, tune=gait(walk, sway, twist, 2.5, 0.004, bob=bounce, line=line, right=0.05, left=0.055, more=more))
    q = dict(slant=squad.aslant, hips=(0, 0, 0), turn=(0, 0, 0), spine=(0, stoop - 16, 0), look=(0, chest, 0), shoulders=(2, 2),
             left=dict(at=(0.175, 0.585, 0.10), pole=(0.7, 0.05, -1), fingers=(-0.30, 0.25, 0.95), thumb=(-0.2, 0.95, -0.2), grip=0.85, on="chest"),
             shaft=dict(at=(-0.195, 0.545, 0.065), along=carried, edge=(0, -0.95, 0.2), on="chest", right_pole=(-0.7, 0.0, -1)))
    if knees:
        q["knees"] = knees
    f.loop("Run", run, q, base="Jog_Fwd_Loop", base_time=lambda t: t * 0.93333 / run, tune=gait(run, sway * 0.8, twist, 2, 0.003, phase=0.37, line=line, right=0.065, left=0.10, more=more))


def swing(f, ready, name="Swing", length=1.0, impact=0.41, wide=1.0, stumble=1.0, crouch=0.0, feet=None):
    """One rough swing from the right shoulder down to the left, with a long wind-up and a stumble after it. Wide makes the arc bigger, stumble says how badly it carries him along."""
    from act import change
    from fights import nudge, shake

    s = length / 1.0
    k = impact / 0.41
    a, b = ready["left_foot"], ready["right_foot"]
    lx, lz = a["at"]
    rx, rz = b["at"]
    drawn = change(ready, hips=(-0.01, -0.055 - crouch, -0.02), turn=(ready["turn"][0] * 0.4 - 14, 4, 0), spine=(-18, 2, -3), look=(2, 4, 0), shaft=dict(at=(-0.285, 0.735, 0.115), along=(-0.25, 0.85, -0.2), edge=(0, 0.25, 0.95), right_pole=(-0.9, -0.6, -0.2)),
                   left=dict(at=(0.17, 0.64, 0.17)), right_foot=dict(lift=0.03, pitch=8, at=(rx, rz - 0.02)))
    back = change(drawn, hips=(-0.018, -0.035 - crouch, -0.045), turn=(-26 * wide, -5, 0), spine=(-24 * wide, -11, -5), look=(4, 5, 0), shoulders=(6, 12), shaft=dict(at=(-0.215, 0.935, -0.040), along=(0.10, 0.18, -1), edge=(-0.2, 0.95, 0.15), right_pole=(-0.95, -0.25, 0.25)),
                  left=dict(at=(0.11, 0.66, 0.245), fingers=(-0.2, 0.4, 0.9)), right_foot=dict(lift=0.045, pitch=2, at=(rx, rz + 0.01)))
    over = change(back, hips=(-0.005, -0.055 - crouch, 0.015), turn=(-8 * wide, 6, 0), spine=(-6 * wide, 4, 2), shaft=dict(at=(-0.155, 0.905, 0.165), along=(-0.05, 0.90, 0.35), edge=(0.25, -0.4, 0.9)), right_foot=dict(lift=0.02, pitch=-6, at=(rx, rz + 0.05)))
    hit = change(over, slant=squad.outstretched, hips=(0.006, -0.10 - crouch, 0.055), turn=(12 * wide, 15, 2), spine=(14 * wide, 17, 4), look=(2, 10, 0), shoulders=(0, 0), shaft=dict(at=(-0.045, 0.665, 0.295), along=(0.10, 0.25, 0.97), edge=(0.55, -0.8, 0.15), right_pole=(-0.8, -0.7, 0.0)),
                 left=dict(at=(0.255, 0.60, 0.02), pole=(0.7, -0.4, -0.8), fingers=(0.6, 0.1, 0.6), thumb=(-0.1, 0.95, 0)), right_foot=dict(lift=0.0, pitch=0, at=(rx, rz + 0.065)), left_foot=dict(pitch=22, at=(lx, lz)))
    low = change(hit, hips=(0.022, -0.125 - crouch, 0.072 + 0.01 * stumble), turn=(24 * wide, 20, 5), spine=(28 * wide, 24, 8), look=(8, 24, 4), shaft=dict(at=(0.115, 0.535, 0.215), along=(0.50, -0.45, 0.75), edge=(0.5, -0.5, -0.6), right_pole=(-0.6, -0.8, 0.2)), left=dict(at=(0.285, 0.64, -0.06), fingers=(0.8, 0.3, 0.2)))
    # The left foot has to catch what the blow has thrown out of balance.
    caught = change(low, hips=(0.028 * stumble, -0.10 - crouch, 0.075), turn=(16, 14, -4 * stumble), spine=(16, 14, -6 * stumble), look=(4, 12, -3), shaft=dict(at=(0.045, 0.53, 0.245), along=(0.42, -0.35, 0.84), edge=(0.3, -0.75, -0.4)), left=dict(at=(0.30, 0.70, 0.02), fingers=(0.75, 0.45, 0.4)),
                    left_foot=dict(at=(lx + 0.055 * stumble, lz + 0.09 * stumble), pitch=0))
    keys = [(0, ready), (0.13 * k, drawn, "flow"), (0.27 * k, back), (0.345 * k, over, "flow"), (0.41 * k, hit, "snap"), (0.41 * k + 0.10 * s, low), (0.41 * k + 0.27 * s, caught, "flow"), (0.41 * k + 0.41 * s, change(caught, slant=squad.held_up, hips=(0.0, -0.06 - crouch, 0.02), turn=(ready["turn"][0] * 0.7, 6, 1), spine=(0, 8, 1), look=(0, 4, 0), shaft=dict(at=(-0.075, 0.585, 0.275), along=(0.15, 0.1, 0.98), edge=(0, -0.95, 0.1)))), (length, ready)]
    ends = [("left_foot", 0.41 * k + 0.09 * s, 0.41 * k + 0.25 * s, (lx, lz), (lx + 0.055 * stumble, lz + 0.09 * stumble), a["yaw"], a["yaw"] - 14, 0.035), ("left_foot", length - 0.24 * s, length - 0.05 * s, (lx + 0.055 * stumble, lz + 0.09 * stumble), (lx, lz), a["yaw"] - 14, a["yaw"], 0.03),
            ("right_foot", length - 0.36 * s, length - 0.18 * s, (rx, rz + 0.065), (rx, rz), b["yaw"], b["yaw"], 0.025)]
    f.blow(name, keys, hips=0.045, spine=0.025, look=0.03, steps=ends, tune=lambda t, q: nudge(q, spine=(0, shake(t, 0.42 * k, 1.5), 0), shaft=(0, 0.004 * shake(t, 0.42 * k), 0)))


def struck(f, ready, force=1.0, length=0.42):
    """Hit and HitHead: a blow against the chest and one against the head. The sword stays clear of the body, and he catches himself."""
    from act import change
    from brawls import told
    from fights import nudge, shake

    lx, lz = ready["left_foot"]["at"]
    rx, rz = ready["right_foot"]["at"]
    for name, chest, head in (("Hit", 1.0, 0.45), ("HitHead", 0.45, 1.0)):
        back = nudge(ready, hips=(0.006 * head, -0.020 * force, -0.050 * chest * force), turn=(-8 * head, -7 * chest * force, 0), spine=(-14 * head * force, (20 * chest - 18 * head) * force, -7 * head), look=(-34 * head, 16 * chest - 26 * head, -12 * head), shoulders=(12, 10),
                     shaft=(-0.035, -0.020 + 0.030 * head, -0.020), left=(-0.060 * chest + 0.030 * head, -0.030 * chest + 0.030 * head, 0.030))
        back = change(back, left_foot=dict(pitch=-12 * force, lift=0.006))
        slack = nudge(back, hips=(0, -0.012, -0.010), spine=(0, 5, 0), look=(6 * head, 8, 4 * head))
        f.flail(name, [(0, ready), (0.07, told(f, back), "snap"), (0.15, told(f, slack), "flow"), (0.28, told(f, nudge(ready, hips=(0, -0.018, 0.010), spine=(0, 6, 0), look=(0, 5, 0))), "flow"), (length, ready)], hips=0, spine=0, look=-0.012,
                tune=lambda t, q: nudge(q, spine=(shake(t, 0.07, 2.2 * force), 0, 0)))


def guard(f, pose, length=1.6, hit=0.4, fear=0.0, push=1.0):
    """Block and BlockHit around a pose that holds the sword up."""
    from act import breathe, change
    from fights import nudge, shake, tremble
    from moves import wave

    pose = f.settled(pose)
    f.add("Block", length, pose, tune=lambda t, q: nudge(breathe(q, t, length, 1.5), hips=(0.003 * wave(t, length, 0.2), 0.003 * wave(t, length), 0), shaft=(0.0016 * fear * tremble(t, length, 1, 1), 0.0016 * fear * tremble(t, length, 1, 2), 0)))
    x, y, z = pose["hips"]
    yaw, pitch, roll = pose["spine"]
    back = nudge(pose, hips=(0, -0.030 * push, -0.050 * push), turn=(-4, -9 * push, 0), spine=(-4, -14 * push, 0), look=(0, -8, 0), shaft=(0.012, 0.012, -0.055))
    back = change(back, left_foot=dict(pitch=-14 * push) if pose["left_foot"]["at"][1] > pose["right_foot"]["at"][1] else {}, right_foot=dict(pitch=-14 * push) if pose["left_foot"]["at"][1] <= pose["right_foot"]["at"][1] else {})
    f.blow("BlockHit", [(0, pose), (0.055, back, "snap"), (0.13, nudge(back, hips=(0, -0.006, -0.008))), (0.24, nudge(pose, hips=(0, -0.012, 0.008), spine=(0, 5, 0)), "flow"), (hit, pose)], hips=0, spine=0, look=0,
           tune=lambda t, q: nudge(q, shaft=(0, 0.007 * shake(t, 0.055), 0)))


def seated(f):
    """Sit and SitTalk: on a log by the fire after a long day, leaning on one elbow with the other hand on his knee. He looks up at whoever is there, down at his hand, over at the others, and rubs his neck."""
    from act import breathe, change
    from fights import nudge
    from gestures import bump, hand
    from moves import respace, wave
    from seats import Seat

    seat = Seat(f)
    sit = seat.sat(turn=(-5, 6, 2), spine=(7, 27, 5), look=(0, 3, -3), shoulders=(0, -6), left_foot=seat.foot(0.145, 0.43, 13, knee=0.14), right_foot=seat.foot(-0.125, 0.185, -14, 16, knee=-0.24))
    lean = lambda q, hang=42.0, grip=0.34, curl=10.0: seat.rested(q, "Left", inward=14, droop=3, hang=hang, curl=curl, palm=22, grip=grip)
    sit = lean(sit)
    hip, knee = seat.spot(sit, "RightUpperLeg"), seat.spot(sit, "RightLowerLeg")
    braced = lambda along, fingers: hand("Right", tuple(hip + (knee - hip) * along + (-0.012, 0.075, 0)), fingers, (0.10, -1, 0.05), pole=(-0.90, -0.25, -0.55), grip=0.2, on="world", point=0.0, thumb_grip=1.0)
    sit["right"] = braced(0.66, (0.38, -0.25, 0.88))
    sit = f.touching(sit, "legs", "Right", toward=(0, -1, 0), deep=0.003, grips=(0.05, 0.45))

    # Down at the hand that held a sword all day, with a sigh.
    down = change(sit, spine=(5, 29, 5), look=(9, 30, 1), shoulders=(-3, -8))
    aside = change(sit, spine=(0, 26, 4), look=(-36, 4, -5), shoulders=(0, -4))
    weary = change(sit, spine=(2, 30, 2), turn=(-5, 7, 1), look=(5, 29, 7), shoulders=(0, 5))
    rub = f.touching(change(weary, right=hand("Right", (-0.085, 0.845, -0.040), (0.75, -0.10, -0.55), (0.45, -0.25, 0.85), pole=(-0.75, 0.35, 0.60), grip=0.3, head=1.0)), "head", "Right", deep=0.004, grips=(0.15, 0.55))
    rubbing = {**rub, "right": {**rub["right"], **respace(f.who, rub, "Right", "world")}}
    lifted = change(weary, spine=(4, 29, 4), look=(2, 18, 2), right=hand("Right", tuple(seat.spot(sit, "RightHand") + (-0.050, 0.165, 0.0)), (0.45, 0.75, -0.25), (0.80, -0.35, -0.30), pole=(-0.60, -0.80, 0.05), grip=0.42, on="world"))
    keys = [(0, sit, "flow"), (3.6, sit, "hold"), (4.8, down, "flow"), (7.4, change(down, look=(8, 32, 1)), "hold"), (8.8, sit, "flow"), (9.8, aside, "hold"), (11.3, change(aside, look=(-32, 5, -4)), "hold"),
            (12.8, lifted, "flow"), (13.9, rubbing, "hold"), (16.2, change(rubbing, look=(1, 29, 9)), "hold"), (17.3, lifted, "flow"), (18.8, sit, "hold"), (20, sit, "flow")]

    def easy(t, q):
        q = breathe(q, t, 4.0, 1.5)
        sigh, flex, rubs = bump(t, 4.9, 7.0, 0.4), bump(t, 5.4, 6.1, 0.4) + bump(t, 6.2, 7.0, 0.4), bump(t, 13.8, 16.3, 0.12)
        q = nudge(q, turn=(0, 0, 0.8 * wave(t, 20.0, 0.2, 3)), spine=(1.2 * wave(t, 10.0, 0.3), -2.5 * sigh, 0), look=(3 * wave(t, 10.0, 0.1), 1.6 * wave(t, 6.66667, 0.4), 1.4 * wave(t, 10.0, 0.6)), right=(0.008 * rubs * wave(t, 1.0), 0.010 * rubs * wave(t, 1.0, 0.25), 0))
        return lean(q, 42 - 12 * flex, 0.34 + 0.45 * flex - 0.10 * bump(t, 9.0, 12.0), 10 + 3 * wave(t, 5.0))
    f.add("Sit", 20.0, squad.round_of(keys), tune=easy)

    # Sitting he talks with the hand that has nothing to lean on.
    open_hand = lambda x, y, z, out=-0.20: hand("Right", tuple(seat.spot(sit, "RightHand") + (x, y, z)), (out, 0.25, 0.92), (0.35, 0.92, 0.0), pole=(-0.9, -0.5, -0.3), grip=0.18, on="world", point=0.0, thumb_grip=1.0)
    squad.talking(f, "SitTalk", 4.0, sit, [(0.50, dict(right=open_hand(0.010, 0.075, 0.035), look=(-4, 3, -4), spine=(4, 23, 3)), "flow"), (0.90, dict(right=open_hand(-0.030, 0.085, 0.050, -0.35), look=(-7, 7, -6), spine=(3, 25, 3), shoulders=(1, -1)), "hold"),
                                           (1.50, dict(right=open_hand(0.030, 0.090, 0.045, 0.0), look=(4, 3, 0), spine=(8, 23, 5)), "flow"), (2.00, dict(right=open_hand(0.000, 0.060, 0.045, -0.15), look=(5, 9, 1), spine=(8, 26, 5)), "flow"),
                                           (2.60, dict(right=open_hand(-0.035, 0.080, 0.030, -0.40), look=(-3, 4, -5), spine=(4, 24, 4), shoulders=(2, 0)), "flow"), (3.20, dict(right=open_hand(-0.010, 0.045, 0.010, 0.1), look=(-1, 7, -3)), "flow")],
                  tune=lambda t, q: lean(breathe(q, t, 2.0, 1.3)))


def acts(p, libraries):
    """How he moved before the change: tired, wary, and with a sword he never learned to like."""
    from act import breathe, change
    from fights import Fighter, lifted, nudge, shake, tremble
    from gestures import bump, hand
    from moves import wave

    f = Fighter(p, libraries, 0.775, squad.held_up)
    rest = f.rest
    stand = change(rest, slant=squad.aslant, hips=(-0.014, -0.014, 0.004), turn=(6, 2, 3), spine=(-3, 8, -4), look=(3, 2, 1), shoulders=(-4, -3),
                   left_foot=dict(at=(0.092, 0.040), yaw=22), right_foot=dict(at=(-0.062, -0.018), yaw=-10))
    stand["shaft"] = squad.stood_easy(f, stand, out=8.0)
    stand["left"] = squad.hanging_hand(f, stand)
    stand = f.settled(stand)

    def idle(t, q):
        q = breathe(q, t, 2.5, 1.7)
        left, right = bump(t, 0.7, 2.3, 0.35), bump(t, 2.7, 4.3, 0.35)
        sigh = bump(t, 1.8, 3.2, 0.5)
        return nudge(q, hips=(0.008 * wave(t, 5.0, 0.6), -0.003 * sigh, 0), turn=(2 * wave(t, 5.0, 0.9), 0, 1.2 * wave(t, 5.0, 0.6)), spine=(9 * left - 9 * right, 3 * sigh, 0), look=(34 * left - 30 * right, -4 * left + 3 * right + 3 * sigh, 3 * left - 3 * right), left=(0, 0.004 * wave(t, 5.0, 0.2, 2), 0))
    f.add("Idle", 5.0, stand, tune=idle)
    seated(f)

    # He talks with the empty hand, and never far from himself.
    open_hand = lambda x, y, z=0.190: hand("Left", (x, y, z), (0.30, 0.12, 0.92), (-0.40, 0.90, 0.05), pole=(0.7, -0.8, -0.4), grip=0.14)
    doubtful = hand("Left", (0.110, 0.655, 0.185), (-0.62, 0.35, 0.70), (-0.10, 0.45, -0.88), pole=(0.8, -0.8, 0.0), grip=0.3)
    squad.talking(f, "Talk", 3.6, stand, [(0.42, dict(left=open_hand(0.185, 0.640), look=(5, 2, 4), spine=(2, 10, -4)), "flow"), (0.80, dict(left=open_hand(0.225, 0.615), look=(7, 6, 6), spine=(4, 12, -3), shoulders=(2, 4)), "hold"),
                                          (1.35, dict(left=open_hand(0.180, 0.630), look=(-4, 3, 0), spine=(0, 11, -5)), "flow"), (1.75, dict(left=doubtful, look=(-9, 9, -3), spine=(-6, 13, -5)), "flow"), (2.15, dict(left=doubtful, look=(-6, 4, -2), spine=(-6, 11, -5)), "hold"),
                                          (2.70, dict(left=open_hand(0.200, 0.600, 0.170), look=(4, 8, 5), spine=(1, 13, -4)), "flow")],
                  tune=lambda t, q: nudge(breathe(q, t, 1.8, 1.4), hips=(0.005 * wave(t, 3.6), 0, 0)))

    ready = change(rest, hips=(0.0, -0.055, -0.022), turn=(26, 6, 0), spine=(-10, 12, 0), look=(0, 2, 0), shoulders=(5, 5),
                   shaft=dict(at=(-0.080, 0.655, 0.280), along=(-0.16, 0.38, 0.92), edge=(0, -0.92, 0.38), on="chest", right_pole=(-0.7, -0.9, -0.2)),
                   left=hand("Left", (0.262, 0.665, 0.055), (0.55, 0.30, 0.75), (0.35, -0.75, 0.55), pole=(0.6, -0.8, -0.5), grip=0.22),
                   left_foot=dict(at=(0.085, -0.115), yaw=52), right_foot=dict(at=(-0.060, 0.115), yaw=2))
    ready = f.settled(ready)

    def scared(t, q):
        q = breathe(q, t, 1.2, 1.5)
        s = [tremble(t, 2.4, 1.0, k) for k in range(4)]
        return nudge(q, hips=(0.006 * wave(t, 2.4), 0.004 * wave(t, 2.4, 0.1, 2), 0.005 * wave(t, 2.4, 0.3)), shaft=(0.0020 * s[0], 0.0025 * s[1] + 0.006 * wave(t, 2.4, 0.2), 0), left=(0.002 * s[2], 0.010 * wave(t, 2.4, 0.55) + 0.002 * s[3], 0), look=(6 * wave(t, 2.4, 0.2), 0, 0))
    f.add("Ready", 2.4, ready, tune=scared)
    gaits(f, walk=1.2, run=0.73333, stoop=7, sway=4, twist=8)
    swing(f, ready)
    struck(f, ready, 1.15)
    guard(f, change(ready, clasp=1.0, hips=(0.0, -0.075, -0.025), turn=(16, 5, 0), spine=(-6, 14, 0), look=(4, 10, 6), shoulders=(8, 8),
                    shaft=dict(at=(-0.090, 0.700, 0.245), along=(0.58, 0.80, 0.06), edge=(-0.05, 0.0, 1), left=-0.072, right_pole=(-0.9, -0.7, 0.0), left_pole=(0.7, -0.9, -0.2))), fear=1.0)

    # Wounded: the left hand on his side, the sword too heavy to lift.
    held = dict(at=(0.140, 0.560, 0.070), pole=(0.9, 0.0, -0.8), fingers=(-0.80, -0.22, 0.55), thumb=(0.05, 0.95, 0.35), grip=0.32, on="chest")
    hurt = change(rest, slant=squad.aslant, hips=(-0.026, -0.052, -0.018), turn=(10, 17, 7), spine=(4, 26, 12), look=(4, 22, 6), shoulders=(2, -8),
                  shaft=dict(at=(-0.215, 0.383, 0.045), along=(-0.12, -0.90, 0.42), edge=(0, -0.42, -0.9), on="world", right_pole=(-0.8, 0.2, -0.7)), left=held,
                  left_foot=dict(at=(0.080, 0.055), yaw=16, pole=(0.2, 0, 1)), right_foot=dict(at=(-0.085, -0.030), yaw=-20))
    hurt = f.touching(f.settled(hurt), "trunk")
    held = hurt["left"]

    def panting(t, q):
        a = wave(t, 1.5)
        q = nudge(q, hips=(0.004 * wave(t, 3.0), 0.007 * a, 0), spine=(0, -3.6 * a, 0), look=(4 * wave(t, 3.0, 0.2), -3.0 * wave(t, 1.5, -0.12), 2 * wave(t, 3.0)), left=(0, 0.004 * a, 0.004 * a))
        l, r = q["shoulders"]
        return change(q, shoulders=(l + 3.5 * a, r + 3.0 * a))
    f.add("Hurt", 3.0, hurt, tune=panting)

    def limping(t, q):
        # He falls onto the good leg and hurries off the other one.
        a, b = wave(t, 1.4, 0.24), wave(t, 1.4, 0.0)
        q = nudge(q, hips=(-0.010 - 0.012 * b, -0.030 - 0.022 * max(b, 0) + 0.004 * a, 0), turn=(-3 * a, 3 * max(b, 0), 3 * b), spine=(6 * a, 7 * max(b, 0), 4 * max(b, 0)), look=(0, 4 * b, -2 * b))
        return nudge(q, shaft=(0, 0.008 * wave(t, 1.4, 0.1, 2), 0.014 * a))
    limp = dict(slant=squad.aslant, hips=(0, 0, 0), turn=(4, 9, 4), spine=(0, 10, 10), look=(2, 14, 5), shoulders=(2, -8), left=held,
                shaft=dict(at=(-0.215, 0.375, 0.030), along=(-0.16, -0.87, 0.30), edge=(0, -0.3, -0.9), on="world", right_pole=(-0.8, 0.2, -0.7)))
    f.loop("Limp", 1.4, limp, base="Walk_Loop", base_time=lambda t: (t + 0.055 * math.sin(2 * math.pi * t / 1.4 + 0.9) - 0.055 * math.sin(0.9)) % 1.4 * 1.33333 / 1.4, tune=limping)

    # On his knees around the stone.
    kneel = dict(left_foot=dict(at=(0.085, -0.245), lift=0.0, yaw=-10, pitch=78, pole=(0.35, -0.6, 1)), right_foot=dict(at=(-0.085, -0.255), lift=0.0, yaw=12, pitch=80, pole=(-0.35, -0.6, 1)))
    dying = change(rest, slant=squad.aslant, hips=(0.004, -0.352, -0.115), turn=(4, 26, 3), spine=(3, 40, 6), look=(8, 60, 8), shoulders=(8, 8),
                   shaft=dict(at=(-0.018, 0.650, 0.158), along=(-0.55, -0.62, 0.42), edge=(-0.2, -0.5, -0.8), on="chest", right_pole=(-0.8, -0.8, 0.1)),
                   left=hand("Left", (0.062, 0.655, 0.150), (-0.90, -0.10, 0.25), (-0.25, 0.10, -1), pole=(0.8, -0.8, 0.1), grip=0.55), **kneel)
    # The blade has sunk to the floor beside him.
    dying = f.over(dying, "world")
    dying = f.settled(change(dying, left=f.over(dying, "chest")["left"], shaft=dict(along=(0.12, -0.27, 0.95), edge=(-0.95, 0.0, 0.12), right_roll=None)))

    def fading(t, q):
        a = wave(t, 2.0)
        return nudge(q, hips=(0.002 * wave(t, 4.0), 0.002 * a, 0), spine=(0.8 * wave(t, 4.0), -2.4 * a, 1.0 * wave(t, 4.0, 0.3)), look=(2 * wave(t, 4.0, 0.2), -1.5 * wave(t, 2.0, -0.1), 2 * wave(t, 4.0, 0.4)))
    f.add("Dying", 4.0, dying, tune=fading)
    dying = f.settled(change(f.over(dying, "chest"), shaft=dict(right_roll=None)))
    jolted = change(dying, hips=(0.004, -0.318, -0.075), turn=(4, 6, 2), spine=(3, -18, 4), look=(6, -26, 6), shoulders=(12, 12))
    f.blow("Struck", [(0, change(dying, hips=(0.004, -0.340, -0.105), turn=(4, 18, 3), spine=(3, 26, 5), look=(8, 38, 6))), (0.07, jolted, "snap"), (0.16, change(jolted, hips=(0.004, -0.314, -0.066), spine=(3, -22, 4), look=(4, -34, 4))), (0.46, change(dying, spine=(3, 47, 7), look=(8, 68, 8), hips=(0.004, -0.358, -0.115)), "flow"), (0.9, dying)], hips=0, spine=0, look=-0.03,
           tune=lambda t, q: nudge(q, spine=(shake(t, 0.07, 3), 0, 0)))

    # Against the altar, the arm out for the stone, and the stone to the chest.
    altar, near = 0.96 / f.tall, 0.34 / f.tall
    hurt_chest = change(f.over(hurt, "world"), left=hurt["left"])
    spilled = change(hurt_chest, hips=(-0.010, -0.100, 0.050), turn=(6, 26, 2), spine=(-2, 26, 2), look=(0, 14, 0), shoulders=(4, 14), shaft=dict(at=(-0.175, altar + 0.030, near + 0.100), along=(0.75, 0.10, 0.65), edge=(0.65, 0, -0.75), right_pole=(-0.8, -0.7, -0.5)),
                     left_foot=dict(at=(0.080, 0.075), yaw=14, pitch=16), right_foot=dict(at=(-0.080, -0.050), yaw=-14, pitch=30))
    hold_on = change(spilled, hips=(-0.010, -0.085, 0.052), spine=(0, 22, 2), look=(0, 2, 0))
    # The free hand is told in the world from here on.
    side_world = f.over(hold_on, "world")["left"]
    far = hand("Left", (0.030, altar + 0.115, near + 0.260), (-0.10, 0.05, 1), (-0.35, -0.90, 0.1), pole=(0.8, -0.7, 0), grip=0.10, on="world")
    reach = change(hold_on, hips=(0.0, -0.058, 0.088), turn=(-16, 32, 0), spine=(-24, 28, -4), look=(-2, 8, 0), shoulders=(16, 8), left=far, left_foot=dict(pitch=30))
    grab = change(reach, left=dict(at=(0.026, altar + 0.100, near + 0.240), grip=0.55))
    drawn = change(hold_on, hips=(-0.004, -0.098, 0.040), turn=(4, 25, 2), spine=(4, 26, 4), look=(6, 36, 4))
    at_chest = f.over(change(drawn, left=hand("Left", (0.075, 0.665, 0.148), (-0.92, 0.05, 0.22), (-0.22, 0.05, -1), pole=(0.9, -0.7, 0), grip=0.55)), "world")["left"]
    drawn = change(drawn, left=at_chest)
    seize_keys = [(0, change(hurt_chest, left=f.over(hurt, "world")["left"])), (0.42, change(spilled, left=f.over(spilled, "world")["left"]), "snap"), (0.62, change(hold_on, left=side_world)), (0.95, change(reach, left=dict(at=(0.045, altar + 0.13, near + 0.13), grip=0.08)), "flow"), (1.16, reach), (1.26, grab), (1.62, drawn, "flow"), (2.0, change(drawn, hips=(-0.004, -0.104, 0.038), look=(6, 40, 5)))]
    f.blow("Seize", seize_keys, hips=0.0, spine=0.0, look=0.05, tune=lambda t, q: nudge(q, spine=(0, shake(t, 0.42, 3.0), 0)))
    lifted(f)

    # He has heard something behind him.
    alert = change(stand, hips=(-0.010, -0.020, 0.0), turn=(8, 3, 2), spine=(4, 9, -2), look=(8, 2, 12), shoulders=(2, 2), shaft=dict(at=(-0.175, 0.475, 0.075), along=(-0.05, -0.45, 0.89)), left=dict(at=(0.185, 0.530, 0.070), grip=0.25))
    behind = change(alert, hips=(-0.004, -0.026, -0.004), turn=(22, 3, 2), spine=(34, 9, -4), look=(112, 2, 4), shaft=dict(at=(-0.165, 0.510, 0.125), along=(0.0, -0.15, 0.98)), left=dict(at=(0.215, 0.545, 0.02), fingers=(0.25, -0.85, 0.35)), right_foot=dict(pitch=10))
    f.blow("Listen", [(0, stand), (0.32, alert), (0.75, change(alert, look=(13, 3, 15))), (1.2, behind, "flow"), (1.75, change(behind, look=(120, 4, 2), spine=(36, 9, -4))), (2.5, stand)], hips=0.0, spine=0.03, look=0.09)
    shy = change(stand, spine=(-3, 11, -4), look=(3, 11, 0), shaft=dict(at=(-0.172, 0.456, 0.055)), left=dict(at=(0.195, 0.535, 0.085), fingers=(0.25, -0.55, 0.8), thumb=(0.3, 0.8, 0.45), grip=0.2))
    f.blow("Refuse", [(0, stand), (0.28, change(shy, look=(25, 10, 2)), "flow"), (0.56, change(shy, look=(-20, 11, -2)), "flow"), (0.82, change(shy, look=(22, 13, 2)), "flow"), (1.06, change(shy, look=(-10, 13, -1)), "flow"), (1.5, stand)], hips=0.0, spine=0.0, look=0.0, tune=lambda t, q: nudge(q, spine=(0.18 * (q["look"][0] - 3), 0, 0)))
    p.clips = f.clips
