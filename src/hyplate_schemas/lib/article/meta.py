from typing import Any

from pydantic import Field

from hyplate_schemas.core import (
    BaseSchema,
    BaseUrl,
    NewsCategory,
    SupportedCountry,
    SupportedLanguage,
)


class ArticleMetaSchema(BaseSchema):
    """An article's descriptive metadata, such as its source, title and dates."""

    meta_src: str = Field(
        ...,
        title="The source of the article",
        description="The source of the article",
        examples=["The source of the article"],
    )
    meta_sitename: str | None = Field(
        default=None,
        title="The site name of the article",
        description="The site name of the article",
        examples=["The site name of the article"],
    )
    meta_domain: str = Field(
        ...,
        title="The domain of the article",
        description="The domain of the article",
        examples=["example.com"],
    )
    meta_url: BaseUrl = Field(
        ...,
        title="The url of the article",
        description="The url of the article",
        examples=[BaseUrl("https://www.example.com/article")],
    )
    meta_canonical: BaseUrl = Field(
        ...,
        title="The canonical url of the article",
        description="The canonical url of the article",
        examples=[BaseUrl("https://www.example.com/article")],
    )
    meta_title: str = Field(
        ...,
        title="The title of the article",
        description="The title of the article",
        examples=["The title of the article"],
        max_length=1000,
    )
    meta_encoding: str = Field(
        default="utf-8",
        title="The encoding of the article",
        description="The encoding of the article",
        examples=["utf-8"],
    )
    meta_language: SupportedLanguage = Field(
        default=SupportedLanguage.ENGLISH,
        title="The language of the article",
        description="The language of the article",
        examples=[SupportedLanguage.ENGLISH],
    )
    meta_locale: SupportedCountry = Field(
        default=SupportedCountry.UNITED_STATES,
        title="The locale of the article",
        description="The locale of the article",
        examples=[SupportedCountry.UNITED_STATES],
    )
    meta_favicon: BaseUrl | None = Field(
        default=None,
        title="The favicon url of the article",
        description="The favicon url of the article",
        examples=[BaseUrl("https://www.example.com/favicon.ico")],
    )
    meta_logo: BaseUrl | None = Field(
        default=None,
        title="The logo url of the article",
        description="The logo url of the article",
        examples=[BaseUrl("https://www.example.com/logo.png")],
    )
    meta_headline: str = Field(
        ...,
        title="The headline of the article",
        description="The headline of the article",
        examples=["The headline of the article"],
        max_length=1000,
    )
    meta_excerpt: str | None = Field(
        default=None,
        title="The excerpt of the article",
        description="The excerpt of the article",
        examples=["The excerpt of the article"],
        max_length=1000,
    )
    meta_description: str = Field(
        ...,
        title="The description of the article",
        description="The description of the article",
        examples=["The description of the article"],
        max_length=1000,
    )
    meta_published: float = Field(
        ...,
        title="The published timestamp of the article",
        description="The published timestamp of the article",
        examples=[1714732800.0],
    )
    meta_updated: float | None = Field(
        default=None,
        title="The updated timestamp of the article",
        description="The updated timestamp of the article",
        examples=[1714732800.0],
    )
    meta_top_image: BaseUrl | None = Field(
        default=None,
        title="The top image url of the article",
        description="The top image url of the article",
        examples=[BaseUrl("https://www.example.com/image.jpg")],
    )
    meta_category: list[NewsCategory] | None = Field(
        default=None,
        title="The categories of the article",
        description="The categories of the article",
        examples=[[NewsCategory.TECHNOLOGY, NewsCategory.SCIENCE, NewsCategory.NEWS]],
    )
    meta_category_raw: list[str] | None = Field(
        default=None,
        title="The categories of the article",
        description="The categories of the article",
        examples=[["science", "technology"]],
    )
    meta_keywords: list[str] | None = Field(
        default=None,
        title="The keywords of the article",
        description="The keywords of the article",
        examples=[["Technology", "Science", "News"]],
    )
    meta_creator: str | None = Field(
        default=None,
        title="The X Handle creator of the article",
        description="The X Handle creator of the article",
        examples=["@creator"],
    )
    meta_authors: list[str] | None = Field(
        default=None,
        title="Articler Authors",
        description="The Authors of this article",
        examples=[["John Doe"]],
    )
    meta_fb_app_id: str | None = Field(
        default=None,
        title="The fb app id of the article",
        description="The fb app id of the article",
        examples=["1234567890"],
    )
    meta_fb_pages_id: str | None = Field(
        default=None,
        title="The fb pages id of the article",
        description="The fb pages id of the article",
        examples=["1234567890"],
    )
    meta_appdata: dict[str, Any] | None = Field(
        default=None,
        title="The appdata of the article",
        description="The appdata of the article",
        examples=[{"appdata": "The appdata of the article"}],
    )
    meta_feeds: list[BaseUrl] | None = Field(
        default=None,
        title="The rss of the article",
        description="The rss of the article",
        examples=[[BaseUrl("https://www.example.com/rss.xml")]],
    )
