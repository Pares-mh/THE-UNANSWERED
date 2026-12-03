"""Validated PNG contracts shared by gameplay and developer previews."""

from functools import lru_cache
from io import BytesIO

import pygame as pg


PORTRAIT_IDS = ("rs", "original_rs", "saizo", "dr_voss", "mira", "lula", "echo")
PORTRAIT_SIZE = (96, 96)
LOGO_SIZE = (320, 90)
DIALOGUE_ART = {
    "laptop": "dialogue_laptop_detail",
    "saizo": "dialogue_phone_detail",
    "unknown": "dialogue_opening_notification",
    "echo_window": "dialogue_echo_window",
    "offer": "dialogue_veritas_offer",
}


@lru_cache(maxsize=96)
def png_asset(path, size, mode="opaque"):
    """Return the decoded surface and a status. Reopen the app to refresh assets."""
    try:
        data = path.read_bytes()
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            return None, "invalid PNG"
        image = pg.image.load(BytesIO(data), path.name)
    except FileNotFoundError:
        return None, "missing"
    except (OSError, pg.error):
        return None, "unreadable PNG"
    if image.get_size() != size:
        width, height = image.get_size()
        return None, f"wrong size ({width} × {height})"
    if mode == "rgba" and not image.get_masks()[3]:
        return None, "missing alpha channel"
    if mode == "raw":
        return image, "external"
    return (image.convert() if mode == "opaque" else image.convert_alpha()), "external"


def png(root, name, size, mode="opaque"):
    return png_asset(root / "images" / f"{name}.png", size, mode)[0]


def portrait_id(speaker):
    speaker = speaker.casefold()
    if speaker.startswith("original rs") or "· original rs" in speaker:
        return "original_rs"
    person = speaker.split("·", 1)[0].strip()
    return {"rs": "rs", "saizo": "saizo", "dr. voss": "dr_voss", "mira": "mira",
            "lula": "lula", "echo": "echo"}.get(person)
