"""Offline mixer, optional scene tracks, and slot-scoped volume preferences."""

from array import array
from dataclasses import dataclass
from functools import lru_cache
import json
from math import isfinite

import pygame as pg

from game.saves import SaveError, SaveSlot


VOLUME_KEYS = ("master", "music", "effects")
SCORE_FALLBACKS = {
    "home": "apartment", "iv_home": "apartment", "night": "apartment",
    "campus_night": "room317", "lab_night": "room317", "restricted": "room317",
    "loop317": "campus_glitch", "lab_glitch": "campus_glitch",
    "endings": "menu", "memories": "sunlit",
    "ending_ideal": "sunlit", "ending_original": "credits", "ending_loop": "campus_glitch",
    "ending_recognition": "lab", "ending_verification": "control",
    "ending_reset": "apartment", "ending_notification": "room317",
}
EFFECTS = ("message", "footstep", "door", "interface", "puzzle_success", "puzzle_error")
AMBIENCE = {"rain": 0.20, "sunlight": 1.0}
FADE_SECONDS = 0.65
MUSIC_GAIN = 0.65
BEAUTIFUL_LIE_OVERRIDE = "beautiful_lie"
EXCERPT_DEFAULTS = {
    "menu_excerpt": {"start": 12.4, "duration": 21.8, "volume": 0.58},
    "reunion_excerpt": {"start": 2.0, "duration": 9.5, "volume": 0.32},
}


@dataclass
class Voice:
    channel: object
    name: str | None = None
    level: float = 0.0
    target: float = 0.0
    start_level: float = 0.0
    elapsed: float = FADE_SECONDS
    sound: object = None
    one_shot: bool = False

    def start(self, name, sound, *, one_shot=False):
        self.channel.set_volume(0)
        self.channel.play(sound, loops=0 if one_shot else -1)
        self.channel.set_volume(0)
        self.name, self.level, self.target = name, 0.0, 0.0
        self.sound = sound
        self.one_shot = one_shot

    def fade_to(self, target):
        if target != self.target:
            self.start_level = self.level
            self.target = target
            self.elapsed = 0

    def update(self, dt, volume):
        if self.name is None:
            return
        if self.one_shot and not self.channel.get_busy():
            self.name = self.sound = None
            return
        self.elapsed = min(FADE_SECONDS, self.elapsed + dt)
        progress = self.elapsed / FADE_SECONDS
        self.level = self.target if progress == 1 else self.start_level + (self.target - self.start_level) * progress
        self.channel.set_volume(self.level * volume)
        if self.level == 0 and self.target == 0:
            self.channel.stop()
            self.name = None
            self.sound = None


