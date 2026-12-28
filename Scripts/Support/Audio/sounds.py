"""The sound effects of the prologue. Every recipe returns one finished mono sound, built from CC0 recordings (foley.py) and synthesis (synth.py).

A recipe is registered with its variants. It gets the number of the variant (from 1) and a seed of its own.

Run: python -I -B sounds.py [name or start of a name ...]
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import foley
import synth
from dsp import ROOT, SCRATCH, SR, compress, db, eq, fade, save, seconds, sweep
from foley import (bend, decay, dirt, fall, finish, finish_loop, layers, loop_of, looped, scatter, seed_of, space, speed, stretch, strike, swell,
                   take, unit)

OUT = ROOT / "Assets" / "Audio" / "Sounds"
RECIPES = {}  # name: (function, number of variants or None, loops)
VOLUMES = {}  # group: suggested volume in dB, used by notes.py


def sound(name, count=1, volume=0):
    """Registers a recipe that is saved as name_1, name_2 and so on."""
    def register(function):
        RECIPES[name] = (function, count, False)
        VOLUMES[name] = volume
        return function
    return register


def single(name, volume=0, loops=False):
    """Registers a recipe that is saved under exactly this name."""
    def register(function):
        RECIPES[name] = (function, None, loops)
        VOLUMES[name] = volume
        return function
    return register


def pick(items, number):
    return items[(number - 1) % len(items)]


# Shared materials -----------------------------------------------------------------------------------------------------------------

STONE_BITS = ["breaking/bfh1_rock_falling_04", "breaking/bfh1_rock_falling_05", "breaking/bfh1_rock_falling_06", "breaking/bfh1_rock_falling_07",
              "breaking/bfh1_rock_falling_08", "breaking/bfh1_rock_hit_01", "rpg80/stones_04", "rpg80/stones_01", "sfx100b/sfx100v2_stones_01",
              "sfx100b/sfx100v2_stones_03"]
STONE_BREAKS = ["breaking/bfh1_rock_breaking_01", "breaking/bfh1_rock_breaking_03", "breaking/bfh1_rock_falling_01", "rpg80/stones_02",
                "rpg80/stones_03", "breaking/bfh1_rock_falling_03"]
WOOD_CRACKS = ["breaking/bfh1_wood_breaking_01", "breaking/bfh1_wood_breaking_03", "breaking/bfh1_wood_breaking_04", "metalwood/wood_breaking_01",
               "metalwood/wood_breaking_02", "metalwood/wood_cracking_01", "metalwood/wood_cracking_03", "metalwood/wood_cracking_04"]


def pebbles(duration, count, seed, pitch=(-6, 2), spread="fall", loop=False, power=1.8):
    return scatter(duration, [take(n) for n in STONE_BITS], count, seed, pitch, spread, loop, power)


def rocks(duration, count, seed, pitch=(-12, -5), spread="fall", loop=False):
    return scatter(duration, [take(n) for n in STONE_BREAKS], count, seed, pitch, spread, loop, 1.2)


def thud(duration=0.2, start=130, end=60, seed=0, drive=1.6, click=0.15):
    return synth.boom(duration, start, end, seed, drive, click)


def metal(duration, base, seed, bright=0.6, damp=1.0, strike=0.3):
    """Struck iron: partials of a free bar and of a plate, the high ones die first."""
    random = np.random.default_rng(seed)
    parts = []
    for ratio in (1.0, 1.52, 2.76, 3.41, 4.18, 5.40, 6.73, 8.93, 11.4):
        f = base * ratio * random.uniform(0.98, 1.02)
        if f < 15000:
            parts.append((f, bright ** (ratio / 3.0) * random.uniform(0.6, 1.0), damp * 0.55 / ratio ** 0.7))
    x = synth.ring(duration, parts, seed, strike)
    return unit(x * swell(len(x), (0, 1), (0.55, 1), (1, 0)))


def crunch(seed, pitch=-3, count=7, duration=0.13):
    """Bone and gristle: a quick row of cracks."""
    return unit(scatter(duration + 0.12, [take(n) for n in WOOD_CRACKS], count, seed, (pitch - 3, pitch + 2), "fall", power=0.8))


def grit(duration, seed, low=500, high=5000, rough=38.0, looped_=False):
    """Stone dragged over stone: noise that sticks and slips."""
    n = seconds(duration)
    x = synth.noise(n, {60: -8, 200: 0, 900: -4, 3000: -12, 9000: -26, 20000: -50}, seed, looped_)
    slip = synth.wander(n, rough, seed + 1) ** 2.2 * synth.wander(n, 3.0, seed + 2, 0.35, 1)
    filtered = lambda *bands: looped(x, lambda y: eq(y, *bands)) if looped_ else eq(x, *bands)
    body = filtered(("lp", low)) * (0.45 + 0.55 * synth.wander(n, 9, seed + 3))
    return unit(body * 0.9 + filtered(("hp", low), ("lp", high)) * slip * 1.6)


def boot(number, pitch=0.0):
    return take("steps2/Fantozzi-Stone" + pick(["L1", "R1", "L2", "R2", "L3", "R3"], number), pitch=pitch)


def cloth(number, pitch=0.0):
    return take(pick(["ken_rpg/cloth1", "ken_rpg/cloth3", "ken_rpg/cloth4", "ken_rpg/cloth2"], number), pitch=pitch)


# Steps and body -------------------------------------------------------------------------------------------------------------------

@sound("step_stone", 6, volume=0)
def step_stone(i, seed):
    x = layers(0.4, (eq(boot(i, -1.5), ("hp", 110), ("lp", 6500)), 0, 0), (thud(0.12, 150, 80, seed), 0.004, -9),
               (pebbles(0.18, 3, seed, (-2, 4)), 0.04, -21))
    return finish(space(fall(x, 0.11, 0.05), "studio", -17, 0.25), -25, 0.12)


@sound("step_heavy", 6, volume=-3)
def step_heavy(i, seed):
    x = layers(0.55, (eq(boot(i, -5), ("hp", 60), ("lp", 5200)), 0, -1), (thud(0.26, 125, 46, seed, 2.2), 0.003, -1.5),
               (take("rpg80/item_stone_01" if i % 2 else "ken_rpg/footstep0" + str(i), pitch=-4), 0.005, -7), (pebbles(0.3, 6, seed), 0.05, -15))
    return finish(space(dirt(x, 1.5), "studio", -15, 0.3), -17.5, 0.14, color="impact", edge=3)


@sound("step_dirt", 4, volume=0)
def step_dirt(i, seed):
    x = layers(0.42, (eq(take("steps2/Fantozzi-Sand" + pick(["L1", "R1", "L2", "R3"], i), pitch=-3), ("lp", 4800), ("hp", 120)), 0, -2),
               (thud(0.14, 120, 62, seed), 0.006, -7))
    return finish(fall(x, 0.12, 0.09), -25, 0.1)


@sound("step_water", 4, volume=-1)
def step_water(i, seed):
    splash = take("water40/splash_" + pick(["06", "15", "02", "08"], i), pitch=pick([-3, -2, -4, -5], i))
    x = layers(0.6, (eq(splash, ("lp", 6000)), 0.015, -5), (take(f"sfx100b/sfx100v2_footstep_wet_0{(i - 1) % 3 + 1}", pitch=-3), 0, -3),
               (eq(boot(i, -4), ("lp", 1800)), 0, -8), (synth.bubbles(seconds(0.3), seed, 26, 350, 1300), 0.08, -13))
    return finish(space(fall(x, 0.17, 0.12), "studio", -15, 0.25), -23, 0.14)


@sound("land", 2, volume=-1)
def land(i, seed):
    x = layers(0.5, (boot(i, -3), 0, 0), (boot(i + 2, -4), 0.028, -2), (thud(0.2, 130, 58, seed), 0.004, -4), (cloth(i, -2), 0, -12))
    return finish(space(eq(x, ("lp", 6500)), "studio", -16, 0.25), -20, 0.14, color="impact", edge=3)


@sound("land_heavy", 2, volume=-2)
def land_heavy(i, seed):
    x = layers(1.0, (dirt(boot(i, -7), 2), 0, -2), (dirt(boot(i + 3, -8), 2), 0.03, -3), (synth.boom(0.6, 115, 36, seed, 2.6, 0.3), 0.002, 1),
               (take(pick(["breaking/bfh1_rock_breaking_01", "breaking/bfh1_rock_breaking_03"], i), pitch=-6), 0.01, -9),
               (pebbles(0.7, 16, seed), 0.06, -12), (cloth(i, -4), 0.0, -14))
    return finish(space(x, "hall", -17, 0.5), -12.5, 0.3, color="impact", edge=5)


@sound("jump", 2, volume=0)
def jump(i, seed):
    n = seconds(0.3)
    breath = eq(synth.noise(n, {200: -20, 600: 0, 1500: -3, 4000: -12, 12000: -24}, seed), ("pk", 750, 8, 3), ("pk", 1500, 6, 3))
    breath = unit(breath * swell(n, (0, 0), (0.12, 1), (0.45, 0.4), (1, 0)))
    x = layers(0.55, (cloth(i, 1), 0, 0), (unit(synth.whoosh(0.32, seed, 240, 1300, 0.4)), 0.03, -5), (breath, 0.0, -7), (boot(i, -3), 0, -11))
    return finish(x, -23, 0.12)


@sound("roll", 2, volume=-1)
def roll(i, seed):
    sand = take("steps2/Fantozzi-Sand" + pick(["R2", "L3"], i), pitch=-5)
    x = layers(0.9, (cloth(i, -3), 0, -1), (cloth(i + 1, -1), 0.22, -2), (take("ken_rpg/dropLeather", pitch=-2), 0.05, -3), (thud(0.2, 120, 60, seed), 0.09, -5),
               (thud(0.2, 105, 55, seed + 1), 0.27, -7), (eq(sand, ("lp", 3500)), 0.1, -9), (boot(i, -5), 0.46, -5),
               (unit(synth.whoosh(0.5, seed, 160, 800, 0.4)), 0, -9))
    return finish(space(x, "studio", -18, 0.2), -20, 0.15)


@sound("grab", 2, volume=-1)
def grab(i, seed):
    slap = eq(take("punches/hits/hit1" + pick(["0.mp3", "5.mp3"], i), pitch=1), ("hp", 150))
    x = layers(0.6, (slap, 0, -2), (boot(i + 3, 1), 0.008, -4), (take("ken_rpg/handleSmallLeather", pitch=-2), 0.03, -6), (thud(0.12, 160, 90, seed), 0, -8),
               (pebbles(0.42, 9, seed, (-2, 5)), 0.07, -11))
    return finish(space(x, "studio", -16, 0.25), -19, 0.15)


# Blades ---------------------------------------------------------------------------------------------------------------------------

@sound("swing", 4, volume=-1)
def swing(i, seed):
    air = unit(synth.whoosh(pick([0.26, 0.23, 0.29, 0.25], i), seed, 380, pick([2600, 3100, 2300, 2850], i), pick([0.45, 0.55, 0.5, 0.4], i), 1.2, 2.4, 0.4))
    edge = take("swords20/sword." + pick(["3", "4", "7", "2"], i), pitch=-3)
    x = layers(0.55, (air, 0, 0), (unit(take(f"bamboo/swosh-{pick(['12', '15', '17', '20'], i)}", pitch=2)), 0.04, -7), (eq(edge, ("lp", 9000)), 0.02, -17))
    return finish(x, -20, 0.08)


@sound("swing_heavy", 3, volume=-1)
def swing_heavy(i, seed):
    air = unit(synth.whoosh(pick([0.46, 0.42, 0.52], i), seed, 130, pick([1300, 1600, 1100], i), pick([0.55, 0.5, 0.6], i), 1.0, 2.2, 0.35))
    low = unit(synth.whoosh(0.5, seed + 5, 60, 320, 0.55, 1.0, 2.0, 0.1))
    x = layers(0.8, (air, 0, 0), (low, 0, -3), (take(f"bamboo/swosh-{pick(['16', '11', '07'], i)}", pitch=-7), 0.09, -5),
               (eq(take("swords20/sword." + pick(["10", "8", "1"], i), pitch=-6), ("lp", 6000)), 0.06, -17))
    return finish(dirt(x, 1.6), -15.5, 0.12)


HITS = (("20", "10", "03", "sword.3"), ("25", "13", "10", "sword.6"), ("29", "11", "08", "sword.7"), ("34", "15", "05", "sword.4"), ("27", "12", "09", "sword.2"))


def flesh(i, seed, size=0.0):
    """Body, bone, wet and steel in one blow."""
    body, slap, wet, edge = pick(HITS, i)
    return [(dirt(strike(f"punches/hits/hit{body}.mp3", -2 - size), 2.6), 0, 0),
            (dirt(strike(f"punches/hits/hit{slap}.mp3", -size / 2), 3.0, 200), 0.002, -3),
            (dirt(crunch(seed, -3 - size), 2.2, 300, 9000), 0.006, -2.5),
            (dirt(take(f"water40/slime_{wet}", pitch=-3 - size), 2.0, 250, 6500), 0.022, -7),
            (eq(strike(f"swords20/{edge}", -4 - size, 0.02), ("hp", 1500), ("lp", 9000)), 0, -13)]


@sound("hit_flesh", 5, volume=0)
def hit_flesh(i, seed):
    x = layers(0.7, *flesh(i, seed), (synth.boom(0.3, 170, 52, seed, 2.4, 0.3), 0, -2))
    return finish(space(dirt(fall(x, 0.15, 0.09), 1.9), "studio", -14, 0.2), -10.5, 0.12, color="impact", edge=6)


@sound("hit_heavy", 3, volume=0)
def hit_heavy(i, seed):
    x = layers(1.4, *flesh(i + 1, seed, 3.0), (synth.boom(0.95, 150, 34, seed, 3.2, 0.5), 0, 1.5),
               (dirt(strike("bangs/cannon_0" + pick(["1", "4", "3"], i), -5), 2.2, high=5000), 0.004, -3.5),
               (dirt(crunch(seed + 7, -8, 9, 0.2), 2.5, 150, 7000), 0.03, -2), (unit(rocks(0.5, 4, seed)), 0.05, -11))
    return finish(space(dirt(fall(x, 0.3, 0.12), 2.2), "hall", -15, 0.5), -7.5, 0.3, color="impact", edge=6)


@sound("block", 4, volume=-1)
def block(i, seed):
    clash = strike("swords20/sword_clash." + pick(["1", "3", "10", "4"], i), pick([-3, -4, -2, -3], i), 0.002)
    x = layers(1.3, (dirt(clash, 2.2, high=11000), 0, 0), (metal(1.2, pick([610, 540, 690, 575], i), seed, 0.75, 1.25), 0, -4),
               (metal(0.9, pick([1420, 1270, 1610, 1350], i), seed + 1, 0.6, 0.8), 0.003, -9), (thud(0.2, 190, 80, seed, 2.2, 0.4), 0, -3),
               (take(pick(["breaking/bfh1_metal_hit_03", "breaking/bfh1_metal_hit_04"], i), pitch=-3), 0, -5))
    return finish(space(x, "hall", -20, 0.4), -12, 0.35, color="steel", edge=5)


@sound("guard_break", 1, volume=0)
def guard_break(i, seed):
    x = layers(1.8, (dirt(strike("swords20/sword_clash.1", -5, 0.002), 3.0), 0, 0), (dirt(strike("metalwood/metal_slam_01", -4), 2.5), 0, -1),
               (synth.boom(0.7, 180, 42, seed, 3.0, 0.5), 0, 0.5), (bend(metal(1.5, 480, seed, 0.8, 1.6), 1.5, -5, 0.6), 0.004, -4),
               (take("breaking/bfh1_metal_falling_02", pitch=-4), 0.16, -8), (dirt(crunch(seed, -5), 2), 0.01, -7), (unit(synth.whoosh(0.5, seed, 200, 2200, 0.15)), 0, -8))
    return finish(space(dirt(x, 1.6), "hall", -17, 0.6), -8.5, 0.4, color="steel", edge=5)


@sound("sword_draw", 1, volume=-1)
def sword_draw(i, seed):
    slide = take("swords20/sword.10", pitch=-4)
    x = layers(1.5, (eq(slide, ("lp", 10000)), 0, 0), (eq(take("ken_rpg/drawKnife2", pitch=-5), ("hp", 300)), 0, -5), (metal(1.0, 1180, seed, 0.8, 1.2, 0.05), 0.42, -10),
               (metal(0.9, 1770, seed + 1, 0.7, 1.0, 0.0), 0.44, -14))
    return finish(space(x, "studio", -17, 0.3), -18, 0.35)


@sound("sword_plant", 1, volume=-1)
def sword_plant(i, seed):
    n = seconds(1.1)
    shiver = metal(1.1, 310, seed, 0.65, 1.3, 0.1) * (0.55 + 0.45 * np.cos(2 * np.pi * 17 * np.arange(n) / SR * (1 + 0.15 * np.arange(n) / n)))
    x = layers(1.6, (synth.boom(0.45, 165, 48, seed, 2.4, 0.3), 0, 0), (dirt(take("steps2/Fantozzi-SandL1", pitch=-7), 1.8, high=4500), 0, -3),
               (take("breaking/bfh1_wood_hit_02", pitch=-5), 0, -4), (take("swords20/sword_clash.5", pitch=-5), 0, -9), (shiver.astype(np.float32), 0.01, -8),
               (pebbles(0.6, 8, seed, (-4, 1)), 0.07, -13))
    return finish(space(x, "studio", -17, 0.3), -13, 0.35, color="impact", edge=4)


@sound("hit_stone", 2, volume=-2)
def hit_stone(i, seed):
    x = layers(1.1, (dirt(take("swords20/sword_clash." + pick(["9", "7"], i), pitch=-2), 2), 0, -1), (take(pick(STONE_BREAKS, i), pitch=-3), 0, -2),
               (metal(0.6, pick([980, 1130], i), seed, 0.6, 0.45), 0, -9), (thud(0.18, 170, 75, seed, 2, 0.3), 0, -5), (pebbles(0.8, 14, seed, (-3, 4)), 0.05, -9))
    return finish(space(x, "studio", -14, 0.35), -14, 0.25, color="steel", edge=4)


# Voices ---------------------------------------------------------------------------------------------------------------------------

def throat(x, body=2.0, drive=1.5, amount=-18.0, low=85):
    """Evens out a voice, gives it chest and grain, and puts it into the room."""
    x = eq(x, ("hp", low), ("pk", 190, body, 0.9), ("pk", 2700, 2.5, 0.8), ("hs", 7000, -2))
    x = fade(compress(unit(x), -18, 3, 0.004, 0.09), 0.002, min(0.09, len(x) / SR * 0.3))
    return space(dirt(x, drive, bias=0.05), "studio", amount, 0.25)


@sound("man_effort", 5, volume=-2)
def man_effort(i, seed):
    name, pitch = pick([("attack5", -3.5), ("attackbig4", -4.5), ("attack8", -3.5), ("attackbig3", -5.5), ("attack2", -6)], i)
    return finish(throat(take("manrpg/" + name, pitch=pitch)), -17, 0.08)


@sound("man_hurt", 4, volume=-2)
def man_hurt(i, seed):
    name, pitch = pick([("hurt0", -4.5), ("hurt6", -5), ("hurt4", -5.5), ("hurt9", -2)], i)
    return finish(throat(take("manrpg/" + name, pitch=pitch)), -16, 0.1)


@sound("man_death", 3, volume=-1)
def man_death(i, seed):
    name, start, end, pitch = pick([("mandeath/death pain grunts", 35.95, 37.3, -3), ("mandeath/death pain grunts", 3.93, 5.75, -4.5), ("mandeath/death pain grunts", 47.36, 48.86, -5.5)], i)
    x = bend(take(name, start, end), pitch + 0.5, pitch - 2.5, 1.5)
    x = throat(x, 2.5)
    return finish(x * swell(len(x), (0, 0.7), (0.1, 1), (0.35, 0.8), (0.65, 0.35), (0.85, 0.08), (1, 0)), -15.5, 0.3)


@sound("man_roar", 1, volume=0)
def man_roar(i, seed):
    scream = bend(take("mandeath/death pain grunts", 14.43, 16.1), -5.0, -7.0, 2.0)
    scream = stretch(scream, 2.65 * SR / len(scream))
    second = bend(take("mandeath/death pain grunts", 35.95, 37.3), -6.5, -8.5)
    second = stretch(second, 2.4 * SR / len(second))
    push = take("manrpg/attackbig0", pitch=-4)
    beast = take("beast2/Beast Growl 3", pitch=-3)
    beast = beast[:seconds(2.6)] * swell(min(len(beast), seconds(2.6)), (0, 0.3), (0.2, 1), (0.75, 0.9), (1, 0))
    n = len(scream)
    scream = scream * swell(n, (0, 0.55), (0.18, 1), (0.7, 0.95), (1, 0.0))
    voice = layers(2.9, (scream, 0.05, 0), (second, 0.08, -5), (push, 0, -8), (dirt(beast, 2.5, 60, 2500), 0.05, -6))
    voice = eq(voice, ("hp", 70), ("pk", 160, 3.5, 0.8), ("pk", 2400, 3, 0.8))
    voice = dirt(compress(unit(voice), -20, 4, 0.006, 0.12), 2.6) * swell(len(voice), (0, 0.6), (0.1, 1), (0.35, 0.85), (0.6, 1), (0.85, 0.6), (1, 0))
    return finish(space(voice, "hall", -11, 1.3), -8.5, 0.9)


# Monsters -------------------------------------------------------------------------------------------------------------------------

def beast(x, drive=2.2, amount=-17.0, low=55):
    x = eq(x, ("hp", low), ("pk", 140, 3, 0.8), ("pk", 1900, 2, 0.8))
    x = dirt(compress(unit(x), -20, 3.5, 0.004, 0.08), drive, high=8500)
    return space(fade(x, 0.003, min(0.6, len(x) / SR * 0.45)), "studio", amount, 0.3)


@sound("foe_growl", 4, volume=-2)
def foe_growl(i, seed):
    file, start, end, pitch = pick([("snarls/monster-snarl-5", 2.0, 3.46, -3), ("snarls/monster-snarl-5", 6.28, 8.05, -4), ("snarls/monster-snarl-5", 10.95, 12.3, -2),
                                    ("snarls/monsters-snarls-3_0", 12.7, 14.88, -2)], i)
    low = pick([("beast2/Beast Growl 1", None, None), ("troll/troll-idle-noises_0", 14.1, 15.7), ("beast1/Voice", None, None), ("troll/troll-idle-noises_0", 9.9, 11.7)], i)
    x = layers(2.2, (take(file, start, end, pitch), 0, 0), (take(*low, pitch=-1), 0.05, -3))
    return finish(beast(x), -18, 0.3, color="beast")


@sound("foe_attack", 4, volume=-2)
def foe_attack(i, seed):
    start, end, pitch, other = pick([(0.05, 0.95, -1, "creature2/roar_05"), (3.38, 4.18, -3, "creature1/troll_02"), (5.16, 6.0, -2, "creature2/roar_06"),
                                     (8.95, 9.75, -4, "creature2/monster_20")], i)
    x = layers(1.3, (take("snarls/monster-snarl-attack", start, end, pitch), 0, 0), (take(other, pitch=-3), 0, -4),
               (take(pick(["monster16/monster.4", "monster16/monster.5", "monster16/monster.3", "monster16/monster.7"], i), pitch=-3), 0.01, -6))
    return finish(beast(fall(x, 0.3, 0.45), 2.8), -14, 0.15)


@sound("foe_hurt", 4, volume=-2)
def foe_hurt(i, seed):
    name, pitch, other = pick([("monster16/monster.1", -3, "creature2/die_01"), ("monster1/Monster-3", -4, "rpg80/creature_hurt_01"), ("monster16/monster.3", -2, "creature1/hurt_05"),
                               ("monster1/Monster-1", -5, "creature2/die_03")], i)
    x = layers(0.9, (take(name, pitch=pitch), 0, 0), (take(other, pitch=-4), 0, -5))
    return finish(beast(fall(x, 0.2, 0.28), 2.5), -15, 0.12)


@sound("foe_death", 4, volume=-1)
def foe_death(i, seed):
    file, start, end, low = pick([("monster16/monster.9", None, None, "creature2/monster_20"), ("snarls/monsters-snarls-3_0", 9.47, 11.0, "rpg80/creature_die_01"),
                                  ("monster16/monster.8", None, None, "creature2/roar_05"), ("snarls/monster-snarl-attack", 12.6, 13.9, "beast2/Dieing Beast")], i)
    x = layers(2.6, (bend(take(file, start, end), 0, -8, 1.4), 0, 0), (bend(take(low), -3, -9), 0.03, -4))
    return finish(beast(x * swell(len(x), (0, 1), (0.45, 0.9), (0.85, 0.2), (1, 0)), 2.4, -15), -14.5, 0.4)


@single("foe_horde_1", volume=-8, loops=True)
def foe_horde(i, seed):
    voices = [take("snarls/monster-snarl-5", a, b) for a, b in ((0.3, 1.56), (4.0, 5.67), (8.9, 10.2), (13.0, 14.4), (17.0, 18.5))]
    voices += [take("snarls/monster-snarl-attack", a, b) for a, b in ((1.6, 2.84), (6.7, 7.7), (10.6, 11.8), (14.2, 15.6))]
    voices += [take(n) for n in ("creature2/roar_05", "creature2/roar_06", "beast2/Beast Growl 1", "beast2/Beast Growl 5", "monster16/monster.11", "beast1/Voice 3", "creature2/monster_20")]
    voices = [v / (np.sqrt(np.mean(v ** 2)) * 6 + 1e-6) for v in voices]
    crowd = scatter(14.0, voices, 95, seed, (-8, 0), "even", True, 0.9)
    feet = scatter(14.0, [boot(k, -9) for k in range(1, 7)] + [thud(0.25, 90, 45, k) for k in range(3)], 260, seed + 1, (-3, 2), "even", True, 1.2)
    clank = scatter(14.0, [take(n) for n in ("rpg80/chain_03", "metalwood/metal_falling_01", "sfx100/metal_05", "breaking/bfh1_metal_falling_01")], 22, seed + 2, (-9, -4), "even", True, 1.5)
    x = crowd / crowd.std() + 0.5 * feet / feet.std() + 0.22 * clank / clank.std()
    x = looped(x.astype(np.float32), lambda y: compress(eq(y / 8, ("hp", 60), ("lp", 1500), ("lp", 3200)), -22, 3, 0.02, 0.3))
    return finish_loop(space(x, "temple", 0, loop=True), -20)


def horns(notes, duration, seed, instruments=("horn", "trombone"), layer=1.0, drive=1.0, drift=0.08):
    """A few brass players on each note of [(MIDI note, start, length)], a little apart from each other."""
    import sampler
    random = np.random.default_rng(seed)
    recent = []
    out = np.zeros(seconds(duration), np.float32)
    foley.used.add("vsco")
    for note, start, length in notes:
        for name in instruments:
            for _ in range(2):
                y = sampler.play(name, note + random.normal(0, drift), length + random.uniform(-0.04, 0.08), layer, random, recent)
                y = y if y.ndim == 1 else y.mean(1)
                foley.add(out, y / (np.abs(y).max() + 1e-9), seconds(start + random.uniform(0, 0.05)), random.uniform(0.7, 1))
    return dirt(out, drive) if drive > 1 else unit(out)


@sound("war_horn", 1, volume=-3)
def war_horn(i, seed):
    x = horns([(38, 0, 1.7), (39, 1.6, 2.6), (26, 0, 4.0)], 5.4, seed, ("tuba", "trombone"), 1.0, 3.0, 0.14)
    n = len(x)
    rattle = 1 - 0.3 * synth.wander(n, 24, seed)
    x = eq(x * rattle * swell(n, (0, 0.2), (0.12, 0.8), (0.55, 1), (0.8, 0.7), (1, 0)), ("lp", 1300), ("hp", 55), ("pk", 330, 4, 1))
    return finish(space(x, "temple", -1, 3.0), -17, 2.2)


# Women ----------------------------------------------------------------------------------------------------------------------------

@sound("woman_effort", 5, volume=-2)
def woman_effort(i, seed):
    name = pick(["attack1", "attack2", "jump2", "attack3", "damaged3"], i)
    return finish(throat(take("womanrpg/Type 2/" + name, pitch=-1), 1.0, 1.2, -19, 130), -17.5, 0.08)


@sound("woman_laugh", 2, volume=-3)
def woman_laugh(i, seed):
    start, end = pick([(4.25, 6.62), (10.95, 12.15)], i)
    return finish(throat(take("laughs/maniacal_laughter_pack_1", start, end, 0), 0.5, 1.1, -16, 130), -17, 0.25)


# The temple -----------------------------------------------------------------------------------------------------------------------

@sound("door_stone", 1, volume=0)
def door_stone(i, seed):
    n = seconds(3.3)
    drag = grit(3.3, seed, 380, 3600, 30) * swell(n, (0, 0), (0.06, 0.8), (0.3, 1), (0.6, 0.85), (0.93, 1), (1, 0))
    real = loop_of(take("stonedoor/stone_door", 0.25, 1.3, -5), 3.3, 0.35) * swell(n, (0, 0), (0.05, 1), (0.95, 1), (1, 0))
    low = synth.rumble(n, seed, low=32, high=110) * swell(n, (0, 0), (0.1, 1), (0.9, 0.9), (1, 0))
    groan = eq(synth.noise(n, {60: 0, 400: -10, 2000: -40, 20000: -80}, seed + 4), ("bp", 92, 14)) * swell(n, (0, 0), (0.3, 1), (0.6, 0.3), (0.85, 1), (1, 0))
    x = layers(4.2, (drag, 0.06, -4), (unit(real), 0.04, -3), (unit(low), 0, -5), (unit(groan), 0.05, -7), (synth.boom(0.5, 110, 42, seed, 2.2, 0.3), 0, -4),
               (take("rpg80/item_stone_01", pitch=-8), 0.0, -4), (pebbles(3.0, 55, seed, (-6, 1), "even"), 0.15, -14),
               (synth.boom(0.9, 95, 34, seed + 1, 2.5, 0.35), 3.3, -1), (take("sfx100/slam_02", pitch=-7), 3.3, -5))
    return finish(space(x, "hall", -13, 1.4), -13, 0.9, color="stone")


@sound("door_slam", 1, volume=0)
def door_slam(i, seed):
    x = layers(2.2, (synth.boom(1.7, 120, 31, seed, 3.0, 0.5), 0, 0), (dirt(take("sfx100/slam_06", pitch=-8), 2.5), 0, -2), (dirt(take("ken_rpg/doorClose_4", pitch=-7), 2), 0.004, -3),
               (dirt(take("sfx100/metal_08", pitch=-9), 1.8, high=4000), 0.006, -5), (unit(rocks(0.8, 6, seed)), 0.02, -9), (take("rpg80/chain_03", pitch=-9), 0.12, -17),
               (pebbles(1.6, 30, seed), 0.1, -15))
    return finish(space(dirt(x, 1.7), "temple", -12, 2.0), -7, 1.5, color="stone", edge=5)


@sound("door_break", 1, volume=0)
def door_break(i, seed):
    wood = [take(n) for n in WOOD_CRACKS + ["metalwood/wood_falling_01", "metalwood/wood_falling_05", "breaking/bfh1_wood_falling_01", "metalwood/wood_slam_02"]]
    x = layers(3.0, (synth.boom(1.5, 140, 32, seed, 3.4, 0.6), 0, 0), (dirt(strike("bangs/cannon_01", -6), 2.5), 0, -1.5), (dirt(scatter(0.7, wood, 22, seed, (-10, -4), power=0.8), 3), 0, -1),
               (dirt(strike("metalwood/metal_slam_01", -6), 2), 0.02, -5), (scatter(2.2, wood, 34, seed + 1, (-9, -2)), 0.2, -5), (unit(rocks(1.6, 10, seed)), 0.05, -8),
               (take("breaking/bfh1_metal_falling_01", pitch=-6), 0.45, -10), (pebbles(2.2, 40, seed), 0.2, -14))
    return finish(space(dirt(x, 1.8), "hall", -13, 1.0), -6.5, 1.0, color="impact", edge=5)


@sound("beam", 1, volume=-1)
def beam(i, seed):
    def knock(k):
        return layers(0.8, (dirt(take("metalwood/wood_slam_0" + pick(["4", "3"], k), pitch=-8), 2.2), 0, 0), (synth.boom(0.5, 135, 48, seed + k, 2.4, 0.3), 0, -1),
                      (take("metalwood/wood_close_01", pitch=-7), 0, -4), (take("breaking/bfh1_wood_hit_03", pitch=-6), 0.004, -5))
    x = layers(1.6, (knock(1), 0.1, 0), (knock(2), 0.27, -7), (dirt(take("sfx100/metal_09", pitch=-5), 1.8), 0.11, -8), (metal(0.7, 260, seed, 0.6, 0.5), 0.11, -14),
               (stretch(take("ken_rpg/creak3", pitch=-10), 1.2), 0, -15))
    return finish(space(x, "hall", -16, 0.8), -11, 0.5, color="impact", edge=5)


@sound("grate", 1, volume=0)
def grate(i, seed):
    iron = [take(n) for n in ("breaking/bfh1_metal_falling_01", "breaking/bfh1_metal_falling_02", "metalwood/metal_falling_01", "sfx100/metal_05", "sfx100/metal_12", "sfx100/metal_08")]
    x = layers(2.8, (synth.boom(1.2, 150, 36, seed, 3.0, 0.6), 0, 0), (dirt(strike("metalwood/metal_slam_01", -5), 2.6), 0, -1), (metal(1.8, 185, seed, 0.85, 1.7), 0.003, -5),
               (dirt(take("swords20/sword_clash.4", pitch=-9), 2), 0, -5), (dirt(rocks(1.2, 14, seed), 2), 0.01, -3), (scatter(1.7, iron, 9, seed, (-9, -4)), 0.12, -5), (pebbles(2.0, 40, seed), 0.1, -12))
    return finish(space(dirt(x, 1.7), "hall", -13, 1.0), -7, 0.9, color="impact", edge=5)


@sound("quake", 1, volume=0)
def quake(i, seed):
    n = seconds(3.1)
    low = synth.rumble(n, seed, low=26, high=130) * swell(n, (0, 0), (0.08, 1), (0.45, 0.8), (1, 0))
    x = layers(3.4, (dirt(low, 2.6), 0, 0), (synth.boom(1.3, 90, 28, seed, 2.6, 0.2), 0.05, -1), (synth.boom(1.0, 80, 30, seed + 1, 2.4, 0.2), 0.9, -5),
               (grit(3.0, seed, 300, 2200, 14) * swell(seconds(3.0), (0, 0), (0.1, 1), (1, 0)), 0, -8), (rocks(2.8, 22, seed, (-14, -7)), 0.1, -7), (pebbles(3.0, 90, seed), 0.1, -11))
    return finish(space(x, "temple", -13, 1.0), -9, 1.2, color="stone")


@single("quake_loop", volume=-6, loops=True)
def quake_loop(i, seed):
    n = seconds(10)
    low = synth.rumble(n, seed, True, 26, 130)
    far = scatter(10, [synth.boom(1.2, 80, 28, k, 2.0, 0.1) for k in range(3)], 9, seed, (-3, 2), "even", True, 0.8)
    x = unit(low) + 0.55 * unit(far) + 0.28 * unit(rocks(10, 30, seed, (-15, -7), "even", True)) + 0.2 * unit(pebbles(10, 170, seed, (-6, 1), "even", True))
    x += 0.16 * grit(10, seed, 300, 2000, 12, True)
    x = looped(x.astype(np.float32), lambda y: foley.tone(dirt(y, 1.8), "stone"))
    return finish_loop(space(x, "hall", -9, loop=True), -17)


@sound("rock_fall", 4, volume=-1)
def rock_fall(i, seed):
    size = pick([-9, -11, -8, -12], i)
    items = [(synth.boom(0.9, 120, 36, seed, 2.6, 0.3), 0, -1), (dirt(take(pick(STONE_BREAKS, i), pitch=size), 2.2), 0, 0),
             (dirt(take(pick(STONE_BREAKS, i + 2), pitch=size + 2), 2), pick([0.13, 0.2, 0.1, 0.24], i), -4), (synth.boom(0.5, 110, 42, seed + 1, 2, 0.2), pick([0.13, 0.2, 0.1, 0.24], i), -6),
             (rocks(1.3, 9, seed, (size, size + 5)), 0.12, -6), (pebbles(1.7, 40, seed), 0.08, -10)]
    return finish(space(layers(2.2, *items), "hall", -14, 0.9), -10, 0.7, color="stone", edge=4)


@sound("crumble", 3, volume=-1)
def crumble(i, seed):
    n = seconds(1.6)
    low = synth.rumble(n, seed, low=35, high=160) * swell(n, (0, 0.2), (0.25, 1), (1, 0))
    x = layers(2.0, (dirt(take(pick(["breaking/bfh1_rock_breaking_03", "breaking/bfh1_rock_breaking_01", "rpg80/stones_03"], i), pitch=-6), 2.4), 0, 0), (thud(0.4, 130, 50, seed, 2.2, 0.4), 0, -2),
               (unit(low), 0.08, -5), (dirt(rocks(1.5, 18, seed, (-11, -4)), 1.8), 0.1, -2), (pebbles(1.8, 90, seed, (-7, 2)), 0.06, -6),
               (grit(1.4, seed, 500, 3000, 22) * swell(seconds(1.4), (0, 0), (0.2, 1), (1, 0)), 0.05, -11))
    return finish(space(x, "hall", -15, 0.8), -11, 0.6, color="stone", edge=3)


@sound("blade_swing", 2, volume=-1)
def blade_swing(i, seed):
    length = pick([1.25, 1.1], i)
    n = seconds(length)
    air = synth.whoosh(length, seed, 75, 620, 0.5, 0.9, 2.0, 0.3)
    edge = synth.whoosh(length, seed + 3, 900, 3400, 0.5, 2.5, 5.0, 0.1)
    sing = metal(length, 142, seed, 0.75, 6.0, 0) * swell(n, (0, 0), (0.5, 1), (1, 0)) ** 2
    x = layers(length + 0.4, (unit(air), 0, 0), (unit(edge), 0, -10), (unit(sing), 0, -13), (stretch(take("ken_rpg/creak1", 0.24, 0.54, -12), 1.7), 0.0, -14), (take("rpg80/chain_02", pitch=-10), 0.1, -22))
    return finish(space(dirt(x, 1.5), "hall", -13, 0.7), -13, 0.4)


@sound("dart", 2, volume=-2)
def dart(i, seed):
    n = seconds(0.34)
    whistle = sweep(synth.noise(n, {100: 0, 20000: 0}, seed), 5200 * 2 ** (-1.4 * np.linspace(0, 1, n)), 5, "bp") * decay(n, 0.08, 0.01)
    x = layers(0.7, (eq(take("sfx100b/sfx100v2_air_03", pitch=-2), ("lp", 8000)), 0, -2), (take("sfx100/plop_01", pitch=pick([-4, -6], i)), 0, -4), (thud(0.12, 260, 110, seed, 2, 0.5), 0, -3),
               (unit(whistle), 0.01, -4), (take("metalwood/wood_hit_02", pitch=-2), 0.0, -9))
    return finish(space(fall(x, 0.13, 0.12), "studio", -14, 0.3), -15, 0.15)


@sound("spikes", 1, volume=-1)
def spikes(i, seed):
    x = layers(1.3, (dirt(strike("metalwood/metal_slam_01", -3), 2), 0, -2), (synth.boom(0.35, 150, 55, seed, 2.4, 0.4), 0, -2), (take("swords20/sword.8", pitch=-3), 0.02, -1), (take("swords20/sword.6", pitch=-5), 0.045, -3),
               (take("swords20/sword.4", pitch=-2), 0.07, -5), (metal(0.8, 820, seed, 0.8, 0.8), 0.09, -7), (take("rpg80/item_stone_01", pitch=-5), 0, -5), (pebbles(0.6, 10, seed), 0.08, -14))
    return finish(space(x, "hall", -16, 0.5), -11.5, 0.3, color="steel", edge=4)


@sound("chain", 3, volume=-1)
def chain(i, seed):
    links = [take(n) for n in ("rpg80/chain_01", "rpg80/chain_02", "rpg80/chain_03", "breaking/bfh1_metal_falling_03", "breaking/bfh1_metal_falling_05")]
    x = layers(1.5, (take(f"rpg80/chain_0{i}", pitch=-6), 0, 0), (scatter(0.9, links[:3], 4, seed, (-10, -6)), 0.05, -3), (scatter(0.9, links[3:], 5, seed + 1, (-14, -8)), 0, -9),
               (metal(0.7, pick([420, 380, 460], i), seed, 0.6, 0.5), 0.02, -17))
    return finish(space(eq(x, ("lp", 7500)), "hall", -18, 0.5), -20, 0.35)


@sound("lever", 1, volume=-2)
def lever(i, seed):
    ticks = [take(n, pitch=-5) for n in ("rpg80/lock_02", "ken_rpg/metalLatch", "metalwood/hammer_04")]
    x = layers(1.5, *[(ticks[k % 3], 0.07 + 0.075 * k, -9 + k * 0.6) for k in range(6)], (stretch(take("ken_rpg/creak3", pitch=-7), 2.2), 0.0, -11), (dirt(strike("metalwood/metal_slam_01", -2), 2), 0.56, -1),
               (thud(0.35, 150, 55, seed, 2.2, 0.3), 0.56, -2), (take("sfx100/metal_07", pitch=-6), 0.565, -5), (take("rpg80/chain_01", pitch=-8), 0.62, -15))
    return finish(space(x, "hall", -18, 0.6), -15, 0.4, color="impact", edge=3)


def blaze(duration, seed, crackle, body, size, real, snaps, flicker):
    """A steady fire: drawn flames that breathe, a recorded fire under it, and snapping twigs. flicker is how much the flames flap."""
    n = seconds(duration)
    fire = synth.flames(n, seed, crackle, body, True, size)
    flap = synth.wander(n, 8, seed + 20) * 0.6 + synth.wander(n, 2.2, seed + 21) * 0.4
    fire = fire / fire.std() * (1 - flicker + flicker * 2 * flap ** 1.5)
    recorded = loop_of(take("fire1/fire", 3, 3 + duration + 3), duration, 1.5)
    recorded = looped(recorded, lambda y: eq(y, ("hp", 110), ("hs", 1800, 14)))
    dry = [take(n) for n in WOOD_CRACKS + ["breaking/bfh1_wood_breaking_02", "sfx100b/sfx100v2_stones_01"]]
    twigs = scatter(duration, dry, int(snaps * duration), seed, (-1, 9), "even", True, 4.0) + 0.4 * scatter(duration, dry[5:9], int(snaps * 3 * duration), seed + 1, (4, 14), "even", True, 2.5)
    mixed = fire + db(real) * recorded / recorded.std() + twigs * 7
    return looped(mixed.astype(np.float32), lambda y: eq(y, ("hp", 40), ("pk", 130, -3, 0.8), ("lp", 12000)))


@single("torch_loop", volume=-4, loops=True)
def torch_loop(i, seed):
    return finish_loop(blaze(8, seed, 7, 1.0, 0.7, -8, 1.5, 0.75), -30, -8)


@single("brazier_loop", volume=-3, loops=True)
def brazier_loop(i, seed):
    return finish_loop(blaze(12, seed, 9, 1.4, 1.8, -5, 2.5, 0.5), -26, -6)


@single("campfire_loop", volume=-2, loops=True)
def campfire_loop(i, seed):
    return finish_loop(blaze(16, seed, 13, 0.7, 1.0, -2, 6.0, 0.55), -28, -6)


def drop(seed, note, size=1.0):
    n = seconds(0.16 * size)
    t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * np.cumsum(note * (1 + 0.55 * np.clip(t / (0.05 * size), 0, 1) ** 1.5)) / SR) * np.exp(-t / (0.026 * size)) * np.clip(t / 0.0015, 0, 1)
    tick = synth.noise(n, {500: -12, 2500: 0, 8000: -8, 20000: -30}, seed) * np.exp(-t / 0.0022)
    return (tone + 0.22 * tick).astype(np.float32)


@sound("drip", 4, volume=-3)
def drip(i, seed):
    x = layers(0.6, (drop(seed, pick([1050, 820, 1320, 690], i), pick([1, 1.3, 0.8, 1.5], i)), 0, 0), (drop(seed + 1, pick([1500, 1180, 1900, 1000], i), 0.7), pick([0.075, 0.1, 0.06, 0.12], i), -10))
    return finish(space(x, "temple", -11, 1.9), -24, 1.2)


@single("water_loop", volume=-3, loops=True)
def water_loop(i, seed):
    n = seconds(14)
    lap = loop_of(take("water40/loop_water_01", pitch=-7), 14, 1.2)
    lap = lap / lap.std() + loop_of(take("water40/loop_water_02", pitch=-10), 14, 1.2) * 4 * synth.wander(n, 0.3, seed + 3) ** 2
    lap = looped(lap, lambda y: eq(y, ("lp", 900), ("lp", 2200), ("hp", 110))) * synth.wander(n, 0.45, seed, 0.12, 1) ** 1.6
    air = synth.noise(n, {40: -6, 120: 0, 400: -10, 1500: -26, 6000: -46, 20000: -80}, seed, True)
    drips = scatter(14, [drop(seed + k, f, s) for k, (f, s) in enumerate(((900, 1.2), (1250, 0.9), (700, 1.5), (1600, 0.8)))], 11, seed, (-3, 3), "even", True, 1.2)
    x = lap / lap.std() + 0.35 * air + 1.6 * space(drips, "temple", -4, loop=True)
    return finish_loop(space(x.astype(np.float32), "temple", -5, loop=True), -34)


@sound("splash", 2, volume=-1)
def splash(i, seed):
    x = layers(1.9, (synth.boom(0.4, 150, 50, seed, 1.8, 0.1), 0, -3), (take("water40/splash_04", pitch=pick([-5, -7], i)), 0, -1), (take("water40/splash_" + pick(["13", "08"], i), pitch=-4), 0.03, -2),
               (take("water40/splash_" + pick(["11", "07"], i), pitch=-3), 0.18, -7), (synth.bubbles(seconds(1.0), seed, 30, 180, 900), 0.2, -9))
    return finish(space(x, "hall", -14, 0.8), -13, 0.6, color="impact")


@single("wind_loop", volume=-4, loops=True)
def wind_loop(i, seed):
    n = seconds(20)
    x = synth.wind(n, seed, 170, 950, 0.11, True, 0.5)
    low = synth.noise(n, {20: -10, 45: 0, 110: -6, 300: -24, 20000: -90}, seed + 7, True) * synth.wander(n, 0.3, seed + 8, 0.3, 1)
    return finish_loop((x / x.std() + 0.5 * low).astype(np.float32), -27)


@single("cave_loop", volume=-3, loops=True)
def cave_loop(i, seed):
    n = seconds(20)
    air = synth.noise(n, {20: -14, 48: 0, 95: -5, 240: -14, 700: -27, 2500: -44, 20000: -90}, seed, True) * synth.wander(n, 0.16, seed + 1, 0.55, 1)
    pre = seconds(1)  # the filter runs in over the end of the loop
    source, tone = synth.noise(n, {100: 0, 2000: -20, 20000: -60}, seed + 2, True), 260 + 160 * synth.wander(n, 0.12, seed + 3)
    breath = sweep(np.concatenate([source[-pre:], source]), np.concatenate([tone[-pre:], tone]), 5, "bp")[pre:] * synth.wander(n, 0.2, seed + 4) ** 2
    far = scatter(20, [thud(0.5, 85, 40, 1), take("rpg80/item_stone_01", pitch=-12), take("breaking/bfh1_rock_falling_02", pitch=-9)], 4, seed, (-4, 0), "even", True, 1.0)
    far = looped(space(far, "temple", 2, loop=True), lambda y: eq(y, ("lp", 500)))
    x = (air + 0.25 * breath / breath.std() + 0.9 * unit(far)).astype(np.float32)
    return finish_loop(space(x, "temple", -8, loop=True), -32)


@sound("thunder", 3, volume=0)
def thunder(i, seed):
    length = pick([4.5, 5.5, 5.0], i)
    made = synth.thunder(length, seed, pick([1.0, 0.45, 0.15], i)).mean(1)
    start = pick([24.5, 31.0, 38.0], i)
    real = eq(take("rain/rain-thunder", start, start + length, -2), ("lp", 2200))
    real = real * swell(len(real), (0, 1), (0.6, 0.8), (1, 0))
    x = layers(length + 0.9, (unit(made), 0, 0), (dirt(real, 2), 0.03, -3), (synth.boom(1.8, 80, 26, seed, 2.4, 0.1), 0.02, pick([-3, -7, -9], i)))
    return finish(space(x, "hall", -13, 1.0), pick([-10, -11.5, -13.5], i), 1.8, color="stone")


@sound("fire_light", 1, volume=-2)
def fire_light(i, seed):
    n = seconds(2.0)
    burn = synth.flames(n, seed, 16, 1.0, False, 1.3) * swell(n, (0, 0), (0.12, 1), (0.4, 0.8), (1, 0))
    x = layers(2.3, (unit(synth.whoosh(0.7, seed, 120, 1100, 0.35, 0.8, 1.6, 0.4)), 0.08, 0), (unit(eq(take("rpg80/spell_fire_05", pitch=-4), ("lp", 6000))), 0.05, -3), (unit(burn), 0.12, -3),
               (thud(0.4, 110, 45, seed, 1.8, 0), 0.16, -5), (scatter(0.25, [take("breaking/bfh1_rock_hit_01", pitch=5), take("metalwood/hammer_02", pitch=3)], 3, seed, (0, 3), "even"), 0, -9))
    return finish(x, -15, 0.8)


# The relic and magic --------------------------------------------------------------------------------------------------------------

def shimmer(duration, seed, base=1318.5, count=9, fast=0.5):
    """Glassy sparks around a tone, for violet magic."""
    random = np.random.default_rng(seed)
    n = seconds(duration)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for _ in range(count):
        f = base * random.choice([0.5, 1, 1.5, 2, 2.25, 3, 4]) * random.uniform(0.995, 1.005)
        at = random.uniform(0, duration * fast)
        wobble = np.sin(2 * np.pi * random.uniform(3, 11) * t) * random.uniform(0.3, 2.2)
        out += np.where(t >= at, np.exp(-(t - at) / random.uniform(0.15, 0.5)) * np.clip((t - at) / 0.004, 0, 1), 0) * np.sin(2 * np.pi * f * t + wobble) * random.uniform(0.3, 1) * (1318 / f) ** 0.5
    return unit(out.astype(np.float32))


def zap(duration, high, low, seed, index=5.0, ratio=1.41):
    """A falling electric tone (frequency modulation), rough at the start."""
    n = seconds(duration)
    t = np.arange(n) / SR
    f = low + (high - low) * np.exp(-t / (duration * 0.16))
    phase = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(phase + index * np.exp(-t / (duration * 0.3)) * np.sin(phase * ratio)) * np.exp(-t / (duration * 0.3)) * np.clip(t / 0.002, 0, 1)
    sparks = synth.noise(n, {500: -12, 3000: 0, 9000: -4, 20000: -20}, seed) * synth.wander(n, 60, seed) ** 3 * np.exp(-t / (duration * 0.22))
    return unit((x + 0.5 * sparks).astype(np.float32))


@single("relic_loop", volume=-4, loops=True)
def relic_loop(i, seed):
    n = seconds(12)
    x = synth.hum(n, 82.41, seed, 0.6, True, 0.22).mean(1)
    glow = synth.hum(n, 329.6, seed + 1, 0.4, True, 0.5).mean(1) * synth.wander(n, 0.35, seed, 0.1, 1)
    air = looped(synth.noise(n, {200: -40, 1500: -10, 5000: 0, 9000: -8, 20000: -30}, seed, True), lambda y: eq(y, ("bp", 4600, 2))) * synth.wander(n, 0.8, seed + 2) ** 2
    return finish_loop(space((unit(x) + 0.22 * unit(glow) + 0.03 * unit(air)).astype(np.float32), "temple", -6, loop=True), -24)


@sound("relic_take", 1, volume=0)
def relic_take(i, seed):
    n = seconds(0.55)
    pull = synth.riser(0.55, seed, 200, 5200, 2.6)
    x = layers(3.0, (unit(pull), 0, -7), (synth.boom(1.4, 130, 33, seed, 2.2, 0.15), 0.53, -1), (shimmer(2.2, seed, 1318.5, 14, 0.35), 0.5, -5), (metal(2.0, 330, seed, 0.8, 2.4, 0.1), 0.53, -8),
               (unit(synth.hum(seconds(2.2), 82.41, seed, 0.8, False).mean(1) * swell(seconds(2.2), (0, 0), (0.08, 1), (1, 0))), 0.5, -5), (take("rpg80/item_stone_01", pitch=-4), 0.02, -13))
    return finish(space(x, "temple", -11, 1.6), -12, 1.4, color="magic")


@sound("relic_burst", 1, volume=0)
def relic_burst(i, seed):
    n = seconds(3.4)
    t = np.arange(n) / SR
    storm = sweep(synth.noise(n, {40: 0, 2000: -4, 20000: -14}, seed), 260 + 9000 * np.exp(-t / 0.35), 0.8, "lp") * decay(n, 0.75, 0.004)
    flash = zap(1.6, 2600, 55, seed, 7.0, 1.51)
    x = layers(4.2, (unit(synth.riser(0.26, seed, 300, 9000, 1.6)), 0, -9), (synth.boom(3.0, 170, 27, seed, 3.6, 0.7), 0.25, 1.5), (unit(storm), 0.25, -2), (dirt(strike("bangs/cannon_02", -7), 2.6), 0.25, -2),
               (dirt(take("ken_scifi/explosionCrunch_003", pitch=-3), 2.0), 0.25, -4), (flash, 0.25, -5), (shimmer(2.8, seed, 1318.5, 22, 0.4), 0.28, -7), (metal(3.0, 165, seed, 0.85, 3.0, 0.2), 0.26, -8),
               (unit(rocks(1.8, 12, seed)), 0.4, -12))
    return finish(space(dirt(x, 2.0), "temple", -10, 2.6), -5.5, 2.4, color="magic")


@sound("heartbeat", 1, volume=0)
def heartbeat(i, seed):
    x = synth.heartbeat(1.0, 0.72, 0.27, 50)
    return finish(eq(x + 0.25 * dirt(x, 5, 90, 900), ("lp", 1200)), -14, 0.15)


@sound("magic_charge", 1, volume=-2)
def magic_charge(i, seed):
    n = seconds(1.5)
    line = np.linspace(0, 1, n)
    t = np.arange(n) / SR
    voice = np.sin(2 * np.pi * np.cumsum(110 * 2 ** (line * 1.58)) / SR + (1 + 5 * line) * np.sin(2 * np.pi * np.cumsum(155 * 2 ** (line * 1.58)) / SR))
    throb = 0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(5 + 17 * line ** 1.5) / SR)
    x = layers(1.9, (unit((voice * throb * line ** 1.4).astype(np.float32)), 0, -3), (unit(synth.riser(1.5, seed, 160, 6500, 1.8)), 0, -3), (shimmer(1.5, seed, 1318.5, 16, 0.95) * line.astype(np.float32) ** 0.8, 0, -8))
    return finish(space(x, "plate", -12, 0.6), -15, 0.35)


@sound("magic_bolt", 2, volume=-1)
def magic_bolt(i, seed):
    x = layers(1.1, (zap(0.6, pick([2300, 2900], i), pick([190, 240], i), seed, 5.0, pick([1.41, 1.63], i)), 0, 0), (unit(synth.whoosh(0.5, seed, 500, 4200, 0.18, 1.0, 1.6)), 0, -3),
               (synth.boom(0.35, 210, 60, seed, 2.2, 0.4), 0, -3), (shimmer(0.7, seed, 1760, 9, 0.4), 0.02, -10))
    return finish(space(dirt(x, 1.6), "plate", -14, 0.5), -13, 0.3, color="magic", edge=4)


@sound("magic_burst", 2, volume=0)
def magic_burst(i, seed):
    n = seconds(1.4)
    t = np.arange(n) / SR
    cloud = sweep(synth.noise(n, {80: 0, 3000: -3, 20000: -14}, seed), 400 + 6500 * np.exp(-t / 0.16), 0.9, "lp") * decay(n, 0.28, 0.003)
    x = layers(2.0, (synth.boom(1.1, 170, 36, seed, 3.0, 0.5), 0, 0.5), (zap(1.0, pick([1700, 2200], i), 75, seed, 6.5, pick([1.51, 1.33], i)), 0, -2), (unit(cloud), 0, -2),
               (dirt(strike("bangs/bang_0" + pick(["9", "6"], i), -4), 2), 0, -5), (shimmer(1.4, seed, 1174.7, 16, 0.5), 0.03, -8), (take("breaking/bfh1_glass_breaking_06", pitch=-7), 0.05, -15))
    return finish(space(dirt(x, 1.7), "hall", -13, 0.9), -8.5, 0.7, color="magic", edge=5)


@sound("heal", 1, volume=-2)
def heal(i, seed):
    n = seconds(2.0)
    t = np.arange(n) / SR
    items = []
    for k, f in enumerate((392.0, 493.9, 587.3, 784.0, 987.8, 1174.7)):
        note = sum(g * np.exp(-t / (0.75 / r ** 0.6)) * np.sin(2 * np.pi * f * r * t * (1 + d)) for r, g in ((1, 1), (2, 0.35), (3, 0.12), (5.4, 0.05)) for d in (-0.0007, 0.0009))
        items.append((unit((note * np.clip(t / 0.006, 0, 1)).astype(np.float32)), 0.09 * k, -5 - 0.8 * k))
    pad = sum(np.sin(2 * np.pi * f * (1 + d) * t) for f in (196.0, 293.7, 392.0) for d in (-0.002, 0.0, 0.0023)) * swell(n, (0, 0), (0.25, 1), (1, 0))
    x = layers(2.7, *items, (unit(pad.astype(np.float32)), 0, -7), (unit(synth.whoosh(1.4, seed, 700, 3800, 0.4, 1.4, 1.4, 0.4)), 0, -15))
    return finish(space(x, "hall", -9, 1.0), -17, 0.9)


@sound("poison", 2, volume=-2)
def poison(i, seed):
    n = seconds(1.5)
    hiss = eq(synth.noise(n, {800: -24, 3000: -4, 6500: 0, 11000: -6, 20000: -24}, seed), ("hp", 1800)) * swell(n, (0, 0), (0.07, 1), (0.35, 0.55), (1, 0)) * synth.wander(n, 14, seed, 0.35, 1)
    wet = scatter(1.4, [take(f"water40/{k}") for k in ("slime_09", "slime_13", "bubble_01", "slime_15")], 9, seed, (-7, -1), "even", power=0.8)
    x = layers(1.9, (unit(hiss), 0, -5), (unit(synth.bubbles(seconds(1.5), seed, 34, 140, 1000)), 0.02, 0), (unit(wet), 0.0, -3), (unit(synth.whoosh(0.5, seed, 220, 1100, 0.25)), 0, -6))
    return finish(space(dirt(x, 1.4), "studio", -15, 0.3), -16, 0.5)


# Companions -----------------------------------------------------------------------------------------------------------------------

@sound("bow_draw", 1, volume=0)
def bow_draw(i, seed):
    creak = [take(n) for n in ("ken_rpg/creak1", "ken_rpg/creak2", "metalwood/wood_squeak_01", "metalwood/wood_squeak_02")]
    strain = bend(stretch(take("ken_rpg/creak2", 0.3, 0.7), 2.4), -9, -4)
    x = layers(1.2, (strain, 0.05, 0), (scatter(0.85, creak, 7, seed, (-12, -6), "rise", power=1.0), 0, -4), (cloth(2, 0), 0, -6), (take("ken_rpg/handleSmallLeather", pitch=-3), 0.0, -5))
    return finish(space(eq(x, ("lp", 6000)), "room", -15, 0.1), -21, 0.1)


@sound("bow_shot", 2, volume=-1)
def bow_shot(i, seed):
    n = seconds(0.35)
    t = np.arange(n) / SR
    f = pick([148, 132], i)
    string = sum(np.sin(2 * np.pi * f * k * t * (1 + 0.0009 * k * k)) * np.exp(-t / (0.07 / k ** 0.5)) / k for k in range(1, 9)) * np.clip(t / 0.001, 0, 1)
    x = layers(0.8, (dirt(string.astype(np.float32), 2.2), 0, 0), (take("metalwood/wood_hammer_01", pitch=pick([-2, -4], i)), 0, -4), (unit(synth.whoosh(0.32, seed, 700, 3600, 0.2, 1.4, 1.8, 0.5)), 0.012, -3),
               (thud(0.14, 220, 90, seed, 2, 0.4), 0, -4), (take("bamboo/swosh-15", pitch=5), 0.0, -7))
    return finish(space(x, "studio", -17, 0.25), -14.5, 0.15)


@sound("horn", 1, volume=-2)
def horn(i, seed):
    x = horns([(52, 0, 0.62), (59, 0.6, 2.5), (52, 0.6, 2.5), (64, 1.25, 1.85)], 3.9, seed, ("horn", "trombone"), 1.0, 1.4)
    return finish(space(eq(x, ("hp", 90), ("pk", 1500, 2.5, 0.8)), "temple", -10, 2.4), -13, 1.8)


@sound("tiger_growl", 2, volume=-3)
def tiger_growl(i, seed):
    n = seconds(pick([1.7, 1.4], i))
    purr = 0.35 + 0.65 * np.clip(np.sin(2 * np.pi * np.cumsum(27 + 6 * synth.wander(n, 3, seed)) / SR), -0.2, 1)
    base = take(*pick([("beast2/Beast Growl 4", 0.05, 2.0), ("beast1/Growl 1", 0.3, 2.2)], i), pick([-1, -2], i))[:n]
    hiss = eq(synth.noise(len(base), {200: -12, 700: 0, 1800: -5, 5000: -16, 20000: -40}, seed), ("pk", 800, 6, 2)) * purr[:len(base)]
    shape = swell(len(base), (0, 0), (0.15, 0.8), (0.55, 1), (1, 0))
    x = dirt(base, 3.5) * (0.5 + 0.5 * purr[:len(base)]) * shape + 0.5 * unit(hiss) * shape
    return finish(beast(x.astype(np.float32), 2.4, -20, 45), -17, 0.35, color="beast")


@sound("tiger_roar", 1, volume=0)
def tiger_roar(i, seed):
    main = bend(take("beast2/Beast Growl 2", 0.0, 1.9), 0.5, -4)
    high = bend(take("troll/scrapped-troll-sounds", 1.62, 3.72), 3, -3)
    n = seconds(1.9)
    rasp = eq(synth.noise(n, {200: -10, 700: 0, 1600: -3, 4500: -12, 20000: -36}, seed), ("pk", 900, 7, 1.6)) * (0.5 + 0.5 * synth.wander(n, 38, seed)) * swell(n, (0, 0), (0.12, 1), (0.6, 0.7), (1, 0))
    x = layers(2.3, (dirt(main * swell(len(main), (0, 0.5), (0.15, 1), (0.6, 0.9), (1, 0)), 3.4), 0, 0), (dirt(high * swell(len(high), (0, 0.4), (0.2, 1), (0.6, 0.7), (1, 0)), 2.6), 0, -5), (unit(rasp), 0, -4),
               (take("bear/bear_01", pitch=-7), 0.02, -7))
    x = beast(x, 3.0, -20)
    x = x * swell(len(x), (0, 0.5), (0.12, 1), (0.4, 0.85), (0.7, 0.55), (1, 0))
    return finish(space(x, "hall", -14, 0.8), -9.5, 0.7, color="beast")


@sound("hammer_hit", 2, volume=0)
def hammer_hit(i, seed):
    x = layers(2.0, (synth.boom(1.4, 165, 32, seed, 3.4, 0.6), 0, 1), (dirt(strike("bangs/cannon_04", -6), 2.5), 0, -3), (dirt(take(pick(["breaking/bfh1_rock_breaking_01", "breaking/bfh1_rock_breaking_03"], i), pitch=-7), 2.6), 0, -1),
               (metal(0.9, pick([230, 255], i), seed, 0.6, 0.6), 0, -8), (dirt(rocks(1.0, 10, seed), 1.8), 0.05, -6), (pebbles(1.5, 40, seed), 0.08, -11))
    return finish(space(dirt(x, 2.0), "hall", -14, 0.8), -6.5, 0.6, color="impact", edge=6)


@sound("rapier", 3, volume=0)
def rapier(i, seed):
    air = unit(synth.whoosh(pick([0.15, 0.13, 0.17], i), seed, 1500, pick([6200, 7200, 5400], i), 0.55, 2.2, 2.8, 0.3))
    x = layers(0.45, (air, 0, 0), (take("swishes/swish-" + pick(["10", "12", "13"], i), pitch=9), 0.03, -8), (eq(take("rpg80/blade_0" + pick(["1", "2", "3"], i), pitch=2), ("hp", 3000)), 0.03, -10),
               (metal(0.2, pick([2900, 3250, 2700], i), seed, 0.6, 0.12, 0), 0.05, -20))
    return finish(x, -22, 0.08)


@sound("flag", 2, volume=-1)
def flag(i, seed):
    random = np.random.default_rng(seed)
    items = []
    for k in range(pick([4, 5], i)):
        n = seconds(random.uniform(0.09, 0.17))
        snap = synth.noise(n, {80: -4, 300: 0, 1200: -4, 4500: -10, 16000: -26}, seed + k) * decay(n, 0.028, 0.004)
        items.append((unit(snap), 0.02 + 0.13 * k + random.uniform(-0.025, 0.025), -2 - 2.2 * abs(k - 1)))
        items.append((cloth(k + 1, -4), 0.13 * k, -5 - 1.5 * abs(k - 1)))
    x = layers(1.1, *items, (unit(synth.whoosh(0.8, seed, 130, 700, 0.35)), 0, -7), (thud(0.15, 120, 70, seed), 0.14, -12))
    return finish(x, -18, 0.2)


@sound("throw", 1, volume=-1)
def throw(i, seed):
    x = layers(0.6, (unit(synth.whoosh(0.36, seed, 260, 1700, 0.35, 1.1, 2.0)), 0.02, 0), (cloth(3, 0), 0, -4), (take("bamboo/swosh-16", pitch=-3), 0.03, -4))
    return finish(x, -20, 0.1)


@sound("net", 1, volume=-2)
def net(i, seed):
    knots = [take("ken_rpg/handleSmallLeather", pitch=-3), take("ken_rpg/dropLeather", pitch=2), thud(0.08, 180, 100, 3), take("ken_rpg/cloth2")]
    x = layers(1.3, (unit(synth.whoosh(0.5, seed, 180, 1000, 0.5)), 0, -3), (cloth(1, 2), 0.06, -4), (cloth(2, 0), 0.2, -4), (scatter(0.4, knots, 14, seed, (-4, 3), "fall", power=0.8), 0.4, 0),
               (stretch(take("ken_rpg/creak3", pitch=-9), 1.6), 0.62, -11), (take("rpg80/chain_02", pitch=-7), 0.42, -18))
    return finish(space(x, "studio", -17, 0.2), -18, 0.2)


@sound("axe_swing", 2, volume=-1)
def axe_swing(i, seed):
    n = seconds(0.62)
    turn = 0.45 + 0.55 * np.abs(np.sin(np.pi * pick([5.2, 6.0], i) * np.arange(n) / SR + 0.3)) ** 1.5
    x = layers(0.9, (unit(synth.whoosh(0.62, seed, 150, pick([1100, 1350], i), 0.5, 1.1, 1.6, 0.35)) * turn.astype(np.float32), 0, 0), (take("bamboo/swosh-11", pitch=-8), 0.12, -5),
               (unit(synth.whoosh(0.5, seed + 2, 70, 300, 0.5)), 0.05, -5), (eq(take("swords20/sword.8", pitch=-7), ("lp", 5000)), 0.1, -18))
    return finish(dirt(x, 1.5), -16.5, 0.15)


@sound("coin", 1, volume=-2)
def coin(i, seed):
    ring = synth.ring(0.9, [(2637, 0.7, 0.16), (3951, 1.0, 0.24), (6480, 0.35, 0.12), (9100, 0.15, 0.07)], seed, 0.25)
    x = layers(1.1, (unit(ring), 0, -2), (unit(ring), 0.075, 0), (take("rpg80/item_coins_01", pitch=-1), 0, -7))
    return finish(space(x, "room", -18, 0.1), -21, 0.3)


@sound("glass", 1, volume=-2)
def glass(i, seed):
    x = layers(1.1, (take("breaking/bfh1_glass_breaking_03", pitch=-2), 0, 0), (take("sfx100/glass_04", pitch=0), 0, -4), (take("breaking/bfh1_glass_falling_04", pitch=1), 0.1, -7), (thud(0.1, 260, 140, seed), 0, -11),
               (take("water40/splash_14", pitch=-2), 0.01, -12))
    return finish(space(x, "studio", -17, 0.3), -17, 0.3)


# The interface --------------------------------------------------------------------------------------------------------------------

@single("ui_move", volume=0)
def ui_move(i, seed):
    x = layers(0.2, (take("breaking/bfh1_rock_hit_01", pitch=-4), 0, -3), (metal(0.12, 940, seed, 0.5, 0.12, 0.1), 0, -5), (thud(0.05, 300, 180, seed), 0, -8))
    return finish(x, -25, 0.05)


@single("ui_accept", volume=0)
def ui_accept(i, seed):
    x = layers(0.9, (take("swords20/sword_clash.2", pitch=-5), 0, -4), (metal(0.8, 659.3, seed, 0.55, 0.7, 0.2), 0, -2), (metal(0.7, 987.8, seed + 1, 0.5, 0.6, 0.0), 0.02, -7), (thud(0.22, 170, 75, seed, 2), 0, -2))
    return finish(space(eq(x, ("lp", 9000)), "hall", -19, 0.4), -18, 0.3)


@single("ui_back", volume=0)
def ui_back(i, seed):
    x = layers(0.5, (take("ken_rpg/doorClose_4", pitch=2), 0, -4), (metal(0.35, 440, seed, 0.4, 0.28, 0.1), 0, -5), (thud(0.2, 140, 62, seed), 0, -1), (take("ken_rpg/dropLeather", pitch=1), 0.01, -6))
    return finish(x, -20, 0.15)


@single("ui_error", volume=0)
def ui_error(i, seed):
    def knock(k):
        return layers(0.3, (thud(0.24, 115, 62, seed + k, 2.2, 0.15), 0, 0), (metal(0.25, 233, seed + k, 0.45, 0.2, 0.1), 0, -7), (take("metalwood/wood_close_02", pitch=-4), 0, -6))
    return finish(layers(0.6, (knock(0), 0, 0), (knock(1), 0.13, -2)), -18, 0.15)


@single("ui_start", volume=0)
def ui_start(i, seed):
    x = layers(3.6, (synth.boom(2.0, 165, 41.2, seed, 3.0, 0.5), 0, 0.5), (dirt(strike("swords20/sword_clash.1", -7, 0.002), 2.6), 0, -1), (dirt(strike("metalwood/metal_slam_01", -5), 2.4), 0, -2),
               (metal(3.2, 164.8, seed, 0.9, 4.0, 0.2), 0, -4), (metal(3.0, 329.6, seed + 1, 0.8, 3.0, 0.1), 0.004, -7), (metal(2.4, 494.0, seed + 2, 0.7, 2.2, 0.0), 0.006, -11), (dirt(strike("bangs/cannon_01", -5), 2), 0, -5))
    return finish(space(dirt(x, 1.7), "temple", -13, 2.0), -8, 1.8, color="impact", edge=5)


@sound("ui_type", 3, volume=0)
def ui_type(i, seed):
    tick = take("ken_interface/tick_00" + pick(["1", "2", "4"], i), pitch=pick([-9, -11, -10], i))
    x = layers(0.06, (fall(eq(tick, ("lp", 3800)), 0.008, 0.012), 0, 0), (thud(0.03, 420, 260, seed, 1.2, 0.3), 0, -9))
    return finish(x, -35, 0.03)


@single("ui_open", volume=0)
def ui_open(i, seed):
    x = layers(0.9, (fall(take("ken_rpg/bookFlip2", pitch=-3), 0.12, 0.22), 0.03, -2), (unit(synth.whoosh(0.35, seed, 260, 1500, 0.6)), 0, -6), (take("ken_rpg/metalLatch", pitch=-4), 0, -8), (metal(0.6, 493.9, seed, 0.5, 0.5, 0.05), 0.2, -11), (thud(0.15, 130, 70, seed), 0.0, -7))
    return finish(x, -20, 0.3)


@single("ui_close", volume=0)
def ui_close(i, seed):
    x = layers(0.7, (take("ken_rpg/bookClose", pitch=-3), 0.06, -1), (unit(synth.whoosh(0.2, seed, 260, 1300, 0.3)), 0, -7), (thud(0.2, 120, 60, seed), 0.07, -4), (take("ken_rpg/handleSmallLeather2", pitch=-2), 0, -8))
    return finish(x, -20, 0.2)


@single("heavy_warning", volume=0)
def heavy_warning(i, seed):
    n = seconds(0.08)
    rise = np.sin(2 * np.pi * np.cumsum(1400 * 2 ** (np.linspace(0, 1, n) * 1.0)) / SR) * swell(n, (0, 0), (0.95, 1), (1, 0.7))
    glint = synth.ring(0.6, [(2637, 0.8, 0.16), (3951, 1.0, 0.13), (5274, 0.6, 0.1), (7902, 0.4, 0.07)], seed, 0.35)
    x = layers(0.9, (unit(rise.astype(np.float32)), 0, -12), (unit(glint), 0.06, 0), (eq(strike("swords20/sword.4", 1, 0.05), ("hp", 2500)), 0.01, -6), (thud(0.12, 240, 130, seed), 0.06, -8))
    return finish(space(x, "plate", -15, 0.35), -15, 0.3)


@single("skull_full", volume=0)
def skull_full(i, seed):
    x = layers(2.4, (synth.boom(1.0, 120, 41.2, seed, 2.2, 0.3), 0, -1), (unit(synth.whoosh(0.8, seed, 160, 1500, 0.25, 0.9, 1.6)), 0, -5), (metal(1.9, 329.6, seed, 0.75, 2.2, 0.15), 0.02, -4), (metal(1.8, 493.9, seed + 1, 0.7, 2.0, 0.0), 0.1, -7),
               (metal(1.6, 659.3, seed + 2, 0.6, 1.8, 0.0), 0.18, -8), (unit(eq(take("rpg80/spell_fire_06", pitch=-4), ("lp", 5000))), 0.02, -6), (crunch(seed, -6, 5, 0.08), 0, -9))
    return finish(space(x, "hall", -13, 1.0), -13, 1.0, color="magic", edge=3)


# Running --------------------------------------------------------------------------------------------------------------------------

def names_of(name):
    count = RECIPES[name][1]
    return [name] if count is None else [f"{name}_{i}" for i in range(1, count + 1)]


def render(job):
    name, number, file = job
    foley.used.clear()
    x = RECIPES[name][0](number, seed_of(file))
    assert np.isfinite(x).all() and np.abs(x).max() > 0.001, file
    save(OUT / f"{file}.ogg", x, 0.9 if RECIPES[name][2] else 0.7)  # fine steps keep the seam of quiet loops clean
    return file, sorted(foley.used)


def main():
    wanted = sys.argv[1:]
    jobs = [(name, i, file) for name in RECIPES for i, file in enumerate(names_of(name), 1) if not wanted or any(file.startswith(w) for w in wanted)]
    log = SCRATCH / "used.json"
    used = json.loads(log.read_text()) if log.exists() else {}
    failed = 0
    with ProcessPoolExecutor(10) as pool:
        for job, future in [(job, pool.submit(render, job)) for job in jobs]:
            try:
                file, sources = future.result()
                used[file] = sources
            except Exception as error:  # one broken recipe does not stop the others
                failed += 1
                print(f"{job[2]}: {type(error).__name__}: {error}", flush=True)
    log.write_text(json.dumps(used, indent=1, sort_keys=True))
    print(f"{len(jobs) - failed} sounds rendered, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
