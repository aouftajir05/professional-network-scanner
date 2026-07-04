"""
history_manager.py

Persists a rolling log of completed scans (target, timestamp,
port counts, duration) to disk, so the Dashboard can show scan
history and summary statistics across app restarts.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

HISTORY_FILE = Path(__file__).resolve().parent.parent / "history.json"

# Keep the file from growing forever -- only the most recent
# records are kept.
MAX_RECORDS = 200


def load_history() -> list[dict[str, Any]]:
    """
    Load scan history from disk. Returns an empty list on any
    read/parse error rather than raising, so the Dashboard never
    crashes because of a corrupt history file.
    """

    if not HISTORY_FILE.exists():
        return []

    try:
        with HISTORY_FILE.open("r", encoding="utf-8") as fh:
            data = json.load(fh)

        if isinstance(data, list):
            return data

    except (OSError, json.JSONDecodeError):
        pass

    return []


def add_scan_record(
    target: str,
    results: dict[int, bool],
    duration_seconds: float,
) -> None:
    """
    Append a completed scan to the history file.

    Parameters
    ----------
    target:
        The scanned target.
    results:
        {port: is_open} for every port that was scanned.
    duration_seconds:
        How long the scan took.
    """

    history = load_history()

    sorted_ports = sorted(results.items())
    open_ports = [port for port, is_open in sorted_ports if is_open]

    history.append(
        {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "target": target,
            "ports_scanned": len(results),
            "open_ports": open_ports,
            "results": [
                {"port": port, "status": "OPEN" if is_open else "CLOSED"}
                for port, is_open in sorted_ports
            ],
            "duration_seconds": round(duration_seconds, 2),
        }
    )

    # Trim from the front, keep the most recent MAX_RECORDS.
    history = history[-MAX_RECORDS:]

    try:
        with HISTORY_FILE.open("w", encoding="utf-8") as fh:
            json.dump(history, fh, indent=2)

    except OSError:
        # Best-effort persistence -- a failed write here shouldn't
        # crash a scan that already completed successfully.
        pass


def clear_history() -> None:
    """
    Delete all stored scan history.
    """

    try:
        HISTORY_FILE.unlink(missing_ok=True)
    except OSError:
        pass
