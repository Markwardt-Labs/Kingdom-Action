"""Electric guitars and bass: clean recordings of real strings, played note by note into a modeled amplifier and speaker cabinet."""
import numpy as np
import scipy.signal as sig

import sampler
from dsp import SR, add, compress, db, eq, follow, minimum_phase, seconds, sweep


def pitch_curve(n, flags, previous, random):
    """Semitones around the written note over time. b bend from a whole tone below, h from a half tone, s slide, v vibrato, w wide vibrato,
    d dive at the end, f slow rise into the note."""
    t = np.arange(n) / SR
    curve = np.zeros(n)
    if "b" in flags or "h" in flags:
        x = np.clip((t - 0.035) / random.uniform(0.11, 0.17), 0, 1)
        curve -= (2 if "b" in flags else 1) * (1 - x * x * (3 - 2 * x))
    if "s" in flags and previous:
        x = np.clip(t / 0.085, 0, 1)
        curve += previous * (1 - x * x * (3 - 2 * x))
    if "f" in flags:
        curve -= 5 * np.exp(-t / 0.16)
    if "d" in flags:
        x = np.clip((t - t[-1] * 0.55) / (t[-1] * 0.45), 0, 1)
        curve -= 9 * x ** 1.6
    if "v" in flags or "w" in flags:
        depth = 0.42 if "w" in flags else 0.26
        onset = np.clip((t - 0.22) / 0.35, 0, 1)
        rate = random.uniform(5.2, 5.9)
        curve += onset * depth * (0.35 - np.cos(2 * np.pi * rate * np.maximum(t - 0.22, 0)) * 0.65)
    return curve


def strings(events, name, length, seed, *, hammer=None, loose=0.004, gap=0.012, ring=False, strum=0.0):
    """The dry signal of one guitar. Notes marked m are muted with the palm, l are hammered on, others ring for their length."""
    random = np.random.default_rng(seed)
    out = np.zeros(length, np.float32)
    recent = []
    last = None
    for index, e in enumerate(events):
        at = e.time + random.normal(0, loose) + (e.voice * strum if strum else 0)
        muted = "m" in e.flags
        dead = "x" in e.flags
        duration = min(e.length, 0.22 if muted else 99) - (0 if ring else gap)
        release = 0.02 if muted else (0.35 if ring else 0.03)
        velocity = np.clip(e.velocity * random.normal(1, 0.05), 0.1, 1)
        n = seconds(duration + release)
        slide = (last.pitch - e.pitch) if last and abs(last.pitch - e.pitch) <= 12 else 0
        curve = pitch_curve(n, e.flags, slide, random) if set(e.flags) & set("bhsvwdf") else None
        source = hammer if hammer and "l" in e.flags else name
        note = sampler.play(source, e.pitch, duration, velocity, random, recent, curve=curve, release=release, detune=3.5,
                            attack=0.012 if "s" in e.flags or "f" in e.flags else 0)
        note = note if note.ndim == 1 else note.mean(1)
        t = np.arange(len(note)) / SR
        if dead:
            note = sweep(note, 900.0) * np.exp(-t / 0.018).astype(np.float32) * 1.5
        elif muted:
            note = sweep(note, 330 + e.pitch * 5 + 5200 * np.exp(-t / 0.011)) * np.exp(-t / (0.075 + 0.02 * velocity)).astype(np.float32) * 1.7
        add(out, note, max(0, seconds(at)))
        last = e
    return out


_SPEAKER = {40: -24, 60: -9, 75: 1, 90: 6, 110: 7.5, 140: 6, 200: 4, 300: 2, 400: 0.5, 550: -1.5, 750: -2, 1000: -1.5, 1500: -1, 2000: 0,
            2600: 1.2, 3200: 0.8, 3900: -1.5, 4600: -5, 5300: -10, 6200: -16, 7500: -23, 9000: -30, 12000: -42, 20000: -65}


