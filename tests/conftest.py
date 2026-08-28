import os

import pytest

from src.api_client import ApiClient


@pytest.fixture(scope="session")
def api_client() -> ApiClient:
    return ApiClient(os.getenv("REQRES_BASE_URL", "https://reqres.in"))


@pytest.fixture(scope="session")
def api_key() -> str:
    key = os.getenv("REQRES_API_KEY")
    if not key:
        pytest.skip("Set REQRES_API_KEY to run authenticated ReqRes tests")
    return key
