"""پالت رنگی، فونت‌ها، بارگذاری فونت وزیرمتن و ثابت‌های استایل ویجت RegionSync."""

import ctypes
from pathlib import Path
import sys

COLORS = {
    "transparent_key": "#010101",
    "card_bg": "#111827",
    "card_border": "#1f2937",
    "surface": "#182235",
    "surface_alt": "#0f172a",
    "text_primary": "#f8fafc",
    "text_secondary": "#94a3b8",
    "text_muted": "#64748b",
    "accent_cyan": "#38bdf8",
    "accent_cyan_hover": "#0284c7",
    "accent_green": "#4ade80",
    "accent_amber": "#fbbf24",
    "accent_red": "#f87171",
    "accent_purple": "#c084fc",
    "btn_secondary": "#1e293b",
    "btn_secondary_hover": "#334155",
    "btn_danger": "#7f1d1d",
    "btn_danger_hover": "#991b1b",
}

WINDOW_WIDTH = 340
WINDOW_HEIGHT = 465
CORNER_RADIUS = 18

FONT_UI = "Vazirmatn"
FONT_FA = "Vazirmatn"

_FONTS_LOADED = False


def load_bundled_fonts() -> bool:
    """بارگذاری خصوصی فونت‌های وزیرمتن از پوشه‌ی assets/fonts بدون نیاز به نصب روی ویندوز."""
    global _FONTS_LOADED
    if _FONTS_LOADED:
        return True

    base_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    fonts_dir = base_dir / "assets" / "fonts"
    if not fonts_dir.exists():
        return False

    FR_PRIVATE = 0x10
    loaded_any = False
    try:
        gdi32 = ctypes.windll.gdi32
        for font_file in fonts_dir.glob("*.ttf"):
            res = gdi32.AddFontResourceExW(str(font_file), FR_PRIVATE, 0)
            if res > 0:
                loaded_any = True
    except Exception:
        return False

    _FONTS_LOADED = loaded_any
    return loaded_any
