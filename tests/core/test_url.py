from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from hyplate_schemas.core import BaseUrl, MimeType


class TestNormalisation:
    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("http://www.example.com", "https://example.com/"),
            ("https://example.com/a?b=1", "https://example.com/a?b=1"),
            ("HTTP://WWW.Example.com/A", "https://example.com/A"),
            ("http://www.example.com:8080/x", "https://example.com:8080/x"),
            ("http://user:pw@www.example.com/x", "https://user:pw@example.com/x"),
            # Only the scheme and a leading www. are rewritten.
            (
                "https://example.com/www.foo/awww.html",
                "https://example.com/www.foo/awww.html",
            ),
            ("https://awww.example.com/", "https://awww.example.com/"),
            (
                "https://example.com/?next=http://www.other.com",
                "https://example.com/?next=http://www.other.com",
            ),
        ],
    )
    def test_scheme_and_www(self, raw: str, expected: str):
        url = BaseUrl(raw)
        assert str(url) == expected
        assert repr(url) == expected
        assert url.raw() == expected

    @pytest.mark.parametrize(
        ("raw", "host"),
        [
            ("http://www.example.com", "example.com"),
            ("https://awww.example.com", "awww.example.com"),
            ("https://sub.example.com", "sub.example.com"),
        ],
    )
    def test_host_drops_a_leading_www(self, raw: str, host: str):
        assert BaseUrl(raw).host == host

    def test_rejects_urls_that_are_not_http(self):
        with pytest.raises(ValidationError):
            BaseUrl("ftp://example.com")


class TestEquality:
    def test_equal_urls_compare_and_hash_alike(self):
        first = BaseUrl("http://www.example.com")
        second = BaseUrl("https://example.com")
        assert first == second
        assert len({first, second}) == 1

    def test_different_urls_are_not_equal(self):
        assert BaseUrl("https://example.com/a") != BaseUrl("https://example.com/b")

    def test_is_never_equal_to_a_string(self):
        assert BaseUrl("https://example.com/") != "https://example.com/"


class TestLiveness:
    def test_live_url(self, mock_requests: MagicMock, respond):
        respond(status_code=200)
        url = BaseUrl("http://www.example.com/page")

        assert url.status_code == 200
        assert url.is_live is True

        args, kwargs = mock_requests.head.call_args
        assert args == ("https://example.com/page",)
        assert kwargs["impersonate"] in {"chrome", "firefox"}
        assert kwargs["timeout"] == BaseUrl.__config__.request_timeout

    @pytest.mark.parametrize("status_code", [400, 404, 500])
    def test_error_status_is_not_live(self, respond, status_code: int):
        respond(status_code=status_code)
        url = BaseUrl("https://example.com")
        assert url.status_code == status_code
        assert url.is_live is False

    def test_failed_request_is_not_live(self, mock_requests: MagicMock):
        url = BaseUrl("https://example.com")
        assert url.response is None
        assert url.status_code is None
        assert url.is_live is False
        assert url.mime_type is None
        mock_requests.head.assert_called_once()

    def test_response_is_requested_once(self, mock_requests: MagicMock, respond):
        respond()
        url = BaseUrl("https://example.com")
        _ = (url.is_live, url.status_code, url.mime_type, url.response)
        mock_requests.head.assert_called_once()

    def test_nothing_is_requested_until_asked(self, mock_requests: MagicMock):
        BaseUrl("https://example.com")
        mock_requests.head.assert_not_called()


class TestMimeType:
    @pytest.mark.parametrize(
        ("content_type", "expected"),
        [
            ("application/json", MimeType.JSON),
            ("text/html; charset=utf-8", MimeType.HTML),
            ("application/pdf", MimeType.DOCUMENT),
        ],
    )
    def test_comes_from_the_content_type(
        self, respond, content_type: str, expected: MimeType
    ):
        respond(content_type=content_type)
        assert BaseUrl("https://example.com").mime_type is expected

    def test_without_a_content_type(self, respond):
        respond(content_type=None)
        assert BaseUrl("https://example.com").mime_type is None

    def test_of_a_dead_url(self, respond):
        respond(status_code=404, content_type="application/json")
        assert BaseUrl("https://example.com").mime_type is None

    def test_survives_unreadable_headers(self, respond):
        response = respond()
        response.headers = MagicMock()
        response.headers.get.side_effect = RuntimeError("bad headers")
        assert BaseUrl("https://example.com").mime_type is None
