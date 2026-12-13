from typing import Any, ClassVar

from pydantic import Field, computed_field

from hyplate_schemas.core.types import SupportedLanguage

from .base import BaseSchema, BaseUrl
from .types import ItemType


class ItemSchema(BaseSchema):
    """Base schema for a top-level item, such as an article.

    Each subclass sets ``__item_type__`` and is registered under that type.
    """

    __item_type__: ClassVar[ItemType]

    def __init_subclass__(cls, **kwargs: Any) -> None:
        """Register the subclass in ``__schema_registry__`` by its item type.

        Raises ``ValueError`` if the subclass has no ``__item_type__``.
        """
        super().__init_subclass__(**kwargs)

        if not getattr(cls, "__item_type__", None):
            raise ValueError("ItemSchema must have an __item_type__ class variable")
        cls.__schema_registry__[cls.__item_type__] = cls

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
    meta_language: SupportedLanguage = Field(
        default=SupportedLanguage.ENGLISH,
        title="The language of the item",
        description="The language of the item",
        examples=[SupportedLanguage.ENGLISH],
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
        title="The collection",
        description="The collection or table the item is stored in",
        examples=["article"],
    )
    @property
    def collection(self) -> str:
        """Return the storage collection name, which is the item type's value."""
        return self.__item_type__.value

    @computed_field(
        title="The Unique ID of the item",
        description="A unique identifier for the item",
        examples=["article_1234567890abcdef"],
    )
    @property
    def meta_id(self) -> str:
        """Return an id built from the item type tag and the canonical URL."""
        return f"{self.__item_type__.tag()}_{self.make_id(data=self.meta_canonical)}"
