import unittest
from scripts.review_history import bands, compare
from scripts.score_pdfs import parse


class HistoryTest(unittest.TestCase):
    def test_invalid_counts_and_population(self):
        self.assertEqual(
            bands([["700", "690", "10", "11"]], 750), "inconsistent_cumulative"
        )
        self.assertEqual(bands([["751", "701", "1", "1"]], 750), "range_or_order")
        self.assertEqual(
            bands([["710", "700", "1", "1"], ["700", "650", "2", "3"]], 750),
            "range_or_order",
        )
        self.assertEqual(
            compare(
                [[670, 750, 14], [665, 669, 25]], [[670, 14], [666, 22], [665, 26]]
            ),
            (2, 1),
        )

    def test_score_components_and_optional_direction(self):
        row = "001【药学院】 105500【药学】 "
        scores = "321.0 75.0 85.0 160.0 481.0"
        text = "\n".join(
            [row + scores] * 3
            + [row + "01【方向】 " + scores] * 3
            + [row + scores.replace("481.0", "490.0")]
        )
        self.assertEqual(parse(text, "spu")[0]["n"], 6)
