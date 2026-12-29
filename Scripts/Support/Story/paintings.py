"""Cuts the two views of the capital, in peace and under siege, out of the one picture they were painted in.

python3 -B paintings.py        needs numpy and pillow
They were painted together so that both show the same city from the same place."""
import os

import numpy
from PIL import Image, ImageFilter

here = os.path.dirname(os.path.abspath(__file__))
story = f"{here}/../../../Assets/Story"
size = (1536, 1024)  # That of the other paintings of the opening.


def panels(picture):
    """The upper and the lower picture, without the black line between them."""
    brightness = numpy.asarray(picture.convert("L"), float).mean(1)
    middle = picture.height // 2
    line = [row for row in range(middle - 40, middle + 40) if brightness[row] < 30]
    return picture.crop((0, 0, picture.width, line[0])), picture.crop((0, line[-1] + 1, picture.width, picture.height))


if __name__ == "__main__":
    pair = Image.open(f"{here}/Art/capital.png").convert("RGB")
    peace, siege = panels(pair)
    height = min(peace.height, siege.height, round(pair.width * size[1] / size[0]))  # Cut at the foot, so that no spire is lost.

    for name, panel in (("Peace", peace), ("Siege", siege)):
        large = panel.crop((0, 0, panel.width, height)).resize(size, Image.LANCZOS)
        large.filter(ImageFilter.UnsharpMask(1.2, 60, 2)).save(f"{story}/{name}.jpg", quality=92)
        print(name, large.size)
