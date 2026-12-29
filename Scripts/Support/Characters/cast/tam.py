"""Tam, the younger twin: the same face as Jory below a cropped head, a red neckerchief, and a shirt without sleeves because none ever fitted his arms."""
import numpy as np

import garments as g
import groom
import squad
from cast import soldier
from cast.jory import twin
from fitting import fringe, thinned
from surface import lerp, smoothstep

red = "#a32a1e"


def make(source, aim):
    p = twin(source, aim, "tam")
    p.eye_bones()
    p.weapon_bones(squad.aslant)
    legs = soldier.trousers(p, "#59493a", bag=0.024, wrinkle=0.015)
    worn = vest(p)
    thinned(p, legs, 0.4)
    squad.girdle(p, color="#54301a")
    for side, _ in g.sides:
        g.bracer(p, side, 0.52, 0.92, offset=0.006, flare=0.003, material="leather", color="#5f381e", wear=0.8)
        for t in (0.60, 0.84):
            g.cuff_ring(p, side, "LowerArm", t, width=0.012, thick=0.005, lift=0.009, material="leather", color="#3a2212")
    squad.boots(p, "#5f3c22")
    kerchief(p)
    cropped(p)
    g.hold(p, g.sword())
    return p


def vest(p):
    """The same linen shirt with the sleeves torn off."""
    v = p.v
    noise = p.noise
    arm = np.minimum(p.limb("LeftUpperArm", -0.7, 0.12, 0.05), p.limb("RightUpperArm", -0.7, 0.12, 0.05)) + noise(v * 26) * 0.010
    worn = soldier.shirt(p, "#a3977b", bag=0.022, chest=0.6, sleeve=0.02, wrinkle=0.012, hem=lambda q: np.where((q.torso_share < 0.5) & (q.v[:, 1] < q.y("neck-0.012")), arm, -1.0))
    squad.neckline(p, worn, "#8b7f62")
    for loop in worn.loops:
        if np.abs(loop["p"][:, 0]).mean() > 0.13:
            fringe(p, loop, length=0.026, every=0.008, material="linen", color="#998d70", seed=int(loop["p"][0, 0] > 0))
    squad.laces(p)
    thinned(p, worn, 0.45)
    return worn


def kerchief(p):
    """A red cloth knotted around the neck, with the point on the chest."""
    path, out = squad.neck_ring(p, -0.060, 0.026, (0.118, 0.108, 0.088), side=0.006, lift=0.016, count=44)
    squad.scarf(p, red, (path, out), thick=0.013, wide=1.9, turns=3, deep=2.0, tilt=-22, seed=6, around=16)
    knot = path[0] + out[0] * 0.016
    import surface
    p.place(surface.ball(0.017, 7, 10, material="linen", color="#8f2318").moved(scale=(1.15, 0.95, 0.9)), knot + (0, -0.004, 0.004), out=(0, 0, 1), snap=False, w=p.body.nearest(knot[None])[2][0])
    for k, (sign, long) in enumerate(((1, 0.125), (-1, 0.105))):
        squad.end_of(p, f"Knot{k}", knot + (0.006 * sign, -0.008, 0.008), (0.055 * sign, -long, 0.0), 0.050, joints=2, seed=k + 4, color=red, tail=0.35, bow=0.008)


def cropped(p):
    """Hair as short as a brush."""
    line = ((0, 2.35), (12, 2.48), (22, 2.40), (30, 1.95), (37, 1.35), (42, 0.95), (46, 0.35), (49, -0.35), (56, -0.40), (59, 0.35), (68, 0.85), (86, 0.85), (97, 0.05), (106, -1.2), (119, -2.4), (150, -2.8), (180, -2.9))
    comb = lambda q: np.stack([0.1 + 0 * q.x, lerp(-0.6 + 0.4 * smoothstep(1.2, 2.8, q.high), 1.0, smoothstep(105, 150, q.angle)), 1.0 + 0 * q.x], 1)
    groom.crop(p, ("#4a210e", "#7e3f1c", "#a3622f"), line, comb, lambda q: 0.0042 + 0.0035 * smoothstep(1.0, 3.0, q.high), lock=0.0052, depth=0.0016, reach=0.017, ragged=0.0035, seed=11)


beats = {"Swing": 0.41, "BlockHit": 0.05, "Fall": 0.62, "HeaveBreak": 0.42}


