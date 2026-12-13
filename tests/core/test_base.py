import json
import logging
import re
import time
from collections.abc import Generator
from datetime import UTC
from typing import NamedTuple
from unittest.mock import MagicMock

import pytest
from dateutil.parser import ParserError
from pydantic import Field, ValidationError

from hyplate_schemas.core import BaseModel, BaseSchema, BaseUrl, SupportedLanguage
from hyplate_schemas.core import base as core_base

LOGGER_NAME = "hyplate_schemas.core.base"


class Helper(BaseModel):
    """A plain model, used to reach the helpers on the shared base class."""


class Note(BaseSchema):
    """A small schema with a float, an enum and a field example."""

    note_text: str = Field(..., examples=["hello"])
    note_score: float = 0.123456
    note_language: SupportedLanguage = SupportedLanguage.ENGLISH


@pytest.fixture
def helper() -> Helper:
    return Helper()


class TestDates:
    @pytest.fixture
    def tokyo_time(self, monkeypatch: pytest.MonkeyPatch):
        """Run a test with the local timezone set to Asia/Tokyo (UTC+9)."""
        if not hasattr(time, "tzset"):
            pytest.skip("the local timezone cannot be changed on this platform")
        monkeypatch.setenv("TZ", "Asia/Tokyo")
        time.tzset()
        yield
        monkeypatch.undo()
        time.tzset()

    def test_now_is_utc(self):
        assert Helper.now().tzinfo is UTC

    @pytest.mark.parametrize(
        "text", ["2024-05-03T10:00:00+00:00", "2024-05-03T12:00:00+02:00"]
    )
    def test_parse_date_returns_a_utc_timestamp(self, text: str):
        assert Helper.parse_date(text) == 1714730400.0

    def test_parse_date_finds_a_date_inside_text(self):
        assert Helper.parse_date("Published on 3 May 2024 10:00 UTC") == 1714730400.0

    @pytest.mark.usefixtures("tokyo_time")
    def test_parse_date_reads_a_naive_date_as_local_time(self):
        assert Helper.parse_date("2024-05-03 19:00") == 1714730400.0

    def test_parse_date_without_a_date(self):
        with pytest.raises(ParserError):
            Helper.parse_date("no date here")


class TestMakeId:
    def test_is_a_stable_hex_digest(self, helper: Helper):
        first = helper.make_id("some data")
        assert first == helper.make_id("some data")
        assert re.fullmatch(r"[0-9a-f]{16}", first)

    def test_length_follows_the_config(self, helper: Helper):
        assert len(helper.make_id("x")) == 2 * Helper.__config__.hex_digit_size

    def test_different_data_gives_different_ids(self, helper: Helper):
        assert helper.make_id("some data") != helper.make_id("other data")

    def test_urls_use_their_normalised_form(self, helper: Helper):
        url = BaseUrl("http://www.example.com")
        assert helper.make_id(url) == helper.make_id("https://example.com/")


class TestNetworkHelpers:
    def test_get_imp_is_a_lowercase_default_browser(self, helper: Helper):
        browsers = {name.lower() for name in Helper.__config__.default_browsers}
        assert {helper.get_imp() for _ in range(20)} <= browsers

    def test_get_ua_picks_a_default_browser(
        self, helper: Helper, monkeypatch: pytest.MonkeyPatch
    ):
        user_agent = MagicMock(name="UserAgent")
        user_agent.return_value.random = "Mozilla/5.0 (mocked)"
        monkeypatch.setattr(core_base, "UserAgent", user_agent)

        assert helper.get_ua() == "Mozilla/5.0 (mocked)"
        browsers = user_agent.call_args.kwargs["browsers"]
        assert browsers in Helper.__config__.default_browsers

    def test_get_ua_with_the_real_library(self, helper: Helper):
        assert helper.get_ua().startswith("Mozilla/")

    def test_get_port(self, helper: Helper):
        port = helper.get_port()
        assert isinstance(port, int)
        assert 0 < port < 65536

    def test_get_port_retries_after_an_error(
        self, helper: Helper, monkeypatch: pytest.MonkeyPatch
    ):
        real_socket = core_base.socket.socket
        attempts = []

        def flaky_socket(*args, **kwargs):
            attempts.append(args)
            if len(attempts) == 1:
                raise OSError("no sockets left")
            return real_socket(*args, **kwargs)

        monkeypatch.setattr(core_base.socket, "socket", flaky_socket)
        assert 0 < helper.get_port() < 65536
        assert len(attempts) == 2

    def test_impersonate_request(
        self, helper: Helper, mock_requests: MagicMock, respond
    ):
        response = respond()
        assert helper.impersonate_request("https://example.com") is response

        args, kwargs = mock_requests.get.call_args
        assert args == ("https://example.com",)
        assert kwargs["impersonate"] in {"chrome", "firefox"}
        assert kwargs["timeout"] == Helper.__config__.request_timeout

    def test_impersonate_request_with_another_method(
        self, helper: Helper, mock_requests: MagicMock, respond
    ):
        response = respond()
        assert helper.impersonate_request("https://example.com", "head") is response
        mock_requests.get.assert_not_called()

    def test_impersonate_request_returns_none_on_error(self, helper: Helper):
        assert helper.impersonate_request("https://example.com") is None


