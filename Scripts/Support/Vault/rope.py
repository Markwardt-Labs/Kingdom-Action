"""Computes the texture of the ropes: python3 rope.py

Twisted strands, as Rope.jpg, Rope_n.png (OpenGL) and Rope_m.png (R roughness, G height, B metal), as textures.py makes them. Needs numpy and pillow."""
import os

import numpy as np
from PIL import Image

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "Assets", "Vault", "Textures"))


def blur(a, sigma):
    """Gauss that wraps around, by way of the spectrum."""
    fy, fx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.fftfreq(a.shape[1])[None]
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g))


def save(name, color, height, strength, rough):
    h = blur(height, 0.8)
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.stack([-dx, dy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    byte = lambda a: Image.fromarray(np.round(np.clip(a, 0, 1) * 255).astype(np.uint8))
    byte(color).save(os.path.join(OUT, name + ".jpg"), quality=93, subsampling=0)
    byte(n * 0.5 + 0.5).save(os.path.join(OUT, name + "_n.png"), optimize=True)
    k = (h - h.min()) / (h.max() - h.min())
    byte(np.stack([rough - 0.18 * k, k, 0 * k], -1)).resize((512, 512 * color.shape[0] // color.shape[1]), Image.BOX).save(os.path.join(OUT, name + "_m.png"), optimize=True)


def rope():
    """Across: one turn around the rope. Along: four strands."""
    h, w = 256, 256
    y, x = np.mgrid[0:h, 0:w] / 256.0
    r = np.random.default_rng(5)
    strand = (x * 1.0 + y * 3.0) % (1 / 3.0) * 3.0
    body = np.sin(np.pi * strand) ** 0.6
    fibre = np.sin((x * 9 + y * 5) * 2 * np.pi * 2) * 0.5 + 0.5
    fuzz = blur(r.standard_normal((h, w)), 1.0)
    fuzz = fuzz / fuzz.std()
    value = (0.30 + 0.75 * body) * (0.86 + 0.20 * fibre) * (1 + 0.07 * fuzz)
    color = np.array([0.56, 0.43, 0.27])[None, None] * value[..., None]
    color += np.array([0.05, 0.01, 0.07])[None, None] * (1 - body[..., None])
    save("Rope", color, body + 0.12 * fibre, 2.4, 0.95)


if __name__ == "__main__":
    rope()
