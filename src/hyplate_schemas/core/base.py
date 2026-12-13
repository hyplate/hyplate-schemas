from __future__ import annotations

import logging
import re
import socket
from collections.abc import Generator, Iterable
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import cached_property
from hashlib import blake2b
from itertools import islice
from random import choice
from typing import Any, ClassVar, Self, override

from curl_cffi import Response, requests
from dateutil.parser import parse
from fake_useragent import UserAgent
from polyfactory.factories.base import BaseFactory
from polyfactory.factories.pydantic_factory import ModelFactory
from pydantic import (
    AliasGenerator,
    AnyHttpUrl,
    ConfigDict,
    SerializerFunctionWrapHandler,
    model_serializer,
)
from pydantic import (
    BaseModel as _PydanticBaseModel,
)
from pydantic_settings import BaseSettings, SettingsConfigDict

from .types import MimeType

PACKAGE = "hyplate"

_CONFIG_DICT = ConfigDict(
    use_enum_values=True,
    validate_default=True,
    arbitrary_types_allowed=True,
    alias_generator=AliasGenerator(
        validation_alias=lambda field: field.lower(),
        serialization_alias=lambda field: field.lower(),
    ),
)

_ENV_CONFIG_DICT = SettingsConfigDict(
    use_enum_values=True, case_sensitive=False, env_file=".env", extra="ignore"
)

_URL_PREFIX = re.compile(r"^https?://((?:[^/?#@]*@)?)(?:www\.)?", re.IGNORECASE)


@dataclass
class BaseConfig:
    """Fixed defaults shared by every class through ``_Base.__config__``."""

    default_browsers: Iterable[str] = (
        "Chrome",
        "Firefox",
    )
    max_batch_size: int = 50
    hex_digit_size: int = 8
    request_timeout: int = 60


class BaseEnv(BaseSettings):
    """Settings read from the environment and a local ``.env`` file.

    Names are case-insensitive and unknown keys are ignored.
    """

    model_config = _ENV_CONFIG_DICT

    package: str = "hyplate"

    hf_home: str = "~/.cache/huggingface"
    hf_inference_endpoint: str = "https://api-inference.huggingface.co"
    hf_hub_disable_telemetry: int = 1

    github_user: str = "eneyi"
    github_organization: str = "hyplate"


class PydanticBaseModel(_PydanticBaseModel):
    """Pydantic model with the package's input and output helpers."""

    @classmethod
    def _str_to_list(cls, fields: list[str], data: dict, delimiter=r",") -> dict:
        """Split the string values of ``fields`` in ``data``, in place.

        Values are split on the ``delimiter`` regex. Missing, empty and non-string
        values are left alone, as is ``data`` when it is not a dictionary.
        """
        if isinstance(data, dict):  # todo
            for _f in fields:
                if _ff := data.get(_f):  # noqa: SIM102
                    if isinstance(_ff, str):
                        data[_f] = re.split(delimiter, _ff)
        return data

    @classmethod
    def str_to_list(cls, fields: list[str], data: dict, delimiter=r",") -> dict:
        """Return ``data`` with the string values of ``fields`` split into lists."""
        if _d := cls._str_to_list(fields, data, delimiter):
            data = _d
        return data

    def to_dict(self, **kwargs: Any) -> dict[str, Any] | None:
        """Convert the model to a dictionary."""
        return self.model_dump(mode="json", **kwargs)


