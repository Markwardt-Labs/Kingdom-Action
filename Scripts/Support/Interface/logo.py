"""Draws the logo: the winged skull crest over its title, with a greatsword lying behind the letters.

python3 logo.py (needs Pillow and NumPy; writes the logo and its versions into the gallery, and what the game shows
into its assets)
"""
import os

import numpy
from PIL import Image, ImageChops, ImageDraw, ImageFilter

here = os.path.dirname(os.path.abspath(__file__))
repository = os.path.abspath(f"{here}/../../..")

steel, black, white = (152, 152, 154), (0, 0, 0), (244, 244, 242)
blade_face = white
maximum_yellow = (255, 198, 16)
silver = (190, 190, 194)  # Bright, but clearly darker than the white of the blade and the skull.

title_scale = 1.32
title_width = 1.25  # The words are drawn out sideways by this much,
might_narrower = 1.15  # less what the letters of the second are already drawn wider than those of the first.
crest_scale = 1.38
crest_overlap = 212  # How far the tops of the title reach up over the bottom of the crest.
between_lines = 46  # How far above the middle of the title its two lines meet, where the middle of the blade lies.
# The drawn sword is made to fit: its barbs stand clear between the guard and the first letter, only the clean blade
# runs behind the title, and the point goes as far out as the pommel.
hilt_scale = 1.28
hilt_height = 1.15
blade_height = 1.9
guard_column = 545  # Columns of the drawing: left of this is the hilt,
blade_column = 390  # the blade begins behind the guard,
barbs_column = 770  # and its barbs end here.
barbs_length = 130
midline = 508  # The row of the ridge of the blade,
barbed = (552, 800)  # the columns whose barbs are repeated, turned round, towards the point,
barbed_again = (1210, 1396)  # and the columns where they are repeated.
barb_reach = 0.85  # How long the repeated barbs are beside the ones behind the guard.
icon_sizes = (16, 24, 32, 48, 64, 96, 128, 256, 512, 1024)


def art(name):
    return Image.open(f"{here}/Art/{name}.png").convert("RGB")


def shapes(mask):
    """The connected shapes of a mask, as (left, top, right, bottom, mask)."""
    runs, parent, above = [], [], []

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for y in range(mask.shape[0]):
        edges = numpy.flatnonzero(numpy.diff(numpy.concatenate(([0], mask[y].view(numpy.int8), [0]))))
        row = []
        for x0, x1 in zip(edges[::2], edges[1::2]):
            i = len(runs)
            runs.append((y, x0, x1))
            parent.append(i)
            for j in above:
                if runs[j][1] <= x1 and runs[j][2] >= x0:
                    parent[root(j)] = root(i)
            row.append(i)
        above = row
    groups = {}
    for i in range(len(runs)):
        groups.setdefault(root(i), []).append(runs[i])
    for group in groups.values():
        shape = numpy.zeros(mask.shape, bool)
        for y, x0, x1 in group:
            shape[y, x0:x1] = True
        yield min(r[1] for r in group), group[0][0], max(r[2] for r in group), group[-1][0] + 1, shape


def letters(picture, top):
    """Where the bone letters of a picture are, and where the red ones, of those which begin no higher than a row."""
    a = numpy.asarray(picture).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    words = []
    for ink in ((r > 205) & (g > 200) & (b > 190), (r > 100) & (g < 80) & (b < 80)):
        found = numpy.zeros(r.shape, bool)
        for _, upper, _, _, shape in shapes(ink):
            if upper >= top and shape.sum() > 2000:
                found |= shape
        words.append(Image.fromarray((found * 255).astype(numpy.uint8)))
    return words


def inked(picture):
    return Image.fromarray(((numpy.asarray(picture).max(2) > 60) * 255).astype(numpy.uint8))


def lined(picture, alpha, width):
    """A picture cut to an outline, with a black line round it."""
    pad = width * 2
    wide = Image.new("L", (picture.width + pad * 2, picture.height + pad * 2), 0)
    wide.paste(alpha, (pad, pad))
    grown = wide.filter(ImageFilter.GaussianBlur(width / 2)).point(lambda v: 255 if v > 6 else 0).filter(ImageFilter.GaussianBlur(1))
    out = Image.new("RGBA", wide.size, (*black, 0))
    out.putalpha(grown)
    ink = picture.convert("RGBA")
    ink.putalpha(alpha)
    out.alpha_composite(ink, (pad, pad))
    return out


