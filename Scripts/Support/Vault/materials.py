"""Writes Assets/Vault/Materials/*.tres. python3 materials.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from vault_core import VAULT

T = "res://Assets/Vault/Textures/"
S = "res://Shaders/"


class Color:
    def __init__(self, r, g, b, a=1.0):
        self.v = (r, g, b, a)


def painted(name, shader="Level", **kw):
    return (shader, {"albedo_texture": name + ".jpg", "normal_texture": name + "_n.png", "mask_texture": name + "_m.png", "noise_texture": "Noise.png", **kw})


MOSS = Color(0.23, 0.30, 0.10)
DUST = Color(0.40, 0.38, 0.36)
BARK = dict(normal_depth=1.4, cover=0.5, cover_color=MOSS, cover_low=0.4, tint=Color(0.95, 0.92, 0.95))
MATERIALS = {
    "WallBlocks": painted("WallBlocks", normal_depth=1.1, cover=0.45, cover_color=DUST),
    "WetBlocks": painted("WallBlocks", normal_depth=1.1, cover=0.9, cover_color=MOSS, cover_low=0.1, wetness=0.5, tint=Color(0.86, 0.98, 0.95)),
    "OuterBlocks": painted("WallBlocks", normal_depth=1.2, cover=0.85, cover_color=MOSS, cover_low=0.3, tint=Color(1.08, 1.02, 0.95)),
    "Stone": painted("Stone", normal_depth=1.0, cover=0.4, cover_color=DUST, tone_range=0.18),
    "WetStone": painted("Stone", normal_depth=1.0, cover=0.9, cover_color=MOSS, cover_low=0.15, wetness=0.55, tint=Color(0.82, 0.95, 0.93)),
    "OuterStone": painted("Stone", normal_depth=1.1, cover=0.85, cover_color=MOSS, cover_low=0.35, tint=Color(1.08, 1.02, 0.95)),
    "Trim": painted("Trim", normal_depth=1.3, cover=0.25, cover_color=DUST, metal_scale=0.6),
    "TempleFloor": painted("TempleFloor", normal_depth=0.9, roughness_scale=0.85, cover=0.28, cover_color=DUST),
    "WetFloor": painted("TempleFloor", normal_depth=1.0, wetness=0.9, cover=0.35, cover_color=MOSS, tint=Color(0.8, 0.93, 0.92)),
    "Flagstones": painted("Flagstones", normal_depth=1.1, cover=0.6, cover_color=MOSS, tint=Color(1.05, 1.0, 0.95)),
    "Rubble": painted("Rubble", normal_depth=1.3, cover=0.3, cover_color=DUST),
    "Rock": painted("Rock", "LevelRock", meters=7.0, normal_depth=1.1, cover=0.35, cover_color=Color(0.30, 0.31, 0.38), warm_range=0.5),
    "WetRock": painted("Rock", "LevelRock", meters=6.0, normal_depth=1.1, wetness=0.7, cover=0.6, cover_color=MOSS),
    "Mountain": painted("Mountain", "LevelRock", meters=8.0, normal_depth=1.2, cover=0.8, cover_color=Color(0.30, 0.27, 0.11), cover_low=0.6),
    "Statue": painted("Stone", "LevelRock", meters=5.0, normal_depth=0.8, cover=0.35, cover_color=DUST, edge_light=0.8, tone_range=0.0),
    "OuterStatue": painted("Stone", "LevelRock", meters=5.0, normal_depth=0.8, cover=0.7, cover_color=MOSS, edge_light=0.8, tone_range=0.0, tint=Color(1.08, 1.02, 0.95)),
    "Wood": painted("Wood", "LevelNear", near_fade=1.5, normal_depth=1.2, tint=Color(0.80, 0.80, 0.80)),
    "Iron": painted("Iron", "LevelNear", near_fade=1.5, normal_depth=1.0, metal_scale=0.75, tint=Color(1.25, 1.2, 1.2), edge_light=1.0),
    "Gold": painted("Gold", normal_depth=0.9, metal_scale=0.6, tone_range=0.1, tint=Color(0.86, 0.90, 1.05)),
    "Bronze": painted("Bronze", normal_depth=1.3, metal_scale=0.5, tone_range=0.1),
    "Coal": ("LevelCoal", {"near_fade": 1.5, "noise_texture": "Noise.png"}),
    "Banner": ("LevelCloth", {"near_fade": 2.6, "albedo_texture": "Banner.png", "noise_texture": "Noise.png"}),
    "Water": ("LevelWater", {"ripple_texture": "Ripples_n.png", "noise_texture": "Noise.png"}),
    "DeepWater": ("LevelWater", {"ripple_texture": "Ripples_n.png", "noise_texture": "Noise.png", "clear_depth": 1.6, "ripple_meters": 5.0, "ripple_depth": 0.7, "shallow_color": Color(0.30, 0.52, 0.55)}),
    "Mist": ("LevelMist", {"noise_texture": "Noise.png", "light_color": Color(0.29, 0.26, 0.45)}),
    "SkyGlow": ("LevelGlow", {"noise_texture": "Noise.png"}),
    "Ground": ("LevelGround", {"rock_texture": "Mountain.jpg", "rock_normal": "Mountain_n.png", "rock_mask": "Mountain_m.png", "earth_texture": "Dirt.jpg", "earth_normal": "Dirt_n.png", "earth_depth": 0.55, "earth_mask": "Dirt_m.png",
                               "green_texture": "Meadow.jpg", "green_mask": "Meadow_m.png", "green_normal": "Meadow_n.png", "noise_texture": "Noise.png", "cover": 0.5, "cover_color": Color(0.30, 0.27, 0.11), "cover_low": 0.6, "warm_range": 0.6, "earth_tint": Color(0.74, 0.70, 0.71)}),
    "Bark": painted("Bark", "LevelNear", near_fade=3.6, **BARK),
    "Meadow": ("LevelMeadow", {"near_fade": 1.1, "plants": "Plants.png", "noise_texture": "Noise.png"}),
    "Leaves": ("LevelFoliage", {"albedo_texture": "Leaves.png", "noise_texture": "Noise.png", "wind": 0.10, "cut": 0.35, "tint": Color(1.05, 0.9, 0.8), "other_tint": Color(0.85, 0.62, 0.55), "glow": 0.5}),
    "Vista": ("LevelVista", {"rock_texture": "Mountain.jpg", "green_texture": "Moss.jpg", "noise_texture": "Noise.png"}),
    "VistaCity": ("LevelVista", {"rock_texture": "Mountain.jpg", "green_texture": "Moss.jpg", "noise_texture": "Noise.png", "painted": 0.0}),
    "VistaBlaze": ("LevelBlaze", {"noise_texture": "Noise.png"}),
    "VistaSmoke": ("LevelHaze", {"noise_texture": "Noise.png"}),
    "VistaMist": ("LevelHaze", {"noise_texture": "Noise.png", "color": Color(0.62, 0.60, 0.72), "drift": (0.002, 0.0), "scale": (0.35, 0.5), "density": 0.55}),
    "Bones": painted("Bones", normal_depth=1.4, tint=Color(0.80, 1.05, 1.55), tone_range=0.15),
}

MATERIALS["Steel"] = painted("Iron", normal_depth=0.5, metal_scale=0.7, roughness_scale=0.7, tint=Color(2.4, 2.45, 2.7), edge_light=1.6, tone_range=0.05, shade_color=Color(0.35, 0.33, 0.42))
MATERIALS["Bone"] = painted("Stone", normal_depth=0.7, cover=0.3, cover_color=DUST, tint=Color(1.75, 1.50, 1.12), tone_range=0.12, hollow=0.85)
# Warmer stone for the halls at the top, paler for the chamber of the relic, so that the areas differ.
for _name, _tint in (("Hall", Color(1.17, 1.06, 0.93)), ("Relic", Color(1.16, 1.03, 1.02))):
    for _kind in ("Blocks", "Stone"):
        _from = "WallBlocks" if _kind == "Blocks" else "Stone"
        MATERIALS[_name + _kind] = (MATERIALS[_from][0], {**MATERIALS[_from][1], "tint": _tint})
# The masons' way: rock with the marks of picks, trodden grit, blocks in the warm light of torches, ropes.
MATERIALS["Hewn"] = painted("Hewn", "LevelRock", meters=4.2, normal_depth=1.1, cover=0.5, cover_color=Color(0.30, 0.255, 0.225), cover_low=0.35, tint=Color(0.80, 0.82, 0.92), warm_range=0.32, edge_light=0.6)
MATERIALS["MasonFloor"] = painted("Rubble", "LevelRock", meters=3.6, normal_depth=1.0, cover=0.85, cover_color=Color(0.30, 0.245, 0.20), cover_low=0.2, cover_scale=0.22, tint=Color(0.98, 0.86, 0.74))
MATERIALS["MasonBlocks"] = painted("WallBlocks", normal_depth=1.1, cover=0.5, cover_color=Color(0.36, 0.30, 0.25), tint=Color(1.22, 1.03, 0.86))
MATERIALS["MasonStone"] = painted("Stone", normal_depth=1.0, cover=0.5, cover_color=Color(0.36, 0.30, 0.25), tint=Color(1.22, 1.03, 0.86), tone_range=0.18)
MATERIALS["Rope"] = painted("Rope", "LevelNear", near_fade=1.5, normal_depth=1.0, tone_range=0.15)
MATERIALS["Leather"] = painted("Dirt", normal_depth=0.5, roughness_scale=0.8, tint=Color(0.30, 0.25, 0.22), tone_range=0.2, edge_light=0.8)
MATERIALS["Star"] = (MATERIALS["Gold"][0], {**MATERIALS["Gold"][1], "glow_color": Color(1.0, 0.66, 0.26), "glow_energy": 0.55})
MATERIALS["Heartquake"] = ("LevelCrystal", {"noise_texture": "Noise.png"})
MATERIALS["HeartquakeDrained"] = ("LevelCrystal", {"noise_texture": "Noise.png", "energy": 0.0, "body": Color(0.30, 0.29, 0.31)})
# The same surfaces for things that move or are placed by code: the weathering sticks to them.
for _name in ("WallBlocks", "Stone", "Trim", "Wood", "Iron", "Gold", "Bronze", "Bones", "Bone", "Rubble", "TempleFloor", "Steel", "Rope", "Leather"):
    MATERIALS[_name + "Prop"] = ("Level", {**{key: value for key, value in MATERIALS[_name][1].items() if key != "near_fade"}, "own_space": True})
MATERIALS["HewnProp"] = ("LevelRock", {**MATERIALS["Hewn"][1], "local_space": True, "meters": 2.6})
MATERIALS["RockProp"] = ("LevelRock", {**MATERIALS["Rock"][1], "local_space": True, "meters": 3.0, "tint": Color(1.06, 1.02, 1.0)})
MATERIALS["BarkProp"] = painted("Bark", own_space=True, **BARK)
MATERIALS["StatueProp"] = (MATERIALS["Statue"][0], {**MATERIALS["Statue"][1], "local_space": True, "meters": 2.4, "tint": Color(0.60, 0.62, 0.63)})
MATERIALS["StoneProp"][1]["tint"] = Color(0.74, 0.74, 0.76)

for _name, _right in (("Smith", (0, 0, 1)), ("Ferrywoman", (0, 0, 1)), ("Huntress", (0, 0, -1)), ("Scholar", (0, 0, -1)), ("Orvane", (1, 0, 0)), ("Facade", (1, 0, 0))):
    _great = _name not in ("Orvane", "Facade")
    MATERIALS["Statue" + _name] = painted("Stone", "LevelStatue", carving_texture=f"Statue{_name}.png", carving_right=_right, meters=7.0 if _great else 5.0,
                                          normal_depth=0.6, cover=0.45, cover_color=MOSS if _name == "Facade" else DUST, tint=Color(1.0, 0.98, 0.95), carving_shade=1.35, carving_depth=1.3)
for _i in range(1, 6):
    MATERIALS[f"Relief{_i}"] = painted(f"Relief{_i}", normal_depth=1.0, cover=0.0, tone_range=0.0, tint=Color(1.2, 1.17, 1.12))


def text(value, externals):
    if isinstance(value, Color):
        return "Color(%s)" % ", ".join(f"{c:g}" for c in value.v)
    if isinstance(value, tuple):
        return "Vector%d(%s)" % (len(value), ", ".join(f"{c:g}" for c in value))
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        path = value if value.startswith("res://") else T + value
        externals.append(path)
        return f'ExtResource("{len(externals) + 1}")'
    return f"{float(value):g}" if not float(value).is_integer() else f"{float(value):.1f}"


def write(name, shader, values):
    externals = []
    lines = [f"shader_parameter/{k} = {text(v, externals)}" for k, v in values.items()]
    out = ['[gd_resource type="ShaderMaterial" format=3]', "", f'[ext_resource type="Shader" path="{S}{shader}.gdshader" id="1"]']
    out += [f'[ext_resource type="Texture2D" path="{p}" id="{i + 2}"]' for i, p in enumerate(externals)]
    out += ["", "[resource]", "render_priority = 0", 'shader = ExtResource("1")'] + lines
    os.makedirs(os.path.join(VAULT, "Materials"), exist_ok=True)
    with open(os.path.join(VAULT, "Materials", name + ".tres"), "w") as file:
        file.write("\n".join(out) + "\n")


def main():
    for name, (shader, values) in MATERIALS.items():
        write(name, shader, values)
    print(len(MATERIALS), "materials")


if __name__ == "__main__":
    main()
