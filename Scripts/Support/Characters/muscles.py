"""The muscles of a very strong man, told in the order they are laid on: first the great masses, then every muscle between the places it is fastened to, then the lines that part them.

Supports build.py and is not run directly. Everything is in meters on a man who is two meters tall (see flesh.py for how places are told).
"""
import numpy as np

from flesh import arms
from surface import lerp, smoothstep, unit


def masses(f):
    """The frame: deep ribs over a narrow waist, a sloping neck, thick arms and legs, all of it plain. The body everybody is made from has soft muscles of its own, which go."""
    trunk = f.share("Hips", "Spine", "Chest", "UpperChest", "Shoulder")
    x, y = f.m[:, 0], f.m[:, 1]
    f.plain(smoothstep(0.5, 0.95, trunk) * smoothstep(1.10, 1.18, y) * smoothstep(1.74, 1.66, y), 160)
    f.mend(nipple(f), 0.040, 0.075)
    # The chest reaches lower than an ordinary man's, and its nipples lie near its lower edge. The pit of the neck and the collarbones lie lower too, or a neck so thick would have no length.
    ahead = smoothstep(-0.2, 0.3, f.k[:, 2]) * trunk
    f.v[:, 1] -= 0.036 * np.exp(-np.abs((y - 1.47) / 0.085) ** 2.2) * ahead + 0.030 * np.exp(-np.abs((y - 1.69) / 0.058) ** 2.6) * smoothstep(0.24, 0.17, x) * ahead
    f.v[:, 0] += f.side * 0.030 * np.exp(-((y - 1.47) / 0.06) ** 2 - ((x - 0.11) / 0.07) ** 2) * ahead
    f.measure()
    trunk, x, y = f.share("Hips", "Spine", "Chest", "UpperChest", "Shoulder"), f.m[:, 0], f.m[:, 1]
    f.barrel([(1.08, 0.176, 0.134, 0.088, 2.2), (1.14, 0.160, 0.134, 0.072, 2.3), (1.20, 0.150, 0.130, 0.062, 2.3), (1.26, 0.146, 0.127, 0.060, 2.3), (1.32, 0.150, 0.126, 0.068, 2.3), (1.38, 0.164, 0.131, 0.082, 2.3), (1.44, 0.182, 0.139, 0.094, 2.3), (1.50, 0.198, 0.144, 0.102, 2.3), (1.56, 0.208, 0.140, 0.104, 2.3), (1.62, 0.210, 0.124, 0.096, 2.3)],
             smoothstep(0.5, 0.95, trunk) * smoothstep(1.08, 1.16, y) * smoothstep(1.63, 1.52, y) * lerp(1, smoothstep(0.215, 0.165, x), smoothstep(1.44, 1.50, y)))
    # Arms and legs without the lumps of a softer man's.
    for bone, own, top, low, rounds in (("UpperArm", ("UpperArm", "LowerArm"), 0.25, 1.1, 60), ("LowerArm", ("UpperArm", "LowerArm"), -0.1, 0.75, 60), ("UpperLeg", ("UpperLeg", "LowerLeg"), 0.20, 1.1, 160), ("LowerLeg", ("UpperLeg", "LowerLeg"), -0.1, 0.75, 100)):
        t = f.polar(bone)[1]
        f.calm(smoothstep(0.4, 0.9, f.share(*own)) * smoothstep(top - 0.1, top + 0.1, t) * smoothstep(low + 0.1, low - 0.1, t), rounds)
    f.swell("UpperArm", ((-0.3, 1.05), (0.0, 1.16), (0.25, 1.36), (0.5, 1.50), (0.75, 1.46), (1.05, 1.20)))
    f.swell("LowerArm", ((-0.1, 1.14), (0.1, 1.28), (0.3, 1.44), (0.6, 1.36), (1.0, 1.20)))
    # Less of it in front below the hip: a leg that is turned outward carries that to the side, and he would seem to wear breeches.
    f.swell("UpperLeg", ((-0.1, 1.0), (0.1, 1.07), (0.35, 1.17), (0.7, 1.15), (0.95, 1.02), (1.05, 1.01)), lumps=((0.08, 28, 0.24, 46, -0.030),), inner=0.35)
    f.swell("LowerLeg", ((-0.05, 1.06), (0.25, 1.20), (0.5, 1.16), (1.0, 1.10)))
    # A shoulder is a ball, as deep as it is high, and no pit lies between it and the chest.
    limb = f.share("UpperChest", "Shoulder", "UpperArm")
    f.lump((0.245, 1.575, 0.080), (0.060, 0.085, 0.060), 0.022, limb, toward=(0.0, 0.0, 1.0))
    f.lump((0.275, 1.575, -0.040), (0.050, 0.085, 0.060), 0.018, limb, toward=(0.3, 0.0, -1.0))
    f.lump((0.185, 1.570, 0.085), (0.040, 0.075, 0.050), 0.026, limb, toward=(0.25, 0.0, 1.0))
    # Before the armpit chest, shoulder and arm run into each other. The body everybody is made from has a shelf there when its arms hang.
    f.bridge((0.190, 1.500, 0.075), (0.262, 1.535, 0.095), 0.030, 0.078, 90)
    # The slope from the neck to the shoulders.
    slope = f.share("UpperChest", "Neck", "Shoulder")
    f.lump((0.078, 1.732, -0.022), (0.060, 0.060, 0.060), 0.030, slope)
    f.lump((0.155, 1.680, -0.030), (0.065, 0.045, 0.055), 0.014, slope)
    f.lump((0.222, 1.665, -0.015), (0.045, 0.035, 0.060), 0.016, limb, toward=(0.0, 1.0, 0.0))
    # Lowered as they are, the skin of the shoulders lies in creases there.
    f.bridge((0.075, 1.752, -0.030), (0.170, 1.690, 0.010), 0.045, 0.085, 60)
    f.bridge((0.150, 1.602, 0.085), (0.215, 1.600, 0.085), 0.030, 0.070, 60)
    f.bridge((0.070, 1.655, 0.070), (0.150, 1.655, 0.055), 0.025, 0.055, 40)


