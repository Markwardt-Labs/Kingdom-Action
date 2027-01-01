"""How people sit on a log by the fire: the hips down on the wood, the forearms laid on the thighs, and hands that hang, hold or rest.

Supports build.py and is not run directly. Runs inside Blender. Works with the poses of act.py; lengths are meters as the body stands in the game unless they are told otherwise.
"""
import math

import numpy as np

import rig
from act import I, change
from surface import unit


class Seat:
    """A log of a certain height under one body. The hips are that far behind the middle of the clip that the game has them over the middle of the log."""

    def __init__(self, f, top=0.44, behind=0.17):
        self.f, self.top, self.behind = f, top, behind
        # How high over the line from hip to knee the elbow lies when the forearm rests on the thigh, for each side.
        self.lifts = {}

    def share(self, meters):
        return meters / self.f.height

    def foot(self, x, z, yaw=0.0, pitch=0.0, knee=0.0):
        """A foot on the ground. Knee says how far the knee falls to the side, to the left if it is positive."""
        return dict(at=(self.share(x), self.share(z)), yaw=yaw, pitch=pitch, lift=0.0, pole=(knee, 0, 1))

    def sat(self, **more):
        """A pose that sits: down or up until what he sits on is exactly as high as the log. Only the skin over it counts, not the thighs that reach out in front."""
        f = self.f
        pose = change(f.rest, **{"hips": (0.0, self.share(-0.40), self.share(-self.behind)), **more})
        order, w, local = f.cloud("seat", 2400)
        for _ in range(3):
            D, root = f.who.solve(pose)
            placed = f.posed((order, w, local), D, root)
            low = placed[placed[:, 2] < root[2] + self.share(0.10) * f.who.tall][:, 1].min()
            x, y, z = pose["hips"]
            pose = change(pose, hips=(x, y - low / f.who.tall + self.share(self.top), z))
        return pose

    def laid(self, pose, side, lift, inward, droop, aside):
        """The same pose with a forearm along the thigh. The elbow is where the upper arm meets a line over the thigh; inward and droop turn the forearm from there toward the other knee and down. Inward is degrees, or a tuple of how far the wrist then is from the middle of the body. Aside moves the elbow off the line, outward."""
        who, s = self.f.who, 1 if side == "Left" else -1
        for _ in range(3):
            D, root = who.solve(pose)
            spots = who.spots(D, root)
            shoulder, hip, knee = (spots[I[f"{side}{bone}"]] for bone in ("UpperArm", "UpperLeg", "LowerLeg"))
            a, b = (np.linalg.norm(who.t[I[f"{side}{end}"]] - who.t[I[f"{side}{start}"]]) for start, end in (("UpperArm", "LowerArm"), ("LowerArm", "Hand")))
            along = unit(knee - hip)
            out = unit(np.cross((0, 1.0, 0), along)) * s
            above = unit(np.cross(along, out) * s)
            above = above * np.sign(above[1])
            start = hip + above * lift + out * aside / self.f.p.stature
            # Of the two places on the line the one nearer to the knee.
            half = along @ (start - shoulder)
            rest = half * half - ((start - shoulder) @ (start - shoulder)) + a * a
            self.short = max(-rest, 0.0) ** 0.5
            elbow = start + along * (-half + math.sqrt(max(rest, 0.0)))
            drop = math.radians(droop)
            if isinstance(inward, tuple):
                # Turned until the wrist is as far to the side as it is told.
                x = [abs((elbow + ((along * math.cos(k) - out * math.sin(k)) * math.cos(drop) - above * math.sin(drop)) * b)[0] * s - self.share(inward[0]) * who.tall) for k in np.radians(np.arange(-10, 60))]
                turn = math.radians(int(np.argmin(x)) - 10)
            else:
                turn = math.radians(inward)
            way = (along * math.cos(turn) - out * math.sin(turn)) * math.cos(drop) - above * math.sin(drop)
            wrist = elbow + way * b
            pose = change(pose, **{side.lower(): dict(at=tuple(wrist / who.tall), pole=tuple(unit(elbow - (shoulder + wrist) / 2)), on="world", hips=0.0, head=0.0)})
        self.way, self.out, self.elbow = way, out, (elbow - hip) @ along / np.linalg.norm(knee - hip)
        return pose

    def rested(self, pose, side, inward=8.0, droop=4.0, aside=0.0, hang=35.0, curl=0.0, palm=0.0, grip=0.35, deep=0.006):
        """A pose whose forearm rests on the thigh. Hang is how far the hand drops from the line of the forearm, curl turns it inward and palm rolls it from looking down toward looking at the other hand, all in degrees.
        The first time it lowers the arm until the sleeve touches the leg; after that the arm follows wherever chest and knee go."""
        if side not in self.lifts:
            self.lifts[side] = self.lowered(pose, side, inward, droop, aside) - deep / self.f.p.stature
            self.laid(pose, side, self.lifts[side], inward, droop, aside)
            print(f"  {self.f.p.name} rests the {side.lower()} elbow at {self.elbow:.2f} of the thigh, {self.lifts[side] * 100:.1f} cm over the bone" + (f", {self.short * 100:.1f} cm too far away" if self.short > 0.001 else ""))
        now = self.laid(pose, side, self.lifts[side], inward, droop, aside)
        h, c, r = (math.radians(x) for x in (hang, curl, palm))
        way, inner = self.way, -self.out
        inner = unit(inner - way * (inner @ way))
        down = np.array([0, -1.0, 0])
        down = unit(down - way * (down @ way) - inner * (down @ inner))
        fingers = (way * math.cos(c) + inner * math.sin(c)) * math.cos(h) + down * math.sin(h)
        thumb = inner * math.cos(r) - down * math.sin(r)
        thumb = unit(thumb - fingers * (thumb @ fingers))
        return change(now, **{side.lower(): dict(fingers=tuple(fingers), thumb=tuple(thumb), grip=grip, thumb_grip=1.0, point=0.0)})

    def lowered(self, pose, side, inward, droop, aside):
        """How high the elbow has to be over the bone of the thigh for the forearm to touch what covers it."""
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree

        f = self.f
        surface, faces = f.covering(("Hips", f"{side}UpperLeg"))
        arm, _ = f.covering((f"{side}LowerArm",))
        D, root = f.who.solve(pose)
        tree = BVHTree.FromPolygons([Vector(q) for q in f.posed(surface, D, root)], faces)
        lift = 0.30
        for _ in range(60):
            D, root = f.who.solve(self.laid(pose, side, lift, inward, droop, aside))
            points = f.posed(arm, D, root)
            free = min(tree.find_nearest(Vector(q))[3] for q in points[:: max(len(points) // 500, 1)])
            if free < 0.0015 or lift < 0.03:
                break
            lift -= max(free * 0.9, 0.001)
        return lift

    def spot(self, pose, bone):
        """Where a joint is, in shares of the height."""
        return self.f.where(pose, bone)