def gilded(picture):
    """The first word is drawn in bone white: turns it yellow, soft edges and all. The red word stays."""
    a = numpy.asarray(picture).astype(float)
    pale = a[..., 1] > a[..., 0] * 0.6
    a[pale] = numpy.clip(a[pale][:, 1:2] / 236, 0, 1) * maximum_yellow
    return Image.fromarray(a.astype(numpy.uint8))


def metal(picture):
    """Where the grey metal of a picture is, soft edges and all, but not the soft edges of what is white."""
    a = numpy.asarray(picture).astype(int)
    high, low = a.max(2), a.min(2)
    grey = (high - low < 30) & (high > 25) & (high < 215)

    def filtered(mask, *filters):
        image = Image.fromarray((mask * 255).astype(numpy.uint8))
        for each in filters:
            image = image.filter(each)
        return numpy.asarray(image) > 0

    solid = filtered(grey & (high > 80), ImageFilter.MinFilter(5), ImageFilter.MaxFilter(5))
    return grey & (filtered(solid, ImageFilter.MaxFilter(3)) | ~filtered(low > 200, ImageFilter.MaxFilter(7)))


def painted(picture, mask, color):
    """Gives what is under a mask another colour, keeping how light each pixel is beside the full colour."""
    a = numpy.asarray(picture).astype(float)
    a[mask] = numpy.clip(a[mask].max(1, keepdims=True) / steel[0], 0, 1) * color
    return Image.fromarray(a.astype(numpy.uint8))


def recolored(picture):
    """The winged skull with a yellow crown, and all its other grey parts silver. What is red stays red."""
    grey = metal(picture)
    crown = numpy.zeros(grey.shape, bool)
    crown[:375, 590:950] = True
    return painted(painted(picture, grey & crown, maximum_yellow), grey & ~crown, silver)


def title():
    """The lettering of the first skull crest, its first word yellow and both words drawn out to letters of one width."""
    picture = art("logo-lettering")
    words = [alpha.filter(ImageFilter.MaxFilter(3)) for alpha in letters(picture, 335)]
    picture = gilded(picture)
    placed = []
    for alpha, width in zip(words, (title_width, title_width / might_narrower)):
        box = alpha.getbbox()
        size = (round((box[2] - box[0]) * title_scale * width), round((box[3] - box[1]) * title_scale))
        word = lined(picture.crop(box).resize(size, Image.LANCZOS), alpha.crop(box).resize(size, Image.LANCZOS), 10)
        # Each word stays centred where it was.
        x = round((box[0] + box[2]) / 2 * title_scale - word.width / 2)
        y = round((box[1] + box[3]) / 2 * title_scale - word.height / 2)
        placed.append((word, x, y))
    left, top = min(x for _, x, _ in placed), min(y for _, _, y in placed)
    size = (max(x + word.width for word, x, _ in placed) - left, max(y + word.height for word, _, y in placed) - top)
    out = Image.new("RGBA", size, (*black, 0))
    for word, x, y in placed:
        out.alpha_composite(word, (x - left, y - top))
    return out


