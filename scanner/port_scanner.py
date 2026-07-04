"""
TCP Connect Port Scanner.
"""

from __future__ import annotations

import socket

from scanner.base import BaseScanner


class PortScanner(BaseScanner):
    """
    TCP Connect Port Scanner.
    """

    def __init__(self, timeout: float = 1.0) -> None:
        super().__init__()
        self._timeout = timeout

    def scan_port(
        self,
        host: str,
        port: int,
    ) -> bool:
        """
        Returns True if port is open.
        """

        if self.is_cancelled:
            return False

        sock = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM,
        )

        sock.settimeout(self._timeout)

        try:
            return sock.connect_ex(
                (host, port)
            ) == 0

        finally:
            sock.close()