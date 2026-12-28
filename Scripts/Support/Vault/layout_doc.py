"""Writes Assets/Vault/LAYOUT.md from the numbers of the layout, the areas and layout_text.md / layout_notes.md: blender -b -P layout_doc.py"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from build import AREAS
from vault_core import *
from vault_layout import *

HERE = os.path.dirname(os.path.abspath(__file__))

ROOMS = [
    ("Forecourt", "x -14..14, z 0..24", "0", "sky", "low walls 1 m high at the +X side and beside the steps"),
    ("Broad steps", "x -6..6, z 24..28.4", "0 to -1.6", "sky", "ramp in the collision"),
    ("Pilgrims' camp", "center (-18, 62), radius 12", "-8", "sky", "campfire in the middle, ruined shrine wall at (-26, 56)"),
    ("Gatehall", "x -8..8, z -1.2..-22", "0", "10", "columns at x -4.5 and 4.5, z -5.5, -11, -16.5"),
    ("Stair to the hall", "x -2.5..2.5, z -22..-34", "0 to -6", "6.4 over the floor", ""),
    ("Hall of Carvings", "x -9..9, z -34..-80", "-6", "7", "pillars at x -5.5 and 5.5, z " + ", ".join(str(z) for z in HALL_PILLARS_Z)),
    ("Arch", "x -2..2, z -80..-82", "-6", "-0.6", ""),
    ("Great stair L0", "x -15..15, z -82..-87", "-6", "8", "south side"),
    ("Flight 1", "x -15..-10.5, z -87..-106", "-6 to -12", "8", "west wall"),
    ("L1", "x -15..-9, z -106..-112", "-12", "8", ""),
    ("Flight 2", "x -9..3, z -107.5..-112", "-12 to -18", "8", "north wall, only Before"),
    ("L2, the balcony", "x 3..15, z -100..-112", "-18", "8", "a fight happens here"),
    ("Flight 3", "x 10.5..15, z -100..-88", "-18 to -24", "8", "east wall"),
    ("L3", "x 9..15, z -82..-88", "-24", "-7.2", ""),
    ("Flight 4", "x 9..-9, z -82..-86.5", "-24 to -30", "-7.2", "south wall"),
    ("Floor of the shaft", "x -15..15, z -82..-112", "-30", "8", "exit arch x -2.5..2.5 at z -112..-114"),
    ("Causeway", "x -32..32, z -114..-190", "-30 (bridge)", "about 0", "bridge x -3..3, platform x -9..9, z -142..-160, catch floor at -75"),
    ("Stair to the undercroft", "x -2..2, z -190..-198", "-30 to -34", "5.6 over the floor", ""),
    ("U1", "x -6..6, z -198..-208", "-34", "-25", ""),
    ("C1", "x -2.5..2.5, z -208..-224", "-34", "-27.5", "After: pit with a floor at -46"),
    ("U2, the cistern", "x -13..13, z -224..-246", "-34 (Before)", "-25", "After: water at -38, floor of the basin at -45"),
    ("C2", "x 13..27, z -232.5..-237.5", "-34", "-27.5", "runs along X"),
    ("U3, the ossuary", "x 27..41, z -228..-242", "-34", "-25", ""),
    ("C3", "x 31.5..36.5, z -242..-262", "-34", "-27.5", ""),
    ("Stair to the chamber", "x 31.5..36.5, z -262..-268", "-34 to -36", "-27.5", ""),
    ("Entrance", "x 32..36, z -268..-270", "-36", "-30.8", ""),
    ("Relic chamber", "center (34, -290), radius 20", "-36", "-10 (dome)", "dais radius 5 at -35, altar 2.2 x 1.4 m, top at -34"),
    ("Passages", "4 wide, 6 deep at W, NW, NE, E", "-36", "-31", "centers of their floor: " + "; ".join(f"{n} ({compass(a, 23)[0]:.1f}, {compass(a, 23)[1]:.1f})" for n, a in ALCOVES)),
]


def platform_table(rows, note=""):
    out = ["| # | Platform | X | Top Y | Z | Size X | Size Z |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for i, (n, x, y, z, hx, hz) in enumerate(rows):
        out.append(f"| {i + 1} | {n} | {x:g} | {y:g} | {z:g} | {2 * hx:g} | {2 * hz:g} |")
    return out


def main():
    out = [open(os.path.join(HERE, "layout_text.md")).read().rstrip(), "", "## Rooms", "", "| Room | Range | Floor Y | Ceiling Y | Notes |", "| --- | --- | --- | --- | --- |"]
    out += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in ROOMS]
    out += ["", "## The course on the way out, in order", "", "Every platform is flat. `check.py` proves gaps (at most 4.8 m), heights (at most 2.0 to jump, 3.2 to grab) and landings.", ""]
    out += ["1. Relic chamber to C3 (stair up from -36 to -34). Three pairs of darts at z -258, -253, -248.", "2. Ossuary, then C2 with the blades at x 23 and x 17.", "3. Cistern, from the east door to the south door:", ""]
    out += platform_table(CISTERN_ROUTE)
    out += ["", "4. C1, five crumbling slabs over the pit (from `Crumble_Corridor_5` to `Crumble_Corridor_1`).", "5. U1, the stair up to the far gate, then the north bridge: whole pieces "
            + ", ".join(f"z {a:g}..{b:g}" for a, b in NORTH_WHOLE) + "; open gaps " + ", ".join(f"z {a:g}..{b:g}" for a, b in NORTH_GAPS) + "; slabs `Crumble_Bridge_1..4`.",
            "6. Central platform (fight). Leave it at its south east corner, where the parapet is broken, over the statue of the smith:", ""]
    out += platform_table(STATUE_ROUTE)
    out += ["", "   Then down to the stub of the bridge (x -3..3, y -30, z -118..-112).", "7. Great stair, lower part, from the west end of the south wall: the stump of flight 4, two fallen blocks, a piece of the flight "
            f"(x {FLIGHT4_PIECE[0]:g}..{FLIGHT4_PIECE[1]:g}, y {flight4(FLIGHT4_PIECE[0]):.2f}..{flight4(FLIGHT4_PIECE[1]):.2f}), then L3 (from x {FLIGHT4_TOP:g}):", ""]
    out += platform_table(STAIR_BLOCKS)
    out += ["", "8. Flight 3 to L2 (fight). From its south west corner (3, -18, -100) to the chandelier, to the leaning column, to L1 at its corner (-9, -12, -106):", ""]
    out += platform_table([("Chandelier (round, radius 2.5)", *CHANDELIER, 2.5, 2.5), COLUMN_TOP])
    out += ["", "9. Flight 1 as five crumbling slabs in steps of 1 m (`Crumble_Stair_1..5`), L0, the arch.",
            "10. Hall of Carvings: pits at " + ", ".join(f"z {b:g}..{a:g}" for a, b in reversed(HALL_PITS)) + " (spikes up to y -10, floor at -11) and blades at z -66, -52, -40. Rubble closes the side aisles beside the blades.",
            "11. Stair, gatehall (fight), the barred doors, the camp.", ""]
    out += ["## Markers", ""]
    for name in AREAS:
        module = importlib.import_module("area_" + name)
        area = Area(module.NAME)
        module.layout(area)
        out += [f"### {module.NAME}", "", "| Marker | State | X | Y | Z | Yaw |", "| --- | --- | --- | --- | --- | --- |"]
        for state, marker, p, r in area.markers:
            out.append(f"| `{marker}` | {state} | {p[0]:.2f} | {p[1]:.2f} | {p[2]:.2f} | {r[0]:.1f} |")
        out.append("")
    out += ["## Triangles", "", "Visible ones, collision not counted. An area is cut into pieces of about 15 m, so only a part is drawn at a time.", "",
            "| Area | Always | Before | After |", "| --- | --- | --- | --- |"]
    for name in AREAS:
        file = importlib.import_module("area_" + name).NAME
        count = {"Always": 0, "Before": 0, "After": 0}
        for state, node, kind, data in read_glb(os.path.join(VAULT, file + ".glb")):
            if kind == "mesh" and not node.endswith("-colonly"):
                count[state] += len(data[1])
        out.append(f"| `{file}` | " + " | ".join(f"{c:,}" for c in count.values()) + " |")
    out.append("")
    notes = os.path.join(HERE, "layout_notes.md")
    if os.path.exists(notes):
        out.append(open(notes).read().rstrip())
        out.append("")
    text = "\n".join(out)
    os.makedirs(VAULT, exist_ok=True)
    with open(os.path.join(VAULT, "LAYOUT.md"), "w") as file:
        file.write(text)
    print("LAYOUT.md,", len(text.splitlines()), "lines")


if __name__ == "__main__":
    main()
