import json
from pathlib import Path

import pytest


"""
Shared pytest fixtures for the test suite.

Provides reusable test resources that can be accessed by test modules
without explicit imports.

Currently:
- Loads expected application messages from a central JSON file.
- Exposes them through a session-scoped fixture to avoid repeatedly
  reading the file during test execution.
"""


DATA_DIR = Path(__file__).parent / "data"


@pytest.fixture(scope="session")
def expected_messages() -> dict[str, dict[str, str]]:
    with (DATA_DIR / "expected_messages.json").open() as file:
        return json.load(file)