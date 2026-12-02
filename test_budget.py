"""Bounded synthetic tests; socket operations are forbidden in this process."""

import sys
import unittest


def forbid_network(event, args):
    if event.startswith("socket."):
        raise RuntimeError("offline checks forbid socket operations")


sys.addaudithook(forbid_network)

from budget import Document, plan_documents, toy_encoding
from tiktoken import Encoding


class BudgetTests(unittest.TestCase):
    def test_encoding_contract(self):
        encoding = toy_encoding()
        self.assertIsInstance(encoding, Encoding)
        text = chr(0xE9)
        self.assertEqual(text.encode("utf-8"), bytes([0xC3, 0xA9]))
        for original, tokens in [("A", [65]), (text, [195, 169]), ("", [])]:
            with self.subTest(original=original):
                actual = encoding.encode(original)
                self.assertEqual(actual, tokens)
                self.assertEqual(len(actual), len(tokens))
                self.assertEqual(encoding.decode(actual), original)

    def test_unicode_budget(self):
        # Assert fixture bytes/counts before checking the planner.
        text = chr(0xE9)
        self.assertEqual(text.encode("utf-8"), b"\xc3\xa9")
        encoding = toy_encoding()
        self.assertEqual(len(encoding.encode("A")), 1)
        self.assertEqual(len(encoding.encode(text)), 2)
        docs = [Document("A", "A"), Document("B", text)]
        small = plan_documents(docs, 2)
        self.assertEqual((small.included, small.rejected, small.total_tokens),
                         (("A",), ("B",), 1))
        exact = plan_documents(docs, 3)
        self.assertEqual((exact.included, exact.rejected, exact.total_tokens),
                         (("A", "B"), (), 3))

    def test_empty_collection(self):
        for docs in ([], ()):
            result = plan_documents(docs, 0)
            self.assertEqual((result.included, result.rejected, result.total_tokens),
                             ((), (), 0))

    def test_zero_budget_and_order(self):
        docs = [Document("E1", ""), Document("A", "A"),
                Document("E2", ""), Document("B", chr(0xE9))]
        result = plan_documents(docs, 0)
        self.assertEqual(result.included, ("E1", "E2"))
        self.assertEqual(result.rejected, ("A", "B"))
        self.assertEqual(result.total_tokens, 0)

    def test_skip_then_fit(self):
        result = plan_documents([Document("big", "AAA"), Document("fits", "A")], 1)
        self.assertEqual(result.included, ("fits",))
        self.assertEqual(result.rejected, ("big",))
        self.assertEqual(result.total_tokens, 1)

    def test_invalid_budgets(self):
        for invalid in (-1, True, False, 1.0, "2", None, [], {}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                plan_documents([], invalid)

    def test_invalid_collections_and_documents(self):
        invalid_collections = [None, "A", {}, iter([]), ["A"],
                               [Document("ok", "A"), Document("bad", None)],
                               [Document(1, "A")], [Document("x", b"A")],
                               [Document("x", "A"), Document("x", "")],
                               [Document("ok", "A"), Document("bad", "\ud800")]]
        for invalid in invalid_collections:
            with self.subTest(invalid=repr(invalid)), self.assertRaises(ValueError):
                plan_documents(invalid, 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
