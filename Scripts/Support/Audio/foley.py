"""The workbench of the sound designer: takes recordings from the fetched packs, bends, layers and scatters them, and levels the result.

Everything here is mono float32 at 44.1 kHz. What was taken is remembered per sound, so that SOURCES.md can be written from it.
"""
import re
import zlib
from functools import lru_cache

import numpy as np
import scipy.ndimage
import scipy.signal as sig

from dsp import SOURCE, SR, add, convolve, db, eq, fade, limit, load, minimum_phase, room, saturate, seconds, to_db

PACKS = SOURCE / "packs"
_TYPES = (".wav", ".ogg", ".flac")
used = set()  # folders of the recordings taken since it was last cleared


def seed_of(name):
    return zlib.crc32(name.encode())


# Taking recordings ----------------------------------------------------------------------------------------------------------------

@lru_cache(maxsize=None)
def _files(folder):
    paths = sorted(p for p in folder.rglob("*") if p.suffix.lower() in _TYPES and "__MACOSX" not in str(p))
    return [(p.relative_to(folder).as_posix(), p) for p in paths]


@lru_cache(maxsize=600)
def _recording(name):
    folder, _, rest = name.partition("/")
    base = PACKS / folder if (PACKS / folder).is_dir() else SOURCE / folder
    found = [p for relative, p in _files(base) if re.search(rf"(^|/){re.escape(rest)}\.[a-z]+$", relative)]
    if not found:
        raise FileNotFoundError(name)
    x = load(found[0])
    x = x if x.ndim == 1 else x.mean(1)
    return (x - x.mean()).astype(np.float32)


def take(name, start=None, end=None, pitch=0.0, loud=0.02):
    """A recording as "pack/file", or a part of it in seconds, without the silence around it, at peak 1. pitch is in semitones."""
    used.add(name.partition("/")[0])
    x = _recording(name)
    x = x[seconds(start or 0):seconds(end) if end else None]
    x = trim(x, loud)
    x = fade(x, 0.001 if start is None else 0.006, 0.006 if end is None else 0.03)
    x = speed(x, pitch)
    return x / (np.abs(x).max() + 1e-9)


def strike(name, pitch=0.0, before=0.006, start=None, end=None):
    """Like take, but begins right at the blow, without the approach before it."""
    x = take(name, start, end)
    envelope = scipy.ndimage.uniform_filter1d(np.abs(x), 132)
    hit = int(np.argmax(envelope > envelope.max() * 0.55))
    return unit(speed(fade(x[max(0, hit - seconds(before)):], 0.0015, 0.006), pitch))


def trim(x, loud=0.02, before=0.002):
    envelope = scipy.ndimage.maximum_filter1d(np.abs(x), 221)
    on = np.flatnonzero(envelope > envelope.max() * loud)
    return x[max(0, on[0] + 110 - seconds(before)):on[-1] + 1] if len(on) else x


# Bending --------------------------------------------------------------------------------------------------------------------------

def speed(x, semitones):
    """Plays faster or slower, so the pitch, the size and the length change together."""
    if not semitones:
        return x
    pad = 512
    y = np.pad(x, pad)
    count = int(round(len(y) / 2 ** (semitones / 12)))
    y = sig.resample(y, count).astype(np.float32)
    edge = int(pad / 2 ** (semitones / 12))
    return y[edge:len(y) - edge]


def bend(x, start, end, power=1.0):
    """Like speed, but the pitch moves from one value to the other over the length."""
    curve = start + (end - start) * np.linspace(0, 1, len(x) * 3) ** power
    place = np.cumsum(2 ** (curve / 12))
    place = place[place < len(x) - 1]
    return scipy.ndimage.map_coordinates(x, [place], order=3, mode="nearest").astype(np.float32)


def stretch(x, factor, window=0.05):
    """Longer or shorter at the same pitch: overlapping pieces, each laid where it fits the wave before it best."""
    size = seconds(window) // 2 * 2
    hop = size // 2
    search = size // 3
    x = np.pad(x, (0, size + search))
    count = int((len(x) - size - search) * factor / hop)
    out = np.zeros(count * hop + size, np.float32)
    shape = np.hanning(size + 1)[:size].astype(np.float32)
    at = 0
    for i in range(count):
        wanted = int(i * hop / factor)
        if i:
            low = max(0, wanted - search)
            follow = x[at + hop:at + hop + hop]
            area = x[low:wanted + search + hop]
            if len(follow) == hop and len(area) > hop:
                match = sig.correlate(area, follow, "valid")
                energy = np.sqrt(np.convolve(area ** 2, np.ones(hop), "valid")[:len(match)] + 1e-6)
                wanted = low + int(np.argmax(match / energy))
        at = min(wanted, len(x) - size)
        out[i * hop:i * hop + size] += x[at:at + size] * shape
    return out[:int((len(x) - size - search) * factor)]