def outside(f, least=0.08, most=0.40, turned=(-0.05, 0.3)):
    """The trunk as far as its muscles reach onto the arm, but nothing of the arm that looks toward the trunk."""
    return smoothstep(least, most, f.share("Hips", "Spine", "Chest", "UpperChest", "Shoulder")) * smoothstep(*turned, (f.k * unit(f.m * (1, 0, 1) - (0, 0, 0.03))).sum(1))


def back(f):
    trunk = outside(f)
    # The broad sheets that make the wedge: thickest where they come round to the flank below the arms. Their lower edge sweeps from the spine down to the small of the back and up to the flank.
    f.plate([("back", 0.004, 1.322), ("back", 0.046, 1.278), ("back", 0.104, 1.262), ("flank", -0.030, 1.284), ("flank", 0.020, 1.334), ("flank", 0.042, 1.430), ("flank", 0.024, 1.560), ("back", 0.190, 1.570), ("back", 0.110, 1.520), ("back", 0.030, 1.440)],
            (0.074, 0.060, 0.054, 0.052, 0.052, 0.044, -0.050, -0.05, -0.05, 0.05), lambda q: lerp(0.013, 0.036, smoothstep(0.02, 0.13, f.m[:, 0])), where=trunk, about=0.03, power=0.95, k=0.006)
    # The columns beside the spine, which run out softly to the side. The valley between them is a shallow one.
    f.belly([("back", 0.033, 1.070), ("back", 0.035, 1.180), ("back", 0.036, 1.290), ("back", 0.036, 1.420), ("back", 0.034, 1.560)], (0.033, 0.036, 0.037, 0.036, 0.030), (0.016, 0.026, 0.027, 0.024, 0.012), power=0.8, k=0.012, sides=(1.9, 1.0))
    f.belly([("back", 0.0, 1.070), ("back", 0.0, 1.180), ("back", 0.0, 1.420), ("back", 0.0, 1.560)], (0.030, 0.034, 0.034, 0.028), (0.009, 0.018, 0.017, 0.009), power=0.7, k=0.010)
    f.pad(("back", 0.110, 1.200), (0.070, 0.085), 0.012, turn=-20, square=2, power=1.3, k=0.010)
    # On the shoulder blade: a flat mass along its inner edge, on it a round one that fans out toward the shoulder, and a roll below them that runs out to the arm.
    f.plate([("back", 0.074, 1.480), ("back", 0.130, 1.500), ("back", 0.212, 1.556), ("back", 0.220, 1.640), ("back", 0.150, 1.668), ("back", 0.080, 1.640), ("back", 0.066, 1.560)], (0.050, 0.046, -0.050, -0.060, 0.050, 0.044, 0.040), 0.029, where=trunk, about=0.03, power=1.0, k=0.010)
    f.belly([("back", 0.090, 1.530), ("back", 0.134, 1.560), ("back", 0.182, 1.598), ("back", 0.226, 1.630)], (0.028, 0.044, 0.046, 0.040, 0.024), (0.008, 0.036, 0.038, 0.027, 0.008), power=0.9, k=0.010)
    f.belly([("back", 0.094, 1.468), ("back", 0.140, 1.488), ("back", 0.180, 1.516), ("back", 0.216, 1.556)], (0.024, 0.038, 0.040, 0.036, 0.026), (0.010, 0.036, 0.038, 0.026, 0.012), power=0.9, k=0.010)
    # The long kite from the neck down between the shoulder blades, thinner toward its tip.
    f.plate([("back", 0.002, 1.330), ("back", 0.002, 1.770), ("back", 0.100, 1.735), ("back", 0.185, 1.695), ("back", 0.150, 1.655), ("back", 0.086, 1.612), ("back", 0.058, 1.505), ("back", 0.030, 1.410)], (0.040, 0.05, 0.05, -0.06, 0.036, 0.038, 0.036, 0.030), lambda q: lerp(0.018, 0.030, smoothstep(1.42, 1.60, f.m[:, 1])), about=0.03, power=0.8, k=0.010)
    f.soften(18)
    # Strands: in the kite they rise from the spine to the shoulder blade, in the sheets below they come down from the arm to the spine, and on the shoulder blade they fan out.
    for spots, deep in ((((0.012, 1.395), (0.036, 1.450), (0.058, 1.530)), 0.0030), (((0.012, 1.490), (0.044, 1.545), (0.078, 1.605)), 0.0030), (((0.050, 1.296), (0.100, 1.346), (0.156, 1.412)), 0.0030), (((0.046, 1.362), (0.096, 1.408), (0.146, 1.464)), 0.0032), (((0.110, 1.520), (0.150, 1.548), (0.200, 1.592)), 0.0030)):
        f.furrow([("back", *x) for x in spots], (0.010, 0.020, 0.021, 0.011), (0.0004, deep, deep * 0.9, 0.0004), where=trunk, power=1.6)
    # The spine is a line at the bottom of its valley.
    f.furrow([("back", 0.0, 1.700), ("back", 0.0, 1.560), ("back", 0.0, 1.400), ("back", 0.0, 1.250), ("back", 0.0, 1.090)], (0.012, 0.016, 0.019, 0.020, 0.020), (0.0003, 0.0014, 0.0022, 0.0028, 0.0024), power=1.6)
    f.lay(8)


