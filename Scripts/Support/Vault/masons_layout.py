"""The numbers of the masons' way: from the wooden door of the relic chamber up through the mountain to the opening above the great doors.

Shared by the two areas, the checker and LAYOUT.md. Platforms are (name, x, height, z, half size x, half size z), Godot coordinates.
"""
import math

from vault_layout import RELIC, compass

SEAM_Z = -269.0             # MasonsStair lies north of it, MasonsGallery south
MOUTH_Z = -2.0              # what lies south of it belongs to Outside

# The door in the wall of the chamber: a flat arch 3 wide, jambs 3 high, 3.9 in the middle.
DOOR_ANGLE = 20.0
DOOR_R = 21.6
DOOR_WIDTH, DOOR_JAMB, DOOR_HIGH = 3.0, 3.0, 3.9


def door(r, side=0.0):
    """Place on the line through the door: r from the middle of the chamber, side to the right of somebody who leaves it."""
    x, z = compass(DOOR_ANGLE, r)
    a = math.radians(DOOR_ANGLE)
    return x + side * math.cos(a), z + side * math.sin(a)


# MasonsStair --------------------------------------------------------------------------------------------------------
FIRST = [(*door(20.3)[:1], -36.0, door(20.3)[1]), (door(25.0)[0], -36.0, door(25.0)[1]), (45.6, -35.8, -319.4), (51.5, -35.4, -323.4), (58.5, -35.0, -324.0), (66.0, -35.0, -322.5)]
WORKSHOP = (71.0, -35.0, -321.0, 8.0, 8.0, 8.6)            # middle, half sizes, height
NICHE = (80.0, -35.0, -321.0, 3.2, 4.2, 8.2)               # the unfinished statue stands in it
SHAFT = (76.0, -35.0, -303.0, 6.5, 6.5, 30.5)
SHAFT_WAY = [(74.0, -35.0, -315.0), (74.2, -35.0, -306.0)]
SHAFT_TOP = -11.0
SHAFT_EXIT = 72.2                                          # x of the passage at the top

SHAFT_ROUTE = [(n, SHAFT[0] + u, y, SHAFT[2] + w, hx, hz) for n, u, y, w, hx, hz in (
    ("Great block", 3.9, -33.2, -3.9, 1.7, 1.7),
    ("First stage (grab)", 4.6, -30.2, 0.9, 1.6, 1.6),
    ("Corner stage", 4.4, -28.7, 4.7, 1.6, 1.4),
    ("South stage", -1.3, -27.5, 4.9, 1.5, 1.3),
    ("South west stage (grab)", -4.9, -24.5, 4.6, 1.4, 1.5),
    ("West stage", -4.9, -23.0, 0.2, 1.4, 1.5),
    ("Hanging stage", 1.6, -22.4, -0.3, 1.6, 1.6),
    ("North stage (grab)", 1.2, -19.4, -4.9, 1.7, 1.3),
    ("North west stage", -3.9, -17.9, -4.9, 1.6, 1.3),
    ("High west stage (grab)", -4.9, -14.9, -0.6, 1.4, 1.5),
    ("Hoist stage", 0.2, -14.0, 1.0, 1.5, 1.5),
    ("Upper ledge (grab)", -2.7, SHAFT_TOP, 5.3, 3.3, 1.3))]
UPPER = [(SHAFT_EXIT, SHAFT_TOP, -298.0), (71.2, SHAFT_TOP, -289.0), (67.5, SHAFT_TOP, -279.0), (66.5, SHAFT_TOP, -265.0)]
# Dark side tunnels out of which the enemy comes; the last point is where they wait.
WORKSHOP_SIDES = [
    [(66.0, -35.0, -327.0), (64.6, -35.0, -333.0), (58.5, -35.0, -335.5)],
    [(75.0, -35.0, -327.0), (76.0, -35.0, -333.5), (82.5, -35.0, -336.5)],
    [(65.0, -35.0, -315.0), (62.0, -35.0, -311.0), (64.0, -35.0, -305.5)],
]

