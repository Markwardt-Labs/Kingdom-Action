"""Sequencer, mixer and checks. A Piece holds parts written as text and renders them to a finished, mastered stereo track.

Notes are written as "E4:1.5" (pitch, length in beats). The length is kept until it changes. "+" stacks notes to a chord, "r" is a rest,
"|" is only for reading. Letters after the pitch are flags:
  p power chord (root, fifth, octave)   q root and fifth     m muted with the palm     x dead note     l hammered on
  b, h bend from a whole or half tone below    s slide from the note before    v, w vibrato (normal, wide)    f rise into    d dive
  o, u, e choir vowels     ! accent     ? soft     ~ ring past the length
"""
import re
from collections import namedtuple

import numpy as np
import scipy.signal

import drums
import guitar
import sampler
import voices
from dsp import (SR, add, compress, convolve, db, echo, eq, limit, loudness, minimum_phase, room, saturate, seconds, stereo, to_db, true_peak, width)
from dsp import fade as fade_edges
from sampler import NAMES, note_number

Event = namedtuple("Event", "time length pitch velocity flags name voice beat beats")
TAIL = 9.0
LEAD = 1.0  # loops are played with a run-in, so that a first note slightly before the beat lands at the end of the loop
SCALES = {
    "minor": (0, 2, 3, 5, 7, 8, 10), "harmonic": (0, 2, 3, 5, 7, 8, 11), "phrygian": (0, 1, 3, 5, 7, 8, 10),
    "dorian": (0, 2, 3, 5, 7, 9, 10), "major": (0, 2, 4, 5, 7, 9, 11), "lydian": (0, 2, 4, 6, 7, 9, 11), "mixolydian": (0, 2, 4, 5, 7, 9, 10),
    "phrygian_dominant": (0, 1, 4, 5, 7, 8, 10),
}
CHORDS = {
    "": (0, 4, 7), "m": (0, 3, 7), "5": (0, 7), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10), "maj7": (0, 4, 7, 11), "sus2": (0, 2, 7), "sus4": (0, 5, 7),
    "dim": (0, 3, 6), "add9": (0, 2, 4, 7), "m9": (0, 2, 3, 7, 10), "madd9": (0, 2, 3, 7), "6": (0, 4, 7, 9), "m6": (0, 3, 7, 9),
    "7sus4": (0, 5, 7, 10), "maj7#11": (0, 4, 6, 7, 11), "mmaj7": (0, 3, 7, 11), "dim7": (0, 3, 6, 9), "free": tuple(range(12)),
}


def parse_chord(text):
    match = re.fullmatch(r"([A-G][#b]?)([^/]*)(?:/([A-G][#b]?))?", text)
    root = note_number(match[1] + "0") % 12
    tones = {(root + step) % 12 for step in CHORDS[match[2]]}
    if match[3]:
        tones.add(note_number(match[3] + "0") % 12)
    return tones


# Third octave levels of a well balanced loud record, in dB.
BALANCE = {50: -2, 63: 0, 80: 0, 100: -1, 125: -2, 160: -3.2, 200: -4.5, 250: -5.5, 315: -6.7, 400: -8, 500: -9, 630: -10, 800: -11, 1000: -12,
           1250: -13, 1600: -14.2, 2000: -15.5, 2500: -17, 3150: -18.5, 4000: -20, 5000: -22, 6300: -24, 8000: -26.5, 10000: -29.5, 12500: -34}


def balance(x):
    """Difference to that record for every third octave."""
    f, power = scipy.signal.welch(x if x.ndim == 1 else x.mean(1), SR, nperseg=16384)
    level = {c: 10 * np.log10(power[(f >= c / 1.1225) & (f < c * 1.1225)].sum() + 1e-13) for c in BALANCE}
    middle = np.mean([level[c] - BALANCE[c] for c in BALANCE if 100 <= c <= 5000])
    return {c: level[c] - middle - BALANCE[c] for c in BALANCE}


def matching(x, strength, most=5.0):
    """Impulse response that moves the balance part of the way, in broad strokes."""
    off = balance(x)
    keys = list(off)
    values = np.array([np.clip(off[k], -14, 14) for k in keys])
    smooth = np.convolve(np.pad(values, 2, mode="edge"), [0.1, 0.23, 0.34, 0.23, 0.1], "valid")
    points = {k: float(np.clip(-strength * v, -most, most)) for k, v in zip(keys, smooth)}
    points[30], points[16000], points[20000] = 0.0, points[12500], points[12500]
    return minimum_phase(points)


