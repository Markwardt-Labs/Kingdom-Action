"""Turns the pictures of reliefs and statues and their depth maps (depth.py) into the sources of the sculpting scripts.

venv/bin/python sculpt_sources.py raw-folder depth-folder       needs numpy, pillow, scipy
Writes Heights/<name>.png (16 bit height), Heights/<name>_a.png (outline) and the textures that carry the fine detail.
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import OUT, gold_mask, luminance, normal_of

HERE = os.path.dirname(os.path.abspath(__file__))
HEIGHTS = os.path.join(HERE, "Heights")
STATUES = {"Smith": 1338, "Huntress": 1345, "Ferrywoman": 1381, "Scholar": 1378, "Orvane": 1421}   # row at which the plinth begins


def save16(a, name):
    os.makedirs(HEIGHTS, exist_ok=True)
    Image.fromarray(np.round(np.clip(a, 0, 1) * 65535).astype(np.uint16)).save(os.path.join(HEIGHTS, name + ".png"))


def save8(a, path):
    Image.fromarray(np.round(np.clip(a, 0, 1) * 255).astype(np.uint8)).save(path, optimize=True)


def level(d, keep):
    """Depth guesses lean towards the bottom of a picture: takes most of that lean out."""
    rows = np.median(d, 1)
    y = np.linspace(-0.5, 0.5, len(rows))
    slope = np.polyfit(y, rows, 1)[0]
    d = d - y[:, None] * slope * (1 - keep)
    lo, hi = np.quantile(d, 0.002), np.quantile(d, 0.998)
    return np.clip((d - lo) / (hi - lo), 0, 1)


def fine_height(d, l, coarse=24):
    return 3.0 * (d - ndimage.gaussian_filter(d, coarse)) + 0.55 * (ndimage.gaussian_filter(l, 0.8) - ndimage.gaussian_filter(l, 14))


def relief(raw, depth, name, out, keep=0.25):
    a = np.asarray(Image.open(os.path.join(raw, name + ".png")).convert("RGB"), np.float32) / 255
    d = level(np.load(os.path.join(depth, name + ".npy")), keep)
    l = luminance(a)
    h = d + 0.10 * (ndimage.gaussian_filter(l, 1.5) - ndimage.gaussian_filter(l, 20))
    save16(np.asarray(Image.fromarray(ndimage.gaussian_filter(h, 1.0)).resize((768, 512), Image.BICUBIC)), out)
    if name == "facade":
        shade(a, d, None, "Facade")
        return
    Image.fromarray(np.round(a * 255).astype(np.uint8)).save(os.path.join(OUT, out + ".jpg"), quality=93, subsampling=0)
    n = normal_of(fine_height(d, l) * 1.0, 1.7, "nearest")
    save8(n * 0.5 + 0.5, os.path.join(OUT, out + "_n.png"))
    gold = gold_mask(a)
    m = np.stack([0.85 - 0.2 * l - 0.35 * gold, np.clip(0.5 + fine_height(d, l), 0, 1), gold], -1)
    Image.fromarray(np.round(np.clip(m, 0, 1) * 255).astype(np.uint8)).resize((768, 512), Image.BOX).save(os.path.join(OUT, out + "_m.png"), optimize=True)


def shade(a, d, mask, name):
    """R painted light and shade of the clay (0.5 is neutral), G and B the slopes of the fine detail."""
    l = luminance(a)
    if mask is not None:     # the empty places take the color of the nearest stone, so that no dark rim appears
        inside = ndimage.binary_erosion(mask > 0.9, iterations=3)
        i = ndimage.distance_transform_edt(~inside, return_distances=False, return_indices=True)
        l, d = l[tuple(i)], d[tuple(i)]
    big = ndimage.gaussian_filter(l, 90)
    s = np.clip(0.5 + (l - big) * 1.25, 0, 1)
    n = normal_of(fine_height(d, l), 1.9, "nearest")
    save8(np.stack([s, n[..., 0] * 0.5 + 0.5, n[..., 1] * 0.5 + 0.5], -1), os.path.join(OUT, "Statue" + name + ".png"))


def statue(raw, depth, name, cut):
    im = np.asarray(Image.open(os.path.join(raw, f"st_{name.lower()}.png")).convert("RGBA"), np.float32) / 255
    d = np.load(os.path.join(depth, f"st_{name.lower()}.npy"))
    mask = im[..., 3]
    inside = ndimage.binary_erosion(mask > 0.9, iterations=5)
    i = ndimage.distance_transform_edt(~inside, return_distances=False, return_indices=True)
    solid = d[tuple(i)]
    a = np.where(mask[..., None] > 0, im[..., :3], 0.6)
    shade(a, solid, mask, name)
    l = luminance(a)[tuple(i)]
    h = solid + 0.05 * (ndimage.gaussian_filter(l, 2) - ndimage.gaussian_filter(l, 24))
    h, mask = h[:cut], mask[:cut]
    size = (512, int(round(cut / 2)))
    save16(np.asarray(Image.fromarray(ndimage.gaussian_filter(h, 1.2)).resize(size, Image.BICUBIC)), "Statue" + name)
    small = np.asarray(Image.fromarray(ndimage.gaussian_filter(mask, 1.0)).resize(size, Image.BICUBIC))
    save8(small, os.path.join(HEIGHTS, f"Statue{name}_a.png"))
    # How far a point is from the outline, and how wide the part is that it belongs to (radius of the largest disc over it).
    far = ndimage.distance_transform_edt(np.pad(small > 0.5, ((1, 0), (1, 1))))[1:, 1:-1]
    wide = far.copy()
    for r in np.arange(1.0, far.max(), 1.0):
        reach = ndimage.distance_transform_edt(far < r) <= r - 0.5
        wide = np.where(reach & (small > 0.5), np.maximum(wide, r), wide)
    save16(np.minimum(far / 256, 1), f"Statue{name}_d")
    save16(np.minimum(ndimage.gaussian_filter(wide, 4) / 256, 1), f"Statue{name}_w")


if __name__ == "__main__":
    raw, depth = sys.argv[1:3]
    for i in range(1, 6):
        relief(raw, depth, f"panel{i}", f"Relief{i}")
    relief(raw, depth, "facade", "Facade", 0.45)
    for name, cut in STATUES.items():
        statue(raw, depth, name, cut)
