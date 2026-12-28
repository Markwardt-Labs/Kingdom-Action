"""The metal drum kit (several microphones per drum, mixed and processed here) and the large ensemble drums."""
from functools import lru_cache

import numpy as np
import scipy.signal as sig

from dsp import SOURCE, SR, add, compress, convolve, db, eq, load, seconds, stereo, to_db
from sampler import shift

# name: (folder, close microphones with gains, overhead gain, layers, pan, level in dB, longest ring in seconds)
_KIT = {
    "kick": ("kick_24/rc", {"cl": 1.0}, 0.35, 0.0, 0, 0.30),
    "snare": ("snare_14/center", {"top": 1.0, "btm": -0.35}, 0.45, 0.05, 0, 0.8),
    "rim": ("snare_14/rimshot", {"top": 1.0, "btm": -0.35}, 0.45, 0.05, 1.0, 0.8),
    "tom1": ("tom_14/center", {"cl": 1.0}, 0.5, -0.35, 0, 1.3),
    "tom2": ("tom_15/center", {"cl": 1.0}, 0.5, -0.05, 0, 1.4),
    "tom3": ("tom_18/center", {"cl": 1.0}, 0.5, 0.3, 0, 1.6),
    "tom4": ("tom_22/center", {"cl": 1.0}, 0.5, 0.45, 0, 1.8),
    "hat": ("hihat_14/tc", {"cl": 0.8}, 0.6, 0.4, 0, 0.4),
    "hat_loose": ("hihat_14/lc", {"cl": 0.8}, 0.6, 0.4, 0, 0.6),
    "hat_open": ("hihat_14/ho", {"cl": 0.8}, 0.6, 0.4, 0, 0.9),
    "hat_foot": ("hihat_14/chik", {"cl": 0.8}, 0.6, 0.4, -4, 0.3),
    "ride": ("ride_22/rd", {"cl": 0.8}, 0.6, 0.45, 0, 2.2),
    "ride_bell": ("ride_22/bl", {"cl": 0.9}, 0.6, 0.45, 1, 1.8),
    "crash": ("crash_17/cr", {"cl": 0.8}, 0.9, -0.5, 0, 5.0),
    "crash2": ("crash_sizzle_17/cr", {"cl": 0.8}, 0.9, 0.55, 0, 5.0),
    "china": ("china_18/cn", {"cl": 0.8}, 0.9, 0.75, 0, 3.0),
    "choke": ("crash_17/choke", {"cl": 0.8}, 0.9, -0.5, 0, 1.0),
    "swell": ("crash_17/mallet", {"cl": 0.8}, 0.9, -0.3, 0, 5.0),
}
_BUS = {"kick": "kick", "snare": "snare", "rim": "snare", "tom1": "toms", "tom2": "toms", "tom3": "toms", "tom4": "toms"}
# Level of each bus before the kit is summed, in dB relative to its loudest hits (peak).
_LEVELS = {"kick": -3.0, "snare": -2.0, "toms": -3.0, "hat": -21.0, "cymbals": -15.0}


@lru_cache(maxsize=None)
def _hits(name):
    """Recorded hits by layer: [[(close mono, overhead stereo)]]. The loudest layer peaks at 1."""
    folder, close, over, _pan, _level, ring = _KIT[name]
    base = SOURCE / "drums" / "Samples" / folder
    first = next(iter(close))
    layers = {}
    for path in sorted((base / first).glob("*")):
        number = next((int(p[2:]) for p in path.stem.split("_") if p.startswith("vl")), 1)
        x = sum(gain * load(base / mic / path.name) for mic, gain in close.items() if (base / mic / path.name).exists())
        o = load(base / "oh" / path.name)
        n = min(len(x), len(o), seconds(ring))
        end = np.minimum(1, (n - np.arange(n)) / (0.35 * n)).astype(np.float32) ** 1.5
        x = x[:n] * end
        top = np.abs(x).max()
        layers.setdefault(number, []).append((x / top, o[:n] * end[:, None] * over / max(np.abs(o[:n]).max(), 1e-6)))
    return [layers[key] for key in sorted(layers)]


def _kick_body(velocity):
    n = seconds(0.26)
    t = np.arange(n) / SR
    phase = 2 * np.pi * np.cumsum(49 + 130 * np.exp(-t / 0.013)) / SR
    body = np.sin(phase) * np.exp(-t / 0.075)
    click = eq(np.random.default_rng(3).normal(0, 1, n).astype(np.float32), ("hp", 2500), ("lp", 7500)) * np.exp(-t / 0.0028)
    return (body * 0.95 + click * 0.55 * velocity).astype(np.float32)


