"""The hollow of the masons' way as a whole. Both of its areas, and the mountain face around its opening, cut their part out of the same field, so nothing gapes between them."""
from masons_cave import *

DOOR_CUT = 21.42            # from here on the rock of the tunnel is seen; before it lies the wall with the door


def cliff_z(y):
    """The face of the mountain over the facade, as area_outside.py lays it."""
    return -0.7 - 0.36 * np.maximum(y - 23.0, 0)


NOSE = (0.0, 31.9, 4.7, 5.1, 0.15)          # the crag around the opening: middle x and y, half sizes, how far it stands out


def nose(q):
    x, y, hx, hy, front = NOSE
    r = 1.9
    lean = 0.22 * np.maximum(q[:, 1] - 33.0, 0) + 0.10 * np.maximum(29.0 - q[:, 1], 0)
    a, b, c = np.abs(q[:, 0] - x) - hx + r, np.abs(q[:, 1] - y) - hy + r, q[:, 2] + lean - front + r
    k = np.stack([a, b, c], 1)
    return np.linalg.norm(np.maximum(k, 0), axis=1) + np.minimum(k.max(1), 0) - r


def air(q, d, above, rough, solid):
    """Joins the open air before the mountain, but not the crag, to the hollow."""
    use = np.flatnonzero((q[:, 2] > -11) & (np.abs(q[:, 0]) < 9) & (q[:, 1] > 23))
    if not len(use):
        return d, above, rough
    p = q[use]
    crag, face = -nose(p), cliff_z(p[:, 1]) - 1.2 - p[:, 2]
    out = np.maximum(crag, face)
    near = out < d[use]
    i = use[near]
    d[i], above[i], rough[i] = out[near], 5.0, 0.0 if solid else 1.5 * smooth(-0.6, 0.6, crag - face)[near]
    return d, above, rough


def hollow():
    c = Cave(17)
    c.tunnel(FIRST, 4.6, 4.7, corner=1.1, name="First tunnel")
    x, y, z, hx, hz, h = WORKSHOP
    c.room(x, y, z, hx, hz, h, corner=2.6, top=2.4, rough=1.1, name="Workshop")
    c.room(*NICHE, corner=1.6, top=2.0, name="Niche")
    for way in WORKSHOP_SIDES + CAVERN_SIDES:
        c.tunnel(way, 3.1, 3.5, corner=0.9, rough=0.8, inset=0.15, name="Side tunnel")
    c.tunnel(SHAFT_WAY, 4.4, 4.4, name="Way to the shaft")
    c.room(*SHAFT, corner=1.8, top=2.5, rough=1.2, inset=0.1, name="Shaft")
    c.tunnel(UPPER, 5.0, 4.6, corner=0.9, name="Upper passage")
    c.tunnel(SLEDGE, 5.8, 4.9, corner=0.8, name="Sledge way")
    c.room(*CHASM, corner=3.2, top=3.5, rough=1.5, inset=0.0, name="Chasm")
    c.pillar(66.5, -215.7, 1.55, -34, -1.75, False)
    c.room(GUARD_X, GUARD_Y, -203.75, 4.2, 2.55, 7.7, corner=0.8, top=2.0, rough=0.7, floor=False, name="Before the guarded corridor")
    c.tunnel([(GUARD_X, GUARD_Y, -203.5), (GUARD_X, GUARD_Y, -174.5)], 6.0, 7.2, corner=2.9, rough=0.12, inset=0.5, drop=0.35, name="Guarded corridor")
    c.room(GUARD_X, GUARD_Y, -174.0, 4.0, 2.6, 7.7, corner=0.8, top=2.0, rough=0.7, name="Behind the guarded corridor")
    c.tunnel(STEPS, 5.0, 5.1, name="Rough stairs")
    x, y, z, hx, hz, h = CAVERN
    c.room(x, y, z, hx, hz, h, corner=5.0, top=5.0, rough=1.5, floor=False, name="Cavern")
    a, b, low = CAVERN_PIT
    c.room(x, low, (a + b) / 2, hx - 0.2, (b - a) / 2, y - low + 2.5, corner=3.0, rough=1.5, inset=0.0, name="Pit of the cavern")
    c.tunnel(QUARRY_WAY, 5.0, 4.8, name="Way to the quarry")
    c.room(*QUARRY, corner=1.0, top=1.6, rough=0.9, name="Quarry")
    for name, bx, by, bz, half, deep in BENCHES[1:]:
        c.block(bx - half - 2, bx + half + 2, 4.0, by, bz - deep, -90.0 if by < 15 else -90.0)
    c.tunnel(WEST, 5.0, 4.7, name="Way to the west")
    c.room(*HALL, corner=2.4, top=1.4, rough=1.1, name="Hall of pillars")
    for px, pz in HALL_PILLARS:
        c.pillar(px, pz, HALL_PILLAR_HALF, HALL[1], HALL[1] + HALL[5])
    for px, pz, half, low, high in CHIMNEYS:
        c.room(px, low, pz, half, half, high, corner=0.5, top=0.5, rough=0.35, inset=0.0, floor=False, name="Hoisting hole")
    c.tunnel(LAST_WAY, 5.0, 4.7, name="Last way")
    c.tunnel(RUN, 5.4, 5.0, corner=1.0, rough=0.9, name="The run")
    c.room(*LOFT, corner=0.8, top=1.0, rough=0.7, name="Loft")
    c.tunnel(MOUTH, MOUTH_WIDTH, MOUTH_HIGH, corner=0.5, rough=0.35, inset=0.05, floor=False, name="Mouth")
    c.extra = air
    c.window = (np.array([-8.0, 25.0, -7.0]), np.array([8.0, 38.5, 2.0]))
    return c


