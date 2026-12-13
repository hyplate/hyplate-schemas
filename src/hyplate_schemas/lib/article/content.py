from pydantic import AliasChoices, Field

from hyplate_schemas.core import (
    BaseSchema,
    BaseUrl,
)
from hyplate_schemas.lib.file import AudioFile, DocumentFile, ImageFile, VideoFile


class ReferenceSchema(BaseSchema):
    """A link found in an article, with its text and position."""

    ref_url: BaseUrl = Field(
        ...,
        title="Reference URL",
        description="The URL of the referenced in the source article",
        examples=[BaseUrl("https://www.google.com")],
        validation_alias=AliasChoices("ref_url", "meta_url"),
    )
    ref_text: str = Field(
        ...,
        title="Reference Text",
        description="The text of the referenced in the source article",
        examples=["Hello, World!"],
        validation_alias=AliasChoices("ref_text", "meta_title"),
    )
    ref_pos: int = Field(
        ...,
        title="Reference Position",
        description="The position of the reference in the source article",
        examples=[1],
    )


class ArticleContentSchema(BaseSchema):
    """An article's text, media, references and raw HTML."""

    cont_content: str = Field(
        ...,
        title="The content of the article",
        description="The content of the article",
        examples=["The content of the article"],
    )
    cont_lead_paragraph: str | None = Field(
        default=None,
        title="The lead paragraph of the article",
        description="The lead paragraph of the article",
        examples=["The lead paragraph of the article"],
    )
    cont_images: list[ImageFile] | None = Field(
        default=None,
        title="The images of the article",
        description="The images of the article",
        examples=[[ImageFile.mock_me()]],
    )
    cont_videos: list[VideoFile] | None = Field(
        default=None,
        title="The videos of the article",
        description="The videos of the article",
        examples=[[VideoFile.mock_me()]],
    )
    cont_audios: list[AudioFile] | None = Field(
        default=None,
        title="The audios of the article",
        description="The audios of the article",
        examples=[[AudioFile.mock_me()]],
    )
    cont_documents: list[DocumentFile] | None = Field(
        default=None,
        title="The documents of the article",
        description="The documents of the article",
        examples=[[DocumentFile.mock_me()]],
    )
    cont_references: list[ReferenceSchema] | None = Field(
        default=None,
        title="The references of the article",
        description="The references of the article",
        examples=[[ReferenceSchema.mock_me()]],
    )
    cont_internal_references: list[ReferenceSchema] | None = Field(
        default=None,
        title="The internal references of the article",
        description="The internal references of the article",
        examples=[[ReferenceSchema.mock_me()]],
    )
    cont_external_references: list[ReferenceSchema] | None = Field(
        default=None,
        title="The external references of the article",
        description="The external references of the article",
        examples=[[ReferenceSchema.mock_me()]],
    )
    cont_outer_html: str = Field(
        ...,
        title="Outer HTML",
        description="the Raw HTML Text for this Article",
        examples=["<html><div><p>Hello</p></div></html>"],
    )
