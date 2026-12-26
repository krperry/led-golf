"""The sounds of LED Golf, all made from arithmetic.

Low notes are on the left of the cup and high notes on the right, for the
aim, the ball and the cup alike. So one ear is enough.
"""
import numpy as np

from waves import (RATE, bell, fall_off, join, mix, noise, pulse, silence,
                   slide, soft)


def note(side: float) -> float:
    """The pitch of a side, from -1, far left, to 1, far right."""
    return 440 * 2 ** max(-1.0, min(1.0, side))


# ---- before the stroke ---------------------------------------------------
def aim(side: float) -> np.ndarray:
    """The aim. A bell in it means straight at the cup, or at its lane."""
    wave = soft(note(side), 0.1, 0.5)
    return mix(wave, bell(1760, 0.14, 0.7)) if abs(side) < 0.001 else wave


def cup(side: float, near: int) -> np.ndarray:
    """Where the cup is: bells on its side. More and quicker is nearer."""
    ring = bell(note(side) * 2, 0.16, 0.6)
    gap = silence(0.2 - 0.035 * near)
    return join(*(part for _ in range(near) for part in (ring, gap)))


def club(number: int) -> np.ndarray:
    """A club comes out of the bag. Shorter clubs are higher."""
    return join(fall_off(noise(0.03, 0.4, 0.002, 6)),
                bell(400 * 2 ** (number / 5), 0.12, 0.6))


def edge() -> np.ndarray:
    return soft(80, 0.1, 0.8)


def meter(light: int, mark: bool) -> np.ndarray:
    """The power climbs. Every fifth light is stronger, to count by."""
    tone = 220 * 2 ** (light / 10)
    fifth = light % 5 == 0
    wave = pulse(tone, 0.075 if fifth else 0.045, 0.45 if fifth else 0.25,
                 0.5 if fifth else 0.25)
    return mix(wave, bell(tone * 3, 0.1, 0.9)) if mark else wave


def canceled() -> np.ndarray:
    return slide(500, 200, 0.12, 0.4)


def ground(kind: str, side: float) -> np.ndarray:
    """One step of the scan: what lies there."""
    return {"water": water_step, "sand": sand_step, "rough": rough_step,
            "green": green_step, "out of bounds": out_step}.get(
                kind, fairway_step)(side)


def fairway_step(side: float = 0) -> np.ndarray:
    return soft(note(side), 0.05, 0.35)


def green_step(side: float = 0) -> np.ndarray:
    return bell(note(side) * 2, 0.1, 0.6)


def rough_step(side: float = 0) -> np.ndarray:
    return mix(noise(0.07, 0.35, 0.01, 2), soft(note(side), 0.05, 0.15))


def sand_step(side: float = 0) -> np.ndarray:
    return mix(noise(0.03, 0.6, 0.002, 14), soft(note(side) / 2, 0.06, 0.4))


def water_step(side: float = 0) -> np.ndarray:
    return slide(note(side) * 0.7, note(side) * 1.5, 0.09, 0.5)


def out_step(side: float = 0) -> np.ndarray:
    return pulse(98, 0.07, 0.4, 0.3)


# ---- the stroke ----------------------------------------------------------
def strike(kind: str) -> np.ndarray:
    """The club meets the ball. A putter only taps it."""
    if kind == "putter":
        return mix(bell(900, 0.06, 0.6), fall_off(noise(0.015, 0.3, 0.001)))
    deep = {"driver": 1.0, "wood": 1.15, "wedge": 1.9}.get(kind, 1.5)
    swish = noise(0.09, 0.2, 0.04, 3)
    return join(swish, mix(fall_off(noise(0.03, 0.8, 0.001, 2)),
                           bell(520 * deep, 0.12, 0.9)))


def fly(side: float, height: float) -> np.ndarray:
    """The ball in the air: a flutter. The note is its side."""
    wave = soft(note(side), 0.085, 0.25 + 0.2 * (1 - height), 0.02)
    t = np.arange(len(wave)) / RATE
    air = noise(0.085, 0.05 + 0.1 * height, 0.02, 3)
    return mix(wave * (0.7 + 0.3 * np.sin(2 * np.pi * 45 * t)), air)


def roll(side: float) -> np.ndarray:
    """The ball on the ground: a soft wooden rumble with the note."""
    return mix(noise(0.05, 0.3, 0.01, 30), soft(note(side), 0.04, 0.4))


def land(kind: str) -> np.ndarray:
    """The ball comes down."""
    return {"water": splash, "sand": crunch, "rough": rustle,
            "green": soft_green, "out of bounds": gone}.get(
                kind, thud)()


def thud() -> np.ndarray:
    return mix(soft(110, 0.09, 0.8), fall_off(noise(0.05, 0.3, 0.002, 12)))


def soft_green() -> np.ndarray:
    return mix(soft(140, 0.08, 0.6), bell(1320, 0.25, 0.5))


def rustle() -> np.ndarray:
    return join(noise(0.07, 0.4, 0.02, 2), noise(0.06, 0.25, 0.02, 2),
                noise(0.09, 0.35, 0.03, 2))


def crunch() -> np.ndarray:
    return join(*(fall_off(noise(0.05, level, 0.002, 14))
                  for level in (0.8, 0.5, 0.35)))


