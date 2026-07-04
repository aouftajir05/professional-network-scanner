"""
sidebar.py

Professional sidebar component for
Professional Network Scanner.
"""

from __future__ import annotations

import customtkinter as ctk

from ui.components.navigation_button import NavigationButton
from ui.theme import (
    MENU_FONT,
    SIDEBAR_COLOR,
    SIDEBAR_WIDTH,
    TITLE_FONT,
    PADDING_SMALL,
    PADDING_MEDIUM,
    PADDING_LARGE,
    PADDING_XLARGE,
)


class Sidebar(ctk.CTkFrame):
    """
    Left navigation sidebar.
    """

    def __init__(self, parent, on_page_change=None) -> None:
        super().__init__(
            master=parent,
            width=SIDEBAR_WIDTH,
            fg_color=SIDEBAR_COLOR,
            corner_radius=0,
        )

        self._on_page_change = on_page_change

        self.grid_propagate(False)

        self._buttons: list[NavigationButton] = []

        self._create_widgets()

    def _create_widgets(self) -> None:
        """
        Create sidebar widgets.
        """

        title = ctk.CTkLabel(
            self,
            text="Navigation",
            font=TITLE_FONT,
        )

        title.pack(
            pady=(PADDING_XLARGE, PADDING_LARGE)
        )

        menu_items = (
            "Dashboard",
            "Network Scan",
            "Export Results",
            "Settings",
        )

        for item in menu_items:

            button = NavigationButton(
                master=self,
                text=item,
                command=lambda name=item: self._on_navigation(name),
            )

            button.pack(
                fill="x",
                padx=PADDING_MEDIUM,
                pady=PADDING_SMALL,
            )

            self._buttons.append(button)

        if self._buttons:
            self._buttons[0].set_active(True)

    def _on_navigation(self, selected: str) -> None:
        """
        Handle navigation button selection.
        """

        for button in self._buttons:
            button.set_active(
                button.cget("text") == selected
            )

        if self._on_page_change is not None:
            self._on_page_change(selected)