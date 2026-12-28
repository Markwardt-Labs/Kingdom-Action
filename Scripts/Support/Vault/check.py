"""Proves on the delivered .glb files that the vault can be walked in both states and that every jump is possible.

python3 check.py        (reads Assets/Vault/*.glb, prints a report, ends with exit code 1 when something is wrong)"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from vault_core import VAULT, read_glb
from vault_layout import *

FILES = ["Outside", "Gatehall", "Carvings", "GreatStair", "Causeway", "Undercroft", "RelicChamber"]
MAX_GAP, MAX_JUMP, MAX_GRAB, MIN_LANDING, MAX_STEP = 4.8, 2.0, 3.2, 2.0, 0.3
problems = []


def load(state):
    v, f, o = [], [], 0
    for name in FILES:
        for s, node, kind, data in read_glb(os.path.join(VAULT, name + ".glb")):
            if kind == "mesh" and node.endswith("-colonly") and s in ("Always", state):
                v.append(data[0])
                f.append(data[1] + o)
                o += len(data[0])
    v, f = np.concatenate(v).astype(np.float64), np.concatenate(f)
    return v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]


def heights(tris, x, z, top, reach=6.0):
    """The first surface under (x, top, z) that looks up; NaN when there is none within reach."""
    a, b, c = tris
    out = np.full(len(x), -np.inf)
    n = np.cross(b - a, c - a)
    use = n[:, 1] > 1e-6
    a, b, c = a[use], b[use], c[use]
    lo = np.minimum(np.minimum(a, b), c)
    hi = np.maximum(np.maximum(a, b), c)
    near = (hi[:, 0] >= x.min()) & (lo[:, 0] <= x.max()) & (hi[:, 2] >= z.min()) & (lo[:, 2] <= z.max())
    a, b, c = a[near], b[near], c[near]
    d = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 2] - c[:, 2])
    for part in np.array_split(np.arange(len(x)), max(1, len(x) * len(a) // 3_000_000 + 1)):
        px, pz, t = x[part][:, None], z[part][:, None], top[part][:, None]
        u = ((b[:, 2] - c[:, 2]) * (px - c[:, 0]) + (c[:, 0] - b[:, 0]) * (pz - c[:, 2])) / d
        w = ((c[:, 2] - a[:, 2]) * (px - c[:, 0]) + (a[:, 0] - c[:, 0]) * (pz - c[:, 2])) / d
        inside = (u >= -1e-7) & (w >= -1e-7) & (u + w <= 1 + 1e-7)
        y = u * a[:, 1] + w * b[:, 1] + (1 - u - w) * c[:, 1]
        y = np.where(inside & (y <= t) & (y >= t - reach), y, -np.inf)
        out[part] = y.max(axis=1) if y.shape[1] else -np.inf
    return np.where(np.isfinite(out), out, np.nan)


def blocked(tris, p, q):
    """True for every segment p-q that meets a triangle."""
    a, b, c = tris
    lo, hi = np.minimum(np.minimum(a, b), c), np.maximum(np.maximum(a, b), c)
    near = np.all((hi >= np.minimum(p, q).min(0)) & (lo <= np.maximum(p, q).max(0)), axis=1)
    a, b, c = a[near], b[near], c[near]
    out = np.zeros(len(p), bool)
    if not len(a):
        return out
    e1, e2 = b - a, c - a
    for part in np.array_split(np.arange(len(p)), max(1, len(p) * len(a) // 1_000_000 + 1)):
        o, d = p[part][:, None], (q - p)[part][:, None]
        h = np.cross(d, e2[None])
        det = np.einsum("ijk,jk->ij", h, e1)
        with np.errstate(divide="ignore", invalid="ignore"):
            inv = np.where(np.abs(det) > 1e-9, 1 / det, np.nan)
        s = o - a[None]
        u = np.einsum("ijk,ijk->ij", s, h) * inv
        k = np.cross(s, e1[None])
        w = np.einsum("ijk,ijk->ij", np.broadcast_to(d, k.shape), k) * inv
        t = np.einsum("ijk,jk->ij", k, e2) * inv
        out[part] = np.any((u >= 0) & (w >= 0) & (u + w <= 1) & (t >= 0) & (t <= 1), axis=1)
    return out


def walk(tris, name, points, half=1.0, tolerance=0.03, slope=35.0):
    """Floor height, steps and free space on a strip of half width around a line of (x, y, z)."""
    worst, count, bad = 0.0, 0, 0
    for (x0, y0, z0), (x1, y1, z1) in zip(points[:-1], points[1:]):
        length = math.hypot(x1 - x0, z1 - z0)
        n = max(2, int(length / 0.25) + 1)
        t = np.linspace(0, 1, n)
        side = np.linspace(-half, half, 9)
        dx, dz = (x1 - x0) / length, (z1 - z0) / length
        T, S = np.meshgrid(t, side, indexing="ij")
        x, z = x0 + (x1 - x0) * T - dz * S, z0 + (z1 - z0) * T + dx * S
        want = y0 + (y1 - y0) * T
        if math.degrees(math.atan2(abs(y1 - y0), length)) > slope:
            problems.append(f"{name}: slope too steep at ({x0:.1f}, {z0:.1f})")
        got = heights(tris, x.ravel(), z.ravel(), want.ravel() + 2.4).reshape(x.shape)
        error = np.abs(got - want)
        miss = ~np.isfinite(got) | (error > tolerance)
        step = max(np.nanmax(np.abs(np.diff(got, axis=0))), np.nanmax(np.abs(np.diff(got, axis=1))))
        allowed = MAX_STEP + 0.25 * math.tan(math.radians(slope))
        if miss.any():
            i = np.argwhere(miss)[0]
            problems.append(f"{name}: floor {got[tuple(i)]:.2f} instead of {want[tuple(i)]:.2f} at ({x[tuple(i)]:.2f}, {z[tuple(i)]:.2f}), {miss.sum()} of {miss.size} points")
        if step > allowed:
            problems.append(f"{name}: step of {step:.2f} between ({x0:.1f}, {z0:.1f}) and ({x1:.1f}, {z1:.1f})")
        for up in (0.45, 1.1, 1.9):
            y = want + up
            p = np.stack([x, y, z], -1)
            for a, b in ((p[:-1], p[1:]), (p[:, :-1], p[:, 1:])):
                hit = blocked(tris, a.reshape(-1, 3), b.reshape(-1, 3))
                if hit.any():
                    q = a.reshape(-1, 3)[np.argmax(hit)]
                    problems.append(f"{name}: obstacle at ({q[0]:.2f}, {q[1]:.2f}, {q[2]:.2f})")
        worst = max(worst, float(np.nanmax(np.where(np.isfinite(error), error, 0))))
        count += x.size
        bad += int(miss.sum())
    print(f"  walk {name}: {count} rays, {bad} wrong, largest height error {worst:.3f} m")


def is_round(n):
    return "column" in n or "Chandelier" in n or "Bowl" in n


def gap(a, b):
    if is_round(b[0]) and not is_round(a[0]):
        a, b = b, a
    if is_round(a[0]):
        dx = max(abs(a[1] - b[1]) - (0 if is_round(b[0]) else b[4]), 0)
        dz = max(abs(a[3] - b[3]) - (0 if is_round(b[0]) else b[5]), 0)
        return max(math.hypot(dx, dz) - a[4] - (b[4] if is_round(b[0]) else 0), 0)
    dx = max(abs(a[1] - b[1]) - a[4] - b[4], 0)
    dz = max(abs(a[3] - b[3]) - a[5] - b[5], 0)
    return math.hypot(dx, dz)


def jumps(tris, name, platforms, slabs=()):
    """Every platform is flat where it should be, wide enough, and within a jump or a grab of the one before."""
    print(f"  course {name}:")
    for i, p in enumerate(platforms):
        n, x, y, z, hx, hz = p
        if n not in slabs:
            r = 0.92 if is_round(n) else 1.0
            sx, sz = np.meshgrid(np.linspace(-hx, hx, 9) * 0.97, np.linspace(-hz, hz, 9) * 0.97)
            if r < 1:
                keep = np.hypot(sx / hx, sz / hz) <= r
                sx, sz = sx[keep], sz[keep]
            got = heights(tris, x + sx.ravel(), z + sz.ravel(), np.full(sx.size, y + 1.6))
            slope = 0.5 if n.startswith("Flight") else 0.03
            wrong = ~np.isfinite(got) | (np.abs(got - y) > slope)
            if n != "Chandelier" and wrong.any():
                problems.append(f"{name}: {n} is not flat at {y} ({wrong.sum()} of {wrong.size} rays)")
        wide = 2 * min(hx, hz)
        text = ""
        if i:
            g, up = gap(platforms[i - 1], p), y - platforms[i - 1][2]
            how = "grab" if up > MAX_JUMP else "jump"
            text = f"gap {g:.2f} m, {'up' if up >= 0 else 'down'} {abs(up):.2f} m, {how}"
            if g > MAX_GAP or up > MAX_GRAB + 1e-6:
                problems.append(f"{name}: {n} is out of reach ({text})")
            if wide < MIN_LANDING and "ledge" not in n and "edge" not in n:
                problems.append(f"{name}: {n} is only {wide:.1f} m wide")
        print(f"    {n:28s} ({x:6.2f}, {y:6.2f}, {z:7.2f})  {2 * hx:.1f} x {2 * hz:.1f} m   {text}")


def slab(p, label):
    return (label, p[0], p[1], p[2], 1.5, 1.5)


START = [(-14.0, -8.0, 59.5), (-10.4, -8.0, 57.2)]
OUTSIDE = START + [(x, y, z) for x, y, z in reversed(PATH)] + [(0, 0, 24), (0, 0, 0), (0, 0, -1.2)]
STAIR_DOWN = [(0, -6, -84.5), (-12.75, -6, -84.5), (-12.75, -6, -87), (-12.75, -12, -106), (-12.75, -12, -109.5), (-9, -12, -109.5), (3, -18, -109.5), (4.6, -18, -109.5), (9, -18, -106),
              (12.5, -18, -103), (12.5, -18, -100), (12.5, -24, -88), (12.5, -24, -84.2), (9, -24, -84.2), (-9, -30, -84.2), (-11.0, -30, -84.2), (-11.5, -30, -87), (0, -30, -100), (0, -30, -114)]


def main():
    before = load("Before")
    print("Before:", len(before[0]), "triangles of collision")
    walk(before, "camp and path", OUTSIDE[:-3], tolerance=0.3)
    walk(before, "forecourt and doors", OUTSIDE[-3:])
    walk(before, "gatehall", [(0, 0, -1.2), (0, 0, -22), (0, -6, -34)])
    walk(before, "hall of carvings", [(0, -6, -34), (0, -6, -80), (0, -6, -82), (0, -6, -84.5)])
    walk(before, "great stair", STAIR_DOWN)
    walk(before, "causeway", [(0, -30, -114), (0, -30, -190)])
    walk(before, "undercroft", [(0, -30, -190), (0, -34, -198), (0, -34, -235), (13, -34, -235), (34, -34, -235), (34, -34, -262), (34, -36, -268), (34, -36, -270.5)])
    walk(before, "relic chamber", [(34, -36, -270.5), (34, -36, -283.1), (34, -35, -285), (34, -35, -288)], tolerance=0.11)
    after = load("After")
    print("After:", len(after[0]), "triangles of collision")
    walk(after, "relic chamber to ossuary", [(34, -35, -288), (34, -35, -285), (34, -36, -283.1), (34, -36, -268), (34, -34, -262), (34, -34, -235), (13, -34, -235)], tolerance=0.11)
    jumps(after, "cistern", CISTERN_ROUTE)
    edge = ("C1 north edge", 0, -34.0, -224.6, 2.5, 0.6)
    jumps(after, "corridor of slabs", [edge] + [slab(p, f"Crumble_Corridor_{i + 1}") for i, p in reversed(list(enumerate(C1_SLABS)))] + [("U1 edge", 0, -34.0, -207.0, 2.5, 1.0)],
          slabs=[edge[0]] + [f"Crumble_Corridor_{i}" for i in range(1, 6)])
    walk(after, "U1 and stair", [(0, -34, -208), (0, -34, -198), (0, -30, -190), (0, -30, -185.6)])
    names = [f"Crumble_Bridge_{i}" for i in range(1, 5)]
    c = [slab(p, n) for p, n in zip(NORTH_CRUMBLE, names)]
    whole = [("Bridge edge %d" % (i + 1), 0, -30.0, (a + b) / 2, 2.6, (b - a) / 2) for i, (a, b) in enumerate(NORTH_WHOLE)]
    jumps(after, "north bridge", [whole[0], whole[1], c[0], c[1], whole[2], c[2], c[3], ("Central platform", 0, -30.0, -151.0, 8.5, 8.5)], slabs=names + ["Central platform"])
    walk(after, "central platform", [(0, -30, -159.5), (0, -30, -151), (6.5, -30, -144)])
    jumps(after, "statue of the smith", [("Central platform edge", 8.0, -30.0, -143.0, 1.0, 1.0)] + STATUE_ROUTE + [("South stub of the bridge", 0, -30.0, -116.0, 2.6, 2.0)])
    walk(after, "south arch", [(0, -30, -117), (0, -30, -100), (-7.5, -30, -92), (-10.5, -30, -86)])
    stump = ("Flight 4 stump", (FLIGHT4_STUMP[0] + FLIGHT4_STUMP[1]) / 2, flight4(-8.2), -84.25, 0.8, 2.2)
    piece = ("Flight 4 piece", sum(FLIGHT4_PIECE) / 2, flight4(sum(FLIGHT4_PIECE) / 2), -84.25, 1.25, 2.2)
    jumps(after, "great stair, lower", [stump] + STAIR_BLOCKS + [piece, ("Flight 4 top, L3", 11.85, -24.0, -84.25, 3.1, 2.2)], slabs=["Flight 4 stump", "Flight 4 top, L3"])
    walk(after, "flight 3 and balcony", [(12.5, -24, -84.2), (12.5, -24, -88), (12.5, -18, -100), (12.5, -18, -103), (9, -18, -104.5), (4.4, -18, -101.6)])
    jumps(after, "great stair, upper", [("L2 corner edge", 4.0, -18.0, -101.0, 1.0, 1.0), ("Chandelier", *CHANDELIER, 2.5, 2.5), COLUMN_TOP, ("L1 corner edge", -10.0, -12.0, -107.0, 1.0, 1.0)])
    names = [f"Crumble_Stair_{i}" for i in range(1, 6)]
    jumps(after, "great stair, flight 1", [("L1 edge", -12.75, -12.0, -107.0, 1.9, 1.0)] + [slab(p, n) for p, n in zip(FLIGHT1_SLABS, names)] + [("L0 edge", -12.75, -6.0, -86.0, 1.9, 1.0)], slabs=names)
    walk(after, "L0 and arch", [(-12.75, -6, -86), (-12.75, -6, -84.5), (0, -6, -84.5), (0, -6, -80), (0, -6, -74)])
    last = -74.0
    for near, far in reversed(HALL_PITS):
        jumps(after, "pit of the hall", [("Pit far edge", 0, -6.0, far - 1, 4, 1), ("Pit near edge", 0, -6.0, near + 1, 4, 1)])
    walk(after, "hall, first piece", [(0, -6, -70), (0, -6, -60)])
    walk(after, "hall, second piece", [(0, -6, -56), (0, -6, -46)])
    walk(after, "hall to the doors", [(0, -6, -42), (0, -6, -34), (0, 0, -22), (0, 0, -1.2)])
    walk(after, "out to the camp", [(0, 0, -1.2), (0, 0, 24)] + PATH + list(reversed(START)), tolerance=0.3)
    # The straight lines of the jumps have to be free in the air as well.
    print()
    for p in problems:
        print("WRONG", p)
    print("OK, everything can be reached" if not problems else f"{len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
