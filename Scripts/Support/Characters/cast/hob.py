"""Hob: tall and lanky, all ears and nose and worried eyebrows, in a shirt that was cut for somebody shorter and a green scarf that was knitted for him."""
import numpy as np

import garments as g
import squad
from cast import soldier
from fitting import thinned

green, straw = "#4a6f36", "#6e5534"


def make(source, aim):
    p = soldier.body(source, aim, "hob",
                     dict(muscle=0.34, weight=0.24, height=0.78, proportions=0.45, age=0.12, details={
                         "torso/torso-vshape": -0.4, "torso/torso-scale-horiz": -0.55, "torso/torso-scale-depth": -0.3, "torso/measure-shoulder-dist": -0.35, "arms/measure-upperarm-length": 0.5, "arms/measure-lowerarm-length": 0.7, "legs/measure-upperleg-height": 0.4, "legs/measure-lowerleg-height": 0.5,
                         "neck/measure-neck-circ": -0.6, "neck/neck-scale-vert": 0.9, "head/head-rectangular": 0.5, "head/head-oval": 0.4, "head/head-scale-horiz": -0.25, "chin/chin-width": -0.6, "chin/chin-prominent": -0.7, "chin/chin-height": 0.1, "chin/chin-jaw-drop": -0.2, "cheek/cheek-volume": -0.6, "cheek/cheek-bones": 0.2,
                         "nose/nose-scale-vert": 0.8, "nose/nose-scale-depth": 0.95, "nose/nose-scale-horiz": 0.3, "nose/nose-hump": 0.7, "nose/nose-point": -0.4, "nose/nose-volume": 0.5, "nose/nose-point-width": 0.4, "ears/ear-scale": 1.2, "ears/ear-wing": 1.5, "ears/ear-lobe": 0.6,
                         "eyes/eye-scale": 0.75, "eyes/eye-height2": 0.4, "eyebrows/eyebrows-angle": 0.9, "eyebrows/eyebrows-trans": 0.5, "mouth/mouth-scale-horiz": 0.3, "mouth/mouth-upperlip-height": -0.3}),
                     dict(skin="#dba47f", stubble=0.12, stubble_color="#8a6a48", blush=0.45, nose=0.75, lips="#c07a68", freckles=0.15, brow=dict(color="#543a1e", width=0.15, line=[(-0.70, 1.16), (-0.25, 1.10), (0.35, 0.94), (0.95, 0.58)]), layers=[squad.wrinkled(0.0, 0.35)]),
                     eyes="#6f8a5a", head=1.08, hands=1.18, feet=1.18, tall=1.95, seed=5, sole=0.018)
    p.eye_bones()
    p.weapon_bones(squad.aslant)
    legs = soldier.trousers(p, "#6b5a3e", bag=0.020, end=0.50, wrinkle=0.014)
    worn = soldier.shirt(p, "#c3b593", bag=0.020, sleeve=0.42, tuck="hip+0.142", wrinkle=0.012, hanging=True)
    squad.neckline(p, worn, "#a89873")
    squad.laces(p, tails=0.05)
    for side, _ in g.sides:
        g.cuff_ring(p, side, "LowerArm", 0.42, width=0.022, thick=0.006, lift=0.012, material="linen", color="#a89873")
    squad.patch(p, worn, (0.075, p.y("hip+0.235"), 0.2), (0.062, 0.055), "#7d8a5c", toward=(0.3, 0, 1), seed=2)
    squad.patch(p, legs, (-0.10, p.joint["RightLowerLeg"][1] + 0.05, 0.2), (0.075, 0.085), "#8a744e", seed=3)
    thinned(p, legs, 0.4)
    thinned(p, worn, 0.4)
    # He has had to make another hole in the belt, and the end hangs down.
    b = squad.girdle(p, "hip+0.080", width=0.036, thick=0.007, lift=0.010, color="#5c351d")
    k = int(np.argmax(b.path[:, 2]))
    from_here = b.path[k] + (0.034, -0.002, 0.004)
    g.flap(p, [from_here, from_here + (0.030, -0.012, 0.010), from_here + (0.046, -0.080, 0.012), from_here + (0.050, -0.19, 0.008)], 0.030, bone="Hips", name="Belt", chain_joints=3, columns=3, folds=0.0, tail=0.8, material="leather", color="#5c351d", up=(0, 0, 1))
    squad.boots(p, "#6d4a2c", top=0.58, wrinkle=0.013, bulk=0.005)
    muffler(p)
    soldier.short_hair(p, straw, length=0.085, count=210, volume=0.010, messy=0.85, seed=12, tip="#94784c", root="#453219", fringe=0.03, back=0.85, temples=0.38, width=0.020, segments=5, sides=5)
    g.hold(p, g.sword())
    return p


