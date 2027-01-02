import re
from decimal import Decimal
from typing import Any
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from hyplate_schemas.core import ItemSchema, ItemType
from hyplate_schemas.lib.article import (
    ArticleContentSchema,
    ArticleMetaSchema,
    ArticleMetricsSchema,
    ArticleNlpSchema,
    ArticleSchema,
)
from hyplate_schemas.lib.article.content import ReferenceSchema
from hyplate_schemas.lib.article.nlp import EntitySchema
from hyplate_schemas.lib.file import AudioFile, ImageFile, VideoFile

SECTIONS = {
    "meta": ArticleMetaSchema,
    "content": ArticleContentSchema,
    "nlp": ArticleNlpSchema,
    "metrics": ArticleMetricsSchema,
}
AUDIO = {"file_url": "https://example.com/a.mp3", "file_ext": "mp3"}
VIDEO = {"file_url": "https://example.com/a.mp4", "file_ext": "mp4"}


@pytest.fixture
def meta_data() -> dict[str, Any]:
    return {
        "meta_src": "Example News",
        "meta_domain": "example.com",
        "meta_url": "https://www.example.com/article",
        "meta_canonical": "https://www.example.com/article",
        "meta_title": "A title",
        "meta_headline": "A headline",
        "meta_description": "A description",
        "meta_published": 1714732800.0,
    }


@pytest.fixture
def content_data() -> dict[str, Any]:
    return {
        "cont_content": "word " * 30,
        "cont_outer_html": "<html><p>Hello</p></html>",
    }


@pytest.fixture
def nlp_data() -> dict[str, Any]:
    return {
        "nlp_content": "Resolved content",
        "nlp_word_count": 30,
        "nlp_sentence_count": 3,
        "nlp_sentiment": 0.1,
        "nlp_polarity": 0.2,
        "nlp_subjectivity": 0.3,
        "nlp_entities": [],
        "nlp_avg_words_per_sentence": 10.0,
        "nlp_avg_tokens_per_sentence": 12.0,
        "nlp_avg_syllables_per_word": 1.5,
        "nlp_punctuation_count": 4.0,
        "nlp_stop_word_count": 9.0,
    }


@pytest.fixture
def metrics_data() -> dict[str, Any]:
    return {
        "met_read_time_minutes": 2.5,
        "met_readability": 1.5,
        "met_flesch_kincaid": 0.5,
        "met_emotional_manipulation": 0.5,
        "met_sdi": 0.123456,
        "met_coherence": 0.5,
        "met_click_bait": 0.5,
        "met_fluency": 0.5,
        "met_sentiment_polarity_bias": 0.5,
        "met_lexical_diversity": 0.5,
        "met_burstiness": 0.5,
        "met_perplexity": 0.5,
        "met_log_rank": 0.5,
        "met_kl_divergence": 0.5,
        "met_rouge_score": 0.5,
        "met_rank_buckets": 0.5,
        "met_entropy": 0.5,
        "met_lexical_density": 0.5,
        "met_uniform_information_density": 0.5,
        "met_diversity_entropy": 0.5,
        "met_suprisal_entropy": 0.5,
        "met_local_entropy_peaks": 0.5,
        "met_late_stage_stability": 0.5,
        "met_early_stage_stability": 0.5,
        "met_regeneration_overlap": 0.5,
        "met_rewrite_distance": 0.5,
        "met_grammar_correction_score": 0.5,
    }


@pytest.fixture
def flat_article(
    meta_data: dict[str, Any],
    content_data: dict[str, Any],
    nlp_data: dict[str, Any],
    metrics_data: dict[str, Any],
) -> dict[str, Any]:
    """An article as one flat dictionary of prefixed keys."""
    return {**meta_data, **content_data, **nlp_data, **metrics_data}


@pytest.fixture
def article(flat_article: dict[str, Any]) -> ArticleSchema:
    return ArticleSchema(**flat_article)


