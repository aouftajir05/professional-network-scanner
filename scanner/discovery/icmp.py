"""
ICMP Host Discovery.

Concrete implementation of the HostDiscovery contract.
Actual ICMP networking will be implemented in a future milestone.
"""

from __future__ import annotations

from collections.abc import Iterable

from scanner.base import BaseScanner
from scanner.host_discovery import HostDiscovery
from scanner.result import ScanResult
from scanner.validation import validate_target


class ICMPHostDiscovery(BaseScanner, HostDiscovery):
    """
    ICMP-based host discovery implementation.
    """

    def __init__(self) -> None:
        super().__init__()

    def discover(self, target: str) -> Iterable[ScanResult]:
        """
        Discover reachable hosts.

        Parameters
        ----------
        target:
            Target hostname, IP address or CIDR network.
        """

        target = validate_target(target)

        self.start()

        try:
            if self.is_cancelled:
                return []

            results: list[ScanResult] = []

            #
            # Actual ICMP discovery will be added here.
            #

            return results

        finally:
            self.stop()

    def cancel(self) -> None:
        """
        Cancel the discovery operation.
        """
        super().cancel()