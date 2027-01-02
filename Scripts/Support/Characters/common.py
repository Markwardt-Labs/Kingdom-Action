"""The clips everybody shares, picked from the animation libraries and cut to what the game needs.

Run by build.py for the name "common"; writes Assets/Animations/Common.glb.
"""
import numpy as np

import glb
import motion
import rig

# Name in the game, then the parts it is put together from: library, clip, and from which second to which. A part that ends before it begins runs backward.
clips = [
    ("Idle", [(0, "Idle_Loop")]),
    ("Ready", [(0, "Sword_Idle")]),
    ("Walk", [(0, "Walk_Loop")]),
    ("Run", [(0, "Jog_Fwd_Loop")]),
    ("Sprint", [(0, "Sprint_Loop")]),
    ("Crouch", [(0, "Crouch_Idle_Loop")]),
    ("Swing", [(0, "Sword_Attack")]),
    ("Light1", [(1, "Sword_Regular_A"), (1, "Sword_Regular_A_Rec")]),
    ("Light2", [(1, "Sword_Regular_B"), (1, "Sword_Regular_B_Rec")]),
    ("Light3", [(1, "Sword_Regular_C")]),
    ("Lunge", [(1, "Sword_Dash_RM")]),
    ("Smash", [(1, "OverhandThrow")]),
    ("Block", [(1, "Sword_Block", 0.27, 0.62), (1, "Sword_Block", 0.62, 0.27)]),
    ("BlockDown", [(1, "Sword_Block", 0.62, 1.23)]),
    ("Hit", [(0, "Hit_Chest")]),
    ("HitHead", [(0, "Hit_Head")]),
    ("Knocked", [(1, "Hit_Knockback_RM")]),
    ("GetUp", [(1, "LayToIdle")]),
    ("Die", [(0, "Death01")]),
    ("Roll", [(0, "Roll_RM")]),
    ("Leap", [(1, "NinjaJump_Start")]),
    ("Airborne", [(1, "NinjaJump_Idle_Loop")]),
    ("Land", [(1, "NinjaJump_Land")]),
    ("Hop", [(0, "Jump_Start")]),
    ("HopLand", [(0, "Jump_Land")]),
    ("Climb", [(1, "ClimbUp_1m_RM")]),
    ("Push", [(0, "Push_Loop")]),
    ("Interact", [(0, "Interact")]),
    ("PickUp", [(0, "PickUp_Table")]),
    ("KneelDown", [(0, "Fixing_Kneeling", 0, 0.9)]),
    ("Kneel", [(0, "Fixing_Kneeling", 0.9, 4.1), (0, "Fixing_Kneeling", 4.1, 0.9)]),
    ("KneelUp", [(0, "Fixing_Kneeling", 4.1, 5.2)]),
    ("SitDown", [(0, "Sitting_Enter")]),
    ("Sit", [(0, "Sitting_Idle_Loop")]),
    ("SitTalk", [(0, "Sitting_Talking_Loop")]),
    ("SitUp", [(0, "Sitting_Exit")]),
    ("Talk", [(0, "Idle_Talking_Loop")]),
    ("FoldArms", [(1, "Idle_FoldArms_Loop")]),
    ("Yes", [(1, "Yes")]),
    ("No", [(1, "Idle_No_Loop")]),
    ("Call", [(1, "Idle_Rail_Call")]),
    ("Throw", [(1, "OverhandThrow")]),
    ("Hook", [(1, "Melee_Hook"), (1, "Melee_Hook_Rec")]),
    ("Rake", [(1, "Zombie_Scratch")]),
    ("Prowl", [(1, "Zombie_Idle_Loop")]),
    ("Shamble", [(1, "Zombie_Walk_Fwd_Loop")]),
    ("Guard", [(1, "Idle_Shield_Loop")]),
    ("GuardBroken", [(1, "Idle_Shield_Break")]),
    ("Bash", [(1, "Shield_OneShot")]),
    ("Charge", [(1, "Shield_Dash_RM")]),
    ("Chop", [(1, "TreeChopping_Loop")]),
]


# The library rolls with an empty hand, so a sword in it would go through the head, the floor and the knee. At these seconds the right arm is turned out
# by so many degrees, the blade points so far to the left (below zero to the right), and it trails the turn of the body by so many degrees.
roll_keys = np.array([
    (0.0, 0, 0.3, 0), (0.1, 6, 0.0, 0), (0.2, 10, -0.1, 0), (0.367, 9, -0.2, 0), (0.433, 6, -0.3, 10), (0.467, 5, -0.42, 20), (0.5, 4, -0.6, 25), (0.533, 4, -0.72, 15),
    (0.6, 4, -0.68, 0), (0.7, 10, -0.25, 0), (0.85, 11, -0.1, 0), (1.15, 9, -0.05, 0), (1.35, 0, 0.15, 0)])


