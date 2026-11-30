"""Offline mixer, optional scene tracks, and slot-scoped volume preferences."""

from dataclasses import dataclass
from functools import lru_cache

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
AMBIENCE = {"rain": 0.44, "sunlight": 1.0}
FADE_SECONDS = 0.65


@dataclass
class Voice:
    channel: object
    name: str | None = None
    level: float = 0.0
    target: float = 0.0
    start_level: float = 0.0
    elapsed: float = FADE_SECONDS
    sound: object = None

    def start(self, name, sound):
        self.channel.set_volume(0)
        self.channel.play(sound, loops=-1)
        self.channel.set_volume(0)
        self.name, self.level, self.target = name, 0.0, 0.0
        self.sound = sound

    def fade_to(self, target):
        if target != self.target:
            self.start_level = self.level
            self.target = target
            self.elapsed = 0

    def update(self, dt, volume):
        if self.name is None:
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

    def set_music(self, scene):
        if scene == self.scene or not self.available:
            return
        self.scene = scene
        sound = self.sound("music", scene) if scene else None
        if sound is None:
            for voice in self.tracks:
                voice.fade_to(0)
            return
        incoming = next((voice for voice in self.tracks if voice.sound is sound), None)
        if incoming is None:
            incoming = min(self.tracks, key=lambda voice: (voice.name is not None, voice.level))
            incoming.start(scene, sound)
        for voice in self.tracks:
            voice.fade_to(0.65 if voice is incoming else 0)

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
