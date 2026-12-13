import json
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any, ClassVar

from pydantic import Field, model_validator

from hyplate_schemas.core import (
    ItemSchema,
    ItemType,
)

from .content import ArticleContentSchema
from .meta import ArticleMetaSchema
from .metric import ArticleMetricsSchema
from .nlp import ArticleNlpSchema


class ArticleSchema(ItemSchema):
    """A complete article: its metadata, content, NLP results and metrics.

    Sections can be given nested or as one flat dictionary of prefixed keys.
    """

    __item_type__: ClassVar[ItemType] = ItemType.ARTICLE

    meta: ArticleMetaSchema = Field(
        ...,
        title="The meta of the article",
        description="The meta of the article",
        examples=[ArticleMetaSchema.mock_me()],
    )
    content: ArticleContentSchema = Field(
        ...,
        title="The content of the article",
        description="The content of the article",
        examples=[ArticleContentSchema.mock_me()],
    )
    nlp: ArticleNlpSchema = Field(
        ...,
        title="The nlp of the article",
        description="The nlp of the article",
        examples=[ArticleNlpSchema.mock_me()],
    )
    metrics: ArticleMetricsSchema = Field(
        ...,
        title="The metrics of the article",
        description="The metrics of the article",
        examples=[ArticleMetricsSchema.mock_me()],
    )

    @model_validator(mode="before")
    @classmethod
    def validate_load_data(cls, data: dict[str, Any]) -> dict[str, Any]:
        """Return a copy of ``data`` with flat prefixed keys grouped into sections.

        A section that is already set is kept. A section with no matching keys is
        removed, so validation reports it as missing. Top-level item fields, such as
        ``meta_published``, that are missing are taken from the ``meta`` section, so a
        nested article validates too. ``data`` itself is not changed.
        """

        sub_field_mappings = {
            "meta": "meta",
            "content": "cont",
            "nlp": "nlp",
            "metrics": "met",
        }

        if isinstance(data, dict):
            data = dict(data)
            for sub_field, prefix in sub_field_mappings.items():
                if data.get(sub_field) is not None:
                    continue
                _data = {k: v for k, v in data.items() if k.startswith(f"{prefix}_")}
                if _data:
                    data[sub_field] = _data
                else:
                    data.pop(sub_field, None)

            if isinstance(meta := data.get("meta"), ArticleMetaSchema):
                meta = meta.model_dump()
            if isinstance(meta, dict):
                for field in ItemSchema.model_fields:
                    if field not in data and field in meta:
                        data[field] = meta[field]

        return data

    def is_valid(self) -> bool:
        """Return whether the article has over 20 words, or any audio or video."""
        return (
            len(self.content.cont_content.split()) > 20  # TODO
            or (
                self.content.cont_audios is not None
                and len(self.content.cont_audios) > 0
            )
            or (
                self.content.cont_videos is not None
                and len(self.content.cont_videos) > 0
            )
        )

    def to_dynamo(self) -> dict:
        """_summary_

        Returns:
            dict: _description_
        """
        meta = self.meta.to_dict()
        content = self.content.to_dict()
        nlp = self.nlp.to_dict()
        metrics = self.metrics.to_dict()

        mid = meta.get("meta_id")
        timestamp = meta.get("meta_published")
        url = meta.get("meta_url")
        lang = meta.get("meta_language", "en")
        title = meta.get("meta_title")
        desc = meta.get("meta_description")
        locale = meta.get("meta_locale", "us")
        msrc = meta.get("meta_src")

        images = content.pop("cont_images", None)
        documents = content.pop("cont_documents", None)
        videos = content.pop("cont_videos", None)
        audios = content.pop("cont_audios", None)

        outer_html = content.pop("cont_outer_html", None)

        ftimestamp = datetime.fromtimestamp(int(timestamp), tz=UTC)
        mdate = int(ftimestamp.date().isoformat().replace("-", ""))

        item = {
            "meta_published": mdate,
            "content_key": f"{locale.lower()}::{msrc}::{lang.lower()}::{mid}",
            "meta_id": mid,
            "meta_url": url,
            "meta_title": title,
            "meta_description": desc,
            "meta": meta,
            "content": content,
            "images": images,
            "documents": documents,
            "videos": videos,
            "audios": audios,
            "nlp": nlp,
            "metrics": metrics,
            "outer_html": outer_html,
        }
        return json.loads(json.dumps(item), parse_float=Decimal)
