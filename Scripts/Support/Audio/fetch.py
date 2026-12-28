"""Downloads every sound source into the scratch folder (.tools/audio/src). Safe to run again: finished files are kept. See README.md.

Instrument samples come from GitHub at pinned commits, only the files that are used. Sound effect packs are archives from OpenGameArt.org,
the choir is played from a sound font out of the Ubuntu archive. See Assets/Audio/SOURCES.md for authors and licenses. Nothing downloaded
here is shipped as it is.

Run: python -I -B fetch.py [name of a repository, "choir" or "packs" ...]
"""
import concurrent.futures
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / ".tools" / "audio" / "src"
AGENT = {"User-Agent": "Mozilla/5.0 (asset fetch script)"}

# folder: (repository, commit, regular expression of the paths needed)
REPOSITORIES = {
    "guitars": ("sfzinstruments/karoryfer.black-and-green-guitars", "b3b3249d37",
                r"^LICENSE|^Samples/(green|black)/ord/.*_f_rr|^Samples/green/hammer|^Samples/(green|black)/(stac|fb)/"),
    "archtop": ("sfzinstruments/karoryfer.shinyguitar", "57243cca85", r"^LICENSE|^readme|^Samples/acoustic/.*_vl[234]_rr[1-3]"),
    "classical": ("freepats/spanish-classical-guitar", "6f4eb1b092", r"^LICENSE|^README|^samples/"),
    "bass": ("sfzinstruments/karoryfer.growlybass", "4f483268fc", r"^LICENSE|^sustain/.*_ff?_rr[1-3]"),
    "drums": ("sfzinstruments/karoryfer.big-rusty-drums", "f07ce00df3",
              r"^LICENSE|^Samples/(kick_24/(rc|sc)|snare_14/(center|rimshot|edge)|tom_\d\d/(center|mallet)|crash_17/(cr|choke|mallet)|"
              r"crash_sizzle_17/cr|china_18/(cn|choke)|ride_22/(rd|bl|ed)|hihat_14/(cl|tc|ho|open|qo|chik|lc))/"),
    "voice": ("sfzinstruments/legato_vocal_tutorial", "fac6461ee4", r"^LICENSE|^readme|^Samples/vowel_sustain/"),
    "vsco": ("sgossner/VSCO-2-CE", "52ceb82320",
             r"^LICENSE|^Strings/(Cello Section|Viola Section|Violin Section)/(susvib|susVib)/|^Strings/(Cello|Viola) Section/spic/|"
             r"^Strings/Violin Section/Trem/|^Strings/Solo Contrabass/(SusVib|Spic)/|^Strings/Solo Violin/Arco Vib/|^Brass/F Horn/sus/|"
             r"^Brass/Tenor Trombone/(sus|stac)/|^Brass/Tuba/sus/|^Woodwinds/Flute/susvib/|"
             r"^Percussion/(BDrumNewhit|Anvil_Hit1)[^/]+$|^Percussion/Timpani/"),
    "vcsl": ("sgossner/VCSL", "7f9e4b50cf",
             r"^LICENSE|Baroque Tenor Recorder/SusVib/|/Tubular Bells 1/|/Wine Glasses/Sustains/|/Gong 1/|/Suspended Cymbal 1/|"
             r"/Vibraphone/Bowed/|/Hand Chimes/|/Clash Cymbals 2/"),
}


def request(url, attempts=4):
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=120) as response:
                return response.read()
        except Exception as error:  # a flaky connection is tried again
            if attempt == attempts - 1:
                raise RuntimeError(f"{url}: {error}") from error
            time.sleep(1.5 * (attempt + 1))


def save(url, path):
    if path.exists():
        return 0
    data = request(url)
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_bytes(data)
    part.rename(path)
    return len(data)


def fetch_repository(name):
    repository, commit, pattern = REPOSITORIES[name]
    folder = SOURCE / name
    listing = folder / "tree.json"
    save(f"https://api.github.com/repos/{repository}/git/trees/{commit}?recursive=1", listing)
    paths = [entry["path"] for entry in json.loads(listing.read_text())["tree"] if entry["type"] == "blob" and re.search(pattern, entry["path"])]
    jobs = [(f"https://raw.githubusercontent.com/{repository}/{commit}/{urllib.parse.quote(path)}", folder / path) for path in paths]
    # A short commit does not resolve on the raw host, so the full one is read from the listing.
    full = json.loads(listing.read_text())["sha"]
    jobs = [(url.replace(f"/{commit}/", f"/{full}/", 1), path) for url, path in jobs]
    with concurrent.futures.ThreadPoolExecutor(16) as pool:
        size = sum(pool.map(lambda job: save(*job), jobs))
    print(f"{name}: {len(jobs)} files, {size / 1e6:.0f} MB new", flush=True)


def fetch_pack(name, urls):
    folder = SOURCE / "packs" / name
    if (folder / ".done").exists():
        return
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    for url in urls:
        file = folder / urllib.parse.unquote(url.rsplit("/", 1)[-1])
        save(url, file)
        if file.suffix in (".zip", ".7z"):
            # The archive tools refuse paths that lead out of the folder.
            if file.suffix == ".zip":
                with zipfile.ZipFile(file) as archive:
                    archive.extractall(folder)
            else:
                import py7zr
                with py7zr.SevenZipFile(file) as archive:
                    archive.extractall(folder)
            file.unlink()
    (folder / ".done").write_text("\n".join(urls))
    print(f"{name}: {sum(1 for p in folder.rglob('*') if p.is_file()) - 1} files", flush=True)


def fetch_packs():
    from packs import PACKS
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda item: fetch_pack(item[0], item[1][0]), PACKS.items()))


def fetch_choir():
    """The choirs of the FluidR3 GM sound font (MIT), written out as one long sample for every second semitone."""
    import numpy
    import soundfile
    import tinysoundfont
    folder = SOURCE / "gm"
    package = folder / "fluid.deb"
    save("http://archive.ubuntu.com/ubuntu/pool/universe/f/fluid-soundfont/fluid-soundfont-gm_3.1-5.3_all.deb", package)
    subprocess.run(["dpkg", "-x", str(package), str(folder / "x")], check=True)
    names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    for label, program in (("choir", 52), ("ooh", 53)):
        (folder / label).mkdir(exist_ok=True)
        for note in range(36, 86, 2):
            synth = tinysoundfont.Synth(samplerate=44100, gain=-6)
            synth.program_select(0, synth.sfload(str(folder / "x/usr/share/sounds/sf2/FluidR3_GM.sf2")), 0, program)
            synth.noteon(0, note, 100)
            sound = numpy.frombuffer(synth.generate(44100 * 9), numpy.float32).reshape(-1, 2)
            soundfile.write(str(folder / label / f"{label}_{names[note % 12]}{note // 12 - 1}.wav"), sound, 44100)
    print("gm: choir rendered", flush=True)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    wanted = sys.argv[1:] or [*REPOSITORIES, "choir", "packs"]
    for item in wanted:
        {"packs": fetch_packs, "choir": fetch_choir}.get(item, lambda: fetch_repository(item))()
