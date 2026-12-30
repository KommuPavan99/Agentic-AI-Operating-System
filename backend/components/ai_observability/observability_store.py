
import json
import sqlite3
from pathlib import Path
from threading import Lock
from datetime import datetime, timezone


class ObservabilityStore:

    def __init__(self, db_path=None):

        project_root = Path(__file__).resolve().parents[3]
        data_directory = project_root / "data"
        data_directory.mkdir(parents=True, exist_ok=True)

        self.db_path = Path(db_path) if db_path else (
            data_directory / "observability.db"
        )

        self.lock = Lock()
        self.initialize_database()

    def _connect(self):
        connection = sqlite3.connect(
            str(self.db_path),
            timeout=30
        )
        connection.row_factory = sqlite3.Row
        return connection

    def initialize_database(self):

        with self.lock:
            with self._connect() as connection:

                connection.execute("PRAGMA journal_mode=WAL")

                connection.execute("""
                    CREATE TABLE IF NOT EXISTS observability_events (
                        event_id TEXT PRIMARY KEY,
                        event_type TEXT NOT NULL,
                        component TEXT NOT NULL,
                        message TEXT NOT NULL,
                        severity TEXT NOT NULL,
                        trace_id TEXT,
                        metadata TEXT,
                        timestamp TEXT NOT NULL
                    )
                """)

                connection.execute("""
                    CREATE TABLE IF NOT EXISTS observability_traces (
                        trace_id TEXT PRIMARY KEY,
                        operation TEXT NOT NULL,
                        component TEXT NOT NULL,
                        status TEXT NOT NULL,
                        input_summary TEXT,
                        output_summary TEXT,
                        duration_ms REAL,
                        metadata TEXT,
                        started_at TEXT NOT NULL,
                        completed_at TEXT
                    )
                """)

                connection.execute("""
                    CREATE TABLE IF NOT EXISTS observability_errors (
                        error_id TEXT PRIMARY KEY,
                        trace_id TEXT,
                        component TEXT NOT NULL,
                        error_type TEXT NOT NULL,
                        message TEXT NOT NULL,
                        severity TEXT NOT NULL,
                        metadata TEXT,
                        timestamp TEXT NOT NULL
                    )
                """)

                connection.execute("""
                    CREATE TABLE IF NOT EXISTS quality_evaluations (
                        evaluation_id TEXT PRIMARY KEY,
                        score REAL NOT NULL,
                        rating TEXT NOT NULL,
                        execution_success INTEGER NOT NULL,
                        response_available INTEGER NOT NULL,
                        retrieval_source_count INTEGER NOT NULL,
                        indicators TEXT,
                        suggestions TEXT,
                        evaluated_at TEXT NOT NULL
                    )
                """)

                connection.commit()

    @staticmethod
    def _json(value):
        return json.dumps(value or {}, default=str)

    @staticmethod
    def _decode(row, json_fields=()):
        if row is None:
            return None

        result = dict(row)

        for field in json_fields:
            if result.get(field):
                try:
                    result[field] = json.loads(result[field])
                except (ValueError, TypeError):
                    result[field] = {}

        return result

    def insert_event(self, event):

        with self.lock:
            with self._connect() as connection:
                connection.execute("""
                    INSERT INTO observability_events
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    event["event_id"],
                    event["event_type"],
                    event["component"],
                    event["message"],
                    event["severity"],
                    event.get("trace_id"),
                    self._json(event.get("metadata")),
                    event["timestamp"]
                ))
                connection.commit()

        return event

    def get_events(self, limit=100, component=None):

        query = "SELECT * FROM observability_events"
        params = []

        if component:
            query += " WHERE component = ?"
            params.append(component)

        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(max(1, min(limit, 1000)))

        with self.lock:
            with self._connect() as connection:
                rows = connection.execute(query, params).fetchall()

        return [
            self._decode(row, ("metadata",))
            for row in rows
        ]

    def insert_trace(self, trace):

        with self.lock:
            with self._connect() as connection:
                connection.execute("""
                    INSERT INTO observability_traces
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    trace["trace_id"],
                    trace["operation"],
                    trace["component"],
                    trace["status"],
                    trace.get("input_summary"),
                    trace.get("output_summary"),
                    trace.get("duration_ms"),
                    self._json(trace.get("metadata")),
                    trace["started_at"],
                    trace.get("completed_at")
                ))
                connection.commit()

        return trace

    def update_trace(self, trace_id, updates):

        allowed_fields = {
            "status",
            "output_summary",
            "duration_ms",
            "metadata",
            "completed_at"
        }

        updates = {
            key: value
            for key, value in updates.items()
            if key in allowed_fields
        }

        if not updates:
            return self.get_trace(trace_id)

        if "metadata" in updates:
            updates["metadata"] = self._json(updates["metadata"])

        assignments = ", ".join(
            f"{key} = ?" for key in updates
        )

        values = list(updates.values()) + [trace_id]

        with self.lock:
            with self._connect() as connection:
                connection.execute(
                    f"UPDATE observability_traces SET {assignments} WHERE trace_id = ?",
                    values
                )
                connection.commit()

        return self.get_trace(trace_id)

    def get_trace(self, trace_id):

        with self.lock:
            with self._connect() as connection:
                row = connection.execute("""
                    SELECT * FROM observability_traces
                    WHERE trace_id = ?
                """, (trace_id,)).fetchone()

        return self._decode(row, ("metadata",))

    def get_traces(self, limit=100):

        with self.lock:
            with self._connect() as connection:
                rows = connection.execute("""
                    SELECT * FROM observability_traces
                    ORDER BY started_at DESC
                    LIMIT ?
                """, (max(1, min(limit, 1000)),)).fetchall()

        return [
            self._decode(row, ("metadata",))
            for row in rows
        ]

    def insert_error(self, error):

        with self.lock:
            with self._connect() as connection:
                connection.execute("""
                    INSERT INTO observability_errors
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    error["error_id"],
                    error.get("trace_id"),
                    error["component"],
                    error["error_type"],
                    error["message"],
                    error["severity"],
                    self._json(error.get("metadata")),
                    error["timestamp"]
                ))
                connection.commit()

        return error

    def get_errors(self, limit=100):

        with self.lock:
            with self._connect() as connection:
                rows = connection.execute("""
                    SELECT * FROM observability_errors
                    ORDER BY timestamp DESC
                    LIMIT ?
                """, (max(1, min(limit, 1000)),)).fetchall()

        return [
            self._decode(row, ("metadata",))
            for row in rows
        ]

    def insert_quality_evaluation(self, evaluation):

        with self.lock:
            with self._connect() as connection:
                connection.execute("""
                    INSERT INTO quality_evaluations
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    evaluation["evaluation_id"],
                    evaluation["score"],
                    evaluation["rating"],
                    int(evaluation["execution_success"]),
                    int(evaluation["response_available"]),
                    evaluation["retrieval_source_count"],
                    self._json(evaluation["indicators"]),
                    self._json(evaluation["suggestions"]),
                    evaluation["evaluated_at"]
                ))
                connection.commit()

        return evaluation

    def get_quality_count(self):

        with self.lock:
            with self._connect() as connection:
                result = connection.execute("""
                    SELECT COUNT(*) AS total
                    FROM quality_evaluations
                """).fetchone()

        return result["total"]

    def get_counts(self):

        tables = {
            "events": "observability_events",
            "traces": "observability_traces",
            "errors": "observability_errors"
        }

        counts = {}

        with self.lock:
            with self._connect() as connection:
                for key, table in tables.items():
                    result = connection.execute(
                        f"SELECT COUNT(*) AS total FROM {table}"
                    ).fetchone()

                    counts[key] = result["total"]

        return counts

    def health_check(self):

        with self._connect() as connection:
            connection.execute("SELECT 1").fetchone()

        return True
