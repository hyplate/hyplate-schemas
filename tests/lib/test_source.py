from typing import Any
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from hyplate_schemas.core import BaseUrl, ItemType
from hyplate_schemas.lib.source import BaseSource
from hyplate_schemas.lib.source.base import Locale


@pytest.fixture
def source_data() -> dict[str, Any]:
    return {
        "src_name": "Example News",
        "src_sitename": "Example",
        "src_website": "http://www.example.com",
    }


class TestMocks:
    @pytest.mark.parametrize("cls", [Locale, BaseSource], ids=lambda c: c.__name__)
    def test_mock_me(self, cls, mock_requests: MagicMock):
        for _ in range(5):
            assert isinstance(cls.mock_me(), cls)
        mock_requests.head.assert_not_called()
        mock_requests.get.assert_not_called()

    def test_mock_me_accepts_overrides(self):
        assert BaseSource.mock_me(src_name="Custom").src_name == "Custom"

    def test_mocked_source_survives_a_round_trip(self):
        mocked = BaseSource.mock_me()
        assert BaseSource(**mocked.to_dict()).to_dict() == mocked.to_dict()


class TestLocale:
    def test_defaults(self):
        assert Locale().to_dict() == {
            "country": "us",
            "lang": "en",
            "city": None,
            "state": None,
            "postal_code": None,
            "street": None,
        }

    def test_address(self):
        locale = Locale(
            country="gb",
            lang="en",
            city="London",
            state="England",
            postal_code="SW1A 1AA",
            street="10 Downing St",
        )
        assert locale.country == "gb"
        assert locale.city == "London"
        assert locale.postal_code == "SW1A 1AA"

    @pytest.mark.parametrize(("field", "value"), [("country", "zz"), ("lang", "xx")])
    def test_rejects_invalid_values(self, field: str, value: Any):
        with pytest.raises(ValidationError) as error:
            Locale(**{field: value})
        assert error.value.errors()[0]["loc"][0] == field

    def test_map_locale_returns_a_locale(self):
        assert isinstance(Locale.map_locale("123 Main St, New York"), Locale)


class TestSource:
    def test_defaults(self, source_data: dict[str, Any]):
        source = BaseSource(**source_data)
        assert source.src_type == ItemType.ARTICLE.value
        assert source.src_locale == Locale()
        assert source.src_wikis is None

    def test_website_is_normalised(self, source_data: dict[str, Any]):
        source = BaseSource(**source_data)
        assert isinstance(source.src_website, BaseUrl)
        assert source.to_dict()["src_website"] == "https://example.com/"

    def test_wikis(self, source_data: dict[str, Any]):
        source = BaseSource(
            **source_data, src_wikis=["https://en.wikipedia.org/wiki/Example"]
        )
        assert source.src_wikis == [BaseUrl("https://en.wikipedia.org/wiki/Example")]

    def test_locale_from_a_dictionary(self, source_data: dict[str, Any]):
        source = BaseSource(**source_data, src_locale={"country": "jp", "lang": "ja"})
        assert source.src_locale.country == "jp"
        assert source.src_locale.lang == "ja"

    def test_podcast_source(self, source_data: dict[str, Any]):
        source = BaseSource(**source_data, src_type="pod")
        assert source.src_type == ItemType.PODCAST.value == "pod"

    def test_rejects_a_long_type_name(self, source_data: dict[str, Any]):
        with pytest.raises(ValidationError):
            BaseSource(**source_data, src_type="podcast")

    def test_sources_do_not_share_a_locale(self, source_data: dict[str, Any]):
        first, second = BaseSource(**source_data), BaseSource(**source_data)
        assert first.src_locale is not second.src_locale

    @pytest.mark.parametrize("field", ["src_name", "src_sitename", "src_website"])
    def test_requires_field(self, source_data: dict[str, Any], field: str):
        del source_data[field]
        with pytest.raises(ValidationError) as error:
            BaseSource(**source_data)
        assert error.value.errors()[0]["loc"][0] == field

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("src_type", "newsletter"),
            ("src_website", "not a url"),
            ("src_wikis", ["not a url"]),
            ("src_locale", {"country": "zz"}),
        ],
    )
    def test_rejects_invalid_values(
        self, source_data: dict[str, Any], field: str, value: Any
    ):
        with pytest.raises(ValidationError) as error:
            BaseSource(**{**source_data, field: value})
        assert error.value.errors()[0]["loc"][0] == field
