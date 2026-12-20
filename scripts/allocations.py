"""Build the school x applicant-province archive from reviewed aggregate releases.

python -m scripts.allocations /path/to/private-cache [--fetch]
See ALLOCATIONS.md for the separate supplement builder and audit procedure.
"""
import argparse
import csv
import hashlib
import json
import re
import subprocess
import time
import unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path
from urllib.robotparser import RobotFileParser

from bs4 import BeautifulSoup
from scripts.refresh import DATA, NAMES, UA, check, fetch
from scripts.scores import SLUG

ROOT = 'https://www.modelscope.cn'
REPO = 'choucisan/Gaokao-Compass-11M'
BASE = f'{ROOT}/datasets/{REPO}/resolve/master/'
MOE = json.loads((DATA/'sources.json').read_text())['regional']
LISTS = json.loads((DATA/'opportunity.json').read_text())['tiers']
SCHOOLS = LISTS['211']
FILES = {'plans': 'enrollment-plan.csv', 'reported': 'school-admission.csv'}
ALIASES = {
    '国防科技大学': '国防科学技术大学', '海军军医大学': '第二军医大学',
    '空军军医大学': '第四军医大学', '北京大学医学部': '北京大学',
    '北京大学医学部本部': '北京大学', '复旦大学上海医学院': '复旦大学',
    '复旦大学医学院': '复旦大学', '浙江大学医学院': '浙江大学',
    '上海交通大学医学院': '上海交通大学', '南昌大学抚州医学院': '南昌大学',
    '哈尔滨工业大学深圳': '哈尔滨工业大学', '山东大学威海分校': '山东大学',
    '东北大学秦皇岛分校': '东北大学', '华北电力大学保定校区': '华北电力大学',
    '合肥工业大学宣城校区': '合肥工业大学', '大连理工大学盘锦校区': '大连理工大学',
    '中国石油大学(北京)克拉玛依校区': '中国石油大学',
    '中国石油大学克拉玛依校区': '中国石油大学',
    '北京师范大学珠海校区': '北京师范大学', '西南大学荣昌校区': '西南大学',
    '中国地质大学武汉': '中国地质大学', '中国地质大学北京': '中国地质大学',
    '中国矿业大学北京': '中国矿业大学', '中国石油大学华东': '中国石油大学',
    '中国石油大学北京': '中国石油大学', '北京交通大学威海校区': '北京交通大学',
}
INDEX = {s: i for i, s in enumerate(SCHOOLS)}
FIRST = re.compile(r'^(?:本科(?:第)?一批|第一批本科|一本|本一|本科第一批)')
SKIP = re.compile('专科|高职|体育|艺术|美术|音乐|舞蹈|表演|职教|中职|单招')
# Cross-year repeats, absent labels and files whose interpretation cannot be resolved.
REJECT = {
    ('plans', '2017', '广东'): 'year-conflict',
    ('reported', '2017', '内蒙古'): 'year-conflict',
    ('reported', '2020', '北京'): 'year-conflict',
    ('reported', '2023', '北京'): 'year-conflict',
    ('plans', '2025', '黑龙江'): 'no-batch',
    ('plans', '2018', '河北'): 'year-conflict',
    ('plans', '2018', '上海'): 'partial',
}


@lru_cache(maxsize=65536)
def match(raw):
    """Require an exact root. Never attribute an independent college by prefix."""
    name = re.sub(r'\s+', '', unicodedata.normalize('NFKC', raw))
    name = name.removeprefix('中国人民解放军').removeprefix('中国人民武装警察部队')
    if name in ALIASES:
        return INDEX[ALIASES[name]]
    # Strip only trailing annotations, e.g. a campus or a special plan.
    while (m := re.search(r'(\([^()]*\)|\[[^\[\]]*\]|【[^【】]*】)$', name)):
        name = name[:m.start()]
        if name in ALIASES:
            return INDEX[ALIASES[name]]
    return INDEX.get(name)


def seniors(html):
    rows = {}
    for row in BeautifulSoup(html, 'html.parser').select('tr'):
        cells = [re.sub(r'\s+', '', td.get_text()) for td in row.find_all(['td', 'th'], recursive=False)]
        if len(cells) not in (8, 9):
            continue
        key = re.sub(r'[a-zA-Z]+', '', cells[0])
        if key == '合计':
            key = '总计'
        if key not in NAMES + ['总计']:
            continue
        check(key not in rows and sum(int(x) for x in cells[5:8]) == int(cells[3]),
              'Unexpected Ministry grade split')
        rows[key] = int(cells[7])
    total = rows.pop('总计')
    check(set(rows) == set(NAMES) and sum(rows.values()) == total, 'Invalid senior counts')
    return rows


def vector(counts):
    return [counts.get(i) or None for i in range(len(SCHOOLS))]


