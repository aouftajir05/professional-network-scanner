"""
Shared scanner infrastructure.

Provides common lifecycle and state management for all scanner
implementations. This class contains no network scanning logic.
"""

from __future__ import annotations

from abc import ABC
from threading import Lock


class BaseScanner(ABC):
    """
    Base implementation shared by scanner components.

    Responsibilities
    ----------------
    - Lifecycle management
    - Running state
    - Cancellation state
    - Thread-safe state transitions

    Concrete scanner implementations should inherit from this class
    together with their corresponding abstraction.
    """

    def __init__(self) -> None:
        self._lock = Lock()
        self._running: bool = False
        self._cancel_requested: bool = False

    @property
    def is_running(self) -> bool:
        """
        Return whether the scanner is currently running.
        """
        with self._lock:
            return self._running

    @property
    def is_cancelled(self) -> bool:
        """
        Return whether cancellation has been requested.
        """
        with self._lock:
            return self._cancel_requested

    def start(self) -> None:
        """
        Mark the scanner as running.
        """
        with self._lock:
            self._running = True
            self._cancel_requested = False

    def cancel(self) -> None:
        """
        Request cancellation of the current operation.
        """
        with self._lock:
            self._cancel_requested = True

    def stop(self) -> None:
        """
        Stop the scanner.
        """
        with self._lock:
            self._running = False

    def reset(self) -> None:
        """
        Reset scanner state.
        """
        with self._lock:
            self._running = False
            self._cancel_requested = False