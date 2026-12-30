import pytest
from database import init_db

@pytest.fixture
def db_path(tmp_path):
    path = str(tmp_path / "isolated_test.db")
    init_db(path, seed=False)
    return path
