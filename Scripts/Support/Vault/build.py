"""Builds the Founder's Vault.  blender -b -P build.py -- [grey] [draft] [areas or props ...]

grey: only the collision made visible. draft: without baked ambient occlusion."""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import vault_core as core

AREAS = ["outside", "gatehall", "carvings", "greatstair", "causeway", "undercroft", "relic", "vista"]


def main(args):
    grey = "grey" in args
    draft = "draft" in args
    names = [a for a in args if a not in ("grey", "draft")] or AREAS
    for name in names:
        module = importlib.import_module("area_" + name)
        area = core.Area(module.NAME)
        module.layout(area)
        if grey:
            area.grey()
        else:
            module.build(area)
            area.rename(getattr(module, "MATERIALS", {}))
            if not draft and name != "vista":
                import vault_bake
                vault_bake.bake(area)
        path = os.path.join(core.VAULT, module.NAME + ".glb")
        size = area.write(path)
        print(f"{module.NAME}: {area.triangles()} triangles, {len(area.markers)} markers, {size / 1e6:.1f} MB")


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
