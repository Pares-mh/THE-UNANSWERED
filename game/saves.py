"""Versioned, local checkpoint storage."""

import json
import os
from tempfile import NamedTemporaryFile

from game.story import ROOT


class SaveError(ValueError):
    pass


class SaveSlot:
    VERSION = 1

    def __init__(self, path=None):
        self.path = path if path is not None else ROOT / ".saves" / "progress.json"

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
