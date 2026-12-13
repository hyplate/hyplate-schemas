from typing import Literal

from pydantic import Field

from hyplate_schemas.core import EntityType

from .base import BaseEntitySchema, EntityFieldID


class OrganizationEntity(BaseEntitySchema):
    """Schema for an organization entity."""

    ent_type: EntityType = Field(
        default=EntityType.ORGANIZATION,
        title="The type of the entity",
        description="The type of the entity",
        examples=[EntityType.ORGANIZATION],
    )
    ent_label: str = Field(
        default="organization",
        title="The label of the entity",
        description="The label of the entity",
        examples=["OpenAI"],
    )
    ent_image_url: str | None = Field(
        default=None,
        title="The image URL of the organization entity",
        description="The image URL of the organization entity",
        examples=["https://example.com/image.jpg"],
    )
    org_name: str = Field(
        ...,
        title="The name of the organization",
        description="The name of the organization",
        examples=["OpenAI"],
    )
    org_type: Literal["company", "non-profit", "government", "educational"] | None = (
        Field(
            default=None,
            title="The type of the organization",
            description="The type of the organization",
            examples=["company"],
        )
    )
    founded_year: int | None = Field(
        default=None,
        title="The year the organization was founded",
        description="The year the organization was founded",
        examples=[2015],
    )
    headquarters: str | None = Field(
        default=None,
        title="The headquarters location of the organization",
        description="The headquarters location of the organization",
        examples=["San Francisco, CA, USA"],
    )
    founders: list[EntityFieldID] | None = Field(
        default=None,
        title="Founders",
        description="The founders of the organization",
        examples=[[EntityFieldID.mock_me()]],
    )
    parents: list[EntityFieldID] | None = Field(
        default=None,
        title="Owners",
        description="Owners of this organization",
        examples=[[EntityFieldID.mock_me()]],
    )
    children: list[EntityFieldID] | None = Field(
        default=None,
        title="Children",
        description="Child Organizations Owned by this organization",
        examples=[[EntityFieldID.mock_me()]],
    )
