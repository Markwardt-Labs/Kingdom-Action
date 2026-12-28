"""Signal processing shared by music and sounds: filters, reverbs, dynamics, loudness, saving. Audio is float32, time on axis 0."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRATCH = ROOT / ".tools" / "audio"
SOURCE = SCRATCH / "src"
os.environ.setdefault("NUMBA_CACHE_DIR", str(SCRATCH / "numba"))

import numpy as np
import pyloudnorm
import scipy.ndimage
import scipy.signal as sig
import soundfile
from numba import njit

SR = 44100


def db(value):
    return 10 ** (value / 20)


def to_db(value):
    return 20 * np.log10(np.maximum(value, 1e-9))


def seconds(value):
    return int(round(value * SR))


def stereo(x, pan=0.0):
    """Mono to stereo with constant power panning, or stereo balance. pan runs from -1 (left) to 1 (right)."""
    if x.ndim == 1:
        angle = (pan + 1) * np.pi / 4
        return np.stack([x * np.cos(angle), x * np.sin(angle)], 1).astype(np.float32) * 1.4142
    if pan:
        x = x * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32)
    return x


def width(x, amount):
    middle, side = (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2 * amount
    return np.stack([middle + side, middle - side], 1)


# Filters ------------------------------------------------------------------------------------------------------------------------

def _biquad(kind, f, gain=0.0, q=0.7071, rate=SR):
    a = 10 ** (gain / 40)
    w = 2 * np.pi * min(f, rate * 0.49) / rate
    c, al = np.cos(w), np.sin(w) / (2 * q)
    if kind == "lp":
        b0, b1, b2, a0, a1, a2 = (1 - c) / 2, 1 - c, (1 - c) / 2, 1 + al, -2 * c, 1 - al
    elif kind == "hp":
        b0, b1, b2, a0, a1, a2 = (1 + c) / 2, -1 - c, (1 + c) / 2, 1 + al, -2 * c, 1 - al
    elif kind == "bp":
        b0, b1, b2, a0, a1, a2 = al, 0, -al, 1 + al, -2 * c, 1 - al
    elif kind == "pk":
        b0, b1, b2, a0, a1, a2 = 1 + al * a, -2 * c, 1 - al * a, 1 + al / a, -2 * c, 1 - al / a
    elif kind in ("ls", "hs"):
        s = 1 if kind == "ls" else -1
        r = 2 * np.sqrt(a) * al
        b0 = a * ((a + 1) - s * (a - 1) * c + r)
        b1 = s * 2 * a * ((a - 1) - s * (a + 1) * c)
        b2 = a * ((a + 1) - s * (a - 1) * c - r)
        a0 = (a + 1) + s * (a - 1) * c + r
        a1 = -s * 2 * ((a - 1) + s * (a + 1) * c)
        a2 = (a + 1) + s * (a - 1) * c - r
    else:
        raise ValueError(kind)
    return np.array([[b0, b1, b2, a0, a1, a2]]) / a0


def eq(x, *bands, rate=SR):
    """Bands: ("hp", hz[, q]), ("lp", hz[, q]), ("bp", hz, q), ("pk", hz, db, q), ("ls", hz, db), ("hs", hz, db)."""
    if not bands:
        return x
    sections = []
    for kind, f, *rest in bands:
        if kind in ("hp", "lp", "bp"):
            sections.append(_biquad(kind, f, 0, rest[0] if rest else 0.7071, rate))
        else:
            sections.append(_biquad(kind, f, rest[0], rest[1] if len(rest) > 1 else 0.7071, rate))
    return sig.sosfilt(np.concatenate(sections), x, axis=0).astype(np.float32)


@njit(cache=True, fastmath=True)
def _sweep(x, cutoff, q, mode):
    """State variable filter with a cutoff that moves every sample. mode 0 low pass, 1 band pass, 2 high pass."""
    out = np.empty_like(x)
    a = b = 0.0
    k = 1 / q
    for i in range(x.shape[0]):
        g = np.tan(np.pi * min(cutoff[i], 20000.0) / 44100)
        h = 1 / (1 + g * (g + k))
        v3 = x[i] - b
        v1 = h * (a + g * v3)
        v2 = b + g * v1
        a, b = 2 * v1 - a, 2 * v2 - b
        out[i] = v2 if mode == 0 else (v1 * k if mode == 1 else x[i] - k * v1 - v2)
    return out


def sweep(x, cutoff, q=0.7071, mode="lp"):
    curve = np.broadcast_to(np.asarray(cutoff, np.float64), (len(x),)).copy()
    return _sweep(x.astype(np.float32), curve, q, ("lp", "bp", "hp").index(mode))


def minimum_phase(points, taps=2048, ripple=0.0, seed=0):
    """Minimum phase impulse response for a magnitude curve given as {hz: db}, with optional random ripple in dB."""
    n = taps * 4
    f = np.fft.rfftfreq(n, 1 / SR)
    keys = np.array(sorted(points))
    level = np.interp(np.log(np.maximum(f, 1)), np.log(keys), [points[k] for k in keys])
    if ripple:
        random = np.random.default_rng(seed)
        bumps = np.interp(np.log(np.maximum(f, 1)), np.linspace(np.log(60), np.log(16000), 60), random.normal(0, ripple, 60))
        level = level + bumps
    log = np.log(10 ** (level / 20) + 1e-6)
    cepstrum = np.fft.irfft(log, n)
    fold = np.zeros(n)
    fold[0] = cepstrum[0]
    fold[1:n // 2] = 2 * cepstrum[1:n // 2]
    fold[n // 2] = cepstrum[n // 2]
    response = np.fft.irfft(np.exp(np.fft.rfft(fold)), n)[:taps]
    return (response * np.concatenate([np.ones(taps // 2), np.hanning(taps)[taps // 2:]])).astype(np.float32)


def convolve(x, response, keep=True):
    if x.ndim == 2 and response.ndim == 1:
        response = response[:, None]
    if x.ndim == 1 and response.ndim == 2:
        x = x[:, None]
    y = sig.oaconvolve(x, response, axes=0).astype(np.float32)
    return y[:len(x)] if keep else y


# Reverb -------------------------------------------------------------------------------------------------------------------------

_BANDS = (125, 250, 500, 1000, 2000, 4000, 8000)
_ROOMS = {
    # time to fall by 60 dB per octave band, delay before the first reflection, reflections (count, last one after seconds), tone
    "room": ((0.45, 0.45, 0.42, 0.40, 0.36, 0.30, 0.2), 0.004, (24, 0.035), (("hp", 120), ("lp", 9000))),
    "studio": ((0.9, 0.85, 0.8, 0.75, 0.7, 0.55, 0.35), 0.010, (30, 0.06), (("hp", 160), ("lp", 9000))),
    "plate": ((1.3, 1.5, 1.6, 1.6, 1.5, 1.2, 0.8), 0.018, (10, 0.02), (("hp", 220), ("lp", 10000))),
    "hall": ((2.6, 2.8, 2.7, 2.5, 2.1, 1.5, 0.9), 0.030, (34, 0.11), (("hp", 110), ("lp", 8000))),
    "temple": ((5.2, 5.6, 5.4, 4.8, 3.8, 2.5, 1.3), 0.045, (40, 0.19), (("hp", 90), ("lp", 7000))),
}
_responses = {}


def room(name):
    """Stereo impulse response, normalized to unit energy per channel."""
    if name in _responses:
        return _responses[name]
    times, delay, (count, spread), tone = _ROOMS[name]
    random = np.random.default_rng(sum(map(ord, name)))
    n = seconds(max(times) * 1.15 + delay)
    t = np.arange(n) / SR
    tail = np.zeros((n, 2), np.float32)
    for f, rt in zip(_BANDS, times):
        noise = random.normal(0, 1, (n, 2)).astype(np.float32)
        noise = sig.sosfilt(sig.butter(2, (f / 1.414, min(f * 1.414, 20000)), "bandpass", fs=SR, output="sos"), noise, axis=0)
        tail += (noise * np.exp(-6.91 * t / rt)[:, None]).astype(np.float32)
    rise = np.clip(t / max(spread * 0.7, 0.005), 0, 1)[:, None] ** 1.5
    out = tail * rise
    out /= np.sqrt((out ** 2).sum(0))
    early = np.zeros((n, 2), np.float32)
    for channel in range(2):
        for at in np.sort(random.uniform(0.1, 1, count)) * spread:
            early[seconds(at), channel] += random.choice((-1, 1)) * np.exp(-2.2 * at / spread)
    early /= np.sqrt((early ** 2).sum(0))
    out = eq(out + 0.55 * eq(early, ("lp", 6000)), *tone)
    out = np.concatenate([np.zeros((seconds(delay), 2), np.float32), out])[:n]
    out *= np.minimum(1, (n - np.arange(n)) / seconds(0.1))[:, None]
    _responses[name] = (out / np.sqrt((out ** 2).sum(0).mean())).astype(np.float32)
    return _responses[name]


def echo(x, time, feedback=0.35, count=5, tone=(("hp", 250), ("lp", 3500)), ping=True):
    """Tape style delay, wet only. Returns stereo, longer than the input."""
    x = stereo(x) if x.ndim == 1 else x
    step = seconds(time)
    out = np.zeros((len(x) + step * count + SR // 10, 2), np.float32)
    wet = x
    for i in range(1, count + 1):
        wet = eq(wet, *tone) * (1 if i == 1 else feedback)
        out[step * i:step * i + len(x)] += stereo(wet, (0.6 if i % 2 else -0.6) if ping else 0)
    return out


# Dynamics -----------------------------------------------------------------------------------------------------------------------

@njit(cache=True, fastmath=True)
def _follow(level, attack, release):
    out = np.empty_like(level)
    y = level[0]
    for i in range(level.shape[0]):
        c = attack if level[i] > y else release
        y = level[i] + c * (y - level[i])
        out[i] = y
    return out


def follow(x, attack=0.005, release=0.08):
    level = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
    return _follow(level.astype(np.float32), np.exp(-1 / (attack * SR)), np.exp(-1 / (release * SR)))


def compress(x, threshold=-20.0, ratio=3.0, attack=0.01, release=0.12, knee=6.0, makeup=0.0, key=None, mix=1.0):
    level = to_db(follow(x if key is None else key, attack, release))
    over = level - threshold
    reduction = np.where(over <= -knee / 2, 0, np.where(over >= knee / 2, over, (over + knee / 2) ** 2 / (2 * knee))) * (1 / ratio - 1)
    gain = db(reduction + makeup).astype(np.float32)
    wet = x * (gain if x.ndim == 1 else gain[:, None])
    return wet if mix == 1 else x * (1 - mix) + wet * mix


def saturate(x, drive=1.0, bias=0.0, oversample=4):
    up = sig.resample_poly(x, oversample, 1, axis=0) if oversample > 1 else x
    y = np.tanh(up * drive + bias) - np.tanh(bias)
    y = sig.resample_poly(y, 1, oversample, axis=0) if oversample > 1 else y
    return (y / drive).astype(np.float32)[:len(x)]


def true_peak(x):
    """Largest value between the samples too (4 times oversampled), linear."""
    return float(np.abs(sig.resample_poly(x, 4, 1, axis=0)).max()) if len(x) else 0.0


def limit(x, ceiling=-1.3, look=0.004, release=0.09):
    """Look-ahead limiter on true peaks. Its gain curve is smooth, so it adds no clicks."""
    up = np.abs(sig.resample_poly(x, 4, 1, axis=0))
    up = up if up.ndim == 1 else up.max(1)
    peak = up[:len(x) * 4].reshape(-1, 4).max(1)
    wanted = np.minimum(1, db(ceiling) / np.maximum(peak, 1e-9))
    n = seconds(look)
    held = scipy.ndimage.minimum_filter1d(wanted, 2 * n + 1)
    slow = -_follow(-held.astype(np.float32), 0.0, np.exp(-1 / (release * SR)))
    window = np.hanning(2 * n + 1)
    gain = np.minimum(sig.fftconvolve(np.pad(np.minimum(slow, held), n, mode="edge"), window / window.sum(), "valid"), 1)
    return (x * (gain if x.ndim == 1 else gain[:, None])).astype(np.float32)


def loudness(x):
    """Integrated loudness in LUFS (-70 when silent)."""
    if len(x) < SR * 0.45:
        x = np.concatenate([x, np.zeros((seconds(0.45) - len(x),) + x.shape[1:], np.float32)])
    value = pyloudnorm.Meter(SR).integrated_loudness(x.astype(np.float64))
    return max(float(value), -70.0) if np.isfinite(value) else -70.0


# Small helpers ------------------------------------------------------------------------------------------------------------------

def fade(x, start=0.003, end=0.005):
    x = x.copy()
    a, b = min(seconds(start), len(x) // 2), min(seconds(end), len(x) // 2)
    shape = (lambda c: c) if x.ndim == 1 else (lambda c: c[:, None])
    if a:
        x[:a] *= shape(0.5 - 0.5 * np.cos(np.linspace(0, np.pi, a, False))).astype(np.float32)
    if b:
        x[-b:] *= shape(0.5 + 0.5 * np.cos(np.linspace(0, np.pi, b))).astype(np.float32)
    return x


def add(target, x, at, gain=1.0):
    """Mixes x into target at a sample position, cut to fit."""
    begin = max(0, -at)
    end = min(len(x), len(target) - at)
    if end > begin:
        target[at + begin:at + end] += x[begin:end] * np.float32(gain)


def load(path):
    """Reads any sound file as float32 at 44.1 kHz."""
    x, rate = soundfile.read(str(path), dtype="float32", always_2d=False)
    if rate != SR:
        divisor = np.gcd(rate, SR)
        x = sig.resample_poly(x, SR // divisor, rate // divisor, axis=0).astype(np.float32)
    return x


def save(path, x, quality=0.6):
    """Ogg Vorbis or 16 bit WAV, by the ending. Vorbis keeps the exact number of samples."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    channels = 1 if x.ndim == 1 else x.shape[1]
    if path.suffix == ".wav":
        noise = np.random.default_rng(1).triangular(-1, 0, 1, x.shape) / 32768
        soundfile.write(str(path), np.clip(x + noise * (np.abs(x) > 0), -1, 1), SR, subtype="PCM_16")
        return
    with soundfile.SoundFile(str(path), "w", SR, channels, format="OGG", subtype="VORBIS", compression_level=1 - quality) as file:
        for i in range(0, len(x), 16384):  # libsndfile fails on very large single writes
            file.write(x[i:i + 16384])
