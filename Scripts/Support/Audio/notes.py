"""Writes Assets/Audio/CUES.md (lengths, tempos, keys, sections, volumes) and Assets/Audio/SOURCES.md (every recording and its license).

Everything is measured from the finished files or read from the scripts, so run it after music.py and sounds.py.

Run: python -I -B notes.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import scipy.ndimage
import soundfile

import fetch
import music
import sounds
from dsp import ROOT, SCRATCH, SR, loudness, to_db, true_peak
from packs import PACKS

OUT = ROOT / "Assets" / "Audio"

# piece: (suggested volume in dB, what it is for)
PIECES = {
    "title": (-3, "main menu"), "fall": (-3, "pictures of the burning kingdom"), "descent": (-8, "exploring the temple with the squad"),
    "first_blood": (-6, "the frightened soldier fights"), "alone": (-6, "everyone is dead"), "relic": (-7, "the glowing stone"),
    "transformation": (-1, "the change into the champion, runs into champion"), "champion": (-6, "battle as the champion"),
    "escape": (-6, "running and leaping out of the temple"), "dawn": (-4, "out into the open"), "camp": (-7, "the campfire"),
    "viewer": (-5, "hall of heroes"), "death": (-2, "the hero falls"), "victory": (-2, "a fight is won"), "checkpoint": (-3, "progress is saved"),
}

GROUPS = {
    "Steps and body": ["step_stone", "step_heavy", "step_dirt", "step_water", "land", "land_heavy", "jump", "roll", "grab"],
    "Blades": ["swing", "swing_heavy", "hit_flesh", "hit_heavy", "block", "guard_break", "sword_draw", "sword_plant", "hit_stone"],
    "Voices of men": ["man_effort", "man_hurt", "man_death", "man_roar"],
    "Voices of women": ["woman_effort", "woman_laugh"],
    "Monsters": ["foe_growl", "foe_attack", "foe_hurt", "foe_death", "foe_horde_1", "war_horn"],
    "Temple": ["door_stone", "door_slam", "door_break", "beam", "grate", "quake", "quake_loop", "rock_fall", "crumble", "blade_swing", "dart", "spikes", "chain",
               "lever", "torch_loop", "brazier_loop", "campfire_loop", "fire_light", "drip", "water_loop", "splash", "wind_loop", "cave_loop", "thunder"],
    "Relic and magic": ["relic_loop", "relic_take", "relic_burst", "heartbeat", "magic_charge", "magic_bolt", "magic_burst", "heal", "poison"],
    "Companions": ["bow_draw", "bow_shot", "horn", "tiger_growl", "tiger_roar", "hammer_hit", "rapier", "flag", "throw", "net", "axe_swing", "coin", "glass"],
    "Interface": ["ui_move", "ui_accept", "ui_back", "ui_error", "ui_start", "ui_type", "ui_open", "ui_close", "heavy_warning", "skull_full"],
}

# folder: (title, author, what it is used for)
LIBRARIES = {
    "guitars": ("Black And Green Guitars", "Karoryfer Samples (D. Smolken)", "music: electric guitars, before the amplifier that is modeled in guitar.py"),
    "archtop": ("Shinyguitar", "Karoryfer Samples (D. Smolken)", "music: steel string guitar"),
    "classical": ("Spanish classical guitar", "FreePats project (roberto@zenvoid.org)", "music: nylon string guitar"),
    "bass": ("Growlybass", "Karoryfer Samples (D. Smolken)", "music: electric bass"),
    "drums": ("Big Rusty Drums", "Karoryfer Samples (D. Smolken)", "music: drum kit"),
    "voice": ("Legato vocal tutorial (vowel from the Hadzi-Fia library)", "Karoryfer Samples (D. Smolken)", "music: voices in the choir"),
    "vsco": ("VSCO 2 Community Edition", "Versilian Studios (Sam Gossner, Simon Dalzell)", "music: strings, horn, trombone, tuba, flute, timpani, bass drum; sounds: horn, war_horn"),
    "vcsl": ("Versilian Community Sample Library", "Versilian Studios and contributors", "music: recorder, tubular bells, hand chimes, wine glasses, bowed vibraphone, gong, orchestra cymbals"),
}

MIT = """The two choir patches of the FluidR3 GM sound font are used under the MIT license. Its notice:

