import csv
import json
import sqlite3
import unittest

from source import DATA, REV, ROOT, photos, verify
from studies.compare import DEMO, compare


class Methods(unittest.TestCase):
    def test_duplicate_control(self):
        self.assertEqual(compare(DEMO), {"target": [2, 3], "other": [1, 3]})
        self.assertEqual(
            compare(DEMO, collapse=True, depicted=True),
            {"target": [1, 2], "other": [1, 2]},
        )

    def test_exact_prefix(self):
        self.assertEqual(
            compare([("X", "025 032 7400", "2", "Fish")])["target"], [0, 0]
        )

    def test_source_checks(self):
        with self.assertRaises(ValueError):
            verify("inscriptions.csv", b"modified")
        tree = {"sha": REV, "truncated": True, "tree": []}
        with self.assertRaises(ValueError):
            photos(json.dumps(tree))
        tree["truncated"] = False
        tree["tree"] = [{"path": "public/seal_images/A.jpg"}, {"path": "other.txt"}]
        self.assertEqual(photos(json.dumps(tree)), ["A.jpg"])

    def test_decisions(self):
        with (ROOT / "review/links.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len({x["path_sha256"] for x in rows}), 239)
        self.assertEqual(sum(x["action"] == "recovered" for x in rows), 209)


@unittest.skipUnless((DATA / "indus.sqlite").exists(), "Local catalogue unavailable")
class Catalogue(unittest.TestCase):
    def test_counts(self):
        c = sqlite3.connect((DATA / "indus.sqlite").as_uri() + "?mode=ro", uri=True)
        self.addCleanup(c.close)
        for table, n in dict(
            objects=4695,
            inscriptions=5680,
            tokens=19946,
            images=8722,
            reviewed_images=6827,
            count_review=24,
        ).items():
            self.assertEqual(
                c.execute("select count(*) from " + table).fetchone()[0], n, table
            )
        self.assertEqual(
            c.execute(
                "select count(distinct object_id) from reviewed_images"
            ).fetchone()[0],
            2552,
        )
        self.assertEqual(c.execute("pragma foreign_key_check").fetchall(), [])
        c.executescript((ROOT / "questions.sql").read_text())

    @unittest.skipUnless((ROOT / "results/sample.csv").exists(), "Run counted.py first")
    def test_prisms(self):
        with (ROOT / "results/sample.csv").open() as f:
            data = list(csv.DictReader(f))
        self.assertEqual(len(data), 288)
        rows = [
            (r["ref"], r["label"], r["n"], r["picture"])
            for r in data
            if r["shape"] == "prism" and r["kind"] == "TAB:I"
        ]
        self.assertEqual(compare(rows), {"target": [4, 4], "other": [3, 21]})
        self.assertEqual(
            compare(rows, collapse=True), {"target": [3, 3], "other": [3, 13]}
        )
