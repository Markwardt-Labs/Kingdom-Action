"""The tailor's and the smith's tools: boots, trousers, belts, hanging cloth, bracers, shoulder plates, lacing, fur trims, buckles and blades.

Supports build.py and is not run directly. Every function takes the person it is for and adds pieces to it.
"""
import math

import numpy as np

import rig
import surface
from surface import Noise, Piece, catmull, circle, grid_faces, grid_uv, lerp, smoothstep, sweep, unit

sides = (("Left", 1), ("Right", -1))


def only(p, *bones):
    """Weights shared evenly by a few bones."""
    return sum(p.only(b) for b in bones) / len(bones)


def creases(p, count=1.0, seed=0):
    """Cloth folds as a height from -1 to 1 for any place: long soft valleys with sharp ridges between them."""
    noise = Noise(seed + 11)

    def at(v, stretch=(1, 1, 1), scale=9.0):
        q = np.asarray(v) * np.asarray(stretch) * scale * count
        warp = np.stack([noise(q * 0.45 + 3), noise(q * 0.45 + 7), noise(q * 0.45 + 13)], -1)
        a = noise(q + warp * 1.7)
        b = noise(q * 1.9 + warp * 2.2 + 5)
        # Where the noise crosses zero stands a ridge, between ridges lies a wide soft valley.
        first = np.exp(-np.abs(a) * 5.0)
        second = np.exp(-np.abs(b) * 5.5)
        return 1.5 * first + 0.7 * second - 0.75

    return at


def ragged(u, depth=0.05, teeth=12, seed=0, sharp=0.75):
    """How far a torn hem reaches up at each place along it (u from 0 to 1, going around)."""
    r = np.random.default_rng(seed)
    n = int(teeth)
    x = (np.arange(n) + r.uniform(-0.35, 0.35, n)) / n
    high = r.uniform(0.35, 1.0, n)
    low = r.uniform(0.0, 0.3, n)
    knots_x, knots_y = [], []
    for i in range(n):
        knots_x += [x[i], x[i] + (0.5 + r.uniform(-0.25, 0.25)) / n]
        knots_y += [low[i], high[i]]
    order = np.argsort(np.mod(knots_x, 1))
    kx, ky = np.mod(knots_x, 1)[order], np.array(knots_y)[order]
    t = np.interp(np.mod(u, 1), kx, ky, period=1)
    return depth * t ** sharp


# Rings and belts.

def around(p, height, lift=0.004, count=56, body=None, center=None, convex=True, reach=0.5, taut=12):
    """A closed line around the torso. The height may depend on the angle in degrees (0 in front, 90 at the left). The tauter it is, the wider the hollows it spans."""
    body = body or p.limb_body("", "torso_legs")
    a = np.linspace(0, 2 * math.pi, count, endpoint=False)
    degrees = np.degrees(a)
    y = height(np.where(degrees > 180, degrees - 360, degrees)) if callable(height) else np.full(count, float(height))
    middle = p.spine(y.mean()) if center is None else center
    points = []
    for k in range(count):
        d = np.array([math.sin(a[k]), 0, math.cos(a[k])])
        o = np.array([middle[0], y[k], middle[2]])
        r = body.outer(o, d, reach)
        points.append((d, 0.12 if r is None else r))
    r = np.array([x[1] for x in points])
    if convex:
        # A belt does not follow hollows: it spans them.
        flat = np.stack([x[0] for x in points]) * r[:, None]
        for _ in range(taut):
            middle_of = (np.roll(flat, 1, 0) + np.roll(flat, -1, 0)) / 2
            grow = np.linalg.norm(middle_of, axis=1) > np.linalg.norm(flat, axis=1)
            flat[grow] = middle_of[grow]
        r = np.linalg.norm(flat, axis=1)
    d = np.stack([x[0] for x in points])
    path = np.stack([middle[0] + d[:, 0] * (r + lift), y, middle[2] + d[:, 2] * (r + lift)], 1)
    return path, d


def belt(p, height, width=0.045, thick=0.008, lift=0.004, weights=None, body=None, count=72, taut=12, snug=False, **looks):
    """A belt around the waist or the hips. A snug one leans with the slope of the body, so that both of its edges lie on it. Its path runs along the middle of its outer side, with out and up as the directions there, and around as the level way from the middle of the body to it."""
    path, out = around(p, height, lift, count, body, taut=taut)
    level, up = out, np.tile((0, 1.0, 0), (count, 1))
    if snug:
        at = height if callable(height) else lambda a: np.full(np.shape(a), float(height))
        high, low = (around(p, lambda a: at(a) + e * width / 2, lift, count, body, taut=taut)[0] for e in (1, -1))
        up, middle = unit(high - low), (high + low) / 2
        lean = unit(np.cross(np.roll(path, -1, 0) - np.roll(path, 1, 0), up))
        lean *= np.sign((lean * out).sum(1, keepdims=True))
        for _ in range(4):
            lean = unit(np.roll(lean, 1, 0) + np.roll(lean, -1, 0) + 2 * lean)
        path = middle + lean * np.maximum(((path - middle) * lean).sum(1), 0)[:, None]
        out, up = lean, unit(up - lean * (up * lean).sum(1, keepdims=True))
    w = p.body.nearest(path)[2] if weights is None else np.tile(weights, (len(path), 1))
    piece = p.add(sweep(path, surface.strap_profile(width, thick), out, closed=True, weights=w, **looks))
    piece.path, piece.out, piece.up, piece.around, piece.path_w = path + out * thick, out, up, level, w
    return piece


