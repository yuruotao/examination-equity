import csv
import tempfile
import unittest
from pathlib import Path
from scripts.allocations import INDEX, SCHOOLS, match, summarize


class Archive(unittest.TestCase):
    def test_exact_names_and_renamings(self):
        self.assertEqual(match('哈尔滨工业大学（深圳）'), INDEX['哈尔滨工业大学'])
        self.assertEqual(match('中国人民解放军海军军医大学'), INDEX['第二军医大学'])
        self.assertEqual(match('中国石油大学（北京）克拉玛依校区'), INDEX['中国石油大学'])
        self.assertIsNone(match('福州大学至诚学院'))
        self.assertIsNone(match('北京师范大学珠海分校'))
        self.assertEqual([match(name) for name in SCHOOLS], list(range(112)))

    def test_exclusions_subtotals_and_overlap(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'test.csv'
            head = ['university_name', 'batch', 'category', 'plan_count', 'province', 'year', 'major_name']
            def record(i, n=2, batch='本科一批', major='数学'):
                return [SCHOOLS[i], batch, '理科', n, '山东', '2022', major]
            records = [record(i) for i in range(100)]
            def summary(rows):
                with p.open('w', newline='', encoding='utf8') as f:
                    csv.writer(f).writerows([head] + rows)
                return summarize(p, 'plans', '2022', '山东')
            s = summary(records + [record(1), record(2, 0), record(3, 9, '高职专科'), record(4, 3, '提前批')])
            self.assertEqual(s['exactRepeats'], 1)
            self.assertEqual(s['incomplete'], [2])
            self.assertEqual(s['counts'][:5], [2, 2, 2, 2, 5])
            self.assertEqual(s['first'][:5], [2]*5)
            self.assertIsNone(s['counts'][-1])
            self.assertNotIn('counts', summary(records[:80]))
            self.assertEqual(summary(records + [record(i, major='数学（实验班）') for i in range(10)])['status'], 'overlap')
