import csv
import sqlite3
from pathlib import Path


class SearchDB:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        cursor = self.conn.cursor()

        # Documents table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY,
                filename TEXT NOT NULL,
                path TEXT NOT NULL,
                type TEXT NOT NULL,
                size INTEGER,
                content TEXT,
                indexed_at TEXT
            )
        """)

        # FTS5
        cursor.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS search_index USING fts5(
                filename,
                content,
                content='documents',
                content_rowid='id'
            )
        """)

        self.conn.commit()

    def import_csv(self, csv_path: Path) -> None:
        print(f">> Importing {csv_path} to database...")
        cursor = self.conn.cursor()
        count = 0

        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Insert document
                cursor.execute(
                    """
                    INSERT INTO documents (id, filename, path, type, size, content, indexed_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        row["id"],
                        row["filename"],
                        row["path"],
                        row["type"],
                        row["size"],
                        row["content"],
                        row["indexed_at"],
                    ),
                )

                # Insert into FTS5 index
                cursor.execute(
                    """
                    INSERT INTO search_index (rowid, filename, content) VALUES (?, ?, ?)
                """,
                    (row["id"], row["filename"], row["content"]),
                )

                count += 1

        self.conn.commit()
        print(f">> Imported rows: {count}")

    def search(self, query: str) -> list[sqlite3.Row]:
        cursor = self.conn.cursor()
        sql = """
            SELECT d.id, d.filename, d.path, d.type, d.size,
                   snippet(search_index, 1, '>>>', '<<<', '...', 32) AS snippet
            FROM search_index s
            JOIN documents d ON s.rowid = d.id
            WHERE search_index MATCH ?
            ORDER BY rank
        """
        try:
            cursor.execute(sql, (query,))
            return cursor.fetchall()
        except sqlite3.OperationalError as e:
            print(f"   [ERROR] Search error: {e}")
            return []

    def export_db_to_csv(self, export_path: Path) -> None:
        export_path.parent.mkdir(parents=True, exist_ok=True)
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id, filename, path, type, size, indexed_at FROM documents"
        )
        rows = cursor.fetchall()

        if not rows:
            print("   [WARNING] Nothing to export.")
            return

        with open(export_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(rows[0].keys())
            writer.writerows(rows)
        print(f">> Exported database to CSV: {export_path}")

    def get_stats(self) -> dict:
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM documents")
        total = cursor.fetchone()[0]
        cursor.execute("SELECT type, COUNT(*) FROM documents GROUP BY type")
        by_type = {row[0]: row[1] for row in cursor.fetchall()}
        return {"total": total, "by_type": by_type}

    def close(self) -> None:
        self.conn.close()