def cuff_ring(p, side, bone, t, width=0.012, thick=0.008, lift=0.002, columns=28, body=None, tilt=0.0, **looks):
    """A band around a limb."""
    kind = "arm" if "Arm" in bone or "Hand" in bone else "leg"
    body = body or p.limb_body(side, kind)
    a, b = p.joint[side + bone], p.joint[rig.aims[side + bone]]
    axis = unit(b - a)
    path, front, across, angle, r = p.rings(body, np.stack([lerp(a, b, t - 0.02), lerp(a, b, t), lerp(a, b, t + 0.02)]), (0, 0, 1), columns, lift)
    around_it = front[1] * np.cos(angle)[:, None] + across[1] * np.sin(angle)[:, None]
    ring = path[1] + around_it * r[1][:, None] + axis * (np.cos(angle) * tilt)[:, None]
    return p.add(sweep(ring, surface.strap_profile(width, thick), around_it, closed=True, weights=body.nearest(ring)[2], **looks))


# Feet and legs.

def floor_of(body):
    return body.v[:, 1].min()


def foot_path(p, side, top, rows, toe=1.0):
    """The line and the tilt of the rings of a boot, from its top down over the ankle to the tip of the toes."""
    knee, ankle, ball = p.joint[side + "LowerLeg"], p.joint[side + "Foot"], p.joint[side + "Toes"]
    hip = p.joint[side + "UpperLeg"]
    foot = p.limb_body(side, "foot")
    tip_z = foot.v[:, 2].max()
    ahead = unit((ball - ankle) * (1, 0, 1))
    tip = ball + ahead * (tip_z - ball[2]) * toe
    tip[1] = lerp(ball[1], foot.v[foot.v[:, 2] > tip_z - 0.02, 1].mean(), 0.8)
    points, tilts = [], []
    shin = unit(ankle - knee)
    start = lerp(ankle, knee, min(top, 1))
    if top > 1:
        above = lerp(knee, hip, top - 1)
        thigh = unit(knee - hip)
        count = max(int(rows * (top - 1) / (top + 0.6) * 1.2), 3)
        for s in np.linspace(0, 1, count, endpoint=False):
            points.append(lerp(above, knee, s))
            tilts.append(unit(lerp(thigh, unit(thigh + shin), smoothstep(0.6, 1, s))))
    low = ankle + (knee - ankle) * 0.16
    for s in np.linspace(0, 1, max(int(rows * 0.6), 4)):
        points.append(lerp(start, low, s))
        tilts.append(shin if top <= 1 else unit(lerp(unit(unit(knee - hip) + shin), shin, smoothstep(0, 0.3, s))))
    # The rings of the bend turn about a line in front of the ankle, outside the boot, so that they never cross each other.
    flank = np.cross((0, 1, 0), ahead)
    front = foot.outer(low, ahead, 0.2)
    front = front if front is not None else 0.05
    pivot = low + ahead * max(front + 0.03, (ball - low) @ ahead)
    corner = ankle + np.array([0, -0.015, 0])
    end = np.array([ball[0], lerp(ball[1], floor_of(foot) + 0.03, 0.5), ball[2]])
    for s in np.linspace(0, 1, 12)[1:]:
        c = lerp(lerp(low, corner, s), lerp(corner, end, s), s)
        points.append(c)
        toward = pivot - c
        toward -= flank * (toward @ flank)
        n = unit(np.cross(flank, unit(toward)))
        n = n if n @ unit(ahead - np.array([0, 1.0, 0])) > 0 else -n
        tilts.append(unit(lerp(unit(shin * (1, 1, 1)), n, smoothstep(0, 0.2, s))) if s < 0.95 else unit(n * (1, 0.3, 1)))
    for s in np.sin(np.linspace(0, 1, 8)[1:] * math.pi / 2):
        points.append(lerp(end, tip, s * 0.99))
        tilts.append(ahead)
    return np.array(points), np.array(tilts), tip


