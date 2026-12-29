"""Clips of the last soldiers of the king in their hardest hour: a hook from the dark, a keg and its fuse, two brothers against one post, and a leg that does not carry any more.

Supports build.py and is not run directly. Works with the poses of act.py, the fighter of fights.py and the arms of limbs.py.
"""
from act import breathe, change
from brawls import flat_front, mix, weapon
from feats import foot, going
from fights import nudge, shake, tremble
from gestures import bump, hand
from limbs import legs
from moves import wave
from surface import smoothstep


def hooked(f, arms, stand):
    """Hooked: something hits him in the back while he talks. He looks down at himself, more surprised than hurt, and falls on his face."""
    talking = arms(change(stand, hips=(0.004, -0.016, 0.0), turn=(-4, 2, 0), spine=(4, 6, 2), look=(4, -2, 6), shoulders=(18, 16)), dict(swing=24, out=26, turn=6, bend=60, along=(-0.45, -0.10, 0.88)), dict(swing=30, out=28, turn=-6, bend=66, palm=-52, flex=-12, grip=0.05))
    stiff = arms(change(talking, hips=(0.0, 0.004, 0.050), turn=(0, -8, 0), spine=(0, -30, 0), look=(0, -24, 0), shoulders=(20, 20), left_foot=dict(pitch=10), right_foot=dict(pitch=14)), dict(swing=20, out=44, turn=0, bend=48, along=(-0.60, 0.05, 0.80)), dict(swing=22, out=50, turn=0, bend=50, palm=20, flex=-30, grip=0.0))
    held = arms(change(stiff, hips=(0.0, -0.006, 0.030), turn=(0, -4, 0), spine=(0, -14, 0), look=(0, 8, 0), left_foot=dict(pitch=0), right_foot=dict(pitch=0)), dict(swing=16, out=38, turn=0, bend=48, along=(-0.55, 0.00, 0.84)), dict(swing=20, out=40, turn=4, bend=58, palm=10, flex=-20, grip=0.05))
    seen = arms(change(held, hips=(0.0, -0.020, 0.012), turn=(0, 0, 0), spine=(0, 2, 0), look=(0, 42, 4)), dict(swing=12, out=26, turn=4, bend=40, along=(-0.40, -0.20, 0.90)), dict(swing=22, out=22, turn=22, bend=70, palm=-30, flex=6, grip=0.15))
    empty = arms(change(seen, hips=(0.006, -0.040, 0.0), turn=(2, -2, 2), spine=(2, -6, 3), look=(2, -14, 10), shoulders=(-6, -6)), dict(swing=2, out=16, turn=6, bend=18, along=(-0.20, -0.45, 0.87)), dict(swing=4, out=14, turn=16, bend=26, palm=20, flex=10, grip=0.2))
    folds = arms(change(empty, hips=(0.004, -0.170, 0.030), turn=(2, 26, 3), spine=(2, 12, 4), look=(2, 24, 8), left_foot=foot(0.062, -0.060, 4, 0, 48, (0.12, 0, 1)), right_foot=foot(-0.066, -0.100, 0, 0, 56, (-0.12, 0, 1))), dict(swing=8, out=22, turn=6, bend=16, along=(-0.35, -0.05, 0.93)), dict(swing=6, out=20, turn=14, bend=18, palm=30, flex=10, grip=0.2))
    down = flat_front(f, stand, 0.110, 0, dict(shaft=weapon((-0.300, 0.020, 0.420), (-0.20, 0.02, 0.98), (-0.98, 0, -0.2), pole=(-0.9, 0.3, 0.3)), left=dict(at=(0.235, 0.026, 0.450), fingers=(-0.15, -0.02, 0.98), thumb=(-0.98, 0, -0.15), pole=(0.9, 0.3, -0.2), grip=0.3, on="world")), look=(58, 82, 0))
    tips = legs(change(mix(f, folds, down, 0.5), hips=(0.002, -0.270, 0.085), turn=(2, 62, 2), spine=(0, 2, 2), look=(4, 34, 6)), dict(swing=6, out=6, turn=4, bend=70, point=50), dict(swing=10, out=6, turn=4, bend=62, point=50))
    slap = change(down, hips=(0, down["hips"][1] + 0.014, down["hips"][2]), spine=(0, -8, 0), look=(20, 62, 0), left_foot=dict(lift=0.09, pitch=130, toes=120), right_foot=dict(lift=0.12, pitch=126, toes=114))
    f.flail("Hooked", [(0, talking), (0.22, nudge(talking, look=(-6, 2, -4), spine=(-2, 0, 0)), "flow"), (0.29, stiff, "snap"), (0.42, nudge(stiff, hips=(0, 0, -0.008), spine=(0, 3, 0)), "flow"), (0.62, held, "flow"), (0.92, seen, "flow"), (1.12, nudge(seen, look=(0, 3, 0))), (1.36, empty, "flow"), (1.58, folds, "flow"), (1.80, tips, "flow"), (1.92, slap, "flow"), (2.05, change(down, look=(44, 82, 0)), "flow"), (2.3, down)],
            hips=0, spine=0, look=0, free=1.58, floor=lambda t: ("trunk", "arms", "legs") if t > 1.45 else (), tune=lambda t, q: nudge(q, spine=(0, shake(t, 0.29, 4) + 0.6 * tremble(t, 2.3, bump(t, 0.4, 1.2)), 0)))