def chest(f):
    # Two domes that meet in one narrow line: round all over and fullest below their middle, folding into the arm on the outer side, and running out into collarbone and shoulder above, where nothing marks their end.
    x, y = f.m[:, 0], f.m[:, 1]
    high = lerp(0.004, 0.048, smoothstep(1.690, 1.490, y)) * lerp(0.62, 1.05, smoothstep(0.005, 0.10, x)) * lerp(1.0, 0.66, smoothstep(0.130, 0.215, x)) * lerp(0.35, 1.0, smoothstep(0.05, 0.65, f.k[:, 2]))
    # At its outer tip it runs out into the arm, or it would hang over the armpit as a beak whenever the arm is lifted.
    high *= lerp(0.15, 1.0, smoothstep(0.012, 0.060, np.linalg.norm(f.m - (0.224, 1.505, 0.085), axis=1)))
    under = [(0.003, 1.452), (0.016, 1.430), (0.040, 1.409), (0.072, 1.394), (0.108, 1.387), (0.146, 1.388), (0.182, 1.402), (0.208, 1.434), (0.220, 1.486)]
    f.plate([*(("front", *q) for q in under), (0.228, 1.540, 0.095), (0.232, 1.600, 0.105), (0.212, 1.655, 0.085), ("front", 0.130, 1.695), ("front", 0.060, 1.695), ("front", 0.012, 1.665), ("front", 0.003, 1.560)],
            (0.018, 0.040, 0.060, 0.066, 0.064, 0.056, 0.044, 0.036, 0.036, 0.036, -0.060, -0.110, -0.150, -0.130, 0.030, 0.015), high, where=outside(f, 0.02, 0.14, (0.05, 0.5)), about=0.03, power=0.50, even=30)
    f.belly([("front", 0.0, 1.440), ("front", 0.0, 1.505), ("front", 0.0, 1.560), ("front", 0.0, 1.600), ("front", 0.0, 1.640), ("front", 0.0, 1.680)], (0.014, 0.016, 0.022, 0.030, 0.036, 0.036), (0.008, 0.0180, 0.0180, 0.0120, 0.0058, 0.0015), power=0.8, k=0.012)
    # Below they are undercut.
    f.furrow([("front", *q) for q in ((0.020, 1.421), (0.040, 1.404), (0.072, 1.389), (0.108, 1.382), (0.146, 1.384), (0.182, 1.400), (0.204, 1.434))], (0.008, 0.013, 0.014, 0.013, 0.010), (0.0010, 0.0045, 0.0055, 0.0035, 0.0005), power=1.3)
    # Their fibers fan out from the arm, broad and shallow. Without them the slabs would look like cushions, and any narrower they would be wrinkles.
    for spots, deep in ((((0.172, 1.606), (0.105, 1.627), (0.040, 1.628)), 0.0010), (((0.186, 1.565), (0.112, 1.566), (0.030, 1.550)), 0.0015), (((0.190, 1.520), (0.114, 1.502), (0.034, 1.482)), 0.0015)):
        f.furrow([("front", *q) for q in spots], (0.012, 0.027, 0.027, 0.014), (0.0001, deep, deep * 0.8, 0.0001), power=2.0)
    # The collarbones, hardly raised, and a soft hollow below them that deepens toward the shoulder.
    f.belly([("front", 0.026, 1.658), ("front", 0.085, 1.674), ("front", 0.170, 1.698)], (0.016, 0.020, 0.024), (0.0006, 0.0030, 0.0030), sides=(1.0, 1.8), k=0.010)
    f.furrow([("front", 0.060, 1.640), ("front", 0.110, 1.650), ("front", 0.155, 1.660), ("front", 0.190, 1.655)], (0.018, 0.030, 0.032, 0.020), (0.0002, 0.0014, 0.0034, 0.0012), power=2.0)
    f.lay(5)
    # Between them they leave no more than a fine line, which begins below the collarbones.
    f.furrow([("front", 0.0, 1.448), ("front", 0.0, 1.475), ("front", 0.0, 1.530), ("front", 0.0, 1.585)], (0.006, 0.006, 0.007, 0.009), (0.0010, 0.0045, 0.0038, 0.0002), power=1.2)
    f.lay(1)


