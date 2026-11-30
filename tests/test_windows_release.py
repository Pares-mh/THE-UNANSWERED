from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from game import saves


class WindowsReleaseTest(TestCase):
    def test_frozen_import_is_idempotent_and_keeps_source_and_explicit_slots(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            application = root / "application"
            legacy = application / ".saves"
            legacy.mkdir(parents=True)
            distributed = root / "local" / "THE UNANSWERED"
            distributed.mkdir(parents=True)
            existing = distributed / "progress.guidance.json"
            existing.write_bytes(b"existing settings")
            for name in saves.LEGACY_FILES:
                (legacy / name).write_bytes(name.encode())

            with (patch.object(saves.sys, "frozen", True, create=True),
                  patch.object(saves.sys, "executable", str(application / "THE UNANSWERED.exe")),
                  patch.dict(saves.os.environ, LOCALAPPDATA=str(distributed.parent))):
                slot = saves.SaveSlot()
                self.assertEqual(slot.path, distributed / "progress.json")
                for name in saves.LEGACY_FILES:
                    self.assertEqual((legacy / name).read_bytes(), name.encode())
                    expected = b"existing settings" if name == existing.name else name.encode()
                    self.assertEqual((distributed / name).read_bytes(), expected)
                slot.write({"chapter": 7})
                self.assertEqual(saves.SaveSlot().read()["chapter"], 7)
                explicit = root / "isolated.json"
                self.assertEqual(saves.SaveSlot(explicit).path, explicit)
                self.assertEqual(sorted(path.name for path in distributed.iterdir()), sorted(saves.LEGACY_FILES))
