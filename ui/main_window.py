"""
main_window.py

Main application window for
Professional Network Scanner.
"""

from __future__ import annotations

import customtkinter as ctk

from config import (
    APP_NAME,
    APP_VERSION,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)

from ui.dashboard import Dashboard
from ui.export_results import ExportResultsPage
from ui.header import Header
from ui.network_scan import NetworkScanPage
from ui.settings import SettingsPage
from ui.sidebar import Sidebar
from ui.statusbar import StatusBar
from utils.settings_manager import load_settings


class MainWindow(ctk.CTk):
    """
    Main application window.
    """

    def __init__(self) -> None:
        super().__init__()

        self._configure_application()
        self._configure_grid()
        self._create_components()

    def _configure_application(self) -> None:
        """
        Configure application.
        """

        ctk.set_appearance_mode(load_settings()["theme"])
        ctk.set_default_color_theme("blue")

        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(900, 600)

    def _configure_grid(self) -> None:
        """
        Configure layout.
        """

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(1, weight=1)

    def _create_components(self) -> None:
        """
        Create UI.
        """

        self.header = Header(self)
        self.header.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
        )

        self.sidebar = Sidebar(
            self,
            on_page_change=self.show_page,
        )
        self.sidebar.grid(
            row=1,
            column=0,
            sticky="ns",
        )

        self.content = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )
        self.content.grid(
            row=1,
            column=1,
            sticky="nsew",
        )

        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.dashboard = Dashboard(self.content)
        self.network_scan = NetworkScanPage(self.content)
        self.export_results = ExportResultsPage(self.content)
        self.settings = SettingsPage(
            self.content,
            on_settings_saved=self._on_settings_saved,
        )

        self.pages = {
            "Dashboard": self.dashboard,
            "Network Scan": self.network_scan,
            "Export Results": self.export_results,
            "Settings": self.settings,
        }

        for page in self.pages.values():
            page.grid(
                row=0,
                column=0,
                sticky="nsew",
            )

        self.show_page("Dashboard")

        self.statusbar = StatusBar(self)
        self.statusbar.grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="ew",
        )

    def show_page(
        self,
        page_name: str,
    ) -> None:
        """
        Show selected page.
        """

        page = self.pages.get(page_name)

        if page is not None:
            if page_name == "Dashboard":
                self.dashboard.refresh()
            elif page_name == "Export Results":
                self.export_results.reload_history()

            page.tkraise()

    def _on_settings_saved(self, settings: dict) -> None:
        """
        Called by SettingsPage whenever settings are saved or
        reset, so other pages can pick up the new values live
        without needing an app restart.
        """

        self.network_scan.apply_defaults(settings)