def boots(p, top=0.7, offset=0.008, rows=22, columns=26, wrinkle=0.004, sole=0.016, heel=0.0, heel_size=0.03, heel_tip=0.6, color="#5a3a24", sole_color="#2c1c14", material="leather", toe=1.0, point=0.0, bulk=0.0, hide=True, only_foot=False, seam=None, **looks):
    """A pair of boots. Top counts from the ankle: 1 is the knee, 1.5 the middle of the thigh. Returns the two shafts."""
    made = []
    fold = creases(p, 1.0, 4)
    for side, sign in sides:
        leg = p.limb_body(side, "leg")
        path, tilts, tip = foot_path(p, side, top, rows)
        n = len(path)
        k = n - 18
        off = np.full(n, float(offset))
        off[k:] += bulk

        ahead = unit((p.joint[side + "Toes"] - p.joint[side + "Foot"]) * (1, 0, 1))
        flank = np.cross((0, 1, 0), ahead)
        ball_row = n - 8
        floor = p.limb_body(side, "foot").v[:, 1].min()

        def cap(v):
            # The toes are one round cap drawn on from the ball of the foot, not the shape of the bare toes.
            v = v.copy()
            ring = v[ball_row]
            middle = ring.mean(0)
            start = ring @ ahead
            reach = tip @ ahead + 0.012 * toe - start
            for i in range(ball_row + 1, n):
                x = math.sin((i - ball_row) / (n - 1 - ball_row) * math.pi / 2)
                wide = math.sqrt(max(1 - (x * 0.99) ** (2.4 - 0.8 * point), 0.0004))
                high = math.sqrt(max(1 - (x * 0.985) ** (2.8 - 0.6 * point), 0.0004)) * (1 - (0.12 + 0.3 * point) * x)
                q = ring + ahead * (reach * x)[:, None]
                across = (ring - middle) @ flank
                q += flank * (across * (wide - 1))[:, None]
                base = floor - offset * 0.5
                q[:, 1] = np.maximum(base + (ring[:, 1] - base) * high, base + (1 - high) * 0.012)
                v[i] = q
            return v

        def crumple(s, a):
            y = path[:, None, 1] * np.ones_like(a)
            v = np.stack([np.sin(a) * 0.05 + sign * 0.4, y, np.cos(a) * 0.05], -1)
            ankle = p.joint[side + "Foot"][1]
            near = np.exp(-((y - ankle - 0.08) / 0.09) ** 2) + 0.35
            foot = np.where(np.arange(n)[:, None] >= k + 3, 0.15, 1.0)
            # Leather breaks in round rolls: what stands out is kept low and soft.
            roll = fold(v, (0.5, 2.0, 0.5), 9)
            return np.where(roll > 0, 0.45 * np.tanh(roll / 0.45), roll) * wrinkle * near * foot

        boot = p.loft(leg, path, off, columns, tilt=tilts, even=3, wrinkle=crumple if wrinkle else None, squash=cap, ends=0.008, least=0.012, reach=0.3, closed_end=True, material=material, color=color, **looks)
        made.append(boot)
        if hide:
            shin = p.limb(side + "LowerLeg", 1 - min(top, 1), 3.0)
            if top > 1:
                shin = np.minimum(shin, p.limb(side + "UpperLeg", 2 - top, 1.2))
            foot_share = p.vw[:, rig.index[side + "Foot"]] + p.vw[:, rig.index[side + "Toes"]]
            p.hide(np.where(foot_share > 0.5, -1.0, shin), 0.02)
        soles(p, side, boot, sole, heel, heel_size, heel_tip, sole_color)
    return made