class _Base:
    """Shared helpers for ids, dates, requests, logging and the class registry."""

    __package__: ClassVar[str] = PACKAGE
    __registry__: ClassVar[dict[str, Any]] = dict[str, Any]()
    __schema_registry__: ClassVar[dict[str, Any]] = dict[str, Any]()
    __config__: ClassVar[BaseConfig] = BaseConfig()
    __logger__: ClassVar[logging.Logger] = logging.getLogger(
        __name__
    )  # TODO: Configure the logger properly
    logging.getLogger(__name__).setLevel(logging.ERROR)

    def __init_subclass__(cls, *args, **kwargs):
        """Record each new subclass in ``__registry__`` under its class name."""
        super().__init_subclass__(*args, **kwargs)
        cls.__registry__[cls.__name__] = cls

    @classmethod
    def now(cls, **kwargs: Any) -> datetime:
        """Return the current time in UTC.

        ``kwargs`` go to ``datetime.now``, which takes nothing beyond the ``tz`` set
        here, so passing any raises ``TypeError``.
        """
        return datetime.now(tz=UTC, **kwargs)

    @classmethod
    def parse_date(cls, date_str: str, **kwargs: Any) -> float | None:
        """Parse a date found anywhere in a string into a UTC Unix timestamp.

        A date with no timezone is read as local time. ``kwargs`` go to
        ``dateutil.parser.parse``, which raises ``ParserError`` if there is no date.
        """
        return parse(date_str, fuzzy=True, **kwargs).astimezone(UTC).timestamp()

    def make_id(self, data: Any, **kwargs: Any) -> str:
        """Return a hex digest of ``str(data)``, stable across runs.

        ``kwargs`` go to ``hashlib.blake2b``.
        """
        return blake2b(
            str(data).encode(), digest_size=self.__config__.hex_digit_size, **kwargs
        ).hexdigest()

    def get_port(self) -> int:
        """Return a free TCP port chosen by the operating system."""

        def _get_port() -> str:
            """Bind to a free port and return its number, retrying on ``OSError``."""
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as soc_stream:
                    soc_stream.bind(("", 0))
                    return soc_stream.getsockname()[1]
            except OSError:
                return _get_port()

        return _get_port()

    def get_ua(self, **kwargs: Any) -> str:
        """Return a random user agent for one of the default browsers.

        ``kwargs`` go to ``fake_useragent.UserAgent``.
        """
        ua = UserAgent(
            browsers=choice(self.__config__.default_browsers),
            # platforms=self.__config__.ua_platforms,
            # os=self.__config__.ua_os,
            **kwargs,
        )
        return ua.random

    def get_imp(self) -> str:
        """Return a random default browser name for curl_cffi to impersonate."""
        return choice(self.__config__.default_browsers).lower()

    def impersonate_request(self, url: str, func: str = "get") -> Response | None:
        """Send a request that impersonates a browser.

        ``func`` names the curl_cffi function to call, such as ``get`` or ``head``.
        Any failure is swallowed and returns ``None``.
        """
        try:
            return getattr(requests, func)(
                str(url),
                impersonate=self.get_imp(),
                timeout=self.__config__.request_timeout,
            )
        except Exception:  # noqa: BLE001
            return None

    @classmethod
    def __log_critical__(cls, msg: str, **kwargs) -> None:
        """Log ``msg`` at critical level, tagged with the calling class.

        ``kwargs`` are passed to the logger.
        """
        cls.__logger__.critical(f"💥 Critical: {msg} in {cls.__name__}", **kwargs)

    @classmethod
    def __log_error__(cls, msg: str, **kwargs) -> None:
        """Log ``msg`` at error level, tagged with the calling class.

        ``kwargs`` are passed to the logger.
        """
        cls.__logger__.error(f"❌ Error: {msg} in {cls.__name__}", **kwargs)

    @classmethod
    def __log_warning__(cls, msg: str, **kwargs) -> None:
        """Log ``msg`` at warning level, tagged with the calling class.

        ``kwargs`` are passed to the logger.
        """
        cls.__logger__.warning(f"⚠️ Warning: {msg} in {cls.__name__}", **kwargs)

    @classmethod
    def __log_debug__(cls, msg: str, **kwargs) -> None:
        """Log ``msg`` at debug level, tagged with the calling class.

        ``kwargs`` are passed to the logger.
        """
        cls.__logger__.debug(f"🐞 Debug: {msg} in {cls.__name__}", **kwargs)

    @classmethod
    def __log_info__(cls, msg: str, **kwargs) -> None:
        """Log ``msg`` at info level, tagged with the calling class.

        ``kwargs`` are passed to the logger.
        """
        cls.__logger__.info(f"ℹ️ Info: {msg} in {cls.__name__}", **kwargs)


