"""Measures the finished files, because nobody listens here: length, loudness, true peak, offset, seams of loops, clicks, spectrum.

Run: python -I -B check.py music|sounds [name ...]   (add --pictures for spectrograms in the scratch folder)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import scipy.ndimage
import soundfile

from dsp import ROOT, SCRATCH, SR, loudness, to_db, true_peak
from score import BALANCE, balance

ASSETS = ROOT / "Assets" / "Audio"


def seam(x):
    """How the jump from the last to the first sample compares with the usual steps near it. 1 is typical. Over 4 would click, unless a drum
    or a cymbal starts exactly there: then the same step shows at the other strong bar lines too."""
    m = x if x.ndim == 1 else x.mean(1)
    joined = np.concatenate([m[-4096:], m[:4096]])
    bend = np.abs(np.diff(joined, 2))
    middle = min(4096, len(m))
    usual = np.sqrt(np.mean(np.concatenate([bend[max(0, middle - 1096):middle - 36], bend[middle + 34:middle + 1104]]) ** 2)) + 1e-7
    return float(bend[middle - 6:middle + 4].max() / usual / 1.6)


def level_at_seam(x):
    """Loudness step across the seam in dB (50 ms on both sides) next to the largest step nearby."""
    m = x if x.ndim == 1 else x.mean(1)
    n = SR // 20
    rms = lambda y: to_db(np.sqrt(np.mean(y ** 2)) + 1e-6)
    return float(rms(m[:n]) - rms(m[-n:]))


def clicks(x, factor=14.0):
    """Places where the wave bends far more sharply than within 3 ms around, and where nothing loud begins."""
    m = x if x.ndim == 1 else x.mean(1)
    bend = np.abs(np.diff(m, 2))
    near = np.sqrt(np.maximum(scipy.ndimage.uniform_filter1d(bend.astype(np.float64) ** 2, 265), 0)) + 2e-5
    peak = bend / near
    after = scipy.ndimage.uniform_filter1d(bend, 400, origin=-200)
    before = scipy.ndimage.uniform_filter1d(bend, 400, origin=199)
    found = np.flatnonzero((peak > factor) & (after < before * 2.5))
    return [float(i / SR) for i in found[np.insert(np.diff(found) > 500, 0, True)]] if len(found) else []


def picture(x, path, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import scipy.signal
    m = x if x.ndim == 1 else x.mean(1)
    figure, axes = plt.subplots(2, 1, figsize=(15, 7.5), gridspec_kw={"height_ratios": [1, 3]})
    step = max(1, len(m) // 30000)
    axes[0].plot(np.arange(0, len(m), step) / SR, m[::step], lw=0.4)
    axes[0].set(xlim=(0, len(m) / SR), ylim=(-1, 1), title=title)
    size = 4096 if len(m) > SR * 3 else 1024
    f, t, s = scipy.signal.spectrogram(m, SR, nperseg=size, noverlap=size // 2 if len(m) > SR * 30 else size * 7 // 8)
    axes[1].pcolormesh(t, f[1:], 10 * np.log10(s[1:] + 1e-12), vmin=-105, vmax=-35, cmap="magma", shading="nearest")
    axes[1].set(yscale="log", ylim=(40, 16000))
    plt.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(path, dpi=60)
    plt.close()


def main():
    kind = "Music" if sys.argv[1] == "music" else "Sounds"
    names = [a for a in sys.argv[2:] if not a.startswith("-")]
    for path in sorted((ASSETS / kind).glob("*.*")):
        if path.suffix not in (".ogg", ".wav") or (names and path.stem not in names):
            continue
        x, rate = soundfile.read(str(path), dtype="float32")
        assert rate == SR, path
        line = (f"{path.stem:18} {len(x) / SR:7.3f}s {len(x):8} {loudness(x):6.1f} LUFS {to_db(true_peak(x)):5.1f} dBTP offset {abs(float(x.mean())):.0e} "
                f"seam {seam(x):4.1f} step {level_at_seam(x):+5.1f} clicks {[round(c, 2) for c in clicks(x)][:4]}")
        print(line)
        if kind == "Music" and "--balance" in sys.argv:
            off = balance(x)
            print("    ", " ".join(f"{k}:{off[k]:+.0f}" for k in BALANCE))
            n = 5 * SR
            print("     every 5 s:", " ".join(f"{loudness(x[i:i + n]):.0f}" for i in range(0, len(x) - n // 2, n)))
        if "--pictures" in sys.argv:
            picture(x, SCRATCH / "pictures" / f"{path.stem}.png", path.stem)


if __name__ == "__main__":
    main()
