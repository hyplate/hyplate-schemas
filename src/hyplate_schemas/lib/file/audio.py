from typing import ClassVar

from pydantic import AliasChoices, Field

from hyplate_schemas.core import AudioExtension, FileType, SupportedLanguage

from .base import BaseFileSchema


class AudioFile(BaseFileSchema):
    """An audio file."""

    __file_type__: ClassVar[FileType] = FileType.AUDIO

    file_ext: AudioExtension = Field(
        ...,
        title="The extension of the file",
        description="The extension of the file",
        examples=AudioExtension.choices(),
        validation_alias=AliasChoices("file_ext", "meta_ext"),
    )

    def embed(self) -> list[float] | None:
        """Get the embedding of the file."""
        raise NotImplementedError("embed method must be implemented in subclasses")

    def summarize(self) -> bytes | None:
        """Get the summary of the file."""
        raise NotImplementedError("summarize method must be implemented in subclasses")

    def transcribe(self) -> str | None:
        """Get the transcription of the audio file."""
        raise NotImplementedError("transcribe method must be implemented in subclasses")

    def translate(self, to_lang: SupportedLanguage) -> bytes | None:
        """Get the translation of the audio file."""
        raise NotImplementedError("translate method must be implemented in subclasses")