class TestMocks:
    @pytest.mark.parametrize(
        "cls",
        [*SECTIONS.values(), ReferenceSchema, EntitySchema],
        ids=lambda cls: cls.__name__,
    )
    def test_section_mock_me(self, cls, mock_requests: MagicMock):
        for _ in range(5):
            assert isinstance(cls.mock_me(), cls)
        mock_requests.head.assert_not_called()
        mock_requests.get.assert_not_called()

    def test_article_mock_me(self, mock_requests: MagicMock):
        for _ in range(5):
            mocked = ArticleSchema.mock_me()
            for name, cls in SECTIONS.items():
                assert isinstance(getattr(mocked, name), cls)
        mock_requests.head.assert_not_called()
        mock_requests.get.assert_not_called()

    def test_article_mock_me_accepts_overrides(self):
        assert ArticleSchema.mock_me(meta_title="Custom").meta_title == "Custom"

    def test_mocked_article_survives_a_round_trip(self):
        mocked = ArticleSchema.mock_me()
        assert ArticleSchema(**mocked.to_dict()).to_dict() == mocked.to_dict()

    def test_mocked_content_carries_files(self):
        content = ArticleContentSchema.mock_me()
        assert all(isinstance(item, ImageFile) for item in content.cont_images)
        assert all(isinstance(item, VideoFile) for item in content.cont_videos)
        assert all(isinstance(item, AudioFile) for item in content.cont_audios)


class TestBuilding:
    def test_flat_data_is_split_by_prefix(self, article: ArticleSchema):
        assert article.meta.meta_src == "Example News"
        assert article.content.cont_outer_html == "<html><p>Hello</p></html>"
        assert article.nlp.nlp_word_count == 30
        assert article.metrics.met_read_time_minutes == 2.5

    def test_flat_data_also_fills_the_item_fields(self, article: ArticleSchema):
        assert str(article.meta_url) == "https://example.com/article"
        assert str(article.meta_canonical) == "https://example.com/article"
        assert article.meta_title == "A title"
        assert article.meta_language == "en"

    def test_nested_dictionaries(
        self,
        meta_data: dict[str, Any],
        content_data: dict[str, Any],
        nlp_data: dict[str, Any],
        metrics_data: dict[str, Any],
        article: ArticleSchema,
    ):
        nested = ArticleSchema(
            meta_url=meta_data["meta_url"],
            meta_canonical=meta_data["meta_canonical"],
            meta_title=meta_data["meta_title"],
            meta=meta_data,
            content=content_data,
            nlp=nlp_data,
            metrics=metrics_data,
        )
        assert nested.to_dict() == article.to_dict()

    def test_nested_model_instances(
        self,
        meta_data: dict[str, Any],
        content_data: dict[str, Any],
        nlp_data: dict[str, Any],
        metrics_data: dict[str, Any],
        article: ArticleSchema,
    ):
        nested = ArticleSchema(
            meta_url=meta_data["meta_url"],
            meta_canonical=meta_data["meta_canonical"],
            meta_title=meta_data["meta_title"],
            meta=ArticleMetaSchema(**meta_data),
            content=ArticleContentSchema(**content_data),
            nlp=ArticleNlpSchema(**nlp_data),
            metrics=ArticleMetricsSchema(**metrics_data),
        )
        assert nested.to_dict() == article.to_dict()

    def test_nested_section_wins_over_flat_keys(self, flat_article: dict[str, Any]):
        metrics = dict.fromkeys(ArticleMetricsSchema.model_fields, 0.9)
        built = ArticleSchema(**flat_article, metrics=metrics)
        assert built.metrics.met_read_time_minutes == 0.9

    def test_model_validate(self, flat_article: dict[str, Any]):
        assert isinstance(ArticleSchema.model_validate(flat_article), ArticleSchema)

    @pytest.mark.parametrize(
        ("prefix", "section"),
        [("cont_", "content"), ("nlp_", "nlp"), ("met_", "metrics")],
    )
    def test_missing_section_is_reported(
        self, flat_article: dict[str, Any], prefix: str, section: str
    ):
        data = {k: v for k, v in flat_article.items() if not k.startswith(prefix)}
        with pytest.raises(ValidationError) as error:
            ArticleSchema(**data)
        assert [issue["loc"] for issue in error.value.errors()] == [(section,)]

    def test_missing_field_inside_a_section_is_reported(
        self, flat_article: dict[str, Any]
    ):
        del flat_article["met_sdi"]
        with pytest.raises(ValidationError) as error:
            ArticleSchema(**flat_article)
        assert error.value.errors()[0]["loc"] == ("metrics", "met_sdi")

    def test_rejects_input_that_is_not_a_dictionary(self):
        with pytest.raises(ValidationError):
            ArticleSchema.model_validate("not an article")

    def test_input_dictionary_is_left_unchanged(self, flat_article: dict[str, Any]):
        original = dict(flat_article)
        ArticleSchema.model_validate(flat_article)
        assert flat_article == original

    def test_reused_dictionary_picks_up_later_edits(self, flat_article: dict[str, Any]):
        ArticleSchema.model_validate(flat_article)
        flat_article["met_sdi"] = 0.9
        assert ArticleSchema.model_validate(flat_article).metrics.met_sdi == 0.9


