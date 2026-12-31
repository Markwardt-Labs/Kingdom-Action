"""Writes binary glTF files: a skinned body with morph targets, plain models, and clips.

Supports build.py and is not run directly. Written by hand so that the skeleton lands in the file exactly as rig.py has it.
"""
import json
import struct

import numpy as np

import rig


class Glb:
    """One file being put together. What is written into it can be greater than it was made."""

    def __init__(self, scale=1.0):
        self.scale = scale
        self.json = {"asset": {"version": "2.0", "generator": "Maximum Might"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "accessors": [], "bufferViews": [], "buffers": [{}]}
        self.parts, self.size = [], 0
        self.materials = {}

    def accessor(self, values, kind, component=5126, bounds=False, target=None):
        types = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}
        raw = np.ascontiguousarray(values, types[component]).tobytes()
        view = {"buffer": 0, "byteOffset": self.size, "byteLength": len(raw)}
        if target:
            view["target"] = target
        self.json["bufferViews"].append(view)
        entry = {"bufferView": len(self.json["bufferViews"]) - 1, "componentType": component, "count": len(values), "type": kind}
        if bounds:
            v = np.asarray(values, np.float32).reshape(len(values), -1)
            entry["min"], entry["max"] = v.min(axis=0).tolist(), v.max(axis=0).tolist()
        self.parts.append(raw + b"\0" * (-len(raw) % 4))
        self.size += len(self.parts[-1])
        self.json["accessors"].append(entry)
        return len(self.json["accessors"]) - 1

    def node(self, parent=None, **entry):
        self.json["nodes"].append(entry)
        i = len(self.json["nodes"]) - 1
        if parent is None:
            self.json["scenes"][0]["nodes"].append(i)
        else:
            self.json["nodes"][parent].setdefault("children", []).append(i)
        return i

    def material(self, name, alpha=None, double=False):
        if name not in self.materials:
            entry = {"name": name, "pbrMetallicRoughness": {"metallicFactor": 0.0, "roughnessFactor": 0.7}}
            if alpha:
                entry["alphaMode"] = alpha
            if double:
                entry["doubleSided"] = True
            self.json.setdefault("materials", []).append(entry)
            self.materials[name] = len(self.json["materials"]) - 1
        return self.materials[name]

    def skeleton(self, skeleton):
        """Adds the bones in the T pose and the binding of the body as it was shaped."""
        top = self.node(name="Armature")
        joints = []
        for i, (t, r) in enumerate(skeleton.local_rest()):
            q = rig.matrix_quat(r)
            joints.append(self.node(top if skeleton.parents[i] < 0 else joints[skeleton.parents[i]], name=skeleton.names[i], translation=(t * self.scale).tolist(), rotation=q.tolist()))
        inverse = skeleton.inverse_binds() * 1.0
        inverse[:, :3, 3] *= self.scale
        binds = self.accessor(np.transpose(inverse, (0, 2, 1)).reshape(-1, 16), "MAT4")
        self.json.setdefault("skins", []).append({"name": "Skin", "joints": joints, "inverseBindMatrices": binds, "skeleton": joints[0]})
        self.joints, self.top = joints, top
        return joints


    def mesh(self, name, surfaces, skinned=True, parent=None, morph_names=None, **place):
        """Adds a mesh. A surface is a dict of positions, normals, uvs, triangles, material and maybe colors, joints, weights, morphs."""
        primitives = []
        for s in surfaces:
            attributes = {"POSITION": self.accessor(s["positions"] * self.scale, "VEC3", bounds=True, target=34962), "NORMAL": self.accessor(s["normals"], "VEC3", target=34962)}
            if "tangents" in s:
                attributes["TANGENT"] = self.accessor(s["tangents"], "VEC4", target=34962)
            if "uvs" in s:
                attributes["TEXCOORD_0"] = self.accessor(s["uvs"], "VEC2", target=34962)
            if "uvs2" in s:
                attributes["TEXCOORD_1"] = self.accessor(s["uvs2"], "VEC2", target=34962)
            if "colors" in s:
                attributes["COLOR_0"] = self.accessor(s["colors"], "VEC4", target=34962)
            if skinned:
                attributes["JOINTS_0"] = self.accessor(s["joints"], "VEC4", 5123, target=34962)
                attributes["WEIGHTS_0"] = self.accessor(s["weights"], "VEC4", target=34962)
            entry = {"attributes": attributes, "indices": self.accessor(np.asarray(s["triangles"]).reshape(-1), "SCALAR", 5125, target=34963), "material": s["material"]}
            if s.get("morphs") is not None:
                entry["targets"] = [{"POSITION": self.accessor(p * self.scale, "VEC3", bounds=True), "NORMAL": self.accessor(n, "VEC3")} for p, n in s["morphs"]]
            primitives.append(entry)
        mesh = {"name": name, "primitives": primitives}
        if morph_names:
            mesh["extras"] = {"targetNames": morph_names}
            mesh["weights"] = [0.0] * len(morph_names)
        self.json["meshes"].append(mesh)
        node = {"name": name, "mesh": len(self.json["meshes"]) - 1, **place}
        if skinned:
            node["skin"] = 0
            return self.node(self.top, **node)
        return self.node(parent, **node)

    def clip(self, name, times, rotations, root=None, bones=None):
        """Adds an animation: local rotations (frames, bones, 4) and hip positions (frames, 3). Bones says which ones, when it is not the first ones."""
        samplers, channels = [], []
        clock = self.accessor(np.asarray(times).reshape(-1, 1), "SCALAR", bounds=True)
        still = None
        for b in range(rotations.shape[1]):
            q = rotations[:, b].copy()
            for k in range(1, len(q)):
                if q[k] @ q[k - 1] < 0:
                    q[k] = -q[k]
            if np.abs(q - q[0]).max() < 1e-4:
                still = still if still is not None else self.accessor(np.asarray(times[:1]).reshape(-1, 1), "SCALAR", bounds=True)
                samplers.append({"input": still, "output": self.accessor(q[:1], "VEC4"), "interpolation": "LINEAR"})
            else:
                samplers.append({"input": clock, "output": self.accessor(q, "VEC4"), "interpolation": "LINEAR"})
            channels.append({"sampler": len(samplers) - 1, "target": {"node": self.joints[bones[b] if bones else b], "path": "rotation"}})
        if root is not None:
            samplers.append({"input": clock, "output": self.accessor(root, "VEC3"), "interpolation": "LINEAR"})
            channels.append({"sampler": len(samplers) - 1, "target": {"node": self.joints[0], "path": "translation"}})
        self.json.setdefault("animations", []).append({"name": name, "samplers": samplers, "channels": channels})

    def save(self, path):
        self.json["buffers"][0]["byteLength"] = self.size
        text = json.dumps(self.json, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + self.size))
            f.write(struct.pack("<II", len(text), 0x4E4F534A) + text)
            f.write(struct.pack("<II", self.size, 0x004E4942) + b"".join(self.parts))


def matrices_to_quats(m):
    """Many rotation matrices (..., 3, 3) as quaternions (..., 4)."""
    shape = m.shape[:-2]
    flat = m.reshape(-1, 3, 3)
    return np.stack([rig.matrix_quat(x) for x in flat]).reshape(*shape, 4)