def between(a, b, share=1.0):
    """The shortest turn that brings one direction toward another, as a matrix."""
    axis = np.cross(a, b)
    length = np.linalg.norm(axis)
    if length < 1e-6:
        return np.eye(3)
    half = np.arctan2(length, a @ b) * share / 2
    return rig.quat_matrix(np.array([*(axis / length * np.sin(half)), np.cos(half)]))


def clear_roll(rotations, rate=30):
    """Leads the sword of somebody who rolls past their own body and the floor. All other bones stay as they are."""
    rotations = rotations.copy()
    shoulder, arm, hand = (rig.index[n] for n in ("RightShoulder", "RightUpperArm", "RightHand"))
    times = np.arange(len(rotations)) / rate
    outs, sides, lags = (np.interp(times, roll_keys[:, 0], roll_keys[:, i]) for i in (1, 2, 3))
    # Keys meet in corners; a short average rounds them off.
    outs, sides, lags = (np.convolve(np.pad(v, 1, mode="edge"), (0.25, 0.5, 0.25), "valid") for v in (outs, sides, lags))
    share = np.clip(np.minimum(times / 0.1, (times[-1] - times) / 0.25), 0, 1)
    share = share * share * (3 - 2 * share)

    def turned(frame, bone):
        own = rig.quat_matrix(rotations[frame, bone])
        return own if rig.parents[bone] < 0 else turned(frame, rig.parents[bone]) @ own

    for f in range(len(rotations)):
        blade = turned(f, hand)[:, 2]
        above, now = turned(f, shoulder), turned(f, arm)
        along = now[:, 1]
        out = np.array((-1.0, 0, 0))
        reach = np.arccos(np.clip(along @ out, -1, 1))
        rotations[f, arm] = rig.matrix_quat(above.T @ between(along, out, min(np.radians(outs[f]) * share[f] / max(reach, 1e-3), 1)) @ now)
        lag = np.radians(lags[f])
        y, z = blade[1] * np.cos(lag) + blade[2] * np.sin(lag), blade[2] * np.cos(lag) - blade[1] * np.sin(lag)
        goal = np.array((sides[f], *(np.array((y, z)) / np.hypot(y, z) * np.sqrt(1 - sides[f] ** 2))))
        now = turned(f, hand)
        blade = between(blade, goal, share[f]) @ blade
        rotations[f, hand] = rig.matrix_quat(turned(f, rig.parents[hand]).T @ between(now[:, 2], blade) @ now)
    return rotations


def cut(times, rotations, roots, start, end, rate=30):
    """A part of a clip, backward when it ends before it begins."""
    count = max(int(round(abs(end - start) * rate)), 1) + 1
    at = np.clip(np.linspace(start, end, count) * rate, 0, len(times) - 1)
    low = np.floor(at).astype(int)
    high = np.minimum(low + 1, len(times) - 1)
    t = (at - low)[:, None]
    a, b = rotations[low], rotations[high]
    b = np.where((a * b).sum(-1, keepdims=True) < 0, -b, b)
    turned = a * (1 - t[..., None]) + b * t[..., None]
    return turned / np.linalg.norm(turned, axis=-1, keepdims=True), roots[low] * (1 - t) + roots[high] * t


def write(path, libraries, rate=30):
    out = glb.Glb()
    out.skeleton(motion.Standard(libraries[0]))
    speck = {"positions": np.zeros((3, 3)), "normals": np.tile((0.0, 1.0, 0.0), (3, 1)), "triangles": [0, 1, 2], "joints": np.zeros((3, 4)), "weights": np.tile((1.0, 0, 0, 0), (3, 1)), "material": out.material("Speck")}
    out.mesh("Speck", [speck])
    for name, parts in clips:
        turned, places = [], []
        for number, clip, *span in parts:
            library = libraries[number]
            times, rotations, roots = motion.convert(library, clip, rate)
            start, end = span or (0, library.length(clip))
            rotations, roots = cut(times, rotations, roots, start, end, rate)
            if places:
                # A part goes on from where the one before it has taken the body.
                shift = (places[-1][-1] - roots[0]) * (1, 0, 1)
                rotations, roots = rotations[1:], roots[1:] + shift
            turned.append(rotations)
            places.append(roots)
        rotations, roots = np.concatenate(turned), np.concatenate(places)
        if name == "Roll":
            rotations = clear_roll(rotations, rate)
        out.clip(name, np.arange(len(roots)) / rate, rotations, roots)
    out.save(path)
    print(f"common: {len(clips)} clips")