class Audio:
    def __init__(self, root, settings_path=None):
        self.root = root
        self.settings = SaveSlot(settings_path) if settings_path is not None else None
        try:
            stored = self.settings.read() if self.settings else {}
        except SaveError:
            stored = {}
        self.volumes = {}
        for key in VOLUME_KEYS:
            level = stored.get(key)
            self.volumes[key] = level if type(level) in (int, float) and 0 <= level <= 1 else 1.0
        self.scene = None
        self.pending_music = None
        self.played_excerpts = set()
        self.ambience = {}
        self.tracks = ()
        self.effect_channels = {}
        if pg.mixer.get_init():
            pg.mixer.set_num_channels(max(8, pg.mixer.get_num_channels()))
            pg.mixer.set_reserved(8)
            self.ambience = {name: Voice(pg.mixer.Channel(i)) for i, name in enumerate(AMBIENCE)}
            self.tracks = (Voice(pg.mixer.Channel(2)), Voice(pg.mixer.Channel(3)))
            self.effect_channels = dict.fromkeys((pg.mixer.Channel(i) for i in range(4, 8)), 0.0)

    @property
    def available(self):
        return bool(self.tracks and pg.mixer.get_init())

    @lru_cache(maxsize=16)
    def sound(self, folder, name):
        """Cache decoded local files, including failed lookups, for this session."""
        if not self.available:
            return None
        formats = ("ogg", "oga", "wav") if folder == "music" else ("wav", "ogg", "oga")
        for extension in formats:
            path = self.root / folder / f"{name}.{extension}"
            try:
                with path.open("rb") as stream:
                    return pg.mixer.Sound(file=stream)
            except (OSError, pg.error):
                continue
        shared = SCORE_FALLBACKS.get(name) if folder == "music" else None
        return self.sound(folder, shared) if shared else None

    def set_volume(self, bus, level):
        self.volumes[bus] = round(max(0.0, min(level, 1.0)), 2)
        self.update(0)
        try:
            if self.settings:
                self.settings.write(self.volumes)
        except OSError:
            return False
        return True

    def set_ambience(self, rain=0.0, sunlight=0.0):
        if not self.available:
            return
        for name, gain in (("rain", rain), ("sunlight", sunlight)):
            voice = self.ambience[name]
            if gain and voice.name is None:
                sound = self.sound("sounds", name)
                if sound is not None:
                    voice.start(name, sound)
            voice.fade_to(gain * AMBIENCE[name])

    @lru_cache(maxsize=8)
    def beautiful_lie_sound(self):
        if self.settings is None:
            return None
        directory = self.settings.path.parent / "soundtrack"
        for extension in ("mp3", "ogg", "wav"):
            path = directory / f"{BEAUTIFUL_LIE_OVERRIDE}.{extension}"
            try:
                with path.open("rb") as stream:
                    return pg.mixer.Sound(file=stream)
            except (OSError, pg.error):
                continue
        return None

    def soundtrack_excerpt(self, name):
        source = self.beautiful_lie_sound()
        if source is None:
            return None, 0.0
        config_path = self.settings.path.parent / "soundtrack" / "excerpts.json"
        try:
            config = json.loads(config_path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError, RecursionError):
            config = {}
        entry = config.get(name) if isinstance(config, dict) else None
        values = EXCERPT_DEFAULTS[name].copy()
        if isinstance(entry, dict):
            for key, limit in (("start", source.get_length()), ("duration", source.get_length()), ("volume", 1.0)):
                value = entry.get(key)
                if type(value) in (float, int) and 0 <= value <= limit and isfinite(value):
                    values[key] = value
        rate, sample_format, channels = pg.mixer.get_init()
        if sample_format != -16 or values["duration"] == 0 or values["volume"] == 0:
            return None, 0.0
        start = round(values["start"] * rate)
        length = round(values["duration"] * rate)
        frame_bytes = channels * 2
        samples = array("h", source.get_raw()[start * frame_bytes:(start + length) * frame_bytes])
        frames = len(samples) // channels
        if frames < 2:
            return None, 0.0
        # Fade the tail in the samples so it ends cleanly at the selected time.
        fade = min(round(rate * FADE_SECONDS), frames // 2)
        for index in range(frames - fade, frames):
            gain = (frames - 1 - index) / fade
            for channel in range(channels):
                position = index * channels + channel
                samples[position] = round(samples[position] * gain)
        return pg.mixer.Sound(buffer=samples.tobytes()), values["volume"] * MUSIC_GAIN

    def set_music(self, scene, *, beautiful_lie=False, excerpt=None):
        if not self.available:
            return
        override, gain = None, MUSIC_GAIN
        one_shot = False
        if beautiful_lie:
            override = self.beautiful_lie_sound()
            if override is not None:
                scene = BEAUTIFUL_LIE_OVERRIDE
        elif excerpt is not None:
            if self.scene == excerpt and (self.pending_music or any(voice.name == excerpt for voice in self.tracks)):
                return
            if excerpt not in self.played_excerpts:
                self.played_excerpts.add(excerpt)
                override, gain = self.soundtrack_excerpt(excerpt)
                if override is not None:
                    scene, one_shot = excerpt, True
        if scene == self.scene:
            return
        self.scene = scene
        self.pending_music = None
        if override is None:
            sound = self.sound("music", scene) if scene else None
            gain = MUSIC_GAIN
        else:
            sound = override
        if sound is None:
            for voice in self.tracks:
                voice.fade_to(0)
            return
        incoming = next((voice for voice in self.tracks if voice.sound is sound), None)
        if incoming is None and (override is not None or any(
                voice.name == BEAUTIFUL_LIE_OVERRIDE or voice.name in EXCERPT_DEFAULTS for voice in self.tracks)):
            self.pending_music = scene, sound, gain, one_shot
            for voice in self.tracks:
                voice.fade_to(0)
            self.start_waiting_music()
            return
        if incoming is None:
            incoming = min(self.tracks, key=lambda voice: (voice.name is not None, voice.level))
            incoming.start(scene, sound)
        for voice in self.tracks:
            voice.fade_to(MUSIC_GAIN if voice is incoming else 0)

    def start_waiting_music(self):
        if self.pending_music and all(voice.name is None for voice in self.tracks):
            name, sound, gain, one_shot = self.pending_music
            self.pending_music = None
            self.tracks[0].start(name, sound, one_shot=one_shot)
            self.tracks[0].fade_to(gain)

    def effect(self, name, level=0.65):
        if not self.available:
            return False
        sound = self.sound("sounds", name)
        if sound is None:
            return False
        channel = next((channel for channel in self.effect_channels if not channel.get_busy()), None)
        if channel is None:
            return False
        channel.play(sound)
        self.effect_channels[channel] = level
        channel.set_volume(level * self.volumes["effects"] * self.volumes["master"])
        return True

    def update(self, dt):
        if not self.available:
            return
        master = self.volumes["master"]
        effects = master * self.volumes["effects"]
        music = master * self.volumes["music"]
        for voice in self.ambience.values():
            voice.update(dt, effects)
        for voice in self.tracks:
            voice.update(dt, music)
        self.start_waiting_music()
        for channel, level in self.effect_channels.items():
            if channel.get_busy():
                channel.set_volume(level * effects)

    def stop(self):
        """Stop preview-owned playback without touching files."""
        if self.available:
            for voice in (*self.ambience.values(), *self.tracks):
                voice.channel.stop()
                voice.name = None
                voice.sound = None
                voice.level = voice.target = 0.0
            for channel in self.effect_channels:
                channel.stop()
        self.scene = None
        self.pending_music = None
