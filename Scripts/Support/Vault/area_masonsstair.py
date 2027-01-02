"""The masons' stair: the tunnel behind the wooden door, their workshop and the shaft with its stages, up to z -269."""
from masons_kit import *
from masons_way import rock, solids

NAME = "MasonsStair"
Y = -35.0
# The unfinished statue: scale and place of the kneeling smith, who looks toward -X.
FIGURE = 0.44
FIRST_SETS = [5.2, 9.0, 13.0, 17.2, 21.4]
FIRST_TORCHES = {1: 1, 4: -1}
UPPER_SETS = [4.2, 8.2, 12.4, 16.6, 20.8, 25.0, 29.0]
UPPER_TORCHES = {1: 1, 5: -1}
WALL_TORCHES = [(68.0, -31.6, -328.1, 0), (82.0, -30.6, -299.5, -90), (70.0, -20.4, -299.6, 90), (77.4, -9.0, -297.0, 180)]
BRAZIERS = [(77.4, Y, -326.9), (77.6, Y, -314.9), (71.4, Y, -299.2)]
PROPS = [  # what stands in the workshop: middle x, z, half sizes, height
    (65.0, -326.8, 1.1, 0.7, 1.4), (70.8, -327.9, 1.3, 0.6, 1.0), (68.6, -314.2, 1.7, 0.7, 1.5), (78.0, -317.6, 0.8, 0.8, 1.3), (64.3, -318.8, 0.8, 0.9, 1.4)]


def layout(a):
    solids(a, "stair")
    # The wall around the door.
    x, z = door(DOOR_R)
    for s0, s1, y0, y1 in ((-4.2, -DOOR_WIDTH / 2, -37.2, -30.4), (DOOR_WIDTH / 2, 4.2, -37.2, -30.4), (-DOOR_WIDTH / 2, DOOR_WIDTH / 2, -36.0 + DOOR_HIGH, -30.4)):
        a.solid("Walls", prism([door(DOOR_R - 0.4, s0), door(DOOR_R - 0.4, s1), door(DOOR_R, s1), door(DOOR_R, s0)], y1, y0))
    a.solid("Floor", prism([door(21.0, -2.6), door(21.0, 2.6), door(25.0, 2.6), door(25.0, -2.6)], -36.0, -37.2))
    for x, z, hx, hz, h in PROPS:
        a.solid_box("Props", x - hx, x + hx, Y - 0.2, Y + h, z - hz, z + hz)
    a.solid_box("Props", 74.6, 75.4, Y - 0.2, Y + 6.0, -326.1, -325.3)
    a.solid("Statue", box(77.8, 83.5, Y - 0.2, Y + 1.5, -324.2, -317.8), prism(ngon(80.6, -321.0, 2.1), Y + 7.0, Y + 1.5))
    for x, y, z in BRAZIERS:
        a.solid("Props", prism(ngon(x, z, 0.45), y + 1.2, y - 0.1))
    for n, x, y, z, hx, hz in SHAFT_ROUTE:
        low = Y - 0.3 if "block" in n else y - 1.4 if "ledge" in n else y - 0.42
        a.solid_box("Route", x - hx, x + hx, low, y, z - hz, z + (hz + 0.6 if "ledge" in n else hz))
    with a.at("After"):
        _, first = sets_along(FIRST, 4.6, 4.7, FIRST_SETS, 100, torches=FIRST_TORCHES)
        _, upper = sets_along(UPPER, 5.0, 4.6, UPPER_SETS, 300, torches=UPPER_TORCHES)
        a.marks("Torch", first + [t[:3] for t in WALL_TORCHES] + [p for p in upper if p[2] < SEAM_Z], 61)
        a.marks("Brazier", [(x, y + 1.3, z) for x, y, z in BRAZIERS], 61)
        a.marks("Fall", [(43.6, -31.7, -315.6), (50.0, -31.2, -322.6), (60.5, -30.8, -323.6), (68.0, -27.2, -318.0), (74.0, -27.2, -323.5), (75.0, -7.2, -304.5), (73.0, -7.2, -300.0), (79.0, -7.2, -306.0), (71.4, -7.0, -290.5), (67.6, -7.0, -279.0)], 61)


