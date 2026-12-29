"""Jory, the older twin by an hour: muscular, freckled, with a mop of red-blond hair held by a leather band, and his sleeves rolled up."""
import numpy as np

import garments as g
import squad
import surface
from brutes import head_ring
from cast import soldier
from finery import gathered
from fitting import thinned
from surface import sweep, unit

hair_color, hair_tip, hair_root = "#84401c", "#b87338", "#54240e"


def twin(source, aim, name, **more):
    """The body and the face that both of them have."""
    return soldier.body(source, aim, name,
                        dict(muscle=0.74, weight=0.52, height=0.55, proportions=0.9, age=0.06, details={
                            "torso/torso-vshape": -0.05, "torso/torso-scale-horiz": 0.05, "torso/measure-shoulder-dist": -0.6, "arms/upperarm-muscle": 0.4, "arms/upperarm-shoulder-muscle": -0.2, "arms/lowerarm-muscle": 0.45, "neck/neck-scale-horiz": 0.45,
                            "head/head-square": 0.35, "head/head-round": 0.25, "chin/chin-width": 1.0, "chin/chin-jaw-drop": 0.45, "chin/chin-bones": 0.4, "chin/chin-prominent": 0.3, "chin/chin-cleft": 0.7, "cheek/cheek-bones": 0.35, "cheek/cheek-volume": 0.35, "nose/nose-scale-vert": -0.35, "nose/nose-point": 0.45, "nose/nose-width2": 0.35, "nose/nose-point-width": 0.35, "nose/nose-curve": -0.3,
                            "eyes/eye-scale": 0.2, "eyes/eye-height2": 0.1, "eyes/eye-eyefold-angle": 0.3, "head/head-rectangular": 0.4, "ears/ear-scale": 0.25, "ears/ear-wing": 0.5, "mouth/mouth-scale-horiz": 0.35, "eyebrows/eyebrows-trans": -0.35}),
                        dict(skin="#dfa27c", shade="#a35a3a", muscle=0.75, stubble=0.3, stubble_color="#8a4a26", blush=0.35, nose=0.45, lips="#b97a66", lips_amount=0.35, liner=0.3, freckles=0.75, freckle_color="#a4552c", brow=soldier.male_brow("#74330f", 0.20), layers=[freckled]),
                        **{**dict(eyes="#4a7f86", head=1.10, hands=1.14, feet=1.06, tall=1.82, seed=7), **more})


def freckled(painter):
    """Freckles on the shoulders and the arms too."""
    p = painter.c.p
    small = painter.noise.rough(p, 26.0, 2)
    arms = sum(painter.c.of(painter.c.source.weights[:, painter.c.source.bones.index(b)]) for b in ("upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r", "clavicle_l", "clavicle_r"))
    painter.tint(surface.smoothstep(0.50, 0.72, small) * surface.smoothstep(0.2, 0.7, arms) * 0.22, "#a4552c")


def make(source, aim):
    p = twin(source, aim, "jory")
    p.eye_bones()
    p.weapon_bones(squad.aslant)
    legs = soldier.trousers(p, "#6a4a2e", bag=0.024, wrinkle=0.015)
    worn = soldier.shirt(p, "#a8763c", bag=0.014, chest=0.9, sleeve=0.10, wrinkle=0.012)
    squad.neckline(p, worn, "#8a5e2e")
    squad.laces(p)
    for k, (side, _) in enumerate(g.sides):
        gathered(p, side, "LowerArm", 0.02, 0.055, 0.017, seed=k + 2, offset=0.016, wave=0.004, columns=36, rows=9, material="linen", color="#b58446", wear=0.4)
    thinned(p, legs, 0.4)
    thinned(p, worn, 0.45)
    squad.girdle(p)
    squad.boots(p)
    soldier.untidy(p, (hair_root, hair_color, hair_tip), seed=3, length=1.15, volume=0.024, tousled=0.30, fringe=8, brow=0.55, lock=0.015)
    band(p)
    g.hold(p, g.sword())
    return p