def belly(f):
    trunk = smoothstep(0.45, 0.75, f.share("Hips", "Spine", "Chest", "UpperChest", "Shoulder"))
    # The ribs: their arch steps down to the belly on both sides of the breastbone.
    f.plate([("front", 0.012, 1.436), ("front", 0.044, 1.412), ("front", 0.090, 1.374), ("front", 0.124, 1.326), ("front", 0.142, 1.262), ("flank", 0.040, 1.226), ("flank", -0.010, 1.246), ("flank", 0.000, 1.440), ("front", 0.170, 1.450)], (0.026, 0.036, 0.044, 0.052, 0.066, 0.080, -0.04, -0.05, -0.05), 0.019, where=trunk, about=0.03, power=1.0, k=0.006)
    # Three pairs of broad blocks on a plain sheet that runs down behind the belt. The uppermost lie under the arch and slope outward, the lines between the others rise outward, and none of them has corners or it would be a box.
    f.belly([("front", 0.054, 1.392), ("front", 0.058, 1.310), ("front", 0.056, 1.230)], (0.056, 0.076, 0.072), (0.005, 0.010, 0.006), power=0.70, k=0.012)
    f.belly([("front", 0.030, 1.310), ("front", 0.036, 1.212), ("front", 0.030, 1.140), ("front", 0.022, 1.050)], (0.070, 0.096, 0.090, 0.060), (0.004, 0.014, 0.016, 0.010), power=1.1, k=0.012)
    f.belly([("front", 0.0, 1.420), ("front", 0.0, 1.330), ("front", 0.0, 1.235), ("front", 0.0, 1.070)], (0.018, 0.026, 0.032, 0.036), (0.004, 0.006, 0.011, 0.011), power=0.6, k=0.010)
    f.pad(("front", 0.034, 1.396), (0.042, 0.028), 0.016, turn=-30, square=2.2, power=0.9, k=0.006, sag=0.20)
    f.pad(("front", 0.054, 1.341), (0.059, 0.036), 0.022, turn=15, square=2.4, power=0.85, k=0.005, sag=0.25)
    f.pad(("front", 0.050, 1.280), (0.058, 0.035), 0.020, turn=13, square=2.4, power=0.90, k=0.005, sag=0.25)
    # The flanks bulge over the belt.
    f.plate([("front", 0.098, 1.100), ("flank", 0.030, 1.100), ("flank", -0.020, 1.120), ("flank", -0.030, 1.220), ("flank", 0.030, 1.296), ("front", 0.142, 1.306), ("front", 0.122, 1.250), ("front", 0.106, 1.176)], (0.06, 0.05, 0.05, -0.07, 0.07, 0.066, 0.062, 0.062), 0.023, where=trunk, about=0.03, power=1.1, k=0.012, even=20)
    # What grips the ribs from the side like fingers: short and thick, and nowhere near the belly.
    for low in (-0.040, -0.086, -0.130):
        f.belly([("flank", 0.004, 1.488 + low), ("flank", 0.038, 1.460 + low), ("flank", 0.070, 1.422 + low)], (0.012, 0.024, 0.022, 0.010), (0.004, 0.027, 0.024, 0.003), power=0.9, k=0.005)
    f.soften(14)
    f.furrow([("front", 0.0, 1.415), ("front", 0.0, 1.325), ("front", 0.0, 1.250)], (0.010, 0.014, 0.012), (0.0004, 0.0012, 0.0004))
    f.furrow([("front", 0.0, 1.244), ("front", 0.008, 1.2445), ("front", 0.016, 1.247)], (0.007, 0.007, 0.005), (0.0085, 0.0070, 0.0015), power=1.0)


