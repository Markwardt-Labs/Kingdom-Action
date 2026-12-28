"""Turns a painted or clay picture into a height map (0 far, 1 near) with Depth Anything V2 Small (Apache-2.0, see SOURCES.md).

python -I depth.py model.onnx picture.png out.npy [width of the network input, a multiple of 14]
Needs onnxruntime, numpy, pillow and scipy (own venv). Only needed when the raw pictures change: the results are kept in Textures/.
"""
import sys

import numpy as np
import onnxruntime
from PIL import Image
from scipy import ndimage


def run(session, image, width):
    w = width // 14 * 14
    h = int(round(image.height / image.width * w / 14)) * 14
    x = np.asarray(image.convert("RGB").resize((w, h), Image.BICUBIC), np.float32) / 255
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    y = session.run(None, {session.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0]
    y = (y - y.min()) / (y.max() - y.min())
    return np.asarray(Image.fromarray(y.astype(np.float32)).resize(image.size, Image.BICUBIC))


def main(model, source, target, width=1022):
    options = onnxruntime.SessionOptions()
    options.enable_cpu_mem_arena = False
    session = onnxruntime.InferenceSession(model, options, providers=["CPUExecutionProvider"])
    image = Image.open(source)
    if image.mode == "RGBA":
        back = Image.new("RGBA", image.size, (0, 0, 0, 255))
        image = Image.alpha_composite(back, image)
    image = image.convert("RGB")
    # The coarse pass gives the right order of the masses, the fine pass the detail inside of them.
    coarse = run(session, image, 518)
    fine = run(session, image, int(width))
    s = image.width / 40
    depth = coarse * 0.35 + fine * 0.65
    depth = ndimage.gaussian_filter(depth, s) * 0.0 + depth
    np.save(target, depth.astype(np.float32))
    Image.fromarray((np.clip(depth, 0, 1) * 255).astype(np.uint8)).save(target.replace(".npy", ".png"))


if __name__ == "__main__":
    main(*sys.argv[1:])
