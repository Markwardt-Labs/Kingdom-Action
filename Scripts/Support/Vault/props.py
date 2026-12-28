"""Single models of the vault: python3 props.py [grey] [names ...]   (or through Blender, for the sculpted ones)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from vault_core import *


def grey_props():
    """name -> list of (node, position, [(material, Mesh)], [collision meshes])"""
    g = "Grey"
    p = {}

    def one(name, meshes, solids=()):
        p[name] = [(name, None, [(g, merge(meshes))], list(solids))]

    leaf = box(0, 3, 0, 8, -0.22, 0.22)
    one("DoorGreat", [leaf], [leaf])
    beam = box(-3.5, 3.5, -0.3, 0.3, -0.25, 0.25)
    one("DoorBeam", [beam], [beam])
    blade = [box(-0.1, 0.1, -3.6, 0, -0.1, 0.1)]
    for i in range(10):
        x0, x1 = -2.0 + i * 0.4, -1.6 + i * 0.4
        y = lambda x: -4.1 - 1.4 * math.sqrt(max(0, 1 - (x / 2.05) ** 2))
        t = lambda x: -4.1 + 0.5 * math.sqrt(max(0, 1 - (x / 2.05) ** 2)) * 1.0
        blade.append(prism([(x0, -0.06), (x1, -0.06), (x1, 0.06), (x0, 0.06)], [t(x0), t(x1), t(x1), t(x0)], [y(x0), y(x1), y(x1), y(x0)]))
    one("Blade", blade)
    one("Dart", [box(-0.45, 0.45, -0.45, 0.45, -0.3, 0.1)])
    one("DartBolt", [box(-0.04, 0.04, -0.04, 0.04, -0.45, 0.45)])
    slab = box(-1.5, 1.5, -0.5, 0, -1.5, 1.5)
    one("CrumbleSlab", [slab], [slab])
    p["CrumbleSlabBroken"] = [(f"Chunk_{i + 1}", (-1 + i % 3, -0.25, -1 + i // 3), [(g, box(-0.48, 0.48, -0.25, 0.25, -0.48, 0.48))], []) for i in range(9)]
    disc = prism(ngon(0, 0, 2.5, 24), 0, -0.7)
    one("Chandelier", [disc] + [box(x - 0.08, x + 0.08, 0, 20, z - 0.08, z + 0.08) for x, z in ngon(0, 0, 2.2, 4)], [disc])
    stone = prism(ngon(0, 0, 0.15, 8), 0.22, -0.22)
    one("Wellstone", [stone])
    one("WellstoneDrained", [stone])
    grate = box(-2, 2, 0, 5, -0.25, 0.25)
    one("Grate", [grate], [grate])
    p["GrateBroken"] = [(f"Chunk_{i + 1}", (-1.5 + i % 4, 0.8 + 1.65 * (i // 4), 0), [(g, box(-0.48, 0.48, -0.8, 0.8, -0.25, 0.25))], []) for i in range(12)]
    one("Campfire", [prism(ngon(0, 0, 0.75), 0.25, -0.1)])
    log = box(-1.1, 1.1, 0, 0.45, -0.24, 0.24)
    one("Log", [log], [log])
    one("Torch", [box(-0.06, 0.06, -0.8, 0, -0.06, 0.06), box(-0.05, 0.05, -0.5, -0.4, -0.45, 0)])
    one("Brazier", [prism(ngon(0, 0, 0.45), 1.2, 0.8), prism(ngon(0, 0, 0.12), 0.8, 0)], [prism(ngon(0, 0, 0.4), 1.2, 0)])
    for i, s in enumerate((0.8, 1.3, 1.9)):
        r = prism(ngon(0, 0, s, 7), s * 0.7, -0.1)
        one(f"Rubble_{i + 1}", [r], [r])
    one("Banner", [box(-0.8, 0.8, -3.6, 0, -0.02, 0.02)])
    one("Skulls", [prism(ngon(0, 0, 0.5), 0.35, 0)])
    return p


def write(name, nodes):
    out = Glb()
    for node, pos, prims, solids in nodes:
        if not prims:                                  # only a place, such as the wicks of the chandelier
            out.node(node, pos=pos)
            continue
        index = out.mesh_node(node, prims, pos=pos)
        if solids:
            out.mesh_node(node + "Body-colonly", [(None, merge(solids))], parent=index, plain=True)
    size = out.write(os.path.join(PROPS, name + ".glb"))
    print(f"{name}: {sum(m.tris for _, _, prims, _ in nodes for _, m in prims)} triangles, {size / 1e3:.0f} kB")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [] if "bpy" in sys.modules else sys.argv[1:]
    names = [a for a in args if a != "grey"]
    if "grey" in args:
        made = grey_props()
    else:
        import props_detail
        made = props_detail.make(names)
    for name, nodes in made.items():
        if not names or name in names:
            write(name, nodes)
