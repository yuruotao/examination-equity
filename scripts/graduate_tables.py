"""Read published school tables, preserving changes in the applicant denominator."""

from collections import defaultdict
import re
from bs4 import BeautifulSoup
from scripts.refresh import check

# code, name, mode/department, demand, admitted, recommended, exam admissions,
# first-choice admissions, transfers, above line, above retest cutoff
CODE = r"\d{4}[0-9A-Za-z]\d"


def southeast(file, year):
    if year == 2022:
        for line in file.read_text().splitlines():
            if not re.search(CODE, line):
                continue
            match = re.match(r"^\s*\d{3}\s+(\S+)\s+(" + CODE + r")\s+(\S+)", line)
            dep, code, name = match.groups()
            a, n, r, e, _ = re.search(
                r"(\d+) +(\d+) +(\d+) +(\d+) +(\d+)\*? *$", line
            ).groups()
            yield [code, name, dep, int(a), int(n), int(r), int(e)]
        return
    soup = BeautifulSoup(file.read_text(), "html.parser")
    table = max(soup.select("table"), key=lambda t: len(t.select("tr")))
    rows = [
        [
            re.sub(r"[\s\u200b]", "", c.get_text())
            for c in tr.find_all(["td", "th"], recursive=False)
        ]
        for tr in table.select("tr")
        if not tr.select("tr")
    ]
    check("推免" in "".join(rows[0]), "Review table header")
    for row in rows[1:]:
        if row[0].startswith(("合计", "注", "备注")):
            continue
        if year == 2012:
            if len(row) == 6:
                department = row[0]
            code, name, a, n, r = row[-5:]
            dep = department
        elif year <= 2021:
            dep, code, name = row[1:4]
            if year >= 2019:
                dep += " · " + row[4]
            i = 4 if year <= 2018 else 5
            a, n, r = row[i : i + 3]
        else:
            dep, code, name = row[:3]
            dep = dep[3:] + " · " + row[3]
            i = 6 if year == 2024 else 5
            if year == 2024:
                dep += " · " + row[5]
            a, n, r = row[i : i + 3]
        rec = int(r.removesuffix("（注）"))
        exam = int(n) - rec
        if year >= 2021:
            # Retain the published total and recommendation figures. Three
            # rows have a conflicting route breakdown. Suppress the exam cell.
            if int(row[i + 3]) != exam:
                check(
                    (year, code)
                    in {(2025, "025100"), (2026, "085500"), (2026, "085801")},
                    str(row),
                )
                exam = None
        yield [code, name, dep, None if a == "--" else int(a), int(n), rec, exam]


def hangzhou(file, year):
    records = []
    for line in file.read_text().splitlines():
        if "全校合计" in line:
            totals = list(map(int, re.findall(r"\d+", line)))
        if not re.search(CODE, line):
            continue
        if year < 2022:
            code, name, nums = re.search(
                "(" + CODE + r")(.+?)\s+(\d+\s+\d+\s+\d+.*)", line
            ).groups()
            a, online, n, *tail = nums.split()
            # In 2021 first-choice includes recommended students, so no matched rate.
            records.append(
                [
                    code,
                    name.strip(),
                    "",
                    int(a),
                    int(n),
                    None,
                    None,
                    None,
                    int(tail[1]) if year == 2021 else None,
                    int(online),
                    None,
                ]
            )
            continue
        code, name, mode, nums = re.search(
            "(" + CODE + r")(.+?)\s+((?:专业|学术)学位\s*非?全日制)(.*)", line
        ).groups()
        name = re.sub(r"\s+", "", name)
        if "（含" in name and not name.endswith("）"):
            name = name.split("（含")[0]
        tokens = list(re.finditer(r"\S+", nums))[
            : (-1 if year == 2026 and code == "1202Z1" else -4)
        ]
        counts = [int(t.group()) for t in tokens]
        if year == 2026 and tokens[2].start() - tokens[1].start() > 8:
            cutoff = None
            tokens.insert(2, None)
        else:
            cutoff = counts.pop(2) if year >= 2024 else None
        a, online, n, *routes = counts
        if len(routes) == 3:
            rec, first, transfer = routes
        elif len(routes) == 1:
            rec, first, transfer = 0, routes[0], 0
        else:
            # A blank published cell may occur either before or after first-choice.
            # The original fixed-width column separates recommendations from transfers.
            check(len(routes) == 2 and year >= 2024, line)
            if tokens[4].start() - tokens[3].start() <= 7:
                rec, first, transfer = *routes, 0
            else:
                rec, first, transfer = 0, *routes
        check(n == rec + first + transfer and first <= a, line)
        records.append(
            [
                code,
                name,
                re.sub(r"\s+", "", mode),
                a,
                n,
                rec,
                n - rec,
                first,
                transfer,
                online,
                cutoff,
            ]
        )
    cols = [3, 9] + ([10] if year >= 2024 else []) + [4]
    if year >= 2022:
        cols += [5, 7, 8]
    actual = [sum(r[i] or 0 for r in records) for i in cols]
    check(actual == totals[: len(cols)], f"{year} totals {actual} vs {totals}")
    return records


