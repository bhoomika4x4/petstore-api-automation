
import pytest
import requests

from config.settings import BASE_URL, TIMEOUT
from utils.api_client import APIClient


@pytest.fixture(scope="session")
def base_url():
    """Provide the base URL for all API tests."""
    return BASE_URL


@pytest.fixture(scope="session")
def request_timeout():
    """Provide the common API request timeout."""
    return TIMEOUT


@pytest.fixture(scope="session")
def api_session():
    """Create and manage a reusable HTTP session."""

    session = requests.Session()

    session.headers.update({
        "Accept": "application/json"
    })

    yield session

    session.close()


@pytest.fixture
def api_client(api_session, base_url, request_timeout):
    """Provide the reusable API client to test functions."""

    return APIClient(
        session=api_session,
        base_url=base_url,
        timeout=request_timeout
    )