def decay(n, time, attack=0.0, hold=0.0):
    """An envelope that rises, stays and then falls to a third every so many seconds."""
    t = np.arange(n) / SR
    rise = np.clip(t / attack, 0, 1) if attack else 1.0
    return (rise * np.exp(-np.maximum(t - attack - hold, 0) / time)).astype(np.float32)


def fall(x, time, hold=0.0):
    return x * decay(len(x), time, hold=hold)


def envelope(x, window=0.03):
    """How the level moves, with its highest value at 1."""
    y = np.sqrt(np.maximum(scipy.ndimage.uniform_filter1d(x ** 2, seconds(window)), 0))
    return y / (y.max() + 1e-9)


def swell(n, *points):
    """A smooth curve through (time from 0 to 1, value)."""
    t, v = zip(*points)
    line = np.interp(np.linspace(0, 1, n), t, v)
    return scipy.ndimage.uniform_filter1d(line, max(3, n // 40)).astype(np.float32)


# Layering -------------------------------------------------------------------------------------------------------------------------

def layers(duration, *items):
    """Mixes (sound, start in seconds, gain in dB) into one of the given length."""
    out = np.zeros(seconds(duration), np.float32)
    for x, at, gain in items:
        add(out, x, seconds(at), db(gain))
    return out


def scatter(duration, sounds, count, seed, pitch=(-3, 3), spread="fall", loop=False, power=1.6, top=1.0):
    """Many small sounds thrown over a time: more and louder at the start ("fall"), at the end ("rise") or evenly ("even")."""
    random = np.random.default_rng(seed)
    n = seconds(duration)
    out = np.zeros(n, np.float32)
    bent = {}
    for _ in range(count):
        which, step = int(random.integers(len(sounds))), round(float(random.uniform(*pitch)) * 2) / 2
        if (which, step) not in bent:
            bent[which, step] = speed(sounds[which], step)
        x = bent[which, step]
        where = {"fall": random.uniform() ** 1.9, "rise": 1 - random.uniform() ** 1.9, "even": random.uniform()}[spread]
        level = random.uniform(0.08, 1) ** power * top * {"fall": 1 - 0.75 * where, "rise": 0.25 + 0.75 * where, "even": 1.0}[spread]
        at = int(where * n * (1.0 if loop else 0.92))
        if loop:
            place = (at + np.arange(min(len(x), n))) % n
            out[place] += x[:len(place)] * np.float32(level)
        else:
            add(out, x, at, level)
    return out


def looped(x, function, before=1.5):
    """Runs a filter over a loop as if it had always been playing, so the seam stays clean."""
    pre = seconds(before)
    tail = np.tile(x, pre // len(x) + 1)[-pre:]
    return function(np.concatenate([tail, x]))[pre:pre + len(x)]


def loop_of(x, duration, cross=0.6):
    """Makes a loop out of a steady recording: its end melts into its beginning."""
    n, c = seconds(duration), seconds(cross)
    if len(x) < n + c:
        x = _longer(x, n + c, c)
    t = np.linspace(0, np.pi / 2, c, dtype=np.float32)
    out = x[c:n + c].copy()
    out[-c:] = out[-c:] * np.cos(t) + x[:c] * np.sin(t)
    return out


def _longer(x, n, c):
    t = np.linspace(0, np.pi / 2, c, dtype=np.float32)
    piece, out = x, x
    while len(out) < n:
        out = np.concatenate([out[:-c], out[-c:] * np.cos(t) + piece[:c] * np.sin(t), piece[c:]])
    return out[:n]


def space(x, name, amount, tail=None, loop=False):
    """Adds the sound of a room at a level in dB. tail is how many seconds of it are kept after the sound."""
    response = room(name)[:, 0]
    if loop:
        n = len(x)
        folded = np.zeros(n, np.float32)
        for i in range(0, len(response), n):
            piece = response[i:i + n]
            folded[:len(piece)] += piece
        wet = np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(folded), n).astype(np.float32)
        return x + wet * np.float32(db(amount))
    extra = seconds(tail if tail is not None else len(response) / SR * 0.7)
    dry = np.pad(x, (0, extra))
    wet = sig.oaconvolve(x, response)[:len(dry)].astype(np.float32)
    wet = np.pad(wet, (0, len(dry) - len(wet)))
    return dry + wet * np.float32(db(amount))


def dirt(x, drive=2.0, low=None, high=None, bias=0.12):
    """Saturation that works on the whole sound at an even level, with optional band limits before it."""
    x = x / (np.abs(x).max() + 1e-9)
    if low:
        x = eq(x, ("hp", low))
    y = saturate(x, drive, bias)
    y = eq(y, ("hp", 25))
    if high:
        y = eq(y, ("lp", high))
    return y / (np.abs(y).max() + 1e-9)


def unit(x):
    return x / (np.abs(x).max() + 1e-9)


# Levels ---------------------------------------------------------------------------------------------------------------------------

def punch(x, window=0.05):
    """How loud the loudest moment feels: the highest level over 50 ms, weighted like the ear, in dB."""
    y = eq(np.pad(x, seconds(window)), ("hp", 38, 0.5), ("hs", 1700, 4.0))
    mean = scipy.ndimage.uniform_filter1d(y.astype(np.float64) ** 2, seconds(window))
    return float(to_db(np.sqrt(np.maximum(mean.max(), 1e-14))))


def steady(x):
    """The even level of a loop, weighted like the ear, in dB."""
    y = eq(x, ("hp", 38, 0.5), ("hs", 1700, 4.0))
    return float(to_db(np.sqrt(np.mean(y.astype(np.float64) ** 2))))


_OCTAVES = np.array([45, 90, 180, 360, 720, 1440, 2900, 5800, 11600])
TONES = {  # wanted level of each octave in dB
    "impact": (-8, -4, -6, -8, -9, -9, -10, -14, -21),
    "steel": (-15, -9, -7, -9, -8, -8, -7, -9, -14),
    "stone": (-7, -4, -6, -8, -10, -12, -14, -19, -28),
    "beast": (-16, -6, -4, -6, -8, -10, -11, -17, -26),
    "magic": (-8, -5, -6, -7, -8, -9, -10, -13, -19),
}


def tone(x, name, strength=0.75, most=9.0):
    """Moves the balance of low and high toward a wanted one, so that big sounds also work on small speakers."""
    spectrum = np.abs(np.fft.rfft(x, max(len(x), 8192))) ** 2
    f = np.fft.rfftfreq(max(len(x), 8192), 1 / SR)
    level = np.array([10 * np.log10(spectrum[(f >= c / 1.414) & (f < c * 1.414)].sum() + 1e-9) for c in _OCTAVES])
    wanted = np.array(TONES[name], float)
    off = wanted - (level - 10 * np.log10(np.sum(10 ** (level / 10))))
    off = np.clip((off - np.median(off)) * strength, -most, most)
    points = {float(c): float(g) for c, g in zip(_OCTAVES, off)}
    return convolve(x, minimum_phase({20.0: points[45.0], **points, 20000.0: points[11600.0]}))


def snap(x, amount=5.0, time=0.018):
    """Makes the first moment of a blow stand out."""
    envelope = scipy.ndimage.uniform_filter1d(np.abs(x), 220)
    begin = int(np.argmax(envelope > envelope.max() * 0.25))
    t = np.maximum(np.arange(len(x)) - begin, 0) / SR
    return x * db(amount * np.exp(-t / time)).astype(np.float32)


def clip(x, ceiling=-3.0, knee=0.6):
    """Rounds off peaks above the ceiling; short blows get louder and crunchier by it instead of being turned down."""
    up = sig.resample_poly(x / db(ceiling), 4, 1)
    size = np.abs(up)
    up = np.where(size > knee, np.sign(up) * (knee + (1 - knee) * np.tanh((size - knee) / (1 - knee))), up)
    return (sig.resample_poly(up, 1, 4)[:len(x)] * db(ceiling)).astype(np.float32)


def finish(x, level, end=0.02, ceiling=-3.0, start=0.002, color=None, edge=None):
    """Cleans, trims, levels and limits a finished sound. level is its punch in dB, color one of TONES, edge the extra dB of its first moment."""
    x = eq(x.astype(np.float32), ("hp", 28))
    if color:
        x = tone(x, color)
    x = trim(x, 0.0025, 0.003)
    if edge:
        x = snap(unit(x), edge)
    x = fade(x, start, min(end, len(x) / SR * 0.5))
    x = x * db(level - punch(x))
    if np.abs(x).max() > db(ceiling) * 0.6:
        if edge or color:
            x = clip(x, ceiling)
        x = limit(x, ceiling, 0.0015, 0.05)
    return fade(x, start, 0.004)


def finish_loop(x, level, ceiling=-3.0):
    x = x - x.mean()
    x = x * db(level - steady(x))
    if np.abs(x).max() > db(ceiling) * 0.9:
        x = looped(x, lambda y: limit(y, ceiling, 0.002, 0.08))
    return x.astype(np.float32)
