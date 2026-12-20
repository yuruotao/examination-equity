"""Summarise reviewed national recruitment workbooks. No contacts or free text in output."""

import csv
import json
import re
from collections import Counter, defaultdict
from bs4 import BeautifulSoup
import xlrd
import openpyxl
from scripts.refresh import NAMES, DATA, check

TOTALS = [
    (9657, 14537),
    (13849, 24128),
    (13172, 25726),
    (16745, 31242),
    (17655, 37100),
    (18948, 39561),
    (20810, 39721),
    (20714, 38119),
    (19426, 35691),
]
FIELDS = "招考人数 工作地点 机构层级 学历 政治面貌 基层工作最低年限 服务基层项目工作经历".split()


def sheets(path):
    if path.suffix == ".xlsx":
        doc = openpyxl.load_workbook(path, read_only=True, data_only=True)
        try:
            for s in doc.worksheets:
                yield s.values
        finally:
            doc.close()
    else:
        for sheet in xlrd.open_workbook(str(path)).sheets():
            if sheet.nrows >= 4:
                yield (sheet.row_values(i) for i in range(sheet.nrows))


def entries(path):
    for rows in sheets(path):
        header = next(rows)
        if "工作地点" not in header:
            header = next(rows)
        indices = [header.index(c) for c in FIELDS]
        for r in rows:
            if r[indices[0]] in (None, ""):
                continue
            count = int(r[indices[0]])
            check(count > 0 and count == float(r[indices[0]]), "Invalid quota")
            yield (count, *(str(r[i] or "").strip() for i in indices[1:]))


def census(folder, level):
    csv.field_size_limit(10_000_000)
    with (folder / f"census_{level}_2010-2020_v1.csv").open(encoding="utf-8-sig") as f:
        yield from csv.DictReader(f)


def geography(folder):
    soup = BeautifulSoup((folder / "pop.html").read_text(), "html.parser")
    pop = {}
    for row in soup.select("tr"):
        cells = [re.sub(r"\s", "", c.get_text()) for c in row.select("td")]
        if cells and cells[0] in NAMES:
            pop[cells[0]] = int(cells[1])
    check(
        len(pop) == 31 and sum(pop.values()) == 1409778724,
        "Check resident totals excluding active military",
    )
    geo = json.loads((DATA / "boundaries.json").read_text())
    provinces, cities, prefixes, districts = {}, {}, {}, {}
    for c in census(folder, "city"):
        p = c["province"]
        r = next((k for k in NAMES if p.startswith(k)), None)
        if not r:
            continue
        provinces[p] = r
        code, city = c["city_code"], c["city"]
        check(code in [str(z[0]) for z in geo[r]["cities"]], "Review city map " + city)
        cities[code] = [r, city, int(c["popu_2020"]) if c["popu_2020"] else None]
        for prefix in {city, p + city if p != city else p}:
            check(prefix not in prefixes, "Ambiguous city " + prefix)
            prefixes[prefix] = code
    for c in census(folder, "county"):
        if c["city_code"] in cities:
            districts[c["city_code"], c["county"]] = c["county_code"]
    return pop, provinces, cities, prefixes, districts


def place(label, provinces, cities, prefixes):
    # Laiwu was merged into Jinan. Use 2020 geography for both historical names.
    label = label.replace("莱芜市", "济南市").replace("那曲地区", "那曲市")
    for end in range(len(label), 1, -1):
        prefix = label[:end]
        if prefix in prefixes:
            code = prefixes[prefix]
            return cities[code][0], code, label[end:]
        if prefix in provinces:
            return provinces[prefix], None, ""
    raise ValueError("Unreviewed workplace " + label)


def measures(n, level, degree, politics, experience, service):
    check(
        degree
        in [
            "本科及以上",
            "仅限本科",
            "硕士研究生及以上",
            "本科或硕士研究生",
            "仅限硕士研究生",
            "大专及以上",
            "大专或本科",
            "仅限博士研究生",
            "仅限大专",
        ],
        degree,
    )
    check(
        politics in ["不限", "中共党员或共青团员", "中共党员"]
        and experience in ["无限制", "一年", "二年", "三年", "五年以上"]
        and service,
        "Review eligibility",
    )
    bachelor = "本科" in degree or degree == "大专及以上"
    broad = bachelor and politics == "不限" and experience == service == "无限制"
    return [
        1,
        n,
        n * bachelor,
        n * degree.startswith(("硕士", "仅限硕士", "仅限博士")),
        n * (experience == "无限制"),
        n * (politics == "不限"),
        n * (service == "无限制"),
        n * (level == "县（区）级及以下"),
        n * broad,
    ]


def build(folder):
    pop, provinces, cities, prefixes, districts = geography(folder)
    out = {"people": pop, "cities": cities, "years": {}, "districts": {}}
    for year, expected in enumerate(TOTALS, 2019):
        source = folder / (f"jobs{year}.xlsx" if year == 2020 else f"jobs{year}.xls")
        rows = list(entries(source))
        if year == 2025:
            check(
                rows == list(entries(folder / "verify25.xls")),
                "Government copy differs",
            )
        by = defaultdict(lambda: [0] * 9)
        fine = Counter()
        for n, label, *fields in rows:
            p, city, suffix = place(label, provinces, cities, prefixes)
            vector = measures(n, *fields)
            for key in [p, city] if city else [p]:
                for i, x in enumerate(vector):
                    by[key][i] += x
            # Report district counts only where the source identifies the entire suffix.
            code = districts.get((city, suffix))
            if code:
                out["districts"][code] = [city, suffix]
                fine[code] += n
        check(
            tuple(sum(by[p][i] for p in pop) for i in (0, 1)) == expected,
            "Totals changed",
        )
        out["years"][year] = {"geo": dict(by), "fine": dict(fine)}
        print(
            year,
            *expected,
            "assigned",
            sum(by[c][1] for c in cities if cities[c][2]),
            "districts",
            len(fine),
            sum(fine.values()),
        )
    return out