def kindles(f, arms, stand, ready):
    """Kindle and KegStand. The keg is 0.45 m high and hangs by its strap from the left fist until it stands before him, with its middle 0.45 m ahead."""
    tall = f.tall
    at = lambda x, y, z: (x / tall, y / tall, z / tall)
    # The fist that holds the strap, with the knuckles ahead or outward.
    strap = lambda x, y, z, out=0.0: dict(at=at(x, y, z), fingers=(0.30 * out, -0.96, 0.20), thumb=(-0.60 * out, 0.10, 1 - 0.5 * out), pole=(0.9, 0.15, -0.6), grip=1.0, on="world", hips=0.0, head=0.0)
    (lx, lz), (rx, rz) = stand["left_foot"]["at"], stand["right_foot"]["at"]
    plain = {k: v for k, v in stand.items() if k != "limbs"}
    guarding = dict(swing=34, out=26, turn=8, bend=74, along=(-0.10, 0.62, 0.78))
    behind = arms(change(plain, hips=(-0.004, -0.030, 0.0), turn=(26, 4, -4), spine=(28, 10, -8), look=(44, 14, -6), shoulders=(-4, 4)), guarding, None)
    behind["left"] = strap(0.34, 0.68, -0.25, 0.6)
    swung = arms(change(plain, hips=(0.0, -0.060, 0.0), turn=(4, 14, 0), spine=(6, 16, -4), look=(-6, 16, 0), left_foot=foot(lx + 0.030, lz, 28, pole=(0.4, 0, 1)), right_foot=foot(rx - 0.030, rz, -26, pole=(-0.4, 0, 1))), guarding, None)
    swung["left"] = strap(0.30, 0.86, 0.36, 0.3)
    wide = dict(left_foot=foot(lx + 0.045, lz, 32, pole=(0.7, 0, 1)), right_foot=foot(rx - 0.050, rz, -32, pole=(-0.7, 0, 1)))
    set_down = arms(change(plain, hips=(0.0, -0.170, -0.060), turn=(0, 38, 0), spine=(-6, 26, 0), look=(0, 14, 0), shoulders=(0, 4), **wide), dict(swing=20, out=40, turn=6, bend=62, along=(-0.30, 0.55, 0.78)), None)
    set_down["left"] = {**strap(0.02, 0.60, 0.42), "fingers": (-0.10, -0.62, 0.78), "thumb": (-0.98, 0.15, 0.0)}
    # The flint in the left hand, the blade in the right one: that is enough for a spark.
    over_fuse = change(set_down, hips=(0.0, -0.185, -0.060), turn=(0, 38, 0), spine=(4, 26, 0), look=(0, 20, 0))
    flint = lambda x, y, z: dict(at=at(x, y, z), fingers=(-0.60, -0.45, 0.62), thumb=(0.25, 0.60, 0.75), pole=(0.9, 0.1, -0.4), grip=0.85, on="world", hips=0.0, head=0.0)
    drawn = {**over_fuse, "left": flint(0.110, 0.66, 0.36), "shaft": weapon(at(-0.250, 0.68, 0.300), (0.80, 0.18, 0.57), (0.1, -0.95, 0.2), pole=(-0.9, 0.1, -0.4))}
    struck = {**nudge(over_fuse, spine=(3, 3, 0), hips=(0, -0.006, 0.004)), "left": flint(0.105, 0.61, 0.38), "shaft": weapon(at(-0.140, 0.60, 0.350), (0.86, 0.06, 0.50), (0.1, -0.95, 0.2), pole=(-0.9, 0.1, -0.4))}
    lit = {**nudge(over_fuse, hips=(0, 0.014, -0.012), spine=(0, -6, 0), look=(0, 2, 0)), "left": flint(0.140, 0.66, 0.36), "shaft": weapon(at(-0.260, 0.66, 0.280), (0.62, 0.30, 0.72), (0.1, -0.95, 0.2), pole=(-0.9, 0.1, -0.4))}
    f.flail("Kindle", [(0, stand), (0.34, behind, "flow"), (0.44, nudge(behind, hips=(0, -0.012, 0))), (0.74, swung, "flow"), (1.04, set_down, "flow"), (1.14, nudge(set_down, hips=(0, -0.006, 0))), (1.46, drawn, "flow"), (1.60, struck, "snap"), (1.76, drawn, "flow"), (1.90, struck, "snap"), (2.06, lit, "flow"), (2.4, nudge(lit, look=(0, -4, 0), hips=(0, 0.004, 0)))], hips=0, spine=0.02, look=0.03,
            tune=lambda t, q: nudge(q, spine=(shake(t, 1.60, 1.5) + shake(t, 1.90, 1.5), shake(t, 1.04, 1.5), 0)), steps=[("left_foot", 0.50, 0.70, (lx, lz), (lx + 0.045, lz), 24, 32, 0.03), ("right_foot", 0.74, 0.92, (rx, rz), (rx - 0.050, rz), -22, -32, 0.03)])

    # Over the keg, between the fuse and all of them.
    above = change(ready, hips=(0.0, -0.075, -0.020), turn=(10, 10, 0), spine=(-10, 8, -4), look=(0, 2, 2), shoulders=(4, 14), left_foot=foot(0.165, 0.020, 34, pole=(0.6, 0, 1)), right_foot=foot(-0.165, -0.010, -34, pole=(-0.6, 0, 1)))
    raised = dict(swing=132, out=34, turn=4, bend=52, along=(-0.10, 0.80, 0.20))
    torch = dict(swing=34, out=20, turn=10, bend=24, palm=58, flex=8, grip=1.0)

    def dares(t, q):
        q = breathe(q, t, 1.5, 1.8)
        a, b = wave(t, 3.0), wave(t, 3.0, 0.3)
        thrust = bump(t, 0.35, 0.95, 0.35) + bump(t, 1.85, 2.45, 0.35)
        way = 1 if t < 1.4 else -1
        q = nudge(q, hips=(0.010 * a, -0.010 * thrust, 0), turn=(7 * a, 2 * thrust, 1.5 * a), spine=(6 * a, 4 * thrust, 0), look=(24 * a, 3 * thrust, 3 * way * thrust))
        return arms(q, {**raised, "swing": 132 - 16 * thrust + 3 * b, "bend": 52 - 22 * thrust, "along": (-0.10 + 0.10 * a, 0.80 - 0.20 * thrust, 0.20 + 0.45 * thrust)}, {**torch, "swing": 34 + 2 * b, "bend": 24 + 2 * a}, "half")
    f.add("KegStand", 3.0, above, tune=dares)


