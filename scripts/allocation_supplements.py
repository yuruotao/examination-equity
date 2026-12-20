"""Rebuild local supplements from the two workbooks, Fujian PDFs and Shaanxi tables."""
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree as ET
import csv
import json
import sys

from scripts.allocations import match, vector, checksum, SKIP
from scripts.refresh import check, DATA
from scripts.intakes import rows


def entry(values, urls, source, pages=None):
    check(len(values) >= 85, 'Incomplete supplemental plans')
    return dict(status='ok', counts=vector(values), sources=urls, source=source, schools=len(values),
                incomplete=[], **({'pages': pages} if pages else {}))


def shandong(folder, year):
    from openpyxl import load_workbook
    p = folder / f'sd{year}.xlsx'
    wb = load_workbook(p, read_only=True, data_only=True)
    records = iter(wb.active.values)
    header = next(records)
    cols = ['批次', '招生院校', '招生人数'] if year == 2023 else ['批次', '院校名称', '计划人数']
    totals = Counter()
    seen = set()
    for row in records:
        batch, name, count = (row[header.index(c)] for c in cols)
        if not name or not batch or SKIP.search(batch) or row in seen:
            continue
        seen.add(row)
        i = match(name)
        if i is not None and count:
            totals[i] += int(count)
    wb.close()
    path = 'https://github.com/ZhixinZhang-12/ShandongGaokao-admin-data/tree/ee32fc3e313d445ac31473a10f64b17a423e341a'
    result = entry(totals, [path], 'sd')
    result['fileHash'] = checksum(p)
    return result


# Each file gives the first page through the last included undergraduate page.
BOOKS = {
    2021: ('20210722/11357', 15285, {'fj21l-0':193,'fj21w-0':449}),
    2022: ('20220624/12099', 15349, {'fjl':207,'fjw':464}),
    2023: ('20230626/12914', 15420, {'fj23l-1':177,'fj23l-2':34,'fj23w-2':400,'fj23w-3':77}),
    2024: ('20240626/13466', 15712, {'fj24l-0':32,'fj24l-1':170,'fj24w-0':76,'fj24w-1':413}),
}


def fujian(folder, year):
    # 1-based page numbers, stopping before the vocational section in each book.
    totals, audit = Counter(), []
    source, expected, books = BOOKS[year]
    for filename, last in books.items():
        pages = ET.parse(folder / (filename + '.xml')).findall('.//{*}page')
        check(len(pages) >= last, 'Unexpected book')
        for page, node in enumerate(pages[:last], 1):
            words = [(float(w.get('xMin')), float(w.get('yMin')), w.text or '')
                     for w in node]
            for x, y, name in words:
                if x > 85:
                    continue
                i = match(name)
                if i is None:
                    continue
                # These headers contain a school subtotal. Ignore programme rows.
                digits = ''.join(z for a, b, z in sorted(words)
                                 if x + 225 < a < x + 258 and abs(b - y) < 2 and z.isdigit())
                check(digits.isdigit(), 'Check school subtotal on page ' + str(page))
                audit.append((filename, page, i, name, int(digits)))
                if int(digits):
                    totals[i] += int(digits)
    with (folder/f'fujian-{year}-audit.csv').open('w', newline='') as f:
        csv.writer(f).writerows(audit)
    check(sum(totals.values()) == expected, 'Review extraction changes')
    return entry(totals, ['https://www.eeafj.cn/gkptgkgsgg/'+source+'.html'], 'fj', books)


def shaanxi(folder, year, historical):
    totals, urls = Counter(), []
    if year == 2024:
        published = json.loads((DATA/'intakes.json').read_text())
        urls = [published['sources'][s] for s in ('sn1', 'sn2')]
        for _, _, name, count, _ in published['batch']:
            if (i := match(name)) is not None and count:
                totals[i] += count
    else:
        for code, track in [('WS', '文史'), ('LG', '理工')]:
            stem = (f'sn{year%100}'+code[0].lower()) if year in (2020,2021) else f'sn{year}{code}'
            html = (folder / (stem + '.html')).read_text()
            urls.append((folder / (stem + '.url')).read_text().strip())
            table = list(rows(html))
            check(str(year)+'年陕西省' in html and '本科一批' in html and
                  table[0][4] == '本次模拟计划数', 'Unexpected Shaanxi header')
            for r in table[1:]:
                check(len(r) == 8 and r[1] == track and r[4].isdigit(), 'Unexpected row')
                check(r[5].isdigit(), 'Missing simulated file count')
                i = match(r[3])
                historical.setdefault(str(year), []).append([r[1],r[2],r[3],int(r[4]),int(r[5]),i])
                if i is not None and int(r[4]):
                    totals[i] += int(r[4])
    result = entry(totals, urls, 'sn')
    result['first'] = result['counts']
    return result


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    extra, historical = {}, {}
    for year in range(2018,2025):
        extra.setdefault(str(year), {})['陕西'] = shaanxi(folder, year, historical)
        if year in BOOKS:
            extra[str(year)]['福建'] = fujian(folder,year)
        if year in (2023, 2024):
            extra[str(year)]['山东'] = shandong(folder, year)
    for y, regions in extra.items():
        for k, d in regions.items():
            print(y, k, d['schools'], sum(n or 0 for n in d['counts']), d['counts'][:3])
    (DATA/'shaanxi-history.json').write_text(json.dumps(historical, ensure_ascii=False, separators=(',', ':'))+'\n')
    (DATA/'allocation-supplements.json').write_text(json.dumps(extra, ensure_ascii=False, indent=2)+'\n')