def door_wall(a):
    """Dressed stone around the door that nobody was meant to find."""
    x, z = door(DOOR_R)
    a.add("MasonFloor", prism([door(20.1, -3.4), door(20.1, 3.4), door(23.6, 3.4), door(23.6, -3.4)], -36.012, -36.3))
    # Dark stone over the joint between the rock and the top of the wall, or the sky shows in it.
    a.add("Rock", prism([door(21.5, -3.6), door(21.5, 3.6), door(23.0, 3.6), door(23.0, -3.6)], -29.9, -30.1))
    put = (x, -36.0, z, 180.0 - DOOR_ANGLE)
    hole = Hole(0, DOOR_WIDTH, DOOR_JAMB, 0, True, 0.24, DOOR_HIGH - DOOR_JAMB)
    a.put(rough(wall(-3.6, 3.6, 0.0, 6.2, 900, 0.62, (0.7, 1.4), holes=[hole], rough=0.06, depth=0.22)), *put)
    a.put(rough([("WallBlocks", arch(DOOR_WIDTH + 0.02, DOOR_JAMB, 0.42, 0.34, 0, 901, out=0.10, rise=DOOR_HIGH - DOOR_JAMB + 0.01))]), *put)
    a.put([("MasonBlocks", stone(-1.52, 1.52, -0.3, 0.004, -0.42, 0.30, 0.03, 0, 904))], *put)
    a.put(turned(pick(), 1.95, 0.02, 0.75, 62, 0, 0), *put)
    a.add(*chips(40.0, 46.5, -318, -311.5, -36.0, 26, 903))


def statue(a):
    """A fifth kneeling figure that never got out of its block: finished above, raw rock below and behind."""
    from vault_sculpt import kneeling
    parts = [(m, g.move(-17.4, 0, 128.0)) for m, g in kneeling("Smith", 17.0, -128.0, 1)]
    lo = min(g.v[:, 1].min() for _, g in parts)
    hi = max(g.v[:, 1].max() for _, g in parts)
    s = 7.3 / (hi - lo)
    a.put([(m, g.move(0, -lo, 0).scale(s).move(80.9, Y + 0.25, -321.0)) for m, g in parts])
    r = rng(70)
    # The rest of the block, still raw: a base, and steps of stone behind the figure where the cut has stopped.
    raw = [((80.4, Y + 0.45, -321.0), (5.6, 1.9, 6.8)), ((82.6, Y + 2.2, -322.6), (2.8, 3.6, 3.4)), ((82.7, Y + 1.8, -318.9), (2.6, 3.2, 3.0)), ((79.0, Y + 1.35, -323.3), (2.6, 1.7, 2.0)), ((83.0, Y + 4.4, -321.0), (1.8, 3.4, 3.4)), ((78.9, Y + 1.0, -318.5), (2.2, 1.5, 1.7))]
    for i, (p, size) in enumerate(raw):
        a.add("Hewn", fragment(*size, seed=71 + i, cuts=3, chamfer=0.16, smooth=24).rot(r.uniform(-8, 8)).move(*p))
    # A stage around it, for whoever was working on its face.
    for z in (-324.6, -317.4):
        for x in (77.9, 81.6):
            a.add("Wood", pole((x, Y - 0.1, z), (x + 0.05, Y + 7.6, z), 0.10, int(x * 7 + z)))
        a.add("Wood", pole((77.2, Y + 4.15, z), (83.2, Y + 4.15, z), 0.085, int(z) + 3), pole((77.2, Y + 6.35, z), (83.2, Y + 6.35, z), 0.08, int(z) + 4), pole((78.0, Y + 0.3, z), (81.5, Y + 4.0, z), 0.07, int(z) + 5))
        for x in (77.95, 81.6):
            for y in (4.15, 6.35):
                a.add("Rope", wrap((x + 0.03, Y + y, z), (0, 1, 0), 0.13, 3))
    a.add(*boards(77.5, 78.35, -325.0, -317.0, Y + 4.33, 0.07, 80, "z"))
    a.add(*ladder((76.7, Y, -324.75), (77.55, Y + 4.7, -324.75), 0.5, 81))


