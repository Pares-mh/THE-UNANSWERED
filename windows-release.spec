# PyInstaller one-folder build. Build from a Windows 64-bit project environment.
from pathlib import Path
import os

from PyInstaller.utils.hooks import collect_data_files, copy_metadata

root = Path(SPECPATH)
assets = [(str(root / "data" / "*.json"), "data")]
for folder, pattern in (("images", "*.png"), ("sounds", "*.wav"), ("music", "*.wav"),
                        ("fonts", "*.ttf"), ("fonts", "OFL-*.txt")):
    assets.append((str(root / folder / pattern), folder))

analysis = Analysis(
    [str(root / "main.py")],
    pathex=[str(root)],
    datas=assets + collect_data_files("pgzero", includes=["data/icon.png"]) + copy_metadata("pgzero"),
    excludes=["tkinter", "pygame.examples", "pygame.tests", "unittest"],
    module_collection_mode={"pgzero": "py", "pygame": "py"},
)
pyz = PYZ(analysis.pure)
exe = EXE(
    pyz, analysis.scripts, [],
    exclude_binaries=True, name="THE UNANSWERED", console=os.environ.get("UNANSWERED_BUILD_CONSOLE") == "1", upx=False,
    icon=str(root / "images" / "windows.ico"),
)
coll = COLLECT(exe, analysis.binaries, analysis.datas, name="THE UNANSWERED", upx=False)
