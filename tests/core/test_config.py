from pathlib import Path

import pytest
from pydantic import ValidationError

from hyplate_schemas.core import (
    PACKAGE,
    BaseDatabaseConfig,
    BaseEnv,
    CDNConfig,
    FileType,
)


@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Run without the developer's own environment variables or .env file."""
    for name in ("PACKAGE", "CDN", "AWS_REGION", "DOSP_REGION", "ITEM_TTL_HOURS"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)
    return tmp_path


class TestBaseEnv:
    def test_defaults(self):
        env = BaseEnv()
        assert env.package == PACKAGE
        assert env.github_organization == "hyplate"

    def test_environment_overrides_defaults(self, monkeypatch: pytest.MonkeyPatch):
        monkeypatch.setenv("PACKAGE", "acme")
        assert BaseEnv().package == "acme"

    def test_names_ignore_case(self, monkeypatch: pytest.MonkeyPatch):
        monkeypatch.setenv("package", "acme")
        assert BaseEnv().package == "acme"

    def test_env_file_is_read_and_unknown_keys_are_ignored(self, clean_env: Path):
        (clean_env / ".env").write_text("PACKAGE=fromfile\nSOME_OTHER_KEY=abc\n")
        assert BaseEnv().package == "fromfile"


class TestCDNConfig:
    def test_defaults_to_digitalocean(self):
        config = CDNConfig()
        assert config.cdn == "dosp"
        assert config.bucket == PACKAGE
        assert config.region == "lon1"
        assert config.endpoint == "https://hyplate.lon1.digitaloceanspaces.com"
        assert config.files_store == f"{config.endpoint}/hyplate/files"

    def test_aws(self):
        config = CDNConfig(cdn="aws")
        assert config.region == "eu-west-2"
        assert config.endpoint == "https://s3.eu-west-2.amazonaws.com"
        assert config.files_store == f"{config.endpoint}/hyplate/files"

    def test_package_names_the_bucket_and_store(self, monkeypatch: pytest.MonkeyPatch):
        monkeypatch.setenv("PACKAGE", "acme")
        config = CDNConfig()
        assert config.bucket == "acme"
        assert config.files_store == f"{config.endpoint}/acme/files"

    def test_rejects_an_unknown_provider(self):
        with pytest.raises(ValidationError):
            CDNConfig(cdn="gcp")

    @pytest.mark.parametrize("file_type", [FileType.AUDIO, "aud"])
    def test_get_store(self, file_type: FileType | str):
        config = CDNConfig()
        assert config.get_store(file_type) == f"{config.files_store}/aud"

    def test_get_store_rejects_the_long_name(self):
        with pytest.raises(ValueError, match="not a valid FileType"):
            CDNConfig().get_store("audio")

    def test_get_store_rejects_an_unknown_file_type(self):
        with pytest.raises(ValueError, match="not a valid FileType"):
            CDNConfig().get_store("spreadsheet")


class TestBaseDatabaseConfig:
    def test_defaults(self):
        config = BaseDatabaseConfig()
        assert (
            config.item_ttl_hours,
            config.item_ttl_days,
            config.item_ttl_months,
            config.item_ttl_years,
        ) == (6, 8, 1, 5)

    def test_environment_overrides_defaults(self, monkeypatch: pytest.MonkeyPatch):
        monkeypatch.setenv("ITEM_TTL_HOURS", "12")
        assert BaseDatabaseConfig().item_ttl_hours == 12
