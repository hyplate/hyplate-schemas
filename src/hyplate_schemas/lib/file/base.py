from abc import ABC, abstractmethod
from functools import cached_property
from io import BytesIO
from pathlib import Path
from typing import Any, ClassVar, Self

from pydantic import (
    AliasChoices,
    Field,
    computed_field,
    model_validator,
)

from hyplate_schemas.core import (
    BaseSchema,
    BaseUrl,
    FileType,
    ItemType,
)


class BaseFileSchema(BaseSchema, ABC):
    """Base schema for a file, located by a local path, a URL or both.

    Subclasses set ``__file_type__``, narrow ``file_ext`` and implement ``embed``.
    """

    __item_type__: ClassVar[ItemType] = ItemType.FILE
    __file_type__: ClassVar[FileType]

    def __init_subclass__(cls, **kwargs: Self) -> None:
        """Reject a subclass whose ``__file_type__`` is missing or empty."""
        super().__init_subclass__(**kwargs)
        if not getattr(cls, "__file_type__", None):
            raise ValueError("BaseFileSchema must have an __file_type__ class variable")

    file_ref_id: str | None = Field(
        default=None,
        title="File Reference ID",
        description="The ref id of the source for this file item",
        examples=["art_4jfiowe8"],
    )

    file_url: BaseUrl | None = Field(
        default=None,
        title="The canonical url of the item",
        description="The canonical url of the item",
        examples=[BaseUrl("https://www.google.com")],
        validation_alias=AliasChoices("file_url", "meta_url", "meta_canonical"),
    )

    file_title: str | None = Field(
        default=None,
        title="File Title",
        description="The title of the file item",
        examples=["Hello, World!"],
        validation_alias=AliasChoices("file_title", "meta_title"),
    )
    file_ext: Any = Field(
        ...,
        title="File Extension",
        description="The extension of the file",
        examples=["mp3", "pdf", "jpg", "mp4"],
        validation_alias=AliasChoices("file_ext", "meta_ext"),
    )
    file_path: Path | None = Field(
        default=None,
        title="File Path",
        description="The local path of the file",
        examples=[Path("/path/to/file.mp3")],
    )

    @model_validator(mode="after")
    def validate_file(self) -> Self:
        """Require at least one of ``file_path`` and ``file_url``."""
        if not self.file_path and not self.file_url:
            raise ValueError("Either file_path or file_url must be provided")
        return self

    @cached_property
    def file_stream(self) -> BytesIO | None:
        """Return the file's bytes, read once and then cached.

        An existing local file is preferred over the URL. Returns ``None`` if neither
        can be read.
        """
        if self.file_path and self.file_path.exists():
            return BytesIO(self.file_path.read_bytes())

        if self.file_url:  # noqa: SIM102
            if response := self.impersonate_request(self.file_url.__str__()):  # noqa: SIM102
                if response.status_code < 400:
                    return BytesIO(response.content)

    @computed_field(
        title="File Type",
        description="The file type of the item, e.g. audio, document, image, video",
        examples=[FileType.AUDIO, FileType.DOCUMENT, FileType.IMAGE, FileType.VIDEO],
    )
    @property
    def file_type(self) -> FileType:
        """Return the type declared by the subclass."""
        return self.__file_type__

    @computed_field(
        title="File ID",
        description="Unique ID of this File",
        examples=["file_hah889y"],
    )
    @property
    def file_id(self) -> str:
        """Return an id built from the URL, or from the path if there is no URL."""
        return f"file_{self.make_id(self.file_url or self.file_path)}"

    def is_valid(self) -> bool:
        """Return whether every location given exists: the path, the URL or both."""
        if self.file_path and self.file_url:
            return self.file_path.exists() and self.file_url.is_live

        if self.file_path:
            return self.file_path.exists()

        if self.file_url:
            return self.file_url.is_live

        return False

    @abstractmethod
    def embed(self) -> list[float] | None:
        """Get the embedding of the file."""
        raise NotImplementedError("embed method must be implemented in subclasses")
