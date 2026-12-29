"""Writes Assets/Vault/LAYOUT.md from the numbers of the layout, the areas and layout_text.md / layout_notes.md: blender -b -P layout_doc.py"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from build import AREAS
import masons_layout as way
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
    ("Flight 2", "x -9..3, z -107.5..-112", "-12 to -18", "8", "north wall"),
    ("L2, the balcony", "x 3..15, z -100..-112", "-18", "8", "a fight happens here"),
    ("Flight 3", "x 10.5..15, z -100..-88", "-18 to -24", "8", "east wall"),
    ("L3", "x 9..15, z -82..-88", "-24", "-7.2", ""),
    ("Flight 4", "x 9..-9, z -82..-86.5", "-24 to -30", "-7.2", "south wall"),
    ("Floor of the shaft", "x -15..15, z -82..-112", "-30", "8", "exit arch x -2.5..2.5 at z -112..-114"),
    ("Causeway", "x -32..32, z -114..-190", "-30 (bridge)", "about 0", "bridge x -3..3, platform x -9..9, z -142..-160, floor of the cave at -75; After: nothing between z -150 and -178"),
    ("Stair to the undercroft", "x -2..2, z -190..-198", "-30 to -34", "5.6 over the floor", ""),
    ("U1", "x -6..6, z -198..-208", "-34", "-25", ""),
    ("C1", "x -2.5..2.5, z -208..-224", "-34", "-27.5", ""),
    ("U2, the cistern", "x -13..13, z -224..-246", "-34", "-25", "Before: two shores hold the ceiling before C2; After: a heap closes the mouth of C2"),
    ("C2", "x 13..27, z -232.5..-237.5", "-34", "-27.5", "runs along X"),
    ("U3, the ossuary", "x 27..41, z -228..-242", "-34", "-25", ""),
    ("C3", "x 31.5..36.5, z -242..-262", "-34", "-27.5", ""),
    ("Stair to the chamber", "x 31.5..36.5, z -262..-268", "-34 to -36", "-27.5", ""),
    ("Entrance", "x 32..36, z -268..-270", "-36", "-30.8", ""),
    ("Relic chamber", "center (34, -290), radius 20", "-36", "-10 (dome)", "dais radius 5 at -35, altar 2.2 x 1.4 m, top at -34"),
    ("Passages", "4 wide, 6 deep at W, NW, NE, E", "-36", "-31", "centers of their floor: " + "; ".join(f"{n} ({compass(a, 23)[0]:.1f}, {compass(a, 23)[1]:.1f})" for n, a in ALCOVES)),
    ("Masons: first tunnel", "from the wooden door (41.4, -310.3) to (63, -323)", "-36 to -35", "4.7 over the floor", ""),
    ("Masons: workshop", "x 63..79, z -329..-313", "-35", "-26.4", "unfinished statue at the east side, three dark side tunnels"),
    ("Masons: shaft", "x 69.5..82.5, z -309.5..-296.5", "-35", "-4.5", "stages of timber up to the ledge at -11"),
    ("Masons: upper passage", "x 64..75, z -298..-265", "-11", "4.6 over the floor", ""),
    ("Masons: sledge way", "x 63..72, z -265..-229.5", "-11 to -2", "4.9 over the floor", ""),
    ("Masons: chasm", "x 57..75, z -229.5..-205.7", "-33 (bottom)", "8", "crumbling slabs and a needle of rock"),
    ("Masons: guarded corridor", "x 63.5..68.5, z -202..-176", "0.2", "6.3", "two blades, one pair of darts"),
    ("Masons: rough stairs", "x 63.5..70.5, z -172..-153", "0.2 to 6", "5.1 over the floor", "ramp"),
    ("Masons: cavern", "x 56.5..79.5, z -154.5..-120.5", "6", "19.5", "pit with its bottom at -18 up to z -137.5, trestle bridge at x 66.1..69.9, three dark side tunnels"),
    ("Masons: quarry", "x 56.5..71.5, z -116.5..-96.5", "6, 9, 12, 15", "21", "three benches to climb"),
    ("Masons: hall of pillars", "x 24.5..47.5, z -86..-70", "15.5", "21.7", ""),
    ("Masons: last way and run", "from (27, -74) to (0, -13)", "15.5 to 17, then 29", "4.7 to 5 over the floor", "two rows of blocks to leap over, then 34 m straight up at 19 degrees"),
    ("Masons: loft and opening", "x -3.5..3.5, z -13..1.6", "29", "34", "the sill stands out over the facade to z 1.6"),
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
    out += ["1. Through the wooden door and the first tunnel into the workshop (fight).", "2. Up the shaft; \"grab\" means that the edge is caught with the hands:", ""]
    out += platform_table(way.SHAFT_ROUTE)
    out += ["", "3. The upper passage and the sledge way.", "4. The chasm, over crumbling slabs:", ""]
    out += platform_table(way.CHASM_ROUTE)
    out += ["", "5. The guarded corridor: blades at z " + " and ".join(f"{z:g}" for z in way.GUARD_BLADES_Z) + f", darts at z {way.GUARD_DARTS_Z:g}.", "6. The rough stairs, the trestle bridge and the cavern (fight).", "7. The benches of the quarry:", ""]
    out += platform_table(way.BENCHES)
    out += ["", "8. The hall of pillars, the last way with two rows of blocks, 1.1 m high, and the last run.", "9. The leap from the sill (0, 29, 1.6) down to the forecourt.", ""]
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
