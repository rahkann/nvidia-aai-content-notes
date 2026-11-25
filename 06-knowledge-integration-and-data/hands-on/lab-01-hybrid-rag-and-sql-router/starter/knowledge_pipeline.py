"""
Lab 01 (STARTER): Enterprise Hybrid RAG (RRF + ACL Pre-Filter) & Safe SQL Tool
==============================================================================
Covers NCP-AAI Objectives 6.1, 6.2, 6.3, 6.4, 6.5.
Complete the 3 TODO blocks below, then verify with:
  LAB_TARGET=starter python3 -m unittest discover -s tests -v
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
    """
    TODO (Objectives 6.3, 6.4):
    1. Exact dedup: skip any chunk whose `sha256(chunk.text.strip().lower())` was already seen.
    2. Fuzzy dedup: skip any chunk whose `token_jaccard(chunk.text, kept_raw_text) >= fuzzy_threshold`
       against any already-kept chunk.
    3. Contextual Chunk Enrichment: for each kept chunk, create a new `DocChunk` whose `text`
       is prefixed with `f"[Doc: {c.title} | Section: {c.section}] {c.text}"`.
    Return the deduplicated, enriched list.
    """
    raise NotImplementedError("Implement deduplicate_and_enrich")


def hybrid_rrf_retrieve(
    query_text: str,
    query_embedding: list[float],
    chunks: list[DocChunk],
    user_roles: set[str],
    top_k: int = 3,
    rrf_k: int = 60,
) -> list[tuple[DocChunk, float]]:
    """
    TODO (Objectives 6.1, 6.2):
    1. PRE-FILTER: keep only chunks where `bool(user_roles & c.allowed_roles)` is True.
    2. Lexical ranking: rank allowed chunks descending by exact token overlap count
       `len(query_tokens & chunk_tokens)` (use `re.findall(r"[a-z0-9_-]+", text.lower())`).
    3. Dense ranking: rank allowed chunks descending by `cosine_sim(query_embedding, c.embedding)`.
    4. Fuse via Reciprocal Rank Fusion (1-indexed ranks):
         rrf_score[id] = 1 / (rrf_k + lex_rank) + 1 / (rrf_k + dense_rank)
    5. Return top `top_k` `(chunk, rrf_score)` tuples sorted descending by `rrf_score`.
    """
    raise NotImplementedError("Implement hybrid_rrf_retrieve")


class SafeSQLTool:
    """Read-only SQL execution tool with AST/keyword guardrails and automatic LIMIT (Obj 6.5)."""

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
        """
        TODO (Objective 6.5):
        1. Strip whitespace and optional single trailing `;`.
        2. If any `;` remains (stacked statements), or query does not start with `SELECT` (case-insensitive),
           or any word token in `FORBIDDEN` appears -> raise `PermissionError(...)`.
        3. If `"LIMIT"` is not present (word boundary, case-insensitive), append `f" LIMIT {max_rows}"`.
        4. Execute on `self.conn` and return `[dict(row) for row in cursor.fetchall()]`.
        """
        raise NotImplementedError("Implement SafeSQLTool.execute")
