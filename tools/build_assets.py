from array import array
import math
from random import Random
import wave

import pygame as pg

from game import art

RATE = 22050


def wav(name, samples):
    path = art.ROOT / "sounds" / f"{name}.wav"
    with wave.open(str(path), "wb") as output:
        output.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        output.writeframes(array("h", (int(sample) for sample in samples)).tobytes())


def rain_samples():
    rng = Random(1148)
    count = RATE * 5
    wash = 0.0
    for index in range(count):
        noise = rng.uniform(-1, 1)
        wash = wash * 0.92 + noise * 0.08
        envelope = min(1.0, index / 2000, (count - index - 1) / 2000)
        yield (wash * 5200 + noise * 560) * envelope


def ping_samples():
    for index in range(int(RATE * 0.5)):
        time = index / RATE
        envelope = min(1, time * 110) * math.exp(-time * 11)
        tone = math.sin(2 * math.pi * 523 * time) + 0.35 * math.sin(2 * math.pi * 784 * time)
        yield tone * envelope * 4400


def sunlight_samples():
    for index in range(RATE * 8):
        time = index / RATE
        sway = 0.64 + 0.15 * math.cos(math.tau * time / 8)
        chord = sum(gain * math.sin(math.tau * pitch * time)
                    for pitch, gain in ((130.75, 520), (164.75, 310), (196, 360), (261.625, 160)))
        air = math.sin(math.tau * 392 * time) * (120 + 92 * math.cos(math.tau * time / 4))
        yield sway * chord + air


def main():
    images = art.ROOT / "images"
    images.mkdir(exist_ok=True)
    (art.ROOT / "sounds").mkdir(exist_ok=True)
    pg.image.save(art.sprite_sheet(art.rs_frame, art.DIRECTIONS, (24, 33)), str(images / "rs.png"))
    pg.image.save(art.sprite_sheet(art.lula_frame, ("left", "right"), (28, 18)), str(images / "lula.png"))
    icon = pg.Surface((32, 32), pg.SRCALPHA)
    icon.fill("#1C2938")
    pg.draw.polygon(icon, "#C6A46C", [(16, 4), (28, 16), (16, 28), (4, 16)], 2)
    pg.draw.line(icon, "#C6A46C", (16, 10), (16, 18), 2)
    pg.draw.rect(icon, "#C6A46C", (15, 21, 2, 2))
    pg.image.save(icon, str(images / "icon.png"))
    wav("rain", rain_samples())
    wav("message", ping_samples())
    wav("sunlight", sunlight_samples())


if __name__ == "__main__":
    main()
