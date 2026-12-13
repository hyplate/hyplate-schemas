from pydantic import Field

from hyplate_schemas.core import (
    BaseSchema,
)


class ArticleMetricsSchema(BaseSchema):
    """Readability and quality scores computed for an article."""

    met_read_time_minutes: float = Field(
        ...,
        title="Read Time",
        description="The Article's Read Time in Minutes",
        examples=[2.5],
    )
    met_readability: float = Field(
        ...,
        title="The readability of the article",
        description="The readability of the article",
        examples=[1.5],
    )
    met_flesch_kincaid: float = Field(
        ...,
        title="The Flesch-Kincaid readability of the article",
        description="The Flesch-Kincaid readability of the article",
        examples=[0.5],
    )
    met_emotional_manipulation: float = Field(
        ...,
        title="The emotional manipulation of the article",
        description="The emotional manipulation of the article",
        examples=[0.5],
    )
    met_sdi: float = Field(
        ...,
        title="The SDI of the article",
        description="The SDI of the article",
        examples=[0.5],
    )
    met_coherence: float = Field(
        ...,
        title="The coherence of the article",
        description="The coherence of the article",
        examples=[0.5],
    )
    met_click_bait: float = Field(
        ...,
        title="The click bait of the article",
        description="The click bait of the article",
        examples=[0.5],
    )
    met_fluency: float = Field(
        ...,
        title="The fluency of the article",
        description="The fluency of the article",
        examples=[0.5],
    )
    met_sentiment_polarity_bias: float = Field(
        ...,
        title="The sentiment polarity bias of the article",
        description="The sentiment polarity bias of the article",
        examples=[0.5],
    )
    met_lexical_diversity: float = Field(
        ...,
        title="The lexical diversity of the article",
        description="The lexical diversity of the article",
        examples=[0.5],
    )