def soles(p, side, boot, thick, heel, heel_size, heel_tip, color, over=0.0015):
    """A sole that follows the foot from the heel to the toes, and the heel below it."""
    v = boot.v
    ankle, ball = p.joint[side + "Foot"], p.joint[side + "Toes"]
    v = v[(v[:, 1] < ankle[1] + 0.03) & (np.abs(v[:, 0] - ankle[0]) < 0.12)]
    z0, z1 = v[:, 2].min(), v[:, 2].max()
    rows = []
    zs = z0 + (z1 - z0) * (1 - np.cos(np.linspace(0.04, 1, 18) * math.pi)) / 2
    lows, lefts, rights = [], [], []
    for z in zs:
        near = v[np.abs(v[:, 2] - z) < 0.014]
        if len(near) < 3:
            near = v[np.argsort(np.abs(v[:, 2] - z))[:6]]
        low = near[:, 1].min()
        band = near[near[:, 1] < low + 0.03]
        lows.append(low)
        lefts.append(band[:, 0].min())
        rights.append(band[:, 0].max())
    even = lambda a: np.convolve(np.pad(np.array(a), 2, "edge"), np.ones(5) / 5, "valid")
    lows, lefts, rights = even(lows), even(lefts), even(rights)
    t = (zs - (z0 + z1) / 2) / ((z1 - z0) / 2)
    end = np.sqrt(np.clip(1 - np.abs(t) ** np.where(t > 0, 3.2, 4.5), 0.004, 1))
    middle, half = (lefts + rights) / 2, ((rights - lefts) / 2 + over) * end
    for i, z in enumerate(zs):
        stretch = 1 - 0.002 / (z1 - z0)
        zz = (z - (z0 + z1) / 2) * stretch + (z0 + z1) / 2
        top, bottom = lows[i] + 0.008, max(lows[i] - thick, 0.0 if heel == 0 else -1)
        if heel == 0:
            bottom = 0.0 if zz > z0 - 1 else bottom
        rows.append([(middle[i] - half[i], top, zz), (middle[i] + half[i], top, zz), (middle[i] + half[i], bottom + 0.003, zz), (middle[i] + half[i] - 0.004, bottom, zz), (middle[i] - half[i] + 0.004, bottom, zz), (middle[i] - half[i], bottom + 0.003, zz)])
    grid = np.array(rows)
    n, c = grid.shape[:2]
    points = grid.reshape(-1, 3)
    f = grid_faces(n, c, True)
    caps = np.array([[0, 1, 2, 5], [2, 3, 4, 5]])
    f = np.concatenate([f, caps[:, ::-1], caps + (n - 1) * c])
    w = np.tile(p.only(side + "Foot"), (len(points), 1))
    toes = smoothstep(ball[2] - 0.02, ball[2] + 0.02, points[:, 2])[:, None]
    w = w * (1 - toes) + p.only(side + "Toes") * toes
    sole = Piece(points, f, w, material="leather", color=color, sharp=math.radians(40), wear=0.7)
    if (sole.normals()[2 * 0 + 3 + c * (n // 2)] @ np.array([0, -1.0, 0])) < 0:
        sole.flip()
    p.add(sole)
    if heel > 0.005 or heel_size:
        # The heel block below the back of the foot.
        z = z0 + heel_size * 1.0
        x = np.interp(z, zs, middle)
        top = np.interp(z, zs, lows) - (thick if heel else 0) + 0.004
        if top > 0.012:
            shape = circle(12, 1.0, 1.0, 2.6)
            path = np.array([[x, top, z], [x, lerp(top, 0, 0.35), z - heel_size * 0.12 * (1 - heel_tip)], [x, lerp(top, 0, 0.75), z - heel_size * 0.1 * (1 - heel_tip)], [x, 0.0, z - heel_size * 0.05]])
            size = np.array([1.0, lerp(1, heel_tip, 0.6), heel_tip, heel_tip]) * heel_size
            p.add(sweep(path, shape, (0, 0, 1), scale=size, weights=np.tile(p.only(side + "Foot"), (4, 1)), material="leather", color=color, sharp=math.radians(40)))


def fold_over(p, side, bone, t, depth, flare=0.022, offset=0.012, columns=28, wave=0.004, dip=0.0, rows=6, thick=0.006, hug=0.0, **looks):
    """The turned down cuff of a boot or a glove: a flaring band around the limb. T is where it hangs from, depth how far it goes toward the hand or foot (negative: up), hug how much of it follows a limb that narrows below it."""
    kind = "arm" if "Arm" in bone or "Hand" in bone else "leg"
    body = p.limb_body(side, kind)
    a, b = p.joint[side + bone], p.joint[rig.aims[side + bone]]
    length = np.linalg.norm(b - a)
    s = np.linspace(0, 1, rows)
    path = np.array([lerp(a, b, t + x * depth / length) for x in s])

    def shape(r, along, angle):
        flat = lerp(np.maximum(r, r[0:1] * 0.98), r, hug)
        return flat + flare * np.sin(along * math.pi * 0.5) + wave * along * np.sin(angle * 5 + 1.3) - np.exp(-(along / 0.12) ** 2) * 0.004

    def drop(v):
        v = v.copy()
        if dip:
            angle = np.linspace(0, 2 * math.pi, v.shape[1], endpoint=False)
            v += unit(b - a) * (dip * np.cos(angle) * 0.5)[None, :, None] * s[:, None, None]
        return v

    if depth < 0:
        path = path[::-1]
        return p.loft(body, path, offset, columns, even=2, shape=lambda r, along, angle: shape(r[::-1], along, angle)[::-1], ends=thick, squash=None, **looks)
    return p.loft(body, path, offset, columns, even=2, shape=shape, squash=drop, ends=thick, **looks)


# Hanging cloth.

def past_seat(v):
    """How far a panel behind keeps from the body at each share of the way down: further where it passes the seat, each side of which comes back there as its leg swings."""
    return 0.016 + 0.024 * float(smoothstep(0.0, 0.12, v) * smoothstep(0.65, 0.4, v))


def panel(p, name, angles, height, length, flare=1.0, columns=13, rows=18, chains=2, joints=5, folds=3.0, fold_depth=0.018, clear=0.016, lift=0.012, hem=None, path=None, parent="Hips", gather=0.0, cut=None, out=0.0, thick=0.0, body=None, center_pull=0.0, still=0.0, clings=False, seed=0, **looks):
    """Cloth that hangs from the belt between two angles, with bones that let it swing. Hem gives how much shorter it is for each u, cut trims the sides for each v, still is the share at the top that lies on what is below it and does not swing. When it clings, that share moves with what is below it and not with the parent alone. Clear is how far it keeps from the body, or gives that for each v where it hangs over boots."""
    body = body or p.limb_body("", "torso_legs")
    apart = clear if callable(clear) else lambda v: clear
    u = np.linspace(0, 1, columns)
    v = np.linspace(0, 1, rows)
    a0, a1 = np.radians(angles[0]), np.radians(angles[1])
    at = lerp(a0, a1, u)
    ring, out_ring = path if path is not None else around(p, height, lift, 96, body)
    turn = np.mod(np.arctan2(out_ring[:, 0], out_ring[:, 2]), 2 * math.pi)
    order = np.argsort(turn)
    pick = lambda values: np.stack([np.interp(np.mod(at, 2 * math.pi), turn[order], values[order, k], period=2 * math.pi) for k in range(3)], 1)
    top, d = pick(ring), unit(pick(out_ring))
    middle, facing = top.mean(0), unit(d.mean(0))
    across = unit(np.cross((0, 1, 0), facing))
    noise = Noise(seed + 21)
    x = (top - middle) @ across
    grid = np.zeros((rows, columns, 3))
    lengths = np.full(columns, float(length)) if hem is None else length - np.asarray(hem(u))
    phase = seed * 1.7
    for i in range(rows):
        wide = lerp(1.0, flare, v[i] ** 0.8)
        xs = x * wide * (1 - gather * math.sin(v[i] * math.pi) * 0.5)
        if cut is not None:
            xs = xs * cut(v[i])
        y = top[:, 1] - lengths * v[i]
        ripple = np.sin(u * folds * 2 * math.pi + phase + 0.6 * noise(np.stack([u * 2, u * 0 + v[i] * 1.5, u * 0 + seed], 1))) * fold_depth * smoothstep(0, 0.35, v[i]) * lerp(0.55, 1.2, v[i])
        base = top + across * (xs - x)[:, None]
        depth = (top @ facing) + ripple + out * v[i] - center_pull * v[i]
        q = base - facing * (base @ facing)[:, None] + facing * depth[:, None]
        q[:, 1] = y
        # The body below pushes the cloth outward.
        for c in range(columns):
            probe = q[c] - facing * (q[c] @ facing) + facing * (middle @ facing - 0.12)
            r = body.outer(probe, facing, 0.5)
            if r is not None:
                need = middle @ facing - 0.12 + r + apart(v[i]) + max(ripple[c], -apart(v[i]) * 0.5)
                have = q[c] @ facing
                if have < need:
                    q[c] += facing * (need - have)
        grid[i] = q
    # What was pushed out carries what hangs below and beside it.
    depth = grid @ facing
    for _ in range(3):
        smooth = depth.copy()
        smooth[1:-1] = (depth[:-2] + depth[2:] + 2 * depth[1:-1]) / 4
        smooth[:, 1:-1] = (smooth[:, :-2] + smooth[:, 2:] + 2 * smooth[:, 1:-1]) / 4
        depth = np.maximum(depth, smooth)
    grid += facing * (depth - grid @ facing)[..., None]
    points = grid.reshape(-1, 3)
    f = grid_faces(rows, columns)
    # A torn hem is cut off, the weave above it stays level.
    uv = grid_uv(rows, columns) * (np.ptp(x), 1)
    uv[..., 1] *= lengths[np.minimum(f % columns, columns - 1)]
    fit = np.stack([np.tile(u, rows), np.repeat(1 - v, columns)], 1)
    # The chains of bones.
    w = np.zeros((len(points), len(p.sk.names) + chains * joints))
    names = []
    for c in range(chains):
        cu = (c + 0.5) / chains
        last = parent
        for j in range(joints):
            s = lerp(still, 1, j / joints)
            row, column = s * (rows - 1), cu * (columns - 1)
            i, k = int(row), int(column)
            q = lerp(grid[i, k], grid[i, min(k + 1, columns - 1)], column - k)
            q = lerp(q, lerp(grid[min(i + 1, rows - 1), k], grid[min(i + 1, rows - 1), min(k + 1, columns - 1)], column - k), row - i)
            bone = f"Cloth_{name}_{c}_{j}"
            p.sk.add(bone, last, q)
            last = bone
            names.append(p.sk.names.index(bone))
        # The end of the last bone, which the game needs for its length.
    w = np.zeros((len(points), len(p.sk.names)))
    U, V = np.tile(u, rows), np.repeat(v, columns)
    cs = np.clip(U * chains - 0.5, 0, chains - 1)
    c0 = np.floor(cs).astype(int)
    fc = smoothstep(0, 1, cs - c0)
    js = np.maximum(V - still, 0) / (1 - still) * joints - 0.5
    for c, share_c in ((c0, 1 - fc), (np.minimum(c0 + 1, chains - 1), fc)):
        j0 = np.floor(js).astype(int)
        fj = js - j0
        for j, share in ((j0, 1 - fj), (j0 + 1, fj)):
            j = np.minimum(j, joints - 1)
            bone = np.where(j < 0, p.sk.names.index(parent), np.array(names)[np.clip(c * joints + j, 0, len(names) - 1)])
            np.add.at(w, (np.arange(len(points)), bone), share_c * share)
    if clings:
        carried = w[:, p.sk.names.index(parent)].copy()
        w[:, p.sk.names.index(parent)] = 0
        w += p.pad(body.nearest(points)[2]) * carried[:, None]
    piece = Piece(points, f, w, uv, fit, surface="Cloth", **looks)
    if (piece.normals() @ facing).sum() < 0:
        piece.flip()
    piece.grid = grid
    return p.add(piece)


def flap(p, points, width, bone=None, name=None, tail=0.0, columns=5, folds=0.004, torn=0.0, up=None, seed=0, chain_joints=0, w=None, **looks):
    """A strip of cloth along a line: a torn rag, a ribbon, a sash end. With a name it swings on bones of its own."""
    path = catmull(points, max(int(len(points) * 4), 10))
    rows = len(path)
    up = (0, 0, 1) if up is None else up
    t, side, normal = surface.frames(path, up)
    s = np.linspace(0, 1, rows)
    u = np.linspace(-0.5, 0.5, columns)
    wide = width * lerp(1, tail, smoothstep(0.35, 1, s) if tail < 1 else s)
    r = np.random.default_rng(seed)
    if torn:
        s_teeth = np.interp(s, np.linspace(0, 1, 7), r.uniform(-1, 1, 7))
        path = path + side * (s_teeth * width * 0.18 * smoothstep(0, 0.4, s))[:, None]
        wide = wide * (1 - torn * np.abs(np.interp(s, np.linspace(0, 1, 9), r.uniform(0, 1, 9))) * smoothstep(0.15, 0.5, s))
    bend = np.sin(u * 7 + seed) * folds
    grid = path[:, None] + side[:, None] * (wide[:, None] * u)[..., None] + normal[:, None] * (bend * smoothstep(0, 0.3, s)[:, None])[..., None]
    if torn:
        edge = r.uniform(-1, 1, (rows, 2)) * width * 0.12 * torn
        grid[:, 0] += side * edge[:, :1]
        grid[:, -1] += side * edge[:, 1:]
    v = grid.reshape(-1, 3)
    fit = np.stack([np.tile(u + 0.5, rows), np.repeat(1 - s, columns)], 1)
    length = np.linalg.norm(np.diff(path, axis=0), axis=1).sum()
    if name:
        last, names = bone, []
        for j in range(chain_joints):
            q = path[int(j / chain_joints * (rows - 1))]
            b = f"Cloth_{name}_0_{j}"
            p.sk.add(b, last, q)
            last = b
            names.append(p.sk.names.index(b))
        weights = np.zeros((len(v), len(p.sk.names)))
        js = np.repeat(s, columns) * chain_joints - 0.5
        j0 = np.floor(js).astype(int)
        for j, share in ((j0, 1 - (js - j0)), (j0 + 1, js - j0)):
            index = np.where(j < 0, p.sk.names.index(bone), np.array(names)[np.clip(j, 0, chain_joints - 1)])
            np.add.at(weights, (np.arange(len(v)), index), share)
    elif w is not None:
        weights = np.tile(w, (len(v), 1)) if np.ndim(w) == 1 else np.repeat(w, columns, 0)
    else:
        weights = np.repeat(p.body.nearest(path)[2], columns, 0) if bone is None else np.tile(p.only(bone), (len(v), 1))
    return p.add(Piece(v, grid_faces(rows, columns), weights, grid_uv(rows, columns) * (width, length), fit, surface="Cloth", **looks))


# Armor.

def bracer(p, side, start=0.35, end=0.93, offset=0.007, flare=0.01, columns=28, rows=9, trim=None, bone="LowerArm", **looks):
    """A stiff cuff along the forearm, with rolled edges when a trim is given."""
    body = p.limb_body(side, "arm" if "Arm" in bone else "leg")
    a, b = p.joint[side + bone], p.joint[rig.aims[side + bone]]
    path = np.array([lerp(a, b, t) for t in np.linspace(start, end, rows)])

    def shape(r, s, angle):
        return r + flare * (np.abs(s * 2 - 1) ** 3) * np.where(s < 0.5, 1, 0.5)

    piece = p.loft(body, path, offset, columns, even=5, shape=shape, ends=0.006, **looks)
    if trim:
        p.trim(piece, **{**dict(width=0.012, thick=0.012), **trim})
    p.hide(p.limb(side + bone, start + 0.04, end - 0.04), 0.0)
    return piece


def plate(p, side, center, size, angles=(-75, 75), reach=(0, 100), tilt=0.0, lames=1, step=0.02, turn=0.0, thick=0.006, w=None, rows=9, columns=17, ridge=0.0, trim=None, **looks):
    """Rounded shoulder plates: parts of an egg over the shoulder, one below the other. Reach says from where to where a plate goes, from the top (0) down the arm."""
    sign = 1 if side == "Left" else -1
    made = []
    for k in range(lames):
        low, high = reach[0] + (reach[1] - reach[0]) * k / lames * 0.9, reach[0] + (reach[1] - reach[0]) * (k + 1) / lames
        a = np.radians(np.linspace(low, high, rows))
        b = np.radians(np.linspace(angles[0], angles[1], columns))
        A, B = np.meshgrid(a, b, indexing="ij")
        grow = 1 - 0.07 * k
        lip = 1 + 0.05 * smoothstep(0.7, 1.0, np.linspace(0, 1, rows))[:, None]
        x = np.sin(A) * np.cos(B) * size[0] * grow * lip
        y = np.cos(A) * size[1] * grow * lip - step * k
        z = np.sin(B) * size[2] * grow * lip * (0.35 + 0.65 * np.sin(np.minimum(A, math.pi / 2)))
        if ridge:
            y = y + ridge * np.exp(-(B / 0.12) ** 2)
            x = x + ridge * np.exp(-(B / 0.12) ** 2) * np.sin(A)
        v = np.stack([x, y, z], -1).reshape(-1, 3)
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        v = v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        v = v @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
        v = v * (sign, 1, 1) + np.asarray(center)
        f = grid_faces(rows, columns)
        fit = np.stack([np.tile(np.linspace(0, 1, columns), rows), np.repeat(np.linspace(1, 0, rows), columns)], 1)
        weights = p.only(side + "UpperArm") * 0.75 + p.only(side + "Shoulder") * 0.25 if w is None else w
        weights = np.tile(weights, (len(v), 1))
        front = Piece(v, f, weights, None, fit)
        n = front.normals()
        if (n * (v - np.asarray(center))).sum() < 0:
            front.flip()
            n = -n
        back = Piece(v - n * thick, front.f[:, ::-1], weights, None, fit)
        pieces = [front, back]
        for loop, closed in surface.rims(front.f):
            m = len(loop)
            i = np.arange(m)
            j = (i + 1) % m
            pieces.append(Piece(np.concatenate([v[loop], v[loop] - n[loop] * thick]), np.stack([j, i, i + m, j + m], 1), weights[: 2 * m] if 2 * m <= len(weights) else np.tile(weights[0], (2 * m, 1)), None, np.concatenate([fit[loop], fit[loop]])))
        whole = surface.join(pieces)
        whole.surface = "Outfit"
        whole.material, whole.looks = looks.get("material", "steel"), {key: x for key, x in looks.items() if key != "material"}
        whole.loops = [dict(p=v[loop], n=n[loop], w=weights[loop], skin=v[loop], closed=closed) for loop, closed in surface.rims(front.f)]
        p.add(whole)
        if trim:
            p.trim(whole, **{**dict(width=0.012, thick=0.01), **trim})
        made.append(whole)
    return made


def fur_band(p, path, normals, weights, width=0.05, length=0.045, density=1.0, down=(0, -1, 0), color="#8a7358", tip="#d8c8a8", core=0.02, closed=True, seed=0, wild=0.35, rows=None):
    """A trim of thick fur along a line: rows of pointed tufts over a soft core."""
    from skin import rgb
    r = np.random.default_rng(seed)
    path, normals = np.asarray(path, float), unit(normals)
    color, tip = rgb(color), rgb(tip)
    if core:
        shape = circle(8, 1.0, 1.0) * (width * 0.5, core)
        base = sweep(path, shape + (0, core * 0.4), normals, closed=closed, weights=weights, surface="Fur", material="fur", colors=color * 0.6)
        p.add(base)
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([path, path[:1]]) if closed else path, axis=0), axis=1))])
    total = along[-1]
    rows = rows or max(int(width / 0.013), 2)
    q = np.concatenate([path, path[:1]]) if closed else path
    nq = np.concatenate([normals, normals[:1]]) if closed else normals
    wq = np.concatenate([weights, weights[:1]]) if closed else weights
    tangent = unit(np.gradient(q, axis=0))
    pieces = []
    for row in range(rows):
        t = (row + 0.5) / rows - 0.5
        count = int(total / 0.017 * density)
        at = (np.arange(count) + r.uniform(0, 1, count) + row * 0.5) / count * total
        for s in at:
            s = s % total if closed else min(s, total)
            pick = lambda a: np.array([np.interp(s, along, a[:, k]) for k in range(a.shape[1])])
            o, n, w, tan = pick(q), unit(pick(nq)), pick(wq), unit(pick(tangent))
            side = unit(np.cross(tan, n))
            d = unit(np.asarray(down, float) + n * (0.45 + 0.5 * math.cos(t * math.pi)) + r.normal(size=3) * wild)
            start = o + side * t * width * (1 if side @ np.asarray(down, float) < 0 else -1) + n * core * math.cos(t * math.pi) * 1.1
            size = length * r.uniform(0.7, 1.25)
            bend = unit(d + np.asarray(down, float) * 0.7)
            c = np.stack([start, start + d * size * 0.45, start + d * size * 0.45 + bend * size * 0.55])
            tuft = sweep(c, circle(4, 0.5, 0.5), n, scale=np.array([0.016, 0.013, 0.0012]) * r.uniform(0.8, 1.3), caps=False)
            shade = r.uniform(0.75, 1.1)
            tuft.looks["colors"] = np.concatenate([np.tile(color * 0.75 * shade, (4, 1)), np.tile(lerp(color, tip, 0.45) * shade, (4, 1)), np.tile(np.minimum(tip * shade, 1), (4, 1))])
            tuft.w = np.tile(w, (len(tuft.v), 1))
            pieces.append(tuft)
    whole = surface.join(pieces)
    whole.surface, whole.material = "Fur", "fur"
    whole.looks = dict(colors=np.concatenate([x.looks["colors"] for x in pieces]))
    return p.add(whole)