class TestArticle:
    def test_is_registered_as_the_article_schema(self):
        assert ItemSchema.__schema_registry__["ArticleSchema"] is ArticleSchema
        assert ArticleSchema.__item_type__ is ItemType.ARTICLE

    def test_meta_id(self, article: ArticleSchema, flat_article: dict[str, Any]):
        assert re.fullmatch(r"art_[0-9a-f]{16}", article.meta_id)

        flat_article["meta_canonical"] = "https://www.example.com/another"
        assert ArticleSchema(**flat_article).meta_id != article.meta_id

    def test_to_dict_keys(self, article: ArticleSchema):
        assert list(article.to_dict()) == [
            "meta_url",
            "meta_canonical",
            "meta_title",
            "meta_published",
            "meta_language",
            "meta",
            "content",
            "nlp",
            "metrics",
            "item_type",
            "meta_id",
        ]

    def test_top_level_fields_come_from_a_nested_meta(
        self,
        meta_data: dict[str, Any],
        content_data: dict[str, Any],
        article: ArticleSchema,
    ):
        nested = ArticleSchema(
            meta=meta_data,
            content=content_data,
            nlp=article.nlp,
            metrics=article.metrics,
        )
        assert nested.meta_published == meta_data["meta_published"]
        assert nested.meta_url == article.meta_url
        assert nested.meta_id == article.meta_id

    def test_favicon_and_logo_are_optional(self, meta_data: dict[str, Any]):
        meta = ArticleMetaSchema(**meta_data)
        assert meta.meta_favicon is None
        assert meta.meta_logo is None
        meta = ArticleMetaSchema(
            **meta_data,
            meta_favicon="http://www.example.com/favicon.ico",
            meta_logo="https://example.com/logo.png",
        )
        assert str(meta.meta_favicon) == "https://example.com/favicon.ico"
        assert str(meta.meta_logo) == "https://example.com/logo.png"

    def test_to_dict_rounds_nested_floats(self, article: ArticleSchema):
        assert article.metrics.met_sdi == 0.123456
        assert article.to_dict()["metrics"]["met_sdi"] == 0.1235
        assert article.model_dump()["metrics"]["met_sdi"] == 0.123456

    def test_round_trip_through_a_dictionary(self, article: ArticleSchema):
        restored = ArticleSchema(**article.to_dict())
        assert restored.to_dict() == article.to_dict()
        assert restored.meta_id == article.meta_id

    def test_round_trip_through_json(self, article: ArticleSchema):
        restored = ArticleSchema.model_validate_json(article.model_dump_json())
        assert restored.to_dict() == article.to_dict()

    def test_no_request_is_made(self, article: ArticleSchema, mock_requests: MagicMock):
        article.to_dict()
        article.is_valid()
        mock_requests.head.assert_not_called()
        mock_requests.get.assert_not_called()


