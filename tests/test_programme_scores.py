import unittest
from scripts.major_scores import ranks, summary, aggregate
from scripts.score_pdfs import parse


class ProgrammeTest(unittest.TestCase):
    def test_ties_and_unknowns(self):
        self.assertEqual(ranks([4, 1, 1, 3]), [3, 0.5, 0.5, 2])
        self.assertIsNone(summary([(300, 90, 1)] * 4))
        stats = summary([(300, 91, 1)] * 5 + [(280, 80, 0)] * 5 + [(290, 95, None)])
        self.assertEqual((stats["n"], stats["decisions"], stats["yes"]), (11, 10, 5))
        self.assertEqual(stats["rWritten"], 1)
        self.assertEqual(stats["rRetest"], 1)
        self.assertNotIn("decisions", summary([(300, 88, 1)] * 100))
        self.assertIsNone(summary([(300, 88, None)] * 10)["rho"])

    def test_order(self):
        s = summary([(x, 10 - x, None) for x in range(5)])
        self.assertEqual((s["rho"], s["shift"]), (-1, 60))

    def test_major_and_ambiguous_headers(self):
        table = [["专业名称", "初试总分", "复试成绩", "录取结果"]] + [
            ["金融", "352", "85", status] for status in ["拟录取", "候补"] * 6
        ]
        self.assertNotIn("decisions", aggregate([table])[0])
        self.assertEqual(aggregate([[row + [row[2]] for row in table]]), [])

    def test_pdf_aggregate(self):
        line = "001 学院 000000000000000 示例 010101 哲学 335 271 79.0"
        self.assertEqual(parse((line + "\n") * 5, "jlu")[0]["n"], 5)
        self.assertEqual(parse((line + "\n") * 4, "jlu"), [])
