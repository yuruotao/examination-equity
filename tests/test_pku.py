from unittest import TestCase
from scripts.pku import extract


class PlanChecks(TestCase):
    def test_header_and_continuations(self):
        text = """计划招生数 全日制6人，非全日制2人。
其中拟接收推免人数 4人
计划招生数    拟接收推免数
010101   哲学  6   2   4   0
010101   哲学  6   2   4   0
"""
        self.assertEqual(extract(text), ("totals", [["010101", 6, 2, 4, 0]]))
        self.assertEqual(extract(text.replace("4人", "5人"))[0], "conflict")
        self.assertEqual(extract(text.replace("4   0", "7   0"))[0], "out_of_range")
        self.assertEqual(
            extract(text + "010101   哲学  6   1   4   0")[0], "empty_or_dup"
        )
        self.assertEqual(extract(text.replace("010101", "???"))[0], "unparsed")
        self.assertEqual(
            extract("计划招生数   拟接收推免数\nS145300  大数据  63   0   45   0")[0],
            "rows",
        )
