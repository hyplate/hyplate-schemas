from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any

from .base import BaseModel


class BaseAbstractFactory[T](BaseModel, ABC):
    """Interface for factories that create items of type ``T``."""

    @classmethod
    @abstractmethod
    def create_item(cls, **kwargs: Any) -> Callable[..., type[T]]:
        """Return a callable that creates an item."""
        raise NotImplementedError

    @abstractmethod
    def create(self, **kwargs: Any) -> type[T]:
        """Create and return an item."""
        raise NotImplementedError