def nipple(f):
    """Where the left nipple is."""
    moved, by = f.p.source.target("breast/nipple-point-decr")
    share = np.linalg.norm(by, axis=1)
    return share @ f.m[f.p.lookup[moved]] / share.sum()


def nipples(f):
    tip = nipple(f)
    f.v += f.soft * (0.0020 * smoothstep(0.012, 0.004, np.linalg.norm(f.m - tip, axis=1)))[:, None]
    f.measure()


def trim(f):
    """The outline of the trunk once all of its muscles are there."""
    f.outline([(1.08, 0.178), (1.14, 0.165), (1.18, 0.159), (1.22, 0.156), (1.26, 0.158), (1.30, 0.169), (1.34, 0.187), (1.38, 0.203), (1.42, 0.215), (1.46, 0.221), (1.50, 0.222), (1.54, 0.220)])


def finish(f):
    """Lays on what is told, rounds off the pit of the neck and the folds before and behind the armpit, and gives the trunk its outline."""
    f.lay(8)
    f.bridge((0.000, 1.655, 0.095), (0.000, 1.700, 0.085), 0.012, 0.040, 60)
    f.bridge((0.205, 1.560, -0.095), (0.215, 1.510, -0.090), 0.020, 0.048, 80)
    f.bridge((0.160, 1.692, -0.020), (0.250, 1.668, -0.010), 0.022, 0.060, 60)
    f.bridge(f.m[f.place(("front", 0.0, 1.222))], f.m[f.place(("front", 0.0, 1.100))], 0.012, 0.030, 80)
    f.bridge((0.200, 1.470, 0.075), (0.212, 1.500, 0.090), 0.006, 0.028, 40)
    f.bridge((0.166, 1.592, 0.130), (0.184, 1.548, 0.135), 0.010, 0.032, 50)
    f.bridge((0.158, 1.640, 0.110), (0.198, 1.520, 0.125), 0.008, 0.026, 30)
    f.bridge((0.172, 1.336, 0.012), (0.152, 1.312, -0.018), 0.016, 0.046, 60)
    trim(f)


def neck(f):
    # From behind the ear to the pit of the neck.
    f.belly([(0.074, 1.835, 0.005), (0.074, 1.760, 0.045), (0.046, 1.705, 0.086), (0.018, 1.655, 0.096)], (0.014, 0.022, 0.020, 0.013), (0.002, 0.006, 0.005, 0.001), where=f.share("Neck", "UpperChest", "Shoulder"), k=0.008)


def shoulders(f):
    # One great ball of three heads with a round lower edge. The one in front lies over the edge of the chest.
    f.belly([("front", 0.160, 1.672), ("UpperArm", 22, 0.00), ("UpperArm", 26, 0.25), ("UpperArm", 44, 0.50)], (0.026, 0.046, 0.054, 0.040), (0.002, 0.014, 0.021, 0.014), power=0.75, k=0.014, sides=(1.0, 1.40))
    f.belly([("UpperArm", 95, -0.14), ("UpperArm", 90, 0.06), ("UpperArm", 86, 0.28), ("UpperArm", 82, 0.44)], (0.038, 0.060, 0.060, 0.046), (0.006, 0.024, 0.033, 0.024), power=0.80, k=0.008)
    f.belly([("back", 0.176, 1.646), ("UpperArm", 150, 0.05), ("UpperArm", 130, 0.26), ("UpperArm", 112, 0.44)], (0.030, 0.056, 0.056, 0.042), (0.008, 0.030, 0.032, 0.021), power=0.80, k=0.006, sides=(1.35, 1.0))
    f.pad(("UpperArm", 112, -0.10), (0.052, 0.050), 0.010, square=2, power=0.9, k=0.012)


