import pytest

from hyplate_schemas.core import (
    AudioExtension,
    BaseEnum,
    CDNType,
    DocumentExtension,
    EntityType,
    FileType,
    ImageExtension,
    ItemType,
    JobType,
    MimeType,
    NewsCategory,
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
        ("item_type", "tag"),
        [
            (ItemType.ARTICLE, "art"),
            (ItemType.PODCAST, "pod"),
            (ItemType.FILE, "fil"),
            (ItemType.SOURCE, "sou"),
            (ItemType.TRANSCRIPT, "tra"),
            (ItemType.SUMMARY, "sum"),
            (ItemType.ENTITY, "ent"),
            (ItemType.JOB, "job"),
            (ItemType.CATEGORY, "cat"),
        ],
    )
    def test_value_is_the_tag(self, item_type: ItemType, tag: str):
        assert item_type.value == tag
        assert item_type.tag() == tag

    def test_long_names_are_not_values(self):
        with pytest.raises(ValueError, match="not a valid ItemType"):
            ItemType("article")

    def test_tags_are_unique(self):
        assert len({item_type.tag() for item_type in ItemType}) == len(ItemType)


class TestFileType:
    @pytest.mark.parametrize(
        ("file_type", "tag"),
        [
            (FileType.AUDIO, "aud"),
            (FileType.VIDEO, "vid"),
            (FileType.IMAGE, "img"),
            (FileType.DOCUMENT, "doc"),
            (FileType.TEXT, "txt"),
        ],
    )
    def test_value_is_the_tag(self, file_type: FileType, tag: str):
        assert file_type.value == tag
        assert file_type.tag() == tag

    def test_long_names_are_not_values(self):
        with pytest.raises(ValueError, match="not a valid FileType"):
            FileType("audio")


class TestTags:
    def test_tags_are_unique(self):
        assert len(set(TAGS.values())) == len(TAGS)

    def test_item_and_file_types_use_the_table(self):
        assert {member.value for member in [*ItemType, *FileType]} <= set(TAGS.values())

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