def _floats(value: Any) -> list[float]:
    """Return every float found in ``value``, searching dictionaries and lists."""
    if isinstance(value, float):
        return [value]
    if isinstance(value, dict):
        return [found for item in value.values() for found in _floats(item)]
    if isinstance(value, list):
        return [found for item in value for found in _floats(item)]
    return []


class TestToDynamo:
    MEDIA = ("images", "documents", "videos", "audios", "outer_html")

    def test_keys(self, article: ArticleSchema):
        assert list(article.to_dynamo()) == [
            "meta_published",
            "content_key",
            "meta_id",
            "meta_url",
            "meta_title",
            "meta_description",
            "meta",
            "content",
            *self.MEDIA[:4],
            "nlp",
            "metrics",
            "outer_html",
        ]

    def test_copies_the_headline_fields(self, article: ArticleSchema):
        item = article.to_dynamo()
        assert item["meta_url"] == "https://example.com/article"
        assert item["meta_title"] == "A title"
        assert item["meta_description"] == "A description"

    @pytest.mark.parametrize(
        ("timestamp", "date"),
        [
            pytest.param(1714732800.0, 20240503, id="midday"),
            pytest.param(1714694399.0, 20240502, id="last-second-of-the-day"),
            pytest.param(1714694400.0, 20240503, id="first-second-of-the-day"),
            pytest.param(1714694399.9, 20240502, id="fraction-is-dropped"),
        ],
    )
    def test_published_is_the_utc_date_as_a_number(
        self, flat_article: dict[str, Any], timestamp: float, date: int
    ):
        item = ArticleSchema(**{**flat_article, "meta_published": timestamp})
        assert item.to_dynamo()["meta_published"] == date

    def test_meta_keeps_the_full_timestamp(self, article: ArticleSchema):
        meta = article.to_dynamo()["meta"]
        assert meta["meta_published"] == Decimal("1714732800.0")

    @pytest.mark.parametrize(
        ("locale", "language", "prefix"),
        [
            ("us", "en", "us::Example News::en::"),
            ("gb", "fr", "gb::Example News::fr::"),
        ],
    )
    def test_content_key_starts_with_locale_source_and_language(
        self,
        meta_data: dict[str, Any],
        flat_article: dict[str, Any],
        locale: str,
        language: str,
        prefix: str,
    ):
        meta = {**meta_data, "meta_locale": locale, "meta_language": language}
        item = ArticleSchema(**flat_article, meta=meta).to_dynamo()
        assert item["content_key"].startswith(prefix)

    def test_uses_the_article_id(self, article: ArticleSchema):
        item = article.to_dynamo()
        assert item["meta_id"] == article.meta_id
        assert item["content_key"].endswith(f"::{article.meta_id}")

    def test_media_moves_out_of_the_content(self, flat_article: dict[str, Any]):
        article = ArticleSchema(
            **flat_article, cont_audios=[AUDIO], cont_videos=[VIDEO]
        )
        item = article.to_dynamo()

        assert not {f"cont_{name}" for name in self.MEDIA} & set(item["content"])
        assert item["content"]["cont_content"] == article.content.cont_content
        assert item["outer_html"] == "<html><p>Hello</p></html>"
        assert item["audios"][0]["file_url"] == "https://example.com/a.mp3"
        assert item["videos"][0]["file_type"] == "video"
        assert item["images"] is None
        assert item["documents"] is None

    def test_floats_become_decimals(self, article: ArticleSchema):
        item = article.to_dynamo()
        assert _floats(item) == []
        assert item["metrics"]["met_sdi"] == Decimal("0.1235")
        assert item["nlp"]["nlp_sentiment"] == Decimal("0.1")

    def test_integers_stay_integers(self, article: ArticleSchema):
        assert article.to_dynamo()["nlp"]["nlp_word_count"] == 30

    def test_mocked_articles_convert(self, mock_requests: MagicMock):
        for _ in range(5):
            assert _floats(ArticleSchema.mock_me().to_dynamo()) == []
        mock_requests.head.assert_not_called()
        mock_requests.get.assert_not_called()

    def test_leaves_the_article_unchanged(self, article: ArticleSchema):
        before = article.to_dict()
        assert article.to_dynamo() == article.to_dynamo()
        assert article.to_dict() == before


