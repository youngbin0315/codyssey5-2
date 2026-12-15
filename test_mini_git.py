"""실행 예제와 별도로 그래프 경계 조건을 검증한다."""
import unittest
from dataclasses import replace
from pathlib import Path

from algorithms import merge_sort, shortest_path, topological
from main import Session


class MiniGitTest(unittest.TestCase):
    def setUp(self):
        self.session = Session()
        self.run_line = self.session.execute
        self.run_line('InIt "Alice Kim"')
        self.repo = self.session.repo

    def test_branch(self):
        r = self.repo
        self.assertEqual((r.user, r.head, r.branches), ("Alice Kim", "main", {"main": None}))
        root = r.commit("first")
        r.branch("dev")
        self.assertEqual(r.head, "main")
        r.switch("dev")
        tip = r.commit("second")
        self.assertEqual(r.branches, {"main": root, "dev": tip})
        self.assertEqual(r.commits[tip].parents, (root,))
        self.assertEqual(r.log(), [root, tip])
        self.assertEqual(r.path(tip, tip), [tip])

    def test_reset(self):
        self.run_line("commit x")
        self.run_line("init Bob")
        self.assertEqual(self.run_line("search x"), "No commits")
        self.assertEqual(self.run_line("commit y"), "[main 000002] y")

    def test_search(self):
        self.run_line('commit "Add ADD Login"')
        self.run_line('commit "add Login!"')
        self.assertEqual(self.run_line('search "LOGIN add"').count("Alice Kim"), 1)
        self.assertEqual(self.run_line('search --author="Alice Kim"').count("Alice Kim"), 2)
        self.assertEqual(self.repo.index.words["add"], ["000001", "000002"])
        self.assertEqual(self.run_line("search log"), "No commits")

    def test_sort(self):
        r = self.repo
        a = r.commit("x")
        r.user = "A"
        b = r.commit("y")
        r.commits[a] = replace(r.commits[a], timestamp=r.commits[b].timestamp)
        self.assertEqual(r.log("date"), [a, b])
        self.assertTrue(self.run_line("LOG --sort-by=author").startswith(b))
        self.assertEqual(merge_sort([3, 1, 2], lambda x: x), [1, 2, 3])

    def test_diamond(self):
        graph = {"a": "cb", "b": "ad", "c": "ad", "d": "bc"}
        self.assertEqual(shortest_path("a", "d", graph.get), list("abd"))
        parents = {"d": "bc", "c": "a", "b": "a", "a": ""}
        children = {"a": "cb", "b": "d", "c": "d", "d": ""}
        self.assertEqual(topological(parents, children), list("acbd"))
        with self.assertRaises(ValueError):
            topological({"a": "a"}, {"a": "a"})

    def test_long_history(self):
        ids = [self.repo.commit("x") for _ in range(3000)]
        self.assertEqual(self.repo.ancestors(ids[-1]), ids[-2::-1])
        self.assertEqual(self.repo.log(), ids)
        self.assertEqual(self.repo.path(ids[0], ids[-1]), ids)

    def test_errors(self):
        for line in ['commit "open', 'commit ""', 'log --sort-by=x', 'search --author=', 'path x']:
            self.assertEqual(self.run_line(line), "Invalid args")
        self.assertEqual(self.run_line("switch bad"), "Unknown branch: bad")
        self.assertEqual(self.run_line("path x y"), "Unknown commit: x")
        self.assertIsNone(self.run_line("EXIT"))

    def test_demo(self):
        lines = Path(__file__).with_name("scenario.txt").read_text().splitlines()
        outputs = [self.run_line(line) for line in lines]
        self.assertIn("000002->000001->000003", outputs)
        self.assertEqual(outputs[-2:], ["No path", None])
        self.assertFalse(any("Invalid" in (s or "") for s in outputs))
