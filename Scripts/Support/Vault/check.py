"""Proves on the delivered .glb files that the vault can be walked in both states and that every jump is possible.

python3 check.py        (reads Assets/Vault/*.glb, prints a report, ends with exit code 1 when something is wrong)"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from vault_core import VAULT, read_glb
import masons_layout as way
from vault_layout import *

FILES = ["Outside", "Gatehall", "Carvings", "GreatStair", "Causeway", "Undercroft", "RelicChamber", "MasonsStair", "MasonsGallery"]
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


def free(tris, name, legs, half=0.45):
    """Nothing is in the way of the body between places of a climb: up beside the edge first, then across."""
    for a, b in legs:
        a, b = np.array(a, float), np.array(b, float)
        flat = (b - a) * [1, 0, 1]
        side = np.cross(flat, [0, 1, 0]) / np.linalg.norm(flat) * half
        high = max(a[1], b[1]) + 0.35
        for s in (-1, 0, 1):
            for up in (0.0, 0.9, 1.6):
                line = [a + side * s + [0, 0.3 + up, 0], np.array([a[0], high + up, a[2]]) + side * s, np.array([b[0], high + up, b[2]]) + side * s]
                if blocked(tris, np.array(line[:-1]), np.array(line[1:])).any():
                    problems.append(f"{name}: something is in the way between ({a[0]:.1f}, {a[1]:.1f}, {a[2]:.1f}) and ({b[0]:.1f}, {b[1]:.1f}, {b[2]:.1f})")


def near_side(p, q):
    """The place on platform p from which one leaps to q, 0.5 m from its edge."""
    x = min(max(q[1], p[1] - p[4] + 0.5), p[1] + p[4] - 0.5)
    z = min(max(q[3], p[3] - p[5] + 0.5), p[3] + p[5] - 0.5)
    return x, p[2], z


def leaps(platforms):
    return [(near_side(p, q), near_side(q, p)) for p, q in zip(platforms[:-1], platforms[1:])]


START = [(-14.0, -8.0, 59.5), (-10.4, -8.0, 57.2)]
OUTSIDE = START + [(x, y, z) for x, y, z in reversed(PATH)] + [(0, 0, 24), (0, 0, 0), (0, 0, -1.2)]
STAIR_DOWN = [(0, -6, -84.5), (-12.75, -6, -84.5), (-12.75, -6, -87), (-12.75, -12, -106), (-12.75, -12, -109.5), (-9, -12, -109.5), (3, -18, -109.5), (4.6, -18, -109.5), (9, -18, -106),
              (12.5, -18, -103), (12.5, -18, -100), (12.5, -24, -88), (12.5, -24, -84.2), (9, -24, -84.2), (-9, -30, -84.2), (-11.0, -30, -84.2), (-11.5, -30, -87), (0, -30, -100), (0, -30, -114)]


def masons(tris):
    """The way out: through the wooden door, up through the mountain to the opening above the great doors."""
    x, y, z = zip(*[(px, -36.0, pz) for px, pz in (way.door(12.0), way.door(20.3), way.door(25.0))])
    walk(tris, "relic chamber to the wooden door", [(34, -35, -290), (x[0], -36, z[0])][1:] + list(zip(x, y, z))[1:], half=0.9, tolerance=0.06)
    walk(tris, "first tunnel", way.FIRST[1:], tolerance=0.12)
    x, y, z, hx, hz, _ = way.WORKSHOP
    floor("workshop", tris, x - 5, x + 5, z - 5, z + 5, y)
    walk(tris, "to the shaft", [(x, y, z), way.SHAFT_WAY[0], way.SHAFT_WAY[1]], half=1.4)
    foot = ("Foot of the shaft", way.SHAFT[0], way.SHAFT[1], way.SHAFT[2] - 0.3, 3.0, 2.0)
    jumps(tris, "shaft", [foot] + way.SHAFT_ROUTE, slabs=["Foot of the shaft"])
    free(tris, "shaft", leaps(way.SHAFT_ROUTE))
    ledge = way.SHAFT_ROUTE[-1]
    walk(tris, "upper passage", [(ledge[1], ledge[2], ledge[3]), *way.UPPER], tolerance=0.06)
    walk(tris, "sledge way", [(x - 0.9 if z > -260 else x, y, z) for x, y, z in way.SLEDGE[:-1]] + [way.CHASM_ROUTE[0][1:4]], tolerance=0.25)
    jumps(tris, "chasm", way.CHASM_ROUTE, slabs=[p[0] for p in way.CHASM_ROUTE if p[0].startswith("Crumble")])
    free(tris, "chasm", leaps(way.CHASM_ROUTE))
    n, s = way.GUARD
    walk(tris, "guarded corridor", [(way.GUARD_X, way.GUARD_Y, way.CHASM_SOUTH + 0.5), (way.GUARD_X, way.GUARD_Y, n), (way.GUARD_X, way.GUARD_Y, s), (way.GUARD_X, way.GUARD_Y, way.STEPS[0][2] - 0.6)], half=2.0, tolerance=0.06)
    walk(tris, "rough stairs", way.STEPS + [(way.BRIDGE_X, 6.0, way.CAVERN_PIT[0])], tolerance=0.1)
    walk(tris, "trestle bridge", [(way.BRIDGE_X, 6.0, way.CAVERN_PIT[0]), (way.BRIDGE_X, 6.0, way.CAVERN_PIT[1])], half=1.7)
    floor("cavern", tris, 62.0, 74.0, -136.5, -123.5, 6.0)
    walk(tris, "to the quarry", [(way.BRIDGE_X, 6.0, way.CAVERN_PIT[1]), (66.0, 6.0, -124.0), way.QUARRY_WAY[1], (64.0, 6.0, -113.0)], tolerance=0.06)
    benches = [(n, x, y, z, 3.6, hz) for n, x, y, z, _, hz in way.BENCHES]
    jumps(tris, "quarry", benches)
    free(tris, "quarry", leaps(benches))
    walk(tris, "way to the west", way.WEST, tolerance=0.12)
    hall = way.HALL
    walk(tris, "hall of pillars", [way.WEST[-1], (hall[0] + 2.5, hall[1], hall[2] - 0.6), (hall[0] - 1.5, hall[1], hall[2] + 1.0), way.LAST_WAY[0]])
    rows = [way.at(way.LAST_WAY, i, share) for i, share, _ in way.BARRIERS]
    pieces = [[], [], []]
    p = way.LAST_WAY
    pieces[0] = [p[0], p[1], way.at(p, *way.BARRIERS[0][:2], -1.2)]
    pieces[1] = [way.at(p, *way.BARRIERS[0][:2], 1.2), p[2], way.at(p, *way.BARRIERS[1][:2], -1.2)]
    pieces[2] = [way.at(p, *way.BARRIERS[1][:2], 1.2), p[3], p[4]]
    for i, piece in enumerate(pieces):
        walk(tris, f"last way {i + 1}", piece, tolerance=0.12)
    for (x, y, z), (_, _, high) in zip(rows, way.BARRIERS):
        top = heights(tris, np.array([x]), np.array([z]), np.array([y + 2.0]))[0] - y
        print(f"  barrier at ({x:.1f}, {z:.1f}): {top:.2f} m high")
        if not abs(top - high) < 0.12:
            problems.append(f"last way: the barrier is {top:.2f} m high")
    walk(tris, "last run", way.RUN, half=1.6, tolerance=0.06)
    y = way.LOFT[1]
    walk(tris, "opening", [way.RUN[-1], (0, y, -6), (0, y, way.SILL[2] - 0.3)], half=1.3, tolerance=0.06)
    # The leap down to the forecourt, at 6 m/s and with a run of 9: nothing of the facade reaches the line of the body.
    for speed in (4.5, 6.3, 8.8):
        t = np.linspace(0, 3.0, 61)
        rise = np.where(t < 0.445, 10.9 * t - 12.25 * t * t, 2.42 - 15.0 * (t - 0.445) ** 2)
        line = np.stack([0 * t, y + rise, way.SILL[2] - 0.2 + speed * t], 1)
        line = line[line[:, 1] > 0.1]
        for x in (-0.6, 0.0, 0.6):
            for up in (0.1, 0.9, 1.8):
                q = line + [x, up, 0]
                if blocked(tris, q[:-1], q[1:]).any():
                    problems.append(f"opening: the leap at {speed} m/s touches something")
        print(f"  leap at {speed} m/s lands at z {line[-1][2]:.1f}")


def floor(name, tris, x0, x1, z0, z1, y):
    """A free place for a fight."""
    x, z = np.meshgrid(np.arange(x0, x1 + 0.1, 0.5), np.arange(z0, z1 + 0.1, 0.5))
    got = heights(tris, x.ravel(), z.ravel(), np.full(x.size, y + 3.0))
    wrong = ~np.isfinite(got) | (np.abs(got - y) > 0.03)
    print(f"  floor {name}: {x1 - x0:.0f} x {z1 - z0:.0f} m, {wrong.sum()} of {wrong.size} rays wrong")
    if wrong.any():
        i = np.argmax(wrong)
        problems.append(f"{name}: not free at ({x.ravel()[i]:.1f}, {z.ravel()[i]:.1f}), {got[i]:.2f}")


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
    masons(after)
    print()
    for p in problems:
        print("WRONG", p)
    print("OK, everything can be reached" if not problems else f"{len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