def acts(p, libraries):
    """The quiet one: square on both feet, few movements and all of them strong, and an eye on his brother."""
    import brawls
    import stands
    from act import breathe, change
    from brawls import weapon
    from fights import Fighter, nudge
    from gestures import bump
    from moves import wave
    from squad import carried_low, free

    f = Fighter(p, libraries, 0.775, squad.held_up)
    hanging = free((0.205, 0.498, 0.030), (-0.02, -0.97, 0.22), (-0.95, 0.0, 0.1), (0.7, 0.1, -0.9), 0.75)
    stand = change(f.rest, slant=squad.aslant, hips=(0.0, -0.012, 0.004), turn=(8, 2, 0), spine=(-2, 5, 0), look=(4, 8, 0), shoulders=(-4, -4), shaft=carried_low(f, (-0.04, -0.76, 0.65), out=0.18), left=hanging,
                   left_foot=dict(at=(0.092, 0.012), yaw=20, pole=(0.2, 0, 1)), right_foot=dict(at=(-0.092, 0.0), yaw=-20, pole=(-0.2, 0, 1)))
    stand = f.settled(stand)
    at_neck = free((0.105, 0.830, -0.030), (-0.75, 0.25, -0.60), (-0.45, 0.0, 0.9), (0.95, 0.30, 0.20), 0.25)
    at_neck = f.touching(change(stand, left=at_neck, look=(14, 16, -7), spine=(-4, 8, 0)), "head", deep=0.004)["left"]

    def quiet(t, q):
        q = breathe(q, t, 2.5, 1.5)
        to_him, crack = bump(t, 0.5, 2.0, 0.3), bump(t, 2.5, 3.9, 0.25)
        return nudge(q, hips=(0.004 * wave(t, 5.0), 0, 0), spine=(7 * to_him, 0, 2 * crack), look=(36 * to_him - 6 * crack, -3 * to_him + 3 * crack, -16 * crack * wave(t, 1.4, 0.2)), shoulders=(3 * crack, 3 * crack))
    f.add("Idle", 5.0, stand, tune=quiet)

    ready = change(f.rest, hips=(0.0, -0.070, 0.004), turn=(22, 8, 0), spine=(-8, 12, 0), look=(0, 6, 0), shoulders=(8, 8), shaft=dict(at=(-0.105, 0.625, 0.255), along=(0.06, 0.50, 0.86), edge=(0, -0.86, 0.50), on="chest", right_pole=(-0.8, -0.8, -0.3)),
                   left=free((0.220, 0.640, 0.150), (-0.20, 0.45, 0.85), (-0.80, 0.05, -0.2), (0.9, -0.5, -0.4), 1.0), left_foot=dict(at=(0.105, -0.115), yaw=46, pole=(0.35, 0, 1)), right_foot=dict(at=(-0.090, 0.120), yaw=-10, pole=(-0.2, 0, 1)))
    ready = f.settled(ready)
    f.add("Ready", 2.0, ready, tune=lambda t, q: nudge(breathe(q, t, 2.0, 2.0), hips=(0, 0.004 * wave(t, 2.0), 0.004 * wave(t, 2.0, 0.2)), shaft=(0, 0.005 * wave(t, 2.0, 0.1), 0.003 * wave(t, 2.0)), left=(0, 0.005 * wave(t, 2.0, 0.15), 0)))
    small = lambda x, y, z=0.185: free((x, y, z), (0.05, 0.02, 1.0), (-0.45, 0.88, 0.0), (0.8, -0.7, -0.4), 0.25)
    squad.talking(f, "Talk", 4.0, stand, [(0.55, dict(look=(8, 12, 2), spine=(0, 7, 0)), "flow"), (1.00, dict(left=small(0.190, 0.590), look=(2, 2, 6), spine=(2, 5, 0), shoulders=(12, 10)), "flow"), (1.30, dict(left=small(0.205, 0.580), look=(0, 4, 8), spine=(2, 5, 0), shoulders=(16, 14)), "hold"), (1.80, dict(look=(6, 10, 0)), "flow"),
                                          (2.45, dict(left=at_neck, look=(16, 16, -8), spine=(-4, 8, 0)), "hold"), (2.75, dict(left=nudge(dict(left=at_neck), left=(0.008, -0.010, 0.0))["left"], look=(14, 17, -7), spine=(-4, 8, 0)), "flow"), (3.05, dict(left=at_neck, look=(10, 12, -6), spine=(-4, 7, 0)), "hold")],
                  tune=lambda t, q: breathe(q, t, 2.0, 1.2))
    soldier.gaits(f, walk=1.16667, run=0.73333, stoop=6, sway=5, twist=8, chest=3, line=0.35, bounce=0.004, along=(-0.04, -0.70, 0.71), carried=(-0.25, -0.10, 0.96),
                  left=dict(at=(0.210, 0.500, 0.045), pole=(0.8, 0.05, -0.9), fingers=(-0.05, -0.98, 0.2), thumb=(-0.35, 0.2, 1), grip=0.85, on="chest"))
    soldier.swing(f, ready, wide=1.05, stumble=0.6, crouch=0.015)
    soldier.struck(f, ready, 0.85)
    soldier.guard(f, change(ready, clasp=1.0, hips=(0.0, -0.085, 0.0), turn=(16, 8, 0), spine=(-6, 13, 0), look=(4, 8, 4), shoulders=(10, 10), shaft=dict(at=(-0.095, 0.720, 0.250), along=(0.60, 0.79, 0.10), edge=(-0.05, 0.0, 1), left=-0.072, right_pole=(-0.9, -0.7, 0.0), left_pole=(0.7, -0.9, -0.2))), length=1.8, push=0.6)

    # On one knee, his hand up to his brother.
    up = free((0.030, 0.575, 0.375), (-0.10, 0.32, 0.94), (-0.55, -0.80, 0.20), (0.7, -0.7, 0.0), 0.08, on="world")
    reach = change(f.rest, slant=squad.aslant, hips=(0.0, -0.262, -0.020), turn=(-12, 12, 0), spine=(-14, 14, -4), look=(-2, -12, 5), shoulders=(20, 2), shaft=dict(at=(-0.235, 0.235, 0.090), along=(-0.20, -0.22, 0.95), edge=(0, -0.95, -0.22), on="world", right_pole=(-0.8, 0.3, -0.6)), left=up,
                   left_foot=dict(at=(0.095, 0.140), yaw=10, pole=(0.2, 0, 1)), right_foot=dict(at=(-0.092, -0.265), yaw=-8, pitch=72, pole=(-0.25, -0.5, 1)))

    def stretching(t, q):
        q = breathe(q, t, 1.2, 1.8)
        more = bump(t, 0.4, 1.7, 0.4)
        return nudge(q, hips=(0, 0.010 * more, 0.012 * more), spine=(-3 * more, -3 * more, 0), left=(0, 0.014 * more, 0.012 * more), look=(0, -3 * more, 0))
    f.loop("Reach", 2.4, reach, tune=stretching)

    # Off his feet and onto the back, one arm out to the side where Jory always stood.
    held = lambda shaft, left: dict(shaft=shaft, left=left)
    fist = lambda at, fingers, thumb, pole, grip=0.2: dict(at=at, fingers=fingers, thumb=thumb, pole=pole, grip=grip, on="world")
    brawls.fall_back(f, ready, name="Fall", length=1.6, look=(62, -80, 0), flung=held(weapon((-0.330, 0.780, 0.080), (-0.5, 0.45, 0.75), (0.2, -0.8, 0.5), pole=(-0.7, -0.6, 0.0)), fist((0.290, 0.820, 0.190), (0.50, 0.65, 0.55), (-0.6, 0.3, 0.7), (0.6, -0.6, 0.1))),
                     falling=held(weapon((-0.360, 0.690, -0.080), (-0.6, 0.35, 0.7), (0.2, -0.85, 0.4), pole=(-0.6, -0.6, -0.2)), fist((0.330, 0.740, 0.040), (0.70, 0.60, 0.35), (-0.6, 0.3, 0.7), (0.6, -0.6, 0.0))),
                     lying=held(weapon((-0.365, 0.022, -0.480), (-0.55, 0.02, 0.83), (0.8, 0, 0.55), pole=(-0.4, 0.15, -0.9)), fist((0.405, 0.030, -0.700), (0.98, 0.02, 0.10), (0.1, 0.1, -0.98), (0.2, 0.1, -0.95))))
    stands.heaves(f, ready, 1)
    stands.leg_hurt(f, stand)
    p.clips = f.clips
