"""The skeleton every person of the game shares, and how a body is bound to it.

Supports build.py and is not run directly. All bodies rest in the same T pose with the same bone rotations and differ only in where their joints
are, so a clip made for one plays on all. The base mesh stands with its arms lowered; its bones are turned from there into the T pose.
"""
import json
import struct

import numpy as np

sides = ("l", "r")
fingers = {"thumb": ("Thumb", ("Metacarpal", "Proximal", "Distal")), "index": ("Index", ("Proximal", "Intermediate", "Distal")), "middle": ("Middle", ("Proximal", "Intermediate", "Distal")),
           "ring": ("Ring", ("Proximal", "Intermediate", "Distal")), "pinky": ("Little", ("Proximal", "Intermediate", "Distal"))}


def bone_table():
    """Name, parent, the base rig's name, the first library's name, all in an order in which parents come first."""
    rows = [("Hips", None, "pelvis", "DEF-hips"), ("Spine", "Hips", "spine_01", "DEF-spine.001"), ("Chest", "Spine", "spine_02", "DEF-spine.002"),
            ("UpperChest", "Chest", "spine_03", "DEF-spine.003"), ("Neck", "UpperChest", "neck_01", "DEF-neck"), ("Head", "Neck", "head", "DEF-head")]
    for s in sides:
        side, u = ("Left", "L") if s == "l" else ("Right", "R")
        rows += [(f"{side}Shoulder", "UpperChest", f"clavicle_{s}", f"DEF-shoulder.{u}"), (f"{side}UpperArm", f"{side}Shoulder", f"upperarm_{s}", f"DEF-upper_arm.{u}"),
                 (f"{side}LowerArm", f"{side}UpperArm", f"lowerarm_{s}", f"DEF-forearm.{u}"), (f"{side}Hand", f"{side}LowerArm", f"hand_{s}", f"DEF-hand.{u}")]
        for finger, (name, parts) in fingers.items():
            parent = f"{side}Hand"
            for i, part in enumerate(parts):
                first = f"DEF-thumb.0{i + 1}.{u}" if finger == "thumb" else f"DEF-f_{finger}.0{i + 1}.{u}"
                rows.append((f"{side}{name}{part}", parent, f"{finger}_0{i + 1}_{s}", first))
                parent = f"{side}{name}{part}"
        rows += [(f"{side}UpperLeg", "Hips", f"thigh_{s}", f"DEF-thigh.{u}"), (f"{side}LowerLeg", f"{side}UpperLeg", f"calf_{s}", f"DEF-shin.{u}"),
                 (f"{side}Foot", f"{side}LowerLeg", f"foot_{s}", f"DEF-foot.{u}"), (f"{side}Toes", f"{side}Foot", f"ball_{s}", f"DEF-toe.{u}")]
    return rows


table = bone_table()
names = [r[0] for r in table]
index = {n: i for i, n in enumerate(names)}
parents = [index[r[1]] if r[1] else -1 for r in table]
base_names = [r[2] for r in table]
first_names = [r[3] for r in table]


def frame(y, z):
    """A rotation whose Y axis is y and whose Z axis is as near to z as it can be."""
    y = np.asarray(y, float) / np.linalg.norm(y)
    x = np.cross(y, z)
    x /= np.linalg.norm(x)
    return np.stack([x, y, np.cross(x, y)], 1)


def rest_rotation(name):
    """The rotation of a bone in the T pose, the same for every body."""
    side = 1 if name.startswith("Left") else -1
    if any(w in name for w in ("Shoulder", "Arm", "Hand", "Thumb", "Index", "Middle", "Ring", "Little")):
        return frame((side, 0, 0), (0, 0, 1))
    if name.endswith("Leg"):
        return frame((0, -1, 0), (0, 0, 1))
    if name.endswith(("Foot", "Toes")):
        return frame((0, 0, 1), (0, 1, 0))
    return np.eye(3)


rest = np.stack([rest_rotation(n) for n in names])
# The child whose joint a bone points at.
aims = {}
for i, p in enumerate(parents):
    if p >= 0 and names[p] not in aims:
        aims[names[p]] = names[i]