class BaseUrl(AnyHttpUrl, _Base):
    """HTTP or HTTPS URL normalised to ``https`` with no leading ``www.``.

    String form, equality and hashing all use the normalised URL. Liveness and
    MIME type come from one ``HEAD`` request, sent on first use and then cached.
    """

    def __str__(self) -> str:
        """Return the normalised URL."""
        return _URL_PREFIX.sub(r"https://\1", super().__str__(), count=1)

    def __repr__(self) -> str:
        """Return the normalised URL."""
        return str(self)

    def __eq__(self, other: object) -> bool:
        """Compare normalised URLs. Anything but a ``BaseUrl`` is never equal."""
        return isinstance(other, BaseUrl) and str(self) == str(other)

    def __hash__(self) -> int:
        """Hash the normalised URL."""
        return hash(str(self))

    @cached_property
    def response(self) -> Response | None:
        """Return the cached ``HEAD`` response, or ``None`` if the request failed."""
        return self.impersonate_request(self.__str__(), func="head")

    @cached_property
    def status_code(self) -> int | None:
        """Return the response status code, or ``None`` if the request failed."""
        if self.response:
            return self.response.status_code

    @override
    @property
    def host(self) -> str:
        """Return the host with any leading ``www.`` removed."""
        return super().host.removeprefix("www.")

    def raw(self) -> str:
        """Return the normalised URL as a string."""
        return self.__str__()

    @cached_property
    def is_live(self) -> bool:
        """Return whether the URL answered with a status code below 400."""
        if self.status_code:
            return self.status_code < 400
        return False

    @cached_property
    def mime_type(self) -> MimeType | None:
        """Return the MIME type from the ``content-type`` header.

        Returns ``None`` if the URL is not live or the header is missing.
        """
        try:
            if self.is_live:  # noqa: SIM102
                if _h := self.response.headers:  # noqa: SIM102
                    if _c := _h.get("content-type", None):
                        return MimeType.from_mime_type(str(_c))
        except Exception:  # noqa: BLE001
            return None


class Factory[T](ModelFactory, BaseFactory[T]):
    """Polyfactory factory that builds a model from its field examples."""

    __model__: T
    __use_examples__ = True
    __is_base_factory__ = True

    @classmethod
    def create(cls, **kwargs) -> T:
        """Return a new factory class for ``__model__``, ignoring ``kwargs``."""
        return cls.create_factory(model=cls.__model__)


class BaseModel(_Base):
    """Base class for the package's models, adding batching to the shared helpers."""

    def __init_subclass__(cls, **kwargs: Any):
        """Record each new subclass in ``__registry__`` under its class name."""
        super().__init_subclass__(**kwargs)
        cls.__registry__[cls.__name__] = cls

    def batch(
        self,
        items: Iterable[Any],
        max_batch_size: int | None = None,
    ) -> Generator[list[Any]]:
        """Lazily yield lists of up to ``max_batch_size`` items, in order.

        ``None`` or ``0`` uses the configured default. A negative size raises
        ``ValueError`` once iteration starts.
        """
        batch_size = max_batch_size or self.__config__.max_batch_size
        if batch_size < 1:
            raise ValueError("batch_size must be at least 1")

        iterator = iter(items)
        while batch := list(islice(iterator, batch_size)):
            yield batch


def _round_floats(value: Any) -> Any:
    """Round floats to four decimals, recursing through dictionaries and lists."""
    if isinstance(value, float):
        return round(value, 4)
    if isinstance(value, dict):
        return {k: _round_floats(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_round_floats(v) for v in value]
    return value


class BaseSchema(PydanticBaseModel, BaseModel):
    """Base class for all schemas.

    JSON output rounds floats to four decimals; Python dumps keep full precision.
    """

    model_config = _CONFIG_DICT

    @model_serializer(mode="wrap", when_used="json")
    def _serialize(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        """Round the floats in JSON output."""
        return _round_floats(handler(self))

    @classmethod
    def get_factory(cls) -> Factory:
        """Return a factory class that builds this schema."""
        return type(f"Mock{cls.__name__}", (Factory,), {"__model__": cls}).create()

    @classmethod
    def mock_me(cls, **kwargs: Any) -> Self:
        """Create a mock instance of the schema class."""
        return cls.get_factory().build(**kwargs)

    def to_dict(self, **kwargs: Any) -> dict[str, Any]:
        """Convert the model to a dictionary."""
        return self.model_dump(mode="json", **kwargs)
