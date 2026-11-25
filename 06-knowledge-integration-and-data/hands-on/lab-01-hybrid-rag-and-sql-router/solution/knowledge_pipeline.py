"""
Lab 01 (SOLUTION): Enterprise Hybrid RAG (RRF + ACL Pre-Filter) & Safe SQL Tool
===============================================================================
Covers NCP-AAI Objectives 6.1, 6.2, 6.3, 6.4, 6.5.
"""

from __future__ import annotations

import hashlib
import math
import re
import sqlite3
from dataclasses import dataclass, field
from typing import Any


@dataclass
class DocChunk:
    chunk_id: str
    title: str
    section: str
    text: str
    embedding: list[float]
    allowed_roles: set[str] = field(default_factory=lambda: {"public"})


def cosine_sim(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def token_jaccard(t1: str, t2: str) -> float:
    s1 = set(re.findall(r"[a-z0-9_-]+", t1.lower()))
    s2 = set(re.findall(r"[a-z0-9_-]+", t2.lower()))
    return len(s1 & s2) / len(s1 | s2) if (s1 and s2) else 0.0


def deduplicate_and_enrich(chunks: list[DocChunk], fuzzy_threshold: float = 0.85) -> list[DocChunk]:
    seen_hashes: set[str] = set()
    kept_raw_texts: list[str] = []
    result: list[DocChunk] = []

    for c in chunks:
        h = hashlib.sha256(c.text.strip().lower().encode()).hexdigest()
        if h in seen_hashes:
            continue
        if any(token_jaccard(c.text, prev) >= fuzzy_threshold for prev in kept_raw_texts):
            continue
        seen_hashes.add(h)
        kept_raw_texts.append(c.text)
        enriched_text = f"[Doc: {c.title} | Section: {c.section}] {c.text}"
        result.append(
            DocChunk(
                chunk_id=c.chunk_id,
                title=c.title,
                section=c.section,
                text=enriched_text,
                embedding=c.embedding,
                allowed_roles=set(c.allowed_roles),
            )
        )
    return result


def hybrid_rrf_retrieve(
    query_text: str,
    query_embedding: list[float],
    chunks: list[DocChunk],
    user_roles: set[str],
    top_k: int = 3,
    rrf_k: int = 60,
) -> list[tuple[DocChunk, float]]:
    allowed = [c for c in chunks if user_roles & c.allowed_roles]
    if not allowed:
        return []

    q_tokens = set(re.findall(r"[a-z0-9_-]+", query_text.lower()))
    lex_ranked = sorted(
        allowed,
        key=lambda c: len(q_tokens & set(re.findall(r"[a-z0-9_-]+", c.text.lower()))),
        reverse=True,
    )
    dense_ranked = sorted(
        allowed,
        key=lambda c: cosine_sim(query_embedding, c.embedding),
        reverse=True,
    )

    scores: dict[str, float] = {c.chunk_id: 0.0 for c in allowed}
    by_id = {c.chunk_id: c for c in allowed}
    for rank, c in enumerate(lex_ranked, start=1):
        scores[c.chunk_id] += 1.0 / (rrf_k + rank)
    for rank, c in enumerate(dense_ranked, start=1):
        scores[c.chunk_id] += 1.0 / (rrf_k + rank)

    ranked = sorted(((by_id[cid], sc) for cid, sc in scores.items()), key=lambda x: x[1], reverse=True)
    return ranked[:top_k]


class SafeSQLTool:
    FORBIDDEN = {"DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "ATTACH", "PRAGMA", "REPLACE"}

    def __init__(self) -> None:
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("CREATE TABLE orders (order_id TEXT, country TEXT, amount_usd REAL)")
        self.conn.executemany(
            "INSERT INTO orders VALUES (?, ?, ?)",
            [("O1", "DE", 1200.0), ("O2", "DE", 800.0), ("O3", "US", 500.0)],
        )
        self.conn.commit()

    def execute(self, sql: str, max_rows: int = 50) -> list[dict[str, Any]]:
        cleaned = sql.strip()
        if cleaned.endswith(";"):
            cleaned = cleaned[:-1].strip()
        if ";" in cleaned:
            raise PermissionError("Stacked SQL statements are forbidden.")
        upper_tokens = set(re.findall(r"\b[A-Z]+\b", cleaned.upper()))
        if not cleaned.upper().startswith("SELECT") or (upper_tokens & self.FORBIDDEN):
            raise PermissionError("Only read-only SELECT statements are permitted.")
        if not re.search(r"\bLIMIT\b", cleaned, re.IGNORECASE):
            cleaned = f"{cleaned} LIMIT {max_rows}"
        cur = self.conn.execute(cleaned)
        return [dict(row) for row in cur.fetchall()]