# Small things. Their Z axis looks away from what they sit on.

def buckle(width=0.05, height=0.04, bar=0.007, **looks):
    """A square buckle with its tongue."""
    w, h = width / 2, height / 2
    c = 0.25
    frame = np.array([(-w, -h * (1 - c)), (-w, h * (1 - c)), (-w * (1 - c), h), (w * (1 - c), h), (w, h * (1 - c)), (w, -h * (1 - c)), (w * (1 - c), -h), (-w * (1 - c), -h)])
    path = np.c_[frame, np.full(len(frame), bar * 0.6)]
    look = {**dict(material="steel", color="#a8a8ac"), **looks}
    ring = sweep(path, circle(6, bar, 0.8), (0, 0, 1), closed=True, **look)
    tongue = sweep(np.array([(-w, 0, bar * 0.6), (0, 0, bar * 1.5), (w * 1.05, 0, bar * 1.2)]), circle(6, bar * 0.6), (0, 0, 1), **look)
    return surface.join([ring, tongue])


def disc(radius=0.03, height=0.008, rings=((1.0, 0.35), (0.86, 1.0), (0.74, 0.55), (0.3, 0.75), (0.0, 0.95)), sides=24, **looks):
    """A round medallion with a raised rim. Rings are (share of the radius, share of the height)."""
    profile = np.array([(radius * 0.96, 0.0)] + [(radius * r, height * h) for r, h in rings])
    piece = surface.lathe(profile, sides, **looks)
    return stand(piece)


