import sqlite3
from datetime import datetime

PRIORITIES = ["Normal", "Senior", "Emergency"]

# Lower number = served earlier
ORDER_SQL = """
    ORDER BY CASE priority
        WHEN 'Emergency' THEN 1
        WHEN 'Senior' THEN 2
        ELSE 3
    END, id
"""


class QueueManager:
    def __init__(self, db_path="linepilot.db"):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                token TEXT,
                name TEXT NOT NULL,
                priority TEXT NOT NULL DEFAULT 'Normal',
                status TEXT NOT NULL DEFAULT 'waiting',
                joined_at TEXT,
                called_at TEXT,
                completed_at TEXT
            )
        """)
        self.conn.commit()

    def add_customer(self, name, priority="Normal"):
        name = name.strip()
        if not name:
            raise ValueError("Customer name cannot be empty.")
        if priority not in PRIORITIES:
            raise ValueError("Invalid priority.")
        now = datetime.now().isoformat()
        cur = self.conn.execute(
            "INSERT INTO customers (name, priority, status, joined_at) "
            "VALUES (?, ?, 'waiting', ?)",
            (name, priority, now),
        )
        token = f"LP{cur.lastrowid:03d}"
        self.conn.execute(
            "UPDATE customers SET token = ? WHERE id = ?", (token, cur.lastrowid)
        )
        self.conn.commit()
        return {"name": name, "token": token, "priority": priority}

    def get_waiting(self):
        rows = self.conn.execute(
            "SELECT * FROM customers WHERE status = 'waiting' " + ORDER_SQL
        ).fetchall()
        return [dict(r) for r in rows]

    def get_serving(self):
        row = self.conn.execute(
            "SELECT * FROM customers WHERE status = 'serving'"
        ).fetchone()
        return dict(row) if row else None

    def call_next(self):
        if self.get_serving() is not None:
            raise RuntimeError("Counter is busy.")
        row = self.conn.execute(
            "SELECT * FROM customers WHERE status = 'waiting' " + ORDER_SQL + " LIMIT 1"
        ).fetchone()
        if row is None:
            raise RuntimeError("No customers in the queue.")
        self.conn.execute(
            "UPDATE customers SET status = 'serving', called_at = ? WHERE id = ?",
            (datetime.now().isoformat(), row["id"]),
        )
        self.conn.commit()
        return dict(row)

    def complete_service(self):
        current = self.get_serving()
        if current is None:
            raise RuntimeError("No customer is being served.")
        self.conn.execute(
            "UPDATE customers SET status = 'done', completed_at = ? WHERE id = ?",
            (datetime.now().isoformat(), current["id"]),
        )
        self.conn.commit()
        return current

    def get_stats(self):
        rows = self.conn.execute(
            "SELECT joined_at, called_at, completed_at FROM customers WHERE status = 'done'"
        ).fetchall()
        if not rows:
            return None
        waits, services = [], []
        for r in rows:
            joined = datetime.fromisoformat(r["joined_at"])
            called = datetime.fromisoformat(r["called_at"])
            done = datetime.fromisoformat(r["completed_at"])
            waits.append((called - joined).total_seconds())
            services.append((done - called).total_seconds())
        return {
            "served": len(rows),
            "avg_wait_seconds": sum(waits) / len(waits),
            "avg_service_seconds": sum(services) / len(services),
        }