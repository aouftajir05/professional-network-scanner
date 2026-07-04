"""
Unit tests for scanner.validation.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

# Allow running `pytest` from the project root without installing
# the package.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scanner.validation import ValidationError, validate_ports, validate_target


class TestValidateTarget:

    def test_valid_ipv4(self):
        assert validate_target("192.168.1.1") == "192.168.1.1"

    def test_valid_cidr(self):
        assert validate_target("192.168.1.0/24") == "192.168.1.0/24"

    def test_valid_hostname(self):
        assert validate_target("example.com") == "example.com"

    def test_strips_whitespace(self):
        assert validate_target("  192.168.1.1  ") == "192.168.1.1"

    def test_empty_target_raises(self):
        with pytest.raises(ValidationError):
            validate_target("")

    def test_invalid_hostname_characters_raise(self):
        with pytest.raises(ValidationError):
            validate_target("not a host!")

    def test_hostname_too_long_raises(self):
        with pytest.raises(ValidationError):
            validate_target("a" * 256)


class TestValidatePorts:

    def test_single_port(self):
        assert validate_ports("80") == [80]

    def test_multiple_ports(self):
        assert validate_ports("22,80,443") == [22, 80, 443]

    def test_port_range(self):
        assert validate_ports("20-25") == [20, 21, 22, 23, 24, 25]

    def test_mixed_ports_and_ranges(self):
        assert validate_ports("22,80,1000-1002") == [22, 80, 1000, 1001, 1002]

    def test_deduplicates_and_sorts(self):
        assert validate_ports("80,22,80,22") == [22, 80]

    def test_empty_ports_raises(self):
        with pytest.raises(ValidationError):
            validate_ports("")

    def test_out_of_range_port_raises(self):
        with pytest.raises(ValidationError):
            validate_ports("70000")

    def test_zero_port_raises(self):
        with pytest.raises(ValidationError):
            validate_ports("0")

    def test_reversed_range_raises(self):
        with pytest.raises(ValidationError):
            validate_ports("100-50")

    def test_non_numeric_port_raises(self):
        with pytest.raises(ValidationError):
            validate_ports("abc")
