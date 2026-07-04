"""
Validation utilities for scanner components.

This module centralizes input validation used across the
scanner package.
"""

from __future__ import annotations

from ipaddress import ip_address, ip_network


class ValidationError(ValueError):
    """
    Raised when scanner input validation fails.
    """


def validate_target(target: str) -> str:
    """
    Validate a scan target.

    Supported formats:
    - IPv4 address
    - IPv4 CIDR network
    - Hostname (basic validation)

    Parameters
    ----------
    target:
        Target provided by the user.

    Returns
    -------
    str
        Normalized target.

    Raises
    ------
    ValidationError
        If the target is invalid.
    """

    target = target.strip()

    if not target:
        raise ValidationError("Target cannot be empty.")

    try:
        ip_address(target)
        return target
    except ValueError:
        pass

    try:
        ip_network(target, strict=False)
        return target
    except ValueError:
        pass

    if len(target) > 255:
        raise ValidationError("Hostname is too long.")

    allowed = set(
        "abcdefghijklmnopqrstuvwxyz"
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "0123456789"
        ".-"
    )

    if not set(target).issubset(allowed):
        raise ValidationError("Invalid hostname.")

    return target


def validate_ports(ports: str) -> list[int]:
    """
    Validate and normalize a port specification.

    Supported formats
    -----------------
    - Single port:
        80

    - Multiple ports:
        22,80,443

    - Port range:
        20-25

    - Mixed:
        22,80,1000-1002

    Returns
    -------
    list[int]
        Sorted list of unique ports.

    Raises
    ------
    ValidationError
        If the port specification is invalid.
    """

    ports = ports.strip()

    if not ports:
        raise ValidationError("Port specification cannot be empty.")

    result: set[int] = set()

    for part in ports.split(","):
        part = part.strip()

        if not part:
            raise ValidationError("Invalid port specification.")

        if "-" in part:
            start_str, end_str = part.split("-", maxsplit=1)

            if not start_str or not end_str:
                raise ValidationError(f"Invalid port range: '{part}'.")

            try:
                start = int(start_str)
                end = int(end_str)
            except ValueError as exc:
                raise ValidationError(
                    f"Invalid port range: '{part}'."
                ) from exc

            if start > end:
                raise ValidationError(
                    f"Invalid port range: '{part}'."
                )

            if not (1 <= start <= 65535):
                raise ValidationError(
                    f"Port out of range: {start}."
                )

            if not (1 <= end <= 65535):
                raise ValidationError(
                    f"Port out of range: {end}."
                )

            result.update(range(start, end + 1))

        else:
            try:
                port = int(part)
            except ValueError as exc:
                raise ValidationError(
                    f"Invalid port: '{part}'."
                ) from exc

            if not (1 <= port <= 65535):
                raise ValidationError(
                    f"Port out of range: {port}."
                )

            result.add(port)

    return sorted(result)