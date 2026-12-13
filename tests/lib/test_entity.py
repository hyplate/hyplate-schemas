import re
from typing import Any
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from hyplate_schemas.core import EntityType
from hyplate_schemas.lib.entity import BaseEntitySchema, EntityFieldID
from hyplate_schemas.lib.entity.org import OrganizationEntity
from hyplate_schemas.lib.entity.person import PersonEntity


@pytest.fixture
def entity_data() -> dict[str, Any]:
    return {
        "ent_text": "Ada Lovelace",
        "ent_id": "entity_1",
        "ent_wiki_id": "Q7259",
        "ent_instance": [{"ent_text": "Ada", "ent_wiki_id": "Q7259"}],
        "ent_subtype": "mathematician",
    }


@pytest.fixture
def person(entity_data: dict[str, Any]) -> PersonEntity:
    return PersonEntity(**entity_data, firstname="Ada", lastname="Lovelace")


@pytest.fixture
def organization(entity_data: dict[str, Any]) -> OrganizationEntity:
    return OrganizationEntity(**entity_data, org_name="Analytical Engines")


class TestMocks:
    @pytest.mark.parametrize(
        "cls",
        [EntityFieldID, BaseEntitySchema, PersonEntity, OrganizationEntity],
        ids=lambda cls: cls.__name__,
    )
    def test_mock_me(self, cls, mock_requests: MagicMock):
        for _ in range(5):
            assert isinstance(cls.mock_me(), cls)
        mock_requests.head.assert_not_called()
        mock_requests.get.assert_not_called()

    @pytest.mark.parametrize(
        "cls", [PersonEntity, OrganizationEntity], ids=lambda cls: cls.__name__
    )
    def test_mocked_entity_survives_a_round_trip(self, cls):
        mocked = cls.mock_me()
        assert cls(**mocked.to_dict()).to_dict() == mocked.to_dict()


class TestEntityFieldID:
    def test_wiki_id_is_optional(self):
        assert EntityFieldID(ent_text="Ada").ent_wiki_id is None

    def test_requires_text(self):
        with pytest.raises(ValidationError) as error:
            EntityFieldID()
        assert error.value.errors()[0]["loc"] == ("ent_text",)


class TestBaseEntity:
    @pytest.mark.parametrize(
        "field", ["ent_id", "ent_wiki_id", "ent_instance", "ent_subtype"]
    )
    def test_required_fields(self, entity_data: dict[str, Any], field: str):
        del entity_data[field]
        with pytest.raises(ValidationError) as error:
            PersonEntity(**entity_data, firstname="Ada", lastname="Lovelace")
        assert error.value.errors()[0]["loc"] == (field,)

    def test_type_and_label_are_required_on_the_base_class(
        self, entity_data: dict[str, Any]
    ):
        with pytest.raises(ValidationError) as error:
            BaseEntitySchema(**entity_data)
        missing = {issue["loc"][0] for issue in error.value.errors()}
        assert missing == {"ent_type", "ent_label"}

    def test_instances_are_parsed(self, person: PersonEntity):
        assert isinstance(person.ent_instance[0], EntityFieldID)

    def test_meta_id_format(self, person: PersonEntity):
        assert re.fullmatch(r"ent_[0-9a-f]{16}", person.meta_id)

    def test_meta_id_comes_from_the_wiki_id(self, entity_data: dict[str, Any]):
        first = PersonEntity(**entity_data, firstname="Ada", lastname="Lovelace")
        renamed = PersonEntity(
            **{**entity_data, "ent_text": "Countess of Lovelace"},
            firstname="Augusta",
            lastname="King",
        )
        other = PersonEntity(
            **{**entity_data, "ent_wiki_id": "Q1"},
            firstname="Ada",
            lastname="Lovelace",
        )
        assert first.meta_id == renamed.meta_id
        assert first.meta_id != other.meta_id

    def test_people_and_organizations_share_an_id_space(
        self, person: PersonEntity, organization: OrganizationEntity
    ):
        assert person.meta_id == organization.meta_id

    def test_to_dict_includes_the_meta_id(self, person: PersonEntity):
        assert person.to_dict()["meta_id"] == person.meta_id


class TestPerson:
    def test_defaults(self, person: PersonEntity):
        assert person.ent_type == EntityType.PERSON.value
        assert person.ent_label == "person"
        assert person.middlename is None
        assert person.education is None

    @pytest.mark.parametrize("field", ["firstname", "lastname"])
    def test_required_fields(self, entity_data: dict[str, Any], field: str):
        names = {"firstname": "Ada", "lastname": "Lovelace"}
        del names[field]
        with pytest.raises(ValidationError) as error:
            PersonEntity(**entity_data, **names)
        assert error.value.errors()[0]["loc"] == (field,)

    @pytest.mark.parametrize("gender", ["male", "female", "other"])
    def test_accepts_known_genders(self, person: PersonEntity, gender: str):
        assert PersonEntity(**{**person.to_dict(), "gender": gender}).gender == gender

    def test_rejects_an_unknown_gender(self, person: PersonEntity):
        with pytest.raises(ValidationError) as error:
            PersonEntity(**{**person.to_dict(), "gender": "unknown"})
        assert error.value.errors()[0]["loc"] == ("gender",)

    def test_dates_are_rounded_in_json_only(self, person: PersonEntity):
        dated = PersonEntity(**{**person.to_dict(), "dob": 631152000.123456})
        assert dated.dob == 631152000.123456
        assert dated.to_dict()["dob"] == 631152000.1235


class TestOrganization:
    def test_defaults(self, organization: OrganizationEntity):
        assert organization.ent_type == EntityType.ORGANIZATION.value
        assert organization.ent_label == "organization"
        assert organization.org_type is None
        assert organization.founders is None

    def test_requires_a_name(self, entity_data: dict[str, Any]):
        with pytest.raises(ValidationError) as error:
            OrganizationEntity(**entity_data)
        assert error.value.errors()[0]["loc"] == ("org_name",)

    def test_rejects_an_unknown_org_type(self, organization: OrganizationEntity):
        with pytest.raises(ValidationError) as error:
            OrganizationEntity(**{**organization.to_dict(), "org_type": "guild"})
        assert error.value.errors()[0]["loc"] == ("org_type",)

    @pytest.mark.parametrize("field", ["founders", "parents", "children"])
    def test_related_entities_are_parsed(
        self, organization: OrganizationEntity, field: str
    ):
        data = {**organization.to_dict(), field: [{"ent_text": "Ada"}]}
        related = getattr(OrganizationEntity(**data), field)
        assert isinstance(related[0], EntityFieldID)