class TestBatch:
    @pytest.mark.parametrize(
        ("count", "sizes"),
        [
            (0, []),
            (1, [1]),
            (49, [49]),
            (50, [50]),
            (51, [50, 1]),
            (100, [50, 50]),
            (120, [50, 50, 20]),
        ],
    )
    def test_uses_the_default_size(self, helper: Helper, count: int, sizes: list[int]):
        assert [len(batch) for batch in helper.batch(range(count))] == sizes

    def test_with_a_custom_size(self, helper: Helper):
        assert list(helper.batch([1, 2, 3, 4, 5], 2)) == [[1, 2], [3, 4], [5]]

    def test_keeps_every_item_in_order(self, helper: Helper):
        items = list(range(120))
        batches = list(helper.batch(items))
        assert [item for batch in batches for item in batch] == items
        assert all(isinstance(batch, list) for batch in batches)

    def test_keeps_falsy_items(self, helper: Helper):
        assert list(helper.batch([0, None, "", []], 3)) == [[0, None, ""], [[]]]

    def test_is_lazy(self, helper: Helper):
        consumed = []

        def source():
            for item in range(6):
                consumed.append(item)
                yield item

        batches = helper.batch(source(), 2)
        assert isinstance(batches, Generator)
        assert consumed == []

        assert next(batches) == [0, 1]
        assert consumed == [0, 1]
        assert list(batches) == [[2, 3], [4, 5]]

    @pytest.mark.parametrize(
        "items",
        [
            pytest.param((1, 2, 3), id="tuple"),
            pytest.param(range(1, 4), id="range"),
            pytest.param(iter([1, 2, 3]), id="iterator"),
            pytest.param({1: "a", 2: "b", 3: "c"}, id="dict-keys"),
        ],
    )
    def test_accepts_any_iterable(self, helper: Helper, items):
        assert list(helper.batch(items, 2)) == [[1, 2], [3]]

    def test_does_not_change_the_input(self, helper: Helper):
        items = [1, 2, 3]
        list(helper.batch(items, 2))
        assert items == [1, 2, 3]

    @pytest.mark.parametrize("size", [None, 0])
    def test_falls_back_to_the_default_size(self, helper: Helper, size):
        batches = list(helper.batch(range(60), size))
        assert [len(batch) for batch in batches] == [50, 10]

    def test_follows_the_configured_default(
        self, helper: Helper, monkeypatch: pytest.MonkeyPatch
    ):
        monkeypatch.setattr(Helper.__config__, "max_batch_size", 4)
        assert [len(batch) for batch in helper.batch(range(10))] == [4, 4, 2]

    def test_rejects_a_negative_size_once_iterated(self, helper: Helper):
        batches = helper.batch([1, 2, 3], -1)
        with pytest.raises(ValueError, match="at least 1"):
            next(batches)


class Level(NamedTuple):
    helper: str
    logger_method: str
    number: int
    label: str


LEVELS = [
    Level("__log_debug__", "debug", logging.DEBUG, "Debug"),
    Level("__log_info__", "info", logging.INFO, "Info"),
    Level("__log_warning__", "warning", logging.WARNING, "Warning"),
    Level("__log_error__", "error", logging.ERROR, "Error"),
    Level("__log_critical__", "critical", logging.CRITICAL, "Critical"),
]


