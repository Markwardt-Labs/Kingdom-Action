"""Makes the texture set of the vault out of the raw paintings (see SOURCES.md for the prompts).

venv/bin/python textures.py [raw folder] [names ...]    needs numpy, pillow, scipy
With a raw folder the paintings are made tileable and saved as albedo; without one, only the derived maps are made again.
Per material: <Name>.jpg albedo, <Name>_n.png normal (OpenGL, as Godot wants it), <Name>_m.png R roughness, G height, B metal.
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "Assets", "Vault", "Textures"))

# name: (raw file, normal strength, roughness low, roughness high, how the height is read)
SET = {
    "WallBlocks": ("wall", 2.2, 0.62, 0.92, "joints"),
    "Flagstones": ("floor", 2.2, 0.55, 0.92, "joints"),
    "TempleFloor": ("slabs", 1.8, 0.38, 0.85, "joints"),
    "Stone": ("stone", 1.6, 0.6, 0.92, "plain"),
    "Rock": ("rock", 2.6, 0.66, 0.95, "plain"),
    "Mountain": ("mountain", 2.6, 0.75, 0.97, "plain"),
    "Hewn": ("hewn", 2.6, 0.72, 0.96, "plain"),
    "Rubble": ("rubble", 2.4, 0.7, 0.95, "joints"),
    "Dirt": ("dirt", 1.8, 0.85, 1.0, "plain"),
    "Moss": ("moss", 2.0, 0.85, 1.0, "plain"),
    "Meadow": ("meadow", 2.0, 0.85, 1.0, "plain"),
    "Wood": ("wood", 2.0, 0.65, 0.9, "joints"),
    "Iron": ("iron", 2.0, 0.32, 0.62, "plain"),
    "Gold": ("gold", 1.6, 0.24, 0.55, "plain"),
    "Bones": ("bones", 2.6, 0.55, 0.9, "joints"),
    "Trim": ("trim", 2.4, 0.5, 0.9, "joints"),
    "Bronze": ("door", 2.2, 0.35, 0.7, "joints"),
    "Bark": ("bark", 2.4, 0.8, 1.0, "plain"),
}


def load(path):
    return np.asarray(Image.open(path).convert("RGB"), np.float32) / 255


def seam(a, axis):
    """How much stronger the edge between the first and last row is than the edges inside."""
    d = np.abs(np.diff(a, axis=axis)).mean()
    first = np.take(a, 0, axis)
    last = np.take(a, -1, axis)
    return float(np.abs(first - last).mean() / max(d, 1e-6))


def blend(a, axis, width=96):
    """Offset blending: the last strip fades into what lies before the first pixels."""
    n = a.shape[axis] - width
    a = np.moveaxis(a, axis, 0)
    out = a[width:width + n].copy()
    t = np.linspace(0, 1, width)[:, None, None]
    t = t * t * (3 - 2 * t)
    out[n - width:] = out[n - width:] * (1 - t) + a[:width] * t
    return np.moveaxis(out, 0, axis)


def resize(a, w, h):
    channels = [np.asarray(Image.fromarray(a[..., i].astype(np.float32)).resize((w, h), Image.LANCZOS)) for i in range(a.shape[2])]
    return np.clip(np.stack(channels, -1), 0, 1)


def flatten(a, strength=0.6):
    """Takes out large bright and dark areas that would show the tiling."""
    low = np.stack([ndimage.gaussian_filter(a[..., i], a.shape[0] / 6, mode="wrap") for i in range(3)], -1)
    return np.clip(a - (low - a.mean((0, 1))) * strength, 0, 1)


def luminance(a):
    return a @ np.array([0.3, 0.59, 0.11], np.float32)


def gold_mask(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    warm = np.clip((np.minimum(r, g * 1.25) - b) * 5.0 - 0.75, 0, 1)
    return ndimage.gaussian_filter(warm, 0.8, mode="wrap")


def height_of(a, kind, wrap="wrap"):
    l = luminance(a)
    fine = l - ndimage.gaussian_filter(l, 6, mode=wrap)
    mid = ndimage.gaussian_filter(l, 2, mode=wrap) - ndimage.gaussian_filter(l, 28, mode=wrap)
    h = 0.5 * fine + 1.0 * mid
    if kind == "joints":
        # Joints are the dark lines: push them down so that the pieces stand out.
        dark = ndimage.gaussian_filter(l, 1.2, mode=wrap)
        limit = np.quantile(dark, 0.10)
        top = np.quantile(dark, 0.30)
        h = h + 0.45 * np.clip((dark - limit) / (top - limit), 0, 1)
    h -= h.min()
    return h / h.max()


def normal_of(h, strength, wrap="wrap"):
    h = ndimage.gaussian_filter(h, 0.7, mode=wrap)
    scale = strength * h.shape[0] / 1024 * 5.0
    dx = ndimage.sobel(h, axis=1, mode=wrap) / 8 * scale * 2
    dy = ndimage.sobel(h, axis=0, mode=wrap) / 8 * scale * 2
    n = np.stack([-dx, dy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n


def save_maps(name, a, strength, low, high, kind, wrap="wrap"):
    h = height_of(a, kind, wrap)
    n = normal_of(h, strength, wrap)
    Image.fromarray(np.round((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(os.path.join(OUT, name + "_n.png"), optimize=True)
    l = luminance(a)
    l = np.clip((l - np.quantile(l, 0.02)) / (np.quantile(l, 0.98) - np.quantile(l, 0.02)), 0, 1)
    rough = high + (low - high) * ndimage.gaussian_filter(l, 1.0, mode=wrap)
    metal = {"Iron": np.ones_like(l), "Gold": np.ones_like(l), "Bronze": np.ones_like(l)}.get(name, gold_mask(a))
    if name in ("Bark", "Dirt", "Moss", "Meadow", "Bones", "Wood", "Mountain", "Hewn", "Stone", "Rock"):
        metal = np.zeros_like(l)
    rough = rough * (1 - 0.45 * metal * (name not in ("Iron", "Gold", "Bronze")))
    m = np.stack([rough, h, metal], -1)
    Image.fromarray(np.round(np.clip(m, 0, 1) * 255).astype(np.uint8)).resize((512 * a.shape[1] // a.shape[0], 512), Image.BOX).save(os.path.join(OUT, name + "_m.png"), optimize=True)


def noise():
    """Large soft clouds for the color variation, four independent channels, 512, tileable."""
    r = np.random.default_rng(7)
    out = []
    for c in range(3):
        total = np.zeros((512, 512))
        for octave, sigma in enumerate((64, 32, 14, 6)):
            x = ndimage.gaussian_filter(r.standard_normal((512, 512)), sigma, mode="wrap")
            total += x / x.std() * 0.55 ** octave
        total = (total - total.min()) / (total.max() - total.min())
        ranks = np.argsort(np.argsort(total.ravel())).reshape(total.shape) / total.size
        out.append(0.5 * total + 0.5 * ranks)
    Image.fromarray(np.round(np.stack(out, -1) * 255).astype(np.uint8)).save(os.path.join(OUT, "Noise.png"))


def ripples():
    """Normal map of water: sum of tileable waves."""
    r = np.random.default_rng(3)
    y, x = np.mgrid[0:512, 0:512] / 512 * 2 * np.pi
    h = np.zeros((512, 512))
    for _ in range(70):
        fx, fy = r.integers(-14, 15, 2)
        f = np.hypot(fx, fy)
        if 2 <= f <= 14:
            h += np.sin(fx * x + fy * y + r.uniform(0, 6.28)) / f ** 1.1
    h = (h - h.min()) / (h.max() - h.min())
    n = normal_of(np.abs(h * 2 - 1) ** 0.8, 6.0)
    Image.fromarray(np.round((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(os.path.join(OUT, "Ripples_n.png"))


def cards(raw):
    """Leaves with an alpha channel, for the foliage cards."""
    path = os.path.join(raw, "leaves.png")
    if os.path.exists(path):
        Image.open(path).convert("RGBA").resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, "Leaves.png"), optimize=True)


def plants(raw, side=512, margin=10):
    """Everything that grows on the ground in one picture of three by two cells. Every plant fills its cell and stands on its lower edge."""
    paths = [os.path.join(raw, name + ".png") for name in ("turf-1", "turf-2", "plants")]
    if not all(os.path.exists(path) for path in paths):
        return
    first, second, sheet = [np.asarray(Image.open(path).convert("RGBA"), np.float32) / 255 for path in paths]
    h, w = sheet.shape[0] // 2, sheet.shape[1] // 2
    out = np.zeros((side * 2, side * 3, 4), np.float32)
    for i, a in enumerate((first, second, sheet[:h, :w], sheet[:h, w:], sheet[h:, :w], sheet[h:, w:])):
        # Only the plant itself: a neighbor may reach over the line between them.
        parts, count = ndimage.label(ndimage.binary_dilation(a[..., 3] > 0.2, iterations=3))
        sizes = ndimage.sum(a[..., 3], parts, np.arange(1, count + 1))
        keep = np.isin(parts, 1 + np.flatnonzero(sizes > sizes.max() * 0.004))
        rows, columns = np.flatnonzero((keep & (a[..., 3] > 0.3)).any(1)), np.flatnonzero((keep & (a[..., 3] > 0.3)).any(0))
        a = np.where(keep[..., None], a, 0)[rows[0]:rows[-1] - 3, columns[0]:columns[-1] + 1]
        solid = a[..., :3] * a[..., 3:]
        small = resize(np.concatenate([solid, a[..., 3:]], -1), side - 2 * margin, side - margin)
        # The color runs on beyond the edge of the plant, so that no dark rim shows where the picture is drawn small.
        color, weight = small[..., :3], small[..., 3]
        total, share = color.copy(), weight.copy()
        for reach in (2, 6, 18, 60):
            wide = ndimage.gaussian_filter(weight, reach)
            miss = np.clip(1 - share, 0, 1)
            total += np.stack([ndimage.gaussian_filter(color[..., c], reach) for c in range(3)], -1) / np.maximum(wide, 1e-4)[..., None] * miss[..., None] * np.clip(wide * 40, 0, 1)[..., None]
            share += miss * np.clip(wide * 40, 0, 1)
        cell = np.zeros((side, side, 4), np.float32)
        cell[margin:, margin:side - margin] = np.concatenate([total / np.maximum(share, 1e-4)[..., None], weight[..., None]], -1)
        cell[:margin, :, :3] = cell[margin, :, :3]
        cell[:, :margin, :3], cell[:, side - margin:, :3] = cell[:, margin:margin + 1, :3], cell[:, side - margin - 1:side - margin, :3]
        y, x = i // 3 * side, i % 3 * side
        out[y:y + side, x:x + side] = cell
    Image.fromarray(np.round(np.clip(out, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "Plants.png"), optimize=True)


def main(raw=None, *only):
    os.makedirs(OUT, exist_ok=True)
    if raw:
        cards(raw)
        plants(raw)
    for name, (source, strength, low, high, kind) in SET.items():
        if only and name not in only:
            continue
        path = os.path.join(OUT, name + ".jpg")
        wrap = "nearest" if name == "Bronze" else "wrap"
        if raw:
            a = load(next(p for p in (os.path.join(raw, source + ".png"), os.path.join(raw + "0", source + ".png")) if os.path.exists(p)))
            note = ""
            if name == "Trim":
                # Every band repeats whole ornaments: the chain has five links in 984 pixels.
                band = resize(a[:255, :984], 1024, 255)
                a = np.concatenate([band, a[255:]], 0)
            elif name != "Bronze":
                sx, sy = seam(a, 1), seam(a, 0)
                note = f"seam {sx:.2f} {sy:.2f}"
                if sx > 3.0:
                    a = blend(a, 1)
                if sy > 3.0:
                    a = blend(a, 0)
                a = resize(flatten(a), 1024, 1024)
                if name == "Hewn":
                    a = a.mean((0, 1)) + (a - a.mean((0, 1))) * 0.72          # calmer: people fight in front of it
                note += f" -> {seam(a, 1):.2f} {seam(a, 0):.2f}"
            Image.fromarray(np.round(a * 255).astype(np.uint8)).save(path, quality=93, subsampling=0)
            print(name, a.shape, note)
        a = load(path)
        save_maps(name, a, strength, low, high, kind, wrap)
    noise()
    ripples()


if __name__ == "__main__":
    main(*sys.argv[1:])