class TestIsValid:
    @pytest.mark.parametrize(
        ("content", "expected"),
        [
            pytest.param({}, True, id="long-text"),
            pytest.param({"cont_content": "too short"}, False, id="short-text"),
            pytest.param({"cont_content": "word " * 20}, False, id="twenty-words"),
            pytest.param({"cont_content": "word " * 21}, True, id="21-words"),
            pytest.param(
                {"cont_content": "short", "cont_audios": [], "cont_videos": []},
                False,
                id="empty-media",
            ),
            pytest.param(
                {"cont_content": "short", "cont_audios": [AUDIO]}, True, id="audio"
            ),
            pytest.param(
                {"cont_content": "short", "cont_videos": [VIDEO]}, True, id="video"
            ),
        ],
    )
    def test_is_valid(
        self, flat_article: dict[str, Any], content: dict[str, Any], expected: bool
    ):
        assert ArticleSchema(**{**flat_article, **content}).is_valid() is expected


class TestMeta:
    def test_defaults(self, meta_data: dict[str, Any]):
        meta = ArticleMetaSchema(**meta_data)
        assert meta.meta_encoding == "utf-8"
        assert meta.meta_language == "en"
        assert meta.meta_locale == "us"
        assert meta.meta_category is None

    def test_urls_are_normalised(self, meta_data: dict[str, Any]):
        meta = ArticleMetaSchema(
            **meta_data, meta_top_image="http://www.example.com/top.jpg"
        )
        assert str(meta.meta_url) == "https://example.com/article"
        assert meta.to_dict()["meta_top_image"] == "https://example.com/top.jpg"

    def test_categories(self, meta_data: dict[str, Any]):
        meta = ArticleMetaSchema(**meta_data, meta_category=["technology", "ai"])
        assert meta.meta_category == ["technology", "ai"]

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("meta_language", "xx"),
            ("meta_locale", "ZZ"),
            ("meta_category", ["not-a-category"]),
            ("meta_url", "not a url"),
            ("meta_published", "yesterday"),
        ],
    )
    def test_rejects_invalid_values(
        self, meta_data: dict[str, Any], field: str, value: Any
    ):
        with pytest.raises(ValidationError) as error:
            ArticleMetaSchema(**{**meta_data, field: value})
        assert error.value.errors()[0]["loc"][0] == field

    @pytest.mark.parametrize(
        "field", ["meta_title", "meta_headline", "meta_description", "meta_excerpt"]
    )
    def test_text_is_limited_to_1000_characters(
        self, meta_data: dict[str, Any], field: str
    ):
        assert ArticleMetaSchema(**{**meta_data, field: "x" * 1000})
        with pytest.raises(ValidationError):
            ArticleMetaSchema(**{**meta_data, field: "x" * 1001})

    @pytest.mark.parametrize(
        "field", ["meta_src", "meta_domain", "meta_headline", "meta_description"]
    )
    def test_required_fields(self, meta_data: dict[str, Any], field: str):
        del meta_data[field]
        with pytest.raises(ValidationError) as error:
            ArticleMetaSchema(**meta_data)
        assert error.value.errors()[0]["loc"] == (field,)


