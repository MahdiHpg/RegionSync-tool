"""دکمه‌های اصلی همگام‌سازی یک‌کلیک، بازگشت به تهران و تغییر Culture."""

from typing import Callable
import customtkinter as ctk

from core.i18n import t
from ui.theme import COLORS, FONT_FA


class ActionBar(ctk.CTkFrame):
    """دکمه‌های کنترلی همگام‌سازی و بازگشت."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        lang: str,
        sync_culture: bool,
        on_sync: Callable[[], None],
        on_restore: Callable[[], None],
        on_culture_change: Callable[[bool], None],
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self._lang = lang
        self._busy = False

        self.sync_btn = ctk.CTkButton(
            self,
            text="",
            command=on_sync,
            height=38,
            corner_radius=11,
            fg_color=COLORS["accent_cyan"],
            hover_color=COLORS["accent_cyan_hover"],
            text_color="#082f49",
            font=ctk.CTkFont(family=FONT_FA, size=13, weight="bold"),
        )
        self.sync_btn.pack(fill="x", pady=(0, 7))

        bottom_row = ctk.CTkFrame(self, fg_color="transparent")
        bottom_row.pack(fill="x")

        self.restore_btn = ctk.CTkButton(
            bottom_row,
            text="",
            command=on_restore,
            height=30,
            width=142,
            corner_radius=9,
            fg_color=COLORS["btn_secondary"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["text_primary"],
            font=ctk.CTkFont(family=FONT_FA, size=11, weight="bold"),
        )
        self.restore_btn.pack(side="right")

        self.culture_var = ctk.BooleanVar(value=sync_culture)
        self.culture_switch = ctk.CTkCheckBox(
            bottom_row,
            text="",
            variable=self.culture_var,
            command=lambda: on_culture_change(bool(self.culture_var.get())),
            font=ctk.CTkFont(family=FONT_FA, size=10),
            text_color=COLORS["text_secondary"],
            fg_color=COLORS["accent_cyan"],
            hover_color=COLORS["accent_cyan_hover"],
            checkbox_width=16,
            checkbox_height=16,
            corner_radius=5,
        )
        self.culture_switch.pack(side="left", pady=2)

        self.apply_language(lang)

    def apply_font_size(self, base_size: int) -> None:
        delta = max(-2, min(3, base_size - 12))
        self.sync_btn.configure(font=ctk.CTkFont(family=FONT_FA, size=13 + delta, weight="bold"))
        self.restore_btn.configure(
            font=ctk.CTkFont(family=FONT_FA, size=11 + delta, weight="bold")
        )
        self.culture_switch.configure(font=ctk.CTkFont(family=FONT_FA, size=max(9, 10 + delta)))

    def apply_language(self, lang: str) -> None:
        self._lang = lang
        self.restore_btn.configure(text=t(lang, "restore_btn"))
        self.culture_switch.configure(text=t(lang, "culture_chk"))
        self.sync_btn.configure(
            text=t(lang, "sync_busy") if self._busy else t(lang, "sync_btn")
        )

    def set_sync_culture(self, enabled: bool) -> None:
        self.culture_var.set(enabled)

    def should_sync_culture(self) -> bool:
        return bool(self.culture_var.get())

    def set_busy(self, busy: bool) -> None:
        self._busy = busy
        state = "disabled" if busy else "normal"
        self.sync_btn.configure(state=state)
        self.restore_btn.configure(state=state)
        self.sync_btn.configure(
            text=t(self._lang, "sync_busy") if busy else t(self._lang, "sync_btn")
        )
