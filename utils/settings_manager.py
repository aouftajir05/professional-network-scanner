"""
settings_manager.py

Loads and persists user-configurable application settings
(theme, default scan values, etc.) to a small JSON file on
disk, so preferences survive between app restarts.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

# Stored next to the other runtime artifacts the app already
# creates (logs/, exports/), at the project root.
SETTINGS_FILE = Path(__file__).resolve().parent.parent / "settings.json"

DEFAULT_SETTINGS: dict[str, Any] = {
    "theme": "dark",              # "dark" | "light" | "system"
    "default_timeout_ms": 1000,
    "default_ports": "22,80,443",
}


def load_settings() -> dict[str, Any]:
    """
    Load settings from disk, filling in any missing keys with
    defaults. Never raises -- falls back to defaults on any
    read/parse error (missing file, corrupt JSON, etc.).
    """

    settings = DEFAULT_SETTINGS.copy()

    if not SETTINGS_FILE.exists():
        return settings

    try:
        with SETTINGS_FILE.open("r", encoding="utf-8") as fh:
            data = json.load(fh)

        if isinstance(data, dict):
            settings.update(data)

    except (OSError, json.JSONDecodeError):
        # Corrupt or unreadable settings file -- fall back to
        # defaults rather than crashing the app on startup.
        pass

    return settings


def save_settings(settings: dict[str, Any]) -> None:
    """
    Persist settings to disk as JSON.

    Raises
    ------
    OSError
        If the file cannot be written (e.g. permissions issue).
        Callers should catch this and surface it to the user.
    """

    merged = DEFAULT_SETTINGS.copy()
    merged.update(settings)

    with SETTINGS_FILE.open("w", encoding="utf-8") as fh:
        json.dump(merged, fh, indent=4)


def reset_settings() -> dict[str, Any]:
    """
    Delete any saved settings file and return the defaults.
    """

    try:
        SETTINGS_FILE.unlink(missing_ok=True)
    except OSError:
        pass

    return DEFAULT_SETTINGS.copy()
