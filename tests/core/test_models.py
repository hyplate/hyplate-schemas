import pytest

from hyplate_schemas.core import BaseAbstractFactory


@pytest.mark.usefixtures("isolated_registry")
class TestBaseAbstractFactory:
    def test_cannot_be_built_without_its_methods(self):
        class Incomplete(BaseAbstractFactory[str]):
            pass

        with pytest.raises(TypeError, match="abstract"):
            Incomplete()

    def test_subclass_with_its_methods(self):
        class Complete(BaseAbstractFactory[str]):
            @classmethod
            def create_item(cls, **kwargs):
                return str

            def create(self, **kwargs):
                return str

        assert Complete.create_item() is str
        assert Complete().create() is str

    def test_subclass_gets_the_shared_helpers(self):
        class Complete(BaseAbstractFactory[str]):
            @classmethod
            def create_item(cls, **kwargs):
                return str

            def create(self, **kwargs):
                return str

        assert list(Complete().batch([1, 2, 3], 2)) == [[1, 2], [3]]
