import unittest
from unittest.mock import patch
from scripts import refresh as r
class ParserTests(unittest.TestCase):
    def test_civil(self):
        self.assertEqual(r.parse('2026年度公务员283.1万人参加考试','civil','2026'),2831000)
        self.assertEqual(r.parse('2025年共计划招录3.97万人，设置2.67万个计划专门招录应届高校毕业生','plans','2025'),{'total':39700,'recent':26700})
    def test_no_guess(self):
        for html in ('2026年全国高考报名人数2万','2026年全国高考报名人数1290万人，全国高考报名人数1032万','2021年全国高考报名人数1290万人'):
            with self.assertRaises(ValueError):r.parse(html,'college','2026')
    def test_reject(self):
        with self.assertRaises(ValueError):r.fetch('https://example.org/')
        with self.assertRaises(ValueError):r.fetch('http://hudong.moe.gov.cn/')
        with self.assertRaises(ValueError):r.table('<title>科研机构研究生数</title>','pg')
    @patch('scripts.refresh.fetch',return_value='<a href="https://example.org/">高等教育普通本科学生数</a>')
    def test_unapproved_links(self,_):
        with self.assertRaises(ValueError):r.discover('2025')
