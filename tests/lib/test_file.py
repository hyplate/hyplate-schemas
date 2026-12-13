import re
from pathlib import Path
from typing import ClassVar, NamedTuple
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from hyplate_schemas.core import BaseEnum, FileType, SupportedLanguage
from hyplate_schemas.lib.file import (
    AudioFile,
    BaseFileSchema,
    DocumentFile,
    ImageFile,
    VideoFile,
)

URL = "https://www.example.com/media/file"
NORMALISED_URL = "https://example.com/media/file"


class Case(NamedTuple):
    cls: type[BaseFileSchema]
    file_type: FileType
    ext: str
    wrong_ext: str

    @property
    def extensions(self) -> type[BaseEnum]:
        return self.cls.model_fields["file_ext"].annotation


CASES = [
    Case(AudioFile, FileType.AUDIO, "mp3", "pdf"),
    Case(VideoFile, FileType.VIDEO, "mp4", "mp3"),
    Case(ImageFile, FileType.IMAGE, "png", "mp4"),
    Case(DocumentFile, FileType.DOCUMENT, "pdf", "png"),
]


@pytest.fixture(params=CASES, ids=lambda case: case.file_type.value)
def case(request: pytest.FixtureRequest) -> Case:
    return request.param


@pytest.fixture
def local_file(tmp_path: Path) -> Path:
    path = tmp_path / "clip.mp3"
    path.write_bytes(b"local bytes")
    return path


class TestEveryFileType:
    def test_mock_me(self, case: Case, mock_requests: MagicMock):
        allowed = {member.value for member in case.extensions}
        for _ in range(10):
            mocked = case.cls.mock_me()
            assert isinstance(mocked, case.cls)
            assert mocked.file_ext in allowed
        mock_requests.head.assert_not_called()
        mock_requests.get.assert_not_called()

    def test_build_from_a_url(self, case: Case):
        item = case.cls(file_url=URL, file_ext=case.ext)
        assert str(item.file_url) == NORMALISED_URL
        assert item.file_ext == case.ext
        assert item.file_type is case.file_type

    def test_build_from_meta_aliases(self, case: Case):
        item = case.cls(meta_url=URL, meta_ext=case.ext, meta_title="A title")
        assert str(item.file_url) == NORMALISED_URL
        assert item.file_ext == case.ext
        assert item.file_title == "A title"

    def test_canonical_url_is_also_accepted(self, case: Case):
        item = case.cls(meta_canonical=URL, file_ext=case.ext)
        assert str(item.file_url) == NORMALISED_URL

    def test_to_dict(self, case: Case):
        item = case.cls(file_url=URL, file_ext=case.ext)
        assert item.to_dict() == {
            "file_ref_id": None,
            "file_url": NORMALISED_URL,
            "file_title": None,
            "file_ext": case.ext,
            "file_path": None,
            "file_type": case.file_type.value,
            "file_id": item.file_id,
        }

    def test_round_trip(self, case: Case):
        item = case.cls(file_url=URL, file_ext=case.ext, file_ref_id="art_1")
        assert case.cls(**item.to_dict()).to_dict() == item.to_dict()

    def test_rejects_an_extension_of_another_type(self, case: Case):
        with pytest.raises(ValidationError) as error:
            case.cls(file_url=URL, file_ext=case.wrong_ext)
        assert error.value.errors()[0]["loc"] == ("file_ext",)

    def test_requires_an_extension(self, case: Case):
        with pytest.raises(ValidationError):
            case.cls(file_url=URL)

    def test_requires_a_path_or_a_url(self, case: Case):
        with pytest.raises(ValidationError, match="file_path or file_url"):
            case.cls(file_ext=case.ext)

    def test_schema_lists_the_extension_once(self, case: Case):
        schema = case.cls.model_json_schema()
        assert schema["required"].count("file_ext") == 1
        assert "meta_ext" not in schema["properties"]

    def test_embed_is_not_implemented(self, case: Case):
        with pytest.raises(NotImplementedError):
            case.cls(file_url=URL, file_ext=case.ext).embed()


class TestFileId:
    def test_format(self):
        item = AudioFile(file_url=URL, file_ext="mp3")
        assert re.fullmatch(r"file_[0-9a-f]{16}", item.file_id)

    def test_same_url_gives_the_same_id(self):
        first = AudioFile(file_url="http://www.example.com/a.mp3", file_ext="mp3")
        second = AudioFile(file_url="https://example.com/a.mp3", file_ext="mp3")
        assert first.file_id == second.file_id

    def test_different_urls_give_different_ids(self):
        first = AudioFile(file_url="https://example.com/a.mp3", file_ext="mp3")
        second = AudioFile(file_url="https://example.com/b.mp3", file_ext="mp3")
        assert first.file_id != second.file_id

    def test_url_wins_over_the_path(self):
        with_path = AudioFile(file_url=URL, file_path="/data/a.mp3", file_ext="mp3")
        without_path = AudioFile(file_url=URL, file_ext="mp3")
        assert with_path.file_id == without_path.file_id

    def test_falls_back_to_the_path(self):
        first = AudioFile(file_path="/data/a.mp3", file_ext="mp3")
        second = AudioFile(file_path="/data/b.mp3", file_ext="mp3")
        assert first.file_id.startswith("file_")
        assert first.file_id != second.file_id