class TestLogging:
    @pytest.fixture
    def mock_logger(self, monkeypatch: pytest.MonkeyPatch) -> MagicMock:
        """Swap the shared logger for a mock, for every class that uses it."""
        logger = MagicMock(name="logger")
        monkeypatch.setattr(core_base._Base, "__logger__", logger)
        return logger

    @pytest.fixture(params=LEVELS, ids=lambda level: level.logger_method)
    def level(self, request: pytest.FixtureRequest) -> Level:
        return request.param

    def test_logger_is_named_after_the_module(self):
        assert Helper.__logger__ is logging.getLogger(LOGGER_NAME)

    def test_every_class_shares_one_logger(self):
        assert Helper.__logger__ is Note.__logger__ is BaseUrl.__logger__

    def test_default_level_is_error(self):
        assert Helper.__logger__.level == logging.ERROR

    def test_levels_below_error_are_hidden_by_default(
        self, caplog: pytest.LogCaptureFixture
    ):
        Helper.__log_debug__("cache miss")
        Helper.__log_info__("cache warmed")
        Helper.__log_warning__("disk is filling")
        assert caplog.records == []

    def test_error_and_critical_are_logged_by_default(
        self, caplog: pytest.LogCaptureFixture
    ):
        Helper.__log_error__("request failed")
        Helper.__log_critical__("out of memory")
        assert [record.levelno for record in caplog.records] == [
            logging.ERROR,
            logging.CRITICAL,
        ]

    def test_each_helper_logs_at_its_level(
        self, caplog: pytest.LogCaptureFixture, level: Level
    ):
        caplog.set_level(logging.DEBUG, logger=LOGGER_NAME)

        assert getattr(Helper, level.helper)("disk is filling") is None

        (record,) = caplog.records
        assert record.name == LOGGER_NAME
        assert record.levelno == level.number
        assert record.getMessage().endswith(f"{level.label}: disk is filling in Helper")

    def test_each_helper_calls_one_logger_method(
        self, mock_logger: MagicMock, level: Level
    ):
        getattr(Helper, level.helper)("checked")

        logger_method = getattr(mock_logger, level.logger_method)
        logger_method.assert_called_once()
        (message,) = logger_method.call_args.args
        assert message.endswith(f"{level.label}: checked in Helper")
        assert len(mock_logger.method_calls) == 1

    def test_keyword_arguments_reach_the_logger(
        self, mock_logger: MagicMock, level: Level
    ):
        getattr(Helper, level.helper)("with context", extra={"item_id": "art_1"})

        kwargs = getattr(mock_logger, level.logger_method).call_args.kwargs
        assert kwargs == {"extra": {"item_id": "art_1"}}

    def test_extra_fields_land_on_the_record(self, caplog: pytest.LogCaptureFixture):
        Helper.__log_error__("request failed", extra={"item_id": "art_1"})
        assert caplog.records[0].item_id == "art_1"

    def test_exc_info_is_attached_to_the_record(self, caplog: pytest.LogCaptureFixture):
        try:
            raise RuntimeError("underlying cause")
        except RuntimeError:
            Helper.__log_error__("request failed", exc_info=True)

        assert caplog.records[0].exc_info[0] is RuntimeError

    def test_keyword_the_logger_does_not_know_is_rejected(self):
        with pytest.raises(TypeError, match="item_id"):
            Helper.__log_error__("request failed", item_id="art_1")

    def test_message_names_the_calling_class(self, caplog: pytest.LogCaptureFixture):
        caplog.set_level(logging.INFO, logger=LOGGER_NAME)

        Note.__log_warning__("first")
        BaseUrl.__log_warning__("second")

        assert [record.getMessage().split(": ", 1)[1] for record in caplog.records] == [
            "first in Note",
            "second in BaseUrl",
        ]

    def test_can_be_called_on_an_instance(self, caplog: pytest.LogCaptureFixture):
        Note(note_text="hi").__log_error__("from an instance")
        assert caplog.records[0].getMessage().endswith("from an instance in Note")


@pytest.mark.usefixtures("isolated_registry")
class TestRegistry:
    def test_subclasses_are_registered_by_name(self):
        class Registered(BaseModel):
            pass

        class RegisteredSchema(BaseSchema):
            pass

        assert BaseModel.__registry__["Registered"] is Registered
        assert BaseModel.__registry__["RegisteredSchema"] is RegisteredSchema


