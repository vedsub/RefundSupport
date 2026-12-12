import pytest
from refund_agent import db
from scripts.seed_db import seed
@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
  monkeypatch.setattr(db, 'DB_PATH', tmp_path / 'test.db')
  seed()