"""نوار وضعیت پایین ویجت: نمایش تایم‌زون فعلی سیستم و پیام نتیجه‌ی عملیات."""

import customtkinter as ctk

from core.i18n import t
from core.region_sync import SystemRegionState
from ui.theme import COLORS, FONT_FA, FONT_UI


class StatusBar(ctk.CTkFrame):
    """نوار وضعیت پایین ویجت."""

    def __init__(self, master: ctk.CTkBaseClass, lang: str) -> None:
        super().__init__(
            master,
            fg_color=COLORS["surface_alt"],
            corner_radius=10,
            border_width=1,
            border_color=COLORS["card_border"],
        )
        self._lang = lang
        self._last_msg_key = "ready_msg"
        self._last_level = "info"

        sys_row = ctk.CTkFrame(self, fg_color="transparent")
        sys_row.pack(fill="x", padx=10, pady=(6, 2))

        self.sys_key = ctk.CTkLabel(
            sys_row,
            text="",
            font=ctk.CTkFont(family=FONT_FA, size=10),
            text_color=COLORS["text_muted"],
        )
        self.sys_key.pack(side="right")

        self.sys_val = ctk.CTkLabel(
            sys_row,
            text="...",
            font=ctk.CTkFont(family=FONT_UI, size=10, weight="bold"),
            text_color=COLORS["text_secondary"],
        )
        self.sys_val.pack(side="left")

        self.msg_label = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(family=FONT_FA, size=11),
            text_color=COLORS["text_secondary"],
            wraplength=295,
            justify="right",
        )
        self.msg_label.pack(anchor="e", padx=10, pady=(0, 6))

        self.apply_language(lang)

    def apply_font_size(self, base_size: int) -> None:
        delta = max(-2, min(3, base_size - 12))
        self.sys_key.configure(font=ctk.CTkFont(family=FONT_FA, size=max(9, 10 + delta)))
        self.sys_val.configure(
            font=ctk.CTkFont(family=FONT_UI, size=max(9, 10 + delta), weight="bold")
        )
        self.msg_label.configure(font=ctk.CTkFont(family=FONT_FA, size=11 + delta))

    def apply_language(self, lang: str) -> None:
        self._lang = lang
        self.sys_key.configure(text=t(lang, "sys_state_label"))
        if self._last_msg_key:
            self.set_message(t(lang, self._last_msg_key), self._last_level, msg_key=self._last_msg_key)

    def update_system_state(self, state: SystemRegionState) -> None:
        geo = state.geo_name or (str(state.geo_id) if state.geo_id else "?")
        self.sys_val.configure(text=f"{geo} · {state.timezone_id}")

    def set_message(self, text: str, level: str = "info", msg_key: str = "") -> None:
        self._last_msg_key = msg_key
        self._last_level = level
        color_map = {
            "info": COLORS["text_secondary"],
            "success": COLORS["accent_green"],
            "warning": COLORS["accent_amber"],
            "error": COLORS["accent_red"],
        }
        self.msg_label.configure(
            text=text,
            text_color=color_map.get(level, COLORS["text_secondary"]),
        )
