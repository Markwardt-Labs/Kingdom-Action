"""The sound effect packs from OpenGameArt.org, all CC0 as stated on their pages (checked on 2026-12-28)."""

_FILES = "https://opengameart.org/sites/default/files/"
_PAGES = "https://opengameart.org/content/"


def _pack(title, author, page, *files):
    return ([_FILES + file for file in files], title, author, _PAGES + page)


# name of the scratch folder: (addresses, title, author, page)
PACKS = {
    "ken_interface": _pack("Interface Sounds", "Kenney", "interface-sounds", "kenney_interfaceSounds.zip"),
    "ken_scifi": _pack("Sci-Fi Sounds", "Kenney", "sci-fi-sounds", "sci-fi_sounds.zip"),
    "ken_rpg": _pack("50 RPG sound effects", "Kenney", "50-rpg-sound-effects", "RPGsounds_Kenney.zip"),
    "creature1": _pack("80 CC0 creature SFX", "rubberduck", "80-cc0-creature-sfx", "80-CC0-creature-SFX_0.zip"),
    "creature2": _pack("80 CC0 creture SFX #2", "rubberduck", "80-cc0-creture-sfx-2", "80-CC0-creature-sfx-2.zip"),
    "metalwood": _pack("100 CC0 metal and wood SFX", "rubberduck", "100-cc0-metal-and-wood-sfx", "100-CC0-wood-metal-SFX.zip"),
    "rpg80": _pack("80 CC0 RPG SFX", "rubberduck", "80-cc0-rpg-sfx", "80-CC0-RPG-SFX_0.zip"),
    "water40": _pack("40 CC0 water / splash / slime SFX", "rubberduck", "40-cc0-water-splash-slime-sfx", "water-splash-slime-sfx.zip"),
    "breaking": _pack("75 CC0 breaking / falling / hit sfx", "rubberduck", "75-cc0-breaking-falling-hit-sfx", "sfx_breaking_and_falling.zip"),
    "sfx100": _pack("100 CC0 SFX", "rubberduck", "100-cc0-sfx", "100-CC0-SFX_0.zip"),
    "sfx100b": _pack("100 CC0 SFX #2", "rubberduck", "100-cc0-sfx-2", "sfx_100_v2.zip"),
    "bangs": _pack("25 CC0 bang / firework SFX", "rubberduck", "25-cc0-bang-firework-sfx", "25-CC0-bang-sfx.zip"),
    "mandeath": _pack("grunts of male death and pain", "thebardofblasphemy", "grunts-male-death-and-pain", "death%20pain%20grunts.wav"),
    "manrpg": _pack("Voice Clip Pack - Male Adventurer RPG", "wolfwoot", "voice-clip-pack-male-adventurer-rpg", "RPG%20Male%20Adventurer.zip"),
    "womanrpg": _pack("Female RPG Voice Starter Pack", "cicifyre", "female-rpg-voice-starter-pack", "RPG%20Voice%20Starter%20Pack.zip"),
    "laughs": _pack("Maniacal Laughter Pack 1", "Nocturnal_Vanguard", "maniacal-laughter-pack-1", "maniacal_laughter_pack_1.ogg"),
    "swishes": _pack("Swishes Sound Pack", "artisticdude", "swishes-sound-pack", "swishes.zip"),
    "bamboo": _pack("Swish - bamboo stick weapon swhoshes", "qubodup", "swish-bamboo-stick-weapon-swhoshes", "swoshes.7z"),
    "swords20": _pack("20 Sword Sound Effects (Attacks and Clashes)", "StarNinjas", "20-sword-sound-effects-attacks-and-clashes",
                      "sword_clash_-_starninjas_0.zip", "sword_-_starninjas_1.zip"),
    "punches": _pack("37 hits/punches", "qubodup (Iwan Gabovitch), recorded by Independent.nu", "37-hitspunches",
                     "independent_nu_ljudbank-hits_and_punches.7z"),
    "steps2": _pack("Fantozzi's Footsteps (Grass/Sand & Stone)", "Fantozzi, submitted by qubodup", "fantozzis-footsteps-grasssand-stone",
                    "Fantozzi-footsteps.7z"),
    "fire1": _pack("Fireplace Sound loop", "PagDev", "fireplace-sound-loop", "fire.wav"),
    "monster1": _pack("Monster Sound Pack, Volume 1", "Ogrebane", "monster-sound-pack-volume-1", "monster-sounds-volume-2.zip"),
    "monster16": _pack("16 Monster Growls", "StarNinjas", "16-monster-growls", "monster_-_starninjas.zip"),
    "troll": _pack("Big scary troll sounds", "Darsycho", "big-scary-troll-sounds", "troll-roars_0.ogg", "troll-idle-noises_0.ogg",
                   "scrapped-troll-sounds.ogg"),
    "snarls": _pack("Monster snarls", "Darsycho", "monster-snarls", "monster-snarls_0.ogg", "monster-snarls-2_0.ogg",
                    "monsters-snarls-3_0.ogg", "monster-snarl-5.ogg", "monster-snarl-attack.ogg"),
    "bear": _pack("Bear Growls", "AntumDeluge", "bear-growls", "bear.zip"),
    "beast1": _pack("Animal or beast sounds", "pauliuw", "animal-or-beast-sounds", "beast_or_animal.7z"),
    "beast2": _pack("Monster or beast sounds", "pauliuw", "monster-or-beast-sounds", "monsters_or_beasts.7z"),
    "stonedoor": _pack("Stone Door", "bonebrah", "stone-door", "stone_door.ogg"),
    "rain": _pack("Rain + Long Thunder", "WuxiaScrub", "rain-long-thunder", "rain-thunder.ogg"),
}