def along_door(p):
    """How far places lie from the middle of the chamber, along the line through the door."""
    a = math.radians(DOOR_ANGLE)
    return (p[:, 0] - RELIC[0]) * math.sin(a) - (p[:, 2] - RELIC[2]) * math.cos(a)


def stair_part(p):
    first = (p[:, 2] < -300) & (p[:, 0] < 47) & (along_door(p) < DOOR_CUT)
    return (p[:, 2] < SEAM_Z) & ~first


def gallery_part(p):
    return (p[:, 2] >= SEAM_Z) & (p[:, 2] < MOUTH_Z)


def from_rooms(p):
    """Distance to the rooms and tunnels alone, without the open air before the mountain."""
    rooms = hollow()
    rooms.extra = None
    return rooms.field(np.asarray(p, float))[0]


def on_crag(p):
    """Whether places lie on the outside of the crag and not in the hollow."""
    q = np.asarray(p, float)
    back = q[:, 2] - cliff_z(q[:, 1]) + 1.2
    return (back > -0.1) & (np.abs(nose(q)) < np.minimum(np.abs(back) * 0.9 + 0.12, 1.05)) & (from_rooms(q) > np.abs(nose(q)))


def surface(c, share=0.40):
    """The whole surface, thinned out where it is smooth. Every area gets it from here, so that they meet at the same corners."""
    import hashlib
    import bpy
    here = os.path.dirname(os.path.abspath(__file__))
    text = b"".join(open(os.path.join(here, n), "rb").read() for n in ("masons_layout.py", "masons_cave.py", "masons_way.py"))
    path = os.path.join(SCRATCH, "masons", hashlib.md5(text).hexdigest()[:12] + ".npz")
    if os.path.exists(path):
        z = np.load(path)
        return z["v"], z["f"]
    v, f = c.surface()
    p = v[f].mean(1)
    # The face of the mountain itself is not seen here, area_outside.py lays it; only the crag stays.
    f = f[~((from_rooms(p) > 1.0) & (p[:, 2] > -11) & (np.abs(p[:, 2] - cliff_z(p[:, 1]) + 1.2) < 0.7) & ~on_crag(p) & ((np.abs(p[:, 0]) > 4.4) | (p[:, 1] < 27.2) | (p[:, 1] > 35.6)))]
    data = bpy.data.meshes.new("Hollow")
    data.from_pydata(v.tolist(), [], f.tolist())
    o = bpy.data.objects.new("Hollow", data)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("Fewer", "DECIMATE")
    m.ratio = share
    o.modifiers.new("Triangles", "TRIANGULATE")
    done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    v = np.zeros(len(done.vertices) * 3, np.float32)
    done.vertices.foreach_get("co", v)
    f = np.zeros(len(done.polygons) * 3, np.int32)
    done.polygons.foreach_get("vertices", f)
    v, f = v.reshape(-1, 3).astype(float), f.reshape(-1, 3).astype(np.int64)
    bpy.data.objects.remove(o)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for old in os.listdir(os.path.dirname(path)):
        os.remove(os.path.join(os.path.dirname(path), old))
    np.savez_compressed(path, v=v, f=f)
    print("  hollow:", len(f), "triangles")
    return v, f


def rock(area, part):
    """What is seen of the rock in one of the areas: "stair", "gallery", or what of it belongs to Outside."""
    c = hollow()
    v, f = surface(c)
    p = v[f].mean(1)
    crag = on_crag(p)
    if part != "outside":
        f = f[stair_part(p) if part == "stair" else gallery_part(p) & ~crag]
    for name, m in painted(c, v, f[~crag & (p[:, 2] >= MOUTH_Z)] if part == "outside" else f):
        area.add(name, *tiles(m))
    if part == "outside":
        for name, m in painted(c, v, f[crag]):
            area.add("Mountain", *tiles(m))
    return c


def solids(area, part):
    c = hollow()
    keep = {"stair": stair_part, "gallery": lambda p: gallery_part(p) & ~on_crag_solid(p), "outside": lambda p: on_crag_solid(p) | ((p[:, 2] >= MOUTH_Z) & (np.abs(p[:, 0]) < 4) & (p[:, 1] > 27) & (p[:, 1] < 35))}[part]
    area.solid("Rock", solid_rock(c, keep))
    if part == "outside":
        return c
    side = {"stair": lambda z: z < SEAM_Z, "gallery": lambda z: z >= SEAM_Z}[part]
    for o in c.open:
        if o.floor and side(o.p[:, 2].mean() if isinstance(o, Tunnel) else o.z):
            area.solid("Floor", *o.ground())
    return c


def on_crag_solid(p):
    q = np.asarray(p, float)
    return (q[:, 2] > -9) & (np.abs(nose(q)) < 0.35) & ((np.abs(q[:, 0]) > 2.6) | (q[:, 1] > 33.4) | (q[:, 1] < 28.4))