def upper_arms(f):
    # The one in front comes out from below chest and shoulder.
    f.belly([("UpperArm", -4, 0.08), ("UpperArm", -5, 0.38), ("UpperArm", -1, 0.68), ("UpperArm", 4, 1.02)], (0.030, 0.042, 0.050, 0.049, 0.024), (0.003, 0.012, 0.027, 0.029, 0.007), power=0.85, k=0.008)
    f.belly([("UpperArm", 66, 0.44), ("UpperArm", 58, 0.72), ("UpperArm", 42, 0.98)], (0.010, 0.022, 0.012), (0.004, 0.016, 0.005), power=0.85, k=0.004)
    f.belly([("UpperArm", 122, 0.14), ("UpperArm", 111, 0.40), ("UpperArm", 118, 0.64), ("UpperArm", 146, 0.86)], (0.018, 0.041, 0.037, 0.012), (0.006, 0.026, 0.022, 0.003), power=0.8, k=0.005)
    f.belly([("UpperArm", -160, 0.26), ("UpperArm", -166, 0.46), ("UpperArm", -172, 0.64), ("UpperArm", 178, 0.88)], (0.026, 0.044, 0.044, 0.014), (0.003, 0.021, 0.023, 0.003), power=0.8, k=0.005)
    f.belly([("UpperArm", -98, 0.46), ("UpperArm", -112, 0.74), ("UpperArm", -132, 0.97)], (0.012, 0.024, 0.012), (0.002, 0.012, 0.002), power=0.9, k=0.004)


def lower_arms(f):
    f.belly([("UpperArm", 66, 0.76), ("LowerArm", 52, 0.04), ("LowerArm", 32, 0.28), ("LowerArm", 14, 0.55), ("LowerArm", 6, 0.88)], (0.012, 0.032, 0.034, 0.018, 0.007), (0.003, 0.021, 0.019, 0.008, 0.002), power=0.85, k=0.004)
    f.belly([("LowerArm", 92, -0.02), ("LowerArm", 84, 0.22), ("LowerArm", 80, 0.50), ("LowerArm", 76, 0.84)], (0.012, 0.030, 0.023, 0.008), (0.003, 0.016, 0.011, 0.002), power=0.85, k=0.004)
    f.belly([("LowerArm", 136, 0.00), ("LowerArm", 130, 0.28), ("LowerArm", 118, 0.66)], (0.012, 0.027, 0.012), (0.003, 0.013, 0.003), power=0.85, k=0.004)
    f.belly([("LowerArm", -26, 0.00), ("LowerArm", -38, 0.24), ("LowerArm", -42, 0.52), ("LowerArm", -38, 0.88)], (0.012, 0.034, 0.024, 0.008), (0.003, 0.018, 0.011, 0.002), power=0.85, k=0.004)
    f.belly([("LowerArm", -98, 0.00), ("LowerArm", -104, 0.28), ("LowerArm", -98, 0.62), ("LowerArm", -90, 0.92)], (0.012, 0.032, 0.019, 0.007), (0.003, 0.015, 0.008, 0.002), power=0.85, k=0.004)
    f.belly([("LowerArm", -158, 0.02), ("LowerArm", -160, 0.30), ("LowerArm", -150, 0.66)], (0.010, 0.026, 0.012), (0.002, 0.011, 0.003), power=0.85, k=0.004)
    f.soften(6)