def stand(piece):
    """Turns a thing that was turned around Y so that it looks along Z."""
    new = piece.copy()
    new.v = piece.v[:, [0, 2, 1]] * (1, -1, 1)
    n = new.normals()
    if n[:, 2].sum() < 0:
        new.flip()
    return new


def stud(radius=0.006, height=None, pointed=False, sides=8, **looks):
    height = height or radius * (1.8 if pointed else 0.8)
    profile = [(radius, 0), (radius * 0.55, height * 0.6), (0, height)] if pointed else [(radius, 0), (radius * 0.8, height * 0.65), (radius * 0.4, height * 0.93), (0, height)]
    return stand(surface.lathe(np.array(profile), sides, **looks))


def gem(radius=0.015, height=0.01, sides=8, stretch=1.0, **looks):
    """A cut stone."""
    profile = [(radius, 0), (radius, height * 0.35), (radius * 0.6, height), (0, height)]
    piece = stand(surface.lathe(np.array(profile), sides, **looks))
    piece.v[:, 1] *= stretch
    piece.sharp = math.radians(20)
    return piece


def studs(p, points, normals, weights, radius=0.006, every=0.03, start=0.5, closed=False, **looks):
    """A row of studs along a line, as one piece."""
    q = np.concatenate([points, points[:1]]) if closed else np.asarray(points)
    nq = np.concatenate([normals, normals[:1]]) if closed else normals
    wq = np.concatenate([weights, weights[:1]]) if closed else weights
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    count = max(int(round(along[-1] / every)), 1)
    made = []
    pointed = looks.pop("pointed", False)
    for i in range(count):
        s = (i + start) / count * along[-1]
        pick = lambda a: np.array([np.interp(s, along, a[:, k]) for k in range(a.shape[1])])
        o, n, w = pick(q), unit(pick(nq)), pick(wq)
        x = unit(np.cross((0, 1, 0.01), n))
        one = stud(radius, pointed=pointed, **looks).moved(np.stack([x, np.cross(n, x), n], 1), o)
        one.w = np.tile(w, (len(one.v), 1))
        made.append(one)
    return p.add(surface.join(made))


