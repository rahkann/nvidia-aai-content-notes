"""
Lab 02 (STARTER) — SQLite Long-Term Entity & Episodic Memory
Complete TODOs in `get_recent_lessons` and `record_feedback`.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


class FraudMemoryStore:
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
        """
        TODO (Objective 1.4):
        Query `episodic_feedback` strictly scoped to `WHERE user_id = ?`
        ordered by `id DESC LIMIT ?`.
        Return a list of dicts with keys:
        `tx_id`, `agent_decision`, `analyst_override`, `lesson`.
        """
        raise NotImplementedError("Implement get_recent_lessons")

    def record_feedback(
        self, tx_id: str, user_id: str, agent_decision: str, analyst_override: str, lesson: str
    ) -> None:
        """
        TODO (Objective 1.4):
        Insert a new row into `episodic_feedback` and commit.
        """
        raise NotImplementedError("Implement record_feedback")

    def close(self) -> None:
        self.conn.close()
