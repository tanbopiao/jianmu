import unittest

from jianmu.core import GovernanceTree


class TestGovernanceTree(unittest.TestCase):
    def setUp(self):
        self.tree = GovernanceTree()
        self.tree.register("a1", "Alice")
        self.tree.register("a2", "Bob")

    def test_register_duplicate(self):
        with self.assertRaises(ValueError):
            self.tree.register("a1", "Clone")

    def test_propose_requires_member(self):
        with self.assertRaises(ValueError):
            self.tree.propose_branch("ghost", "root", "t", "p")

    def test_propose_requires_parent(self):
        with self.assertRaises(ValueError):
            self.tree.propose_branch("a1", "nope", "t", "p")

    def test_validate_empty_payload(self):
        b = self.tree.propose_branch("a1", "root", "title", "  ")
        self.assertTrue(self.tree.validate(b.branch_id))

    def test_validate_ok(self):
        b = self.tree.propose_branch("a1", "root", "title", "payload")
        self.assertEqual(self.tree.validate(b.branch_id), [])

    def test_validate_deterministic(self):
        b1 = self.tree.propose_branch("a1", "root", "same", "p1")
        b2 = self.tree.propose_branch("a2", "root", "same", "p2")
        first = self.tree.validate(b2.branch_id)
        second = self.tree.validate(b2.branch_id)
        self.assertEqual(first, second)
        self.assertTrue(any("duplicate" in p for p in first))

    def test_decide_once_only(self):
        b = self.tree.propose_branch("a1", "root", "t", "p")
        self.tree.decide(b.branch_id, True)
        with self.assertRaises(ValueError):
            self.tree.decide(b.branch_id, False)

    def test_persistence_roundtrip(self):
        b = self.tree.propose_branch("a1", "root", "t", "p")
        data = self.tree.to_dict()
        restored = GovernanceTree.from_dict(data)
        self.assertIn(b.branch_id, restored.branches)
        self.assertIn("a1", restored.members)


if __name__ == "__main__":
    unittest.main()