class TestContent:
    def test_media_defaults_to_none(self, content_data: dict[str, Any]):
        content = ArticleContentSchema(**content_data)
        assert content.cont_images is None
        assert content.cont_videos is None
        assert content.cont_audios is None
        assert content.cont_documents is None
        assert content.cont_references is None

    def test_files_are_parsed(self, content_data: dict[str, Any]):
        content = ArticleContentSchema(
            **content_data,
            cont_images=[{"file_url": "https://example.com/a.jpg", "file_ext": "jpg"}],
            cont_documents=[
                {"meta_url": "https://example.com/a.pdf", "meta_ext": "pdf"}
            ],
        )
        assert isinstance(content.cont_images[0], ImageFile)
        assert content.to_dict()["cont_images"][0]["file_type"] == "image"
        assert content.to_dict()["cont_documents"][0]["file_ext"] == "pdf"

    def test_rejects_a_file_of_the_wrong_type(self, content_data: dict[str, Any]):
        with pytest.raises(ValidationError) as error:
            ArticleContentSchema(
                **content_data,
                cont_images=[
                    {"file_url": "https://example.com/a.mp3", "file_ext": "mp3"}
                ],
            )
        assert error.value.errors()[0]["loc"] == ("cont_images", 0, "file_ext")

    def test_references_are_parsed(self, content_data: dict[str, Any]):
        content = ArticleContentSchema(
            **content_data,
            cont_references=[
                {"ref_url": "https://example.com/1", "ref_text": "One", "ref_pos": 1}
            ],
        )
        assert isinstance(content.cont_references[0], ReferenceSchema)


class TestReference:
    def test_to_dict(self):
        reference = ReferenceSchema(
            ref_url="http://www.example.com/source", ref_text="Source", ref_pos=3
        )
        assert reference.to_dict() == {
            "ref_url": "https://example.com/source",
            "ref_text": "Source",
            "ref_pos": 3,
        }

    def test_accepts_meta_aliases(self):
        reference = ReferenceSchema(
            meta_url="https://example.com/source", meta_title="Source", ref_pos=1
        )
        assert reference.ref_text == "Source"
        assert str(reference.ref_url) == "https://example.com/source"


class TestNlp:
    def test_entities_are_parsed(self, nlp_data: dict[str, Any]):
        nlp_data["nlp_entities"] = [
            {
                "ent_text": "John Smith",
                "ent_label": "PERSON",
                "ent_bias": 0.1,
                "ent_freq": 5,
                "ent_score": 0.9,
                "ent_importance": 0.7,
            }
        ]
        entity = ArticleNlpSchema(**nlp_data).nlp_entities[0]
        assert isinstance(entity, EntitySchema)
        assert entity.ent_text == "John Smith"
        assert entity.ent_wiki_id is None

    def test_entities_are_required(self, nlp_data: dict[str, Any]):
        del nlp_data["nlp_entities"]
        with pytest.raises(ValidationError) as error:
            ArticleNlpSchema(**nlp_data)
        assert error.value.errors()[0]["loc"] == ("nlp_entities",)

    def test_keyword_scores_are_rounded_in_json_only(self, nlp_data: dict[str, Any]):
        nlp = ArticleNlpSchema(**nlp_data, nlp_keywords={"economy": 0.123456789})
        assert nlp.nlp_keywords == {"economy": 0.123456789}
        assert nlp.to_dict()["nlp_keywords"] == {"economy": 0.1235}

    def test_keyword_scores_must_be_numbers(self, nlp_data: dict[str, Any]):
        with pytest.raises(ValidationError):
            ArticleNlpSchema(**nlp_data, nlp_keywords={"economy": "high"})


class TestMetrics:
    @pytest.mark.parametrize("field", list(ArticleMetricsSchema.model_fields))
    def test_every_metric_is_required(self, metrics_data: dict[str, Any], field: str):
        del metrics_data[field]
        with pytest.raises(ValidationError) as error:
            ArticleMetricsSchema(**metrics_data)
        assert error.value.errors()[0]["loc"] == (field,)

    def test_metrics_must_be_numbers(self, metrics_data: dict[str, Any]):
        with pytest.raises(ValidationError):
            ArticleMetricsSchema(**{**metrics_data, "met_sdi": "high"})
