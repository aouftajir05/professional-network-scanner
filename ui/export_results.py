"""
export_results.py

Export Results page.
"""

from __future__ import annotations

import csv
import json
from tkinter import filedialog

import customtkinter as ctk

from ui.theme import (
    BODY_FONT,
    ERROR_COLOR,
    SUCCESS_COLOR,
    TEXT_SECONDARY,
    TITLE_FONT,
)
from utils.history_manager import load_history

ALL_SCANS_LABEL = "All Scans (summary)"


class ExportResultsPage(ctk.CTkFrame):
    """
    Export Results page.

    Lets the user export either a single past scan (full
    port-by-port detail) or a summary of every scan in the
    history, to CSV, JSON, or plain text.
    """

    def __init__(self, master) -> None:
        super().__init__(master)

        self._history: list[dict] = []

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

        header_row = ctk.CTkFrame(container, fg_color="transparent")
        header_row.grid(
            row=0, column=0, columnspan=2,
            padx=20, pady=(20, 25), sticky="ew",
        )
        header_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header_row,
            text="Export Results",
            font=TITLE_FONT,
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            header_row,
            text="Refresh List",
            width=110,
            command=self.reload_history,
        ).grid(row=0, column=1)

        # --- Scan selector ---

        ctk.CTkLabel(container, text="Scan to Export").grid(
            row=1, column=0, padx=20, pady=10, sticky="w",
        )

        self.scan_menu = ctk.CTkOptionMenu(container, values=[ALL_SCANS_LABEL])
        self.scan_menu.grid(row=1, column=1, padx=20, pady=10, sticky="ew")

        # --- Format selector ---

        ctk.CTkLabel(container, text="Format").grid(
            row=2, column=0, padx=20, pady=10, sticky="w",
        )

        self.format_menu = ctk.CTkOptionMenu(
            container,
            values=["CSV", "JSON", "TXT"],
        )
        self.format_menu.grid(row=2, column=1, padx=20, pady=10, sticky="ew")

        # --- Export button ---

        self.export_button = ctk.CTkButton(
            container,
            text="Export...",
            command=self._export,
        )
        self.export_button.grid(
            row=3, column=0, columnspan=2,
            padx=20, pady=(20, 10), sticky="ew",
        )

        # --- Status message ---

        self.status_label = ctk.CTkLabel(
            container,
            text="",
            font=BODY_FONT,
            text_color=TEXT_SECONDARY,
        )
        self.status_label.grid(
            row=4, column=0, columnspan=2,
            padx=20, pady=(5, 20), sticky="w",
        )

        self.reload_history()

    # ------------------------------------------------------------------

    def reload_history(self) -> None:
        """
        Refresh the dropdown of exportable scans from disk.
        """

        self._history = load_history()

        labels = [ALL_SCANS_LABEL] + [
            f"{record['timestamp']}  —  {record['target']}"
            f"  ({record['ports_scanned']} ports)"
            for record in reversed(self._history)
        ]

        self.scan_menu.configure(values=labels)
        self.scan_menu.set(labels[0])

        if not self._history:
            self._set_status("No scan history yet. Run a scan first.", error=False)
        else:
            self._set_status("", error=False)

    def _selected_record(self) -> dict | None:
        """
        Return the history record matching the current dropdown
        selection, or None if "All Scans" is selected.
        """

        selected = self.scan_menu.get()

        if selected == ALL_SCANS_LABEL or not self._history:
            return None

        # Dropdown is built newest-first; map back to the record.
        for record in reversed(self._history):
            label = (
                f"{record['timestamp']}  —  {record['target']}"
                f"  ({record['ports_scanned']} ports)"
            )
            if label == selected:
                return record

        return None

    def _export(self) -> None:

        if not self._history:
            self._set_status("Nothing to export yet.", error=True)
            return

        fmt = self.format_menu.get().lower()
        record = self._selected_record()

        extensions = {"csv": ".csv", "json": ".json", "txt": ".txt"}
        default_ext = extensions[fmt]

        default_name = (
            "scan_history" if record is None
            else f"scan_{record['target'].replace('/', '_')}"
        )

        path = filedialog.asksaveasfilename(
            title="Export Results",
            defaultextension=default_ext,
            initialfile=default_name + default_ext,
            filetypes=[(fmt.upper(), f"*{default_ext}"), ("All Files", "*.*")],
        )

        if not path:
            # User cancelled the save dialog.
            return

        try:
            if fmt == "csv":
                self._export_csv(path, record)
            elif fmt == "json":
                self._export_json(path, record)
            else:
                self._export_txt(path, record)

        except OSError as exc:
            self._set_status(f"Could not write file: {exc}", error=True)
            return

        self._set_status(f"Exported to {path}", error=False)

    # ------------------------------------------------------------------
    # Format writers
    # ------------------------------------------------------------------

    def _export_csv(self, path: str, record: dict | None) -> None:

        with open(path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)

            if record is not None:
                writer.writerow(["Target", "Timestamp", "Port", "Status"])
                for port_result in record["results"]:
                    writer.writerow([
                        record["target"],
                        record["timestamp"],
                        port_result["port"],
                        port_result["status"],
                    ])
            else:
                writer.writerow([
                    "Timestamp", "Target", "Ports Scanned",
                    "Open Ports", "Duration (s)",
                ])
                for rec in self._history:
                    writer.writerow([
                        rec["timestamp"],
                        rec["target"],
                        rec["ports_scanned"],
                        " ".join(str(p) for p in rec["open_ports"]),
                        rec["duration_seconds"],
                    ])

    def _export_json(self, path: str, record: dict | None) -> None:

        data = record if record is not None else self._history

        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)

    def _export_txt(self, path: str, record: dict | None) -> None:

        with open(path, "w", encoding="utf-8") as fh:

            if record is not None:
                fh.write(f"Target    : {record['target']}\n")
                fh.write(f"Timestamp : {record['timestamp']}\n")
                fh.write(f"Duration  : {record['duration_seconds']}s\n\n")
                fh.write("PORT\tSTATUS\n")
                fh.write("-" * 25 + "\n")
                for port_result in record["results"]:
                    fh.write(f"{port_result['port']}\t{port_result['status']}\n")
            else:
                fh.write("Scan History\n")
                fh.write("=" * 40 + "\n\n")
                for rec in self._history:
                    open_ports = ", ".join(str(p) for p in rec["open_ports"]) or "none"
                    fh.write(f"{rec['timestamp']}  —  {rec['target']}\n")
                    fh.write(
                        f"  {rec['ports_scanned']} ports scanned, "
                        f"{rec['duration_seconds']}s, open: {open_ports}\n\n"
                    )

    def _set_status(self, message: str, error: bool) -> None:
        self.status_label.configure(
            text=message,
            text_color=ERROR_COLOR if error else SUCCESS_COLOR,
        )
