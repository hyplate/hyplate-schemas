from pydantic import Field

from hyplate_schemas.core import (
    BaseSchema,
    BaseUrl,
    ItemType,
    SupportedCountry,
    SupportedLanguage,
)


class Locale(BaseSchema):
    """Represents geographic and linguistic locale information.

    Defines localization attributes including country, primary language,
    and optional physical address details (city, state, postal code, street).
    """

    country: SupportedCountry = Field(
        default=SupportedCountry.UNITED_STATES,
        title="Country",
        description="The country of the address",
        examples=[SupportedCountry.UNITED_STATES],
    )
    lang: SupportedLanguage = Field(
        default=SupportedLanguage.ENGLISH,
        title="Language",
        description="The language of the source",
        examples=[SupportedLanguage.ENGLISH],
    )
    city: str | None = Field(
        default=None,
        title="City",
        description="The city of the address",
        examples=["New York"],
    )
    state: str | None = Field(
        default=None,
        title="State",
        description="The state of the address",
        examples=["New York"],
    )
    postal_code: str | None = Field(
        default=None,
        title="Postal Code",
        description="The postal code of the address",
        examples=["10001"],
    )
    street: str | None = Field(
        default=None,
        title="Street",
        description="The street of the address",
        examples=["123 Main St"],
    )

    @classmethod
    def map_locale(cls, address: str) -> "Locale":
        """Return a locale for ``address``.

        This is a placeholder: it ignores ``address`` and returns a mock locale.
        """
        return cls.mock_me()  # todo: Map to pycountry and places API


class BaseSource(BaseSchema):
    """Base schema for a content publisher or media source.

    Encapsulates core metadata identifying a publication or platform, including
    its display name, content type, site name, primary website URL, locale,
    and associated Wikipedia reference links.
    """

    src_name: str = Field(
        ...,
        title="Name",
        description="The name of the source",
        examples=["Google News"],
    )
    src_type: ItemType = Field(
        default=ItemType.ARTICLE,
        title="Source Type",
        description="The type of Source",
        examples=[ItemType.ARTICLE, ItemType.PODCAST],
    )
    src_sitename: str = Field(
        ...,
        title="Site Name",
        description="The name of the site",
        examples=["Google News"],
    )
    src_website: BaseUrl = Field(
        ...,
        title="Website",
        description="The website of the source",
        examples=["https://www.google.com"],
    )
    src_locale: Locale = Field(
        default=Locale(),
        title="Locale",
        description="The locale of the source",
        examples=[Locale.mock_me()],
    )
    src_wikis: list[BaseUrl] | None = Field(
        default=None,
        title="Source Wikis",
        description="Associated Wikipedia Links for this Source",
        examples=[[BaseUrl("https://en.wikipedia.org")]],
    )
