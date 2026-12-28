"""Packs the MakeHuman base mesh, its adult morph targets and its game engine rig (all CC0) into Data/human.npz.

Supports build.py and is not run directly in the normal course: Data/human.npz is committed. To make it again:
    git clone --depth 1 https://github.com/makehumancommunity/mpfb2.git <folder>
    python3 extract.py <folder>/src/mpfb/data
Targets of children and of genitals are left out: every character is an adult, and nobody is ever naked.
"""
import glob
import gzip
import json
import os
import sys

import numpy as np

here = os.path.dirname(os.path.abspath(__file__))


def read_obj(path):
    vertices, uvs, faces, face_uvs, groups, names, group = [], [], [], [], [], [], -1
    for line in open(path):
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "v":
            vertices.append([float(x) for x in parts[1:4]])
        elif parts[0] == "vt":
            uvs.append([float(x) for x in parts[1:3]])
        elif parts[0] == "g":
            if parts[1] not in names:
                names.append(parts[1])
            group = names.index(parts[1])
        elif parts[0] == "f":
            corners = [p.split("/") for p in parts[1:]]
            if len(corners) == 3:
                corners.append(corners[2])
            faces.append([int(c[0]) - 1 for c in corners])
            face_uvs.append([int(c[1]) - 1 for c in corners])
            groups.append(group)
    return np.array(vertices, np.float32), np.array(uvs, np.float32), np.array(faces, np.int32), np.array(face_uvs, np.int32), np.array(groups, np.int16), names


def main():
    data = sys.argv[1]
    vertices, uvs, faces, face_uvs, groups, names = read_obj(f"{data}/3dobjs/base.obj")
    weights = json.load(open(f"{data}/rigs/standard/weights.game_engine.json"))["weights"]
    rig = json.load(open(f"{data}/rigs/standard/rig.game_engine.json"))
    cubes = json.load(open(f"{data}/mesh_metadata/basemesh_vertex_groups.json"))
    bones = list(rig)
    matrix = np.zeros((len(vertices), len(bones)), np.float32)
    for bone, pairs in weights.items():
        if bone in bones:
            for index, weight in pairs:
                matrix[index, bones.index(bone)] = weight
    target_names, starts, indices, deltas = [], [0], [], []
    for path in sorted(glob.glob(f"{data}/targets/**/*.target.gz", recursive=True)):
        name = os.path.relpath(path, f"{data}/targets")[: -len(".target.gz")]
        if any(word in name for word in ("child", "baby", "genital", "asym", "expression/units/african", "expression/units/asian")):
            continue
        rows = [line.split() for line in gzip.open(path, "rt") if line.strip() and not line.startswith("#")]
        target_names.append(name)
        indices.append(np.array([int(r[0]) for r in rows], np.uint16))
        deltas.append(np.round(np.array([[float(x) for x in r[1:4]] for r in rows], np.float32).reshape(-1, 3) * 1000).astype(np.int16))
        starts.append(starts[-1] + len(rows))
    masks = {}
    from PIL import Image
    for name in ("lips", "eyelids", "fingernails", "toenails", "face", "ears", "inside-mouth"):
        masks[f"mask_{name}"] = np.array(Image.open(f"{data}/textures/mpfb_{name}.jpg").convert("L").resize((1024, 1024), Image.LANCZOS))
    np.savez_compressed(
        f"{here}/Data/human.npz",
        vertices=vertices, uvs=uvs, faces=faces, face_uvs=face_uvs, face_groups=groups, group_names=np.array(names),
        bones=np.array(bones), weights=matrix.astype(np.float16), rig=np.array(json.dumps(rig)), cubes=np.array(json.dumps({k: v for k, v in cubes.items() if k.startswith("joint")})),
        target_names=np.array(target_names), target_starts=np.array(starts), target_indices=np.concatenate(indices), target_deltas=np.concatenate(deltas), **masks)
    print(len(target_names), "targets")


main()