aims.update({"Hips": "Spine", "UpperChest": "Neck", "LeftHand": "LeftMiddleProximal", "RightHand": "RightMiddleProximal"})


def swing(a, b):
    """The shortest rotation from direction a to direction b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), float(a @ b)
    if c < -0.99999:
        return -np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


class Library:
    """The skeleton and clips of one of the two animation libraries."""

    def __init__(self, path, column):
        data = open(path, "rb").read()
        length = struct.unpack("<I", data[12:16])[0]
        self.json = json.loads(data[20:20 + length])
        self.bin = data[28 + length:]
        self.nodes = self.json["nodes"]
        self.parent = {}
        for i, node in enumerate(self.nodes):
            for c in node.get("children", []):
                self.parent[c] = i
        by_name = {n.get("name"): i for i, n in enumerate(self.nodes)}
        self.bones = [by_name.get(r[column], by_name.get(r[column].replace("head", "Head"))) for r in table]
        self.clips = {a["name"]: a for a in self.json["animations"]}
        # The first library keeps its T pose at the first frame, the second one all along its clip.
        self.t_rotations, self.t_positions = self.pose("A_TPose", 0)
        aim = {}
        for name in names:
            child = aims.get(name)
            if child:
                aim[name] = self.t_positions[index[child]] - self.t_positions[index[name]]
        self.aim = aim

    def read(self, i):
        a = self.json["accessors"][i]
        view = self.json["bufferViews"][a["bufferView"]]
        count = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(self.bin, np.float32, a["count"] * count, start).reshape(a["count"], count).astype(np.float64)

    def length(self, clip):
        return max(self.json["accessors"][s["input"]]["max"][0] for s in self.clips[clip]["samplers"])

    def pose(self, clip, time):
        """Global rotations and positions of the shared bones at a time."""
        local = {}
        animation = self.clips[clip]
        if "cache" not in animation:
            animation["cache"] = [(c["target"]["node"], c["target"]["path"], self.read(animation["samplers"][c["sampler"]]["input"])[:, 0], self.read(animation["samplers"][c["sampler"]]["output"])) for c in animation["channels"]]
        for node, path, times, values in animation["cache"]:
            k = int(np.clip(np.searchsorted(times, time) - 1, 0, max(len(times) - 2, 0)))
            if len(times) == 1:
                value = values[0]
            else:
                f = np.clip((time - times[k]) / max(times[k + 1] - times[k], 1e-9), 0, 1)
                a, b = values[k], values[k + 1]
                if path == "rotation":
                    if a @ b < 0:
                        b = -b
                    value = a * (1 - f) + b * f
                    value = value / np.linalg.norm(value)
                else:
                    value = a * (1 - f) + b * f
            local.setdefault(node, {})[path] = value
        done = {}

        def total(i):
            if i in done:
                return done[i]
            n, own = self.nodes[i], local.get(i, {})
            t = np.array(own.get("translation", n.get("translation", (0, 0, 0))), float)
            r = quat_matrix(np.array(own.get("rotation", n.get("rotation", (0, 0, 0, 1))), float))
            if i in self.parent:
                pr, pt = total(self.parent[i])
                r, t = pr @ r, pt + pr @ t
            done[i] = (r, t)
            return done[i]

        both = [total(i) for i in self.bones]
        return np.stack([b[0] for b in both]), np.stack([b[1] for b in both])


def quat_matrix(q):
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def matrix_quat(m):
    """A rotation matrix as a quaternion x, y, z, w."""
    t = np.trace(m)
    if t > 0:
        s = np.sqrt(t + 1) * 2
        q = ((m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4)
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = np.sqrt(1 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        q = (s / 4, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s)
    elif m[1, 1] > m[2, 2]:
        s = np.sqrt(1 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        q = ((m[0, 1] + m[1, 0]) / s, s / 4, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s)
    else:
        s = np.sqrt(1 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
        q = ((m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, s / 4, (m[1, 0] - m[0, 1]) / s)
    q = np.array(q)
    return q / np.linalg.norm(q)


class Skeleton:
    """Where the joints of one body are, as it was shaped and in the T pose, and the turn of every bone between the two."""

    def __init__(self, human, aim):
        spots = []
        for base in base_names:
            head = human.source.rig[base]["head"]
            spots.append(human.joint(head["cube_name"]) if head["strategy"] == "CUBE" else human.v[head["vertex_indices"]].mean(axis=0))
        self.shaped = np.stack(spots)
        self.names, self.parents, self.rest = list(names), list(parents), rest.copy()
        self.bind(aim)

    def bind(self, aim):
        count = len(names)
        self.turn = np.stack([np.eye(3)] * count)
        self.t = self.shaped.copy()
        for i, name in enumerate(names):
            p = parents[i]
            turn = self.turn[p] if p >= 0 else np.eye(3)
            side = 1 if name.startswith("Left") else -1
            child = aims.get(name)
            limb = any(w in name for w in ("Arm", "Hand", "Leg", "Thumb", "Index", "Middle", "Ring", "Little"))
            if limb and name.endswith("Hand"):
                # The palm is turned to face the floor, as in the library.
                along = self.shaped[index[child]] - self.shaped[i]
                other = "Left" if side > 0 else "Right"
                across = self.shaped[index[other + "IndexProximal"]] - self.shaped[index[other + "LittleProximal"]]
                turn = frame(aim[name], (0, 0, 1)) @ frame(along, across).T
            elif limb and child in index:
                along = self.shaped[index[child]] - self.shaped[i]
                turn = swing(turn @ along, aim[name]) @ turn
            elif name.endswith(("Foot", "Toes")):
                turn = np.eye(3)
            self.turn[i] = turn
            if p >= 0:
                self.t[i] = self.t[p] + self.turn[p] @ (self.shaped[i] - self.shaped[p])
        self.hip_height = self.t[0][1]

    def add(self, name, parent, position, rotation=None):
        """Adds a bone of this body alone. The position is on the body as shaped, the rotation the global one in the T pose."""
        p = self.names.index(parent)
        self.names.append(name)
        self.parents.append(p)
        self.rest = np.concatenate([self.rest, [np.eye(3) if rotation is None else rotation]])
        self.turn = np.concatenate([self.turn, [self.turn[p]]])
        self.t = np.concatenate([self.t, [self.t[p] + self.turn[p] @ (np.asarray(position) - self.shaped[p])]])
        self.shaped = np.concatenate([self.shaped, [np.asarray(position, float)]])
        return len(self.names) - 1

    def halve(self, name):
        """Adds a bone at the joint of another one that the game turns half as far as that, so that the skin around a joint can bend with it. It rests as the other one stands on the body as shaped, from where both turn away."""
        i = self.names.index(name)
        p = self.parents[i]
        return self.add(f"Half_{name}", self.names[p], self.shaped[i], self.rest[p] @ self.shaped_rotation(p).T @ self.shaped_rotation(i))

    def shaped_rotation(self, i):
        """The rotation of a bone on the body as shaped."""
        return self.turn[i].T @ self.rest[i]

    def local_rest(self):
        """Translation and rotation of each bone below its parent in the T pose."""
        out = []
        for i, p in enumerate(self.parents):
            if p < 0:
                out.append((self.t[i], self.rest[i]))
            else:
                out.append((self.rest[p].T @ (self.t[i] - self.t[p]), self.rest[p].T @ self.rest[i]))
        return out

    def inverse_binds(self):
        """What takes a vertex of the body as shaped into the space of each bone."""
        out = []
        for i in range(len(self.names)):
            r = self.shaped_rotation(i)
            m = np.eye(4)
            m[:3, :3] = r.T
            m[:3, 3] = -r.T @ self.shaped[i]
            out.append(m)
        return np.stack(out)

    def pose(self, rotations, root):
        """Joint positions for global bone rotations and a place of the hips."""
        spots = np.zeros((len(names), 3))
        for i, p in enumerate(parents):
            spots[i] = root if p < 0 else spots[p] + rotations[p] @ rest[p].T @ (self.t[i] - self.t[p])
        return spots
