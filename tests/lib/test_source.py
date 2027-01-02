from typing import Any
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from hyplate_schemas.core import (
    BaseUrl,
    ContentFormat,
    ItemType,
    OutletStanding,
    OutletType,
    RegulationStatus,
    SegmentType,
    Social,
    Socials,
)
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
            "loc_code": "us",
            "loc_lang": "en",
            "loc_city": None,
            "loc_state": None,
            "loc_postal_code": None,
            "loc_street": None,
            "loc_country": "United States",
            "loc_flag": "🇺🇸",
        }

    def test_address(self):
        locale = Locale(
            loc_code="gb",
            loc_lang="en",
            loc_city="London",
            loc_state="England",
            loc_postal_code="SW1A 1AA",
            loc_street="10 Downing St",
        )
        assert locale.loc_city == "London"
        assert locale.loc_postal_code == "SW1A 1AA"
        assert locale.loc_country == "United Kingdom"
        assert locale.loc_flag == "🇬🇧"

    def test_country_is_a_pycountry_record(self):
        country = Locale(loc_code="jp").country
        assert country is not None
        assert country.alpha_2 == "JP"
        assert country.name == "Japan"

    def test_code_is_checked_without_regard_to_case(self):
        locale = Locale(loc_code="GB")
        assert locale.loc_code == "GB"
        assert locale.loc_country == "United Kingdom"

    def test_a_supported_region_with_no_country_record(self):
        locale = Locale(loc_code="eu")
        assert locale.country is None
        assert locale.loc_country is None
        assert locale.loc_flag is None

    @pytest.mark.parametrize("code", ["ng", "de", "zz", "usa"])
    def test_accepts_any_two_or_three_letter_code(self, code: str):
        assert Locale(loc_code=code).loc_code == code

    def test_unknown_code_has_no_country(self):
        locale = Locale(loc_code="zz")
        assert locale.country is None
        assert locale.loc_country is None
        assert locale.loc_flag is None

    def test_any_real_country_is_named(self):
        locale = Locale(loc_code="ng")
        assert locale.loc_country == "Nigeria"
        assert locale.loc_flag == "🇳🇬"

    @pytest.mark.parametrize("code", ["x", "abcd"])
    def test_rejects_a_code_of_the_wrong_length(self, code: str):
        with pytest.raises(ValidationError) as error:
            Locale(loc_code=code)
        assert error.value.errors()[0]["loc"] == ("loc_code",)

    def test_rejects_an_unknown_language(self):
        with pytest.raises(ValidationError) as error:
            Locale(loc_lang="xx")
        assert error.value.errors()[0]["loc"] == ("loc_lang",)

    @pytest.mark.parametrize(
        ("query", "code"),
        [("United Kingdom", "gb"), ("Japan", "jp"), ("CA", "ca")],
    )
    def test_from_country(self, query: str, code: str):
        locale = Locale.from_country(query)
        assert locale is not None
        assert locale.loc_code == code

    def test_from_country_with_no_match(self):
        assert Locale.from_country("zzzz") is None

    def test_from_country_of_any_country(self):
        locale = Locale.from_country("Nigeria")
        assert locale is not None
        assert locale.loc_code == "ng"

    def test_search_countries(self):
        results = Locale().search_countries("germany")
        assert results is not None
        assert [country.alpha_2 for country in results] == ["DE"]

    def test_search_countries_with_no_match_raises(self):
        with pytest.raises(LookupError):
            Locale().search_countries("zzzz")


class TestSource:
    def test_defaults(self, source_data: dict[str, Any]):
        source = BaseSource(**source_data)
        assert source.src_item_type == [ItemType.ARTICLE]
        assert source.src_outlet_type == OutletType.BROADCASTER
        assert source.src_outlet_standing == OutletStanding.MAINSTREAM
        assert source.src_regulation_status == RegulationStatus.UNKNOWN
        assert source.src_segment_types == [SegmentType.OTHER]
        assert source.src_content_format == ContentFormat.ARTICLE
        assert source.src_locale == Locale()
        assert source.src_socials is None

    def test_to_dict(self, source_data: dict[str, Any]):
        data = BaseSource(**source_data).to_dict()
        assert data == {
            "src_name": "Example News",
            "src_sitename": "Example",
            "src_website": "https://example.com/",
            "src_item_type": ["article"],
            "src_outlet_type": "broadcaster",
            "src_outlet_standing": "mainstream",
            "src_regulation_status": "unknown",
            "src_segment_types": ["other"],
            "src_content_format": "article",
            "src_locale": Locale().to_dict(),
            "src_socials": None,
        }

    def test_round_trip(self, source_data: dict[str, Any]):
        source = BaseSource(**source_data, src_socials={"x": {"soc_platform": "X"}})
        assert BaseSource(**source.to_dict()).to_dict() == source.to_dict()

    def test_website_is_normalised(self, source_data: dict[str, Any]):
        source = BaseSource(**source_data)
        assert isinstance(source.src_website, BaseUrl)
        assert source.to_dict()["src_website"] == "https://example.com/"

    def test_locale_from_a_dictionary(self, source_data: dict[str, Any]):
        source = BaseSource(
            **source_data, src_locale={"loc_code": "jp", "loc_lang": "ja"}
        )
        assert source.src_locale.loc_code == "jp"
        assert source.src_locale.loc_lang == "ja"
        assert source.src_locale.loc_country == "Japan"

    def test_several_item_types(self, source_data: dict[str, Any]):
        source = BaseSource(**source_data, src_item_type=["article", "podcast"])
        assert source.src_item_type == [ItemType.ARTICLE, ItemType.PODCAST]

    def test_outlet_description(self, source_data: dict[str, Any]):
        source = BaseSource(
            **source_data,
            src_outlet_type="creator_led",
            src_outlet_standing="creator",
            src_regulation_status="unregulated",
            src_segment_types=["monologue", "interview", "advertisement"],
            src_content_format="podcast",
        )
        assert source.src_outlet_type == OutletType.CREATOR_LED
        assert source.src_outlet_standing == OutletStanding.CREATOR
        assert source.src_regulation_status == RegulationStatus.UNREGULATED
        assert source.src_segment_types == [
            SegmentType.MONOLOGUE,
            SegmentType.INTERVIEW,
            SegmentType.ADVERTISEMENT,
        ]
        assert source.src_content_format == ContentFormat.PODCAST

    def test_socials(self, source_data: dict[str, Any]):
        source = BaseSource(
            **source_data,
            src_socials={
                "x": {"soc_platform": "X", "soc_url": ["https://x.com/example"]},
                "rss": {"soc_platform": "RSS"},
            },
        )
        assert isinstance(source.src_socials, Socials)
        assert isinstance(source.src_socials.x, Social)
        assert source.src_socials.x.soc_url == ["https://x.com/example"]
        assert source.src_socials.rss.soc_url is None
        assert source.src_socials.youtube is None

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
            ("src_item_type", ["newsletter"]),
            ("src_item_type", "article"),
            ("src_website", "not a url"),
            ("src_outlet_type", "blog"),
            ("src_outlet_standing", "fringe"),
            ("src_regulation_status", "maybe"),
            ("src_segment_types", ["weather"]),
            ("src_content_format", "newsletter"),
            ("src_locale", {"loc_code": "x"}),
            ("src_socials", {"x": {"soc_url": ["https://x.com/example"]}}),
        ],
    )
    def test_rejects_invalid_values(
        self, source_data: dict[str, Any], field: str, value: Any
    ):
        with pytest.raises(ValidationError) as error:
            BaseSource(**{**source_data, field: value})
        assert error.value.errors()[0]["loc"][0] == field
