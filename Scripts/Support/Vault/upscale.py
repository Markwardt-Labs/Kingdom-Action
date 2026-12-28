"""Real-ESRGAN x4 by overlapping tiles that wrap around at the sides, as a panorama does (model: see SOURCES.md).

python -I upscale.py model.onnx picture.png out.png        needs onnxruntime, numpy, pillow (own venv)
Used for the two skies: raw/storm.png -> raw/storm4.png, raw/first.png -> raw/first4.png, which sky.py picks up."""
import sys

import numpy as np
import onnxruntime
from PIL import Image

EDGE, TILE = 24, 256


def main(model, source, target):
    net = onnxruntime.InferenceSession(model, providers=["CPUExecutionProvider"])
    entry = net.get_inputs()[0]
    kind = np.float16 if "float16" in entry.type else np.float32
    a = np.asarray(Image.open(source).convert("RGB")).astype(np.float32) / 255
    h, w = a.shape[:2]
    p = np.pad(np.pad(a, ((0, 0), (EDGE, EDGE), (0, 0)), "wrap"), ((EDGE, EDGE), (0, 0), (0, 0)), "reflect")
    out = np.zeros((h * 4, w * 4, 3), np.float32)
    e = EDGE * 4
    for y in range(0, h, TILE):
        for x in range(0, w, TILE):
            hh, ww = min(TILE, h - y), min(TILE, w - x)
            tile = p[y:y + hh + 2 * EDGE, x:x + ww + 2 * EDGE].transpose(2, 0, 1)[None].astype(kind)
            r = net.run(None, {entry.name: tile})[0][0].transpose(1, 2, 0)
            out[y * 4:(y + hh) * 4, x * 4:(x + ww) * 4] = r[e:e + hh * 4, e:e + ww * 4]
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(target)


if __name__ == "__main__":
    main(*sys.argv[1:4])
