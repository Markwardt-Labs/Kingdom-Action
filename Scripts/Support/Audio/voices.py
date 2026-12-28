"""Choirs: many single singers made from glottal pulses and vowel formants, blended with recorded singers."""
import numpy as np

import sampler  # before numba, because it tells numba where to keep its files
from dsp import SR, add, eq, seconds, stereo

from numba import njit

# Formants of the vowels as (Hz, bandwidth, gain) for men; women sing with about 1.17 times higher formants.
VOWELS = {
    "ah": ((640, 80, 1.0), (1080, 90, 0.5), (2450, 120, 0.22), (2950, 130, 0.2), (3500, 200, 0.08)),
    "oh": ((430, 70, 1.0), (800, 80, 0.4), (2450, 110, 0.10), (2850, 120, 0.10), (3400, 200, 0.04)),
    "oo": ((320, 60, 1.0), (680, 80, 0.18), (2300, 110, 0.03), (2800, 120, 0.03), (3300, 200, 0.01)),
    "eh": ((480, 70, 1.0), (1650, 100, 0.40), (2450, 120, 0.25), (3100, 130, 0.15), (3600, 200, 0.05)),
}


@njit(cache=True, fastmath=True)
def _sing(frequency, noise, formants, open_part):
    """One singer: a smooth glottal pulse at the given frequency curve through parallel resonators."""
    n = frequency.shape[0]
    out = np.zeros(n, np.float32)
    count = formants.shape[0]
    s1 = np.zeros(count)
    s2 = np.zeros(count)
    a1 = np.zeros(count)
    a2 = np.zeros(count)
    g = np.zeros(count)
    for k in range(count):
        r = np.exp(-np.pi * formants[k, 1] / 44100)
        a1[k] = 2 * r * np.cos(2 * np.pi * formants[k, 0] / 44100)
        a2[k] = -r * r
        g[k] = (1 - r) * formants[k, 2] * 6
    phase = 0.0
    before = 0.0
    for i in range(n):
        phase += frequency[i] / 44100
        if phase >= 1:
            phase -= 1
        if phase < open_part * 0.7:  # Rosenberg pulse: opens slowly, closes fast
            flow = 0.5 - 0.5 * np.cos(np.pi * phase / (open_part * 0.7))
        elif phase < open_part:
            flow = np.cos(np.pi / 2 * (phase - open_part * 0.7) / (open_part * 0.3))
        else:
            flow = 0.0
        x = (flow - before) * 20000 / 44100 * 6 + noise[i] * (0.012 + 0.03 * flow)
        before = flow
        y = 0.0
        for k in range(count):
            s = g[k] * x + a1[k] * s1[k] + a2[k] * s2[k]
            s2[k] = s1[k]
            s1[k] = s
            y += s if k % 2 == 0 else -s
        out[i] = y
    return out


def singers(pitch, duration, vowel, count, random, women=False, attack=0.35, release=0.6):
    """A section holding one note, stereo."""
    n = seconds(duration + release)
    t = np.arange(n) / SR
    out = np.zeros((n, 2), np.float32)
    scale = 1.17 if women else 1.0
    for singer in range(count):
        size = scale * random.normal(1, 0.035)
        formants = np.array([(f * size, b * 1.1, g * random.uniform(0.8, 1.2)) for f, b, g in VOWELS[vowel]], np.float64)
        # The lowest formant follows the pitch of high notes, as trained voices do.
        f0 = 440 * 2 ** ((pitch - 69) / 12)
        formants[0, 0] = max(formants[0, 0], f0 * 1.02)
        drift = np.interp(t, np.arange(0, duration + release + 1, 0.4), random.normal(0, 6, int((duration + release + 1) / 0.4) + 1)[:len(np.arange(0, duration + release + 1, 0.4))])
        vibrato = np.clip((t - 0.4) / 0.8, 0, 1) * random.uniform(12, 32) * np.sin(2 * np.pi * random.uniform(4.6, 5.9) * t + random.uniform(0, 6.28))
        scoop = -60 * np.exp(-t / random.uniform(0.05, 0.12))
        cents = random.normal(0, 8) + drift + vibrato + scoop
        voice = _sing(f0 * 2 ** (cents / 1200), random.normal(0, 1, n), formants, random.uniform(0.55, 0.7))
        late = random.uniform(0, 0.09)
        rise = np.clip((t - late) / (attack * random.uniform(0.8, 1.2)), 0, 1)
        fall = np.clip((duration + release * random.uniform(0.6, 1) - t) / release, 0, 1)
        voice *= (np.sin(rise * np.pi / 2) ** 2 * np.sin(fall * np.pi / 2) ** 2).astype(np.float32)
        out += stereo(voice, random.uniform(-0.8, 0.8))
    return eq(out / np.sqrt(count), ("hp", 90), ("pk", 3000, -2, 0.8), ("hs", 5000, -4))


def choir(events, length, seed, *, vowel="ah", count=5, women=57, recorded=0.8, attack=0.35, release=0.7, voice=0.0):
    """Every event is sung by a section. Notes from `women` upward are sung by women. Flags o and u change the vowel."""
    random = np.random.default_rng(seed)
    out = np.zeros((length, 2), np.float32)
    recent = []
    for e in events:
        sung = {"o": "oh", "u": "oo", "e": "eh"}.get(next((f for f in e.flags if f in "oue"), ""), vowel)
        high = e.pitch >= women
        gain = 0.35 * e.velocity ** 1.5
        section = singers(e.pitch, e.length, sung, count, random, high, attack, release)
        level = np.sqrt(np.mean(section ** 2)) + 1e-9
        add(out, section, seconds(e.time), gain * 0.22 / level)
        if recorded and 36 <= e.pitch <= 86:
            name = "choir_ooh" if sung == "oo" else "choir_men"
            sound = sampler.play(name, e.pitch, e.length, 1.0, random, recent, attack=attack, release=release)
            add(out, stereo(sound), seconds(e.time), gain * recorded * 0.9)
        if voice and high and 55 <= e.pitch <= 82:
            for shifted, pan in ((-1, -0.5), (1, 0.5), (0, 0.1)):  # singers borrowed from neighbor notes sound like other people
                part = sampler.play("voice", e.pitch, e.length, 0.9, random, recent, attack=attack, release=release, detune=8)
                add(out, stereo(part, pan), seconds(e.time + random.uniform(0, 0.05)) + shifted * 40, gain * voice)
    return out