def set_pendant(crest):
    """Gives the gem under the chin of the skull a setting, which the concept art lost, and the two thorns beside it
    their points, which went with the lettering."""
    scale = 4
    middle, row, first = 770, 657, 694  # The gem, and the row from which the thorns are drawn again.
    patch = Image.new("RGBA", (80 * scale, 140 * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(patch)

    def filled(points, color):
        draw.polygon([((x - middle + 40) * scale, (y - row + 70) * scale) for x, y in points], fill=(*color, 255))

    for side in (-1, 1):
        ImageDraw.Draw(crest).rectangle((middle + min(side * 14, side * 36), first, middle + max(side * 14, side * 36), first + 24), fill=(*black, 255))
    for above, half_width, below, color in ((59, 37, 66, black), (51, 27, 51, steel), (32, 15, 32, black), (26, 11, 26, (217, 13, 22))):
        filled([(middle, row - above), (middle + half_width, row), (middle, row + below), (middle - half_width, row)], color)
    for side in (-1, 1):
        filled([(middle + side * 22.5, first), (middle + side * 16.5, first), (middle + side * 12, first + 17)], steel)
    crest.alpha_composite(patch.resize((80, 140), Image.LANCZOS), (middle - 40, row - 70))


def mend_knuckle(picture):
    """Draws again the joint of a wing bone that the concept art lost."""
    scale = 4
    a = numpy.array(picture)
    patch = a[574:597, 1212:1245]
    patch[patch.max(2) < 40] = (203, 19, 30)
    out = Image.fromarray(a)
    # The torn lower edge of the wing below it.
    points = [(1212, 596), (1217, 603), (1222, 598), (1229, 611), (1233, 599), (1239, 602), (1244, 596)]
    torn = Image.new("L", (32 * scale, 16 * scale), 0)
    ImageDraw.Draw(torn).polygon([((x - 1212) * scale, (y - 596) * scale) for x, y in points], fill=255)
    out.paste((203, 19, 30), (1212, 596), torn.resize((32, 16), Image.LANCZOS))
    joint = Image.new("RGBA", (30 * scale, 26 * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(joint)
    draw.ellipse((2 * scale, scale, 28 * scale, 25 * scale), fill=(*black, 255))
    draw.ellipse((6 * scale, 4 * scale, 24 * scale, 21 * scale), fill=(*steel, 255))
    joint = joint.resize((30, 26), Image.LANCZOS)
    out.paste(joint, (1214, 565), joint)
    return out


def crest():
    """The winged skull, without the title that was under it."""
    picture = art("logo-wings")
    words = ImageChops.lighter(*letters(picture, 660)).filter(ImageFilter.MaxFilter(25))
    picture.paste(black, (0, 0), words)
    picture = picture.convert("RGBA")
    set_pendant(picture)
    picture = recolored(mend_knuckle(picture.convert("RGB"))).crop((0, 0, picture.width, 790))
    left, top, right, bottom = inked(picture).getbbox()
    box = (left - 16, top - 16, right + 16, bottom + 16)  # Room for the outline to grow round the outermost tips.
    picture = picture.crop(box)
    grown = inked(picture).filter(ImageFilter.GaussianBlur(4)).point(lambda v: 255 if v > 6 else 0)
    # The black of the eyes, the nose and the mouth is part of the skull. The holes in the wings stay open.
    solid = numpy.array(grown)
    for left, top, right, bottom, shape in shapes(solid == 0):
        if left + box[0] >= 640 and right + box[0] <= 900 and top + box[1] >= 300 and bottom + box[1] <= 640:
            solid[shape] = 255
    grown = Image.fromarray(solid)
    return lined(picture, grown, 4)


def opaque(mask):
    """A mask grown to take in the black linework round and inside it."""
    return Image.fromarray((mask * 255).astype(numpy.uint8)).filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 6 else 0)


def joined(picture, spans, height):
    """Upright strips of a picture side by side, each stretched to its own length: (box, length)."""
    out = Image.new(picture.mode, (sum(length for _, length in spans), height))
    x = 0
    for box, length in spans:
        out.paste(picture.crop(box).resize((length, height), Image.LANCZOS), (x, 0))
        x += length
    return out


def refaced(picture):
    """The sword is drawn with a blue blade: swaps the blue for the colour of the face, soft edges and all."""
    a = numpy.asarray(picture).astype(float)
    drawn = numpy.array((0, 22, 200), float)
    share = numpy.clip((a[..., 2] - (a[..., 0] + a[..., 1]) / 2) / (drawn[2] - drawn[1] / 2), 0, 1)
    return Image.fromarray(numpy.clip(a + share[..., None] * (numpy.array(blade_face) - drawn), 0, 255).astype(numpy.uint8))


def spiked(picture):
    """The barbs behind the guard again near the point, facing it, narrowed to meet the blade there at both ends."""
    scale = 4
    source = numpy.asarray(picture.resize((picture.width * scale, picture.height * scale), Image.LANCZOS))
    (first, last), (start, end) = barbed, barbed_again
    rows = numpy.arange((midline - 110) * scale, (midline + 110) * scale)
    out = numpy.zeros((len(rows), (end - start) * scale, 3), numpy.uint8)
    for i in range(out.shape[1]):
        along = i / (out.shape[1] - 1)
        column = last + (first - last) * along
        at = start + (end - start) * along
        # Half the height of the face and of the whole blade without barbs, as drawn and where the barbs go.
        drawn_face = numpy.interp(column, (552, 660, 715, 800), (26, 27, 24, 22))
        drawn_edge = numpy.interp(column, (552, 660, 715, 800), (38, 37, 35, 33))
        columns = (1210, 1250, 1300, 1350, 1396)
        face = numpy.interp(at, columns, (16.5, 15.5, 12.5, 9.5, 6))
        edge = numpy.interp(at, columns, (25, 24.5, 22, 18.5, 15))
        offset = (rows + 0.5) / scale - numpy.interp(at, (start, end), (midline + 0.5, midline + 1))
        away = abs(offset)
        # Ridge, face, the line round it and the white edge, each to where the drawn blade has them.
        ridge = numpy.interp(at, (start, end), (2, 1))
        back = numpy.where(away <= edge, numpy.interp(away, (0, ridge, face, face + 3, edge), (0, 2, drawn_face, drawn_face + 4, drawn_edge)),
                           drawn_edge + (away - edge) / barb_reach)
        row = ((midline + numpy.sign(offset) * back) * scale).astype(int)
        out[:, i] = source[row, round(column * scale)]
    patch = Image.fromarray(out).resize((end - start, len(rows) // scale), Image.LANCZOS)
    fade = numpy.minimum(1, numpy.arange(patch.width, 0, -1) / 16)  # Eases into the drawn point.
    mask = Image.fromarray((numpy.tile(fade, (patch.height, 1)) * 255).astype(numpy.uint8))
    picture = picture.copy()
    picture.paste(patch, (start, midline - 110), mask)
    return picture


def sword(clear):
    """The hilt and the blade apart, with where each begins, measured from the middle of the title."""
    picture = spiked(art("logo-sword"))
    a = numpy.asarray(picture).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    grey = (abs(r - g) < 25) & (abs(g - b) < 25) & (r > 80) & (r < 205)
    red = (r > 100) & (g < 70) & (b < 70)
    columns = numpy.indices(r.shape)[1]
    # The soft edges of the white barbs are grey too, but thin: only grey with some body to it is the crossguard.
    solid = Image.fromarray((grey * 255).astype(numpy.uint8)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
    of_hilt = opaque(((numpy.asarray(solid) > 0) | red) & (columns < guard_column))
    of_blade = opaque(((b > 100) & (r < 90)) | ((r > 205) & (g > 200) & (b > 190)))
    left, top, right, bottom = inked(picture).getbbox()
    middle = int(numpy.argwhere(numpy.asarray(of_hilt) > 0)[:, 0].mean())
    half = max(middle - top, bottom - middle) + 4

    picture = painted(picture, metal(picture) & (columns < 560), silver)  # The pommel and the crossguard.
    picture = refaced(picture)
    box = (left, middle - half, guard_column, middle + half)
    size = (round((guard_column - left) * hilt_scale), round(2 * half * hilt_scale * hilt_height))
    hilt = lined(picture.crop(box).resize(size, Image.LANCZOS), of_hilt.crop(box).resize(size, Image.LANCZOS), 7)

    barbs_end = -clear + 90  # Behind the first letter.
    covered = round((guard_column - blade_column) * hilt_scale)  # As long as the hilt there, so that the two meet.
    blade_left = barbs_end - barbs_length - covered
    hilt_left = blade_left - round((blade_column - left) * hilt_scale)
    spans = [((blade_column, middle - half, guard_column, middle + half), covered),
             ((guard_column, middle - half, barbs_column, middle + half), barbs_length),
             ((barbs_column, middle - half, right, middle + half), -hilt_left - barbs_end)]
    height = round(2 * half * hilt_scale * blade_height)
    blade = lined(joined(picture, spans, height), joined(of_blade, spans, height), 7)
    return hilt, hilt_left, blade, blade_left


def shortened(picture, height):
    """A picture brought down to a height by taking out, one pixel per column at a time, the path across it with the
    least in it: the calm of the sky goes, and the moon and the land keep their shapes."""
    a = numpy.asarray(picture).astype(float).swapaxes(0, 1)  # A row here is a column of the picture.
    while a.shape[1] > height:
        light = a.mean(2)
        cost = abs(numpy.gradient(light, axis=0)) + abs(numpy.gradient(light, axis=1))
        rows, across = cost.shape
        steps = numpy.zeros((rows, across), int)
        for i in range(1, rows):
            before = numpy.pad(cost[i - 1], 1, constant_values=numpy.inf)
            choices = numpy.stack((before[:-2], before[1:-1], before[2:]))
            steps[i] = choices.argmin(0) - 1
            cost[i] += choices.min(0)
        keep = numpy.ones((rows, across), bool)
        at = cost[-1].argmin()
        for i in range(rows - 1, -1, -1):
            keep[i, at] = False
            at += steps[i, at]
        a = a[keep].reshape(rows, across - 1, 3)
    return Image.fromarray(a.swapaxes(0, 1).astype(numpy.uint8))


def backed(logo):
    """The logo on its painted background, at the same size and place, with a soft shadow lifting it off."""
    painting = art("logo-background")
    painting = shortened(painting, round(painting.width * logo.height / logo.width))
    scene = painting.resize(logo.size, Image.LANCZOS).convert("RGBA")
    shadow = Image.new("RGBA", scene.size, (*black, 0))
    shadow.paste((*black, 185), (0, 0), logo.getchannel("A"))
    scene.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(32)))
    scene.alpha_composite(logo)
    return scene.convert("RGB")


def build():
    """The logo and its versions, by name."""
    words, head = title(), crest()
    head = head.resize((round(head.width * crest_scale), round(head.height * crest_scale)), Image.LANCZOS)
    hilt, hilt_left, blade, blade_left = sword(words.width // 2)

    # Across, everything is measured from the middle of the title.
    middle_x = max(-hilt_left, head.width // 2) + 100
    middle_y = 100 + head.height + words.height // 2 - crest_overlap
    size = (middle_x * 2, middle_y + max(words.height, hilt.height))
    sword_y = middle_y - between_lines
    weapon = [(blade, (middle_x + blade_left - 14, sword_y - blade.height // 2)),
              (hilt, (middle_x + hilt_left - 14, sword_y - hilt.height // 2))]
    skull = [(head, (middle_x - head.width // 2, 100))]
    lettering = [(words, (middle_x - words.width // 2, middle_y - words.height // 2))]

    def drawn(layers):
        canvas = Image.new("RGBA", size, (*black, 0))
        for layer, at in layers:
            canvas.alpha_composite(layer, at)
        left, top, right, bottom = canvas.getchannel("A").getbbox()
        return canvas.crop((left - 60, top - 60, right + 60, bottom + 60))

    full = drawn(weapon + skull + lettering)
    return {"full": full, "full-background": backed(full), "title": drawn(lettering), "crest": drawn(skull),
            "title-sword": drawn(weapon + lettering)}


def fitted(picture, width):
    return picture.resize((width, round(picture.height * width / picture.width)), Image.LANCZOS)


def shipped(logos, crest, head):
    """What the game itself shows, by name, no larger than a screen has use for. The icon is the chibi crest, and the
    head is the chibi without its wings, for where it is shown small."""
    splash = Image.new("RGBA", (1600, 900), (*black, 0))  # The window as it is designed.
    banner = fitted(logos["title-sword"], 900)
    splash.alpha_composite(banner, ((splash.width - banner.width) // 2, (splash.height - banner.height) // 2 - 20))
    return {"Full": fitted(logos["full"], 1600), "Title": fitted(logos["title"], 900),
            "TitleSword": fitted(logos["title-sword"], 1600), "Splash": splash, "Icon": fitted(crest, 256),
            "Head": fitted(head, 256)}


def grown(mask, reach):
    """A mask spread by about a distance, or drawn in by it where the distance is less than none."""
    least = 6 if reach > 0 else 249
    return Image.fromarray((mask * 255).astype(numpy.uint8)).filter(ImageFilter.GaussianBlur(abs(reach) / 2)).point(lambda v: 255 if v > least else 0)


def glaring(picture):
    """The chibi with its slit pupils widened inside their sockets, so that they still show red when very small."""
    a = numpy.asarray(picture).astype(int)
    red = (a[..., 0] > 200) & (a[..., 1] < 60) & (a[..., 2] < 60)
    pupils = numpy.zeros(red.shape, bool)
    for _, top, _, bottom, shape in shapes(red):
        if top > picture.height * 0.4 and bottom < picture.height * 0.55:  # Between the crown's gems and the mouth.
            pupils |= shape
    socket = a[..., :3].max(2) < 60
    widened = (numpy.asarray(grown(pupils, 24)) > 0) & (socket | red)
    glare = picture.copy()
    color = tuple(int(v) for v in numpy.median(a[pupils], axis=0))
    glare.paste(color, (0, 0), Image.fromarray((widened * 255).astype(numpy.uint8)).filter(ImageFilter.GaussianBlur(1)))
    return glare

def head_only(picture):
    """The chibi without its wings and gem, which only muddy the smallest sizes: what is bone or gold, with all that
    it encloses, inside a new black line."""
    a = numpy.asarray(picture).astype(int)
    r, g, b, alpha = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    bone_or_gold = (alpha > 200) & ((a[..., :3].min(2) > 225) | ((r > 200) & (g > 150) & (b < 90)))
    large = numpy.zeros(alpha.shape, bool)
    for _, _, _, _, shape in shapes(bone_or_gold):
        if shape.sum() > 1500:
            large |= shape
    joined_up = numpy.asarray(grown(numpy.asarray(grown(large, 24)) > 0, -24)) > 0  # Across the black lines.
    solid = joined_up | large
    for left, top, right, bottom, shape in shapes(~solid):
        if left > 0 and top > 0 and right < picture.width and bottom < picture.height:
            solid |= shape
    head = Image.new("RGBA", picture.size, (*black, 0))
    head.putalpha(grown(solid, 20).filter(ImageFilter.GaussianBlur(1)))
    head.paste(picture, (0, 0), Image.fromarray((solid * 255).astype(numpy.uint8)).filter(ImageFilter.GaussianBlur(1)))
    return head


def squared(picture):
    """A picture cut to what shows and set in the middle of a square with a little room round it."""
    picture = picture.crop(picture.getchannel("A").getbbox())
    side = round(max(picture.size) * 1.04)
    square = Image.new("RGBA", (side, side), (*black, 0))
    square.alpha_composite(picture, ((side - picture.width) // 2, (side - picture.height) // 2))
    return square


def chibi():
    """The chibi crest and its head alone, with wider eyes, each as a square picture."""
    picture = Image.open(f"{here}/Art/logo-icon.png").convert("RGBA")
    picture.putalpha(picture.getchannel("A").point(lambda v: 0 if v < 16 else 255 if v > 240 else v))  # Clear or solid again.
    return squared(picture), squared(head_only(glaring(picture)))


def chibi_icons(crest, head):
    """A square picture of each size an icon is asked for in, by size. The smallest have the head alone."""
    sized = {size: (head if size <= 32 else crest).resize((size, size), Image.LANCZOS) for size in icon_sizes}
    return {size: each.filter(ImageFilter.UnsharpMask(0.6, 80, 0)) if size <= 48 else each for size, each in sized.items()}


if __name__ == "__main__":
    logos = build()
    crest, head = chibi()
    icons = chibi_icons(crest, head)
    assets = f"{repository}/Assets/Interface/Logo"
    os.makedirs(assets, exist_ok=True)

    for folder, pictures in ((f"{repository}/Docs/Game/Art/logo", logos), (assets, shipped(logos, crest, head))):
        for name, picture in pictures.items():
            picture.save(f"{folder}/{name}.png", optimize=True)
            print(name, picture.size)

    os.makedirs(f"{repository}/Docs/Game/Art/logo/icon", exist_ok=True)

    for size, picture in icons.items():
        picture.save(f"{repository}/Docs/Game/Art/logo/icon/icon-{size}.png", optimize=True)
        print("icon", picture.size)

    # The icon of the Windows program. No entry of one can be larger than 256.
    held = [picture for size, picture in icons.items() if size <= 256]
    held[-1].save(f"{assets}/Icon.ico", sizes=[picture.size for picture in held], append_images=held)
    print("Icon.ico", [picture.width for picture in held])
