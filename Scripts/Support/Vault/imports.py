"""Sets the import options of everything the vault owns: materials of the models, compression of the textures.

Run after Godot has seen new files once (so that they have an .import file with their uid), then import again."""
import json
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from vault_core import PROPS, ROOT, VAULT

SKY = os.path.join(ROOT, "Assets", "Sky")


def material_names(path):
    with open(path, "rb") as file:
        head = file.read(20)
        doc = json.loads(file.read(struct.unpack_from("<I", head, 12)[0]))
    return [m["name"] for m in doc.get("materials", [])]


def change(path, values, block=None):
    with open(path) as file:
        text = file.read()
    old = text
    for key, value in values.items():
        text = re.sub(rf"(?m)^{re.escape(key)}=.*$", lambda _: f"{key}={value}", text)
    if block is not None:
        text = re.sub(r"(?ms)^_subresources=\{.*?^\}$|^_subresources=\{\}$", lambda _: "_subresources=" + block, text)
    if text != old:
        with open(path, "w") as file:
            file.write(text)
        return 1
    return 0


def main():
    changed = missing = 0
    for folder in (VAULT, PROPS):
        for name in sorted(os.listdir(folder)):
            if not name.endswith(".glb"):
                continue
            side = os.path.join(folder, name + ".import")
            if not os.path.exists(side):
                missing += 1
                continue
            made = {}
            for m in material_names(os.path.join(folder, name)):
                if os.path.exists(os.path.join(VAULT, "Materials", m + ".tres")):
                    made[m] = {"use_external/enabled": True, "use_external/path": f"res://Assets/Vault/Materials/{m}.tres"}
                elif m != "Grey":
                    print("no material", m, "for", name)
            block = "{}" if not made else json.dumps({"materials": made}, indent=0)
            changed += change(side, {}, block)
    for folder in (os.path.join(VAULT, "Textures"), SKY):
        for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
            if not name.endswith((".png", ".jpg", ".webp")):
                continue
            side = os.path.join(folder, name + ".import")
            if not os.path.exists(side):
                missing += 1
                continue
            fine = folder == SKY or name.startswith("Statue")
            values = {"compress/mode": 2, "compress/high_quality": "true" if fine else "false", "mipmaps/generate": "true",
                      "compress/normal_map": 1 if name.endswith("_n.png") else 2, "detect_3d/compress_to": 0, "roughness/mode": 1}
            changed += change(side, values)
    print(f"{changed} import files changed, {missing} files not seen by Godot yet")


if __name__ == "__main__":
    main()