class TestStrToList:
    def test_splits_the_named_fields(self):
        data = BaseSchema.str_to_list(["tags"], {"tags": "a,b,c", "other": "x,y"})
        assert data == {"tags": ["a", "b", "c"], "other": "x,y"}

    def test_with_a_custom_delimiter(self):
        data = BaseSchema.str_to_list(["tags"], {"tags": "a | b"}, r"\s*\|\s*")
        assert data == {"tags": ["a", "b"]}

    @pytest.mark.parametrize(
        "data",
        [
            pytest.param({"tags": ["a"]}, id="list"),
            pytest.param({"tags": ""}, id="empty"),
            pytest.param({"tags": None}, id="none"),
            pytest.param({}, id="missing"),
        ],
    )
    def test_leaves_other_values_alone(self, data: dict):
        assert BaseSchema.str_to_list(["tags"], dict(data)) == data

    def test_ignores_input_that_is_not_a_dictionary(self):
        assert BaseSchema.str_to_list(["tags"], "a,b") == "a,b"


class TestPydanticBaseModel:
    def test_to_dict_is_json_safe(self):
        class Plain(core_base.PydanticBaseModel):
            language: SupportedLanguage = SupportedLanguage.FRENCH

        assert Plain().to_dict() == {"language": "fr"}


@pytest.mark.usefixtures("isolated_registry")
class TestBaseSchema:
    def test_to_dict_rounds_floats(self):
        assert Note(note_text="hi").to_dict() == {
            "note_text": "hi",
            "note_score": 0.1235,
            "note_language": "en",
        }

    def test_json_output_rounds_floats(self):
        note = Note(note_text="hi")
        assert json.loads(note.model_dump_json())["note_score"] == 0.1235
        assert note.model_dump(mode="json")["note_score"] == 0.1235

    def test_python_dump_keeps_full_precision(self):
        note = Note(note_text="hi")
        assert note.note_score == 0.123456
        assert note.model_dump()["note_score"] == 0.123456

    def test_rounding_reaches_nested_values(self):
        class Inner(BaseSchema):
            score: float

        class Outer(BaseSchema):
            scores: list[float]
            weights: dict[str, float]
            inner: Inner
            inners: list[Inner]
            optional: float | None = None

        outer = Outer(
            scores=[0.111111, 2.0],
            weights={"a": 0.987654321},
            inner={"score": 0.123456},
            inners=[{"score": 0.55555555}],
        )
        assert outer.to_dict() == {
            "scores": [0.1111, 2.0],
            "weights": {"a": 0.9877},
            "inner": {"score": 0.1235},
            "inners": [{"score": 0.5556}],
            "optional": None,
        }

    def test_rounding_leaves_other_types_alone(self):
        class Mixed(BaseSchema):
            count: int = 3
            flag: bool = True
            label: str = "1.23456789"

        assert Mixed().to_dict() == {"count": 3, "flag": True, "label": "1.23456789"}

    def test_to_dict_passes_options_to_model_dump(self):
        assert Note(note_text="hi").to_dict(exclude={"note_score"}) == {
            "note_text": "hi",
            "note_language": "en",
        }

    def test_to_dict_is_json_safe(self):
        class Linked(BaseSchema):
            link: BaseUrl
            language: SupportedLanguage

        linked = Linked(
            link="http://www.example.com", language=SupportedLanguage.FRENCH
        )
        assert linked.to_dict() == {"link": "https://example.com/", "language": "fr"}

    @pytest.mark.parametrize("language", ["fr", SupportedLanguage.FRENCH])
    def test_enum_fields_hold_their_values(self, language):
        assert Note(note_text="hi", note_language=language).note_language == "fr"

    def test_enum_defaults_hold_their_values(self):
        assert Note(note_text="hi").note_language == "en"

    def test_rejects_an_unknown_enum_value(self):
        with pytest.raises(ValidationError) as error:
            Note(note_text="hi", note_language="xx")
        assert error.value.errors()[0]["loc"] == ("note_language",)

    def test_mock_me_uses_field_examples(self):
        note = Note.mock_me()
        assert isinstance(note, Note)
        assert note.note_text == "hello"

    def test_mock_me_accepts_overrides(self):
        assert Note.mock_me(note_text="custom").note_text == "custom"

    def test_get_factory_builds_the_schema(self):
        factory = Note.get_factory()
        assert factory.__model__ is Note
        assert isinstance(factory.build(), Note)