class Part:
    def __init__(self, name, instrument, options):
        self.name, self.instrument, self.options, self.events = name, instrument, options, []


class Piece:
    """tempo in beats per minute, beats per bar, length in bars (a loop is exactly that long) or seconds."""

    def __init__(self, name, tempo, bars=None, *, beats=4, loop=True, length=None, target=-16.0, key=("E", "minor"), seed=1, swing=0.0):
        self.name, self.tempo, self.beats, self.loop, self.target, self.key, self.seed = name, tempo, beats, loop, target, key, seed
        self.beat = 60 / tempo
        self.bars = bars
        self.samples = seconds(length) if length else int(round(bars * beats * self.beat * SR))
        self.parts, self.chords, self.sections, self.sounds = {}, [], [], []
        self.swing = swing
        self.offset = 0.0  # seconds before beat 0, for pieces that begin with free time

    # Writing --------------------------------------------------------------------------------------------------------------------

    def part(self, name, instrument, **options):
        self.parts[name] = Part(name, instrument, options)
        return name

    def when(self, beat):
        whole, rest = divmod(beat, 0.5)
        if self.swing and whole % 2 == 1 and rest < 1e-6:
            beat += self.swing
        return self.offset + beat * self.beat

    def section(self, bar, title):
        self.sections.append((bar, title))

    def harmony(self, text, bar=0, each=None):
        """Chords, one per bar, or "Em:2 C:2" with lengths in beats."""
        at = bar * self.beats
        for token in text.replace("|", " ").split():
            chord, _, length = token.partition(":")
            length = float(length) if length else (each or self.beats)
            self.chords.append((at, at + length, parse_chord(chord), chord))
            at += length

    def play(self, name, text, bar=0, velocity=0.8, transpose=0, repeat=1, beat=0.0):
        """Writes notes into a part, beginning at a bar. Returns the bar after the last note."""
        part = self.parts[name]
        at = bar * self.beats + beat
        length = 1.0
        for _ in range(repeat):
            for token in text.split():
                if token == "|":
                    continue
                body, _, given = token.partition(":")
                if given:
                    length = eval(given, {"__builtins__": {}}) if "/" in given else float(given)
                if body != "r":
                    voice = 0
                    for item in body.split("+"):
                        match = re.fullmatch(r"([A-G][#b]?-?\d)([a-z!?~]*)", item)
                        if not match:
                            raise ValueError(f"{self.name}/{name}: {token}")
                        pitch, flags = note_number(match[1]) + transpose, match[2]
                        level = velocity * (1.18 if "!" in flags else 0.72 if "?" in flags else 1)
                        steps = (0, 7, 12) if "p" in flags else (0, 7) if "q" in flags else (0,)
                        for step in steps:
                            begin, end = self.when(at), self.when(at + length)
                            sound = end - begin + (1.2 if "~" in flags else 0)
                            part.events.append(Event(begin, sound, pitch + step, min(level, 1), flags, name, voice, at, length))
                            voice += 1
                at += length
        return at / self.beats

    def drum(self, name, pattern, bar=0, repeat=1, velocity=1.0):
        """Lines like "kick x...x..." for one bar each. Any number of steps. X accent, x normal, o soft, - very soft, digits 1 to 9."""
        part = self.parts[name]
        levels = {"X": 1.0, "x": 0.84, "o": 0.6, "-": 0.36} | {str(i): i / 9 for i in range(1, 10)}
        for turn in range(repeat):
            for line in pattern.strip().splitlines():
                drum, steps = line.split(None, 1)
                steps = steps.replace(" ", "").replace("|", "")
                for index, mark in enumerate(steps):
                    if mark != ".":
                        at = (bar + turn) * self.beats + index * self.beats / len(steps)
                        part.events.append(Event(self.when(at), 1, 0, levels[mark] * velocity, "", drum, 0, at, 0))

    def hit(self, name, drum, beat, velocity=0.9, pitch=0):
        self.parts[name].events.append(Event(self.when(beat), 1, note_number(pitch) if isinstance(pitch, str) else pitch, velocity, "", drum, 0, beat, 0))

    def sound(self, name, x, at, level=0.0, **options):
        """Places finished audio (not normalized) at a time in seconds."""
        self.sounds.append((name, x, at, level, options))

    # Rendering ------------------------------------------------------------------------------------------------------------------

    def _wrap(self, x, run_in=0):
        """Folds everything after the end back to the beginning, so that a loop has its own tails."""
        n = self.samples
        if not self.loop:
            return x[:n]
        out = np.zeros((n,) + x.shape[1:], np.float32)
        for begin in range(0, len(x), n):
            piece = x[begin:begin + n]
            out[:len(piece)] += piece
        return np.roll(out, -run_in, 0) if run_in else out

    def _process(self, x, action, lead=2.5):
        """Runs an effect with memory (or a nonlinear one) so that the loop point does not show."""
        if not self.loop:
            return action(x)
        n = min(seconds(lead), len(x))
        return action(np.concatenate([x[-n:], x, x[:n]]))[n:n + len(x)]

    def _reverb(self, x, name):
        response = room(name)
        if not self.loop:
            return convolve(np.concatenate([x, np.zeros((1, 2), np.float32)]), response)[:len(x)]
        return self._wrap(convolve(x, response, keep=False))

    def _render(self, part):
        shift = LEAD if self.loop else 0.0
        length = self.samples + seconds(TAIL + shift)
        options = dict(part.options)
        for used in ("level", "pan", "sends", "eq", "width", "echo", "squash_track", "automation"):
            options.pop(used, None)
        kind = part.instrument
        events = sorted(part.events, key=lambda e: (e.time, e.voice))
        seed = self.seed * 1000 + sum(map(ord, part.name))
        if kind in ("rhythm", "lead"):
            name = options.pop("strings", "guitar_green")
            render = guitar.rhythm if kind == "rhythm" else guitar.lead
            if self.loop:  # the amplifier hears the end of the loop before its beginning, and the beginning again after the end
                loop = self.samples / SR
                around = ([e._replace(time=e.time - loop) for e in events if e.time + e.length > loop - 3] + events +
                          [e._replace(time=e.time + loop) for e in events if e.time < 0.5])
                around = [e._replace(time=e.time + 3) for e in around if e.time + 3 >= 0]
                return render(around, name, self.samples + seconds(3.5), seed, **options)[seconds(3):][:self.samples]
            return render(events, name, length, seed, **options)
        events = [e._replace(time=e.time + shift) for e in events]
        if kind == "bass":
            return guitar.bass(events, length, seed, **options)
        if kind == "kit":
            return drums.kit(events, length, seed, **options)
        if kind == "ensemble":
            return drums.ensemble(events, length, seed)
        if kind == "choir":
            return voices.choir(events, length, seed, **options)
        if kind == "plucked":
            name = options.pop("strings")
            return guitar.strings(events, name, length, seed, **({"ring": True, "loose": 0.006} | options))
        return self._sustained(events, kind, length, seed, **options)

    def _sustained(self, events, name, length, seed, attack=0.02, release=0.25, early=0.0, sustain=True, short=None, legato=0.06, scoop=0.0):
        random = np.random.default_rng(seed)
        out = np.zeros((length, 2), np.float32)
        recent = []
        for e in events:
            use = name
            if short and e.length < short[1]:
                use = short[0]
            is_short = use != name
            duration = e.length + (0 if is_short else legato)
            curve = None
            if e.flags and set(e.flags) & set("bhsvwf"):
                curve = guitar.pitch_curve(seconds(duration + release) + 8, e.flags, 0, random)
            x = sampler.play(use, e.pitch, max(duration, 0.35 if is_short else 0.05), min(1, e.velocity * random.normal(1, 0.05)), random, recent,
                             curve=curve, attack=0 if is_short else attack, release=release, sustain=sustain and not is_short)
            at = seconds(e.time - (0 if is_short else early) + random.normal(0, 0.006))
            add(out, stereo(x), max(0, at))
        return out

    def stems(self, only=None):
        """Every part at its place in the mix, before the effects: name -> stereo."""
        result = {}
        for part in self.parts.values():
            if not part.events or (only and part.name not in only):
                continue
            o = part.options
            x = self._render(part)
            x = x if part.instrument in ("rhythm", "lead") and self.loop else self._wrap(x, seconds(LEAD) if self.loop else 0)
            if o.get("eq"):
                x = self._process(x, lambda y: eq(y, *o["eq"]))
            if o.get("squash_track"):
                x = self._process(x, lambda y: compress(y, *o["squash_track"]))
            x = stereo(x, o.get("pan", 0))
            if "width" in o:
                x = width(x, o["width"])
            x = x * db(o.get("level", -20) - loudness(x))
            if o.get("automation"):  # [(bar, dB)], straight lines between
                bars, levels = zip(*o["automation"])
                x = x * db(np.interp(np.arange(len(x)) / SR, [self.when(b * self.beats) for b in bars], levels))[:, None].astype(np.float32)
            result[part.name] = x
        for index, (name, x, at, level, o) in enumerate(self.sounds):
            if only and name not in only:
                continue
            y = np.zeros((self.samples + seconds(TAIL) + (len(x) if self.loop else 0), 2), np.float32)
            begin = seconds(at)
            add(y, stereo(x, o.get("pan", 0)), begin, db(level))
            result[f"{name}#{index}"] = self._wrap(y)
        return result

    def mix(self, stems):
        dry = np.zeros((self.samples, 2), np.float32)
        sends = {}
        for name, x in stems.items():
            o = self.sounds[int(name.split("#")[1])][4] if "#" in name else self.parts[name].options
            dry += x * db(o.get("dry", 0))
            if o.get("echo"):
                beats, level = o["echo"]
                wet = echo(x, beats * self.beat)
                dry += (self._wrap(np.concatenate([wet, np.zeros((max(0, self.samples - len(wet)), 2), np.float32)])) if self.loop
                        else wet[:self.samples]) * db(level)
            for place, level in o.get("sends", {}).items():
                sends.setdefault(place, np.zeros((self.samples, 2), np.float32))
                sends[place] += x * db(level)
        for place, x in sends.items():
            dry += self._reverb(x, place)
        return dry

    def finish(self, *, match=0.3, glue=(-19.0, 1.8), drive=1.0, before=None, fade=None, target_from=0.0, only=None):
        """The whole way from the parts to the finished track. match pulls the balance of the spectrum toward a typical record."""
        x = self.mix(self.stems(only))
        if before:
            x = before(x)
        part = lambda y: y[seconds(target_from):]
        if match:
            correction = matching(part(x), match)
            x = self._process(x, lambda y: convolve(y, correction))
        x = x * db(self.target - loudness(part(x)))

        def chain(y):
            y = compress(eq(y, ("hp", 28)), glue[0], glue[1], 0.025, 0.2)
            return saturate(y, drive, oversample=2)
        x = self._process(x, chain)
        for _ in range(5):
            x = x * db(self.target - loudness(part(x)))
            x = self._process(x, lambda y: limit(y, -1.7))
            if abs(loudness(part(x)) - self.target) < 0.1:
                break
        if self.loop:
            return x - x.mean(0)
        return fade_edges(x, 0.002, fade if fade is not None else 0.25)

    # Checking -------------------------------------------------------------------------------------------------------------------

    def check(self, exact=False):
        """Notes that do not belong: outside the chord for long, or a semitone against another held note."""
        root = NAMES[self.key[0][0].lower()] + {"#": 1, "b": -1}.get(self.key[0][1:], 0)
        scale = {(root + step) % 12 for step in SCALES[self.key[1]]}
        events = [e for p in self.parts.values() if p.instrument not in ("kit", "ensemble") for e in p.events if e.pitch and "x" not in e.flags]
        problems = []
        for e in events:
            under = [(c, name) for begin, end, c, name in self.chords for overlap in [min(end, e.beat + e.beats) - max(begin, e.beat)] if overlap > 0.02]
            if not under:
                problems.append(f"no chord at beat {e.beat}")
                continue
            for tones, name in under[:1]:
                if e.pitch % 12 not in tones and (e.beats > 1.01 or (e.pitch % 12 not in scale and e.beats > 0.51)):
                    problems.append(f"bar {e.beat / self.beats:.2f} {e.name}: {_spell(e.pitch)} for {e.beats:g} beats over {name}")
        held = sorted((e for e in events if e.beats >= 0.5 and "m" not in e.flags), key=lambda e: e.beat)
        for i, a in enumerate(held):
            for b in held[i + 1:]:
                if b.beat >= a.beat + a.beats - 0.02:
                    break
                overlap = min(a.beat + a.beats, b.beat + b.beats) - b.beat
                if overlap >= 0.95 and abs(a.pitch - b.pitch) in (1, 13, 25) and a.name != b.name:
                    problems.append(f"bar {b.beat / self.beats:.2f}: {a.name} {_spell(a.pitch)} rubs with {b.name} {_spell(b.pitch)} for {overlap:g} beats")
        return problems


def _spell(pitch):
    return ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"][pitch % 12] + str(pitch // 12 - 1)


__all__ = ["Piece", "Event", "to_db", "true_peak"]
