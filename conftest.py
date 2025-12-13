"""
Pytest configuration and shared fixtures.
"""

import pytest
from django.utils import timezone


@pytest.fixture(autouse=True)
def enable_db_access_for_all_tests(db):
    """Enable database access for all tests by default."""
    pass


@pytest.fixture
def frozen_time():
    """Fixture for freezing time in tests."""
    from freezegun import freeze_time
    return freeze_time