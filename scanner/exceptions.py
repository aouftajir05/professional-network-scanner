"""
exceptions.py

Custom exception classes for
Professional Network Scanner.

These exceptions provide clear and reusable error handling
throughout the scanner package.
"""

from __future__ import annotations


class ScannerError(Exception):
    """
    Base exception for all scanner-related errors.
    """


class HostDiscoveryError(ScannerError):
    """
    Raised when host discovery fails.
    """


class PortScannerError(ScannerError):
    """
    Raised when port scanning fails.
    """


class InvalidTargetError(ScannerError):
    """
    Raised when an invalid target is supplied.
    """


class ScanTimeoutError(ScannerError):
    """
    Raised when a scan exceeds the allowed timeout.
    """