@lru_cache(maxsize=1)
def _burst():
    """Gated reverb of the eighties: dense noise that stops suddenly."""
    n = seconds(0.30)
    t = np.arange(n) / SR
    random = np.random.default_rng(8)
    noise = eq(random.normal(0, 1, (n, 2)).astype(np.float32), ("hp", 180), ("lp", 6500))
    noise *= (np.exp(-t / 0.25) * np.clip((n / SR - t) / 0.045, 0, 1) * np.clip(t / 0.008, 0, 1))[:, None].astype(np.float32)
    return noise / np.sqrt((noise ** 2).sum(0))


def kit(events, length, seed, *, kick=0.0, snare=0.0, toms=0.0, cymbals=0.0, hat=0.0, burst=-9.0, squash=0.35, body=0.75):
    """All kit events to one stereo bus. Offsets in dB change the balance."""
    random = np.random.default_rng(seed)
    buses = {key: np.zeros((length, 2), np.float32) for key in _LEVELS}
    turn = {}
    for e in events:
        folder, _close, _over, pan, level, _ring = _KIT[e.name]
        velocity = float(np.clip(e.velocity * random.normal(1, 0.045), 0.05, 1))
        layers = _hits(e.name)
        layer = layers[min(len(layers) - 1, int(velocity * len(layers)))]
        turn[e.name] = turn.get(e.name, random.integers(8)) + 1
        close, over = layer[turn[e.name] % len(layer)]
        gain = velocity ** 1.7 * db(level)
        at = max(0, seconds(e.time + random.normal(0, 0.0018)))
        bus = buses[_BUS.get(e.name) or ("hat" if e.name.startswith("hat") else "cymbals")]
        add(bus, stereo(close, pan) + over, at, gain)
        if e.name == "kick":
            add(bus, stereo(_kick_body(velocity)), at, gain * body)
    for key, bus in buses.items():
        peak = np.percentile(np.abs(bus[np.abs(bus) > 0.02]), 99.7) if (np.abs(bus) > 0.02).any() else 1
        bus *= db(_LEVELS[key] + {"kick": kick, "snare": snare, "toms": toms, "cymbals": cymbals, "hat": hat}[key]) / max(peak, 0.05)
    k = eq(buses["kick"], ("hp", 34), ("pk", 62, 3.5, 1.0), ("pk", 330, -8, 0.7), ("pk", 4200, 6, 0.9), ("lp", 11000))
    s = eq(buses["snare"], ("hp", 95), ("pk", 195, 4, 1.0), ("pk", 520, -4, 0.9), ("pk", 4800, 4, 0.7), ("hs", 9000, 2))
    m = eq(buses["toms"], ("hp", 48), ("pk", 95, 4, 0.8), ("pk", 420, -6, 0.8), ("pk", 4500, 5, 0.8))
    k = np.tanh(k * 1.5) / 1.35
    s = np.tanh(compress(s, -14, 3, 0.012, 0.09) * 1.5) / 1.2
    m = np.tanh(m * 1.3) / 1.15
    c = eq(buses["cymbals"], ("hp", 420), ("pk", 3200, -2.5, 0.8), ("hs", 9000, 1.5))
    h = eq(buses["hat"], ("hp", 600), ("hs", 9000, 1.0))
    wet = convolve(eq(s + 0.7 * m, ("hp", 160)), _burst()) * db(burst)
    dry = k + s + m + c + h + wet
    crushed = np.tanh(compress(dry, -24, 8, 0.004, 0.09, makeup=9) * 1.2)
    return dry + crushed * squash * 0.6


# Ensemble drums -----------------------------------------------------------------------------------------------------------------

