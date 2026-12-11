import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(os.getenv('REFUND_DB', Path(__file__).parent / 'campus.db'))
SCHEMA_PATH = Path(__file__).parent / 'schema.sql'

@contextmanager
def get_conn():
  conn = sqlite3.connect(DB_PATH)
  conn.row_factory = sqlite3.Row

  try:
    yield conn
  except Exception:
    conn.rollback()
    raise
  else:
    conn.commit()
  finally:
      conn.close()
      
def init_db():
  with get_conn() as conn:
    conn.executescript(SCHEMA_PATH.read_text())