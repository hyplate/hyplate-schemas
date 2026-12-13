import importlib

import pytest

import hyplate_schemas
from hyplate_schemas.core import PACKAGE, BaseEnv

MODULES = [
    "hyplate_schemas",
    "hyplate_schemas.core",
    "hyplate_schemas.lib.article",
    "hyplate_schemas.lib.entity",
    "hyplate_schemas.lib.file",
    "hyplate_schemas.lib.source",
]


@pytest.mark.parametrize("name", MODULES)
def test_every_exported_name_exists(name: str):
    module = importlib.import_module(name)
    missing = [item for item in module.__all__ if not hasattr(module, item)]
    assert missing == []


def test_top_level_package_exports_all_of_core():
    core = importlib.import_module("hyplate_schemas.core")
    assert set(core.__all__) <= set(hyplate_schemas.__all__)


def test_package_name_matches_the_settings_default():
    assert PACKAGE == "hyplate"
    assert BaseEnv.model_fields["package"].default == PACKAGE
