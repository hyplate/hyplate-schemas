from typing import Literal

from pydantic import Field

from hyplate_schemas.core import EntityType

from .base import BaseEntitySchema


class PersonEntity(BaseEntitySchema):
    """Schema for a person entity."""

    ent_type: EntityType = Field(
        default=EntityType.PERSON,
        title="The type of the entity",
        description="The type of the entity",
        examples=[EntityType.PERSON],
    )
    ent_label: str = Field(
        default="person",
        title="The label of the entity",
        description="The label of the entity",
        examples=["John Doe"],
    )
    ent_image_url: str | None = Field(
        default=None,
        title="The image URL of the person entity",
        description="The image URL of the person entity",
        examples=["https://example.com/image.jpg"],
    )
    firstname: str = Field(
        ...,
        title="The first name of the person",
        description="The first name of the person",
        examples=["John"],
    )
    middlename: str | None = Field(
        default=None,
        title="The middle name of the person",
        description="The middle name of the person",
        examples=["William"],
    )
    lastname: str = Field(
        ...,
        title="The last name of the person",
        description="The last name of the person",
        examples=["Doe"],
    )
    gender: Literal["male", "female", "other"] | None = Field(
        default=None,
        title="The gender of the person",
        description="The gender of the person",
        examples=["male"],
    )
    dob: float | None = Field(
        default=None,
        title="The date of birth of the person",
        description="The date of birth of the person in Unix timestamp format",
        examples=[631152000.0],  # Example: January 1, 1990
    )
    dod: float | None = Field(
        default=None,
        title="The date of death of the person",
        description="The date of death of the person in Unix timestamp format",
        examples=[1577836800.0],  # Example: January 1, 2020
    )
    pob: str | None = Field(
        default=None,
        title="The place of birth of the person",
        description="The place of birth of the person",
        examples=["New York, USA"],
    )
    country: str | None = Field(
        default=None,
        title="The country of the person",
        description="The country of the person",
        examples=["USA"],
    )
    education: list[str] | None = Field(
        default=None,
        title="The education of the person",
        description="The education of the person",
        examples=[["Bachelor's Degree in Computer Science"]],
    )
    occupation: list[str] | None = Field(
        default=None,
        title="The occupation of the person",
        description="The occupation of the person",
        examples=[["Software Engineer"]],
    )
