from __future__ import annotations

import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from search_engine import SearchEngine
from search_engine.suggestions import autocorrect_word, levenshtein_distance
from ui.controller import SearchController

DOCS_DIR = PROJECT_ROOT / "dataset" / "docs"


class StandardTestCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = SearchEngine(str(DOCS_DIR))
        cls.controller = SearchController(str(DOCS_DIR))

    def test_dataset_loaded(self) -> None:
        self.assertEqual(len(self.engine.documents), 30)
        self.assertEqual(self.engine.total_words, 2855)
        self.assertEqual(len(self.engine.word_freq), 1164)

    def test_search_and_ranking(self) -> None:
        cases = [
            (
                "dijkstra",
                "doc10_dijkstra_shortest_path.txt",
                {"doc24_routing_protocols.txt", "doc06_heaps_priority_queues.txt"},
            ),
            (
                "binary search",
                "doc08_binary_search_algorithm.txt",
                {"doc04_binary_search_trees.txt", "doc09_graph_traversal_bfs_dfs.txt"},
            ),
            (
                "cache memory",
                "doc15_cache_memory_hierarchy.txt",
                {"doc20_virtual_memory_paging.txt", "doc14_cpu_architecture_pipelining.txt"},
            ),
            (
                "inverted index",
                "doc28_search_engines_inverted_index.txt",
                {"doc03_hash_tables.txt", "doc27_relational_databases_sql.txt"},
            ),
            (
                "microcontroller",
                "doc13_microcontrollers_and_arduino.txt",
                {"doc17_fpga_and_verilog.txt"},
            ),
        ]
        for query, expected_top1, expected_others in cases:
            with self.subTest(query=query):
                results = self.engine.search(query)
                doc_ids = [r["doc_id"] for r in results[:5]]
                self.assertTrue(doc_ids, f"No results returned for '{query}'")
                self.assertEqual(doc_ids[0], expected_top1, f"Got: {doc_ids}")
                for doc in expected_others:
                    self.assertIn(
                        doc,
                        doc_ids,
                        f"{doc} missing from top 5 for '{query}': {doc_ids}",
                    )

    def test_autocomplete(self) -> None:
        cases = [
            ("alg", ["algorithms", "algorithm", "algebra"]),
            ("bin", ["binary"]),
            ("net", ["network", "networks", "networking"]),
            ("mem", ["memory", "memoization"]),
        ]
        for prefix, expected_words in cases:
            with self.subTest(prefix=prefix):
                suggestions = self.engine.autocomplete(prefix, limit=10)
                self.assertEqual(suggestions, expected_words)
                self.assertEqual(self.controller.autocomplete(prefix, limit=10), expected_words)

    def test_autocorrect(self) -> None:
        cases = [
            ("algoritm", "algorithm", 1),
            ("dijksta", "dijkstra", 1),
            ("binaary", "binary", 1),
            ("microcontroler", "microcontroller", 1),
            ("databse", "database", 1),
            ("compilor", "compiler", 1),
            ("netwrok", "network", 2),
        ]
        for typo, expected, expected_dist in cases:
            with self.subTest(typo=typo):
                corrected, changed = self.engine.autocorrect_query(typo)
                self.assertTrue(changed)
                self.assertEqual(corrected, expected)

                fixed, dist = autocorrect_word(typo, self.engine.word_freq)
                self.assertEqual(fixed, expected)
                self.assertEqual(dist, expected_dist)
                self.assertEqual(levenshtein_distance(typo, expected), expected_dist)

                payload = self.controller.search(typo)
                self.assertEqual(payload["corrected_query"], expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
