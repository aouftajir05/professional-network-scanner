"""
result.py

Result models for
Professional Network Scanner.

This module contains strongly typed data models used
throughout the scanner engine.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class PortResult:
    """
    Represents a single scanned port.
    """

    port: int
    protocol: str
    state: str
    service: str = ""
    version: str = ""


@dataclass(slots=True)
class HostResult:
    """
    Represents a discovered host.
    """

    ip_address: str
    hostname: str = ""
    mac_address: str = ""
    vendor: str = ""

    ports: list[PortResult] = field(default_factory=list)


@dataclass(slots=True)
class ScanResult:
    """
    Represents the complete scan result.
    """

    target: str

    hosts: list[HostResult] = field(default_factory=list)

    total_hosts: int = 0
    total_ports: int = 0

    scan_duration: float = 0.0