def muffler(p):
    """The scarf goes round his long neck twice, and one end always comes loose."""
    low = squad.neck_ring(p, -0.052, 0.034, (0.108, 0.098, 0.082), side=0.014, lift=0.022, count=44)
    squad.scarf(p, green, low, thick=0.021, wide=1.35, turns=3, deep=1.8, tilt=-14, seed=2, color2="#3c5f2c")
    high = squad.neck_ring(p, 0.004, 0.066, (0.098, 0.088, 0.074), side=0.052, lift=0.018, count=44)
    squad.scarf(p, "#587f42", high, thick=0.018, wide=1.35, turns=3, deep=1.8, tilt=6, seed=7, color2="#456a33")
    path, out = low
    k = 3
    knot = path[k] + out[k] * 0.024
    squad.end_of(p, "Scarf", knot + (0.0, 0.006, 0.004), (0.045, -0.36, 0.0), 0.085, joints=4, seed=3, color=green, tail=1.1)
    squad.end_of(p, "Loose", path[-4] + out[-4] * 0.020, (-0.030, -0.20, 0.0), 0.075, joints=3, seed=5, color="#47702f", tail=1.1)


beats = {"Swing": 0.41, "BlockHit": 0.05, "Fall": (0.09, 0.42, 1.8), "Hooked": (0.29, 1.92)}


