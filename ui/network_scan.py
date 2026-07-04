"""
Network Scan Page.
"""

from __future__ import annotations

import queue
import threading
import time

import customtkinter as ctk

from scanner.engine import ScannerEngine
from scanner.validation import ValidationError
from utils.history_manager import add_scan_record
from utils.settings_manager import load_settings

# How often (ms) the UI checks the background thread for updates.
POLL_INTERVAL_MS = 50


class NetworkScanPage(ctk.CTkFrame):
    """
    Main Network Scan page.
    """

    def __init__(self, master) -> None:
        super().__init__(master)

        self.engine = ScannerEngine()

        # Queue used to safely pass messages from the background
        # scan thread to the main (UI) thread. Tkinter widgets
        # must only ever be touched from the main thread.
        self._queue: queue.Queue = queue.Queue()

        # Reference to the currently running scan thread, if any.
        self._scan_thread: threading.Thread | None = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(6, weight=1)

        ctk.CTkLabel(
            self,
            text="Network Scan",
            font=("Segoe UI", 26, "bold"),
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            padx=20,
            pady=(20, 15),
            sticky="w",
        )

        ctk.CTkLabel(self, text="Target").grid(
            row=1,
            column=0,
            padx=20,
            pady=10,
            sticky="w",
        )

        self.target_entry = ctk.CTkEntry(
            self,
            placeholder_text="192.168.1.1",
        )

        self.target_entry.grid(
            row=1,
            column=1,
            padx=(0, 20),
            pady=10,
            sticky="ew",
        )

        ctk.CTkLabel(
            self,
            text="Ports",
        ).grid(
            row=2,
            column=0,
            padx=20,
            pady=10,
            sticky="w",
        )

        self._settings = load_settings()

        self.port_entry = ctk.CTkEntry(
            self,
            placeholder_text=self._settings["default_ports"],
        )

        self.port_entry.grid(
            row=2,
            column=1,
            padx=(0, 20),
            pady=10,
            sticky="ew",
        )

        ctk.CTkLabel(
            self,
            text="Timeout (ms)",
        ).grid(
            row=3,
            column=0,
            padx=20,
            pady=10,
            sticky="w",
        )

        self.timeout_entry = ctk.CTkEntry(self)
        self.timeout_entry.insert(0, str(self._settings["default_timeout_ms"]))

        self.timeout_entry.grid(
            row=3,
            column=1,
            padx=(0, 20),
            pady=10,
            sticky="ew",
        )

        # --- Buttons row: Start Scan + Cancel side by side ---

        button_row = ctk.CTkFrame(self, fg_color="transparent")
        button_row.grid(
            row=4,
            column=0,
            columnspan=2,
            padx=20,
            pady=(20, 10),
            sticky="ew",
        )
        button_row.grid_columnconfigure(0, weight=1)
        button_row.grid_columnconfigure(1, weight=1)

        self.scan_button = ctk.CTkButton(
            button_row,
            text="Start Scan",
            command=self._start_scan,
        )
        self.scan_button.grid(
            row=0,
            column=0,
            padx=(0, 10),
            sticky="ew",
        )

        self.cancel_button = ctk.CTkButton(
            button_row,
            text="Cancel",
            fg_color="#8a2e2e",
            hover_color="#6e2424",
            command=self._cancel_scan,
            state="disabled",
        )
        self.cancel_button.grid(
            row=0,
            column=1,
            padx=(10, 0),
            sticky="ew",
        )

        # --- Progress bar + status label ---

        progress_row = ctk.CTkFrame(self, fg_color="transparent")
        progress_row.grid(
            row=5,
            column=0,
            columnspan=2,
            padx=20,
            pady=(0, 10),
            sticky="ew",
        )
        progress_row.grid_columnconfigure(0, weight=1)

        self.progress_bar = ctk.CTkProgressBar(progress_row)
        self.progress_bar.set(0)
        self.progress_bar.grid(row=0, column=0, sticky="ew")

        self.status_label = ctk.CTkLabel(
            progress_row,
            text="Idle",
            width=110,
            anchor="e",
        )
        self.status_label.grid(row=0, column=1, padx=(10, 0))

        self.results = ctk.CTkTextbox(self)

        self.results.grid(
            row=6,
            column=0,
            columnspan=2,
            padx=20,
            pady=(0, 20),
            sticky="nsew",
        )

    # ------------------------------------------------------------------
    # Scan lifecycle
    # ------------------------------------------------------------------

    def _start_scan(self) -> None:
        """
        Validate inputs and kick off the scan on a background
        thread so the UI never freezes, no matter how large the
        port range is.
        """

        if self._scan_thread is not None and self._scan_thread.is_alive():
            # A scan is already running; ignore duplicate clicks.
            return

        target = self.target_entry.get()
        ports = self.port_entry.get()
        timeout_ms_raw = self.timeout_entry.get().strip()

        try:
            timeout_ms = int(timeout_ms_raw)
            if timeout_ms <= 0:
                raise ValueError

        except ValueError:
            self._show_error("Timeout must be a positive whole number (ms).")
            return

        # Re-create the engine with the timeout the user asked for.
        # (Also resets any leftover cancellation state from a
        # previous run.)
        self.engine = ScannerEngine(timeout=timeout_ms / 1000)

        self.results.delete("1.0", "end")
        self.progress_bar.set(0)
        self.status_label.configure(text="Validating...")

        # Fail fast on obviously bad input before spinning up a
        # thread at all.
        try:
            from scanner.validation import validate_ports, validate_target
            validate_target(target)
            validate_ports(ports)

        except ValidationError as exc:
            self._show_error(str(exc))
            return

        self.scan_button.configure(state="disabled")
        self.cancel_button.configure(state="normal")
        self.status_label.configure(text="Scanning...")

        self.results.insert("end", f"Target : {target}\n\n")
        self.results.insert("end", "PORT\tSTATUS\n")
        self.results.insert("end", "-" * 25 + "\n")

        self._scan_thread = threading.Thread(
            target=self._run_scan_worker,
            args=(target, ports),
            daemon=True,
        )
        self._scan_thread.start()

        # Start polling the queue for progress updates.
        self.after(POLL_INTERVAL_MS, self._poll_queue)

    def _run_scan_worker(self, target: str, ports: str) -> None:
        """
        Runs on the background thread. Never touches Tkinter
        widgets directly -- only pushes messages onto the queue.
        """

        def on_progress(port: int, is_open: bool, done: int, total: int) -> None:
            self._queue.put(("progress", port, is_open, done, total))

        start_time = time.time()

        try:
            results = self.engine.scan(
                target=target,
                ports=ports,
                on_progress=on_progress,
            )
            duration = time.time() - start_time
            self._queue.put(("done", target, results, duration))

        except ValidationError as exc:
            self._queue.put(("error", str(exc)))

        except Exception as exc:  # noqa: BLE001 - surface any scan failure to the UI
            self._queue.put(("error", f"Unexpected error: {exc}"))

    def _cancel_scan(self) -> None:
        """
        Request cancellation of the running scan. The worker
        thread checks this cooperatively between ports, so it
        will stop shortly after the current port finishes.
        """

        self.engine.cancel()
        self.status_label.configure(text="Cancelling...")
        self.cancel_button.configure(state="disabled")

    # ------------------------------------------------------------------
    # UI-thread queue polling
    # ------------------------------------------------------------------

    def _poll_queue(self) -> None:
        """
        Runs on the main/UI thread. Drains all pending messages
        from the background thread and updates widgets safely.
        """

        try:
            while True:
                message = self._queue.get_nowait()
                self._handle_message(message)

        except queue.Empty:
            pass

        if self._scan_thread is not None and self._scan_thread.is_alive():
            self.after(POLL_INTERVAL_MS, self._poll_queue)

    def _handle_message(self, message: tuple) -> None:

        kind = message[0]

        if kind == "progress":
            _, port, is_open, done, total = message

            status = "OPEN" if is_open else "CLOSED"
            self.results.insert("end", f"{port}\t{status}\n")
            self.results.see("end")

            self.progress_bar.set(done / total if total else 0)
            self.status_label.configure(text=f"{done}/{total} ports")

        elif kind == "done":
            _, target, results, duration = message

            add_scan_record(
                target=target,
                results=results,
                duration_seconds=duration,
            )

            self.results.insert(
                "end",
                f"\nScan Complete. ({duration:.2f}s)",
            )
            self._reset_controls(final_status="Done")

        elif kind == "error":
            _, error_text = message
            self.results.insert("end", f"\nError: {error_text}")
            self._reset_controls(final_status="Error")

    def _reset_controls(self, final_status: str) -> None:
        self.scan_button.configure(state="normal")
        self.cancel_button.configure(state="disabled")
        self.status_label.configure(text=final_status)
        self._scan_thread = None

    def _show_error(self, message: str) -> None:
        self.results.insert("end", f"Validation Error\n\n{message}")
        self.status_label.configure(text="Idle")

    # ------------------------------------------------------------------
    # Called by SettingsPage when the user saves/resets settings, so
    # this page picks up new defaults without needing an app restart.
    # ------------------------------------------------------------------

    def apply_defaults(self, settings: dict) -> None:
        """
        Refresh the default port placeholder and timeout value
        from newly saved settings. Only overwrites the timeout
        field (which always shows a concrete value); the ports
        field only has its *placeholder* updated so we don't
        clobber a target the user is actively typing.
        """

        self._settings = settings

        self.port_entry.configure(
            placeholder_text=settings["default_ports"]
        )

        if not self.timeout_entry.get().strip():
            self.timeout_entry.insert(0, str(settings["default_timeout_ms"]))
