"""The numbers of the Founder's Vault: what every area script, the checker and LAYOUT.md share.

Platforms are (name, x, height, z, half size x, half size z, how it is reached). Godot coordinates.
"""
import math

# Outside ------------------------------------------------------------------------------------------------------------
CAMP = (-18.0, -8.0, 62.0)
CAMP_RADIUS = 12.0
# Center line of the mountain path from the top of the broad steps to the rim of the camp: x, y, z.
PATH = [(0.0, -1.6, 28.4), (2.2, -2.2, 33.0), (4.6, -3.1, 38.0), (4.4, -4.2, 43.5), (0.8, -5.3, 48.5), (-3.6, -6.6, 52.8), (-8.4, -8.0, 56.0)]
PATH_HALF = 2.3
STEPS_HALF = 6.0            # the broad steps at the edge of the forecourt
DOOR_Z = -0.6               # the plane of the great doors, in the middle of the 1.2 m thick facade

# Gatehall -----------------------------------------------------------------------------------------------------------
GATE_COLUMNS = [(sx * 4.5, z) for z in (-5.5, -11.0, -16.5) for sx in (-1, 1)]

# Hall of Carvings ---------------------------------------------------------------------------------------------------
HALL_PILLARS_Z = (-39.25, -46.75, -54.25, -61.75, -69.25, -76.75)
HALL_BAYS_Z = (-43.0, -50.5, -58.0, -65.5, -73.0)
HALL_PITS = ((-42.0, -46.0), (-56.0, -60.0), (-70.0, -74.0))
HALL_BLADES_Z = (-66.0, -52.0, -40.0)          # Blade_3, Blade_4, Blade_5 on the way out
HALL_STUMPS = ((5.5, -46.75), (-5.5, -54.25), (5.5, -69.25))   # pillars that have fallen on the way out
BLADE_DROP = 5.7                               # the pivot over the floor, the blade is 5.5 long

# Great stair --------------------------------------------------------------------------------------------------------
CHANDELIER = (0.0, -16.0, -97.0)
COLUMN_TOP = ("Leaning column", -6.0, -14.0, -102.0, 1.3, 1.3)
STAIR_BLOCKS = [
    ("Fallen block A", -5.4, -28.0, -84.3, 1.25, 1.9),
    ("Fallen block B", -1.75, -26.0, -84.3, 1.25, 1.9),
]
FLIGHT4_STUMP = (-9.0, -7.4)
FLIGHT4_PIECE = (3.0, 5.5)
FLIGHT4_TOP = 8.7
FLIGHT1_SLABS = [(-12.5, -11.0, -103.85), (-13.1, -10.0, -100.2), (-12.4, -9.0, -96.5), (-13.1, -8.0, -92.8), (-12.5, -7.0, -89.15)]


def flight4(x):
    return -30.0 + (x + 9.0) / 3.0


# Causeway -----------------------------------------------------------------------------------------------------------
NORTH_WHOLE = ((-190.0, -185.5), (-181.5, -178.5), (-172.4, -170.0))
NORTH_GAPS = ((-185.5, -181.5), (-170.0, -166.0))
NORTH_CRUMBLE = [(0.6, -30.0, -177.0), (-0.6, -30.0, -173.9), (0.5, -30.0, -164.5), (-0.5, -30.0, -161.5)]
SOUTH_STUB = (-112.0, -118.0)
STATUES = {"Smith": (17.0, -128.0), "Huntress": (-17.0, -128.0), "Ferrywoman": (17.0, -174.0), "Scholar": (-17.0, -174.0)}
# Way over the statue of the smith. He faces -X and holds the bowl with his right arm (the -Z side).
STATUE_ROUTE = [
    ("Broken pier", 12.5, -29.0, -138.0, 1.3, 1.3),
    ("Bowl of the smith", 11.0, -27.5, -132.0, 2.0, 2.0),
    ("Bracer (forearm)", 14.2, -25.7, -132.6, 1.1, 1.1),
    ("Elbow", 16.6, -24.1, -133.05, 1.1, 1.05),
    ("Shoulder (grab)", 16.6, -21.0, -129.6, 1.5, 1.5),
    ("Fallen beam", 12.2, -23.0, -122.6, 1.4, 1.4),
    ("Wall ledge", 7.0, -25.0, -117.0, 1.6, 1.6),
]


# Undercroft ---------------------------------------------------------------------------------------------------------
CISTERN_PILLARS = [(x, z) for z in (-229.5, -240.5) for x in (-9.0, -3.2, 3.2, 9.0)]
CISTERN_ROUTE = [
    ("East door ledge", 12.2, -34.0, -235.0, 0.8, 2.5),
    ("Slab 1", 6.3, -33.6, -235.6, 1.5, 1.5),
    ("Pillar 2", 0.4, -32.6, -239.4, 1.4, 1.4),
    ("Slab 3", -5.9, -34.0, -237.9, 1.5, 1.5),
    ("Pillar 4 (grab)", -11.0, -31.0, -238.4, 1.5, 1.5),
    ("Pillar 5", -11.1, -32.0, -232.4, 1.4, 1.4),
    ("Pillar 6", -10.9, -33.0, -226.6, 1.4, 1.4),
    ("Slab 7", -5.2, -33.6, -226.9, 1.3, 1.3),
    ("South door ledge", 0.0, -34.0, -224.9, 2.5, 0.9),
]
C1_SLABS = [(-0.4, -34.0, -209.75), (0.4, -34.0, -212.9), (-0.4, -34.0, -216.05), (0.4, -34.0, -219.2), (-0.3, -34.0, -222.35)]
C2_BLADES_X = (23.0, 17.0)                     # Blade_1, Blade_2
C3_DARTS_Z = (-258.0, -253.0, -248.0)

# Relic chamber ------------------------------------------------------------------------------------------------------
RELIC = (34.0, -36.0, -290.0)
RELIC_RADIUS = 20.0
ALCOVES = (("W", 270.0), ("NW", 315.0), ("NE", 45.0), ("E", 90.0))   # Grate_1..4, compass, north is -Z


def compass(angle, r, center=RELIC):
    a = math.radians(angle)
    return center[0] + r * math.sin(a), center[2] - r * math.cos(a)
