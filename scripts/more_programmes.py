"""Aggregate graduate recruitment releases, preserving the published row units."""

import re
from collections import defaultdict
from bs4 import BeautifulSoup
from scripts.allocations import check


def table(html):
    doc = BeautifulSoup(html, "html.parser")
    candidates = [t for t in doc.select("table") if not t.select_one("table")]
    source = max(candidates, key=lambda t: len(t.select("tr")))
    grid = defaultdict(dict)
    for i, tr in enumerate(source.select("tr")):
        j = 0
        for td in tr.find_all(["td", "th"], recursive=False):
            while j in grid[i]:
                j += 1
            text = re.sub(r"\s+", "", td.get_text())
            for row in range(i, i + int(td.get("rowspan", 1))):
                for col in range(j, j + int(td.get("colspan", 1))):
                    grid[row][col] = (text, i)
            j += int(td.get("colspan", 1))
    return [[r[j] for j in sorted(r)] for r in grid.values() if r]


def num(x):
    return int(x) if x.isdigit() else None


def label(text):
    return text[:6], text[6:]


def entry(
    code,
    name,
    desc,
    demand,
    admissions=None,
    rec=None,
    exam=None,
    first=None,
    trans=None,
    line=None,
):
    return [code, name, desc, demand, admissions, rec, exam, first, trans, line, None]


def dalian(t, y):
    if y >= 2023:
        return "department", [
            entry(r[0], r[0], " · ".join(r[1:3]), int(r[3]), int(r[4]))
            for row in t
            for r in [[v[0] for v in row]]
            if r[3].isdigit()
        ]
    # Different programme codes can share a merged demand or intake cell.
    # Connect all rows sharing any one of the three measures, summing each
    # physical cell once. Keep pooled groups distinct from individual codes.
    blocks = []
    offset = 3 if y == 2016 else 4
    for i, row in enumerate(t):
        if not re.match(r"^[0-9]{4}", row[1][0]):
            continue
        if min(v[1] for v in row[offset : offset + 3]) < i:
            blocks[-1].append(row)
        else:
            blocks.append([row])
    result = []
    for b in blocks:

        def column(j):
            values = {row[j][1]: num(row[j][0]) for row in b}.values()
            return None if None in values else sum(values)

        demand, x, z = map(column, range(offset, offset + 3))
        rec, exam = (x, z) if y <= 2018 else (z, x)
        total = None if rec is None or exam is None else rec + exam

        def unique(j):
            return " / ".join(dict.fromkeys(r[j][0] for r in b))

        result.append(
            entry(
                unique(1),
                unique(2),
                unique(0) + (" · " + unique(3) if offset == 4 else ""),
                demand,
                total,
                rec,
                exam,
            )
        )
    return "examRoutes", result


def njupt(t, y):
    rows = []
    i = 7 if y == 2022 else 6
    for row in t:
        r = [x[0] for x in row]
        if any(s.startswith("合计") for s in r[:2]):
            totals = list(map(int, (r[i], r[i + 1], r[-1])))
            break
        if not re.match("^[0-9]{4}", r[2]):
            continue
        rows.append(
            entry(
                r[2],
                r[3],
                " · ".join([r[1], *r[4:i]]),
                num(r[i]),
                num(r[-1]),
                num(r[11 if y == 2022 else 9]),
                line=num(r[i + 1]),
            )
        )
    check(
        [sum(r[j] or 0 for r in rows) for j in (3, 9, 4)] == totals,
        "Check NJUPT totals " + str(y),
    )
    return "inclusive" if y <= 2024 else "applications", rows


def fujian(t):
    rows = []
    for r in t:
        if not re.match(r"^\d{4}[A-Za-z0-9]{2}", r[1]):
            continue
        d, a, rec, f, x = map(num, r[2:7])
        check(a == rec + f + x, "Review Fujian route split")
        rows.append(entry(*label(r[1]), r[0], d, a, rec, f + x, f, x))
    return "examRoutes", rows


def extract(k, text):
    y = 2000 + int(k[2:4])
    if k == "tj26p":
        lines = [
            line.split()
            for line in text.splitlines()
            if re.match(r"^\s*\d{3}\s+", line)
        ]
        return "examIntake", [
            entry(r[2], "".join(r[3:-2]), r[1], int(r[-2]), exam=int(r[-1]))
            for r in lines
        ]
    if k == "fj24p":
        rows = []
        # Wrapped names are vertically centred independently in the PDF.
        departments = re.findall(r"^(\d{3}) +[^\d ]", text, re.M)
        names = re.findall(r"\b(\d{4}[A-Z\d]{2}) +([^ \n]+)", text)
        numbers = re.findall(
            r"(?<!\S)(\d{1,4}) +(\d{1,4}) +(\d{1,4}) +(\d{1,4}) +(\d{1,4})\b", text
        )
        check(
            len(departments) == len(names) == len(numbers) == 130, "Fujian PDF changed"
        )
        for dept, (code, name), v in zip(departments, names, numbers):
            if name.count("（") > name.count("）"):
                name = name.rsplit("（", 1)[0]
            if code == "030506":
                name = "中国近现代史基本问题研究"
            rows.append([dept, code + name, *v])
        return fujian(rows)
    t = table(text)
    if k.startswith("dl"):
        return dalian(t, y)
    if k.startswith("nj"):
        return njupt(t, y)
    grid = [[v[0] for v in row] for row in t]
    if k == "fj26":
        return fujian(grid)
    if k.startswith("dg"):
        rows = []
        for r in grid:
            if not re.match(r"^\d{4}[A-Z0-9]{2}", r[0]):
                continue
            code, name = label(r[0]) if y == 2026 else r[:2]
            rows.append(
                entry(
                    code,
                    name,
                    r[-11],
                    num(r[-7]),
                    num(r[-10]),
                    exam=num(r[-9]),
                    trans=num(r[-1]),
                    line=num(r[-2]),
                )
            )
        check(
            [sum(r[j] or 0 for r in rows) for j in (3, 4, 6, 9, 8)]
            == ({2025: [839, 526, 526, 226, 351], 2026: [706, 595, 595, 234, 389]}[y]),
            "Verify DGUT totals",
        )
        return "confirmed", rows
    if k.startswith("cu"):
        return "examIntake", [
            entry(
                *label(r[2]),
                r[0] + " · " + r[3],
                num(r[4]),
                rec=num(r[5]),
                exam=num(r[7 if y == 2025 else 6])
            )
            for r in grid
            if re.match(r"^\d{4}[A-Za-z0-9]{2}", r[2])
        ]
    raise ValueError(k)