def lacing(p, left, right, radius=0.0028, lift=0.004, cross=True, tails=0.0, eyelets=None, w=None, **looks):
    """A cord laced between two rows of holes."""
    left, right = np.asarray(left, float), np.asarray(right, float)
    look = {**dict(material="leather", color="#4a3020"), **looks}
    n = len(left)
    pairs = [(left[0], right[0])]
    for i in range(n - 1):
        pairs += [(left[i], right[i + 1]), (right[i], left[i + 1])] if cross else [(left[i + 1], right[i + 1])]
    pairs.append((left[-1], right[-1]))
    for k, (a, b) in enumerate(pairs):
        middle = (a + b) / 2
        spots, normals, weights = p.body.nearest(np.stack([a, middle, b]))
        out = unit(normals.mean(0))
        c = catmull(np.stack([a + normals[0] * lift, middle + out * (lift + radius * (1 + k % 2)), b + normals[2] * lift]), 9)
        p.add(surface.tube(c, radius, 6, out, weights=np.tile(weights[1] if w is None else w, (9, 1)), **look))
    if eyelets:
        for q in np.concatenate([left, right]):
            p.place(stand(surface.lathe([(radius * 1.2, 0), (radius * 2.4, 0.0005), (radius * 2.4, 0.002), (radius * 1.2, 0.002)], 10, **eyelets)), q, lift=0.002)
    if tails:
        for q, s in ((left[0], 1), (right[0], -1)):
            spot, normal, weight = (x[0] for x in p.body.nearest(q[None]))
            c = np.stack([q + normal * lift, q + normal * 0.012 + np.array([0.008 * s, -0.01, 0]), q + normal * 0.012 + np.array([0.012 * s, -tails, 0])])
            p.add(surface.tube(catmull(c, 10), radius, 6, (0, 0, 1), weights=np.tile(weight if w is None else w, (10, 1)), **look))


