import unittest
from scripts.intakes import first_batch, totals, henan


def table(rows):
    return '<table>' + ''.join('<tr>' + ''.join('<td>' + s + '</td>' for s in row) +
                               '</tr>' for row in rows) + '</table>'


class IntakeTests(unittest.TestCase):
    def test_shaanxi_filings(self):
        header = '序号 科类 院校代号 院校名称 计划数 投档人数 最低分 最低位次'.split()
        example = '1 理工 0013 示例学校 12 11 632 3254'.split()
        html = '2024年陕西省普通高等学校招生本科一批' + table([header, example])
        self.assertEqual(list(first_batch(html, '理工')), [['理工', '0013', '示例学校', 12, 11]])
        for bad in (html.replace('投档人数', '录取人数'), html.replace('2024年', '2025年'),
                    html.replace('理工', '文史')):
            with self.assertRaises(ValueError):
                list(first_batch(bad, '理工'))

    def test_merged_fields_and_two_batches(self):
        rows = [['2024年天津本科录取情况'], '专业名称 科类 控制线 计划数 录取数 最高分 最低分 线差 平均分'.split(),
                '专业甲 综合 434 3 2 481 478 44 480'.split(),
                '专业乙 2 3 439 435 1 437'.split(),
                ['2024天津本科批次'], '专业丙 2 1 439 435 1 437'.split()]
        self.assertEqual(totals(henan(table(rows))), {'天津': [7, 6]})
        with self.assertRaises(ValueError):
            totals(henan(table(rows[1:])))
