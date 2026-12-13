from typing import Any

from pydantic import Field

from hyplate_schemas.core import (
    BaseSchema,
)
from hyplate_schemas.lib.entity import (
    EntityFieldID,
)


class EntitySchema(EntityFieldID):
    """A named entity found in an article, with its scores."""

    ent_label: str = Field(
        ...,
        title="Entity Type",
        description="The type of the entity in the source article",
        examples=["PERSON"],
    )
    ent_bias: float = Field(
        ...,
        title="Bias Score",
        description="The bias score of the entity in the source article",
        examples=[0.5],
    )
    ent_freq: int | float = Field(
        ...,
        title="Frequency",
        description="The frequency of the entity in the source article",
        examples=[5, 5.0],
    )
    ent_score: float = Field(
        ...,
        title="Score",
        description="The score of the entity in the source article",
        examples=[0.5],
    )
    ent_importance: float = Field(
        ...,
        title="Importance",
        description="The importance of the entity in the source article",
        examples=[0.5],
    )


class ArticleNlpSchema(BaseSchema):
    """The results of running NLP on an article's text."""

    nlp_content: str = Field(
        ...,
        title="Resolved Coreferenced Article Content",
        description="The Entity Resolved Text for the Content",
        examples=["John Smith did A. John Smith's "],
    )
    nlp_word_count: int = Field(
        ...,
        title="The word count of the article",
        description="The word count of the article",
        examples=[100],
    )
    nlp_sentence_count: int = Field(
        ...,
        title="The sentence count of the article",
        description="The sentence count of the article",
        examples=[10],
    )
    nlp_sentiment: float = Field(
        ...,
        title="The sentiment of the article",
        description="The sentiment of the article",
        examples=[0.5],
    )
    nlp_polarity: float = Field(
        ...,
        title="The polarity of the article",
        description="The polarity of the article",
        examples=[0.5],
    )
    nlp_subjectivity: float = Field(
        ...,
        title="The subjectivity of the article",
        description="The subjectivity of the article",
        examples=[0.5],
    )
    nlp_keywords: dict[str, float] | None = Field(
        default=None,
        title="The keywords of the article",
        description="The keywords of the article",
        examples=[{"keyword1": 0.5}],
    )
    nlp_entities: list[EntitySchema] = Field(
        ...,
        title="The entities of the article",
        description="The entities of the article",
        examples=[[EntitySchema.mock_me()]],
    )
    nlp_emotions: dict[str, float] | None = Field(
        default=None,
        title="The emotions of the article",
        description="The emotions of the article",
        examples=[{"emotion1": 0.5, "emotion2": 0.5}],
    )
    nlp_avg_words_per_sentence: float = Field(
        ...,
        title="The average words per sentence of the article",
        description="The average words per sentence of the article",
        examples=[10.0],
    )
    nlp_avg_tokens_per_sentence: float = Field(
        ...,
        title="The average tokens per sentence of the article",
        description="The average tokens per sentence of the article",
        examples=[10.0],
    )
    nlp_avg_syllables_per_word: float = Field(
        ...,
        title="The average syllables per word of the article",
        description="The average syllables per word of the article",
        examples=[1.5],
    )
    nlp_punctuation_count: float = Field(
        ...,
        title="The punctuation count of the article",
        description="The punctuation count of the article",
        examples=[10.0],
    )
    nlp_stop_word_count: float = Field(
        ...,
        title="The stop word count of the article",
        description="The stop word count of the article",
        examples=[10.0],
    )

    nlp_summary: Any | None = Field(
        default=None,
        title="The summary of the article",
        description="The summary of the article",
        examples=["The summary of the article"],
    )