# Weapons, made along Y with the hand at the origin and the edge toward +Z.

def turned(piece):
    """From drawn in X and Y to an edge that looks along Z."""
    return piece.moved(np.array([[0, 0, 1.0], [0, 1.0, 0], [-1.0, 0, 0]]))


def sword(length=0.72, width=0.05, guard=0.2, grip=0.115, pommel=0.021, steel="#b8bcc4", fitting="#8a8a90", wrap="#4a2e1c", taper=0.72, tip=0.13, fuller=True, thick=0.011):
    """A straight sword."""
    w = width / 2
    top = 0.055
    outline = [(-w, top), (-w * 0.98, top + length * 0.3), (-w * taper, top + length - tip), (-w * taper * 0.55, top + length - tip * 0.4), (0, top + length), (w * taper * 0.55, top + length - tip * 0.4), (w * taper, top + length - tip), (w * 0.98, top + length * 0.3), (w, top)]
    pieces = [turned(surface.blade(outline, thick, w * 0.52, material="steel", color=steel, wear=0.9))]
    if fuller:
        pieces.append(turned(surface.blade([(-w * 0.2, top), (-w * 0.1, top + length * 0.7), (0, top + length * 0.72), (w * 0.1, top + length * 0.7), (w * 0.2, top)], thick * 1.12, w * 0.12, material="steel", color="#8d929c", wear=0.2)))
    bar = catmull([(0, top - 0.004, -guard / 2), (0, top - 0.008, -guard / 4), (0, top - 0.008, 0), (0, top - 0.008, guard / 4), (0, top - 0.004, guard / 2)], 13)
    size = np.interp(np.abs(np.linspace(-1, 1, 13)), [0, 0.15, 0.3, 0.85, 1], [1.7, 1.5, 1.0, 0.95, 1.2])
    pieces.append(sweep(bar, circle(8, 0.0085, 0.9, 3), (0, 1, 0), scale=size, material="steel", color=fitting))
    for s in (-1, 1):
        pieces.append(surface.ball(0.0135, 6, 10, material="steel", color=fitting).moved(offset=(0, top - 0.004, s * guard / 2)))
    pieces += handle(-grip / 2 - 0.004, top - 0.014, 0.0145, wrap)
    pieces.append(surface.ball(pommel, 8, 14, material="steel", color=fitting).moved(offset=(0, -grip / 2 - 0.004 - pommel * 0.8, 0)))
    return pieces


def handle(low, high, radius, color, material="leather", turns=None, flat=0.8):
    """A grip wound with leather."""
    length = high - low
    turns = turns or max(int(length / 0.014), 3)
    s = np.linspace(0, 1, 12)
    core = sweep(np.stack([s * 0, low + s * length, s * 0], 1), circle(10, 1, flat), (1, 0, 0), scale=radius * (0.92 + 0.12 * np.sin(s * math.pi)), material=material, color=color)
    a = np.linspace(0, turns * 2 * math.pi, turns * 10 + 1)
    y = np.linspace(low + 0.003, high - 0.003, len(a))
    coil = np.stack([np.cos(a) * radius * flat * 1.04, y, np.sin(a) * radius * 1.04], 1)
    wire = sweep(coil, circle(4, 0.0028), np.stack([np.cos(a), a * 0, np.sin(a)], 1), material=material, color=color, light=0.3)
    return [core, wire]


def hold(p, pieces, hand="Right", offset=(0, 0, 0), matrix=None, surface_name="Weapon"):
    """Gives weapon pieces into a fist."""
    for piece in pieces:
        p.in_bone(piece, f"Weapon{hand[0]}", matrix, offset, surface=surface_name)