def seated(f):
    """Sit and SitTalk: bent over his own hands, which he cannot leave alone, with his knees together and a heel that will not stay down."""
    from act import breathe, change
    from fights import nudge, tremble
    from gestures import bump, hand
    from moves import wave
    from seats import Seat

    seat = Seat(f)
    sit = seat.sat(turn=(3, 4, 0), spine=(-3, 26, 0), look=(-2, 5, 4), shoulders=(12, 11), left_foot=seat.foot(0.110, 0.33, -10, knee=0.02), right_foot=seat.foot(-0.105, 0.27, 6, 20, knee=-0.03))

    def lean(q, rub=0.0, both=True):
        # The right hand lies over the left and rubs along it.
        left = q["left"]
        q = seat.rested(q, "Left", inward=(0.055,), droop=2, hang=14, curl=50, palm=12, grip=0.45 + 0.10 * rub)
        x, y, z = q["left"]["at"]
        q["right"] = hand("Right", (x - seat.share(0.118 - 0.008 * rub), y + seat.share(0.034), z + seat.share(0.012 + 0.010 * rub)), (0.72, -0.24, 0.62), (0.05, -0.95, -0.25), pole=(-0.8, -0.55, -0.35), grip=0.42, on="world", point=0.0, thumb_grip=1.0)
        return q if both else change(q, left=left)
    sit = lean(sit)

    def jitters(t, q):
        q = breathe(q, t, 2.0, 1.5)
        # The heel stops when he looks up, and begins again.
        quiet = bump(t, 3.9, 5.5, 0.15)
        heel = (1 - quiet) * max(wave(t, 12.0, 0.0, 42), -0.6)
        quick = [bump(t, *at, 0.16) for at in ((1.2, 2.3), (4.0, 5.4), (7.2, 8.0), (9.3, 10.6))]
        q = nudge(q, spine=(3 * quick[0] - 4 * quick[1], 2.5 * quick[3], 0), turn=(0, 0, 0.8 * wave(t, 6.0)), look=(30 * quick[0] - 34 * quick[1] + 12 * quick[2], -3 * quick[0] - 7 * quick[1] + 24 * quick[3] + 1.2 * tremble(t, 12.0, 1.0, 2), 4 * quick[0] - 5 * quick[1]))
        l, r = q["shoulders"]
        q = change(q, shoulders=(l + 5 * quick[1], r + 5 * quick[1]), right_foot=dict(pitch=q["right_foot"]["pitch"] + 4.5 * heel))
        rub = wave(t, 1.5) * (1 - quiet)
        return lean(q, rub)
    f.add("Sit", 12.0, sit, tune=jitters)

    flat = lambda x, y, z, out=0.1: hand("Left", tuple(seat.spot(sit, "LeftHand") + (x, y, z)), (out, 0.35, 0.92), (-0.30, 0.92, -0.2), pole=(0.9, -0.5, -0.3), grip=0.05, on="world", point=0.0, thumb_grip=1.0)
    squad.talking(f, "SitTalk", 3.0, sit, [(0.35, dict(left=flat(0.050, 0.085, 0.030), look=(6, -2, 6), spine=(0, 23, 2), shoulders=(18, 16)), "flow"), (0.65, dict(left=flat(0.095, 0.095, 0.025, 0.35), look=(9, 2, 9), spine=(2, 24, 3), shoulders=(22, 20)), "flow"), (1.00, dict(left=flat(0.040, 0.070, 0.040, -0.2), look=(-8, 3, -3), spine=(-4, 26, 0)), "flow"),
                                           (1.40, dict(left=flat(0.070, 0.110, 0.030), look=(-6, -3, -4), spine=(-4, 23, -1), shoulders=(20, 18)), "flow"), (1.75, dict(left=flat(0.050, 0.070, 0.040), look=(3, 7, 2)), "flow"), (2.15, dict(left=flat(0.100, 0.085, 0.020, 0.4), look=(8, -2, 8), spine=(2, 23, 3), shoulders=(22, 20)), "flow"), (2.55, dict(left=flat(0.030, 0.045, 0.015, -0.4), look=(0, 7, 4)), "flow")],
                  tune=lambda t, q: lean(nudge(breathe(q, t, 1.0, 1.1), turn=(0, 0, 0.8 * wave(t, 1.5))), both=False))


