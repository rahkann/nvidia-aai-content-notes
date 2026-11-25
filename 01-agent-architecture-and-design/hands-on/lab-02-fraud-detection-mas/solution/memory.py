"""
Lab 02 — Short-Term & Long-Term Memory Store (Entity + Episodic Memory)
Covers Objective 1.4 (Memory Management) & Feedback Integration Loop.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any


class FraudMemoryStore:
    """SQLite-backed Long-Term Entity & Episodic Memory (externalized from agent RAM)."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.conn = sqlite3.connect(str(db_path))
        self._init_schema()
        self._seed_entity_profiles()

    def _init_schema(self) -> None:
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS entity_profiles (
                user_id TEXT PRIMARY KEY,
                avg_amount_usd REAL,
                std_amount_usd REAL,
                home_country TEXT,
                typical_velocity_10m INTEGER,
                customer_tier TEXT
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS episodic_feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tx_id TEXT,
                user_id TEXT,
                agent_decision TEXT,
                analyst_override TEXT,
                lesson TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self.conn.commit()

    def _seed_entity_profiles(self) -> None:
        profiles = [
            ("USR-101", 85.0, 25.0, "US", 1, "VIP"),
            ("USR-202", 45.0, 15.0, "US", 1, "STANDARD"),
        ]
        self.conn.executemany(
            """
            INSERT OR IGNORE INTO entity_profiles
            (user_id, avg_amount_usd, std_amount_usd, home_country, typical_velocity_10m, customer_tier)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            profiles,
        )
        self.conn.commit()

    def get_entity_profile(self, user_id: str) -> dict[str, Any]:
        row = self.conn.execute(
            "SELECT user_id, avg_amount_usd, std_amount_usd, home_country, typical_velocity_10m, customer_tier "
            "FROM entity_profiles WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        if not row:
            return {
                "user_id": user_id,
                "avg_amount_usd": 100.0,
                "std_amount_usd": 50.0,
                "home_country": "US",
                "typical_velocity_10m": 1,
                "customer_tier": "STANDARD",
            }
        return {
            "user_id": row[0],
            "avg_amount_usd": row[1],
            "std_amount_usd": row[2],
            "home_country": row[3],
            "typical_velocity_10m": row[4],
            "customer_tier": row[5],
        }

    def get_recent_lessons(self, user_id: str, limit: int = 3) -> list[dict[str, Any]]:
        """Retrieve user-scoped episodic memory (enforces tenant/user isolation — Obj 1.4)."""
        rows = self.conn.execute(
            "SELECT tx_id, agent_decision, analyst_override, lesson "
            "FROM episodic_feedback WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        return [
            {
                "tx_id": r[0],
                "agent_decision": r[1],
                "analyst_override": r[2],
                "lesson": r[3],
            }
            for r in rows
        ]

    def record_feedback(
        self, tx_id: str, user_id: str, agent_decision: str, analyst_override: str, lesson: str
    ) -> None:
        self.conn.execute(
            "INSERT INTO episodic_feedback (tx_id, user_id, agent_decision, analyst_override, lesson) "
            "VALUES (?, ?, ?, ?, ?)",
            (tx_id, user_id, agent_decision, analyst_override, lesson),
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()
