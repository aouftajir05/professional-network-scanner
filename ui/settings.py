"""
settings.py

Settings page.
"""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from scanner.validation import ValidationError, validate_ports
from ui.theme import (
    BODY_FONT,
    ERROR_COLOR,
    SUCCESS_COLOR,
    TEXT_SECONDARY,
    TITLE_FONT,
)
from utils.settings_manager import (
    load_settings,
    reset_settings,
    save_settings,
)


class SettingsPage(ctk.CTkFrame):
    """
    Application settings page.

    Lets the user configure the theme and the default values
    pre-filled on the Network Scan page, and persists them to
    disk so they survive an app restart.
    """

    def __init__(
        self,
        master,
        on_settings_saved: Callable[[dict], None] | None = None,
    ) -> None:
        super().__init__(master)

        self._on_settings_saved = on_settings_saved

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        container = ctk.CTkFrame(self)
        container.grid(
            row=0,
            column=0,
            padx=30,
            pady=30,
            sticky="nsew",
        )
        container.grid_columnconfigure(1, weight=1)

        title = ctk.CTkLabel(
            container,
            text="Settings",
            font=TITLE_FONT,
        )
        title.grid(
            row=0,
            column=0,
            columnspan=2,
            padx=20,
            pady=(20, 25),
            sticky="w",
        )

        # --- Theme ---

        ctk.CTkLabel(container, text="Theme").grid(
            row=1,
            column=0,
            padx=20,
            pady=10,
            sticky="w",
        )

        self.theme_menu = ctk.CTkOptionMenu(
            container,
            values=["Dark", "Light", "System"],
        )
        self.theme_menu.grid(
            row=1,
            column=1,
            padx=20,
            pady=10,
            sticky="ew",
        )

        # --- Default timeout ---

        ctk.CTkLabel(container, text="Default Timeout (ms)").grid(
            row=2,
            column=0,
            padx=20,
            pady=10,
            sticky="w",
        )

        self.timeout_entry = ctk.CTkEntry(container)
        self.timeout_entry.grid(
            row=2,
            column=1,
            padx=20,
            pady=10,
            sticky="ew",
        )

        # --- Default ports ---

        ctk.CTkLabel(container, text="Default Ports").grid(
            row=3,
            column=0,
            padx=20,
            pady=10,
            sticky="w",
        )

        self.ports_entry = ctk.CTkEntry(
            container,
            placeholder_text="22,80,443",
        )
        self.ports_entry.grid(
            row=3,
            column=1,
            padx=20,
            pady=10,
            sticky="ew",
        )

        # --- Buttons ---

        button_row = ctk.CTkFrame(container, fg_color="transparent")
        button_row.grid(
            row=4,
            column=0,
            columnspan=2,
            padx=20,
            pady=(25, 10),
            sticky="ew",
        )
        button_row.grid_columnconfigure(0, weight=1)
        button_row.grid_columnconfigure(1, weight=1)

        self.save_button = ctk.CTkButton(
            button_row,
            text="Save Settings",
            command=self._save,
        )
        self.save_button.grid(row=0, column=0, padx=(0, 10), sticky="ew")

        self.reset_button = ctk.CTkButton(
            button_row,
            text="Reset to Defaults",
            fg_color="transparent",
            border_width=1,
            command=self._reset,
        )
        self.reset_button.grid(row=0, column=1, padx=(10, 0), sticky="ew")

        # --- Status message ---

        self.status_label = ctk.CTkLabel(
            container,
            text="",
            font=BODY_FONT,
            text_color=TEXT_SECONDARY,
        )
        self.status_label.grid(
            row=5,
            column=0,
            columnspan=2,
            padx=20,
            pady=(5, 20),
            sticky="w",
        )

        self._load_into_fields()

    # ------------------------------------------------------------------

    def _load_into_fields(self) -> None:
        """
        Populate the form with the currently saved settings.
        """

        settings = load_settings()

        self.theme_menu.set(settings["theme"].capitalize())

        self.timeout_entry.delete(0, "end")
        self.timeout_entry.insert(0, str(settings["default_timeout_ms"]))

        self.ports_entry.delete(0, "end")
        self.ports_entry.insert(0, settings["default_ports"])

    def _save(self) -> None:
        """
        Validate and persist the settings, then apply them
        immediately (theme change takes effect right away).
        """

        timeout_raw = self.timeout_entry.get().strip()
        ports_raw = self.ports_entry.get().strip()

        try:
            timeout_ms = int(timeout_raw)
            if timeout_ms <= 0:
                raise ValueError

        except ValueError:
            self._set_status(
                "Timeout must be a positive whole number (ms).",
                error=True,
            )
            return

        try:
            validate_ports(ports_raw)

        except ValidationError as exc:
            self._set_status(f"Invalid default ports: {exc}", error=True)
            return

        settings = {
            "theme": self.theme_menu.get().lower(),
            "default_timeout_ms": timeout_ms,
            "default_ports": ports_raw,
        }

        try:
            save_settings(settings)

        except OSError as exc:
            self._set_status(f"Could not save settings: {exc}", error=True)
            return

        ctk.set_appearance_mode(settings["theme"])

        if self._on_settings_saved is not None:
            self._on_settings_saved(settings)

        self._set_status("Settings saved.", error=False)

    def _reset(self) -> None:
        """
        Reset settings to their defaults, both on disk and
        in the form, and apply them immediately.
        """

        settings = reset_settings()
        self._load_into_fields()

        ctk.set_appearance_mode(settings["theme"])

        if self._on_settings_saved is not None:
            self._on_settings_saved(settings)

        self._set_status("Settings reset to defaults.", error=False)

    def _set_status(self, message: str, error: bool) -> None:
        self.status_label.configure(
            text=message,
            text_color=ERROR_COLOR if error else SUCCESS_COLOR,
        )
