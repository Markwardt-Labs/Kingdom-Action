"""BridgeSpan.glb: the part of platform and bridge that the powder takes, as single pieces for the moment it falls.

Called by area_causeway when that area is shaded, so that the pieces look exactly like the bridge they replace. Every piece is a
node Chunk_n with its origin in its own middle; all together they stand where the bridge stood."""
from vault_kit import *

COUNT = 36
SHEETS = ("TempleFloor", "Trim")        # open surfaces that lie on stones; everything else is made of closed bodies


def bodies(m):
    """The single closed bodies of a mesh."""
    label = np.arange(len(m.v))
    while True:
        low = label[m.f].min(1)
        after = label.copy()
        for k in range(3):
            np.minimum.at(after, m.f[:, k], low)
        after = after[after]
        if (after == label).all():
            break
        label = after
    which = label[m.f[:, 0]]
    order = np.argsort(which, kind="stable")
    for part in np.split(m.f[order], np.flatnonzero(np.diff(which[order])) + 1):
        yield drop_unused(Mesh(m.v, part, m.n, m.uv, m.c))


def carve(sheet, low, high):
    """The part of a sheet within a box, and the parts around it."""
    around = []
    for axis in (0, 1, 2):
        for at, inner in ((low[axis], 1), (high[axis], 0)):
            sides = cut(sheet, axis, at)
            if sides[1 - inner] is not None:
                around.append(sides[1 - inner])
            sheet = sides[inner]
            if sheet is None:
                return None, around
    return sheet, around


def group(centers, weights, count):
    """Places of count compact groups of stones (k-means, always the same)."""
    seeds = [int(np.argmax(weights))]
    while len(seeds) < count:
        far = np.min([np.linalg.norm(centers - centers[s], axis=1) for s in seeds], 0)
        seeds.append(int(np.argmax(far * weights ** 0.25)))
    middle = centers[seeds]
    for _ in range(40):
        near = np.argmin(np.linalg.norm(centers[:, None] - middle[None], axis=2), 1)
        middle = np.array([np.average(centers[near == k], axis=0, weights=weights[near == k]) if (near == k).any() else middle[k] for k in range(count)])
    return near


def pieces(area, limits):
    """[(material, mesh)] of every piece."""
    south, north = limits
    parts = [(material, m) for state, material, m, _ in area.parts if state == "Before" and north - 0.6 < m.v[:, 2].mean() < south + 0.6
             and not (material == "TempleFloor" and not north < m.v[:, 2].mean() < south)]
    stones = [(material, b) for material, m in parts if material == "WallBlocks" for b in bodies(m)]
    small = [(material, b) for material, m in parts if material not in SHEETS + ("WallBlocks",) for b in bodies(m)]
    sheets = [(material, m) for material, m in parts if material in SHEETS]
    boxes = [b.bounds() for _, b in stones]
    centers = np.array([(lo + hi) / 2 for lo, hi in boxes])
    weights = np.array([float(np.prod(hi - lo)) for lo, hi in boxes])
    owner = group(centers, weights, COUNT)
    out = [[] for _ in range(COUNT)]
    for k, stone_ in zip(owner, stones):
        out[k].append(stone_)

    def nearest(p):
        lo, hi = np.array([b[0] for b in boxes]), np.array([b[1] for b in boxes])
        return owner[int(np.argmin(np.linalg.norm(np.maximum(np.maximum(lo - p, p - hi), 0), axis=1)))]

    for material, b in small:
        lo, hi = b.bounds()
        p = (lo + hi) / 2
        # The chains go with the stone they hang from.
        out[nearest(np.array([p[0], max(p[1], -32.4), p[2]]) if material == "Iron" else p)].append((material, b))
    for material, rest in sheets:
        for wide in (0.02, 0.22):
            for i, (lo, hi) in enumerate(boxes):
                if rest is None:
                    break
                t = rest.v[rest.f]
                touch = np.all((t.max(1) > lo - wide) & (t.min(1) < hi + wide), axis=1)
                if not touch.any():
                    continue
                mine, around = carve(drop_unused(Mesh(rest.v, rest.f[touch], rest.n, rest.uv, rest.c)), lo - wide, hi + wide)
                if mine is not None:
                    out[owner[i]].append((material, mine))
                if not touch.all():
                    around.append(drop_unused(Mesh(rest.v, rest.f[~touch], rest.n, rest.uv, rest.c)))
                rest = merge(around) if around else None
        if rest is not None:
            for piece in bodies(rest):
                a, b = piece.bounds()
                out[nearest((a + b) / 2)].append((material, piece))
    return [p for p in out if p]


def write(area, limits):
    out = Glb()
    made = pieces(area, limits)
    made.sort(key=lambda parts: -float(np.mean([m.v[:, 2].mean() for _, m in parts])))
    count = 0
    for i, parts in enumerate(made):
        lo = np.min([m.v.min(0) for _, m in parts], 0)
        hi = np.max([m.v.max(0) for _, m in parts], 0)
        middle = np.round((lo + hi) / 2, 3)
        by = {}
        for material, m in parts:
            by.setdefault(material, []).append(m.copy().move(*-middle))
        out.mesh_node(f"Chunk_{i + 1}", [(name, merge(ms)) for name, ms in sorted(by.items())], pos=middle)
        count += sum(m.tris for _, m in parts)
    size = out.write(os.path.join(PROPS, "BridgeSpan.glb"))
    print(f"BridgeSpan: {len(made)} pieces, {count} triangles, {size / 1e6:.1f} MB")
