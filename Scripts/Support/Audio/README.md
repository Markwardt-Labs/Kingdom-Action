# Audio scripts

These scripts make everything in `Assets/Audio/`. The finished files are in the repository, so this is only needed to change them.

## Setting up

Everything downloaded or temporary goes to `.tools/audio/` (ignored by git, about 2 GB). Linux with `dpkg` and [uv](https://docs.astral.sh/uv/) is needed. From the repository root:

```sh
mkdir -p .tools/audio
uv venv .tools/audio/venv
uv pip install --python .tools/audio/venv/bin/python numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 numba==0.68.1 pyloudnorm matplotlib py7zr
uv pip install --python .tools/audio/venv/bin/python --no-deps tinysoundfont
.tools/audio/venv/bin/python -I -B Scripts/Support/Audio/fetch.py
```

## Making the files

```sh
.tools/audio/venv/bin/python -I -B Scripts/Support/Audio/music.py              # all music, or the names of pieces
.tools/audio/venv/bin/python -I -B Scripts/Support/Audio/sounds.py             # all sounds, or how their names start
.tools/audio/venv/bin/python -I -B Scripts/Support/Audio/check.py music --balance --pictures
.tools/audio/venv/bin/python -I -B Scripts/Support/Audio/check.py sounds
.tools/audio/venv/bin/python -I -B Scripts/Support/Audio/notes.py              # writes CUES.md and SOURCES.md
```

`-I` and `-B` keep Python from loading code out of the folder with the downloads and from leaving `__pycache__` folders here. `music.py --check` only reports notes that rub against the harmony, without rendering. The same scripts and downloads always give the same audio (only the random serial number inside each Ogg file differs). The first run measures the pitch of every instrument sample and keeps the result in `.tools/audio/samples.json`: delete that file after a change to how `sampler.py` measures. Do not start several pieces at once before it is complete.

## What is where

| File | What it does |
| --- | --- |
| `fetch.py`, `packs.py` | Download the instruments and the sound packs |
| `dsp.py` | Filters, reverbs, dynamics, loudness, saving |
| `synth.py` | Sounds made from nothing: rumbles, hums, thunder, fire, wind |
| `sampler.py` | Plays recorded instruments in tune |
| `guitar.py`, `drums.py`, `voices.py` | Electric guitars and amplifier, drums, choirs |
| `score.py` | Sequencer, mixer, mastering, harmony check |
| `music.py` | The compositions |
| `foley.py` | Takes, bends, layers and levels recordings for sounds |
| `sounds.py` | The recipes of all sounds and their suggested volumes |
| `check.py` | Measures finished files |
| `notes.py` | Writes `CUES.md` and `SOURCES.md` |