def band(p):
    """A braided leather band keeps the hair out of his eyes."""
    path, out = head_ring(p, 0.066, 0.030, lift=0.013, side=0.056)
    w = np.tile(p.only("Head"), (len(path), 1))
    p.add(sweep(path, surface.strap_profile(0.022, 0.006, 0.35), out, closed=True, weights=w, material="leather", color="#6b3a1c", wear=0.8))
    turn = np.linspace(0, 2 * np.pi, len(path) * 5, endpoint=False)
    fine = np.stack([np.interp(turn, np.linspace(0, 2 * np.pi, len(path) + 1), np.r_[path[:, k], path[0, k]]) for k in range(3)], 1)
    away = unit(np.stack([np.interp(turn, np.linspace(0, 2 * np.pi, len(path) + 1), np.r_[out[:, k], out[0, k]]) for k in range(3)], 1))
    for shift in (0, np.pi):
        a = turn * 22 + shift
        cord = fine + away * (0.0055 + 0.0016 * np.cos(a * 2))[:, None] + np.stack([a * 0, 0.0062 * np.sin(a), a * 0], 1)
        p.add(sweep(cord, surface.circle(4, 0.0030), away, closed=True, weights=np.tile(p.only("Head"), (len(cord), 1)), material="leather", color="#96602f", wear=0.7))
    back = path[len(path) // 2] + out[len(path) // 2] * 0.008
    for k, sign in enumerate((1, -1)):
        g.flap(p, [back + (0.006 * sign, 0, 0), back + (0.014 * sign, -0.045, -0.014), back + (0.022 * sign, -0.115, -0.012)], 0.012, bone="Head", name=f"Band{k}", chain_joints=2, columns=3, folds=0.0, tail=0.8, up=(0, 0, -1), material="leather", color="#6b3a1c")


beats = {"Swing": 0.41, "BlockHit": 0.05, "Fall": 0.78, "HeaveBreak": 0.42}


def acts(p, libraries):
    """The one who does the talking: loose in the shoulders, quick to grin, and always half turned to where his brother stands."""
    import brawls
    import stands
    from act import breathe, change
    from brawls import weapon
    from fights import Fighter, nudge
    from gestures import bump
    from moves import wave
    from squad import carried_low, free

    f = Fighter(p, libraries, 0.775, squad.held_up)
    on_hip = free((0.178, 0.560, 0.045), (-0.55, -0.60, 0.55), (-0.75, 0.2, -0.5), (1.0, 0.1, -0.6), 0.5, hips=1.0)
    stand = change(f.rest, slant=squad.aslant, hips=(-0.018, -0.014, 0.0), turn=(-10, 1, 4), spine=(2, 3, -7), look=(-4, 1, 5), shoulders=(-6, -2), shaft=carried_low(f, (-0.05, -0.76, 0.65), out=0.16), left=on_hip,
                   left_foot=dict(at=(0.108, 0.055), yaw=30, pole=(0.3, 0, 1)), right_foot=dict(at=(-0.066, -0.020), yaw=-10))
    stand = f.touching(f.settled(stand), "trunk")

    def easy(t, q):
        q = breathe(q, t, 2.5, 1.5)
        right, roll, far = bump(t, 0.4, 1.7, 0.3), bump(t, 1.9, 3.1, 0.3), bump(t, 3.6, 4.7, 0.3)
        turn = roll * wave(t, 0.6), roll * wave(t, 0.6, 0.25)
        q = nudge(q, hips=(0.006 * wave(t, 5.0), 0, 0), spine=(-8 * right + 6 * far, 0, 0), look=(-34 * right + 26 * far, 2 * right - 3 * far, 6 * right), shaft=(0.018 * turn[0], 0.020 * roll + 0.016 * turn[1], 0.010 * roll))
        a, b, c = q["shaft"]["along"]
        return change(q, shaft=dict(along=(a + 0.22 * turn[1], b + 0.24 * roll - 0.20 * turn[0], c)))
    f.add("Idle", 5.0, stand, tune=easy)

    ready = change(f.rest, hips=(0.0, -0.075, -0.006), turn=(34, 9, 0), spine=(-16, 11, 0), look=(0, 2, 5), shoulders=(4, 4), shaft=dict(at=(-0.168, 0.600, 0.215), along=(-0.22, 0.40, 0.89), edge=(0, -0.89, 0.40), on="chest", right_pole=(-0.8, -0.6, -0.4)),
                   left=free((0.250, 0.660, 0.130), (0.25, 0.35, 0.90), (-0.35, -0.80, 0.35), (0.8, -0.6, -0.4), 0.30), left_foot=dict(at=(0.100, -0.135), yaw=58, pole=(0.4, 0, 1)), right_foot=dict(at=(-0.075, 0.145), yaw=-4, pole=(-0.15, 0, 1)))
    ready = f.settled(ready)
    f.add("Ready", 1.6, ready, tune=lambda t, q: nudge(breathe(q, t, 1.6, 1.2), hips=(0.007 * wave(t, 1.6), 0.008 * wave(t, 0.8), 0.006 * wave(t, 1.6, 0.2)), turn=(2 * wave(t, 1.6), 0, 0), shaft=(0.006 * wave(t, 1.6, 0.2), 0.008 * wave(t, 0.8, -0.1), 0), left=(0.004 * wave(t, 1.6, 0.5), 0.008 * wave(t, 0.8, -0.15), 0)))
    wide = lambda x, y, z=0.190: free((x, y, z), (0.45, 0.15, 0.88), (-0.35, 0.92, 0.0), (0.7, -0.8, -0.3), 0.08)
    on_chest = free((0.070, 0.700, 0.150), (-0.78, 0.30, 0.10), (-0.1, 0.0, -1), (0.8, -0.8, 0.0), 0.1)
    on_chest = f.touching(change(stand, left=on_chest, look=(-12, 3, 4), spine=(-4, 4, -5)), "trunk")["left"]
    squad.talking(f, "Talk", 3.33333, stand, [(0.40, dict(left=wide(0.225, 0.690), look=(8, -4, 6), spine=(9, 2, -4)), "flow"), (0.75, dict(left=wide(0.265, 0.665), look=(12, 5, 9), spine=(12, 4, -3)), "hold"), (1.15, dict(left=wide(0.215, 0.695), look=(-6, 0, 2), spine=(4, 2, -5)), "flow"),
                                              (1.60, dict(left=on_chest, look=(-12, 7, 4), spine=(-4, 5, -5)), "flow"), (1.85, dict(left=on_chest, look=(-10, -2, 4), spine=(-4, 2, -5)), "flow"), (2.30, dict(left=wide(0.180, 0.720, 0.240), look=(-24, 2, 8), spine=(-8, 3, -4)), "flow"), (2.60, dict(left=wide(0.190, 0.695, 0.245), look=(-22, 7, 8), spine=(-8, 5, -4)), "hold")],
                  tune=lambda t, q: nudge(breathe(q, t, 1.66667, 1.2), hips=(0.006 * wave(t, 3.33333), 0, 0)))
    soldier.gaits(f, walk=1.1, run=0.7, stoop=5, sway=6, twist=11, chest=0, line=0.45, bounce=0.010, carried=(-0.55, 0.05, 0.83))
    soldier.swing(f, ready, wide=1.3, stumble=0.8)
    soldier.struck(f, ready, 1.0)
    soldier.guard(f, change(ready, clasp=1.0, hips=(0.0, -0.090, -0.010), turn=(22, 6, 0), spine=(-8, 12, 0), look=(4, 6, 8), shoulders=(8, 8), shaft=dict(at=(-0.092, 0.715, 0.250), along=(0.64, 0.75, 0.12), edge=(-0.05, 0.0, 1), left=-0.072, right_pole=(-0.9, -0.7, 0.0), left_pole=(0.7, -0.9, -0.2))), push=0.9)

    # He bends down to his brother and holds out his hand: come on.
    out = free((0.030, 0.545, 0.375), (-0.10, -0.22, 0.97), (-0.40, 0.90, 0.10), (0.7, -0.7, 0.0), 0.05, on="world")
    reach = change(f.rest, slant=squad.aslant, hips=(0.0, -0.105, 0.040), turn=(-14, 30, 0), spine=(-16, 24, -3), look=(-2, 14, 4), shoulders=(14, 0), shaft=dict(at=(-0.255, 0.500, -0.060), along=(-0.55, -0.40, -0.73), edge=(0.2, -0.85, 0.3), on="world", right_pole=(-0.8, 0.2, -0.7)), left=out,
                   left_foot=dict(at=(0.085, 0.165), yaw=8, pole=(0.15, 0, 1)), right_foot=dict(at=(-0.085, -0.150), yaw=-34, pitch=22, pole=(-0.3, 0, 1)))

    def calling(t, q):
        q = breathe(q, t, 1.2, 1.8)
        pull = bump(t, 0.5, 1.0, 0.4) + bump(t, 1.1, 1.6, 0.4)
        return nudge(q, hips=(0, 0.003 * wave(t, 2.4), 0.007 * wave(t, 2.4, -0.1)), spine=(1.5 * wave(t, 2.4, -0.1), 0, 0), left=(0, 0.006 * pull, 0.012 * wave(t, 2.4, -0.1) - 0.010 * pull), look=(0, -5 * pull, 0))
    f.loop("Reach", 2.4, reach, tune=calling)

    # Turned round by the blow, he falls the way he came, one arm stretched out.
    held = lambda shaft, left: dict(shaft=shaft, left=left)
    fist = lambda at, fingers, thumb, pole, grip=0.2: dict(at=at, fingers=fingers, thumb=thumb, pole=pole, grip=grip, on="world")
    brawls.spin_down(f, ready, name="Fall", length=1.8, wheeling=held(weapon((-0.350, 0.700, 0.060), (-0.5, 0.35, 0.8), (-0.3, -0.8, 0.5)), fist((0.330, 0.730, 0.050), (0.9, 0.3, 0.1), (0.1, 0.2, 0.95), (0.4, -0.6, -0.6))),
                     falling=held(weapon((0.250, 0.620, -0.330), (0.5, 0.25, -0.8), (0.3, -0.8, -0.3), pole=(0.7, -0.6, 0.2)), fist((-0.170, 0.720, -0.400), (-0.2, 0.3, -0.95), (0.7, 0.6, 0.1), (-0.7, -0.6, 0.2))),
                     lying=held(weapon((0.330, 0.022, -0.720), (0.55, 0.02, -0.83), (0.8, 0, 0.55), pole=(0.9, 0.3, 0.5)), fist((-0.165, 0.028, -0.985), (-0.05, -0.02, -1.0), (1, 0, -0.05), (-0.9, 0.3, 0.3))))
    stands.heaves(f, ready, -1)
    p.clips = f.clips