class TestIsValid:
    def test_existing_path(self, local_file: Path, mock_requests: MagicMock):
        assert AudioFile(file_path=local_file, file_ext="mp3").is_valid() is True
        mock_requests.head.assert_not_called()

    def test_missing_path(self, tmp_path: Path):
        item = AudioFile(file_path=tmp_path / "missing.mp3", file_ext="mp3")
        assert item.is_valid() is False

    def test_live_url(self, respond):
        respond(status_code=200)
        assert AudioFile(file_url=URL, file_ext="mp3").is_valid() is True

    def test_dead_url(self, respond):
        respond(status_code=404)
        assert AudioFile(file_url=URL, file_ext="mp3").is_valid() is False

    def test_unreachable_url(self):
        assert AudioFile(file_url=URL, file_ext="mp3").is_valid() is False

    @pytest.mark.parametrize(("status_code", "expected"), [(200, True), (500, False)])
    def test_path_and_url_must_both_be_good(
        self, local_file: Path, respond, status_code: int, expected: bool
    ):
        respond(status_code=status_code)
        item = AudioFile(file_path=local_file, file_url=URL, file_ext="mp3")
        assert item.is_valid() is expected

    def test_missing_path_skips_the_url_check(
        self, tmp_path: Path, mock_requests: MagicMock
    ):
        item = AudioFile(
            file_path=tmp_path / "missing.mp3", file_url=URL, file_ext="mp3"
        )
        assert item.is_valid() is False
        mock_requests.head.assert_not_called()

    def test_no_location_at_all(self):
        assert AudioFile.model_construct(file_ext="mp3").is_valid() is False


class TestFileStream:
    def test_reads_the_local_file(self, local_file: Path, mock_requests: MagicMock):
        item = AudioFile(file_path=local_file, file_ext="mp3")
        assert item.file_stream.read() == b"local bytes"
        mock_requests.get.assert_not_called()

    def test_prefers_the_local_file_over_the_url(
        self, local_file: Path, mock_requests: MagicMock
    ):
        item = AudioFile(file_path=local_file, file_url=URL, file_ext="mp3")
        assert item.file_stream.read() == b"local bytes"
        mock_requests.get.assert_not_called()

    def test_downloads_from_the_url(self, mock_requests: MagicMock, respond):
        respond(content=b"remote bytes")
        item = AudioFile(file_url=URL, file_ext="mp3")

        assert item.file_stream.read() == b"remote bytes"
        args, kwargs = mock_requests.get.call_args
        assert args == (NORMALISED_URL,)
        assert kwargs["impersonate"] in {"chrome", "firefox"}

    def test_downloads_when_the_path_is_missing(self, tmp_path: Path, respond):
        respond(content=b"remote bytes")
        item = AudioFile(
            file_path=tmp_path / "missing.mp3", file_url=URL, file_ext="mp3"
        )
        assert item.file_stream.read() == b"remote bytes"

    def test_error_status_gives_no_stream(self, respond):
        respond(status_code=404, content=b"not found")
        assert AudioFile(file_url=URL, file_ext="mp3").file_stream is None

    def test_failed_download_gives_no_stream(self):
        assert AudioFile(file_url=URL, file_ext="mp3").file_stream is None

    def test_missing_path_without_a_url_gives_no_stream(self, tmp_path: Path):
        item = AudioFile(file_path=tmp_path / "missing.mp3", file_ext="mp3")
        assert item.file_stream is None

    def test_is_fetched_once(self, mock_requests: MagicMock, respond):
        respond(content=b"remote bytes")
        item = AudioFile(file_url=URL, file_ext="mp3")
        assert item.file_stream is item.file_stream
        mock_requests.get.assert_called_once()


class TestClasses:
    def test_base_class_is_abstract(self):
        with pytest.raises(TypeError, match="abstract"):
            BaseFileSchema(file_url=URL, file_ext="mp3")

    @pytest.mark.usefixtures("isolated_registry")
    def test_subclass_with_an_empty_file_type_is_rejected(self):
        with pytest.raises(ValueError, match="__file_type__"):

            class Untyped(BaseFileSchema):
                __file_type__: ClassVar[FileType | None] = None

    @pytest.mark.usefixtures("isolated_registry")
    def test_subclass_without_a_file_type_is_rejected(self):
        with pytest.raises(ValueError, match="__file_type__"):

            class Untyped(BaseFileSchema):
                pass

    def test_image_accepts_jpg_and_jpeg(self):
        assert ImageFile(file_url=URL, file_ext="jpg").file_ext == "jpg"
        assert ImageFile(file_url=URL, file_ext="jpeg").file_ext == "jpeg"

    @pytest.mark.parametrize(
        ("cls", "ext", "method", "args"),
        [
            (AudioFile, "mp3", "summarize", ()),
            (AudioFile, "mp3", "transcribe", ()),
            (AudioFile, "mp3", "translate", (SupportedLanguage.FRENCH,)),
            (VideoFile, "mp4", "summarize", ()),
            (VideoFile, "mp4", "transcribe", ()),
            (VideoFile, "mp4", "translate", (SupportedLanguage.FRENCH,)),
            (DocumentFile, "pdf", "summarize", ()),
            (DocumentFile, "pdf", "translate", (SupportedLanguage.FRENCH,)),
        ],
    )
    def test_processing_methods_are_not_implemented(
        self, cls: type[BaseFileSchema], ext: str, method: str, args: tuple
    ):
        item = cls(file_url=URL, file_ext=ext)
        with pytest.raises(NotImplementedError, match=method):
            getattr(item, method)(*args)
