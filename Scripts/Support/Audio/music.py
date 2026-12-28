"""The music of the prologue. Every function writes and renders one original piece and returns (piece, audio).

The main motif is "the broken chain": notes linked in small steps that wind around each other, then a leap upward as the link breaks.
It appears in title (alone), descent (never finished), alone (falls instead of leaping), transformation and champion (twin guitars),
escape and viewer (quoted), dawn, camp (6/8, gentle) and victory.

Run: python -I -B music.py [name ...]
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import guitar
import synth
from dsp import ROOT, SR, db, eq, fade, loudness, save, seconds, stereo, sweep, to_db, true_peak
from sampler import note_number
from score import CHORDS, Piece, parse_chord

OUT = ROOT / "Assets" / "Audio" / "Music"

# The broken chain, eight bars: the chain winds, breaks (up a fifth), winds again, breaks higher (to the octave).
CHAIN_A = "E4:1.5 F#4:.5 G4:1 F#4 | E4 B4v:3 | C5:1.5 B4:.5 A4:1 G4 | F#4v:4"
CHAIN_B = "E4:1.5 F#4:.5 G4:1 A4 | B4 E5v:3 | D5:1.5 C5:.5 B4:1 A4 | B4v:4"
CHAIN = CHAIN_A + " | " + CHAIN_B
CHAIN_THIRD = ("G4:1.5 A4:.5 B4:1 A4 | G4 D5v:3 | E5:1.5 D5:.5 C5:1 B4 | A4v:4 | "
               "G4:1.5 A4:.5 B4:1 C5 | D5 G5v:3 | F#5:1.5 E5:.5 D5:1 C5 | D#5v:4")
CHAIN_CHORDS = "Em G C D Em C D B"
CHAIN_PADS = "Em G C D Em G:1 C:3 D B"  # held chords step aside for the melody in the sixth bar
CHAIN_HORN = "G4:1.5 A4:.5 B4:2 | G4:1 D5:3 | E5:1.5 D5:.5 C5:1 B4 | A4:4 | G4:1.5 A4:.5 B4:2 | D5:1 G5:3 | F#5:1.5 E5:.5 D5:1 C5 | D#5:4"
# Its answer, eight bars: free, high and singing.
FREE = ("G5:1.5 F#5:.5 E5v:2 | D5:1.5 E5:.5 F#5v:2 | G5:1 F#5 E5 B4 | D5v:3 B4:1 | "
        "C5:1.5 D5:.5 E5v:2 | D5:1.5 C5:.5 B4v:2 | A4:1 B4 C5 A4 | B4v:2 D#5v:2")
FREE_THIRD = ("E5:1.5 D5:.5 C5v:2 | A4:1.5 C5:.5 D5v:2 | E5:1 D5 B4 G4 | B4v:3 G4:1 | "
              "A4:1.5 B4:.5 C5v:2 | B4:1.5 A4:.5 G4v:2 | E4:1 G4 A4 E4 | F#4v:2 B4v:2")
FREE_CHORDS = "C D Em G Am G Am B"

SHAPES = {  # chords as they lie on a guitar
    "Em": "E2 B2 E3 G3 B3 E4", "G": "G2 B2 D3 G3 B3 G4", "C": "C3 E3 G3 C4 E4 G4", "D": "D3 A3 D4 F#4 A4 D4", "Am": "A2 E3 A3 C4 E4 A4",
    "B": "B2 F#3 B3 D#4 F#4 B4", "Bm": "B2 F#3 B3 D4 F#4 B4", "D/F#": "F#2 A2 D3 A3 D4 F#4", "G/B": "B2 D3 G3 B3 D4 G4", "A": "A2 E3 A3 C#4 E4 A4",
    "Em7": "E2 B2 D3 G3 B3 E4", "Cmaj7": "C3 E3 G3 B3 E4 G4", "Am7": "A2 E3 G3 C4 E4 G4", "Dsus4": "D3 A3 D4 G4 A4 D4", "Em/B": "B2 E3 G3 B3 E4 G4",
    "Dm": "D3 A3 D4 F4 A4 D4", "Dmadd9": "D3 A3 E4 F4 A4 E4", "Bbmaj7": "Bb2 F3 A3 D4 F4 A4", "Gm6": "G2 D3 Bb3 E4 G4 D4", "A7": "A2 E3 G3 C#4 E4 A4",
    "Gm": "G2 D3 G3 Bb3 D4 G4", "Bb": "Bb2 F3 Bb3 D4 F4 Bb4", "F": "F2 C3 F3 A3 C4 F4", "Eb": "Eb3 Bb3 Eb4 G4 Bb4 Eb4", "Am/C": "C3 E3 A3 C4 E4 A4",
}


def picked(chords, pattern, length, top=""):
    """Broken chords for a guitar: every chord with the same order of strings."""
    out = []
    for chord in chords.split():
        notes = SHAPES[chord].split()
        out.append(" ".join(f"{notes[int(i)]}{top}:{length}" if i != "-" else f"r:{length}" for i in pattern))
    return " | ".join(out)


def pad(piece, part, chords, bar=0, low=48, high=72, count=3, velocity=0.7, flags=""):
    """Held chords in close position; every voice moves as little as possible."""
    names = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
    before, text = None, []
    for token in chords.replace("|", " ").split():
        chord, _, length = token.partition(":")
        tones = parse_chord(chord)
        pool = [n for n in range(low, high + 1) if n % 12 in tones]
        choices = []
        for start in range(len(pool)):
            pick = pool[start:start + count]
            if len(pick) == count:
                choices.append(pick)
                if start + count < len(pool):  # open position
                    choices.append(pick[:-1] + [pool[start + count]])
        middle = (low + high) / 2 * count
        need = min(len(tones), count)
        choices = [c for c in choices if len({n % 12 for n in c}) >= need] or choices
        cost = (lambda c: abs(sum(c) - middle)) if before is None else (lambda c: sum(abs(a - b) for a, b in zip(c, before)) + 0.05 * abs(sum(c) - middle))
        before = min(choices, key=cost)
        text.append("+".join(f"{names[n % 12]}{n // 12 - 1}{flags}" for n in before) + f":{length or piece.beats}")
    piece.play(part, " ".join(text), bar, velocity)


def roots(chords, octave, rhythm):
    """The root (or the note after the slash) of every chord, in a rhythm such as "x:1.5 x:.5 x:2"."""
    out = []
    for token in chords.replace("|", " ").split():
        chord, _, _length = token.partition(":")
        note = chord.split("/")[1] if "/" in chord else chord[:2] if len(chord) > 1 and chord[1] in "#b" else chord[0]
        out.append(rhythm.replace("x", f"{note}{octave}"))
    return " | ".join(out)


def low(text):
    """The bass doubles a guitar riff an octave lower, without the chords."""
    out = []
    for token in text.split():
        body, sep, length = token.partition(":")
        if body not in ("|", "r"):
            letters = body.rstrip("abcdefghijklmnopqrstuvwxyz!?~")
            body = letters[:-1] + str(int(letters[-1]) - 1) + ("m" if "m" in body[len(letters):] else "")
        out.append(body + sep + length)
    return " ".join(out)


def rows(**lines):
    return "\n".join(f"{name} {steps}" for name, steps in lines.items())


def band(piece, *, guitars=-20.0, drums=-16.2, bass=-18.0, leads=-19.0, kit=None, amp=None):
    kit, amp = kit or {}, amp or {}
    piece.part("left", "rhythm", strings="guitar_green", pan=-0.92, level=guitars, eq=(("pk", 750, -2.5, 0.8),), sends={"room": -17}, **amp)
    piece.part("right", "rhythm", strings="guitar_black", pan=0.92, level=guitars, eq=(("pk", 750, -2.5, 0.8),), sends={"room": -17}, **amp)
    piece.part("lead", "lead", strings="guitar_green", pan=-0.22, level=leads, sends={"plate": -13}, echo=(0.75, -17))
    piece.part("twin", "lead", strings="guitar_black", pan=0.30, level=leads - 1, sends={"plate": -13}, echo=(1.0, -17))
    piece.part("bass", "bass", level=bass)
    piece.part("drums", "kit", level=drums, sends={"studio": -17}, **kit)


def both(piece, riff, bar, repeat=1, velocity=0.85):
    for name in ("left", "right"):
        piece.play(name, riff, bar, velocity, repeat=repeat)
    return piece.play("bass", low(riff), bar, velocity, repeat=repeat)


def orchestra(piece, *, choir=-22.0, horn=-22.0, low_strings=-22.0, violins=-25.0, trombone=-24.0, big=-19.0, place="hall", wet=-5.0, vowel="ah"):
    piece.part("choir", "choir", level=choir, vowel=vowel, sends={place: wet + 3}, voice=0.5)
    piece.part("horn", "horn", level=horn, attack=0.03, release=0.3, early=0.05, sends={place: wet}, pan=-0.25)
    piece.part("trombone", "trombone", level=trombone, attack=0.02, release=0.25, early=0.04, sends={place: wet}, pan=0.3)
    piece.part("cello", "cello", level=low_strings, attack=0.08, release=0.4, early=0.07, sends={place: wet}, pan=0.25)
    piece.part("contrabass", "contrabass", level=low_strings - 1, attack=0.08, release=0.4, early=0.08, sends={place: wet - 3}, pan=0.1)
    piece.part("viola", "viola", level=low_strings - 2, attack=0.10, release=0.4, early=0.08, sends={place: wet}, pan=0.1)
    piece.part("violins", "violins", level=violins, attack=0.10, release=0.4, early=0.08, sends={place: wet}, pan=-0.3)
    piece.part("big", "ensemble", level=big, sends={place: wet - 1})


# Pieces -------------------------------------------------------------------------------------------------------------------------

def title():
    p = Piece("title", 72, 32, key=("E", "minor"), seed=11, target=-17)
    p.part("nylon", "plucked", strings="classical", level=-20, eq=(("hp", 70), ("pk", 220, -2, 0.8), ("hs", 5000, 2)), sends={"hall": -7}, pan=-0.12)
    p.part("steel", "plucked", strings="archtop", level=-24, eq=(("hp", 90), ("pk", 3000, 2, 0.7)), sends={"hall": -6}, pan=0.35, echo=(1.5, -13))
    p.part("lead", "lead", strings="guitar_green", level=-19.5, pan=0.05, gain=31, sends={"hall": -6}, echo=(1.5, -12))
    orchestra(p, choir=-22, horn=-21, low_strings=-23, violins=-26, big=-19, wet=-2)
    for name in ("choir", "cello", "contrabass", "horn", "big"):  # they step out of the dark one after another
        p.parts[name].options["automation"] = [(8, -9), (13, -2), (16, 0)]
    first, second = "Em G C D Em C D B", FREE_CHORDS
    chords = " ".join([first, first, second, "Em C D B", "Em C Am Bm"])
    p.harmony(chords)
    p.section(0, "motif, guitar alone")
    # The guitar plays melody and bass on its own, as one person by a fire would.
    p.play("nylon", CHAIN.replace("v", ""), 0, 0.85)
    p.play("nylon", "E2~:2 B2~ | G2~ D3~ | C3~ E3~ | D3~ A3~ | E2~ B2~ | C3~ G3~ | D3~ A3~ | B2~ F#3~", 0, 0.5)
    p.play("nylon", "r:1 B2+E3:1 r B2+E3 | r D3+G3 r D3+G3 | r G3 r E3+G3 | r A3+D4 r A3 | r B2+E3 r B2+E3 | r G3+C4 r G3+C4 | r A3+D4 r D3 | r F#3+B3 r D#3+F#3", 0, 0.34)
    pad(p, "contrabass", first, 0, 28, 43, 1, 0.45)
    p.section(8, "choir, horn, first drums")
    p.play("nylon", picked(first, "02345432", 0.5), 8, 0.55)
    p.play("steel", CHAIN.replace("v", ""), 8, 0.8)
    pad(p, "choir", first, 8, 40, 57, 3, 0.7, "o")
    p.play("horn", "r:4 | r:4 | E3:2 G3 | F#3:4 | r:4 | G3:2 C4 | A3:3 D4:1 | B3:4", 8, 0.55)
    pad(p, "cello", first, 8, 40, 55, 1, 0.55)
    pad(p, "contrabass", first, 8, 28, 43, 1, 0.6)
    p.drum("big", rows(war_tom="7......3 7...3.5."), 8, 7)
    p.drum("big", rows(war_tom="7...5... 7.5.6.7.", war_tom_high="........ ..5.6.77"), 15)
    p.section(16, "the lead guitar sings")
    p.play("nylon", picked(second, "02345432", 0.5), 16, 0.6)
    p.play("lead", FREE.replace("G5:1.5", "G5f:1.5", 1), 16, 0.85)
    p.play("horn", "E4:4 | F#4 | G4 | D4 | E4 | D4 | C4 | D#4", 16, 0.6)
    pad(p, "choir", second, 16, 45, 67, 4, 0.75)
    pad(p, "cello", second, 16, 40, 57, 2, 0.6)
    pad(p, "viola", second, 16, 52, 67, 2, 0.55)
    pad(p, "contrabass", second, 16, 28, 43, 1, 0.65)
    p.drum("big", rows(war_tom="8..5..5. 8..5..6.", war_tom_high="....6... ....6.4."), 16, 7)
    p.drum("big", rows(war_tom="8..5..5. 8.6.7.8.", war_tom_high="....6... 6.6.7.88"), 23)
    p.hit("big", "bass_drum", 64, 0.85)
    p.hit("big", "cymbal_swell", 64, 0.5)
    p.section(24, "motif in full, still without the band")
    last = "Em C D B"
    p.play("nylon", picked(last, "02345432", 0.5), 24, 0.65)
    p.play("lead", CHAIN_B, 24, 0.9)
    p.play("violins", CHAIN_B.replace("v", ""), 24, 0.6, transpose=12)
    p.play("horn", "G3:1.5 A3:.5 B3:2 | D4:1 G4:3 | F#4:1.5 E4:.5 D4:1 C4 | D#4:4", 24, 0.75)
    pad(p, "choir", "Em G:1 C:3 D B", 24, 47, 71, 4, 0.9)
    pad(p, "cello", last, 24, 40, 57, 2, 0.75)
    pad(p, "contrabass", last, 24, 28, 43, 1, 0.75)
    p.drum("big", rows(war_tom="9..6..6. 9..6.77.", war_tom_high="....7... ....7.7.", bass_drum="9....... 6......."), 24, 3)
    p.drum("big", rows(war_tom="9..6..6. 9.7.8.99", bass_drum="9....... ........"), 27)
    p.hit("big", "cymbal_swell", 96, 0.6)
    p.hit("big", "gong", 112, 0.35)
    p.section(28, "back to one guitar")
    p.play("nylon", picked("Em C Am Bm", "02345432", 0.5), 28, 0.55)
    p.play("steel", "r:1 B4:1 G4 F#4 | E4:4 | r:1 C5 B4 A4 | F#4:4", 28, 0.6)
    pad(p, "choir", "Em C Am Bm", 28, 40, 57, 3, 0.45, "o")
    pad(p, "contrabass", "Em C Am Bm", 28, 28, 43, 1, 0.5)
    p.hit("big", "bass_drum", 112, 0.7)
    return p, dict(match=0.35)


def fall():
    p = Piece("fall", 60, loop=False, length=60.0, key=("D", "phrygian"), seed=12, target=-17)
    orchestra(p, choir=-19.5, horn=-22, trombone=-20.5, low_strings=-21, violins=-25, big=-18, wet=0, place="temple")
    p.part("tuba", "tuba", level=-21, attack=0.04, release=0.3, early=0.05, sends={"temple": -2})
    p.part("strings", "violins_trem", level=-26, attack=0.4, release=0.8, sends={"temple": -1}, pan=-0.3)
    p.part("bell", "bell", level=-21, attack=0, release=4, sustain=False, sends={"temple": -3}, pan=0.3)
    chords = "Dm Dm Eb Dm Bb Gm A A Dm Eb Gm A Dm"
    p.harmony(chords + " Dm Dm")
    p.section(0, "bell and drone")
    for bar, note in ((0, "D4"), (2, "Eb4"), (4, "D4"), (6, "E4"), (8, "D4"), (10, "D4"), (12, "D4")):
        p.play("bell", f"{note}:4", bar, 0.9 if bar else 1.0)
    pad(p, "contrabass", chords, 0, 28, 41, 1, 0.8)
    pad(p, "cello", chords, 0, 38, 53, 2, 0.7)
    p.play("tuba", "D2:4 | D2 | Eb2 | D2 | Bb1 | G1 | A1 | A1 | D2 | Eb2 | G1 | A1 | D2:5", 0, 0.75)
    p.section(2, "low brass, men's choir")
    pad(p, "trombone", "Eb Dm Bb Gm A A Dm Eb Gm A Dm:5", 2, 46, 62, 3, 0.75)
    pad(p, "choir", "Eb Dm Bb Gm A A", 2, 43, 58, 3, 0.8, "o")
    p.section(4, "lament of the choir")
    p.play("choir", "D5:2 F5 | D5:3 Bb4:1 | C#5:2 E5 | A4:4", 4, 0.75)
    p.play("strings", "D5+F5:4 | D5+G5 | C#5+E5 | C#5+A5", 4, 0.6)
    p.section(8, "everything burns")
    p.play("choir", "A5:2 F5 | G5:2 Eb5 | D5:1.5 Eb5:.5 F5:1 G5 | E5:4 | D5:5", 8, 0.95)
    pad(p, "choir", "Dm Eb Gm A Dm:5", 8, 45, 67, 4, 0.95)
    p.play("strings", "A5+D5:4 | G5+Eb5 | G5+D5 | A5+E5 | F5+D5:5", 8, 0.8)
    p.play("horn", "D4:1.5 E4:.5 F4:1 E4 | Eb4 G4:3 | Bb4:1.5 A4:.5 G4:1 F4 | E4:4 | D4:5", 8, 0.95)
    pad(p, "viola", "Dm Eb Gm A Dm:5", 8, 52, 67, 2, 0.8)
    for beat, level in ((0, 0.6), (8, 0.75), (16, 0.8), (24, 0.8), (32, 1.0), (36, 0.85), (40, 0.9), (44, 0.95), (48, 1.0)):
        p.hit("big", "bass_drum", beat, level)
        if beat >= 8:
            p.hit("big", "timpani", beat, level * 0.9, {36: "Eb2", 40: "G2", 44: "A2", 24: "A2"}.get(beat, "D2"))
    p.drum("big", rows(war_tom="........ ....5.6."), 5)
    p.drum("big", rows(war_tom="6..3..4. 6..4.56.", war_tom_high="........ ....4.5."), 6)
    p.drum("big", rows(war_tom="7..4..5. 7.6.7.89", war_tom_high="....5... 5.6.7.88"), 7)
    p.drum("big", rows(war_tom="9..6..6. 9..6..7.", war_tom_high="....7... ....7.7."), 8, 3)
    p.drum("big", rows(war_tom="9..6..6. 9.7.8.99", war_tom_high="....7... 6.7.8.99"), 11)
    p.hit("big", "gong", 0, 0.45)
    p.hit("big", "gong", 32, 0.7)
    p.hit("big", "gong", 48, 0.95)
    p.hit("big", "cymbal_swell", 32, 0.8)
    p.hit("big", "cymbal_swell", 48, 0.8)
    p.hit("big", "clash", 32, 0.7)
    p.section(12, "last stroke, long tail")
    fire = synth.rumble(seconds(60), 4)
    p.sound("rumble", stereo(fire) * db(-34), 0)
    return p, dict(match=0.45, fade=6.0)


def descent():
    p = Piece("descent", 63, 28, key=("D", "minor"), seed=13, target=-18)
    p.part("steel", "plucked", strings="archtop", level=-20, eq=(("hp", 90), ("pk", 2800, 2, 0.7)), sends={"temple": -5}, pan=-0.2, echo=(1.5, -9))
    p.part("nylon", "plucked", strings="classical", level=-24, sends={"temple": -4}, pan=0.4)
    p.part("vibes", "vibes_bowed", level=-28, attack=0.8, release=2.0, sends={"temple": -1}, pan=0.35)
    p.part("chime", "chime", level=-29, attack=0, release=3, sustain=False, sends={"temple": -2}, pan=-0.45)
    orchestra(p, choir=-25, low_strings=-19.5, violins=-29, big=-22, wet=0, place="temple", vowel="oo")
    a = "Dmadd9 Dmadd9 Bbmaj7 Bbmaj7 Gm6 Gm6 A7 A7"
    b = "Dm Bb Gm A Dm F Gm A"
    c = "Bb Gm Eb A Dm Bb Gm A"
    d = "Dmadd9 Bbmaj7 Gm6 A7"
    p.harmony(" ".join([a, b, c, d]))
    p.section(0, "guitar in the dark")
    figures = {
        "Dmadd9": "D3~:.5 A3~ E4~ F4~:2.5", "Bbmaj7": "Bb2~:.5 F3~ A3~ D4~:2.5", "Gm6": "G2~:.5 D3~ Bb3~ E4~:2.5", "A7": "A2~:.5 E3~ G3~ C#4~:2.5",
        "Dmadd9'": "r:1 A4~:.5 F4~ E4~:2", "Bbmaj7'": "r:1 F4~:.5 D4~ A3~:2", "Gm6'": "r:1 G4~:.5 E4~ D4~:2", "A7'": "r:1 E4~:.5 C#4~ A3~:2",
    }
    p.play("steel", " | ".join(figures[x] for x in ("Dmadd9", "Dmadd9'", "Bbmaj7", "Bbmaj7'", "Gm6", "Gm6'", "A7", "A7'")), 0, 0.65)
    pad(p, "contrabass", a.replace("Dmadd9", "Dm").replace("Bbmaj7", "Bb").replace("Gm6", "Gm").replace("A7", "A"), 0, 28, 40, 1, 0.6)
    p.play("vibes", "r:8 | F5:8 | E5:8 | r:8", 0, 0.5)
    p.section(8, "the motif is remembered, but never finished")
    p.play("steel", "D4:1.5 E4:.5 F4:1 E4 | D4:4 | r:1 D4 Bb3 D4 | C#4:4 | D4:1.5 E4:.5 F4:1 G4 | A4:4 | Bb4:1.5 A4:.5 G4:1 F4 | E4:4", 8, 0.7)
    p.play("nylon", picked("Dm Bb Gm A Dm F Gm A", "0-2-3-2-", 0.5, "~"), 8, 0.45)
    p.play("cello", "A3:4 | F3 | G3 | E3 | F3 | C4:3 A3:1 | Bb3:4 | A3", 8, 0.65)
    pad(p, "contrabass", b, 8, 28, 40, 1, 0.65)
    pad(p, "viola", b, 8, 50, 64, 2, 0.45)
    p.section(16, "voices far away")
    pad(p, "choir", c, 16, 50, 70, 3, 0.8, "u")
    pad(p, "cello", c, 16, 40, 55, 2, 0.6)
    pad(p, "contrabass", c, 16, 28, 41, 1, 0.7)
    p.play("steel", "r:2 D4~:.5 F4~ Bb4~:1 | r:2 D4~:.5 G4~ Bb4~:1 | r:2 Eb4~:.5 G4~ Bb4~:1 | r:2 C#4~:.5 E4~ A4~:1 | "
                    "D4:1.5 E4:.5 F4:1 D4 | D4:4 | r:2 D4~:.5 G4~ Bb4~:1 | r:2 C#4~:.5 E4~ A4~:1", 16, 0.65)
    p.play("chime", "D5:4 | r | G5 | r | A5 | r | D5 | r", 16, 0.55)
    p.play("violins", "D5:8 | Eb5:4 | E5:4 | F5:8 | G5:4 | E5:4", 16, 0.4)
    p.section(24, "emptiness")
    p.play("steel", " | ".join(figures[x] for x in ("Dmadd9'", "Bbmaj7", "Gm6'", "A7")), 24, 0.6)
    pad(p, "contrabass", "Dm Bb Gm A", 24, 28, 40, 1, 0.6)
    p.play("vibes", "A4:4 | r | E5:4 | r", 24, 0.5)
    pad(p, "choir", "Gm A", 26, 50, 65, 2, 0.45, "u")
    for bar in range(0, 28, 2):
        p.hit("big", "bass_drum", bar * 4, 0.42 if bar < 8 else 0.55)
        p.hit("big", "war_tom", bar * 4 + 6.5, 0.28)
        p.hit("big", "war_tom", bar * 4 + 7, 0.34)
    p.hit("big", "gong", 64, 0.3)
    p.hit("big", "cymbal_swell", 64, 0.25)
    air = synth.wind(p.samples, 21, 120, 420, 0.06, howl=0.5)
    p.sound("air", stereo(air) * db(-34), 0)
    return p, dict(match=0.25)


def first_blood():
    p = Piece("first_blood", 126, 36, key=("D", "phrygian"), seed=14, target=-16)
    for name, strings, level, pan in (("low", "cello_short", -18.5, 0.25), ("lower", "contrabass_short", -20, 0.05), ("mid", "viola_short", -23, -0.2)):
        p.part(name, strings, level=level, pan=pan, attack=0, release=0.12, sustain=False, sends={"studio": -9, "hall": -14})
    p.part("strings", "violins_trem", level=-24, attack=0.15, release=0.4, sends={"hall": -6}, pan=-0.35)
    p.part("stabs", "trombone_short", level=-22, attack=0, release=0.2, sustain=False, sends={"hall": -7}, pan=0.3)
    orchestra(p, choir=-24, horn=-22, trombone=-22, low_strings=-22, big=-15.5, wet=-7)
    p.part("clock", "kit", level=-29, sends={"studio": -8})
    pulse = "D2!:.5 D2 D2 Eb2! D2 D2 F2! Eb2 | D2! D2 D2 Eb2! D2 D2 C2! Eb2"
    fifth = "Bb1!:.5 Bb1 Bb1 D2! Bb1 Bb1 F2! D2 | A1! A1 A1 C#2! A1 A1 E2! C#2"

    def ostinato(bar, text, repeat=1, middle=False, velocity=0.75):
        p.play("low", text, bar, velocity, repeat=repeat, transpose=12)
        p.play("lower", text, bar, velocity, repeat=repeat)
        if middle:
            p.play("mid", text, bar, velocity * 0.9, repeat=repeat, transpose=24)

    toms = lambda *bars: [p.drum("big", b[1], b[0], b[2] if len(b) > 2 else 1) for b in bars]
    main = rows(war_tom="9..5..9...7.5...", war_tom_high="....7.......7.7.", bass_drum="9...............")
    fill = rows(war_tom="9..5..9...7.7.9.", war_stick="........7.7.8899", war_tom_high="....7...7.8.8.9.")
    p.harmony("Dm Dm " * 4 + "Dm Dm Bb A " * 2 + "Gm Gm Dm Dm Bb Bb A A " + "Dm Dm Bb A " * 2 + "Dm Dm Dm A")
    p.section(0, "ostinato and toms")
    ostinato(0, pulse, 4)
    toms((0, main, 3), (3, fill), (4, main, 3), (7, fill))
    p.play("strings", "A4:8 | Bb4:4 | A4:4", 4, 0.5)
    p.section(8, "low brass closes in")
    ostinato(8, pulse + " | " + fifth, 2, True)
    p.play("trombone", "D3:3 Eb3:1 | D3:4 | F3:3 D3:1 | E3:4 | F3:3 G3:1 | F3:3 D3:1 | Bb3:4 | A3:4", 8, 0.8)
    p.play("horn", "r:4 | r | r | r | A3:3 Bb3:1 | A3:4 | D4:4 | C#4:4", 8, 0.8)
    toms((8, main, 3), (11, fill), (12, main, 3), (15, fill))
    p.section(16, "fear climbs")
    ostinato(16, "G1!:.5 G1 G1 Bb1! G1 G1 D2! Bb1", 2, True)
    ostinato(18, pulse, 1, True)
    ostinato(20, "Bb1!:.5 Bb1 Bb1 D2! Bb1 Bb1 F2! D2", 2, True)
    ostinato(22, "A1!:.5 A1 A1 C#2! A1 A1 E2! C#2", 1, True)
    ostinato(23, "A1!:.25 A1 A1 A1 A1! A1 A1 A1 A1! A1 A1 A1 A1! A1 C#2 E2", 1, True, 0.85)
    p.play("strings", "D5+G4:8 | D5+A4:4 | F5+D5:4 | F5+Bb4:4 | Bb5+D5:4 | A5+C#5:4 | A5+E5:4", 16, 0.8)
    pad(p, "choir", "Gm:8 Dm:8 Bb:8 A:8", 16, 50, 69, 3, 0.75)
    p.play("stabs", ("G2+D3+G3:.5 r:2.5 G2+D3+G3:.5 r | " * 2) + ("D3+A3+D4:.5 r:2.5 A2+D3+A3:.5 r | " * 2) +
           ("Bb2+F3+Bb3:.5 r:2.5 Bb2+F3+Bb3:.5 r | " * 2) + "A2+E3+A3:.5 r:2.5 A2+E3+A3:.5 r | A2+E3+A3:.5 r A2+E3+A3 r A2+E3+A3 r A2+E3+A3 A2+E3+A3", 16, 0.85)
    toms((16, main, 3), (19, fill), (20, main, 3), (23, rows(war_tom="9.7.9.7.9.7.9999", war_stick="7777777788889999", bass_drum="9.......9.......")))
    p.section(24, "blow against blow")
    ostinato(24, pulse + " | " + fifth, 2, True, 0.85)
    p.play("horn", "D4:1.5 Eb4:.5 F4:2 | D4:4 | F4:1.5 Eb4:.5 D4:2 | C#4:4 | D4:1.5 Eb4:.5 F4:1 G4 | A4:4 | Bb4:2 F4 | E4:4", 24, 0.95)
    pad(p, "trombone", "Dm Dm Bb A Dm Dm Bb A", 24, 45, 62, 3, 0.8)
    p.play("strings", "A5:8 | F5:4 | E5 | A5:8 | Bb5:4 | A5", 24, 0.8)
    toms((24, main, 3), (27, fill), (28, main, 3), (31, fill))
    p.hit("big", "clash", 96, 0.7)
    p.section(32, "one breath: only the heart and the drums")
    p.play("lower", "D2!:.5 r r r r r r r | D2! r r r r r r r | D2! r r r D2 r r r | A1!:.5 A1 A1 A1 A1 A1 A1 A1", 32, 0.7)
    p.play("low", "r:12 | A2:.5 A2 A2 A2 A2 A2 A2 A2", 32, 0.7)
    p.drum("big", rows(war_tom="7.........4.4..."), 32, 3)
    p.drum("big", rows(war_tom="7.4.6.4.7.6.7.8.", war_stick="....5.5.6.6.7788"), 35)
    for beat in range(128, 144, 2):
        p.sound("heart", synth.heartbeat() * db(-9), p.when(beat))
    p.drum("clock", rows(hat="x.-.o.-.x.-.o.-."), 0, 32)
    return p, dict(match=0.4)


def alone():
    p = Piece("alone", 60, 16, key=("E", "minor"), seed=15, target=-18.5)
    p.part("violin", "violin_solo", level=-20, attack=0.12, release=0.7, early=0.06, sends={"temple": -3}, eq=(("hs", 4500, -3),))
    p.part("nylon", "plucked", strings="classical", level=-27, sends={"temple": -3}, pan=-0.35)
    p.part("glass", "glass", level=-33, attack=1.5, release=2.5, sends={"temple": 0}, pan=0.4)
    orchestra(p, choir=-29, low_strings=-22, big=-28, wet=0, place="temple", vowel="oo")
    chords = "Em Em Am Am Em Em C B Em Em Am F#dim C C B B"
    p.harmony(chords.replace("F#dim", "Am6"))
    p.section(0, "a thin melody over a drone")
    # The chain winds, but the leap falls.
    p.play("violin", "B4:1.5 C5:.5 B4:2 | G4:1 F#4 E4:2 | r:1 C5:1.5 B4:.5 A4:1 | E4:4 | E5:1.5 F#5:.5 G5:1 F#5 | E5:1 B4:3 | C5:1.5 B4:.5 G4:2 | F#4:4", 0, 0.42)
    p.section(8, "remembering the others")
    p.play("violin", "E5:1.5 F#5:.5 G5:1 F#5 | E5:1 B5:3 | A5:1.5 G5:.5 E5:2 | F#5:1 E5 C5:2 | E5:1.5 D5:.5 C5:1 G4 | E4:4 | F#4:3 A4:1 | F#4:4", 8, 0.47)
    p.play("contrabass", "E1:8 | A1:8 | E1:8 | C2:4 | B1:4 | E1:8 | A1:8 | C2:8 | B1:8", 0, 0.6)
    p.play("cello", "B2:8 | C3:8 | B2:8 | G2:4 | F#2:4 | G2+B2:8 | A2+C3:8 | G2+E3:8 | F#2+D#3:8", 0, 0.5)
    pad(p, "choir", "Em:8 Am:8 C:8 B:8", 8, 52, 67, 2, 0.5, "u")
    p.play("nylon", "r:28 | r:2 F#3~:1 B3~:1 | E3~:.5 B3~ G4~:3 | r:4 | A3~:.5 E4~ C5~:3 | r:4 | C3~:.5 G3~ E4~:3 | r:4 | B2~:.5 F#3~ D#4~:3 | r:4", 0, 0.5)
    p.play("glass", "r:16 | E5:8 | r:8 | B5:8 | r:8 | E5:8 | r:8", 0, 0.5)
    for beat in range(0, 64, 2):  # slow, uneven, tired
        p.sound("heart", synth.heartbeat(0.9 if beat % 4 == 0 else 0.7) * db(-15), p.when(beat) + 0.02 * np.sin(beat * 1.7) + 0.03)
    air = synth.wind(p.samples, 31, 110, 380, 0.06, howl=0.7)
    p.sound("air", stereo(air) * db(-37), 0)
    return p, dict(match=0.15)


def relic():
    p = Piece("relic", 60, 12, key=("E", "lydian"), seed=16, target=-18.5)
    p.part("glass", "glass", level=-24, attack=1.8, release=2.5, sends={"temple": -1}, pan=-0.3)
    p.part("vibes", "vibes_bowed", level=-27, attack=1.0, release=2.5, sends={"temple": -1}, pan=0.35)
    p.part("chime", "chime", level=-27, attack=0, release=4, sustain=False, sends={"temple": -1}, echo=(1.5, -8))
    p.part("women", "choir", level=-21, vowel="oo", attack=1.6, release=2.2, sends={"temple": 1}, voice=0.8, count=6)
    p.part("men", "choir", level=-23, vowel="oh", attack=1.6, release=2.2, sends={"temple": 0}, count=6)
    p.part("deep", "contrabass", level=-24, attack=1.0, release=1.5, sends={"temple": -3})
    chords = "Esus2:12 Cmaj7:12 F#m:12 Bsus4:6 B:6"
    p.harmony(chords)
    p.section(0, "hum and glass")
    p.play("women", "B4:6 E5 | E5 G5 | F#5 A5 | F#5 | F#5:3 D#5", 0, 0.75)
    p.play("women", "F#4:12 | G4:12 | A4:12 | B4:12", 0, 0.6)
    p.play("men", "E3+B3:12 | E3+C4:12 | F#3+C#4:12 | F#3+B3:12", 0, 0.65)
    p.play("deep", "E2:12 | C2:12 | F#2:12 | B1:12", 0, 0.55)
    p.play("glass", "E5:6 F#5:6 | E5:6 B5:6 | C#5:6 A5:6 | B5:6 D#5:6", 0, 0.6)
    p.play("vibes", "r:3 B5:9 | r:3 G5:9 | r:3 C#5:9 | r:3 F#5:9", 0, 0.5)
    # Sparks: the motif scattered over the whole loop.
    p.play("chime", "r:2 E5:1.5 F#5 r:7 | r:2 G5:1.5 B5 r:7 | r:2 A5:1.5 F#5 r:7 | r:2 E5:1.5 F#5 r:2.5 B5:4.5", 0, 0.5)
    base = synth.hum(p.samples, 82.41, 3)
    p.sound("hum", base * db(-17), 0)
    shimmer = synth.noise(p.samples, {2000: -40, 5000: -6, 9000: 0, 14000: -8, 20000: -30}, 5, True) * synth.wander(p.samples, 0.4, 6, 0.1, 1) ** 2
    p.sound("shimmer", stereo(shimmer) * db(-43), 0)
    return p, dict(match=0.1)


CHUG = "E2m:.5 E2m:.25 E2m G2p:.5 E2m:.25 E2m A2p:.5 E2m:.25 E2m Bb2p:.5 A2p"
FALLS = "E2m:.5 E2m:.25 E2m G2p:.5 E2m:.25 E2m D3p:1 C3p:.5 B2p"
STANDS = "E2m:.5 E2m:.25 E2m G2p:.5 F#2p E2p:2"
RIFF = " | ".join([CHUG, FALLS, CHUG, STANDS])
PUSH = "x p:1.5 x p:.5 x p:1 x m:.5 x m:.25 x m:.25".replace(" p", "p").replace(" m", "m")
TURN = "C3p:1.5 C3p:.5 D3p:2 | B2p:.5 B2m:.25 B2m B2p:.5 B2m:.25 B2m B2p:.5 B2p:.5 B2p:1"

DOUBLE = rows(kick="x.xxx.xxx.xxx.xx", snare="....X.......X...", ride="x...x...x...x...")
STORM = rows(kick="xxxxxxxxxxxxxxxx", snare="....X.......X...", crash="x...............", china="....x...x...x...")
DRIVE = rows(kick="x..x..x.x..x..x.", snare="....X.......X...", hat_loose="x.x.x.x.x.x.x.x.")
FILL_A = rows(kick="x.x.x.x.x.x.x.x.", snare="X.oxX.xx........", tom1="........xx......", tom2="..........xx....", tom3="............xx..", tom4="..............XX")
FILL_B = rows(kick="x...x...x...x...", snare="X..xX..xX.X.XXXX", tom3="..x...x.........", tom4=".............x.x")


def motif_block(p, bar, *, choir=True):
    """The motif in full glory, eight bars."""
    for name in ("left", "right"):
        p.play(name, roots(CHAIN_CHORDS, 2, PUSH).replace("C2", "C3").replace("D2", "D3"), bar, 0.85)
    p.play("bass", low(roots(CHAIN_CHORDS, 2, "x:.5 x x x x x x x")), bar, 0.85)
    p.play("lead", CHAIN, bar, 0.95)
    p.play("twin", CHAIN_THIRD, bar, 0.95)
    if choir:
        pad(p, "choir", CHAIN_PADS, bar, 52, 76, 4, 0.9)
        p.play("horn", "E3:4 | G3 | G3 | A3 | B3 | C4 | A3 | B3", bar, 0.85)
        pad(p, "trombone", CHAIN_CHORDS, bar, 45, 62, 2, 0.8)


def turnaround(p, bar):
    """Two bars that lead into the first beat of champion, shared by transformation and champion itself."""
    both(p, TURN, bar)
    p.play("lead", "E5:.5 G5 E5 C5 D5 F#5 D5 A4 | B4:.5 D#5 F#5 A5 B5w:2", bar, 0.9)
    p.play("twin", "C5:.5 E5 C5 G4 A4 D5 A4 F#4 | F#4:.5 B4 D#5 F#5 F#5w:2", bar, 0.9)
    pad(p, "choir", "C:2 D:2 B:4", bar, 52, 76, 4, 0.9)
    p.play("horn", "G3:2 A3 | B3:4", bar, 0.85)
    p.drum("drums", STORM, bar)
    p.drum("drums", FILL_A, bar + 1)


def transformation():
    beat = 0.4
    p = Piece("transformation", 150, loop=False, length=36.0, key=("E", "harmonic"), seed=17, target=-15.5)
    p.offset = 20.0
    at = lambda s: (s - 20.0) / beat  # beat number of a time in seconds
    band(p)
    orchestra(p, choir=-20, horn=-22, trombone=-22, low_strings=-22, violins=-24, big=-15, wet=-5)
    p.part("deepchoir", "choir", level=-24, vowel="oo", attack=1.5, release=0.3, sends={"temple": -4})
    p.part("glass", "glass", level=-30, attack=1.5, release=0.4, sends={"temple": -4})
    p.part("strings", "violins_trem", level=-23, attack=0.1, release=0.2, sends={"hall": -5}, pan=-0.3)

    def held(name, chord, start, end, velocity):
        p.play(name, f"{chord}:{(end - start) / beat}", 0, velocity, beat=at(start))

    p.chords.append((at(0), at(8), parse_chord("Esus2"), "Esus2"))
    for start, end, chord in ((8, 11, "Em"), (11, 14, "C"), (14, 17, "Am"), (17, 20, "B")):
        p.chords.append((at(start), at(end), parse_chord(chord), chord))
    p.harmony(CHAIN_CHORDS + " C:2 D:2 B:4", 0)
    p.section(at(0) / 4, "the hum rises, heartbeat")
    p.section(at(7.5) / 4, "silence")
    p.section(at(8) / 4, "the strike")
    p.section(at(11) / 4, "first impact, the body grows")
    p.section(at(14) / 4, "second impact")
    p.section(at(17) / 4, "third impact")
    p.section(0, "the full band, the motif in twin guitars")
    p.section(8, "turnaround into champion")
    # 0 to 7.5 s
    held("deepchoir", "E3+B3", 0.4, 7.2, 0.7)
    held("deepchoir", "E4+F#4", 2.5, 7.2, 0.6)
    held("glass", "E5", 0.2, 7.2, 0.5)
    held("glass", "B5", 3.0, 7.2, 0.5)
    n = seconds(7.5)
    t = np.arange(n) / SR
    rise = synth.hum(n, 82.41, 3, looped=False, bright=0.6) * (0.10 + 0.9 * (t / 7.5) ** 2.2)[:, None].astype(np.float32)
    p.sound("hum", fade(rise, 0.6, 0.03) * db(-7), 0)
    p.sound("riser", fade(synth.riser(4.5, 3), 0.1, 0.03) * db(-15), 3.0)
    for index, second in enumerate((0.5, 2.0, 3.4, 4.6, 5.6, 6.35, 6.95)):
        p.sound("heart", synth.heartbeat(0.55 + index * 0.07, gap=0.27 - index * 0.012) * db(-6), second)
    # 8 s: the strike
    p.sound("strike", synth.thunder(5.5, 77) * db(-3.5), 8.0)
    p.sound("strike", synth.boom(3.0, 150, 30, 4, 2.5, 0.8) * db(-2), 8.0)
    for name, level in (("bass_drum", 1.0), ("clash", 1.0), ("gong", 0.9)):
        p.hit("big", name, at(8), level)
    p.hit("big", "timpani", at(8), 1.0, "E2")
    # 8 to 20 s: four steps of three seconds, each higher and busier
    steps = ((8, 11, "E3+B3", "B3+E4+G4", "E5+G5", 0.55), (11, 14, "E3+C4", "C4+G4+C5", "G5+C5", 0.7),
             (14, 17, "A3+E4", "C4+A4+E5", "C5+A5", 0.85), (17, 20, "B3+F#4", "D#4+B4+F#5", "D#5+B5", 1.0))
    bass_notes = ("E1", "C2", "A1", "B1")
    for (start, end, men, women, high, level), root in zip(steps, bass_notes):
        held("choir", men, start, end, level)
        held("choir", women, start, end, level)
        held("strings", high, start, end, level)
        held("cello", root.replace("1", "2") if root != "C2" else "C3", start, end, level)
        held("contrabass", root, start, end, level)
        held("trombone", men.replace("3", "2", 1).replace("4", "3", 1), start, end, level)
        if start > 8:
            p.sound("impact", synth.boom(2.2, 140, 34, start, 2.2, 0.7) * db(-5), start)
            p.hit("big", "bass_drum", at(start), 0.95)
            p.hit("big", "clash", at(start), 0.75)
            p.hit("big", "timpani", at(start), 0.95, {11: "C3", 14: "A2", 17: "B2"}[start])
    p.play("horn", f"E4:{3.75} G4:{3.75} | C5:{3.75} G4:{3.75} | A4:{3.75} C5:{3.75} | B4:{3.75} D#5:{3.75}", 0, 0.9, beat=at(8))
    grid = {11: "9.......6.......7.......6...7...", 14: "9...6...7...6...8...6...7...7.7.", 17: "9.7.7.7.8.7.7.7.9.8.8.8.99999999"}
    for start, pattern in grid.items():
        for index, mark in enumerate(pattern):
            if mark != ".":
                p.hit("big", "war_tom" if index % 4 == 0 else "war_tom_high", at(start + index * 3 / 32), int(mark) / 9)
    for index in range(24):  # snare roll into the band
        p.hit("drums", "snare", at(18.5 + index * 0.0625), 0.3 + 0.7 * index / 24)
    p.sound("feedback", stereo(guitar.feedback(64, 5.6, 3, 2.5, 3), -0.5) * db(-17), 11.0)
    p.sound("feedback", stereo(guitar.feedback(71, 5.0, 4, 2.5, 2), 0.5) * db(-16), 14.6)
    p.sound("riser", synth.riser(5.6, 9, 200, 9000) * db(-15), 14.0)
    p.hit("big", "cymbal_swell", 0, 0.9)
    # 20 s: the band
    p.hit("drums", "crash2", 0, 1.0)
    p.hit("big", "bass_drum", 0, 1.0)
    p.hit("big", "clash", 0, 0.8)
    motif_block(p, 0)
    p.play("violins", CHAIN.replace("v", ""), 0, 0.8, transpose=12)
    p.drum("drums", STORM, 0, 3)
    p.drum("drums", FILL_B, 3)
    p.drum("drums", STORM, 4, 3)
    p.drum("drums", FILL_A, 7)
    turnaround(p, 8)

    def quiet(x):  # half a second of real silence before the strike
        x[seconds(7.46):seconds(7.5)] *= np.linspace(1, 0, seconds(7.5) - seconds(7.46))[:, None]
        x[seconds(7.5):seconds(7.995)] = 0
        return x
    # Automation: the build stays below the band.
    build = np.interp(np.arange(p.samples) / SR, [0, 7.4, 8, 9.5, 11, 17, 19.9, 20.0, 36], [0, 1, 2, -2, -4, -5, -4.5, 0, 0])
    return p, dict(match=0.45, before=lambda x: quiet(x * db(build)[:, None].astype(np.float32)), fade=0.003, target_from=20.0)


def champion():
    p = Piece("champion", 150, 64, key=("E", "harmonic"), seed=18, target=-15.5)
    band(p)
    orchestra(p, choir=-22, horn=-23, trombone=-24, big=-22, wet=-6)
    p.harmony("E5 E5 E5 E5 " * 2, 0)
    p.section(0, "riff")
    both(p, RIFF, 0, 2)
    p.drum("drums", DOUBLE, 0, 3)
    p.drum("drums", FILL_B, 3)
    p.drum("drums", DOUBLE, 4, 3)
    p.drum("drums", FILL_A, 7)
    for bar in (0, 4):
        p.hit("drums", "crash", bar * 4, 1.0)
        p.hit("drums", "china", bar * 4 + 10, 0.7)
    p.section(8, "gallop, horns")
    verse = "Em Em C D Em Em Am B"
    p.harmony(verse, 8)
    gallop = "xp:.5 xm:.25 xm xm:.5 xm:.25 xm xp:.5 xm:.25 xm xm:.5 xm:.25 xm"
    both(p, roots(verse, 2, gallop).replace("C2", "C3").replace("D2", "D3"), 8)
    p.play("horn", "E4:3 G4:1 | B4:2 G4 | G4:3 E4:1 | F#4:4 | G4:3 B4:1 | E5:2 B4 | A4:3 C5:1 | B4:4", 8, 0.95)
    pad(p, "trombone", verse, 8, 45, 60, 2, 0.8)
    p.drum("drums", DRIVE, 8, 3)
    p.drum("drums", FILL_B, 11)
    p.drum("drums", DRIVE, 12, 3)
    p.drum("drums", FILL_A, 15)
    p.hit("drums", "crash", 32, 1)
    p.hit("drums", "crash2", 48, 1)
    p.section(16, "motif, twin guitars")
    p.harmony(CHAIN_CHORDS, 16)
    motif_block(p, 16)
    p.drum("drums", STORM, 16, 3)
    p.drum("drums", FILL_B, 19)
    p.drum("drums", STORM, 20, 3)
    p.drum("drums", FILL_A, 23)
    p.section(24, "answer")
    p.harmony(FREE_CHORDS, 24)
    for name in ("left", "right"):
        p.play(name, roots(FREE_CHORDS, 2, "xp:2 xp:1.5 xp:.5").replace("C2", "C3").replace("D2", "D3"), 24, 0.85)
    p.play("bass", low(roots(FREE_CHORDS, 2, "x:.5 x x x x x x x")), 24, 0.85)
    p.play("lead", FREE, 24, 0.95)
    p.play("twin", FREE_THIRD, 24, 0.95)
    pad(p, "choir", FREE_CHORDS, 24, 52, 76, 4, 0.8)
    wide = rows(kick="x.x...x.x.x...x.", snare="....X.......X...", ride_bell="x.x.x.x.x.x.x.x.")
    p.drum("drums", wide, 24, 3)
    p.drum("drums", FILL_B, 27)
    p.drum("drums", wide, 28, 3)
    p.drum("drums", FILL_A, 31)
    p.hit("drums", "crash", 96, 1)
    p.hit("drums", "crash2", 112, 1)
    p.section(32, "half time, choir")
    p.harmony("E5 C D B", 32)
    half = ("E2p:1.5 E2m:.25 E2m E2m:.5 E2m:.25 E2m E2m:1 | C3p:1.5 C3m:.25 C3m C3m:.5 C3m:.25 C3m C3m:1 | "
            "D3p:1.5 D3m:.25 D3m D3m:.5 D3m:.25 D3m D3m:1 | B2p:1.5 B2m:.25 B2m B2p:.5 B2p B2p B2p")
    both(p, half, 32)
    p.play("choir", "E4+B4+E5:3 B4:1 | E4+G4+C5:3 E5:1 | F#4+A4+D5:3 F#5:1 | D#4+F#4+B4:4", 32, 1.0)
    p.drum("drums", rows(kick="x.....xx..x.....", snare="........X.......", china="x...x...x...x..."), 32, 3)
    p.drum("drums", FILL_B, 35)
    p.drum("big", rows(bass_drum="9.......9......."), 32, 4)
    p.hit("drums", "crash", 128, 1)
    p.section(36, "solo")
    solo = "Em D C B Em D C B"
    p.harmony(solo, 36)
    both(p, roots(solo, 2, gallop).replace("C2", "C3").replace("D2", "D3"), 36)
    p.play("lead",
           "E5bw:2 G5:.5 E5 D5 B4 | A4:.5 B4l:.25 A4l D5:.5 F#5 A5bv:2 | "
           "G5:.25 F#5l E5l G5 F#5l E5l D5 F#5 E5l D5l C5 E5 D5l C5l B4 D5 | C5:.25 B4l A4l C5 B4l A4l F#4 A4 B4:.5 D#5 F#5v:1 | "
           "E4:1/6 G4 B4 E5 G5 B5 G5l E5 B4 G4 E4 G4 B4 E5 G5 B5 G5l E5 B4 G4 E4 G4 B4 E5 | "
           "D4:1/6 F#4 A4 D5 F#5 A5 F#5l D5 A4 F#4 D4 F#4 A4 D5 F#5 A5 F#5l D5 A4 F#4 D4 F#4 A4 D5 | "
           "C5:.25 C5 E5 E5 G5 G5 E5 E5 A5 A5 G5 G5 B5 B5 A5 A5 | B5:.5 A5 F#5 D#5 B5bw:2", 36, 0.95)
    p.drum("drums", DOUBLE, 36, 3)
    p.drum("drums", FILL_B, 39)
    p.drum("drums", DOUBLE, 40, 3)
    p.drum("drums", FILL_A, 43)
    p.hit("drums", "crash", 144, 1)
    p.hit("drums", "crash2", 160, 1)
    p.section(44, "twin runs")
    p.harmony("Em Am B Em", 44)
    p.play("lead", "B5:.25 A5l G5l F#5 A5 G5l F#5l E5 G5 F#5l E5l D#5 F#5 E5l D#5l B4 | A5:.25 G5l F#5l E5 G5 F#5l E5l C5 E5 D#5l C5l B4 C5 B4l A4l E4 | "
                   "F#4:.25 A4 B4 D#5 A4 B4 D#5 F#5 B4 D#5 F#5 A5 D#5 F#5 A5 B5 | G5:.5 F#5 E5 B4 E5v:2", 44, 0.95)
    p.play("twin", "G5:.25 F#5l E5l D#5 F#5 E5l D#5l B4 E5 D#5l B4l A4 D#5 B4l A4l G4 | E5:.25 E5l C5l A4 E5 C5l B4l A4 C5 A4l G4l E4 A4 G4l E4l C4 | "
                   "D#4:.25 F#4 A4 B4 F#4 A4 B4 D#5 A4 B4 D#5 F#5 B4 D#5 F#5 F#5 | E5:.5 D#5 B4 G4 B4v:2", 44, 0.95)
    hits = "E2p:.5 r:1.5 E2p:.5 r:1.5 | A2p:.5 r:1.5 A2p:.5 r:1.5 | B2p:.5 r:1.5 B2p:.5 r:1.5 | E2p:.5 E2m:.25 E2m E2p:.5 E2m:.25 E2m E2p:2"
    both(p, hits, 44)
    p.drum("drums", rows(kick="X.......X.......", snare="X.......X.......", crash="x...............", china="........x.......", hat="..x.x.x...x.x.x."), 44, 3)
    p.drum("drums", FILL_A, 47)
    p.section(48, "motif with choir and horns")
    p.harmony(CHAIN_CHORDS, 48)
    motif_block(p, 48)
    p.play("violins", CHAIN.replace("v", ""), 48, 0.8, transpose=12)
    p.drum("drums", STORM, 48, 3)
    p.drum("drums", FILL_B, 51)
    p.drum("drums", STORM, 52, 3)
    p.drum("drums", FILL_A, 55)
    p.section(56, "riff returns")
    p.harmony("E5 " * 6 + "C:2 D:2 B:4", 56)
    both(p, RIFF + " | " + CHUG + " | " + FALLS, 56)
    p.play("choir", "E4+B4:2 r:14 | E4+B4+E5:2 r:6", 56, 0.9)
    p.drum("drums", DOUBLE, 56, 5)
    p.drum("drums", FILL_B, 61)
    p.hit("drums", "crash", 224, 1)
    p.hit("drums", "crash2", 240, 1)
    turnaround(p, 62)
    return p, dict(match=0.5)


def escape():
    p = Piece("escape", 160, 60, key=("D", "harmonic"), seed=19, target=-15.5)
    band(p, drums=-16.0)
    orchestra(p, choir=-22, horn=-23, trombone=-25, low_strings=-24, violins=-25, big=-19, wet=-6)
    p.part("clean", "plucked", strings="archtop", level=-23, eq=(("hp", 110), ("pk", 3000, 3, 0.7)), sends={"hall": -8}, pan=-0.3, echo=(0.75, -10))
    p.part("strings", "violins_trem", level=-25, attack=0.12, release=0.3, sends={"hall": -6}, pan=0.3)
    p.part("short", "cello_short", level=-22, attack=0, release=0.1, sustain=False, sends={"studio": -9}, pan=0.25)
    run = "xm:.5 xm:.25 xm"
    ride = lambda chords, first="xp:.5 xm:.25 xm ": roots(chords, 2, first + " ".join([run] * 3)).replace("C2", "C3")
    beat_a = rows(kick="x.xxx.xxx.xxx.xx", snare="....X.......X...", hat_loose="x...x...x...x...")
    beat_b = rows(kick="x.xxx.xxx.xxx.xx", snare="....X.......X...", ride_bell="x...x...x...x...")
    fill_a, fill_b = FILL_A, FILL_B

    def drums(bar, beat, bars=8):
        p.drum("drums", beat, bar, bars - 1)
        p.drum("drums", fill_a if bars == 8 else fill_b, bar + bars - 1)
        p.hit("drums", "crash", bar * 4, 1.0)
        if bars == 8:
            p.hit("drums", "crash2", bar * 4 + 16, 0.9)

    p.section(0, "gallop")
    intro = "Dm Dm Bb C Dm Dm Eb A"
    p.harmony(intro, 0)
    riff = (f"D2p:.5 D2m:.25 D2m {run.replace('x', 'D2')} F2p:.5 D2m:.25 D2m G2p:.5 F2p:.5 | D2p:.5 D2m:.25 D2m {run.replace('x', 'D2')} A2p:.5 D2m:.25 D2m Ab2p:.5 G2p:.5 | ")
    riff_a = riff + ride("Bb C")
    riff_b = riff + ride("Eb A")
    both(p, riff_a + " | " + riff_b, 0)
    drums(0, beat_a)
    p.play("strings", "A5:8 | Bb5:4 | G5 | A5:8 | Bb5:4 | A5", 0, 0.7)
    p.section(8, "theme")
    theme_chords = "Dm Bb C Dm Dm Bb Gm A"
    theme = ("D5:1.5 E5:.5 F5:1 A5 | G5 F5 D5v:2 | E5:1.5 F5:.5 G5:1 E5 | F5 E5 D5v:2 | "
             "A5:1.5 G5:.5 F5:1 A5 | Bb5v:2 F5:1 D5 | G5:1.5 A5:.5 Bb5:1 G5 | A5v:3 C#5:1")
    under = ("A4:1.5 C5:.5 D5:1 F5 | D5 D5 Bb4v:2 | C5:1.5 D5:.5 E5:1 C5 | D5 C5 A4v:2 | "
             "F5:1.5 E5:.5 D5:1 F5 | F5v:2 D5:1 Bb4 | Bb4:1.5 D5:.5 G5:1 D5 | E5v:3 A4:1")
    p.harmony(theme_chords, 8)
    both(p, ride(theme_chords), 8)
    p.play("lead", theme, 8, 0.95)
    drums(8, beat_b)
    p.section(16, "motif on the run")
    chorus = "Dm F Bb C Dm Bb C A"
    p.harmony(chorus, 16)
    for name in ("left", "right"):
        p.play(name, roots(chorus, 2, PUSH).replace("C2", "C3"), 16, 0.85)
    p.play("bass", low(roots(chorus, 2, "x:.5 x:.25 x x:.5 x:.25 x x:.5 x:.25 x x:.5 x:.25 x").replace("C2", "C3").replace("D2", "D3")), 16, 0.85)
    p.play("lead", CHAIN, 16, 0.95, transpose=-2)
    p.play("twin", CHAIN_THIRD, 16, 0.95, transpose=-2)
    pad(p, "choir", chorus, 16, 50, 74, 4, 0.85)
    p.play("horn", "D4:4 | C4 | D4 | E4 | F4 | D4 | E4 | C#4", 16, 0.85)
    drums(16, STORM)
    p.section(24, "ledge: the band holds its breath")
    calm = "Dm Dm Bb Bb Gm Gm A A"
    p.harmony(calm, 24)
    p.play("clean", picked(calm, "0234 3243".replace(" ", ""), 0.5), 24, 0.7)
    p.play("bass", roots(calm, 1, "x:3 x:1").replace("C1", "C2"), 24, 0.7)
    p.play("short", roots(calm, 2, "x!:.5 x? x? x x? x? x x?"), 24, 0.6)
    pad(p, "choir", calm, 24, 50, 67, 3, 0.55, "u")
    p.play("strings", "A4:8 | Bb4:8 | D5:8 | E5:8", 24, 0.5)
    p.drum("big", rows(war_tom="8.....5...5....."), 24, 7)
    p.drum("big", rows(war_tom="8...5...7...7.7."), 31)
    p.drum("drums", rows(hat="x...o...x...o..."), 24, 7)
    p.hit("drums", "crash2", 96, 0.8)
    p.section(32, "build")
    p.harmony("Bb C A A", 32)
    build = "Bb2p:4 | C3p:4 | A2m:.25 " + "A2m " * 15 + "| A2m:.25 " + "A2m " * 7 + "A2p:.5 A2p A2p A2p"
    both(p, build, 32)
    p.play("strings", "D5+F5:4 | E5+G5 | E5+A5 | E5+C#5", 32, 0.8)
    pad(p, "choir", "Bb C A A", 32, 50, 72, 4, 0.8)
    p.drum("drums", rows(kick="x...x...x...x...", snare="o...o...o...o..."), 32)
    p.drum("drums", rows(kick="x...x...x...x...", snare="o.o.o.o.o.o.o.o."), 33)
    p.drum("drums", rows(kick="x.x.x.x.x.x.x.x.", snare="5555555566666666"), 34)
    p.drum("drums", rows(kick="xxxxxxxxxxxxxxxx", snare="77777777X.X.X.XX", tom4="........x.x.x.x."), 35)
    p.section(36, "the ceiling comes down")
    dark = "Dm Dm Eb Eb Dm Dm Eb A"
    p.harmony(dark, 36)
    heavy = ("D2p:.5 D2m:.25 D2m D2m D2m D2m D2m Eb2p:.5 D2m:.25 D2m F2p:.5 Eb2p | D2p:.5 D2m:.25 D2m D2m D2m D2m D2m Ab2p:.5 G2p F2p Eb2p | "
             "Eb2p:.5 Eb2m:.25 Eb2m Eb2m Eb2m Eb2m Eb2m G2p:.5 Eb2m:.25 Eb2m Bb2p:.5 G2p | Eb2p:.5 Eb2m:.25 Eb2m Eb2m Eb2m Eb2m Eb2m Eb2p:.5 F2p G2p Eb2p | ")
    both(p, heavy + heavy.rsplit("|", 2)[0] + "| A2p:.5 A2m:.25 A2m A2p:.5 A2m:.25 A2m A2p:.5 A2p C#3p E3p", 36)
    p.play("trombone", "D3:4 | A3 | Bb3 | G3 | D3 | A3 | Bb3 | C#4", 36, 0.95)
    p.play("horn", "D4:4 | F4 | G4 | Bb4 | A4 | F4 | G4 | A4", 36, 0.9)
    drums(36, rows(kick="xxxxxxxxxxxxxxxx", snare="....X.......X...", china="x...x...x...x..."))
    p.section(44, "theme, two guitars and choir")
    p.harmony(theme_chords, 44)
    both(p, ride(theme_chords), 44)
    p.play("lead", theme, 44, 0.95)
    p.play("twin", under, 44, 0.95)
    pad(p, "choir", theme_chords, 44, 50, 74, 4, 0.85)
    drums(44, beat_b)
    p.section(52, "last leap")
    end = "Bb C Dm F Gm Bb Gm A"
    p.harmony(end, 52)
    for name in ("left", "right"):
        p.play(name, roots(end, 2, PUSH).replace("C2", "C3"), 52, 0.85)
    p.play("bass", low(roots(end, 2, "x:.5 x:.25 x x:.5 x:.25 x x:.5 x:.25 x x:.5 x:.25 x").replace("C2", "C3").replace("D2", "D3")), 52, 0.85)
    p.play("lead", "F5:1.5 E5:.5 D5v:2 | C5:1.5 D5:.5 E5v:2 | F5:1 E5 D5 A4 | C5v:3 A4:1 | Bb4:1.5 C5:.5 D5v:2 | F5:1.5 G5:.5 F5v:2 | "
                   "G5:.25 F5l D5 F5 G5 A5l Bb5 A5 G5 F5l D5 Bb4 D5 Bb4l G4 Bb4 | A4:.25 C#5 E5 G5 C#5 E5 G5 A5 A5bw:2", 52, 0.95)
    p.play("twin", "D5:1.5 C5:.5 Bb4v:2 | G4:1.5 Bb4:.5 C5v:2 | D5:1 C5 A4 F4 | A4v:3 F4:1 | G4:1.5 A4:.5 Bb4v:2 | D5:1.5 Eb5:.5 D5v:2 | r:4 | r:2 E5bw:2", 52, 0.95)
    pad(p, "choir", end, 52, 50, 74, 4, 0.9)
    p.play("horn", "D4:4 | E4 | F4 | A4 | G4 | F4 | D4 | C#4", 52, 0.85)
    drums(52, STORM)
    return p, dict(match=0.5)


def dawn():
    p = Piece("dawn", 75, loop=False, length=43.0, key=("G", "major"), seed=20, target=-17)
    p.part("nylon", "plucked", strings="classical", level=-20, eq=(("hp", 70), ("hs", 5000, 2)), sends={"hall": -7}, pan=-0.15)
    p.part("steel", "plucked", strings="archtop", level=-24, sends={"hall": -8}, pan=0.4)
    p.part("recorder", "recorder", level=-22, attack=0.05, release=0.25, sends={"hall": -4}, pan=0.15)
    band(p, guitars=-23.5, drums=-19, bass=-20, leads=-19.5, amp=dict(gain=28.0))
    orchestra(p, choir=-21, horn=-21, trombone=-25, low_strings=-22, violins=-22, big=-21, wet=-3)
    chords = "Cmaj7 G Am Em | C G C D | Em C G D/F# | G"
    p.harmony(chords.replace("| G", "| G:12"), 0)
    p.section(0, "first light, one guitar and a recorder")
    p.play("nylon", picked("Cmaj7 G Am Em", "02345432", 0.5), 0, 0.7)
    p.play("recorder", "E5:1.5 F#5:.5 G5:1 F#5 | D5:1 B4:3 | C5:1.5 B4:.5 A4:1 C5 | B4:4", 0, 0.7)
    p.play("cello", "r:4 | r | A2:4 | B2:4", 0, 0.5)
    p.section(4, "the others answer")
    second = "C G C D"
    p.play("nylon", picked(second, "02345432", 0.5), 4, 0.75)
    p.play("steel", picked(second, "24323432", 0.5), 4, 0.6)
    p.play("violins", "G4:1.5 A4:.5 B4:1 C5 | D5:3 B4:1 | E5:1.5 D5:.5 C5:1 G4 | A4:2 D5", 4, 0.7)
    p.play("horn", "E3:4 | D3:4 | G3:4 | F#3:2 A3", 4, 0.6)
    pad(p, "choir", second, 4, 48, 67, 3, 0.55, "o")
    pad(p, "cello", second, 4, 40, 55, 1, 0.65)
    pad(p, "contrabass", second, 4, 28, 43, 1, 0.65)
    p.drum("big", rows(war_tom="6.......5......."), 4, 3)
    p.drum("big", rows(war_tom="6...5...6.6.7.8.", war_tom_high="........5.6.7.88"), 7)
    p.hit("big", "cymbal_swell", 32, 0.7)
    p.section(8, "full band, motif")
    third = "Em C G D/F#"
    for name in ("left", "right"):
        p.play(name, "E2p:4 | C3p:4 | G2p:4 | D3p:4 | G2p:6", 8, 0.85)
    p.play("bass", "E1:1.5 E1:.5 E1:2 | C2:1.5 C2:.5 C2:2 | G1:1.5 G1:.5 G1:2 | F#1:2 F#1 | G1:6", 8, 0.8)
    p.play("lead", "E4:1.5 F#4:.5 G4:1 A4 | B4 E5v:3 | D5:1.5 C5:.5 B4:1 G4 | A4v:2 F#4 | G4w:6", 8, 0.9)
    p.play("twin", "G4:1.5 A4:.5 B4:2 | D5:1 G5v:3 | G5:1.5 E5:.5 D5:1 B4 | D5v:2 A4 | B4w:6", 8, 0.85)
    pad(p, "choir", "Em G:1 C:3 G D/F# G:6", 8, 50, 74, 4, 0.9)
    p.play("violins", "E5:1.5 F#5:.5 G5:1 A5 | B5:1 G5:3 | D5:4 | F#5:4 | G5:6", 8, 0.8)
    p.play("horn", "G3:4 | G3:1 C4:3 | B3:4 | A3:4 | B3:6", 8, 0.8)
    pad(p, "cello", third + " G:6", 8, 40, 55, 2, 0.75)
    pad(p, "contrabass", "Em C G D G:6", 8, 28, 43, 1, 0.75)
    p.play("nylon", picked(third, "02345432", 0.5) + " | G2~:1 B2~ D3~ G3~ B3~ D4~ G4~:4", 8, 0.75)
    slow = rows(kick="x.....x.x.......", snare="....X.......X...", ride="x...x...x...x...")
    p.drum("drums", slow, 8, 3)
    p.drum("drums", FILL_B, 11)
    p.hit("drums", "crash", 32, 0.95)
    p.hit("drums", "crash2", 48, 0.95)
    p.hit("drums", "kick", 48, 0.9)
    p.section(12, "last chord")
    p.hit("big", "bass_drum", 48, 0.8)
    return p, dict(match=0.3, fade=4.0)


def camp():
    # 6/8: the beat is an eighth note.
    p = Piece("camp", 162, 40, beats=6, key=("G", "major"), seed=21, target=-18.5)
    p.part("nylon", "plucked", strings="classical", level=-18.5, eq=(("hp", 65), ("pk", 200, -1.5, 0.8), ("lp", 11000)), sends={"studio": -9, "hall": -14}, pan=-0.08)
    p.part("steel", "plucked", strings="archtop", level=-26, sends={"studio": -8, "hall": -12}, pan=0.45)
    p.part("recorder", "recorder", level=-23.5, attack=0.05, release=0.2, sends={"hall": -7}, pan=0.25)
    p.part("flute", "flute", level=-25, attack=0.08, release=0.3, sends={"hall": -6}, pan=-0.3)
    orchestra(p, choir=-30, low_strings=-26, violins=-30, wet=-4)
    a = "C G Am D Em C G Em"
    b = "G G Am Em C G Am D"
    c = "Em A Em A C G Am Bm"
    p.harmony(" ".join([a, a, b, c, a]))
    gentle = "E4:2 F#4:1 G4:2 F#4:1 | E4:3 B4 | C5:2 B4:1 A4:2 G4:1 | F#4:6 | E4:2 F#4:1 G4:2 A4:1 | B4:3 E5 | D5:2 C5:1 B4:2 A4:1 | B4:6"
    basses = "C3~:3 G3~ | G2~ D3~ | A2~ E3~ | D3~ A3~ | E2~ B2~ | C3~ G3~ | G2~ D3~ | E2~ B2~"
    inner = "r:1 E3:1 G3 r E3 G3 | r B2 D3 r B2 D3 | r C3 E3 r C3 E3 | r F#3 A3 r F#3 A3 | r G2 B2 r G2 B2 | r E3 G3 r E3 G3 | r B2 D3 r B2 D3 | r G2 B2 r G2 B2"

    def alone(bar, velocity):
        p.play("nylon", gentle, bar, velocity)
        p.play("nylon", basses, bar, velocity * 0.68)
        p.play("nylon", inner, bar, velocity * 0.42)

    p.section(0, "motif, one guitar")
    alone(0, 0.8)
    p.section(8, "recorder joins")
    p.play("nylon", picked(a, "023432", 1), 8, 0.6)
    p.play("recorder", gentle, 8, 0.7, transpose=12)
    pad(p, "cello", a, 8, 40, 55, 1, 0.5)
    p.section(16, "a song everybody knows")
    song = "B4:2 A4:1 G4:2 B4:1 | D5:3 B4 | C5:2 B4:1 A4:2 C5:1 | B4:6 | E5:2 D5:1 C5:2 G4:1 | B4:3 D5 | C5:2 B4:1 A4:2 G4:1 | A4:6"
    p.play("nylon", song, 16, 0.8)
    p.play("nylon", picked(b, "0-2-3-", 1), 16, 0.42)
    p.play("steel", picked(b, "-23-32", 1), 16, 0.5)
    pad(p, "viola", b, 16, 50, 65, 2, 0.45)
    pad(p, "cello", b, 16, 40, 55, 1, 0.5)
    p.play("flute", "r:6 | r:3 D5:2 E5:1 | C5:6 | r:3 G5:2 F#5:1 | E5:6 | D5:6 | E5:3 C5 | D5:3 F#5", 16, 0.55)
    p.section(24, "dorian, flute")
    p.play("nylon", picked(c, "024342", 1), 24, 0.62)
    p.play("flute", "E5:2 D5:1 B4:2 D5:1 | C#5:3 E5 | G5:2 F#5:1 E5:2 D5:1 | C#5:6 | E5:2 D5:1 C5:2 E5:1 | D5:3 B4 | C5:2 D5:1 E5:3 | D5:3 B4", 24, 0.65)
    p.play("recorder", "r:6 | r:3 A4 | r:6 | r:3 A4:2 B4:1 | C5:6 | B4:6 | A4:6 | F#4:6", 24, 0.5)
    pad(p, "cello", c, 24, 40, 55, 1, 0.55)
    pad(p, "viola", c, 24, 50, 65, 2, 0.45)
    p.section(32, "motif, guitar and strings")
    alone(32, 0.75)
    pad(p, "cello", a, 32, 40, 55, 1, 0.45)
    p.play("violins", "G4:6 | G4 | E4 | D4 | G4 | G4 | D4 | E4", 32, 0.35)
    return p, dict(match=0.2, glue=(-16.0, 1.5))


def viewer():
    p = Piece("viewer", 100, 32, key=("A", "dorian"), seed=22, target=-16)
    p.part("left", "rhythm", strings="guitar_green", pan=-0.8, level=-22, gain=24.0, sends={"room": -14})
    p.part("right", "rhythm", strings="guitar_black", pan=0.8, level=-22, gain=24.0, sends={"room": -14})
    p.part("lead", "lead", strings="guitar_black", pan=0.12, level=-20, gain=31.0, sends={"plate": -11}, echo=(0.75, -15))
    p.part("bass", "bass", level=-18.5, grit=0.3)
    p.part("drums", "kit", level=-16.5, sends={"studio": -14})
    p.part("steel", "plucked", strings="archtop", level=-26, eq=(("hp", 160), ("pk", 4000, 3, 0.7)), sends={"studio": -10}, pan=0.5, strum=0.012)
    p.part("nylon", "plucked", strings="classical", level=-25, sends={"hall": -9}, pan=-0.4)
    orchestra(p, choir=-24, horn=-21, trombone=-24, low_strings=-24, violins=-26, big=-22, wet=-6)
    groove = ("A2q:.75 A2m:.25 r:.5 C3q:.5 D3q:.75 D3m:.25 C3q:.5 A2m:.25 A2m | A2q:.75 A2m:.25 r:.5 G2q:.5 A2q:1 r:.5 G2q:.5 | ")
    answer = "D3q:.75 D3m:.25 r:.5 F#3q:.5 E3q:.75 D3m:.25 C3q:.5 D3q | A2q:.75 A2m:.25 r:.5 G2q:.5 A2q:1 E3q:.5 G3q"
    riff = groove + answer
    beat = rows(kick="x..x..x.x..x....", snare="....X..-.-..X...", hat="x.o.x.o.x.o.x.o.")
    lift = rows(kick="x..x..x.x..x..x.", snare="....X..-.-..X..-", ride="x.o.x.o.x.o.x.o.")
    turn = rows(kick="x..x..x.x..x....", snare="....X..-X..xX.xx", hat="x.o.x.o.x.o.....", tom3="............x...", tom4="..............x.")
    p.harmony("Am Am D Am " * 2)
    p.section(0, "groove")
    both(p, riff, 0, 2)
    p.drum("drums", beat, 0, 7)
    p.drum("drums", turn, 7)
    p.hit("drums", "crash", 0, 0.9)
    p.play("steel", "r:1 A3+C4+E4:.5 r r:1 A3+C4+E4:.5 r | r:1 A3+C4+E4:.5 r r:1 A3+C4+E4:.5 r | r:1 A3+D4+F#4:.5 r r:1 A3+D4+F#4:.5 r | r:1 A3+C4+E4:.5 r r:1 A3+C4+E4:.5 r", 0, 0.6, repeat=2)
    p.section(8, "proud horns")
    second = "Am G D Am C G D E"
    p.harmony(second, 8)
    push = "xq:.75 xm:.25 r:.5 xq:.5 xq:.75 xm:.25 xq:.5 xm:.25 xm"
    both(p, roots(second, 2, push).replace("C2", "C3").replace("D2", "D3"), 8)
    p.play("horn", "A3:1.5 B3:.5 C4:1 E4 | D4:3 B3:1 | A3:1.5 B3:.5 D4:1 F#4 | E4:4 | G4:1.5 F#4:.5 E4:1 G4 | D4:3 G4:1 | F#4:1.5 E4:.5 D4:1 A3 | B3:2 G#3", 8, 0.9)
    pad(p, "trombone", second, 8, 45, 60, 2, 0.7)
    p.drum("drums", lift, 8, 7)
    p.drum("drums", turn, 15)
    p.hit("drums", "crash", 32, 0.9)
    p.hit("drums", "crash2", 48, 0.8)
    p.section(16, "lighter: strings and choir")
    third = "F C G Am F C Dm E"
    p.harmony(third, 16)
    p.play("nylon", picked("F C G Am F C Dm", "02345432", 0.5) + " | E2:.5 B2 E3 G#3 B3 G#3 E3 B2", 16, 0.7)
    p.play("bass", roots(third, 1, "x:1.5 x:.5 x:1.5 x:.5").replace("C1", "C2").replace("D1", "D2"), 16, 0.75)
    p.play("violins", "A4:1.5 B4:.5 C5:1 A4 | G4:3 E4:1 | D5:1.5 C5:.5 B4:1 D5 | C5:4 | A4:1.5 C5:.5 F5:1 E5 | E5:3 C5:1 | D5:1.5 E5:.5 F5:1 D5 | E5:2 G#4", 16, 0.8)
    pad(p, "choir", third, 16, 48, 67, 3, 0.7, "o")
    pad(p, "cello", third, 16, 40, 55, 1, 0.6)
    p.drum("drums", rows(kick="x.......x.x.....", snare="............X...", hat="x...o...x...o..."), 16, 6)
    p.drum("drums", rows(kick="x...x...x...x...", snare="o...o...x.x.xxxx", tom4="x...x...x...x..."), 22, 2)
    p.section(24, "motif over the groove")
    fourth = "Am C F G Am F G E"
    p.harmony(fourth, 24)
    both(p, roots(fourth, 2, push).replace("C2", "C3").replace("D2", "D3"), 24)
    p.play("lead", CHAIN, 24, 0.95, transpose=5)
    p.play("horn", CHAIN_HORN, 24, 0.8, transpose=-7)
    pad(p, "choir", fourth, 24, 50, 72, 4, 0.8)
    p.drum("drums", lift, 24, 7)
    p.drum("drums", turn, 31)
    p.hit("drums", "crash", 96, 0.95)
    p.hit("drums", "crash2", 112, 0.85)
    return p, dict(match=0.45)


def death():
    p = Piece("death", 60, loop=False, length=4.8, key=("E", "phrygian"), seed=23, target=-17)
    orchestra(p, choir=-19, horn=-21, trombone=-20, low_strings=-19, big=-17, wet=-3, place="hall")
    p.part("bell", "bell", level=-23, attack=0, release=2, sustain=False, sends={"hall": -4})
    p.harmony("Am:1 F:1 E5:4")
    p.play("cello", "C3:1 | A2 | E2:1.6", 0, 0.9)
    p.play("contrabass", "A1:1 | F1 | E1:1.6", 0, 0.9)
    p.play("trombone", "E3+C3:1 | C3+A2 | B2+E2:1.6", 0, 0.9)
    p.play("choir", "E4+C4+A3:1 | C4+A3+F3 | B3+E3:1.7", 0, 0.9)
    p.play("bell", "E4:4", 0, 0.9, beat=2)
    p.hit("big", "bass_drum", 0, 0.8)
    p.hit("big", "bass_drum", 1, 0.8)
    p.hit("big", "bass_drum", 2, 1.0)
    p.hit("big", "timpani", 2, 0.9, "E2")
    p.hit("big", "gong", 2, 0.5)
    return p, dict(match=0.2, fade=1.6)


def victory():
    p = Piece("victory", 150, loop=False, length=5.6, key=("E", "major"), seed=24, target=-15.5)
    band(p, guitars=-20)
    orchestra(p, choir=-20, horn=-21, trombone=-23, violins=-24, big=-18, wet=-4)
    p.harmony("C:2 D:2 E:10")
    for name in ("left", "right"):
        p.play(name, "C3p:1 C3p | D3p D3p:.5 D3p | E2p:6", 0, 0.9)
    p.play("bass", "C2:1 C2 | D2 D2:.5 D2 | E1:6", 0, 0.9)
    p.play("lead", "E5:.75 F#5:.25 G5:1 | F#5:.5 A5 F#5 A5 | B5w:6", 0, 0.95)
    p.play("twin", "C5:.75 D5:.25 E5:1 | D5:.5 F#5 D5 F#5 | G#5w:6", 0, 0.95)
    pad(p, "choir", "C:2 D:2 E:6", 0, 52, 76, 4, 0.9)
    pad(p, "trombone", "C:2 D:2 E:6", 0, 45, 60, 3, 0.9)
    p.play("horn", "G3:2 A3 | B3:6", 0, 0.9)
    p.play("violins", "E5:2 F#5 | G#5:6", 0, 0.8)
    p.drum("drums", "kick x...x...x.x.xxxx\nsnare ....X...X.X.XXXX\ncrash x.......x.......", 0)
    for name in ("crash", "crash2", "kick"):
        p.hit("drums", name, 4, 1.0)
    p.hit("big", "bass_drum", 4, 1.0)
    p.hit("big", "clash", 4, 0.8)
    return p, dict(match=0.35, fade=1.8)


def checkpoint():
    p = Piece("checkpoint", 120, loop=False, length=2.2, key=("E", "minor"), seed=25, target=-21)
    p.part("harp", "plucked", strings="classical", level=-20, sends={"hall": -5}, eq=(("hs", 4000, 3),))
    p.part("chime", "chime", level=-22, attack=0, release=1.5, sustain=False, sends={"hall": -4})
    p.part("choir", "choir", level=-27, vowel="oo", attack=0.25, release=0.8, sends={"hall": -2})
    p.harmony("Esus2:6")
    p.play("harp", "E4~:.25 F#4~ B4~ E5~:2", 0, 0.8)
    p.play("chime", "r:.75 B5:2", 0, 0.7)
    p.play("chime", "r:.25 E5:2", 0, 0.5)
    p.play("choir", "E4+B4:2", 0, 0.7)
    return p, dict(match=0.0, fade=0.9)


PIECES = [title, fall, descent, first_blood, alone, relic, transformation, champion, escape, dawn, camp, viewer, death, victory, checkpoint]

if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if not a.startswith("-")]
    for write in PIECES:
        if names and write.__name__ not in names:
            continue
        begin = time.time()
        piece, options = write()
        problems = piece.check()
        print(f"{piece.name}: {piece.samples / SR:.3f} s, {len(problems)} notes to look at", flush=True)
        for problem in problems[:40]:
            print("   ", problem)
        if "--check" in sys.argv:
            continue
        audio = piece.finish(**options)
        save(OUT / f"{piece.name}.ogg", audio)
        print(f"  {loudness(audio):.1f} LUFS, {to_db(true_peak(audio)):.1f} dBTP, {time.time() - begin:.0f} s", flush=True)

__all__ = ["CHORDS", "eq", "note_number", "sweep"]
