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
BLADE_DROP = 5.7                               # the pivot over the floor, the blade is 5.5 long

# Great stair --------------------------------------------------------------------------------------------------------
CHANDELIER = (0.0, -16.0, -97.0)

# Causeway -----------------------------------------------------------------------------------------------------------
BREAK = (-150.0, -178.0)    # what the powder takes of platform and bridge
CLIMBS_Z = (-143.8, -146.6, -149.2, -152.2, -155.0, -157.8)   # stones under the rim of the platform, on both sides
STATUES = {"Smith": (17.0, -128.0), "Huntress": (-17.0, -128.0), "Ferrywoman": (17.0, -174.0), "Scholar": (-17.0, -174.0)}

# Undercroft ---------------------------------------------------------------------------------------------------------
CISTERN_PILLARS = [(x, z) for z in (-229.5, -240.5) for x in (-9.0, -3.2, 3.2, 9.0)]

# Relic chamber ------------------------------------------------------------------------------------------------------
RELIC = (34.0, -36.0, -290.0)
RELIC_RADIUS = 20.0
ALCOVES = (("W", 270.0), ("NW", 315.0), ("NE", 45.0), ("E", 90.0))   # Grate_1..4, compass, north is -Z
MASONS_DOOR = 20.0                             # compass angle of the workmen's door, 3.0 wide, 3.0 to 3.9 high
DOME_HOLES = (50.0, 125.0, 180.0, 235.0, 310.0)    # compass angles of the openings in the dome
HOLE_R = (14.0, 17.3)                          # from here to there, seen from above
HOLE_LEDGE = -13.6                             # floor of the tunnel that ends in the shaft over each of them


def compass(angle, r, center=RELIC):
    a = math.radians(angle)
    return center[0] + r * math.sin(a), center[2] - r * math.cos(a)
