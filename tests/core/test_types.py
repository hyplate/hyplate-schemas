import re
from enum import StrEnum

import pytest

from hyplate_schemas.core import (
    AudioExtension,
    BaseEnum,
    CDNType,
    ContentFormat,
    DocumentExtension,
    EntityType,
    FileType,
    ImageExtension,
    ItemType,
    JobType,
    MimeType,
    NewsCategory,
    OutletStanding,
    OutletType,
    RegulationStatus,
    SegmentType,
    SourceCategory,
    SupportedCountry,
    SupportedLanguage,
    VideoExtension,
)
from hyplate_schemas.core.types import TAGS

EXTENSIONS = [AudioExtension, VideoExtension, ImageExtension, DocumentExtension]
ENUMS = [
    *EXTENSIONS,
    CDNType,
    EntityType,
    FileType,
    ItemType,
    JobType,
    MimeType,
    NewsCategory,
    SourceCategory,
    SupportedCountry,
    SupportedLanguage,
]


class TestBaseEnum:
    def test_choices(self):
        assert SupportedLanguage.choices() == ["en", "fr", "zh", "ja", "de", "es", "it"]

    def test_choices_keep_the_original_case(self):
        assert EntityType.choices()[:3] == ["PERSON", "ORG", "GPE"]

    @pytest.mark.parametrize("enum", ENUMS, ids=lambda enum: enum.__name__)
    def test_choices_are_valid_values(self, enum: type[BaseEnum]):
        assert [enum(choice) for choice in enum.choices()] == list(enum)


class TestItemType:
    @pytest.mark.parametrize(
        ("item_type", "value", "tag"),
        [
            (ItemType.ARTICLE, "article", "art"),
            (ItemType.PODCAST, "podcast", "pod"),
            (ItemType.FILE, "file", "fil"),
            (ItemType.SOURCE, "source", "sou"),
            (ItemType.TRANSCRIPT, "transcript", "tra"),
            (ItemType.SUMMARY, "summary", "sum"),
            (ItemType.ENTITY, "entity", "ent"),
            (ItemType.JOB, "job", "job"),
            (ItemType.CATEGORY, "category", "cat"),
        ],
    )
    def test_value_and_tag(self, item_type: ItemType, value: str, tag: str):
        assert item_type.value == value
        assert item_type == value
        assert item_type.tag() == tag

    def test_tags_are_not_values(self):
        with pytest.raises(ValueError, match="not a valid ItemType"):
            ItemType("art")

    def test_tags_are_unique(self):
        assert len({item_type.tag() for item_type in ItemType}) == len(ItemType)


class TestFileType:
    @pytest.mark.parametrize(
        ("file_type", "value", "tag"),
        [
            (FileType.AUDIO, "audio", "aud"),
            (FileType.VIDEO, "video", "vid"),
            (FileType.IMAGE, "image", "img"),
            (FileType.DOCUMENT, "document", "doc"),
            (FileType.TEXT, "text", "txt"),
        ],
    )
    def test_value_and_tag(self, file_type: FileType, value: str, tag: str):
        assert file_type.value == value
        assert file_type.tag() == tag

    def test_tags_are_not_values(self):
        with pytest.raises(ValueError, match="not a valid FileType"):
            FileType("aud")


class TestTags:
    def test_tags_are_unique(self):
        assert len(set(TAGS.values())) == len(TAGS)

    def test_every_item_and_file_type_has_a_tag(self):
        assert {member.value for member in [*ItemType, *FileType]} <= set(TAGS)

    @pytest.mark.parametrize(
        ("member", "tag"),
        [
            (SupportedLanguage.ENGLISH, "en"),
            (NewsCategory.POLITICS, "pol"),
            (EntityType.ORGANIZATION, "org"),
        ],
    )
    def test_other_enums_fall_back_to_three_letters(self, member: BaseEnum, tag: str):
        assert member.tag() == tag

    def test_an_explicit_tag_wins(self):
        assert ItemType.ARTICLE.tag("news") == "news"
        assert NewsCategory.POLITICS.tag("x") == "x"


OUTLET_ENUMS = [
    OutletType,
    OutletStanding,
    ContentFormat,
    SegmentType,
    RegulationStatus,
]