def splash() -> np.ndarray:
    drops = join(*(slide(tone, tone * 1.8, 0.06, 0.4)
                   for tone in (420, 560, 380, 640)))
    return join(fall_off(noise(0.18, 0.7, 0.002, 5)), drops)


def gone() -> np.ndarray:
    return join(pulse(165, 0.12, 0.45, 0.3), silence(0.04),
                pulse(110, 0.25, 0.45, 0.3))


def lip() -> np.ndarray:
    """The ball touches the cup and runs on."""
    return join(bell(1500, 0.05, 0.7), bell(1200, 0.05, 0.6),
                bell(950, 0.08, 0.5))


def holed() -> np.ndarray:
    """The ball drops into the cup and rattles."""
    out = np.zeros(int(RATE * 0.5))
    at = 0.0
    for i in range(6):
        knock = mix(bell(700 - 40 * i, 0.09, 0.9 - 0.12 * i),
                    soft(150, 0.05, 0.5 - 0.07 * i))
        start = int(RATE * at)
        out[start:start + len(knock)] += knock
        at += 0.1 - 0.014 * i
    return out


# ---- the score -----------------------------------------------------------
def good_hole() -> np.ndarray:
    """Par or better."""
    return join(*(part for tone in (523, 659, 784)
                  for part in (pulse(tone, 0.09, 0.45, 0.3), silence(0.02))),
                pulse(1047, 0.25, 0.45, 0.3, 0.05))


def plain_hole() -> np.ndarray:
    return join(pulse(440, 0.12, 0.45, 0.3), silence(0.03),
                pulse(392, 0.22, 0.45, 0.3, 0.05))


def capped() -> np.ndarray:
    """The hole ends without the ball in the cup."""
    return join(pulse(294, 0.15, 0.45, 0.3), pulse(233, 0.15, 0.45, 0.3),
                pulse(175, 0.3, 0.45, 0.3, 0.05))


def tee() -> np.ndarray:
    """A new hole: the tee goes into the ground, and a small call."""
    return join(soft(200, 0.05, 0.7), silence(0.06), pulse(659, 0.1, 0.4,
                                                           0.3))


def over() -> np.ndarray:
    return join(pulse(392, 0.15, 0.5, 0.3), silence(0.04),
                pulse(494, 0.15, 0.5, 0.3), silence(0.04),
                pulse(587, 0.15, 0.5, 0.3), silence(0.04),
                pulse(784, 0.6, 0.5, 0.3, 0.1))


# ---- the original game ---------------------------------------------------
def power_tick(place: str, fifth: bool, first: bool) -> np.ndarray:
    """One more light of power, and what the ball would stop on."""
    base = pulse(330 if first else 440, 0.05, 0.5 if fifth else 0.25,
                 0.5 if fifth else 0.25)
    if place == "water":
        return mix(base, slide(900, 1500, 0.08, 0.5))
    if place == "sand":
        return mix(base, noise(0.09, 0.5, 0.005, 2))
    if place == "out of bounds":
        return mix(base, pulse(110, 0.12, 0.6, 0.5))
    if place == "green":
        return mix(base, bell(1320, 0.1, 0.6))
    if place == "cup":
        return join(bell(2093, 0.05, 0.9), bell(2637, 0.1, 0.9))
    return base


def over_ground(place: str) -> np.ndarray:
    """The ball moves over one light."""
    return bell(2093, 0.12, 0.7) if place == "cup" else ground(place, 0.0)


def in_trouble(place: str) -> np.ndarray:
    return {"water": splash, "sand": crunch}.get(place, gone)()


# These sound like the handheld. All were measured in a video.
def swing_beep() -> np.ndarray:
    return mix(pulse(2121, 0.36, 0.25, 0.5), pulse(4242, 0.36, 0.2, 0.5))


def step_beep() -> np.ndarray:
    turn = [pulse(note, 0.011, 0.35, 0.5) for note in (3692, 2217)]
    return join(*(turn * 8))


def cup_tune() -> np.ndarray:
    """2.3 seconds of two high notes in turn."""
    turn = [pulse(note, 0.08, 0.35, 0.5) for note in (3423, 4177)]
    return join(*(turn * 14))


# ---- the opening announcement --------------------------------------------
def birds(seconds: float) -> np.ndarray:
    """A quiet morning on the course."""
    out = noise(seconds, 0.03, 0.4, 60)
    for at, tone in ((0.3, 2600), (0.45, 3000), (0.6, 2700), (1.5, 2300),
                     (1.62, 2500), (2.1, 3100), (2.2, 2800)):
        start, chirp = int(RATE * at), slide(tone, tone * 1.2, 0.06, 0.12)
        part = out[start:start + len(chirp)]
        part += chirp[:len(part)]
    return out


def intro_start() -> np.ndarray:
    """Birds, then a drive that flies away."""
    flight = join(*(join(fly(i / 14 - 0.5, 0.8), silence(0.03)) * (1 - i / 16)
                    for i in range(12)))
    return mix(birds(3.2), join(silence(1.2), strike("driver"), flight,
                                thud()))


def intro_end() -> np.ndarray:
    """A putt: the tap, the roll and the cup."""
    rolling = join(*(join(roll(0), silence(0.03 + 0.012 * i))
                     for i in range(10)))
    return join(silence(0.3), strike("putter"), rolling, holed(),
                silence(0.1), good_hole(), silence(0.3))
