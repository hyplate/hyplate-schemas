from functools import cached_property
from urllib.parse import urljoin

from .base import BaseEnv
from .types import CDNType, FileType


class CDNConfig(BaseEnv):
    """Settings that locate the CDN used to store files."""

    aws_region: str = "eu-west-2"
    dosp_region: str = "lon1"
    cdn: CDNType = CDNType.DOSP

    @cached_property
    def bucket(self) -> str:
        """Return the bucket name, which is the package name."""
        return self.package

    @cached_property
    def dosp_endpoint(self) -> str:
        """Return the DigitalOcean Spaces endpoint for the bucket."""
        return f"https://{self.bucket}.{self.dosp_region}.digitaloceanspaces.com"

    @cached_property
    def aws_endpoint(self) -> str:
        """Return the regional AWS S3 endpoint."""
        return f"https://s3.{self.aws_region}.amazonaws.com"

    @cached_property
    def endpoint(self) -> str:
        """Return the endpoint of the selected CDN."""
        return getattr(self, f"{CDNType(self.cdn).value}_endpoint".lower())

    @cached_property
    def region(self) -> str:
        """Return the region of the selected CDN."""
        return getattr(self, f"{CDNType(self.cdn).value}_region".lower())

    @cached_property
    def files_store(self) -> str:
        """Return the base URL under which files are stored."""
        return urljoin(self.endpoint, f"{self.package}/files".lower())

    def get_store(self, file_type: FileType | str) -> str:
        """Return the store URL for ``file_type``.

        Raises ``ValueError`` if ``file_type`` is not a valid ``FileType``.
        """
        if self.files_store:
            return f"{self.files_store}/{f'{FileType(file_type).value}'.lower()}"


class BaseDatabaseConfig(BaseEnv):
    """Settings for how long database items are kept."""

    # Database Config
    item_ttl_hours: int = 6
    item_ttl_days: int = 8
    item_ttl_months: int = 1
    item_ttl_years: int = 5