class TestOutletEnums:
    @pytest.mark.parametrize("enum", OUTLET_ENUMS, ids=lambda enum: enum.__name__)
    def test_extend_base_enum(self, enum: type[BaseEnum]):
        assert issubclass(enum, BaseEnum)
        assert enum.choices() == [member.value for member in enum]

    def test_tags(self):
        assert OutletType.BROADCASTER.tag() == "bro"
        assert ContentFormat.ARTICLE.tag() == "art"

    @pytest.mark.parametrize("enum", OUTLET_ENUMS, ids=lambda enum: enum.__name__)
    def test_values_are_lowercase_snake_case(self, enum: type[StrEnum]):
        for member in enum:
            assert re.fullmatch(r"[a-z]+(_[a-z]+)*", member.value), member

    @pytest.mark.parametrize("enum", OUTLET_ENUMS, ids=lambda enum: enum.__name__)
    def test_members_equal_their_values(self, enum: type[StrEnum]):
        for member in enum:
            assert member == member.value
            assert enum(member.value) is member

    @pytest.mark.parametrize("enum", OUTLET_ENUMS, ids=lambda enum: enum.__name__)
    def test_rejects_an_unknown_value(self, enum: type[StrEnum]):
        with pytest.raises(ValueError, match="is not a valid"):
            enum("not_a_member")

    @pytest.mark.parametrize(
        ("enum", "values"),
        [
            (
                OutletType,
                [
                    "broadcaster",
                    "print",
                    "digital_native",
                    "wire_agency",
                    "creator_led",
                    "aggregator",
                    "government",
                    "political_party",
                ],
            ),
            (OutletStanding, ["mainstream", "independent", "creator", "official"]),
            (
                ContentFormat,
                ["article", "broadcast_tv", "cable_tv", "radio", "video", "podcast"],
            ),
            (
                RegulationStatus,
                ["statutory", "self_regulated", "unregulated", "unknown"],
            ),
        ],
        ids=lambda value: getattr(value, "__name__", ""),
    )
    def test_members(self, enum: type[StrEnum], values: list[str]):
        assert [member.value for member in enum] == values

    def test_segment_type(self):
        assert SegmentType("other") is SegmentType.OTHER
        assert len(SegmentType) == 13


class TestExtensions:
    def test_no_extension_belongs_to_two_file_types(self):
        values = [member.value for enum in EXTENSIONS for member in enum]
        assert len(values) == len(set(values))

    def test_image_accepts_jpg_and_jpeg(self):
        assert ImageExtension("jpg") is ImageExtension.JPG
        assert ImageExtension("jpeg") is ImageExtension.JPEG


class TestMimeType:
    @pytest.mark.parametrize(
        ("content_type", "expected"),
        [
            ("application/json", MimeType.JSON),
            ("text/xml", MimeType.XML),
            ("application/rss+xml", MimeType.XML),
            ("audio/mpeg", MimeType.AUDIO),
            ("video/mp4", MimeType.VIDEO),
            ("image/png", MimeType.IMAGE),
            ("application/pdf", MimeType.DOCUMENT),
            ("text/csv", MimeType.DOCUMENT),
            ("text/html; charset=utf-8", MimeType.HTML),
            ("TEXT/HTML", MimeType.HTML),
        ],
    )
    def test_from_mime_type(self, content_type: str, expected: MimeType):
        assert MimeType.from_mime_type(content_type) is expected

    def test_falls_back_to_html(self):
        assert MimeType.from_mime_type("application/octet-stream") is MimeType.HTML

    @pytest.mark.parametrize(
        ("content_type", "expected"),
        [
            ("image/svg+xml", MimeType.IMAGE),
            ("application/xhtml+xml", MimeType.HTML),
            ("application/atom+xml", MimeType.XML),
        ],
    )
    def test_xml_suffix_keeps_the_main_type(
        self, content_type: str, expected: MimeType
    ):
        assert MimeType.from_mime_type(content_type) is expected


class TestNewsCategory:
    def test_mapper_keys_are_categories(self):
        assert all(isinstance(key, NewsCategory) for key in NewsCategory.mapper())

    def test_map_category_returns_every_match_in_mapper_order(self):
        assert NewsCategory.map_category("Business & Tech") == [
            NewsCategory.ECONOMY,
            NewsCategory.MONEY,
            NewsCategory.SCIENCE,
            NewsCategory.TECHNOLOGY,
        ]

    def test_map_category_ignores_case(self):
        assert NewsCategory.map_category("FOOTBALL") == [NewsCategory.SPORTS]

    def test_map_category_without_a_match(self):
        assert NewsCategory.map_category("zzz") == []

    @pytest.mark.parametrize(
        "text", ["Software", "Awards", "Hardware", "Syntax", "Activity"]
    )
    def test_map_category_ignores_keywords_inside_words(self, text: str):
        assert NewsCategory.map_category(text) == []

    @pytest.mark.parametrize(
        ("text", "category"),
        [
            ("Political news", NewsCategory.POLITICS),
            ("Investigations", NewsCategory.INVESTIGATION),
            ("Warfare", NewsCategory.WAR),
            ("Fact-check", NewsCategory.FACTCHECK),
            ("Artificial Intelligence", NewsCategory.AI),
            ("World/War", NewsCategory.WAR),
        ],
    )
    def test_map_category_matches_keywords_at_the_start_of_a_word(
        self, text: str, category: NewsCategory
    ):
        assert category in NewsCategory.map_category(text)
