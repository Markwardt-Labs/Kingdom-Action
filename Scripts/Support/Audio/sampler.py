"""Plays recorded instruments: finds the samples of an instrument, measures their real pitch and level once, and renders notes
with any pitch curve (vibrato, bends, slides) through a windowed sinc interpolator."""
import json
import re
from functools import lru_cache

import numpy as np
import scipy.signal as sig

from dsp import SCRATCH, SOURCE, SR, eq, load, seconds  # before numba, because it tells numba where to keep its files

from numba import njit

NAMES = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
NOTE = r"(?P<note>[A-Ga-g][#b]?)(?P<octave>-?\d)"
_STRINGS = "vsco/Strings/"

# name: (glob, regular expression with note, octave and optionally layer and take)
SETS = {
    "guitar_green": ("guitars/Samples/green/ord/*.wav", rf"twang_{NOTE}_f_rr(?P<take>\d)"),
    "guitar_black": ("guitars/Samples/black/ord/*.wav", rf"twang_{NOTE}_f_rr(?P<take>\d)"),
    "guitar_hammer": ("guitars/Samples/green/hammer/*.wav", rf"hammer_{NOTE}_rr(?P<take>\d)"),
    "archtop": ("archtop/Samples/acoustic/*.wav", rf"^{NOTE}_vl(?P<layer>\d)_rr(?P<take>\d)"),
    "classical": ("classical/samples/*.flac", rf"^{NOTE}"),
    "bass": ("bass/sustain/*.wav", rf"^{NOTE}_(?P<layer>ff?)_rr(?P<take>\d)"),
    "cello": (_STRINGS + "Cello Section/susvib/*.wav", rf"susvib_{NOTE}_v(?P<layer>\d)"),
    "cello_short": (_STRINGS + "Cello Section/spic/*.wav", rf"spic_{NOTE}_v(?P<layer>\d)_RR(?P<take>\d)"),
    "viola": (_STRINGS + "Viola Section/susvib/*.wav", rf"susvib_{NOTE}_v(?P<layer>\d)"),
    "viola_short": (_STRINGS + "Viola Section/spic/*.wav", rf"spic_{NOTE}_v(?P<layer>\d)_rr(?P<take>\d)"),
    "violins": (_STRINGS + "Violin Section/susVib/*.wav", rf"susVib_{NOTE}_v(?P<layer>\d)"),
    "violins_trem": (_STRINGS + "Violin Section/Trem/*.wav", rf"Trem_{NOTE}_v(?P<layer>\d)"),
    "contrabass": (_STRINGS + "Solo Contrabass/SusVib/*.wav", rf"SusVib_{NOTE}_v(?P<layer>\d)"),
    "contrabass_short": (_STRINGS + "Solo Contrabass/Spic/*.wav", rf"Spic_{NOTE}_v(?P<layer>\d)_rr(?P<take>\d)"),
    "violin_solo": (_STRINGS + "Solo Violin/Arco Vib/*.wav", rf"ArcoVib_{NOTE}_(?P<layer>[pf])"),
    "horn": ("vsco/Brass/F Horn/sus/*.wav", rf"sus_{NOTE}_v(?P<layer>\d)"),
    "trombone": ("vsco/Brass/Tenor Trombone/sus/*.wav", rf"sus_{NOTE}_v(?P<layer>\d)"),
    "trombone_short": ("vsco/Brass/Tenor Trombone/stac/*.wav", rf"stac_{NOTE}_v(?P<layer>\d)_rr(?P<take>\d)"),
    "tuba": ("vsco/Brass/Tuba/sus/*.wav", rf"sus_{NOTE}_v(?P<layer>\d)"),
    "flute": ("vsco/Woodwinds/Flute/susvib/*.wav", rf"susvib_{NOTE}_v(?P<layer>\d)_(?P<take>\d)"),
    "recorder": ("vcsl/Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder/SusVib/*.wav", rf"SusVib_{NOTE}_"),
    "bell": ("vcsl/Idiophones/Struck Idiophones/Tubular Bells 1/*.wav", rf"chimes_{NOTE}_(?P<layer>p|pp|f|ff|fff)_"),
    "chime": ("vcsl/Idiophones/Struck Idiophones/Hand Chimes/*.wav", rf"sus_{NOTE}_"),
    "glass": ("vcsl/Idiophones/Friction Idiophones/Wine Glasses/Sustains/*/*.wav", rf"glass\d_{NOTE}_"),
    "vibes_bowed": ("vcsl/Idiophones/Struck Idiophones/Vibraphone/Bowed/*.wav", rf"bowed_{NOTE}_"),
    "voice": ("voice/Samples/vowel_sustain/a/*.wav", rf"vowel_a_{NOTE}"),
    "choir_men": ("gm/choir/*.wav", rf"choir_{NOTE}"),
    "choir_ooh": ("gm/ooh/*.wav", rf"ooh_{NOTE}"),
}
_LAYERS = {"pp": 1, "p": 2, "f": 5, "ff": 6, "fff": 7}


