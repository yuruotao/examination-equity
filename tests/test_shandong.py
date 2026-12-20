import unittest
from scripts.shandong import FIELDS, parse


class Shandong(unittest.TestCase):
    def setUp(self):
        self.grid = [
            ["2027年度青岛市各级机关考试录用公务员职位表"],
            FIELDS,
            [
                "12345678901234567",
                3,
                "青岛市",
                "研究生",
                "不限",
                "应届高校毕业生",
                "无限制",
                "无限制",
                "不限",
            ],
        ]
        self.pin = dict(
            year=2027, city="青岛", count=1, places=3, page="", url="", copy=False
        )

    def test_weight_by_places_and_detect_repeated_ids(self):
        seen = set()
        s = parse(self.grid, self.pin, seen)
        self.assertEqual(s["total"], [1, 3, 0, 3, 0, 0, 3, 3, 3, 3, 3, 0])
        with self.assertRaises(ValueError):
            parse(self.grid, self.pin, seen)

    def test_missing_criteria_and_unmatched_totals_are_rejected(self):
        for i, value in ((1, 2), (1, 3.5), (3, "待定"), (4, ""), (0, "1.234e16")):
            row = self.grid[-1].copy()
            row[i] = value
            with self.assertRaises(ValueError):
                parse([*self.grid[:-1], row], self.pin, set())
