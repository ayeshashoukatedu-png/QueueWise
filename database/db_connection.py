"""Opens SQLite connections and manages transactions."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "queuewise.db"


class DatabaseError(Exception):
    """Raised for any database failure, so the UI catches one type."""


class Database:
    def __init__(self, path=DEFAULT_PATH):
        self.path = Path(path)

    @contextmanager
    def transaction(self):
        """All statements succeed together, or none of them are saved."""
        connection = None
        try:
            connection = sqlite3.connect(self.path, isolation_level=None)
            connection.row_factory = sqlite3.Row  # access columns by name
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("BEGIN IMMEDIATE")  # take the write lock now
            yield connection
            connection.execute("COMMIT")
        except sqlite3.Error as error:
            self._rollback(connection)
            raise DatabaseError(str(error)) from error
        except Exception:
            self._rollback(connection)
            raise
        finally:
            if connection is not None:
                connection.close()

    @staticmethod
    def _rollback(connection):
        if connection is not None and connection.in_transaction:
            connection.execute("ROLLBACK")
