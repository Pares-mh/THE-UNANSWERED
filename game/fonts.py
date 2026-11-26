from functools import lru_cache
from pathlib import Path

import pygame as pg

FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"


@lru_cache(maxsize=32)
def load_font(filename: str, size: int) -> pg.font.Font:
    """Load a bundled font directly, with Pygame's default as fallback."""
    try:
        font = pg.font.Font(str(FONT_DIR / filename), size)
        # SDL_ttf can return a Font for a corrupt file that fails on first use.
        font.render("M", False, "white")
    except (OSError, pg.error):
        return pg.font.Font(None, size)
    return font
