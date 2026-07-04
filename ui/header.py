"""
header.py

Header component for
Professional Network Scanner.
"""

from __future__ import annotations

import customtkinter as ctk

from config import APP_NAME
from ui.theme import (
    HEADER_COLOR,
    HEADER_HEIGHT,
    TEXT_PRIMARY,
    TITLE_FONT,
)


class Header(ctk.CTkFrame):
    """
    Application header component.
    """

    def __init__(self, parent) -> None:
        super().__init__(
            master=parent,
            height=HEADER_HEIGHT,
            fg_color=HEADER_COLOR,
            corner_radius=0,
        )

        self.pack_propagate(False)

        self._create_widgets()

    def _create_widgets(self) -> None:
        """
        Create header widgets.
        """

        title = ctk.CTkLabel(
            self,
            text=APP_NAME,
            text_color=TEXT_PRIMARY,
            font=TITLE_FONT,
        )

        title.pack(expand=True)