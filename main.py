"""QueueWise entry point. The main window."""
import sys

from database.db_connection import Database, DatabaseError
from database.schema import initialize_database


def main() -> int:
    try:
        import numpy  # noqa: F401
        import pandas  # noqa: F401
        import tkinter  # noqa: F401
    except ImportError as error:
        print(f"Missing dependency: {error}")
        return 1

    database = Database()
    try:
        initialize_database(database)
    except DatabaseError as error:
        print(f"Database error: {error}")
        return 1

    from services.queue_service import QueueService
    from ui.app import QueueWiseApp

    QueueWiseApp(QueueService(database)).mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
