import re
from typing import ClassVar
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from hyplate_schemas.core import ItemSchema, ItemType


@pytest.fixture
def podcast_schema(isolated_registry) -> type[ItemSchema]:
    """A minimal item schema, kept out of the shared registries."""

    class Podcast(ItemSchema):
        __item_type__: ClassVar[ItemType] = ItemType.PODCAST

    return Podcast


@pytest.fixture
def episode(podcast_schema: type[ItemSchema]) -> ItemSchema:
    return podcast_schema(
        meta_url="http://www.example.com/ep/1",
        meta_canonical="http://www.example.com/ep/1",
        meta_title="Episode 1",
        meta_published=1714732800.0,
    )


def test_fields(episode: ItemSchema):
    assert str(episode.meta_url) == "https://example.com/ep/1"
    assert episode.meta_language == "en"
    assert episode.meta_title == "Episode 1"


def test_requires_its_fields(podcast_schema: type[ItemSchema]):
    with pytest.raises(ValidationError) as error:
        podcast_schema(meta_url="https://example.com")
    missing = {issue["loc"][0] for issue in error.value.errors()}
    assert missing == {"meta_canonical", "meta_title", "meta_published"}


def test_item_type(episode: ItemSchema):
    assert episode.item_type == ItemType.PODCAST
    assert episode.to_dict()["item_type"] == "podcast"


def test_has_no_collection(episode: ItemSchema):
    assert not hasattr(episode, "collection")
    assert "collection" not in episode.to_dict()


def test_meta_id_format(episode: ItemSchema):
    assert re.fullmatch(r"pod_[0-9a-f]{16}", episode.meta_id)


def test_meta_id_comes_from_the_canonical_url(
    podcast_schema: type[ItemSchema], episode: ItemSchema
):
    same = podcast_schema(
        meta_url="https://example.com/somewhere-else",
        meta_canonical="https://example.com/ep/1",
        meta_title="Another title",
        meta_published=1714732800.0,
    )
    other = podcast_schema(
        meta_url="https://example.com/ep/1",
        meta_canonical="https://example.com/ep/2",
        meta_title="Episode 1",
        meta_published=1714732800.0,
    )
    assert same.meta_id == episode.meta_id
    assert other.meta_id != episode.meta_id


def test_to_dict(episode: ItemSchema):
    data = episode.to_dict()
    assert data == {
        "meta_url": "https://example.com/ep/1",
        "meta_canonical": "https://example.com/ep/1",
        "meta_title": "Episode 1",
        "meta_published": 1714732800.0,
        "meta_language": "en",
        "item_type": "podcast",
        "meta_id": episode.meta_id,
    }
    assert list(data) == [
        "meta_url",
        "meta_canonical",
        "meta_title",
        "meta_published",
        "meta_language",
        "item_type",
        "meta_id",
    ]


def test_round_trip(podcast_schema: type[ItemSchema], episode: ItemSchema):
    assert podcast_schema(**episode.to_dict()).to_dict() == episode.to_dict()


def test_subclass_is_registered_by_class_name(podcast_schema: type[ItemSchema]):
    assert ItemSchema.__schema_registry__["Podcast"] is podcast_schema
    assert ItemType.PODCAST not in ItemSchema.__schema_registry__


@pytest.mark.usefixtures("isolated_registry")
def test_subclass_without_an_item_type_is_rejected():
    with pytest.raises(ValueError, match="__item_type__"):

        class Untyped(ItemSchema):
            pass


def test_mock_me(podcast_schema: type[ItemSchema], mock_requests: MagicMock):
    episode = podcast_schema.mock_me()
    assert isinstance(episode, podcast_schema)
    assert episode.meta_id.startswith("pod_")
    mock_requests.head.assert_not_called()