def summarize(path, kind, year, province):
    plan = kind == 'plans'
    field = 'plan_count' if plan else 'admit_count'
    count, first = Counter(), Counter()
    seen, listed, incomplete = set(), set(), set()
    short, long = Counter(), Counter()
    skipped = missing = duplicates = 0
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        headers = next(reader)
        name, batch, cat, number, region, yr = [headers.index(col) for col in
            ('university_name', 'batch', 'category', field, 'province', 'year')]
        major = headers.index('major_name') if plan else None
        for row in reader:
            check(len(row) == len(headers) and row[region] == ('内蒙' if province == '内蒙古' else province) and row[yr] == year,
                  'Unexpected row in ' + str(path))
            i = match(row[name])
            if i is None:
                continue
            b = row[batch].strip()
            if not b or SKIP.search(b + row[cat]):
                skipped += 1
                continue
            listed.add(i)
            if not row[number] or int(row[number]) == 0:
                if not re.search('特殊类型|特殊选拔|单设本科', b):
                    incomplete.add(i)
                missing += 1
                continue
            n = int(row[number])
            check(0 < n < 20000, 'Invalid count')
            identity = tuple(row)
            if identity in seen:
                duplicates += 1
                continue
            seen.add(identity)
            if plan:
                course = unicodedata.normalize('NFKC', row[major]).strip()
                root = course.split('(')[0].strip()
                if root:
                    (short if course == root else long)[i, b, row[cat], root, n] += 1
            count[i] += n
            if FIRST.search(b):
                first[i] += n
    overlap = sum((short & long).values())
    status = REJECT.get((kind, year, province))
    if not status:
        if not count:
            status = 'no-counts'
        elif len(count) < 85 or len(incomplete) > 20:
            status = 'partial'
        elif len(seen) and overlap / len(seen) > .05:
            status = 'overlap'
        else:
            status = 'ok'
    info = dict(status=status, schools=len(count), listed=len(listed), missingRows=missing,
                exactRepeats=duplicates, overlap=overlap, rows=len(seen), excluded=skipped)
    if status == 'ok':
        info['counts'] = vector(count)
        if plan and len(first) >= 70:
            info['first'] = vector(first)
        # Mark a number with some missing programme rows as a subtotal.
        info['incomplete'] = sorted(incomplete & set(count))
    return info


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def batches(folder, manifest, download):
    if download:
        robots = RobotFileParser(ROOT + '/robots.txt')
        from scripts.refresh import ALLOWED
        ALLOWED.add('www.modelscope.cn')
        robots.parse(fetch(ROOT + '/robots.txt', True).splitlines())
    for rel, digest in manifest.items():
        _, year, slug, name = rel.split('/')
        kind = next(k for k, v in FILES.items() if v == name)
        province = next(k for k, v in SLUG.items() if v == slug)
        path = folder/rel
        if download and not path.exists():
            url = BASE + rel
            check(robots.can_fetch(UA, url), 'File access disallowed')
            path.parent.mkdir(parents=True, exist_ok=True)
            temp = path.with_suffix('.part')
            subprocess.run(['curl', '-fsSL', '--proto', '=https', '--max-time', '90',
                            '--max-filesize', '30000000', '-A', UA, '-o', str(temp), url], check=True)
            check(checksum(temp) == digest, 'Source changed, inspect before updating')
            temp.replace(path)
            time.sleep(max(3, robots.crawl_delay(UA) or 0))
        check(checksum(path) == digest, 'Mismatched input ' + rel)
        yield year, province, kind, summarize(path, kind, year, province)


def build(folder, download):
    manifest = json.loads((DATA/'allocation-inputs.json').read_text())
    series = {}
    for year, region, kind, result in batches(folder, manifest, download):
        series.setdefault(year, {}).setdefault(region, {})[kind] = result
    grades = {}
    for year in sorted(series):
        prev = str(int(year) - 1)
        p = folder/('hs' + prev + '.html')
        if download and not p.exists():
            p.write_text(fetch(MOE[prev]['hs']))
        grades[year] = seniors(p.read_text())
    extras = json.loads((DATA/'allocation-supplements.json').read_text())
    for year, provinces in extras.items():
        for province, record in provinces.items():
            local = series[year].setdefault(province, {})
            # Never add two sources for the same province. In 2024 the official
            # Shaanxi allocation replaces a file with repeated programme rows.
            if 'plans' in local:
                record['replaced'] = local['plans']['status']
            local['plans'] = record
    result = dict(schools=SCHOOLS, seniors=grades, years=series, provider=BASE)
    check(len(series) == 9 and all(series['2022'][k]['plans']['status']=='ok' for k in NAMES),
          'Coverage changed')
    dest = DATA / 'allocations.json'
    tmp = dest.with_suffix('.tmp')
    tmp.write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':'))+'\n')
    tmp.replace(dest)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--fetch', action='store_true')
    opts = parser.parse_args()
    build(opts.folder, opts.fetch)
