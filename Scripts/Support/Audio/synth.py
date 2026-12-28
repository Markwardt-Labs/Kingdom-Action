"""Sounds made from nothing: noise that loops exactly, rumbles, hums, thunder, impacts, whooshes, flames. Used by music and sounds."""
import numpy as np

from dsp import SR, convolve, eq, minimum_phase, seconds, stereo, sweep


def noise(n, curve, seed, looped=False):
    """Noise with a spectrum given as {hz: db}, level 1 RMS. The looped kind repeats without a seam after n samples."""
    random = np.random.default_rng(seed)
    keys = sorted(curve)
    size = n if looped else int(2 ** np.ceil(np.log2(max(n, 64))))
    f = np.fft.rfftfreq(size, 1 / SR)
    level = np.interp(np.log(np.maximum(f, 1)), np.log(keys), [curve[k] for k in keys])
    spectrum = 10 ** (level / 20) * np.exp(2j * np.pi * random.uniform(0, 1, len(f)))
    spectrum[0] = 0
    x = np.fft.irfft(spectrum, size)[:n]
    return (x / np.sqrt(np.mean(x ** 2))).astype(np.float32)


def wander(n, rate, seed, low=0.0, high=1.0):
    """A slow random curve that also loops exactly. rate is about how many swings per second."""
    random = np.random.default_rng(seed)
    count = max(2, int(rate * n / SR * 2))
    f = np.arange(1, count + 1)
    points = -(-n // 64)
    t = np.arange(points) / points
    x = sum(random.normal(0, 1) * np.sin(2 * np.pi * (k * t + random.uniform())) / np.sqrt(k) for k in f)
    x = (x - x.min()) / (np.ptp(x) + 1e-9)
    return np.interp(np.arange(n), np.linspace(0, n, points + 1), np.append(x, x[0])).astype(np.float32) * (high - low) + low


def clock(n):
    return np.arange(n, dtype=np.float64) / SR


def heartbeat(level=1.0, second=0.72, gap=0.27, low=46.0):
    n = seconds(0.8)
    out = np.zeros(n, np.float32)
    for at, gain, f in ((0.0, 1.0, low), (gap, second, low * 1.18)):
        t = clock(n - seconds(at))
        phase = 2 * np.pi * np.cumsum(f + 42 * np.exp(-t / 0.02)) / SR
        thump = np.sin(phase) * np.exp(-t / 0.085) * np.clip(t / 0.004, 0, 1)
        flesh = eq(np.random.default_rng(5).normal(0, 1, len(t)).astype(np.float32), ("lp", 240), ("lp", 240)) * np.exp(-t / 0.05) * 1.6
        out[seconds(at):] += ((thump + flesh * 0.5) * gain).astype(np.float32)
    return np.tanh(out * 1.5) * 0.75 * level


def hum(n, base, seed, bright=0.35, looped=True, beating=0.13):
    """The voice of the relic: a choir of partials that beat slowly against each other. Loops when every frequency fits the length."""
    random = np.random.default_rng(seed)
    t = clock(n)
    step = SR / n if looped else 0
    fit = (lambda f: max(1, round(f / step)) * step) if looped else (lambda f: f)
    out = np.zeros((n, 2))
    for ratio, gain in ((0.5, 0.35), (1, 1.0), (1.5, 0.45), (2, 0.55), (3, 0.30), (4, 0.22), (6, 0.12), (8, 0.10), (9, 0.05), (12, 0.05)):
        for side in (0, 1):
            for offset in (-beating, beating * 0.7):
                f = fit(base * ratio + offset * (1 + ratio * 0.4) * (1 if side else -1))
                slow = fit(random.uniform(0.05, 0.22))
                swell = 0.65 + 0.35 * np.sin(2 * np.pi * slow * t + random.uniform(0, 6.28))
                level = gain * (bright ** 0.5 if ratio >= 3 else 1)
                out[:, side] += level * swell * np.sin(2 * np.pi * f * t + random.uniform(0, 6.28))
    return (out / np.abs(out).max()).astype(np.float32)


def rumble(n, seed, looped=False, low=30, high=180):
    x = noise(n, {15: -40, low: 0, (low * high) ** 0.5: -4, high: -14, high * 3: -34, 20000: -90}, seed, looped)
    return x * (0.55 + 0.45 * wander(n, 1.7, seed + 1))


def thunder(duration, seed, near=1.0):
    """Crack, then rolling claps that get darker."""
    random = np.random.default_rng(seed)
    n = seconds(duration)
    t = clock(n)
    out = np.zeros((n, 2), np.float32)
    for channel in range(2):
        roll = noise(n, {20: -20, 45: 0, 120: -3, 400: -12, 1500: -26, 8000: -50, 20000: -80}, seed + channel)
        shape = np.zeros(n)
        at = 0.02
        while at < duration * 0.75:
            shape += random.uniform(0.4, 1) * np.exp(-at / (duration * 0.35)) * np.where(t >= at, np.exp(-(t - at) / random.uniform(0.2, 0.7)) * np.clip((t - at) / 0.02, 0, 1), 0)
            at += random.uniform(0.09, 0.5)
        crack = noise(n, {60: -14, 300: -4, 1500: 0, 5000: -5, 12000: -14, 20000: -30}, seed + 9 + channel)
        bursts = sum(random.uniform(0.4, 1) * np.where(t >= a, np.exp(-(t - a) / 0.03), 0) for a in np.cumsum(random.uniform(0.005, 0.05, 9)))
        out[:, channel] = roll * shape * 0.6 + crack * bursts * 0.5 * near
    out *= np.minimum(1, (n - np.arange(n)) / (n * 0.4))[:, None].astype(np.float32)
    return np.tanh(out * 0.8).astype(np.float32)


def boom(duration=1.6, start=110.0, end=32.0, seed=0, drive=2.0, crack=0.5):
    """A deep impact: falling sine, dirt, a short crack."""
    n = seconds(duration)
    t = clock(n)
    phase = 2 * np.pi * np.cumsum(end + (start - end) * np.exp(-t / 0.045)) / SR
    body = np.sin(phase) * np.exp(-t / (duration * 0.26))
    dirt = noise(n, {30: 0, 150: -3, 600: -14, 3000: -30, 20000: -70}, seed) * np.exp(-t / (duration * 0.13)) * 0.5
    snap = noise(n, {200: -10, 1200: 0, 5000: -4, 16000: -20}, seed + 1) * np.exp(-t / 0.018) * crack
    x = np.tanh((body + dirt + snap) * drive) / np.tanh(drive)
    return (x * np.minimum(1, (n - np.arange(n)) / (n * 0.3))).astype(np.float32)


def whoosh(duration, seed, low=300, high=2400, peak=0.5, q=1.1, sharp=2.2, hiss=0.3):
    """Air moved by something: noise through a band that rises to a peak and falls again."""
    n = seconds(duration)
    x = np.linspace(0, 1, n)
    shape = np.where(x < peak, x / peak, (1 - x) / (1 - peak))
    curve = low * (high / low) ** (shape ** 1.3)
    source = noise(n, {40: -6, 200: 0, 2000: -2, 9000: -8, 20000: -20}, seed)
    body = sweep(source, curve, q, "bp") + hiss * sweep(source, curve * 2.6, 1.5, "bp")
    return (body * shape ** sharp).astype(np.float32)


def flames(n, seed, crackle=9.0, body=1.0, looped=True, size=1.0):
    """Fire: breathing low roar, soft hiss and random snaps. size makes it bigger and darker."""
    random = np.random.default_rng(seed)
    roar = noise(n, {25: -14, 60 / size + 20: 0, 180: -5, 500: -14, 1500: -24, 6000: -36, 20000: -60}, seed, looped) * wander(n, 3.5, seed + 1, 0.35, 1)
    flutter = noise(n, {100: -14, 350: 0, 900: -6, 3000: -18, 20000: -50}, seed + 2, looped) * wander(n, 9, seed + 3, 0.0, 1) ** 2
    hiss = noise(n, {500: -30, 2500: -6, 6000: 0, 12000: -8, 20000: -20}, seed + 4, looped) * wander(n, 2, seed + 5, 0.4, 1)
    out = (roar * 0.55 + flutter * 0.4) * body + hiss * 0.035
    for _ in range(int(crackle * n / SR)):
        length = int(random.uniform(0.002, 0.022) * SR)
        t = np.arange(length * 4) / length
        pop = random.normal(0, 1, length * 4) * np.exp(-t * random.uniform(1.5, 4))
        pop = eq(pop.astype(np.float32), ("bp", random.uniform(700, 5200), random.uniform(0.7, 3)))
        at = random.integers(n)
        level = random.pareto(2.6) * 0.5 + 0.12
        place = (at + np.arange(len(pop))) % n if looped else np.arange(at, min(n, at + len(pop)))
        out[place] += (pop[:len(place)] * min(level, 2.6)).astype(np.float32)
    return out.astype(np.float32)


def wind(n, seed, low=180, high=900, gust=0.12, looped=True, howl=0.6):
    base = noise(n, {40: -8, 150: 0, 600: -5, 2500: -16, 9000: -34, 20000: -60}, seed, looped)
    curve = wander(n, gust, seed + 1, 0, 1)
    pre = n // 4 if looped else 0  # the filters run in over the end of the loop
    grown = lambda x: np.concatenate([x[-pre:], x]) if pre else x
    out = sweep(grown(base), grown(low * (high / low) ** curve), 0.9, "lp")
    for k, (f, seed2) in enumerate(((1.0, 11), (1.52, 12))):
        other = wander(n, gust * 1.6, seed + seed2, 0, 1)
        out += howl * 0.5 * sweep(grown(base), grown(f * (260 + 520 * other)), 9.0, "bp") * grown(other)
    return (out[pre:] * (0.4 + 0.6 * curve)).astype(np.float32)


def bubbles(n, seed, rate=14.0, low=260, high=1500, looped=False):
    random = np.random.default_rng(seed)
    out = np.zeros(n, np.float32)
    for _ in range(int(rate * n / SR)):
        length = seconds(random.uniform(0.02, 0.09))
        t = clock(length)
        f = np.exp(random.uniform(np.log(low), np.log(high)))
        x = np.sin(2 * np.pi * np.cumsum(f * (1 + t / t[-1] * random.uniform(0.2, 0.9))) / SR) * np.sin(np.linspace(0, np.pi, length)) ** 1.5
        at = random.integers(n)
        place = (at + np.arange(length)) % n if looped else np.arange(at, min(n, at + length))
        out[place] += (x[:len(place)] * random.uniform(0.15, 1) ** 1.5).astype(np.float32)
    return out


def ring(duration, partials, seed, strike=0.4):
    """Struck metal or glass: [(Hz, level, decay in seconds)], slightly detuned pairs for life."""
    random = np.random.default_rng(seed)
    n = seconds(duration)
    t = clock(n)
    out = np.zeros(n)
    for f, level, decay in partials:
        for split in (0, random.uniform(0.6, 3.5)):
            out += level * np.exp(-t / decay) * np.sin(2 * np.pi * (f + split) * t + random.uniform(0, 6.28)) * 0.5
    hit = noise(n, {300: -14, 2000: -4, 6000: 0, 16000: -8}, seed) * np.exp(-t / 0.006) * strike
    return ((out + hit) * np.clip(t / 0.0006, 0, 1)).astype(np.float32)


def riser(duration, seed, low=120, high=7000, power=2.2):
    n = seconds(duration)
    x = np.linspace(0, 1, n)
    source = noise(n, {30: 0, 20000: -10}, seed)
    air = sweep(source, low * (high / low) ** x, 1.4, "bp")
    t = clock(n)
    tone = np.sin(2 * np.pi * np.cumsum(55 * 2 ** (x * 2.0)) / SR) * 0.3 + np.sin(2 * np.pi * np.cumsum(82.4 * 2 ** (x * 2.0)) / SR) * 0.2
    return ((air + tone * (1 + 0.5 * np.sin(2 * np.pi * (4 + 10 * x) * t))) * x ** power).astype(np.float32)


__all__ = ["noise", "wander", "heartbeat", "hum", "rumble", "thunder", "boom", "whoosh", "flames", "wind", "bubbles", "ring", "riser",
           "convolve", "minimum_phase", "stereo"]
