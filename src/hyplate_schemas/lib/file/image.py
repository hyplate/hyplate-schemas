from typing import ClassVar

from pydantic import AliasChoices, Field

from hyplate_schemas.core import FileType, ImageExtension

from .base import BaseFileSchema


class ImageFile(BaseFileSchema):
    """An image file."""

    __file_type__: ClassVar[FileType] = FileType.IMAGE

    file_ext: ImageExtension = Field(
        ...,
        title="The extension of the file",
        description="The extension of the file",
        examples=ImageExtension.choices(),
        validation_alias=AliasChoices("file_ext", "meta_ext"),
    )

    def embed(self) -> list[float] | None:
        """Get the embedding of the file."""
        raise NotImplementedError("embed method must be implemented in subclasses")
