"""Generate the game's original looped score and short effects as PCM WAV."""

from array import array
from math import exp, pi, sin, tau
from random import Random
import wave

from game.story import ROOT


RATE = 22050
LOOP = 12
SCORES = {
    "menu": ((55, 82.41, 130.81, 164.81), 0.14, 0.008),
    "apartment": ((49, 73.42, 116.54, 146.83), 0.10, 0.006),
    "campus": ((65.41, 98, 155.56, 196), 0.10, 0.009),
    "lab": ((46.25, 69.30, 110, 138.59), 0.09, 0.008),
    "room317": ((41.20, 58.27, 87.31, 123.47), 0.12, 0.008),
    "campus_glitch": ((43.65, 61.74, 92.50, 130.81), 0.11, 0.008),
    "control": ((51.91, 77.78, 116.54, 174.61), 0.12, 0.005),
    "sunlit": ((65.41, 98, 130.81, 164.81), 0.15, 0.004),
    "credits": ((55, 82.41, 110, 164.81), 0.14, 0.004),
}
EFFECTS = {
    "footstep": (0.11, 75, 0.10, 0.15),
    "door": (0.27, 105, 0.12, 0.13),
    "interface": (0.075, 510, 0.15, 0.01),
    "puzzle_success": (0.40, 392, 0.20, 0.01),
    "puzzle_error": (0.28, 220, 0.16, 0.02),
}


def write(name, folder, seconds, sample):
    directory = ROOT / folder
    directory.mkdir(exist_ok=True)
    frames = array("h", (round(sample(index / RATE) * 32767) for index in range(round(seconds * RATE))))
    with wave.open(str(directory / f"{name}.wav"), "wb") as stream:
        stream.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        stream.writeframes(frames.tobytes())


def score(frequencies, volume, tremolo):
    frequencies = [round(freq * LOOP) / LOOP for freq in frequencies]

    def sample(time):
        tone = 0
        for index, freq in enumerate(frequencies):
            relative = (time + LOOP * index / len(frequencies)) % LOOP
            swell = sin(pi * relative / LOOP) ** 4
            wavelet = sin(tau * freq * time) + 0.16 * sin(tau * freq * 2 * time)
            tone += swell * wavelet / len(frequencies)
        return tone * (volume + tremolo * sin(tau * time / LOOP * 3))

    return sample


def effect(name, length, frequency, volume, noise):
    rng = Random(1148)
    low = 0.0

    def sample(time):
        nonlocal low
        low = low * 0.71 + rng.uniform(-1, 1) * 0.29
        tone = sin(tau * (frequency * time - 40 * time**2))
        if name == "puzzle_success":
            second = max(0, time - 0.09)
            tone = 0.65 * tone + 0.5 * sin(tau * frequency * 1.5 * second) * exp(-8 * second)
        envelope = min(time * 350, 1) * exp(-6 * time / length) * (1 - time / length)
        return (volume * tone + noise * low) * envelope

    return sample


if __name__ == "__main__":
    for name, parameters in SCORES.items():
        write(name, "music", LOOP, score(*parameters))
    for name, parameters in EFFECTS.items():
        write(name, "sounds", parameters[0], effect(name, *parameters))