# MasonsGallery ------------------------------------------------------------------------------------------------------
SLEDGE = [(66.5, -11.0, -265.0), (68.6, -6.6, -249.5), (66.4, -2.0, -234.5), (66.0, -2.0, -229.7)]
CHASM = (66.0, -33.0, -217.6, 9.0, 11.9, 41.0)
CHASM_NORTH, CHASM_SOUTH = -229.5, -205.7
CHASM_SOUTH_Y = 0.2
CHASM_ROUTE = [
    ("Chasm, north edge", 66.0, -2.0, CHASM_NORTH - 1.0, 2.0, 1.0),
    ("Crumble_81", 66.0, -2.0, -225.4, 1.5, 1.5),
    ("Crumble_82", 67.3, -2.0, -221.5, 1.5, 1.5),
    ("Rock needle", 66.5, -1.0, -215.7, 1.7, 1.7),
    ("Crumble_83", 65.2, -1.0, -210.2, 1.5, 1.5),
    ("Chasm, south edge", 66.0, CHASM_SOUTH_Y, CHASM_SOUTH + 1.0, 2.0, 1.0),
]
GUARD_X, GUARD_Y = 66.0, 0.2
GUARD = (-202.0, -176.0)                                   # the lined corridor of the founder, from north to south
GUARD_BLADES_Z = (-196.0, -189.5)
GUARD_DARTS_Z = -182.5
GUARD_WIDTH, GUARD_SPRING, GUARD_RISE = 5.0, 3.9, 2.25
STEPS = [(66.0, GUARD_Y, -172.0), (68.0, 6.0, -159.6), (68.0, 6.0, -153.0)]
CAVERN = (68.0, 6.0, -137.5, 11.5, 17.0, 13.5)             # floor is the height of the bridge and the shelf
CAVERN_PIT = (-152.8, -137.5, -18.0)                       # from, to, bottom
BRIDGE_X, BRIDGE_HALF = 68.0, 1.9
SHELF = (57.0, 79.0, -137.5, -121.0)
CAVERN_SIDES = [
    [(77.0, 6.0, -132.0), (83.0, 6.0, -133.0), (87.0, 6.0, -128.0)],
    [(77.0, 6.0, -123.5), (82.5, 6.0, -121.5), (83.0, 6.0, -114.5)],
    [(58.5, 6.0, -126.0), (54.3, 6.0, -124.5), (53.6, 6.0, -117.5)],
]
QUARRY_WAY = [(66.0, 6.0, -123.0), (65.0, 6.0, -114.0)]
QUARRY = (64.0, 6.0, -106.5, 7.5, 10.0, 15.0)
BENCHES = [("Quarry floor", 64.0, 6.0, -113.5, 7.4, 2.5), ("Bench 1 (grab)", 64.0, 9.0, -108.5, 7.4, 2.5), ("Bench 2 (grab)", 64.0, 12.0, -103.5, 7.4, 2.5), ("Bench 3 (grab)", 64.0, 15.0, -98.8, 7.4, 2.2)]
WEST = [(60.0, 15.0, -99.0), (54.0, 15.0, -92.5), (46.0, 15.5, -85.0), (42.0, 15.5, -81.0)]
HALL = (36.0, 15.5, -78.0, 11.5, 8.0, 6.2)                 # where they left pillars of rock standing
HALL_PILLARS = [(41.5, -74.6), (39.2, -83.0), (32.2, -81.0), (31.0, -72.6)]
HALL_PILLAR_HALF = 1.25
LAST_WAY = [(27.0, 15.5, -74.0), (20.0, 16.0, -68.5), (10.0, 16.6, -58.0), (3.0, 17.0, -50.5), (0.0, 17.0, -48.0)]
BARRIERS = [(1, 0.55, 1.1), (2, 0.45, 1.15)]               # rows of blocks to leap over: piece of LAST_WAY, share of it, height
RUN = [(0.0, 17.0, -49.0), (0.0, 17.0, -47.0), (0.0, 29.0, -13.0)]
LOFT = (0.0, 29.0, -8.6, 3.5, 4.0, 5.0)                    # the chamber behind the opening
MOUTH = [(0.0, 29.0, -6.0), (0.0, 29.0, 2.5)]
MOUTH_WIDTH, MOUTH_HIGH = 4.5, 4.0
SILL = (2.1, -0.6, 1.6)                                    # half width, from, to
# Hoisting holes up to the day: x, z, half size, where they leave the roof, how high they go.
CHIMNEYS = [(69.4, -103.4, 1.3, 19.0, 9.0), (35.6, -77.2, 1.2, 20.4, 7.5)]


def at(points, i, share, further=0.0):
    """Place on a way: piece i, a share of it, and some meters further on."""
    a, b = points[i], points[i + 1]
    share += further / math.hypot(b[0] - a[0], b[2] - a[2])
    return tuple(p + (q - p) * share for p, q in zip(a, b))
