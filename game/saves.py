"""Versioned, local checkpoint storage."""

import json
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

from game.story import ROOT


class SaveError(ValueError):
    pass


LEGACY_FILES = ("progress.json", "progress.guidance.json", "progress.audio.json", "progress.endings.json")


def default_save_path():
    if not getattr(sys, "frozen", False):
        return ROOT / ".saves" / "progress.json"
    local_app_data = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    directory = local_app_data / "THE UNANSWERED"
    legacy = Path(sys.executable).parent / ".saves"
    for name in LEGACY_FILES:
        source, destination = legacy / name, directory / name
        if not source.is_file() or destination.exists():
            continue
        try:
            directory.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(dir=directory, delete=False) as stream:
                temporary = Path(stream.name)
                try:
                    stream.write(source.read_bytes())
                    stream.close()
                    # Publish a complete copy only if another instance has not saved it first.
                    os.link(temporary, destination)
                finally:
                    stream.close()
                    temporary.unlink(missing_ok=True)
        except OSError:
            # Leave the source in place so a later launch can retry the import.
            continue
    return directory / "progress.json"


class SaveSlot:
    VERSION = 1

    def __init__(self, path=None):
        self.path = path if path is not None else default_save_path()

    def read(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError, RecursionError) as error:
            raise SaveError("Save file is missing or unreadable.") from error
        if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != self.VERSION:
            raise SaveError("This save format is unsupported.")
        return data

    def write(self, state):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent, delete=False) as stream:
                temporary = stream.name
                json.dump({"version": self.VERSION, **state}, stream, ensure_ascii=False)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.path)
        finally:
            if temporary is not None and os.path.exists(temporary):
                os.unlink(temporary)
