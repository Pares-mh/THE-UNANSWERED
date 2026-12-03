"""Generate the game's original looped score and short effects as PCM WAV."""

from array import array
from math import exp, pi, sin, tau
from random import Random
import wave

from game.story import ROOT


RATE = 22050
BAR = 6
LOOP = 4 * BAR
SCORES = {
    # Bass, inner fifth, color tone and sparse melody, one progression per scene.
    "menu": ((38, 45, 53), (34, 41, 48), (39, 46, 55), (33, 40, 50)),
    "apartment": ((38, 45, 52), (41, 48, 57), (34, 41, 53), (36, 43, 50)),
    "campus": ((43, 50, 58), (39, 46, 53), (46, 53, 60), (41, 48, 57)),
    "lab": ((37, 44, 52), (40, 47, 54), (39, 46, 53), (35, 42, 49)),
    "room317": ((36, 43, 49), (37, 43, 51), (34, 41, 48), (31, 38, 46)),
    "campus_glitch": ((39, 46, 54), (38, 44, 51), (35, 42, 48), (40, 46, 55)),
    "control": ((40, 47, 55), (43, 50, 57), (36, 43, 52), (38, 45, 53)),
    "sunlit": ((41, 48, 57), (46, 53, 62), (43, 50, 59), (36, 43, 55)),
    "credits": ((38, 45, 53), (41, 48, 57), (34, 41, 55), (36, 43, 52)),
}
EFFECTS = {
    "footstep": (0.11, 75, 0.10, 0.15),
    "door": (0.27, 105, 0.12, 0.13),
    "interface": (0.075, 510, 0.15, 0.01),
    "puzzle_success": (0.40, 392, 0.20, 0.01),
    "puzzle_error": (0.28, 220, 0.16, 0.02),
}


def write_frames(name, folder, frames):
    directory = ROOT / folder
    directory.mkdir(exist_ok=True)
    with wave.open(str(directory / f"{name}.wav"), "wb") as stream:
        stream.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        stream.writeframes(frames.tobytes())


def score(chords):
    frames = array("f", [0.0]) * (RATE * LOOP)

    def layer(note, start, duration, gain, keys=False):
        pitch = 440 * 2 ** ((note - 69) / 12)
        first = round(start * RATE)
        for offset in range(round(duration * RATE)):
            time = offset / RATE
            phase = tau * pitch * time
            if keys:
                # Rounded hammer attack with quickly decaying upper partials.
                body = sin(phase) + 0.27 * sin(phase * 2.003) + 0.11 * sin(phase * 3.01)
                shape = min(1.0, time / 0.026) * exp(-2.2 * time) * min(1.0, (duration - time) / 0.3)
            else:
                body = sin(phase) * 0.46 + sin(phase * 2.005) * 0.54 + sin(phase * 3) * 0.14
                shape = sin(pi * time / duration) ** 2 * (0.92 + 0.08 * sin(tau * 0.52 * time))
            frames[(first + offset) % len(frames)] += gain * shape * body

    for index, (bass, fifth, color) in enumerate(chords):
        beat = index * BAR
        layer(bass, beat - 1.3, 8.6, 0.18)
        layer(fifth, beat - 0.7, 7.4, 0.12)
        layer(color, beat, 6.7, 0.08)
        for time, note, gain in ((0.7, color + 12, 0.20), (2.1, fifth + 12, 0.14), (3.8, bass + 24, 0.16)):
            layer(note, beat + time, 2.7, gain, keys=True)
            layer(note, beat + time + 0.29, 2.1, gain * 0.23, keys=True)

    scale = 0.56 * 32767 / max(map(abs, frames))
    return array("h", (round(value * scale) for value in frames))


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
    for name, chords in SCORES.items():
        write_frames(name, "music", score(chords))
    for name, parameters in EFFECTS.items():
        duration = parameters[0]
        sample = effect(name, *parameters)
        write_frames(name, "sounds", array("h", (round(sample(index / RATE) * 32767)
                                                  for index in range(round(duration * RATE)))))
