from typing import Any, ClassVar

from pydantic import Field, computed_field

from hyplate_schemas.core.types import SupportedLanguage

from .base import BaseSchema, BaseUrl
from .types import ItemType


class Social(BaseSchema):
    """Represents social media information for an item."""

    soc_platform: str = Field(
        ...,
        title="The social media platform",
        description="The social media platform",
        examples=["Twitter"],
    )
    soc_url: list[str] | None = Field(
        default=None,
        title="The social media URL",
        description="The social media URL",
        examples=[["https://twitter.com/example"]],
    )


class Socials(BaseSchema):
    """Represents a collection of social media information for an item."""

    rss: Social | None = Field(
        default=None,
        title="RSS feed information",
        description="RSS feed information",
        examples=[Social.mock_me()],
    )
    wiki: Social | None = Field(
        default=None,
        title="Wikipedia information",
        description="Wikipedia information",
        examples=[Social.mock_me()],
    )
    x: Social | None = Field(
        default=None,
        title="X (formerly Twitter) information",
        description="X (formerly Twitter) information",
        examples=[Social.mock_me()],
    )
    facebook: Social | None = Field(
        default=None,
        title="Facebook information",
        description="Facebook information",
        examples=[Social.mock_me()],
    )
    instagram: Social | None = Field(
        default=None,
        title="Instagram information",
        description="Instagram information",
        examples=[Social.mock_me()],
    )
    linkedin: Social | None = Field(
        default=None,
        title="LinkedIn information",
        description="LinkedIn information",
        examples=[Social.mock_me()],
    )
    youtube: Social | None = Field(
        default=None,
        title="YouTube information",
        description="YouTube information",
        examples=[Social.mock_me()],
    )
    threads: Social | None = Field(
        default=None,
        title="Threads information",
        description="Threads information",
        examples=[Social.mock_me()],
    )


class ItemSchema(BaseSchema):
    """Base schema for a top-level item, such as an article."""

    __item_type__: ClassVar[ItemType]

    def __init_subclass__(cls, **kwargs: Any) -> None:
        """Register the subclass in ``__schema_registry__`` by its item type."""
        super().__init_subclass__(**kwargs)

        if not getattr(cls, "__item_type__", None):
            raise ValueError("ItemSchema must have an __item_type__ class variable")
        cls.__schema_registry__[cls.__name__] = cls

    meta_url: BaseUrl = Field(
        ...,
        title="The url of the item",
        description="The url of the item",
        examples=[BaseUrl("https://www.google.com")],
    )
    meta_canonical: BaseUrl = Field(
        ...,
        title="The canonical url of the item",
        description="The canonical url of the item",
        examples=[BaseUrl("https://www.google.com")],
    )
    meta_title: str = Field(
        ...,
        title="The title of the item",
        description="The title of the item",
        examples=["Hello, World!"],
    )
    meta_published: float = Field(
        ...,
        title="The published timestamp of the item",
        description="When the item was first published, as a UTC Unix timestamp",
        examples=[1714732800.0],
    )
    meta_language: SupportedLanguage = Field(
        default=SupportedLanguage.ENGLISH,
        title="The language of the item",
        description="The language of the item",
        examples=[SupportedLanguage.ENGLISH],
    )

    @computed_field(
        title="The item type",
        description="The kind of item, from the subclass's ``__item_type__``",
        examples=[ItemType.ARTICLE],
    )
    @property
    def item_type(self) -> ItemType:
        """Return the item type declared by the subclass."""
        return self.__item_type__

    @computed_field(
        title="The Unique ID of the item",
        description="A unique identifier for the item",
        examples=["article_1234567890abcdef"],
    )
    @property
    def meta_id(self) -> str:
        """Return an id built from the item type tag and the canonical URL."""
        return f"{self.__item_type__.tag()}_{self.make_id(data=self.meta_canonical)}"