def breaking(time):
    """How far one of the brothers has gone while the post gives way under him, in meters."""
    return 0.70 * float(smoothstep(0.04, 0.50, time))


def heaves(f, ready, s):
    """Strain and HeaveBreak against a post that stands upright before him, with the left shoulder (s = 1) or the right one (s = -1). The hands are empty."""
    tall = f.tall
    plain = {k: v for k, v in ready.items() if k not in ("limbs", "shaft", "clasp")}
    near, away = ("left", "right") if s > 0 else ("right", "left")
    on_post = lambda side, x, y, z, up=0.9: hand(side.capitalize(), (x * s / tall, y / tall, z / tall), (0.25 * (-1 if side == near else 1) * s, up, 0.30), (0, -0.1, 1), pole=((0.9 if side == "left" else -0.9), -0.6, -0.3), grip=0.12, on="world")
    feet = lambda back=0.0: {f"{near}_foot": foot(0.075 * s, -0.135 + back, 12 * s, 0, 14, (0.25 * s, 0, 1)), f"{away}_foot": foot(-0.080 * s, -0.400 + back, -20 * s, 0, 46, (-0.25 * s, 0, 1))}
    pushing = {**change(plain, hips=(0.0, -0.135, -0.110), turn=(-26 * s, 40, 0), spine=(-14 * s, 8, 6 * s), look=(26 * s, 12, 10 * s), shoulders=(18, 18)), **feet(), near: on_post(near, -0.10, 0.90, 0.455, 0.5), away: on_post(away, -0.02, 1.34, 0.470)}

    def strains(t, q):
        a = 0.5 + 0.5 * wave(t, 1.4, 0.05)
        r = [tremble(t, 1.4, 0.5 + 0.5 * a, k) for k in range(5)]
        return nudge(q, hips=(0.0012 * r[0], -0.012 * a + 0.0015 * r[1], 0.012 * a), turn=(0, 2.0 * a + 0.5 * r[2], 0), spine=(0.8 * r[3], 1.5 * a + 0.8 * r[4], 0), look=(1.4 * r[1], 6 * a + 1.2 * r[2], -3 * a * s), shoulders=(4 * a, 4 * a))
    f.add("Strain", 1.4, pushing, tune=strains)

    lost = {**change(pushing, hips=(0.0, -0.120, 0.020), turn=(-14 * s, 50, 0), spine=(-6 * s, 8, 0), look=(10 * s, 10, 0)), near: hand(near.capitalize(), (0.120 * s, 0.480, 0.330), (0.1 * s, 0.35, 0.93), (0, -0.9, 0.4), pole=(0.8 * s, -0.4, -0.3), grip=0.05, on="world"), away: hand(away.capitalize(), (-0.110 * s, 0.560, 0.350), (-0.1 * s, 0.45, 0.89), (0, -0.8, 0.5), pole=(-0.8 * s, -0.4, -0.3), grip=0.05, on="world")}
    floor = lambda side, x, z: hand(side.capitalize(), (x * s / tall, 0.085 / tall, z / tall), (0.12 * (1 if side == near else -1) * s, -0.12, 0.98), (0, -1, -0.1), pole=((0.9 if side == "left" else -0.9), 0.1, -0.6), grip=0.05, on="world")
    knees = {f"{near}_foot": foot(0.090 * s, -0.330, 6 * s, 0, 80, (0.25 * s, -0.6, 1)), f"{away}_foot": foot(-0.095 * s, -0.370, -8 * s, 0, 80, (-0.25 * s, -0.6, 1))}
    fours = {**change(plain, hips=(0.0, -0.265, -0.115), turn=(-8 * s, 66, 0), spine=(0, 12, 0), look=(4 * s, 34, 0), shoulders=(10, 10), **knees), near: floor(near, 0.24, 0.46), away: floor(away, -0.22, 0.56)}
    drop = nudge(fours, hips=(0, -0.016, 0.010), spine=(0, 8, 0), look=(0, 12, 0), shoulders=(8, 8))
    fall = going(f, breaking, [(f"{near}_foot", 0.08, 0.40, (0.075 * s * tall, -0.135 * tall), (0.090 * s * tall, 0.70 - 0.330 * tall), 12 * s, 6 * s, 0.03), (f"{away}_foot", 0.16, 0.48, (-0.080 * s * tall, -0.400 * tall), (-0.095 * s * tall, 0.70 - 0.370 * tall), -20 * s, -8 * s, 0.03)])
    f.flail("HeaveBreak", [(0, pushing), (0.14, lost, "flow"), (0.42, fours, "snap"), (0.50, drop, "flow"), (0.66, fours, "flow"), (0.8, nudge(fours, look=(0, -6, 0)))], hips=0, spine=0, look=0, floor=("knees",), tune=lambda t, q: fall(t, nudge(q, spine=(0, shake(t, 0.42, 3), 0))))