def acts(p, libraries):
    """Never still: shoulders at his ears, a hand on the scarf or at the shirt that will not reach his belt, and a sword he holds as if it belonged to somebody else."""
    import brawls
    import stands
    from act import breathe, change
    from brawls import weapon
    from fights import Fighter, nudge, tremble
    from gestures import bump
    from limbs import Limbs
    from moves import wave
    from squad import free, stood_easy

    f = Fighter(p, libraries, 0.775, squad.held_up)
    at_scarf = free((0.066, 0.690, 0.150), (-0.62, 0.62, 0.10), (-0.25, -0.1, -0.95), (0.7, -0.9, 0.0), 0.7)
    stand = change(f.rest, slant=squad.aslant, hips=(0.012, -0.014, 0.004), turn=(-6, 1, -3), spine=(4, 13, 4), look=(-2, 1, 4), shoulders=(11, 10), left=at_scarf,
                   left_foot=dict(at=(0.050, 0.030), yaw=2, pole=(-0.05, 0, 1)), right_foot=dict(at=(-0.058, -0.012), yaw=4, pole=(0.05, 0, 1)))
    stand["shaft"] = stood_easy(f, stand, out=6.0, bend=12.0)
    stand = f.touching(f.settled(stand), "trunk", deep=0.006, grips=(0.3, 0.9))
    at_hem = f.touching(change(stand, left=free((0.088, 0.600, 0.120), (-0.45, -0.80, 0.25), (-0.5, 0.1, -0.85), (0.9, -0.3, -0.4), 0.75, hips=1.0), look=(2, 24, 2), spine=(4, 17, 3)), "trunk", grips=(0.3, 0.9))["left"]

    def fidgets(t, q):
        q = breathe(q, t, 1.66667, 1.6)
        left, right, back = bump(t, 0.35, 1.0, 0.18), bump(t, 1.15, 1.85, 0.16), bump(t, 4.1, 4.75, 0.2)
        tug = bump(t, 2.55, 2.85, 0.4) + bump(t, 2.95, 3.35, 0.35)
        return nudge(q, hips=(-0.012 * bump(t, 1.9, 4.6, 0.12), -0.004 * tug, 0), turn=(0, 0, 2 * bump(t, 1.9, 4.6, 0.12)), spine=(5 * left - 6 * right, 4 * tug, -3 * bump(t, 1.9, 4.6, 0.12)), look=(38 * left - 36 * right + 24 * back, -4 * left - 4 * right + 16 * tug, 4 * left - 4 * right),
                     left=(0, -0.022 * tug, 0.004 * tug), shaft=(0.0012 * tremble(t, 5.0, 1, 1), 0.0012 * tremble(t, 5.0, 1, 2), 0))
    keys = [(0, stand, "flow"), (2.05, stand, "hold"), (2.50, change(stand, left=at_hem, look=(2, 24, 2), spine=(4, 17, 3)), "hold"), (3.45, change(stand, left=at_hem, look=(0, 20, 2), spine=(4, 16, 3)), "hold"), (3.95, stand, "hold"), (5.0, stand, "flow")]
    f.add("Idle", 5.0, squad.round_of(keys), tune=fidgets)
    seated(f)

    ready = change(f.rest, hips=(0.0, -0.062, -0.048), turn=(24, -7, 0), spine=(-6, 5, -3), look=(-2, 6, -8), shoulders=(18, 14), shaft=dict(at=(-0.070, 0.650, 0.290), along=(-0.02, 0.42, 0.90), edge=(0, -0.90, 0.42), on="chest", right_pole=(-0.6, -0.9, -0.2)),
                   left=free((0.135, 0.845, 0.185), (-0.10, 0.90, 0.35), (-0.1, -0.35, 0.95), (0.8, -0.7, 0.0), 0.05), left_foot=dict(at=(0.075, -0.100), yaw=34, pole=(-0.1, 0, 1)), right_foot=dict(at=(-0.050, 0.110), yaw=10, pole=(0.12, 0, 1)))
    ready = f.settled(ready)

    def shaking(t, q):
        q = breathe(q, t, 0.8, 1.6)
        s = [tremble(t, 2.4, 1.0, k) for k in range(4)]
        duck = bump(t, 1.3, 1.9, 0.25)
        return nudge(q, hips=(0.004 * wave(t, 2.4), -0.018 * duck + 0.002 * wave(t, 0.3), -0.008 * duck), look=(8 * wave(t, 2.4, 0.2), 6 * duck, -4 * duck), shaft=(0.0035 * s[0], 0.0045 * s[1] + 0.012 * duck, 0), left=(0.003 * s[2], 0.003 * s[3] - 0.012 * duck, 0))
    f.add("Ready", 2.4, ready, tune=shaking)

    # Everything he says needs both the hand and the eyebrows.
    flat = lambda x, y, z=0.215: free((x, y, z), (-0.10, 0.30, 0.95), (-0.35, 0.90, -0.3), (0.8, -0.8, -0.2), 0.05)
    points = lambda y: free((0.075, y, 0.235), (-0.35, 0.50, 0.80), (-0.85, 0.1, -0.35), (0.8, -0.8, 0.0), 0.0, )
    squad.talking(f, "Talk", 3.0, stand, [(0.30, dict(left=flat(0.165, 0.690), look=(8, -2, 7), spine=(7, 8, 3), shoulders=(16, 14)), "flow"), (0.55, dict(left=flat(0.205, 0.670), look=(10, 2, 9), spine=(8, 9, 3), shoulders=(20, 18)), "flow"), (0.85, dict(left=flat(0.150, 0.705), look=(-10, 0, -4), shoulders=(12, 10)), "flow"),
                                          (1.15, dict(left=points(0.735), look=(-14, 6, -4), spine=(0, 14, 0)), "flow"), (1.35, dict(left=points(0.700), look=(-14, 13, -4), spine=(0, 16, 0)), "flow"), (1.55, dict(left=points(0.735), look=(-8, 5, -2), spine=(0, 14, 0)), "flow"), (1.75, dict(left=points(0.700), look=(-6, 12, 0), spine=(1, 16, 0)), "flow"),
                                          (2.10, dict(left=flat(0.190, 0.655), look=(12, -4, 10), spine=(8, 6, 5), shoulders=(22, 20)), "flow"), (2.45, dict(left=flat(0.120, 0.690, 0.185), look=(4, 4, 6)), "flow")],
                  tune=lambda t, q: nudge(breathe(q, t, 1.0, 1.2), hips=(0.006 * wave(t, 1.5), 0.002 * wave(t, 0.75), 0), turn=(0, 0, 1.2 * wave(t, 1.5))))
    soldier.gaits(f, walk=1.13333, run=0.7, stoop=12, sway=5, twist=11, along=(-0.10, -0.62, 0.78), carried=(-0.30, 0.55, 0.78), chest=-3, bounce=0.006, line=0.75,
                  more=lambda t, q: nudge(q, look=(0, 0, 0)))
    soldier.swing(f, ready, wide=1.25, stumble=1.6)
    soldier.struck(f, ready, 1.4)
    soldier.guard(f, change(ready, clasp=1.0, hips=(0.0, -0.090, -0.050), turn=(16, -2, 0), spine=(-6, 16, 0), look=(4, 16, 10), shoulders=(20, 20), shaft=dict(at=(-0.092, 0.765, 0.215), along=(0.66, 0.74, 0.12), edge=(-0.05, 0.0, 1), left=-0.072, right_pole=(-0.9, -0.7, 0.0), left_pole=(0.7, -0.9, -0.2))),
                  length=1.2, fear=2.0, push=1.4)

    # Struck in the middle of a sentence, and very surprised.
    limp = lambda side, y, z: weapon((-0.150, y, z), (0.05, -0.35, 0.94), (0, -0.94, -0.35), pole=(-0.6, 0.1, -0.8))
    brawls.kneel_down(f, change(stand, left=flat(0.165, 0.690)), name="Fall", length=2.4, side=1, look=(-58, 82, 0),
                      flung=dict(turn=(2, 10, 0), spine=(2, -30, 0), look=(0, -34, 0), shoulders=(20, 20), hips=(0.0, -0.030, 0.045), shaft=weapon((-0.265, 0.640, 0.020), (-0.25, 0.10, 0.95), (0, -0.95, 0.1), pole=(-0.7, -0.5, -0.6)), left=dict(free((0.270, 0.690, 0.060), (0.35, 0.70, 0.60), (0.3, -0.3, 0.9), (0.7, -0.6, -0.5), 0.0, on="world"))),
                      slack=dict(shaft=weapon((-0.190, 0.225, 0.050), (0.10, 0.05, 1.0), (0, -1, 0.05), pole=(-0.6, 0.1, -0.8)), left=free((0.060, 0.400, 0.150), (-0.75, 0.35, 0.2), (-0.2, 0.0, -1), (0.8, -0.8, 0.0), 0.4, on="world"), look=(0, 44, 0)),
                      swaying=dict(shaft=weapon((-0.195, 0.235, 0.010), (0.12, 0.05, 1.0), (0, -1, 0.05), pole=(-0.6, 0.1, -0.8)), left=free((0.150, 0.330, 0.150), (-0.30, -0.4, 0.85), (-0.3, 0.8, 0.2), (0.8, -0.6, -0.3), 0.2, on="world"), look=(4, -14, 12)),
                      lying=dict(shaft=weapon((-0.270, 0.020, 0.270), (0.45, 0.02, 0.90), (0.9, 0, -0.45), pole=(-0.9, 0.3, 0.3)), left=dict(at=(0.215, 0.026, 0.590), fingers=(-0.2, -0.02, 0.98), thumb=(-0.98, 0, -0.2), pole=(0.9, 0.3, -0.3), grip=0.3, on="world")))
    stands.hooked(f, Limbs(f), stand)
    p.clips = f.clips