_BIG = {
    # name: (glob, semitones, longest seconds, layer pattern)
    "bass_drum": ("vsco/Percussion/BDrumNewhit_v{}_rr*_Sum.wav", (1, 2, 3, 4, 5, 6, 7), -2, 3.0),
    "war_tom": ("drums/Samples/tom_22/mallet/cl/t22_m_vl{}_rr*.flac", (1, 2, 3, 4, 5, 6, 7), -3, 2.0),
    "war_tom_high": ("drums/Samples/tom_18/mallet/cl/t18_m_vl{}_rr*.flac", (1, 2, 3, 4, 5, 6, 7), -2, 2.0),
    "war_stick": ("drums/Samples/tom_22/center/cl/t22_vl{}_rr*.flac", (1, 2, 3, 4, 5, 6, 7), -2, 1.8),
    "gong": ("vcsl/Idiophones/Struck Idiophones/Gong 1/gong_{}.wav", ("p", "mf", "f", "fff"), 0, 14.0),
    "anvil": ("vsco/Percussion/Anvil_Hit1_v{}_Sum.wav", (1, 2, 3), 0, 3.0),
    "cymbal_swell": ("vcsl/Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_cresc_{}.wav", ("4s",), 0, 9.0),
    "cymbal_swell_short": ("vcsl/Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_cresc_{}.wav", ("2s",), 0, 7.0),
    "clash": ("vcsl/Idiophones/Struck Idiophones/Clash Cymbals 2/cymbal_crash2_{}*.wav", ("mp", "f", "fff"), 0, 7.0),
}


@lru_cache(maxsize=None)
def _big(name):
    pattern, keys, semitones, ring = _BIG[name]
    layers = []
    for key in keys:
        layer = []
        for path in sorted(SOURCE.glob(pattern.format(key))):
            x = stereo(load(path))
            x = x[:seconds(ring * 1.3)]
            if "cresc" not in path.name:
                x = x[max(0, int(np.argmax(np.abs(x).max(1) > np.abs(x).max() * 0.08)) - 60):]
            if semitones:
                x = shift(x, semitones)
            n = len(x)
            x = x * np.minimum(1, (n - np.arange(n)) / (0.3 * n))[:, None].astype(np.float32)
            layer.append(x / np.abs(x).max())
        if layer:
            layers.append(layer)
    if not layers:
        raise RuntimeError(f"no samples for {name}")
    return layers


@lru_cache(maxsize=1)
def _timpani():
    """[(pitch, layer, sound)]: the pitch is the strongest partial of the ringing drum."""
    found = []
    for path in sorted(SOURCE.glob("vsco/Percussion/Timpani/Timpani*_Hit_v*_Sum.wav")):
        x = load(path)
        x = x if x.ndim == 1 else x.mean(1)
        x = x[max(0, int(np.argmax(np.abs(x) > np.abs(x).max() * 0.08)) - 60):]
        piece = x[seconds(0.15):seconds(1.4)]
        spectrum = np.abs(np.fft.rfft(piece * np.hanning(len(piece)), 1 << 18))
        f = np.fft.rfftfreq(1 << 18, 1 / SR)
        band = (f > 60) & (f < 240)
        found.append((69 + 12 * np.log2(f[band][np.argmax(spectrum[band])] / 440), int(path.stem.split("_v")[1][0]), x / np.abs(x).max()))
    return found


def ensemble(events, length, seed):
    """Large drums, gongs, timpani (name timpani with a pitch) and cymbal swells, dry stereo."""
    random = np.random.default_rng(seed)
    out = np.zeros((length, 2), np.float32)
    turn = {}
    pans = {"war_tom": -0.25, "war_tom_high": 0.3, "war_stick": 0.1, "timpani": -0.15, "anvil": 0.35}
    for e in events:
        velocity = float(np.clip(e.velocity * random.normal(1, 0.05), 0.05, 1))
        turn[e.name] = turn.get(e.name, 0) + 1
        if e.name == "timpani":
            options = sorted(_timpani(), key=lambda z: (round(abs(z[0] - e.pitch)), abs(z[1] - (1 if velocity < 0.45 else 4))))[:2]
            pitch, _layer, x = options[turn[e.name] % len(options)]
            x = shift(x, e.pitch - pitch)
        elif e.name == "chug":
            x = _kick_body(velocity)
        else:
            layers = _big(e.name)
            layer = layers[min(len(layers) - 1, int(velocity * len(layers)))]
            x = layer[turn[e.name] % len(layer)]
        at = max(0, seconds(e.time + random.normal(0, 0.003)))
        if "cymbal_swell" in e.name:  # the event marks the peak of the swell
            at -= int(np.argmax(np.abs(x).max(1)))
        add(out, stereo(x, pans.get(e.name, 0)), at, velocity ** 1.6)
    return out


def rumble_glue(x):
    """Weight and glue for ensemble drums."""
    return np.tanh(compress(eq(x, ("hp", 32), ("ls", 90, 3), ("pk", 350, -4, 0.8), ("pk", 3000, 3, 0.8)), -18, 3, 0.02, 0.15) * 1.3)


__all__ = ["kit", "ensemble", "rumble_glue", "sig", "to_db"]