def workshop(a):
    a.put(crane(75.0, Y, -325.7, 158, 6.0, 4.6, 200))
    a.put(half_cut(65.0, Y, -326.8, 1.55, 12, 210))
    a.put(bench(70.8, Y, -327.9, 0, 220, 2.5))
    a.put(stack(68.6, Y, -314.2, 0, 230, 2, 3))
    a.put(half_cut(78.0, Y, -317.6, 1.25, -70, 240))
    a.put(sledge(64.3, Y, -318.8, 8, 0, 250, True))
    for i, (x, z) in enumerate(((72.6, -328.0), (66.6, -327.6), (77.3, -316.0), (64.0, -316.9))):
        a.put(basket(x, Y, z, 260 + i))
    a.put(turned(pick(), 66.9, Y + 0.01, -325.9, 40) + turned(mallet(), 66.2, Y, -325.4, 100) + turned(pick(), 76.2, Y + 0.02, -318.6, 200))
    a.add("Wood", beam((63.6, Y + 0.2, -323.0 + 1.6), (63.0, Y + 3.6, -320.4), 0.2, 0.22, 270), beam((63.8, Y + 0.2, -320.6), (63.1, Y + 3.9, -320.0), 0.18, 0.2, 271))
    # the tie beams under the roof, with ropes
    for i, z in enumerate((-324.4, -317.4)):
        a.add("Wood", beam((61.6, Y + 7.15, z), (78.6, Y + 7.3, z), 0.40, 0.44, 280 + i))
        for x in (64.6, 76.4):
            a.add("Wood", beam((x - 2.0 * np.sign(x - 70), Y + 7.0, z), (x + 1.4 * np.sign(x - 70), Y + 5.0, z), 0.24, 0.26, 285 + i + int(x)))
    a.put(pulley(69.4, Y + 6.95, -317.4, 90, 1.2))
    a.add("Rope", rope((69.4, Y + 6.5, -317.2), (69.1, Y + 1.5, -314.6), 0.0, 0.034), rope((69.4, Y + 6.5, -317.6), (71.5, Y + 6.9, -324.4), 0.9, 0.034, 10))
    a.put(corbel_timber(63.6, Y + 5.2, -325.2, 90, 290))
    keep = lambda x, z: abs(x - 70) < 1.4 and abs(z + 321) < 1.4
    a.add(*chips(63.8, 77.5, -328.2, -314, Y, 150, 291, (0.05, 0.20), keep))
    a.add("Rubble", mound(63.0, 67.4, -328.8, -325.2, Y, 0.42, 292, 12), mound(76.0, 81.0, -325.6, -316.2, Y, 0.40, 293, 14))


