"""
statusbar.py

Status bar component for
Professional Network Scanner.
"""

from __future__ import annotations

import customtkinter as ctk

from ui.theme import (
    BODY_FONT,
    STATUSBAR_COLOR,
    TEXT_SECONDARY,
)


class StatusBar(ctk.CTkFrame):
    """
    Bottom application status bar.

    Displays application status information.
    Future milestones will update this bar with
    scan progress, errors and notifications.
    """

    def __init__(self, parent) -> None:
        super().__init__(
            master=parent,
            height=32,
            fg_color=STATUSBAR_COLOR,
            corner_radius=0,
        )

        self.grid_propagate(False)

        self._status_label: ctk.CTkLabel

        self._create_widgets()

    def _create_widgets(self) -> None:
        """
        Create status bar widgets.
        """

        self._status_label = ctk.CTkLabel(
            self,
            text="Ready",
            font=BODY_FONT,
            text_color=TEXT_SECONDARY,
        )

        self._status_label.pack(
            side="left",
            padx=12,
        )

    def set_status(self, message: str) -> None:
        """
        Update the displayed status message.

        Args:
            message:
                Status text to display.
        """

        self._status_label.configure(text=message)