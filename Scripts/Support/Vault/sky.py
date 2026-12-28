"""Makes the two sky panoramas out of the raw paintings: venv/bin/python sky.py <raw folder>   needs numpy, pillow, scipy

The paintings (3:2, seamless sideways apart from a thin seam) are enlarged with Real-ESRGAN beforehand (<name>4.png), stretched to
2:1, closed at the seam, calmed at the poles and turned so that the burning city and the first light lie toward the valley (+X +Z).
In a PanoramaSkyMaterial the left edge of the picture is -Z, a quarter +X, the middle +Z."""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "Assets", "Sky"))
W, H = 4096, 2048
SKIES = {"storm_night": ("storm", -0.125), "first_light": ("first", -0.105)}


def make(raw, source, turn):
    path = os.path.join(raw, source + "4.png")
    picture = Image.open(path if os.path.exists(path) else os.path.join(raw, source + ".png")).convert("RGB")
    a = np.asarray(picture.resize((W, H), Image.LANCZOS), np.float32) / 255
    # The seam: the last strip fades into the first one mirrored in time, over 120 points.
    n = 120
    t = np.linspace(0, 1, n)[None, :, None]
    t = t * t * (3 - 2 * t)
    low = ndimage.gaussian_filter(a, (6, 0, 0))
    step = (low[:, :1] - low[:, -1:]) * 0.5
    a[:, -n:] += step * t
    a[:, :n] -= step * (1 - t)
    # The poles: the rows are blurred sideways as much as they are squeezed on the sphere.
    for y in list(range(0, 190)) + list(range(H - 190, H)):
        v = min(y, H - 1 - y) + 0.5
        squeeze = 1 / np.sin(v / H * np.pi)
        sigma = min(squeeze * 1.4, W / 3)
        if sigma > 6:
            a[y] = ndimage.gaussian_filter1d(a[y], sigma, axis=0, mode="wrap")
    a = np.roll(a, int(turn * W), axis=1)
    return Image.fromarray(np.round(np.clip(a, 0, 1) * 255).astype(np.uint8))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, (source, turn) in SKIES.items():
        made = make(sys.argv[1], source, turn)
        made.save(os.path.join(OUT, name + ".jpg"), quality=90, subsampling=0)
        print(name, made.size, os.path.getsize(os.path.join(OUT, name + ".jpg")) // 1000, "kB")
