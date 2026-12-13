from pydantic import Field, computed_field

from hyplate_schemas.core import BaseSchema, EntityType


class EntityFieldID(BaseSchema):
    """Schema for an entity ID."""

    ent_text: str = Field(
        ...,
        title="The text of the entity",
        description="The text of the entity",
        examples=["This is a sample entity text."],
    )
    ent_wiki_id: str | None = Field(
        default=None,
        title="The Wikipedia ID of the entity",
        description="The Wikipedia ID of the entity",
        examples=["Q42"],
    )


class BaseEntitySchema(EntityFieldID):
    """Base schema for all entities."""

    ent_id: str = Field(
        ...,
        title="The unique identifier of the entity",
        description="The unique identifier of the entity",
        examples=["entity_1234567890abcdef"],
    )

    ent_wiki_id: str = Field(
        ...,
        title="The Wikipedia ID of the entity",
        description="The Wikipedia ID of the entity",
        examples=["Q42"],
    )

    ent_type: EntityType = Field(
        ...,
        title="The type of the entity",
        description="The type of the entity",
        examples=[EntityType.PERSON],
    )
    ent_label: str = Field(
        ...,
        title="The label of the entity",
        description="The label of the entity",
        examples=["John Doe"],
    )
    ent_instance: list[EntityFieldID] = Field(
        ...,
        title="",
    )
    ent_subtype: str = Field(
        ...,
        title="The subtype of the entity",
        description="The subtype of the entity",
        examples=["admin"],
    )

    ent_wikipedia: str | None = Field(
        default=None,
        title="The Wikipedia URL of the entity",
        description="The Wikipedia URL of the entity",
        examples=["https://en.wikipedia.org/wiki/John_Doe"],
    )

    @computed_field(
        title="Meta ID",
        description="A unique identifier for the entity",
        examples=["ent_1234567890abcdef"],
    )
    @property
    def meta_id(self) -> str:
        """Get the unique identifier of the entity."""
        return f"ent_{self.make_id(data=self.ent_wiki_id)}"