def amplifier(x, gain=34.0, *, tight=85.0, middle=0.0, presence=0.0, bass=0.0, seed=0, sag=0.25, oversample=8, treble=0.0):
    """Tone of a high gain valve amplifier: tightened input, three clipping stages with coupling filters, tone controls, speaker."""
    level = np.sqrt(np.mean(np.square(x[np.abs(x) > 1e-4]))) if (np.abs(x) > 1e-4).any() else 1.0
    x = x * (db(-20) / max(level, 1e-6))
    x = eq(x, ("hp", tight, 0.8), ("hp", tight * 0.6, 0.6), ("pk", 850, 5.0, 0.6), ("lp", 7500))
    # The clipping runs in pieces to keep the memory small.
    out = np.zeros(len(x), np.float32)
    size, over = SR * 20, SR // 2
    rate = SR * oversample
    power = 1 + sag * 0.0
    for begin in range(0, len(x), size):
        a = max(0, begin - over)
        piece = x[a:begin + size + over]
        up = sig.resample_poly(piece, oversample, 1).astype(np.float32)
        up = np.tanh(up * db(gain * 0.42) + 0.12) - np.tanh(0.12)
        up = eq(up, ("hp", 90, 0.6), ("lp", 9000), rate=rate)
        up = up * db(gain * 0.36)
        up = np.where(up > 0, np.tanh(up), 0.82 * np.tanh(up / 0.82 * 1.15))
        up = eq(up, ("hp", 70, 0.6), ("lp", 7000, 0.6), rate=rate)
        up = np.tanh(up * db(gain * 0.22) * power + 0.05)
        down = sig.resample_poly(up, 1, oversample).astype(np.float32)[:len(piece)]
        end = min(len(x), begin + size)
        out[begin:end] = down[begin - a:end - a]
    out = eq(out, ("hp", 55), ("pk", 500, -2.5 + middle, 0.7), ("ls", 120, bass), ("hs", 2400, treble))
    out = np.tanh(out * 0.9) / 0.9
    speaker = minimum_phase(_SPEAKER, ripple=1.3, seed=seed + 7)
    out = sig.oaconvolve(out, speaker)[:len(x)].astype(np.float32)
    return eq(out, ("pk", 3300, presence, 0.8))


def gate(x, key, floor=-46.0):
    """Closes the noise between notes, driven by the dry signal."""
    level = follow(key, 0.001, 0.05)
    opened = np.clip((20 * np.log10(level / max(level.max(), 1e-9) + 1e-9) - floor) / 8, 0, 1).astype(np.float32)
    return x * opened


def rhythm(events, name, length, seed, gain=33.0, **tone):
    dry = strings(events, name, length, seed, loose=0.0035)
    return gate(amplifier(dry, gain, seed=seed, **tone), dry)


def lead(events, name, length, seed, gain=36.0, **tone):
    dry = strings(events, name, length, seed, hammer="guitar_hammer", loose=0.005, gap=-0.006)
    dry = compress(dry, -34, 5, 0.004, 0.25)  # keeps long notes singing
    tone = dict(tight=140.0, middle=5.0, presence=-4.0, treble=-5.0) | tone
    return eq(gate(amplifier(dry, gain, seed=seed, **tone), dry, -60), ("pk", 700, 2.5, 0.7), ("lp", 5200))


def bass(events, length, seed, grit=0.45):
    dry = strings(events, "bass", length, seed, loose=0.003, gap=0.01)
    dry = dry * (0.12 / max(np.sqrt(np.mean(dry ** 2)), 1e-6))
    dirty = eq(np.tanh(eq(dry, ("hp", 180)) * 9), ("hp", 300), ("pk", 800, 2, 0.8), ("lp", 2600), ("lp", 4000)) * 0.13
    clean = compress(eq(dry, ("hp", 34), ("ls", 110, 9), ("lp", 700), ("pk", 280, -3, 0.8)), -20, 5, 0.012, 0.12)
    return clean + dirty * grit


def feedback(pitch, duration, seed, rise=1.5, partial=2):
    """A held note whose harmonic takes over, like a guitar in front of a loud amplifier."""
    random = np.random.default_rng(seed)
    n = seconds(duration)
    t = np.arange(n) / SR
    f = 440 * 2 ** ((pitch - 69) / 12)
    wobble = 1 + 0.0025 * np.sin(2 * np.pi * 5.1 * t) * np.clip(t / 2, 0, 1) + 0.0006 * np.cumsum(random.normal(0, 1, n)) / np.sqrt(n)
    phase = 2 * np.pi * np.cumsum(f * wobble) / SR
    swell = np.clip(t / rise, 0, 1) ** 1.8
    tone = (0.6 * np.sin(phase) + 0.25 * np.sin(2 * phase + 0.3)) * (1 - 0.7 * swell) + swell * np.sin(phase * partial) * 0.9
    dirty = np.tanh(tone * 4 * (0.15 + swell)) * np.clip(t / 0.4, 0, 1)
    return eq(dirty.astype(np.float32), ("hp", 200), ("lp", 5000), ("pk", 1800, 4, 0.8))