> Copyright (c) 2000-2002, 2008 Frank Wen, copyright (c) 2008 Toby Smithe
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the
> "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish,
> distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to
> the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions
> of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
> MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR
> ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH
> THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE."""


def peak_time(x):
    return float(np.argmax(scipy.ndimage.uniform_filter1d(np.abs(x), 441))) / SR


def music_cues():
    head, sections = [], []
    for write in music.PIECES:
        piece, _ = write()
        x, rate = soundfile.read(str(OUT / "Music" / f"{piece.name}.ogg"), dtype="float32")
        assert rate == SR and len(x) == piece.samples, piece.name
        volume, use = PIECES[piece.name]
        meter = f"{piece.beats}/{8 if piece.beats == 6 else 4}"
        tempo = f"{piece.tempo / 3:g} (dotted quarters)" if piece.beats == 6 else f"{piece.tempo:g}"
        mode = {"harmonic": "harmonic minor"}.get(piece.key[1], piece.key[1])
        head.append(f"| `{piece.name}.ogg` | {use} | {tempo} | {meter} | {piece.key[0]} {mode} | {len(x) / SR:.3f} | {len(x)} | "
                    f"{'yes' if piece.loop else 'no'} | {loudness(x):.1f} | {volume:+d} |")
        if piece.sections:
            marks = sorted((max(0.0, piece.when(bar * piece.beats)), title) for bar, title in piece.sections)
            sections.append(f"- `{piece.name}`: " + "; ".join(f"{at:.2f} {title}" for at, title in marks))
    return head, sections


def sound_cues():
    known = [name for names in GROUPS.values() for name in names]
    assert sorted(known) == sorted(sounds.RECIPES), set(known) ^ set(sounds.RECIPES)
    lines = []
    for title, names in GROUPS.items():
        lines += ["", f"### {title}", "", "| File | Seconds | Loudest at | Peak dBFS | Loop | Volume dB |", "| --- | --- | --- | --- | --- | --- |"]
        for name in names:
            loop = sounds.RECIPES[name][2]
            for file in sounds.names_of(name):
                x, rate = soundfile.read(str(OUT / "Sounds" / f"{file}.ogg"), dtype="float32")
                assert rate == SR and x.ndim == 1, file
                lines.append(f"| `{file}` | {len(x) / SR:.3f} | {'' if loop else f'{peak_time(x):.2f}'} | {to_db(true_peak(x)):.1f} | {'yes' if loop else ''} | {sounds.VOLUMES[name]:+d} |")
    return lines


def write_cues():
    head, sections = music_cues()
    lines = ["# Audio cues", "", "Generated by `Scripts/Support/Audio/notes.py`. All files are Ogg Vorbis at 44.1 kHz, music in stereo, sounds in mono.", "",
             "## Music", "",
             "Loops have no lead-in and no tail: play them with loop on and loop offset 0, and the last sample runs into the first one. Tempo is in beats per minute, "
             "length in seconds and in samples, volume is a suggestion in dB for the player that leaves room for the sounds.", "",
             "| File | For | Tempo | Meter | Key | Seconds | Samples | Loop | LUFS | Volume dB |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |", *head, "",
             "`transformation` lasts exactly 36.000 s and has the tempo and key of `champion`. Start `champion` from its beginning at the exact moment `transformation` ends "
             "and use the same volume for both at that point: the downbeat of `champion` is the next beat of the music. The volumes in the table are "
             "for the picture (-1) and for a battle under sounds (-6), so start `champion` at -1 and lower it to -6 within its first 10 seconds. Both should be put on one clock "
             "(for example an `AudioStreamPlaylist`, an `AudioStreamInteractive` or a scheduled start), because starting on the `finished` signal can come some milliseconds late.", "",
             "### Sections (seconds)", "", *sections, "",
             "Moments in `transformation` for the picture: 7.50 silence, 8.00 the strike, 11.00, 14.00 and 17.00 impacts, 20.00 the full band, 36.00 `champion`.", "",
             "## Sounds", "",
             "Files are in `Sounds/` and end in `.ogg`. Pick a random variant, never the same twice in a row, and vary the pitch by about 4 percent. "
             "*Loudest at* is the time of the blow or the highest point, for sounds that need to be started a little before the picture. "
             "The files are leveled against each other already, so the volumes are only small corrections (0 when in doubt).", "",
             "Sounds marked as loops run without a seam from the last sample to the first (`foe_horde_1` is one of them). Start several copies of the same fire at random positions, "
             "so that they do not flicker together.", *sound_cues(), ""]
    (OUT / "CUES.md").write_text("\n".join(lines))


def write_sources():
    used = json.loads((SCRATCH / "used.json").read_text())
    files = {file for name in sounds.RECIPES for file in sounds.names_of(name)}
    by_pack = {}
    for file, names in used.items():
        if file in files:
            for name in names:
                by_pack.setdefault(name, set()).add(next(n for n in sounds.RECIPES if file in sounds.names_of(n)))
    lines = ["# Sources of the audio", "", "Generated by `Scripts/Support/Audio/notes.py`.", "",
             "The music is an original composition, written as notes in `Scripts/Support/Audio/music.py` and rendered with the recorded instruments below. "
             "The sounds are designed in `Scripts/Support/Audio/sounds.py`: layered and processed from the packs below and from synthesis. "
             "No downloaded file is shipped as it is, and none is stored in this repository; `fetch.py` downloads them again.", "",
             "Licenses were read on the pages and in the license files of the libraries on 2026-12-28. "
             "CC0 is the [Creative Commons Zero 1.0 public domain dedication](https://creativecommons.org/publicdomain/zero/1.0/).", "",
             "## Instruments", "", "| Library | Author | License | Used for | Address (commit) |", "| --- | --- | --- | --- | --- |"]
    for folder, (title, author, use) in LIBRARIES.items():
        repository, commit, _ = fetch.REPOSITORIES[folder]
        lines.append(f"| {title} | {author} | CC0 1.0 | {use} | https://github.com/{repository} ({commit}) |")
    lines += ["| FluidR3 GM sound font, patches Choir Aahs and Voice Oohs | Frank Wen, packaged by Toby Smithe | MIT | music: part of the choir | "
              "https://packages.ubuntu.com/noble/fluid-soundfont-gm |", "", MIT, "",
              "## Sound packs", "", "| Pack | Author | License | Used in | Page |", "| --- | --- | --- | --- | --- |"]
    for name, (_, title, author, page) in PACKS.items():
        assert name in by_pack, f"{name} is not used, remove it from packs.py"
        lines.append(f"| {title} | {author} | CC0 1.0 | {', '.join(sorted(by_pack[name]))} | {page} |")
    plain = sorted(name for name in sounds.RECIPES if not any(used.get(file) for file in sounds.names_of(name)))
    lines += ["",
              f"Made by synthesis alone: {', '.join(plain)}.", "",
              "## Tools", "", "Python with numpy, scipy, numba, soundfile (libsndfile), pyloudnorm and tinysoundfont. They only run while the files are made and are not shipped.", ""]
    (OUT / "SOURCES.md").write_text("\n".join(lines))


if __name__ == "__main__":
    write_cues()
    write_sources()
    print("CUES.md and SOURCES.md written")