def leg_hurt(f, stand):
    """LegHurt: on the right knee, the left hand pressed on the wound in the other thigh, the sword a crutch."""
    q = change(stand, hips=(-0.010, -0.262, -0.050), turn=(-8, 14, -4), spine=(4, 26, 5), look=(6, 20, 4), shoulders=(8, 14), left_foot=foot(0.120, 0.165, 22, 0, -6, (0.35, 0, 1)), right_foot=foot(-0.090, -0.255, -10, 0, 74, (-0.3, -0.5, 1)))
    q["shaft"] = weapon((-0.200, 0.418, 0.170), (-0.04, -0.985, 0.16), (0, -0.16, -0.98), pole=(-0.9, 0.0, -0.4))
    q["left"] = hand("Left", (0.140, 0.395, 0.085), (-0.45, -0.35, 0.75), (0.05, -0.9, -0.35), pole=(0.9, 0.1, -0.6), grip=0.35, on="world")
    q = f.touching(f.settled(q), "legs", grips=(0.25, 0.7), toward=(0, -1, 0))

    def aches(t, q):
        a = wave(t, 2.4)
        pain = bump(t, 0.7, 1.5, 0.25)
        s = [tremble(t, 2.4, 0.3 + pain, k) for k in range(4)]
        # Only what is above the hips moves, so that the hand stays on the wound.
        return nudge(q, spine=(1.2 * a, 3 * wave(t, 2.4, 0.2) + 6 * pain + 0.5 * s[0], 1.5 * a), look=(-5 * a + 0.9 * s[1], 5 * pain - 14 * bump(t, 1.6, 2.35, 0.3) + 0.8 * s[2], 6 * pain), shoulders=(5 * pain, 5 * pain))
    f.add("LegHurt", 2.4, q, tune=aches)