def thighs(f):
    # Inside and behind.
    f.belly([("UpperLeg", -84, 0.02), ("UpperLeg", -94, 0.24), ("UpperLeg", -102, 0.60)], (0.044, 0.078, 0.066, 0.030), (0.006, 0.026, 0.022, 0.004), power=0.9, k=0.006)
    f.belly([("UpperLeg", 150, 0.12), ("UpperLeg", 142, 0.48), ("UpperLeg", 122, 0.97)], (0.034, 0.060, 0.018), (0.006, 0.024, 0.008), power=0.8, k=0.006)
    f.belly([("UpperLeg", -160, 0.14), ("UpperLeg", -164, 0.48), ("UpperLeg", -144, 0.98)], (0.034, 0.058, 0.018), (0.006, 0.021, 0.008), power=0.8, k=0.006)
    # The narrow one that winds from the hip across the thigh to the inside of the knee.
    f.belly([("UpperLeg", 34, 0.02), ("UpperLeg", -12, 0.20), ("UpperLeg", -60, 0.44), ("UpperLeg", -94, 0.72), ("UpperLeg", -98, 0.96)], (0.014, 0.022, 0.024, 0.021, 0.014), (0.004, 0.010, 0.011, 0.010, 0.005), power=0.9, k=0.006)
    # The long one in front runs out in a tip well above the knee. Below it the great sweep on the outer side and the drop inside come together, the drop ending lower, and both end in round edges.
    f.belly([("UpperLeg", 14, 0.02), ("UpperLeg", 10, 0.26), ("UpperLeg", 6, 0.46), ("UpperLeg", -2, 0.68)], (0.028, 0.050, 0.050, 0.036, 0.010), (0.008, 0.032, 0.037, 0.028, 0.006), power=0.75, k=0.008)
    f.belly([("UpperLeg", 86, 0.06), ("UpperLeg", 72, 0.32), ("UpperLeg", 52, 0.60), ("UpperLeg", 31, 0.84)], (0.036, 0.070, 0.074, 0.062, 0.038), (0.006, 0.034, 0.043, 0.041, 0.027), power=0.70, k=0.016)
    f.belly([("UpperLeg", -34, 0.34), ("UpperLeg", -41, 0.58), ("UpperLeg", -48, 0.77), ("UpperLeg", -48, 0.89)], (0.012, 0.032, 0.044, 0.048, 0.041), (0.004, 0.024, 0.036, 0.040, 0.030), power=0.70, k=0.002)
    # The cap of the knee and the sinew that comes down to it between the two, the heads of the bones beside it and the head of the shin below.
    f.belly([("UpperLeg", 2, 0.74), ("UpperLeg", 2, 0.90), ("LowerLeg", 2, 0.02)], (0.014, 0.024, 0.030), (0.006, 0.013, 0.014), power=0.8, k=0.004)
    f.pad(("UpperLeg", 2, 0.985), (0.038, 0.056), 0.022, square=2.6, power=0.60, k=0.003)
    f.pad(("LowerLeg", -50, 0.030), (0.034, 0.040), 0.013, square=2, power=0.80, k=0.003)
    f.pad(("LowerLeg", 46, 0.030), (0.030, 0.040), 0.011, square=2, power=0.80, k=0.003)
    f.pad(("LowerLeg", 0, 0.150), (0.024, 0.040), 0.009, square=2, power=0.9, k=0.004)
    f.soften(30)
    # Between the long one and the drop a line runs from the inside of the hip down to the middle. Any narrower or deeper, it would be a cut.
    f.furrow([("UpperLeg", -48, 0.10), ("UpperLeg", -36, 0.28), ("UpperLeg", -21, 0.48), ("UpperLeg", -12, 0.72)], (0.018, 0.026, 0.026, 0.018), (0.0010, 0.0048, 0.0052, 0.0020), power=1.7)
    # The drop has a clear round end, and so has the knee.
    f.furrow([("UpperLeg", -10, 0.78), ("UpperLeg", -20, 0.92), ("UpperLeg", -46, 0.99), ("UpperLeg", -78, 0.94)], (0.008, 0.013, 0.014, 0.010), (0.0006, 0.0034, 0.0038, 0.0008), power=1.4)
    f.furrow([("UpperLeg", 20, 0.86), ("UpperLeg", 34, 0.95), ("LowerLeg", 34, 0.03), ("LowerLeg", 18, 0.13)], (0.008, 0.013, 0.013, 0.008), (0.0006, 0.0030, 0.0030, 0.0006), power=1.4)


def shins(f):
    f.belly([("LowerLeg", 146, 0.00), ("LowerLeg", 136, 0.22), ("LowerLeg", 148, 0.45)], (0.022, 0.048, 0.024), (0.006, 0.024, 0.006), power=0.8, k=0.005)
    f.belly([("LowerLeg", -156, 0.00), ("LowerLeg", -142, 0.25), ("LowerLeg", -158, 0.50)], (0.022, 0.050, 0.026), (0.006, 0.026, 0.007), power=0.8, k=0.005)
    f.belly([("LowerLeg", 38, 0.06), ("LowerLeg", 30, 0.30), ("LowerLeg", 12, 0.72)], (0.014, 0.028, 0.012), (0.003, 0.012, 0.003), power=0.85, k=0.005)


