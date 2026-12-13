from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from curl_cffi.requests import Headers

from hyplate_schemas.core import base as core_base


@pytest.fixture(autouse=True)
def mock_requests(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """Replace curl_cffi's requests so no test can reach the network.

    Every call fails by default. Use ``respond`` to make calls succeed.
    """
    mocked = MagicMock(name="curl_cffi.requests")
    mocked.head.side_effect = ConnectionError("network is disabled in tests")
    mocked.get.side_effect = ConnectionError("network is disabled in tests")
    monkeypatch.setattr(core_base, "requests", mocked)
    return mocked


@pytest.fixture
def respond(mock_requests: MagicMock):
    """Make the mocked ``head`` and ``get`` return a stand-in curl_cffi response."""

    def _respond(
        status_code: int = 200,
        content_type: str | None = "text/html; charset=utf-8",
        content: bytes = b"",
    ) -> SimpleNamespace:
        # Real curl_cffi headers, so lookups ignore case as they do in production.
        headers = Headers({"content-type": content_type} if content_type else {})
        response = SimpleNamespace(
            status_code=status_code, headers=headers, content=content
        )
        for method in (mock_requests.head, mock_requests.get):
            method.side_effect = None
            method.return_value = response
        return response

    return _respond


@pytest.fixture
def isolated_registry(monkeypatch: pytest.MonkeyPatch) -> None:
    """Let a test define classes without leaving them in the shared registries."""
    for name in ("__registry__", "__schema_registry__"):
        registry = getattr(core_base._Base, name)
        monkeypatch.setattr(core_base._Base, name, dict(registry))
