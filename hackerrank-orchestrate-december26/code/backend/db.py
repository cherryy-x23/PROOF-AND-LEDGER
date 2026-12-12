"""Read-only SQLite connection management for all eight challenge databases."""

from contextlib import contextmanager
import sqlite3
from typing import Dict, Iterator

from .config import DB_FILES


class DatabaseManager:
    """Provides read-only access and health verification across all 8 SQLite DBs."""

    def __init__(self, db_paths: Dict[str, object] | None = None) -> None:
        self.db_paths = {k: str(v) for k, v in (db_paths or DB_FILES).items()}

    def get_path(self, db_name: str) -> str:
        if db_name not in self.db_paths:
            raise KeyError(f"Unknown database '{db_name}'. Expected one of: {sorted(self.db_paths)}")
        return self.db_paths[db_name]

    @contextmanager
    def connect(self, db_name: str) -> Iterator[sqlite3.Connection]:
        """Open a read-only SQLite connection with Row factory."""
        path = self.get_path(db_name)
        uri = f"file:{path}?mode=ro"
        conn = sqlite3.connect(uri, uri=True)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def verify_all(self) -> Dict[str, Dict[str, object]]:
        """Verify all 8 SQLite databases are readable and return table row counts."""
        status: Dict[str, Dict[str, object]] = {}
        for db_name in sorted(self.db_paths):
            with self.connect(db_name) as conn:
                tables = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
                table_counts = {}
                for row in tables:
                    tname = row["name"]
                    cnt = conn.execute(f'SELECT COUNT(*) FROM "{tname}"').fetchone()[0]
                    table_counts[tname] = cnt
                status[db_name] = {
                    "connected": True,
                    "path": self.db_paths[db_name],
                    "tables": table_counts,
                }
        return status
