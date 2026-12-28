"""Builds characters: python code in cast/ in, a .glb and its textures in Assets/Characters/ out.

Run by Scripts/BuildCharacters.cs inside Blender 4.2 (its Python needs Pillow): blender -b --factory-startup --python build.py -- <names, common or all> [--draft] [--out folder]
"""
import importlib
import os
import sys
import time

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
sys.dont_write_bytecode = True

import bake  # noqa: E402
import common  # noqa: E402
import human  # noqa: E402
import motion  # noqa: E402
import rig  # noqa: E402

repository = os.path.abspath(f"{here}/../../..")


def libraries():
    data = f"{here}/Data/Animations"
    return [rig.Library(f"{data}/UAL1.glb", 3), rig.Library(f"{data}/UAL2.glb", 2)]


def main():
    words = sys.argv[sys.argv.index("--") + 1:]
    draft = "--draft" in words
    out = words[words.index("--out") + 1] if "--out" in words else f"{repository}/Assets/Characters"
    names = [w for i, w in enumerate(words) if not w.startswith("--") and (i == 0 or words[i - 1] != "--out")]
    if names == ["all"]:
        names = sorted(f[:-3] for f in os.listdir(f"{here}/cast") if f.endswith(".py") and not f.startswith("_")) + ["common"]
    source, clips = human.Source(), libraries()
    if "common" in names or not names:
        names = [n for n in names if n != "common"]
        common.write(f"{repository}/Assets/Animations/Common.glb", clips)
    for name in names:
        started = time.time()
        bake.start()
        module = importlib.import_module(f"cast.{name}")
        if hasattr(module, "build"):
            # Not a person: the module writes its files itself.
            module.build(f"{out}/{name}", draft)
        else:
            for maker in getattr(module, "variants", [module.make]):
                person = maker(source, clips[1].aim)
                if hasattr(module, "acts"):
                    module.acts(person, clips)
                person.finish(f"{out}/{person.name}", draft=draft)
        print(f"{name} took {time.time() - started:.0f} s")


main()
