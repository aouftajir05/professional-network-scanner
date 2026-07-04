"""
Scanner Engine.

Coordinates validation and port scanning.
"""

from __future__ import annotations

from typing import Callable

from scanner.port_scanner import PortScanner
from scanner.validation import (
    validate_ports,
    validate_target,
)

# Called after every port is scanned: callback(port, is_open, done, total)
ProgressCallback = Callable[[int, bool, int, int], None]


class ScannerEngine:
    """
    Main scanner engine.
    """

    def __init__(
        self,
        timeout: float = 1.0,
    ) -> None:
        self._scanner = PortScanner(timeout)

    def scan(
        self,
        target: str,
        ports: str,
        on_progress: ProgressCallback | None = None,
    ) -> dict[int, bool]:
        """
        Scan ports on a target.

        Parameters
        ----------
        target:
            Target IP / hostname / CIDR.
        ports:
            Port specification (e.g. "22,80,443" or "1-1024").
        on_progress:
            Optional callback invoked after each port is scanned
            with (port, is_open, ports_done, ports_total). Useful
            for streaming progress to a UI running the scan on a
            background thread. This callback is invoked from the
            *calling* thread of scan(), not the UI thread, so the
            caller is responsible for marshalling it back to the
            UI thread safely (e.g. via a queue).

        Returns
        -------
        dict[int, bool]
            {port: is_open}
        """

        target = validate_target(target)
        port_list = validate_ports(ports)

        total = len(port_list)
        results: dict[int, bool] = {}

        # Fresh state for this run, in case the same engine
        # instance is reused after a previous cancellation.
        self._scanner.start()

        for done, port in enumerate(port_list, start=1):

            if self._scanner.is_cancelled:
                break

            is_open = self._scanner.scan_port(
                target,
                port,
            )

            results[port] = is_open

            if on_progress is not None:
                on_progress(port, is_open, done, total)

        self._scanner.stop()

        return results

    def cancel(self) -> None:
        """
        Cancel current scan.
        """

        self._scanner.cancel()