def note_number(text):
    match = re.fullmatch(r"([A-Ga-g])([#b]?)(-?\d)", text)
    return 12 * (int(match[3]) + 1) + NAMES[match[1].lower()] + {"#": 1, "b": -1, "": 0}[match[2]]


def measure_pitch(x, low=28.0, high=1700.0):
    """Fundamental as a MIDI number from the normalized autocorrelation, and how sure it is (0 to 1)."""
    x = x if x.ndim == 1 else x.mean(1)
    start = int(np.argmax(np.abs(x) > np.abs(x).max() * 0.3)) + seconds(0.12)
    piece = x[start:start + 16384].astype(np.float64)
    if len(piece) < 4096:
        piece = x[-4096:].astype(np.float64)
    piece = sig.sosfiltfilt(sig.butter(2, (25, 4000), "bandpass", fs=SR, output="sos"), piece)
    n = len(piece)
    r = np.fft.irfft(np.abs(np.fft.rfft(piece, 2 * n)) ** 2)[:n // 2]
    square = np.concatenate([[0], np.cumsum(piece ** 2)])
    lag = np.arange(n // 2)
    norm = 2 * r / (square[n - lag] + square[n] - square[lag] + 1e-12)
    first, last = int(SR / high), min(int(SR / low), n // 2 - 2)
    begin = first + int(np.argmax(norm[first:last] < 0.3)) if (norm[first:last] < 0.3).any() else first
    peaks = [i for i in range(max(begin, 1), last) if norm[i] >= norm[i - 1] and norm[i] > norm[i + 1]]
    if not peaks:
        return 0.0, 0.0
    best = max(norm[i] for i in peaks)
    i = next(i for i in peaks if norm[i] > best * 0.93)
    a, b, c = norm[i - 1], norm[i], norm[i + 1]
    exact = i + 0.5 * (a - c) / (a - 2 * b + c + 1e-15)
    return 69 + 12 * np.log2(SR / exact / 440), float(norm[i])


def measure_harmonics(x, expected):
    """Pitch from the first harmonics near an expected note, for low strings whose fundamental is weak. None when unclear."""
    x = x if x.ndim == 1 else x.mean(1)
    piece = x[seconds(0.15):seconds(1.6)]
    if len(piece) < SR // 4:
        return None
    size = 1 << 19
    spectrum = np.abs(np.fft.rfft(piece * np.hanning(len(piece)), size))
    base = 440 * 2 ** ((expected - 69) / 12)
    found = []
    for harmonic in range(1, 6):
        low, high = (int(base * harmonic * 2 ** (cents / 1200) * size / SR) for cents in (-70, 70))
        if high >= len(spectrum):
            break
        peak = low + int(np.argmax(spectrum[low:high]))
        if low + 2 < peak < high - 2:
            found.append((12 * np.log2(peak * SR / size / harmonic / base), spectrum[peak]))
    if not found:
        return None
    offsets, weights = np.array(found).T
    order = np.argsort(offsets)
    middle = np.searchsorted(np.cumsum(weights[order]), weights.sum() / 2)
    return expected + float(offsets[order][middle])


@lru_cache(maxsize=400)
def sample(path):
    return load(SOURCE / path)


def _index():
    file = SCRATCH / "samples.json"
    return json.loads(file.read_text()) if file.exists() else {}


@lru_cache(maxsize=None)
def zones(name):
    """All samples of a set: path, pitch (measured), layer (0 to 1), take, first sample, level."""
    cache = _index()
    if name in cache:
        return cache[name]
    pattern, expression = SETS[name]
    found = []
    for path in sorted(SOURCE.glob(pattern)):
        match = re.search(expression, path.stem)
        if not match:
            continue
        parts = match.groupdict()
        x = load(path)
        mono = x if x.ndim == 1 else x.mean(1)
        envelope = np.abs(sig.oaconvolve(np.abs(mono), np.ones(441) / 441, "same"))
        start = max(0, int(np.argmax(envelope > envelope.max() * 0.06)) - seconds(0.004))
        body = mono[start:start + seconds(1.2)]
        level = float(np.sqrt(np.mean(np.sort(body ** 2)[len(body) // 4:])))
        written = note_number(parts["note"] + parts["octave"])
        pitch, sure = measure_pitch(mono[start:])
        layer = parts.get("layer") or "1"
        found.append(dict(path=str(path.relative_to(SOURCE)), written=written, pitch=pitch, sure=sure, start=start, level=level,
                          layer=_LAYERS.get(layer) or int(layer), take=int(parts.get("take") or 1), length=len(x) - start))
    if not found:
        raise RuntimeError(f"no samples for {name}, run fetch.py")
    # Libraries count octaves differently: the usual difference to the measured pitch decides.
    offsets = [round((z["pitch"] - z["written"]) / 12) * 12 for z in found if z["sure"] > 0.8]
    offset = max(set(offsets), key=offsets.count) if offsets else 0
    for z in found:
        z["written"] += offset
        off = z["pitch"] - z["written"]
        if name == "bell":  # the ear hears a bell at its strike note, which is in no partial
            z["pitch"] = float(z["written"])
        elif z["written"] < 45 or abs(off) >= 0.6 or z["sure"] <= 0.6:
            sound = load(SOURCE / z["path"])[z["start"]:]
            z["pitch"] = measure_harmonics(sound, z["written"]) or float(z["written"])
    layers = sorted({z["layer"] for z in found})
    for z in found:
        z["layer"] = (layers.index(z["layer"]) + 1) / len(layers)
    cache = _index()
    cache[name] = found
    part = SCRATCH / f"samples.{name}.json"
    part.write_text(json.dumps(cache))
    part.rename(SCRATCH / "samples.json")
    return found


# Reading with any speed ---------------------------------------------------------------------------------------------------------

_TAPS, _PHASES = 16, 1024
_grid = np.arange(_TAPS) - _TAPS / 2 + 1
_TABLE = np.array([np.sinc((_grid - p / _PHASES) * 0.96) * 0.96 * np.kaiser(_TAPS + 2, 6.5)[1:-1] for p in range(_PHASES + 1)], np.float32)
_TABLE /= _TABLE.sum(1, keepdims=True)


@njit(cache=True, fastmath=True)
def _read(source, position, table):
    taps = table.shape[1]
    phases = table.shape[0] - 1
    out = np.zeros((position.shape[0], source.shape[1]), np.float32)
    n = source.shape[0]
    for i in range(position.shape[0]):
        whole = int(np.floor(position[i]))
        if whole >= n:
            break
        row = table[int((position[i] - whole) * phases + 0.5)]
        for k in range(taps):
            j = whole + k - taps // 2 + 1
            if 0 <= j < n:
                for c in range(source.shape[1]):
                    out[i, c] += source[j, c] * row[k]
    return out


def read(x, position):
    """x at fractional sample positions."""
    out = _read(x.reshape(len(x), -1).astype(np.float32), np.asarray(position, np.float64), _TABLE)
    return out[:, 0] if x.ndim == 1 else out


def shift(x, semitones):
    """Changes pitch and speed together. semitones may be a curve with one value per output sample."""
    if np.ndim(semitones) == 0:
        ratio = 2 ** (semitones / 12)
        if ratio > 1.1:
            x = eq(x, ("lp", 0.45 * SR / ratio), ("lp", 0.45 * SR / ratio))
        return read(x, np.arange(int(len(x) / ratio)) * ratio)
    return read(x, np.cumsum(2 ** (np.asarray(semitones) / 12)) - 1)


def lengthen(x, n, begin=0.45, end=0.88, cross=0.18):
    """Repeats the steady middle of a sustained sample with crossfades until it has at least n samples."""
    if len(x) >= n:
        return x
    a, b, c = int(len(x) * begin), int(len(x) * end), int(len(x) * cross)
    c = min(c, (b - a) // 2)
    if c < 64:
        return x
    ramp = np.sqrt(np.linspace(0, 1, c, dtype=np.float32))
    ramp = ramp if x.ndim == 1 else ramp[:, None]
    loop = x[a:b]
    out = [x[:b - c]]
    total = b - c
    before = x[b - c:b]
    while total < n + c:
        joined = loop.copy()
        joined[:c] = loop[:c] * ramp + before * ramp[::-1]
        before = joined[-c:].copy()
        out.append(joined[:-c])
        total += len(joined) - c
    return np.concatenate(out)


def choose(name, pitch, velocity, random, recent):
    """The best sample for a note: nearest pitch, fitting layer, another take than last time."""
    all_zones = zones(name)
    layers = sorted({z["layer"] for z in all_zones})
    layer = next((value for value in layers if velocity <= value + 1e-6), layers[-1])
    near = min(abs(z["written"] - pitch) + (1.5 * abs(z["layer"] - layer) * len(layers)) for z in all_zones)
    options = [z for z in all_zones if abs(z["written"] - pitch) + (1.5 * abs(z["layer"] - layer) * len(layers)) <= near + 0.01]
    fresh = [z for z in options if z["path"] not in recent] or options
    pick = fresh[random.integers(len(fresh))]
    recent.append(pick["path"])
    del recent[:-3]
    return pick


def play(name, pitch, duration, velocity, random, recent, *, curve=None, attack=0.0, release=0.12, sustain=True, detune=4.0):
    """One note as an array (mono or stereo) of its duration plus release, at unit level times velocity curve."""
    zone = choose(name, pitch, velocity, random, recent)
    source = sample(zone["path"])[zone["start"]:]
    n = seconds(duration + release)
    base = pitch - zone["pitch"] + random.normal(0, detune) / 100
    speed = 2 ** (base / 12)
    if speed > 1.1:
        source = eq(source, ("lp", 0.45 * SR / speed), ("lp", 0.45 * SR / speed))
    if sustain:
        source = lengthen(source, int(n * speed * 1.03) + 64)
    bend = np.full(n, base) if curve is None else base + curve[:n]
    out = shift(source, bend)
    envelope = np.ones(n, np.float32)
    if attack:
        a = min(n, seconds(attack))
        envelope[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    r = min(n, seconds(release))
    envelope[n - r:] *= (np.cos(np.linspace(0, np.pi / 2, r)) ** 2).astype(np.float32)
    out = out * (envelope if out.ndim == 1 else envelope[:, None])
    return out * np.float32(0.1 / max(zone["level"], 1e-5) * velocity ** 1.5)
