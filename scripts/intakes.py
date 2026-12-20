"""Refresh the reviewed 2024 aggregate tables. Run python3 -m scripts.intakes."""
import json
import re
from urllib.parse import urlsplit

from bs4 import BeautifulSoup
from scripts.refresh import ALLOWED, DATA, NAMES, check, fetch

URLS = {
    'sn1': 'https://www.sneac.com/htm/2024/1BZS-WS.html',
    'sn2': 'https://www.sneac.com/htm/2024/1BZS-LG.html',
    'ha': 'https://zs.huuc.edu.cn/2024nianwaishengbenkeerpiluquqingkuang.htm',
    'fj': 'https://zsb.fdzcxy.edu.cn/article/1660.html',
}


def rows(html):
    for tr in BeautifulSoup(html, 'html.parser').select('table tr'):
        cells = [''.join(td.stripped_strings) for td in tr.find_all('td', recursive=False)]
        if any(cells):
            yield cells


def first_batch(html, track):
    check('2024年陕西省普通高等学校招生本科一批' in html, 'Changed batch')
    records = list(rows(html))
    check(records.pop(0)[:6] == '序号 科类 院校代号 院校名称 计划数 投档人数'.split(),
          'Changed Shaanxi columns')
    for i, row in enumerate(records, 1):
        check(len(row) == 8 and row[:2] == [str(i), track] and row[2].isdigit()
              and row[3] and row[4].isdigit() and row[5].isdigit(), 'Invalid filing row')
        yield [track, row[2], row[3], int(row[4]), int(row[5])]


def totals(records):
    result = {}
    for region, plan, admitted in records:
        check(region in NAMES and plan.isdigit() and admitted.isdigit(), 'Invalid intake')
        old = result.setdefault(region, [0, 0])
        old[0] += int(plan)
        old[1] += int(admitted)
    return result


def henan(html):
    # Region, subject and cutoff cells span several rows. Count each major once.
    region = None
    for row in rows(html):
        if len(row) == 1:
            match = re.match(r'2024年?(' + '|'.join(NAMES) + ')', row[0])
            check(match, 'Missing province heading')
            region = match[1]
        elif row[0] in ('专业名称', '专业'):
            check(row[-6:-4] == ['计划数', '录取数'], 'Changed Henan columns')
        else:
            check(7 <= len(row) <= 9 and row[0] not in ('总计', '合计', '小计'), 'Unexpected major')
            yield region, row[-6], row[-5]


def fuzhou(html):
    check('2024年各省各批次录取进程' in html, 'Changed year')
    records = list(rows(html))
    check(records.pop(0)[6:8] == ['计划数', '录取人数'], 'Changed Fuzhou columns')
    for row in records:
        check(len(row) == 11 and row[8] == '录取结束', 'Incomplete admission')
        yield row[1], row[6], row[7]


def build(read):
    batch = []
    for key, track, count in [('sn1', '文史', 323), ('sn2', '理工', 547)]:
        records = list(first_batch(read(key), track))
        check(len(records) == count, 'Review changed filing counts')
        batch.extend(records)
    ha = totals(henan(read('ha')))
    fj = totals(fuzhou(read('fj')))
    check(set(ha) == set(NAMES) - {'河南'} and len(fj) == 24, 'Incomplete province coverage')
    check([sum(r[i] for r in batch) for i in (3, 4)] == [66762, 65352],
          'Review changes to first-batch totals')
    for table, expected in [(ha, [1532, 1531]), (fj, [2802, 2800])]:
        check(list(map(sum, zip(*table.values()))) == expected, 'Review changed university totals')
    return dict(sources=URLS, batch=batch, ha=ha, fj=fj)


if __name__ == '__main__':
    ALLOWED.update(urlsplit(url).netloc for url in URLS.values())
    result = build(lambda key: fetch(URLS[key]))
    path = DATA / 'intakes.json'
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')) + '\n')
    temp.replace(path)
