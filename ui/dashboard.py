"""
dashboard.py

Dashboard component for
Professional Network Scanner.
"""

from __future__ import annotations

import customtkinter as ctk

from ui.theme import (
    BACKGROUND_COLOR,
    BODY_FONT,
    PRIMARY_COLOR,
    SIDEBAR_COLOR,
    STATUS_FONT,
    SUBTITLE_FONT,
    SUCCESS_COLOR,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TITLE_FONT,
)
from utils.history_manager import clear_history, load_history


class _StatCard(ctk.CTkFrame):
    """
    Small stat tile showing a single number + label.
    """

    def __init__(self, parent, label: str) -> None:
        super().__init__(
            master=parent,
            fg_color=SIDEBAR_COLOR,
            corner_radius=10,
        )

        self.value_label = ctk.CTkLabel(
            self,
            text="0",
            font=("Segoe UI", 30, "bold"),
            text_color=TEXT_PRIMARY,
        )
        self.value_label.pack(padx=20, pady=(18, 0), anchor="w")

        ctk.CTkLabel(
            self,
            text=label,
            font=STATUS_FONT,
            text_color=TEXT_SECONDARY,
        ).pack(padx=20, pady=(0, 16), anchor="w")

    def set_value(self, value: str) -> None:
        self.value_label.configure(text=value)


class Dashboard(ctk.CTkFrame):
    """
    Main dashboard area.

    Shows summary statistics and a list of recent scans, pulled
    from the persisted scan history.
    """

    def __init__(self, parent) -> None:
        super().__init__(
            master=parent,
            fg_color=BACKGROUND_COLOR,
            corner_radius=0,
        )

        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._create_widgets()
        self.refresh()

    def _create_widgets(self) -> None:
        """
        Create dashboard widgets.
        """

        header_row = ctk.CTkFrame(self, fg_color="transparent")
        header_row.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        header_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header_row,
            text="Dashboard",
            font=TITLE_FONT,
            text_color=TEXT_PRIMARY,
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            header_row,
            text="Refresh",
            width=90,
            command=self.refresh,
        ).grid(row=0, column=1, padx=(10, 0))

        ctk.CTkButton(
            header_row,
            text="Clear History",
            width=110,
            fg_color="transparent",
            border_width=1,
            command=self._clear_history,
        ).grid(row=0, column=2, padx=(10, 0))

        # --- Stat cards ---

        cards_row = ctk.CTkFrame(self, fg_color="transparent")
        cards_row.grid(row=1, column=0, padx=20, pady=(10, 10), sticky="ew")
        cards_row.grid_columnconfigure((0, 1, 2), weight=1)

        self.total_scans_card = _StatCard(cards_row, "Total Scans")
        self.total_scans_card.grid(row=0, column=0, padx=(0, 8), sticky="ew")

        self.open_ports_card = _StatCard(cards_row, "Open Ports Found")
        self.open_ports_card.grid(row=0, column=1, padx=8, sticky="ew")

        self.last_scan_card = _StatCard(cards_row, "Last Scan Target")
        self.last_scan_card.grid(row=0, column=2, padx=(8, 0), sticky="ew")

        # --- Recent scans list ---

        list_container = ctk.CTkFrame(
            self,
            fg_color=SIDEBAR_COLOR,
            corner_radius=10,
        )
        list_container.grid(
            row=2,
            column=0,
            padx=20,
            pady=(10, 20),
            sticky="nsew",
        )
        list_container.grid_rowconfigure(1, weight=1)
        list_container.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            list_container,
            text="Recent Scans",
            font=SUBTITLE_FONT,
            text_color=TEXT_PRIMARY,
        ).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        self.history_scroll = ctk.CTkScrollableFrame(
            list_container,
            fg_color="transparent",
        )
        self.history_scroll.grid(
            row=1,
            column=0,
            padx=10,
            pady=(0, 10),
            sticky="nsew",
        )
        self.history_scroll.grid_columnconfigure(0, weight=1)

    def refresh(self) -> None:
        """
        Reload scan history from disk and update all widgets.
        Safe to call any time (e.g. whenever this page becomes
        visible, or right after a scan finishes).
        """

        history = load_history()

        self.total_scans_card.set_value(str(len(history)))

        total_open_ports = sum(
            len(record.get("open_ports", [])) for record in history
        )
        self.open_ports_card.set_value(str(total_open_ports))

        last_target = history[-1]["target"] if history else "-"
        self.last_scan_card.set_value(last_target)

        self._populate_history_list(history)

    def _populate_history_list(self, history: list[dict]) -> None:

        for widget in self.history_scroll.winfo_children():
            widget.destroy()

        if not history:
            ctk.CTkLabel(
                self.history_scroll,
                text="No scans yet. Run a scan from the Network Scan page.",
                font=BODY_FONT,
                text_color=TEXT_SECONDARY,
            ).grid(row=0, column=0, padx=10, pady=15, sticky="w")
            return

        # Most recent first.
        for row, record in enumerate(reversed(history)):

            entry = ctk.CTkFrame(
                self.history_scroll,
                fg_color=BACKGROUND_COLOR,
                corner_radius=8,
            )
            entry.grid(row=row, column=0, padx=5, pady=5, sticky="ew")
            entry.grid_columnconfigure(1, weight=1)

            open_count = len(record.get("open_ports", []))

            ctk.CTkLabel(
                entry,
                text=record.get("target", "?"),
                font=("Segoe UI", 14, "bold"),
                text_color=TEXT_PRIMARY,
                anchor="w",
            ).grid(row=0, column=0, padx=(12, 20), pady=10, sticky="w")

            ctk.CTkLabel(
                entry,
                text=(
                    f"{record.get('ports_scanned', 0)} ports scanned  •  "
                    f"{record.get('duration_seconds', 0)}s"
                ),
                font=STATUS_FONT,
                text_color=TEXT_SECONDARY,
                anchor="w",
            ).grid(row=0, column=1, sticky="w")

            ctk.CTkLabel(
                entry,
                text=f"{open_count} open",
                font=("Segoe UI", 13, "bold"),
                text_color=SUCCESS_COLOR if open_count else TEXT_SECONDARY,
            ).grid(row=0, column=2, padx=12)

            ctk.CTkLabel(
                entry,
                text=record.get("timestamp", ""),
                font=STATUS_FONT,
                text_color=TEXT_SECONDARY,
            ).grid(row=0, column=3, padx=(0, 12))

    def _clear_history(self) -> None:
        clear_history()
        self.refresh()
