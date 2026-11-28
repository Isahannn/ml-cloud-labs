import pytest


@pytest.fixture
def implementation():
    from lab import student

    return student
