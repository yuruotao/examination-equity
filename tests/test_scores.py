import unittest
from scripts import scores as s
from scripts.export import rows

class ScoreTests(unittest.TestCase):
    def test_rejects_changed_totals_overlaps_and_incomplete_runs(self):
        for bad in [[('700-750', 5, 6)], [('700-750', 5, 5), ('700', 10, 15)],
                    [('700-750', 5, 5), ('696', None, 14)], [('699', 1, 1)]]:
            with self.assertRaises(ValueError):
                s.normalize(bad, 750)

    def test_table(self):
        html = ('<title>2026年江苏高考一分一段表（物理类）</title>'
                '<div class="tbl"><div class="rm"><span>689-750</span>'
                '<span>110</span><span>1-110</span></div></div>')
        self.assertEqual(list(s.parse_table(html, "2026", "江苏", "物理类")), [("689-750",110,110)])
        for wrong in [html.replace("江苏","江西"), html.replace("1-110","1-109"),
                      html.replace("2026","2025")]:
            with self.assertRaises(ValueError):
                list(s.parse_table(wrong, "2026", "江苏", "物理类"))

    def test_refresh_only_extends_published_rows(self):
        old = [[700,750,11],[699,699,13]]
        new = old + [[698,698,14]]
        self.assertEqual(s.extension(old,new),new)
        for invalid in [old[:-1],[[700,750,12],[699,699,13]],old+[[697,697,14]]]:
            with self.assertRaises(ValueError):
                s.extension(old,invalid)

    def test_sheet_feed(self):
        table = list(rows())
        self.assertTrue(all(len(row)<=15 for row in table))
        g = table[next(i for i,r in enumerate(table) if r[0]=='Gaokao score tables')+2:]
        self.assertEqual(len([r for r in g if r[6]]),444)
        self.assertEqual(sum(r[6] or 0 for r in g if int(r[0])<2024),134073)
        self.assertGreaterEqual(sum(r[6] or 0 for r in g),219126)
        self.assertEqual(len([r for r in g if int(r[0])>=2024]),168)
        self.assertEqual({(r[0],r[1]) for r in g if int(r[0])<2017 and r[1]!="广西"},
                         {("2010","广东"),("2016","湖北")})
        self.assertTrue(all(r[13].startswith("https://yuruotao.github.io/examination-equity/#/college?") for r in g))
        self.assertEqual(sum(row[6] is None for row in g if int(row[0])>=2024),6)
        js = next(r for r in g if r[:2]==['2026','江苏'] and r[5]=='物理类')
        self.assertEqual(js[10],35398)
        self.assertIn('&track=',js[13])