def shanghai(file, year):
    for line in file.read_text().splitlines():
        if not re.search(CODE, line):
            continue
        code, name, a, n, first = re.search(
            "(" + CODE + r")\s*(.+?)\s+(\d+) +(\d+) +(\d+) +\d+\s*$", line
        ).groups()
        # From 2023 onward reported admissions include recommendations.
        yield [
            code,
            name.strip(),
            "",
            int(a),
            int(n),
            None,
            int(n) if year == 2022 else None,
            int(first) if year == 2022 else None,
        ]


def northwest(file):
    for line in file.read_text().splitlines():
        if "日制" not in line:
            continue
        code, name, mode, nums = re.search(
            "(" + CODE + r")\s*(.+?)\s+(非?全日制)(.*)", line
        ).groups()
        fields = list(re.finditer(r"\d+", nums))
        if not fields:
            continue
        # Retain missing applications. Columns beyond exam admissions include
        # overlapping recommendation categories, so do not sum those columns.
        a = int(fields.pop(0).group()) if fields[0].start() < 8 else None
        n = int(fields.pop(0).group())
        exam = int(fields[0].group()) if fields and fields[0].start() < 18 else None
        yield [code, name.strip(), mode, a, n, None, exam]


def build(folder, manifest):
    data = defaultdict(dict)

    def add(key, year, path, scope, rows):
        values = []
        for row in rows:
            row += [None] * (11 - len(row))
            code, name, _, a, n, r, e, first, *tail = row
            check(code and name and all(x is None or x >= 0 for x in row[3:]), str(row))
            check(
                (r is None or e is None or r + e == n) and (e is None or e <= n),
                str(row),
            )
            values.append(row)
        check(len(values) > 45, "Truncated table")
        print(key, year, len(values), sum(r[4] for r in values))
        data[key][year] = {"scope": scope, "url": manifest[path]["url"], "rows": values}

    for y in range(2011, 2027):
        path = "se22p.txt" if y == 2022 else f"se{y}.html"
        scope = (
            "applications"
            if y == 2013
            else "eligible" if y == 2019 else "firstExam" if y >= 2023 else "attendance"
        )
        add("seu", y, path, scope, southeast(folder / path, y))
    for y in range(2020, 2027):
        path = f"hdu{y%100}.txt"
        add(
            "hdu",
            y,
            path,
            "first" if y >= 2022 else "applications",
            hangzhou(folder / path, y),
        )
    for y, path in [(2022, "us22.txt"), (2023, "us23.txt"), (2024, "p0.txt")]:
        add(
            "usst",
            y,
            path,
            "examOnly" if y == 2022 else "mixed",
            shanghai(folder / path, y),
        )
    for y, path in [(2024, "p1.txt"), (2025, "nw25.txt")]:
        add("nw", y, path, "noRec", northwest(folder / path))
    return data