def face(f):
    """What makes a face hard: a ledge over the eyes, planes on the cheekbones, hollow cheeks before strong jaws, and the folds of somebody who has seen a lot."""
    skin = f.share("Head")
    # The brow: a low straight edge over each eye, from which the forehead runs up smoothly. Between them it runs down into the nose without an edge, or both brows would become one line.
    f.plate([("face", -0.30, 0.20), ("face", 0.30, 0.34), ("face", 0.72, 0.39), ("face", 1.25, 0.40), ("face", 1.75, 0.45), ("face", 2.15, 0.60), ("face", 2.15, 1.00), ("face", 1.30, 1.75), ("face", -0.30, 1.75)], (-0.020, 0.010, 0.008, 0.010, 0.018, -0.026, -0.036, -0.040, -0.001), 0.0036, where=skin)
    # The cheekbones, broad and without an edge, which run back to the ears.
    f.plate([("face", 0.85, -1.05), ("face", 1.45, -1.25), ("side", -0.90, -1.00), ("side", -2.00, -0.75), ("side", -2.00, -0.10), ("side", -0.80, -0.10), ("face", 1.40, -0.32), ("face", 0.85, -0.55)],
            (0.020, 0.022, 0.022, -0.022, -0.022, -0.026, -0.026, -0.020), 0.0016, where=skin, facing=-0.3)
    # The jaw muscle, and the jaw down to a heavy round chin.
    f.plate([("side", -0.80, -2.85), ("side", -1.95, -2.35), ("side", -2.00, -1.05), ("side", -0.95, -1.10)], (0.014, 0.014, -0.022, -0.026), 0.0072, where=skin)
    f.plate([("face", 0.30, -3.55), ("side", -0.60, -3.05), ("side", -1.60, -2.60), ("side", -1.40, -2.10), ("face", 1.20, -2.60), ("face", 0.40, -2.95)], (0.010, 0.010, -0.016, -0.026, -0.026, -0.016), 0.0020, where=skin, facing=-0.3)
    f.lay(14)
    # The chin is a round ball below a fold under the lip.
    f.furrow([("face", 0.98, -2.72), ("face", 0.66, -2.66), ("face", 0.34, -2.49), ("face", 0.0, -2.44)], (0.006, 0.010, 0.010, 0.010), (0.0002, 0.0020, 0.0028, 0.0032), where=skin, power=1.8)
    f.lump(("face", 0.0, -3.02), (0.027, 0.016, 0.022), 0.0046, skin)
    f.lay(8)
    f.furrow([("side", -2.05, -2.60), ("side", -1.10, -3.30), ("side", -0.20, -3.75)], (0.008, 0.013, 0.008), (0.0008, 0.0030, 0.0010), where=f.share("Head", "Neck"))
    f.furrow([("face", 0.52, -1.35), ("face", 0.82, -1.78), ("face", 1.02, -2.25), ("face", 1.02, -2.60)], (0.005, 0.009, 0.009, 0.006), (0.0006, 0.0021, 0.0019, 0.0004), where=skin)
    f.furrow([("face", 0.36, 0.10), ("face", 0.30, 0.42), ("face", 0.33, 0.78)], (0.004, 0.006, 0.005), (0.0004, 0.0014, 0.0002), where=skin)
    # The corners of the mouth hang.
    f.lump(("face", 0.86, -2.22), (0.013, 0.010, 0.022), 0.0022, skin, toward=(0.0, -1.0, 0.0))
    # The hollow of the cheek slopes from below the cheekbone down to the corner of the mouth.
    f.furrow([("side", -0.95, -1.45), ("face", 1.42, -1.72), ("face", 1.22, -2.10), ("face", 1.06, -2.50)], (0.016, 0.028, 0.026, 0.016), (0.0002, 0.0022, 0.0020, 0.0004), where=skin, power=2.0)
    f.lump(("side", -0.80, 0.80), (0.020, 0.016, 0.016), -0.0018, skin)
    f.lay(8)
    # The forehead is one surface, nothing breaks the line of the nose, and the lip below it has no notch.
    for upper, lower in ((2.30, 1.40), (1.40, 0.60), (0.60, -0.10)):
        f.bridge(f.m[f.place(("face", 0.0, upper))], f.m[f.place(("face", 0.0, lower))], 0.005, 0.015, 160)
    f.bridge(f.m[f.place(("face", 0.0, -0.20))], f.m[f.place(("face", 0.0, -0.75))], 0.013, 0.021, 48)
    f.bridge(f.m[f.place(("face", 0.0, -1.68))], f.m[f.place(("face", 0.0, -1.92))], 0.003, 0.009, 100)


def strong(f):
    """All of it."""
    masses(f)
    f.finer()
    for part in (back, belly, chest, neck, upper_arms, lower_arms, shoulders, shins, thighs):
        part(f)
    finish(f)
    nipples(f)
    face(f)
