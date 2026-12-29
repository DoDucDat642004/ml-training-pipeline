"""Offline unit tests for MLProject form-field mapping and CustomData."""

import ast
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


class MLProjectHygieneAndMappingTests(unittest.TestCase):
    def test_app_maps_reading_and_writing_scores_without_swap(self):
        source = (REPO_ROOT / "app.py").read_text(encoding="utf-8")
        tree = ast.parse(source, filename="app.py")
        found_keywords = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "CustomData":
                for kw in node.keywords:
                    if kw.arg in {"reading_score", "writing_score"}:
                        found_keywords[kw.arg] = ast.unparse(kw.value)
        self.assertIn("'reading_score'", found_keywords.get("reading_score", ""))
        self.assertNotIn("writing_score", found_keywords.get("reading_score", ""))
        self.assertIn("'writing_score'", found_keywords.get("writing_score", ""))
        self.assertNotIn("reading_score", found_keywords.get("writing_score", ""))

    def test_app_does_not_hardcode_debug_true(self):
        source = (REPO_ROOT / "app.py").read_text(encoding="utf-8")
        self.assertNotIn("debug=True", source)
        self.assertIn("FLASK_DEBUG", source)

    def test_evaluate_models_returns_all_models_not_only_first(self):
        source = (REPO_ROOT / "src" / "utils.py").read_text(encoding="utf-8")
        tree = ast.parse(source, filename="src/utils.py")
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == "evaluate_models":
                try_stmt = next(stmt for stmt in node.body if isinstance(stmt, ast.Try))
                for_loops = [stmt for stmt in try_stmt.body if isinstance(stmt, ast.For)]
                self.assertEqual(len(for_loops), 1)
                returns_inside_loop = [n for n in ast.walk(for_loops[0]) if isinstance(n, ast.Return)]
                self.assertEqual(returns_inside_loop, [], "evaluate_models must not return inside the model loop")
                return
        self.fail("evaluate_models function not found")


if __name__ == "__main__":
    unittest.main()
