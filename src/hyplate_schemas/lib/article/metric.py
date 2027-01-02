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
    met_burstiness: float = Field(
        ...,
        title="The burstiness of the article",
        description="The burstiness of the article",
        examples=[0.5],
    )
    met_perplexity: float = Field(
        ...,
        title="The perplexity of the article",
        description="The perplexity of the article",
        examples=[0.5],
    )
    met_log_rank: float = Field(
        ...,
        title="The log rank of the article",
        description="The log rank of the article",
        examples=[0.5],
    )
    met_kl_divergence: float = Field(
        ...,
        title="The KL divergence of the article",
        description="The KL divergence of the article",
        examples=[0.5],
    )
    met_rouge_score: float = Field(
        ...,
        title="The ROUGE score of the article",
        description="The ROUGE score of the article",
        examples=[0.5],
    )
    met_rank_buckets: float = Field(
        ...,
        title="The rank buckets of the article",
        description="The rank buckets of the article",
        examples=[0.5],
    )
    met_entropy: float = Field(
        ...,
        title="The entropy of the article",
        description="The entropy of the article",
        examples=[0.5],
    )
    met_lexical_density: float = Field(
        ...,
        title="The lexical density of the article",
        description="The lexical density of the article",
        examples=[0.5],
    )
    met_uniform_information_density: float = Field(
        ...,
        title="The uniform information density of the article",
        description="The uniform information density of the article",
        examples=[0.5],
    )
    met_diversity_entropy: float = Field(
        ...,
        title="The diversity entropy of the article",
        description="The diversity entropy of the article",
        examples=[0.5],
    )
    met_suprisal_entropy: float = Field(
        ...,
        title="The surprisal entropy of the article",
        description="The surprisal entropy of the article",
        examples=[0.5],
    )
    met_local_entropy_peaks: float = Field(
        ...,
        title="The local entropy peaks of the article",
        description="The local entropy peaks of the article",
        examples=[0.5],
    )
    met_late_stage_stability: float = Field(
        ...,
        title="The late stage stability of the article",
        description="The late stage stability of the article",
        examples=[0.5],
    )
    met_early_stage_stability: float = Field(
        ...,
        title="The early stage stability of the article",
        description="The early stage stability of the article",
        examples=[0.5],
    )
    met_regeneration_overlap: float = Field(
        ...,
        title="The regeneration overlap of the article",
        description="The regeneration overlap of the article",
        examples=[0.5],
    )
    met_rewrite_distance: float = Field(
        ...,
        title="The rewrite distance of the article",
        description="The rewrite distance of the article",
        examples=[0.5],
    )
    met_grammar_correction_score: float = Field(
        ...,
        title="The grammar correction score of the article",
        description="The grammar correction score of the article",
        examples=[0.5],
    )
