"""Pytest for consumer.py"""

import pytest

from consumer import is_valid_site, has_required_keys, is_valid_val, is_valid_type


class TestIsValidSite:
    @pytest.mark.parametrize("site, expected", [
        # Valid cases - integers in range
        (0, True),
        (1, True),
        (3, True),
        (5, True),

        # Valid cases - strings convertible to valid integers
        ("0", True),
        ("3", True),
        ("5", True),

        # Invalid cases - out of range integers
        (-1, False),
        (6, False),
        (100, False),
        (-100, False),

        # Invalid cases - out of range strings
        ("-1", False),
        ("6", False),

        # Invalid cases - non-numeric strings
        ("abc", False),
        ("", False),
        ("3.5", False),

        # Invalid cases - invalid types
        (None, False),
        ([], False),
        ({}, False),
    ])
    def test_is_valid_site(self, site, expected):
        """Test site validation with various inputs."""
        assert is_valid_site(site) == expected

    @pytest.mark.parametrize("valid_site", [0, 1, 2, 3, 4, 5])
    def test_all_valid_sites(self, valid_site):
        """Test that all sites from 0-5 are valid."""
        assert is_valid_site(valid_site) is True

    @pytest.mark.parametrize("invalid_site", [-5, -1, 6, 7, 100])
    def test_out_of_range_sites(self, invalid_site):
        """Test that sites outside 0-5 range are invalid."""
        assert is_valid_site(invalid_site) is False


class TestHasRequiredKeys:
    @pytest.mark.parametrize("data, expected", [
        ({'at': 1, 'site': 2, 'val': 3}, True),
        ({'at': '2024-01-01', 'site': 0, 'val': 25.5}, True),

        ({'site': 2, 'val': 3}, False),
        ({'at': 1, 'val': 3}, False),

        ({'at': 1}, False),
        ({'site': 2}, False),

        ({}, False)
    ])
    def test_has_required_keys(self, data, expected):
        assert has_required_keys(data) == expected


class TestIsValidVal:
    @pytest.mark.parametrize("data, expected", [
        (-1, True),
        (0, True),
        (1, True),
        (2, True),
        (3, True),
        (4, True),

        (10, False),
        (20, False),
        (500, False),
        (-10, False),
        (-26, False)
    ])
    def test_is_valid_val(self, data, expected):
        assert is_valid_val(data) == expected


@pytest.mark.parametrize("data, expected", [
    ({'at': 1, 'site': 2, 'val': 3}, True),
    ({'at': '2024-01-01', 'site': 0, 'val': 25.5}, True)
])
def test_is_valid_type(data, expected):
    assert is_valid_type(data) == expected
