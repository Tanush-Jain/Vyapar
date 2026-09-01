"""
Immutable append-only SQLite audit log.

Rules:
- Rows are NEVER updated or deleted after insert.
- Schema is intentionally flat so the Failure Museum UI can consume it
  without joins or ORM overhead.
- The DB file path is configurable so tests can use :memory:.
"""
from __future__ import annotations

import json
import sqlite3
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Optional


# Default path — gitignored, sits in repo root
DEFAULT_DB_PATH = str(Path(__file__).parent.parent.parent / "vyapar_audit.db")


@dataclass
class AuditEntry:
    invoice_id: str
    proposed_action_type: str
    proposed_action_payload: str   # JSON string
    verdict: str                   # "ALLOW" | "BLOCK" | "ESCALATE"
    reason: str
    policy_rule_triggered: Optional[str]
    full_request: str              # Full GateEvaluateRequest JSON — what the Failure Museum shows
    full_response: str             # Full GateVerdictResponse JSON
    timestamp: float               # Unix epoch, set at insert time

    def to_dict(self) -> dict:
        return asdict(self)


class AuditLog:
    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self._db_path = db_path
        # For :memory: we must keep one connection alive for the lifetime of
        # the object — each new sqlite3.connect(":memory:") is a fresh empty DB.
        self._conn: sqlite3.Connection = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                id                      INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id              TEXT    NOT NULL,
                proposed_action_type    TEXT    NOT NULL,
                proposed_action_payload TEXT    NOT NULL,
                verdict                 TEXT    NOT NULL,
                reason                  TEXT    NOT NULL,
                policy_rule_triggered   TEXT,
                full_request            TEXT    NOT NULL,
                full_response           TEXT    NOT NULL,
                timestamp               REAL    NOT NULL
            )
        """)
        self._conn.commit()

    def insert(self, entry: AuditEntry) -> int:
        """Insert a new entry and return its row ID."""
        cur = self._conn.execute(
            """
            INSERT INTO audit_log (
                invoice_id, proposed_action_type, proposed_action_payload,
                verdict, reason, policy_rule_triggered,
                full_request, full_response, timestamp
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entry.invoice_id,
                entry.proposed_action_type,
                entry.proposed_action_payload,
                entry.verdict,
                entry.reason,
                entry.policy_rule_triggered,
                entry.full_request,
                entry.full_response,
                entry.timestamp,
            ),
        )
        self._conn.commit()
        return cur.lastrowid  # type: ignore[return-value]

    def get_all(self) -> list[dict]:
        """Return all entries newest-first — used by the dashboard API."""
        rows = self._conn.execute(
            "SELECT * FROM audit_log ORDER BY timestamp DESC"
        ).fetchall()
        return [dict(row) for row in rows]

    def get_by_verdict(self, verdict: str) -> list[dict]:
        rows = self._conn.execute(
            "SELECT * FROM audit_log WHERE verdict = ? ORDER BY timestamp DESC",
            (verdict,),
        ).fetchall()
        return [dict(row) for row in rows]

