"""Automated assessment tests for Domain 06 Lab 01 (Hybrid RAG + Safe SQL)."""

from __future__ import annotations

import importlib.util
import os
import sys
import unittest
from pathlib import Path


def _load_mod():
    target = os.getenv("LAB_TARGET", "starter")
    mod_path = Path(__file__).resolve().parent.parent / target / "knowledge_pipeline.py"
    spec = importlib.util.spec_from_file_location("knowledge_pipeline_under_test", mod_path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class TestLab01KnowledgePipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_mod()

    def test_exact_fuzzy_dedup_and_contextual_enrichment(self) -> None:
        D = self.mod.DocChunk
        raw = [
            D("c1", "GPU Manual", "Thermal", "Replace coolant every 6000 hours under load.", [1.0, 0.0]),
            D("c2", "GPU Manual", "Thermal", "  replace coolant every 6000 hours under load. ", [1.0, 0.0]),  # Exact dup
            D("c3", "GPU Manual", "Thermal", "Replace coolant every 6000 hours under high load.", [1.0, 0.0]),  # Fuzzy dup (7/8 = 0.875)
            D("c4", "Error Guide", "XID", "NVRM-XID-79 indicates GPU has fallen off the bus.", [0.0, 1.0]),
        ]
        cleaned = self.mod.deduplicate_and_enrich(raw, fuzzy_threshold=0.85)
        self.assertEqual([c.chunk_id for c in cleaned], ["c1", "c4"])
        self.assertTrue(cleaned[0].text.startswith("[Doc: GPU Manual | Section: Thermal] "))

    def test_hybrid_rrf_pre_filters_acls_and_surfaces_exact_codes(self) -> None:
        D = self.mod.DocChunk
        chunks = [
            D("secret", "HR", "Salaries", "NVRM-XID-79 executive bonus plan", [1.0, 0.0], allowed_roles={"hr_admin"}),
            D("exact", "Ops", "Errors", "Error NVRM-XID-79 GPU bus reset guide", [0.8, 0.6], allowed_roles={"eng"}),
            D("vague", "Ops", "General", "General hardware troubleshooting tips", [0.95, 0.3], allowed_roles={"eng"}),
        ]
        results = self.mod.hybrid_rrf_retrieve(
            query_text="NVRM-XID-79 bus reset",
            query_embedding=[0.9, 0.4],
            chunks=chunks,
            user_roles={"eng"},
            top_k=2,
        )
        ids = [c.chunk_id for c, _ in results]
        self.assertNotIn("secret", ids)  # Pre-filtered ACL must block HR doc!
        self.assertEqual(ids[0], "exact")

    def test_safe_sql_tool_executes_select_and_blocks_mutations(self) -> None:
        tool = self.mod.SafeSQLTool()
        rows = tool.execute("SELECT country, SUM(amount_usd) AS total FROM orders WHERE country = 'DE' GROUP BY country")
        self.assertEqual(rows, [{"country": "DE", "total": 2000.0}])

        for bad_sql in [
            "DROP TABLE orders",
            "DELETE FROM orders WHERE country='US'",
            "SELECT * FROM orders; DROP TABLE orders;",
            "UPDATE orders SET amount_usd = 0",
        ]:
            with self.assertRaises(PermissionError):
                tool.execute(bad_sql)


if __name__ == "__main__":
    unittest.main()
