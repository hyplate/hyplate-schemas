from functools import cached_property

import pycountry
from pycountry import Subdivisions
from pycountry.db import Country
from pydantic import Field, computed_field

from hyplate_schemas.core import (
    BaseSchema,
    BaseUrl,
    ContentFormat,
    ItemType,
    OutletStanding,
    OutletType,
    RegulationStatus,
    SegmentType,
    Socials,
    SupportedLanguage,
)


class Locale(BaseSchema):
    """Represents geographic and linguistic locale information.

    Defines localization attributes including country, primary language,
    and optional physical address details (city, state, postal code, street).
    """

    loc_code: str = Field(
        default="us",
        title="Country Code",
        description="The country code of the address",
        examples=["us", "gb"],
        min_length=2,
        max_length=3,
    )
    loc_lang: SupportedLanguage = Field(
        default=SupportedLanguage.ENGLISH,
        title="Language",
        description="The language of the source",
        examples=[SupportedLanguage.ENGLISH],
    )
    loc_city: str | None = Field(
        default=None,
        title="City",
        description="The city of the address",
        examples=["New York"],
    )
    loc_state: str | None = Field(
        default=None,
        title="State",
        description="The state of the address",
        examples=["New York"],
    )
    loc_postal_code: str | None = Field(
        default=None,
        title="Postal Code",
        description="The postal code of the address",
        examples=["10001"],
    )
    loc_street: str | None = Field(
        default=None,
        title="Street",
        description="The street of the address",
        examples=["123 Main St"],
    )

    @cached_property
    def country(self) -> Country | None:
        """Return the country of the address, as a pycountry object."""
        # Pylint reads pydantic fields as FieldInfo; on an instance this is a str.
        return pycountry.countries.get(alpha_2=self.loc_code.upper())  # pylint: disable=no-member

    @computed_field(
        title="Country",
        description="The name of the country of the address",
        examples=["United States"],
    )
    @property
    def loc_country(self) -> str | None:
        """Return the country's name in title case, or ``None`` if the code is unknown."""
        if self.country:
            return self.country.name.title()

    @computed_field(
        title="Flag",
        description="The flag of the country, as a pycountry object",
        examples=["🇩🇪"],
    )
    @property
    def loc_flag(self) -> str | None:
        """Return the flag of the country, as a pycountry object."""
        if self.country:
            return self.country.flag

    def search_countries(self, query: str) -> list[Country] | None:
        """Search for countries matching the query string."""
        if results := pycountry.countries.search_fuzzy(query):
            return results

    def search_subdivisions(self, query: str) -> list[type[Subdivisions]] | None:
        """Search for subdivisions matching the query string."""
        if results := pycountry.subdivisions.search_fuzzy(query):
            return results

    @classmethod
    def from_country(cls, country: str) -> "Locale | None":
        """Create a Locale from a country code or name.

        Uses the best fuzzy match. Returns ``None`` if no country matches.
        """
        try:
            matches = pycountry.countries.search_fuzzy(country)
        except LookupError:
            return None
        return cls(loc_code=matches[0].alpha_2.lower())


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
    src_item_type: list[ItemType] = Field(
        default=[ItemType.ARTICLE],
        title="Source Type",
        description="The type of Source",
        examples=[[ItemType.ARTICLE], [ItemType.PODCAST]],
    )
    src_outlet_type: OutletType = Field(
        default=OutletType.BROADCASTER,
        title="Outlet Type",
        description="The type of outlet the source is",
        examples=[OutletType.BROADCASTER, OutletType.PRINT],
    )
    src_outlet_standing: OutletStanding = Field(
        default=OutletStanding.MAINSTREAM,
        title="Outlet Standing",
        description="The standing of the outlet the source is",
        examples=[OutletStanding.MAINSTREAM, OutletStanding.INDEPENDENT],
    )
    src_regulation_status: RegulationStatus = Field(
        default=RegulationStatus.UNKNOWN,
        title="Regulation Status",
        description="The regulation status of the outlet the source is",
        examples=[RegulationStatus.UNKNOWN, RegulationStatus.STATUTORY],
    )
    src_segment_types: list[SegmentType] = Field(
        default=[SegmentType.OTHER],
        title="Segment Types",
        description="The segment types of the outlet the source is",
        examples=[[SegmentType.OTHER], [SegmentType.ADVERTISEMENT]],
    )
    src_content_format: ContentFormat = Field(
        default=ContentFormat.ARTICLE,
        title="Content Format",
        description="The content format of the outlet the source is",
        examples=[ContentFormat.ARTICLE, ContentFormat.ARTICLE, ContentFormat.VIDEO],
    )
    src_locale: Locale = Field(
        default=Locale(),
        title="Locale",
        description="The locale of the source",
        examples=[Locale.mock_me()],
    )
    src_socials: Socials | None = Field(
        default=None,
        title="Socials",
        description="The socials of the source",
        examples=[Socials.mock_me()],
    )
