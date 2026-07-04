"""
Unit tests for scanner.port_scanner.

Uses a local TCP server on 127.0.0.1 so tests don't depend on
network access or any specific external host.
"""

from __future__ import annotations

import socket
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scanner.port_scanner import PortScanner


def _start_test_server() -> tuple[threading.Thread, int]:
    """
    Start a throwaway TCP server on an OS-assigned free port and
    return (thread, port).
    """

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    port = server.getsockname()[1]

    def serve_once():
        try:
            server.settimeout(2)
            conn, _ = server.accept()
            conn.close()
        except socket.timeout:
            pass
        finally:
            server.close()

    thread = threading.Thread(target=serve_once, daemon=True)
    thread.start()

    return thread, port


def test_open_port_detected():
    thread, port = _start_test_server()

    scanner = PortScanner(timeout=1.0)
    assert scanner.scan_port("127.0.0.1", port) is True

    thread.join(timeout=2)


def test_closed_port_detected():
    # Bind and immediately close a socket to reliably get a port
    # nothing is listening on.
    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    probe.bind(("127.0.0.1", 0))
    port = probe.getsockname()[1]
    probe.close()

    scanner = PortScanner(timeout=1.0)
    assert scanner.scan_port("127.0.0.1", port) is False


def test_cancelled_scan_returns_false():
    scanner = PortScanner(timeout=1.0)
    scanner.start()
    scanner.cancel()

    assert scanner.scan_port("127.0.0.1", 80) is False