def shaft(a):
    kinds = {
        "First stage (grab)": dict(walls="E", along="x", reach=1.1), "Corner stage": dict(walls="ES", along="x", reach=1.2), "South stage": dict(walls="S", along="z", reach=1.2),
        "South west stage (grab)": dict(walls="WS", along="x", reach=1.0), "West stage": dict(walls="W", along="x", reach=1.0), "Hanging stage": dict(hang=-8.1),
        "North stage (grab)": dict(walls="N", along="z", reach=1.2), "North west stage": dict(walls="NW", along="z", reach=1.2), "High west stage (grab)": dict(walls="W", along="x", reach=1.0), "Hoist stage": dict(hang=-8.1)}
    for i, (n, x, y, z, hx, hz) in enumerate(SHAFT_ROUTE):
        if n in kinds:
            a.put(stage(x, y, z, hx, hz, 400 + 60 * i, **kinds[n]))
    n, x, y, z, hx, hz = SHAFT_ROUTE[0]
    cs = [corners_of(-hx, hx, 0.90, y - Y, -hz, hz), corners_of(-hx + 0.05, 0.1, -0.1, 0.89, -hz + 0.05, hz - 0.03), corners_of(0.12, hx - 0.03, -0.1, 0.89, -hz + 0.08, hz - 0.06)]
    a.add("MasonBlocks", hexas(np.array(cs), 0.08, 401).move(x, Y, z))
    # The ledge at the top: rock with a sill of timber.
    n, x, y, z, hx, hz = SHAFT_ROUTE[-1]
    a.add("Hewn", fragment(2 * hx + 1.6, 1.5, 2 * hz + 1.4, 402, 1, 0.10, smooth=24).move(x - 0.2, y - 0.83, z + 0.75))
    a.add("Wood", beam((x - hx, y - 0.16, z - hz + 0.15), (x + hx, y - 0.16, z - hz + 0.15), 0.30, 0.32, 403))
    a.add(*boards(x - hx, x + hx, z - hz + 0.3, z + hz + 0.8, y + 0.004, 0.06, 404, "z"))
    # Standards along the walls, from the floor to the roof, and the beams of the hoist high up.
    X, _, Z = SHAFT[:3]
    for i, (u, w, top) in enumerate(((6.0, -1.2, 27.0), (6.0, 2.9, 27.5), (2.4, 6.0, 26.0), (-3.2, 6.05, 19.5), (-6.0, 6.0, 20.5), (-6.05, 2.0, 27.0), (-6.05, -2.4, 27.0), (-5.9, -6.0, 26.5), (-1.9, -6.05, 27.5), (3.1, -6.05, 26.5))):
        a.add("Wood", pole((X + u, Y - 0.2, Z + w), (X + u, Y + top, Z + w), 0.12, 420 + i))
        for k, h in enumerate(np.arange(3.0, top - 1.0, 5.2)):
            a.add("Wood", stone(-0.10, 0.10, -0.10, 0.10, -0.8, 0.5, 0.02, 0, 430 + i, uv="plain", scale=1.6).rot(math.degrees(math.atan2(-u, -w))).move(X + u, Y + h, Z + w))
            a.add("Rope", wrap((X + u, Y + h, Z + w), (0, 1, 0), 0.14, 3))
    # Ledgers and braces that tie them together.
    for i, (u0, w0, u1, w1, h, up) in enumerate(((6.0, -1.2, 6.0, 2.9, 11.6, 0), (6.0, -1.2, 6.0, 2.9, 17.0, 4.4), (6.0, 2.9, 2.4, 6.0, 16.4, 0), (2.4, 6.0, -3.2, 6.05, 14.6, 0), (2.4, 6.0, -3.2, 6.05, 5.0, 4.2), (-6.05, 2.0, -6.05, -2.4, 6.4, 0),
                                                  (-6.05, 2.0, -6.05, -2.4, 16.2, 3.6), (-6.05, -2.4, -5.9, -6.0, 11.0, 0), (-5.9, -6.0, -1.9, -6.05, 9.0, 4.0), (-1.9, -6.05, 3.1, -6.05, 8.4, 0), (-1.9, -6.05, 3.1, -6.05, 19.6, 0), (3.1, -6.05, 6.0, -1.2, 20.5, 0),
                                                  (-6.0, 6.0, -6.05, 2.0, 5.6, 0), (3.1, -6.05, -1.9, -6.05, 10.4, 4.4))):
        d = np.array([u1 - u0, w1 - w0]) / np.hypot(u1 - u0, w1 - w0) * 0.45
        a.add("Wood", pole((X + u0 - d[0], Y + h, Z + w0 - d[1]), (X + u1 + d[0], Y + h + up, Z + w1 + d[1]), 0.085, 480 + i))
    for i, (p, q) in enumerate((((-7.4, -0.3), (7.4, -0.3)), ((-7.4, 1.2), (7.4, 1.2)))):
        a.add("Wood", beam((X + p[0], -7.85, Z + p[1]), (X + q[0], -7.85, Z + q[1]), 0.36, 0.42, 440 + i))
    for x, z in ((X + 1.6, Z - 0.3), (X + 0.2, Z + 1.0)):
        a.put(pulley(x, -8.0, z, 0, 1.4))
    a.add("Rope", rope((X + 1.75, -8.5, Z - 0.3), (X + 5.9, -13.5, Z - 1.2), 0.5, 0.036, 9), rope((X + 0.4, -8.5, Z + 1.0), (X + 5.9, -11.5, Z + 2.9), 0.7, 0.036, 9))
    a.add("Rope", rope((X - 2.2, -8.0, Z + 1.2), (X - 2.2, -31.5, Z + 1.2), 0.0, 0.034, 12))
    a.put([iron_hook(X - 2.2, -31.45, Z + 1.2, 1.3)])
    a.add(*ladder((X - 4.9, Y, Z - 4.2), (X - 5.75, Y + 6.0, Z - 4.3), 0.5, 450))
    a.add(*ladder((X + 5.5, -28.7, Z + 5.75), (X + 5.6, -24.2, Z + 6.2), 0.5, 451))
    a.put(stack(X - 3.6, Y, Z + 4.6, 5, 460, 2, 2) + half_cut(X - 5.0, Y, Z + 1.6, 1.0, 80, 461) + basket(X - 0.4, Y, Z + 5.3, 462))
    a.put(turned([("MasonBlocks", stone(-0.4, 0.4, 0, 0.5, -0.3, 0.3, 0.04, 0.01, 463))], X + 5.3, -30.2, Z + 1.6, 12))
    a.add(*chips(X - 6, X + 6, Z - 6, Z + 6, Y, 70, 464))
    a.add("Rubble", mound(X - 6.6, X - 2.4, Z + 2.6, Z + 6.6, Y, 0.45, 465, 12))


def build(a):
    rock(a, "stair")
    door_wall(a)
    parts, _ = sets_along(FIRST, 4.6, 4.7, FIRST_SETS, 100, torches=FIRST_TORCHES)
    a.put(parts)
    statue(a)
    workshop(a)
    shaft(a)
    for i, t in enumerate(WALL_TORCHES):
        a.put(wall_torch(*t, 500 + i))
    for i, (x, y, z) in enumerate(BRAZIERS):
        a.put(fire_basket(510 + i), x, y, z)
    parts, _ = sets_along(UPPER, 5.0, 4.6, UPPER_SETS, 300, torches=UPPER_TORCHES)
    a.put(parts)
    for i, way in enumerate(WORKSHOP_SIDES):     # a set at the mouth of every side tunnel, nothing behind it
        p, _ = sets_along(way, 3.2, 3.5, [2.6], 600 + 40 * i, cover=False)
        a.put(p)
    a.add(*chips(65, 74, -297, -270, SHAFT_TOP, 50, 700, free=lambda x, z: abs(x - np.interp(z, [-298, -289, -279, -265], [72.2, 71.2, 67.5, 66.5])) > 2.0))
