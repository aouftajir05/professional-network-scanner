"""
Host Discovery Abstraction.

Defines the contract for discovering reachable hosts
within a target network.

Concrete implementations (ICMP, ARP, TCP Ping, etc.)
must implement this interface.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable

from .result import ScanResult


class HostDiscovery(ABC):
    """
    Abstract base class for all host discovery strategies.
    """

    @abstractmethod
    def discover(self, target: str) -> Iterable[ScanResult]:
        """
        Discover reachable hosts.

        Parameters
        ----------
        target:
            Target IP address, CIDR network or hostname.

        Returns
        -------
        Iterable[ScanResult]
            Zero or more discovery results.
        """
        raise NotImplementedError

    @abstractmethod
    def cancel(self) -> None:
        """
        Cancel an active discovery operation.
        """
        raise NotImplementedError