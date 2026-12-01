"""نوار بالای ویجت: عنوان، وضعیت Admin، دکمه‌ی تنظیمات، مینیمایز به Tray، پین و بستن."""

from typing import Callable
import customtkinter as ctk

from core.i18n import t
from ui.theme import COLORS, FONT_FA, FONT_UI


class HeaderBar(ctk.CTkFrame):
    """هدر قابل درگ ویجت با دکمه‌های کنترلی سریع."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        lang: str,
        is_admin_mode: bool,
        on_toggle_topmost: Callable[[], bool],
        on_toggle_language: Callable[[], None],
        on_toggle_settings: Callable[[], None],
        on_minimize_tray: Callable[[], None],
        on_toggle_compact: Callable[[], None],
        on_elevate: Callable[[], None],
        on_close: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color="transparent", height=32)
        self.pack_propagate(False)

        self._lang = lang
        self._is_admin_mode = is_admin_mode
        self._on_toggle_topmost = on_toggle_topmost

        self.title_label = ctk.CTkLabel(
            self,
            text="🌐 RegionSync",
            font=ctk.CTkFont(family=FONT_UI, size=12, weight="bold"),
            text_color=COLORS["accent_cyan"],
        )
        self.title_label.pack(side="left", padx=(4, 2))

        if is_admin_mode:
            self.admin_badge = ctk.CTkLabel(
                self,
                text=t(lang, "admin_badge"),
                font=ctk.CTkFont(family=FONT_UI, size=9, weight="bold"),
                text_color=COLORS["accent_green"],
                fg_color="#052e16",
                corner_radius=6,
                width=42,
                height=18,
            )
            self.admin_badge.pack(side="left", padx=2)
        else:
            self.admin_badge = ctk.CTkButton(
                self,
                text=t(lang, "elevate_btn"),
                command=on_elevate,
                font=ctk.CTkFont(family=FONT_FA, size=10, weight="bold"),
                text_color=COLORS["accent_amber"],
                fg_color="#451a03",
                hover_color="#78350f",
                corner_radius=6,
                width=56,
                height=20,
            )
            self.admin_badge.pack(side="left", padx=2)

        self.close_btn = ctk.CTkButton(
            self,
            text="✕",
            command=on_close,
            width=24,
            height=24,
            corner_radius=7,
            fg_color="transparent",
            hover_color=COLORS["btn_danger"],
            text_color=COLORS["text_secondary"],
            font=ctk.CTkFont(family=FONT_UI, size=12, weight="bold"),
        )
        self.close_btn.pack(side="right", padx=(1, 3))

        self.tray_btn = ctk.CTkButton(
            self,
            text="—",
            command=on_minimize_tray,
            width=24,
            height=24,
            corner_radius=7,
            fg_color="transparent",
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["text_secondary"],
            font=ctk.CTkFont(family=FONT_UI, size=11, weight="bold"),
        )
        self.tray_btn.pack(side="right", padx=1)

        self.compact_btn = ctk.CTkButton(
            self,
            text="▾",
            command=on_toggle_compact,
            width=24,
            height=24,
            corner_radius=7,
            fg_color="transparent",
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["text_secondary"],
            font=ctk.CTkFont(family=FONT_UI, size=13),
        )
        self.compact_btn.pack(side="right", padx=1)

        self.settings_btn = ctk.CTkButton(
            self,
            text="⚙",
            command=on_toggle_settings,
            width=24,
            height=24,
            corner_radius=7,
            fg_color="transparent",
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["text_secondary"],
            font=ctk.CTkFont(family=FONT_UI, size=13),
        )
        self.settings_btn.pack(side="right", padx=1)

        self.pin_btn = ctk.CTkButton(
            self,
            text="📌",
            command=self._handle_pin,
            width=24,
            height=24,
            corner_radius=7,
            fg_color=COLORS["btn_secondary"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["accent_cyan"],
            font=ctk.CTkFont(family=FONT_FA, size=11),
        )
        self.pin_btn.pack(side="right", padx=1)

        self.lang_btn = ctk.CTkButton(
            self,
            text="EN" if lang == "fa" else "فا",
            command=on_toggle_language,
            width=36,
            height=22,
            corner_radius=7,
            fg_color=COLORS["btn_secondary"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["accent_cyan"],
            font=ctk.CTkFont(family=FONT_FA, size=10, weight="bold"),
        )
        self.lang_btn.pack(side="right", padx=(1, 2))

    def _handle_pin(self) -> None:
        is_top = self._on_toggle_topmost()
        if is_top:
            self.pin_btn.configure(
                fg_color=COLORS["btn_secondary"],
                text_color=COLORS["accent_cyan"],
            )
        else:
            self.pin_btn.configure(
                fg_color="transparent",
                text_color=COLORS["text_muted"],
            )

    def set_compact_icon(self, compact: bool) -> None:
        self.compact_btn.configure(text="▸" if compact else "▾")

    def set_settings_active(self, active: bool) -> None:
        self.settings_btn.configure(
            fg_color=COLORS["btn_secondary"] if active else "transparent",
            text_color=COLORS["accent_cyan"] if active else COLORS["text_secondary"],
        )

    def apply_language(self, lang: str) -> None:
        self._lang = lang
        self.lang_btn.configure(text="EN" if lang == "fa" else "فا")
        if self._is_admin_mode:
            self.admin_badge.configure(text=t(lang, "admin_badge"))
        else:
            self.admin_badge.configure(text=t(lang, "elevate_btn"))

    def bind_drag(self, on_press, on_motion) -> None:
        for widget in (self, self.title_label):
            widget.bind("<ButtonPress-1>", on_press)
            widget.bind("<B1-Motion>", on_motion)
