"""
navigation_button.py

Reusable navigation button component for
Professional Network Scanner.
"""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from ui.theme import (
    DEFAULT_CORNER_RADIUS,
    MENU_FONT,
    PRIMARY_COLOR,
    SIDEBAR_COLOR,
    TEXT_PRIMARY,
)


class NavigationButton(ctk.CTkButton):
    """
    Reusable sidebar navigation button.

    Features:
        - Active state
        - Hover effect
        - Theme-driven styling
        - Reusable across the application
    """

    def __init__(
        self,
        master,
        text: str,
        command: Callable | None = None,
    ) -> None:
        super().__init__(
            master=master,
            text=text,
            command=command,
            font=MENU_FONT,
            height=42,
            corner_radius=DEFAULT_CORNER_RADIUS,
            anchor="w",
            fg_color=SIDEBAR_COLOR,
            hover_color=PRIMARY_COLOR,
            text_color=TEXT_PRIMARY,
            border_width=0,
        )

        self._active = False

    def set_active(self, active: bool) -> None:
        """
        Update the active state of the navigation button.

        Args:
            active:
                True to highlight the button.
                False to restore the default appearance.
        """

        self._active = active

        self.configure(
            fg_color=PRIMARY_COLOR if active else SIDEBAR_COLOR
        )

    @property
    def active(self) -> bool:
        """
        Return the current active state.
        """

        return self._active