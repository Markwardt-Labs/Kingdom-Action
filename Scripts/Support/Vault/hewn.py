"""Paints the two textures the masons' way needs out of what is there already: python3 hewn.py

Hewn: plain stone in warmer brown with the marks of picks, rows of short grooves in patches. Rope: twisted strands.
Per texture <Name>.jpg, <Name>_n.png (OpenGL) and <Name>_m.png (R roughness, G height, B metal), as textures.py makes them. Needs numpy and pillow."""
import os

import numpy as np
from PIL import Image

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "Assets", "Vault", "Textures"))
SIZE = 1024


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


def grooves(r):
    """Depth of the pick marks: strokes that all run the same way within a patch, a little curved, deepest where the point went in."""
    depth, rim = np.zeros((SIZE, SIZE)), np.zeros((SIZE, SIZE))
    n = 6
    seeds = [((i + r.uniform(0.1, 0.9)) * SIZE / n, (j + r.uniform(0.1, 0.9)) * SIZE / n, r.uniform(-0.75, 0.75) + (np.pi / 2 if r.random() < 0.28 else 0)) for i in range(n) for j in range(n)]
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(float)
    best, which = np.full((SIZE, SIZE), 1e9), np.zeros((SIZE, SIZE), int)
    wrap = lambda d: (d + SIZE / 2) % SIZE - SIZE / 2
    wob = blur(r.standard_normal((SIZE, SIZE)), 22)
    wob = wob / wob.std() * 16
    for k, (x, y, _) in enumerate(seeds):
        d = np.hypot(wrap(xx - x + wob), wrap(yy - y + np.roll(wob, 300, 0)))
        near = d < best
        best, which = np.where(near, d, best), np.where(near, k, which)
    for k, (x, y, angle) in enumerate(seeds):
        c, s = np.cos(angle), np.sin(angle)
        for row in range(-7, 8):
            step = r.uniform(-20, 20)
            for col in range(-4, 5):
                if r.random() < 0.14:
                    continue
                u, v = col * 58 + step + r.uniform(-9, 9), row * 21 + r.uniform(-4, 4)
                px, py = x + u * c - v * s, y + u * s + v * c
                long, wide = r.uniform(18, 32), r.uniform(4.0, 7.0)
                turn = angle + r.uniform(-0.16, 0.16)
                x0, y0 = int(px) - 40, int(py) - 40
                gy, gx = np.mgrid[y0:y0 + 81, x0:x0 + 81]
                ex, ey = gx - px, gy - py
                a, b = ex * np.cos(turn) + ey * np.sin(turn), -ex * np.sin(turn) + ey * np.cos(turn)
                b = b + (a / long) ** 2 * 3.0
                t = np.clip((a + long) / (2 * long), 0, 1)
                shape = np.clip(1 - np.abs(b) / (wide * (0.45 + 0.55 * t)), 0, 1) * (np.abs(a) < long) * (0.35 + 0.65 * t)
                iy, ix = gy % SIZE, gx % SIZE
                mine = which[iy, ix] == k
                power = r.uniform(0.6, 1.0)
                depth[iy, ix] = np.maximum(depth[iy, ix], shape * power * mine)
                edge = np.clip(1 - np.abs(b + wide * 1.1) / 3.0, 0, 1) * (np.abs(a) < long * 0.9) * mine
                rim[iy, ix] = np.maximum(rim[iy, ix], edge * power)
    return depth, rim, which, len(seeds)


def hewn():
    r = np.random.default_rng(41)
    stone = np.asarray(Image.open(os.path.join(OUT, "Stone.jpg")).convert("RGB").resize((SIZE, SIZE)), float) / 255
    light = stone @ [0.3, 0.59, 0.11]
    light = (light - blur(light, 60)) * 1.5
    depth, rim, which, n = grooves(r)
    tone = blur(r.uniform(-1, 1, n)[which], 5)
    warm = blur(r.standard_normal((SIZE, SIZE)), 70)
    warm = warm / warm.std()
    base = np.array([0.405, 0.350, 0.315])[None, None] * (1 + 0.10 * tone[..., None]) * (1 + np.stack([0.06 * warm, 0.01 * warm, -0.07 * warm], -1))
    fine = blur(r.standard_normal((SIZE, SIZE)), 1.6)
    fine = fine / fine.std()
    value = 1 + light * 1.9 - 0.62 * blur(depth, 1.0) + 0.62 * blur(rim, 1.1) + 0.030 * fine
    color = base * value[..., None]
    color += (np.array([0.16, 0.10, 0.20]) - 0.12)[None, None] * depth[..., None] * 0.5       # the hollows go to violet
    height = 0.55 * light - 1.0 * blur(depth, 1.4) + 0.30 * blur(rim, 1.2) + 0.22 * tone
    save("Hewn", color, height, 3.6, 0.93)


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
    hewn()
    rope()
