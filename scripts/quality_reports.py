"""Extract previously reviewed university annual reports from pinned PDF files."""

import argparse
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path

from scripts.allocations import check, checksum, DATA
from scripts.more_programmes import entry


def njnu():
    # Image-only PDF, page 12. Independently check all printed ratios and
    # the sum against the overall intake printed on the preceding page.
    rows = []
    with (DATA / "njnu24.csv").open() as source:
        for i, (code, name, base, n, ratio) in enumerate(csv.reader(source), 1):
            check(
                code == f"{i:03d}" and abs(int(base) / int(n) - float(ratio)) <= 0.005,
                "NJNU ratio",
            )
            rows.append(entry(code, name, "表 1-6", int(base), int(n)))
    check(len(rows) == 27 and totals(rows, [3, 4]) == [25620, 4925], "NJNU total")
    return rows


def totals(rows, cols):
    return [sum(r[j] for r in rows) for j in cols]


def uir(text, year):
    section = text.split("统考报名")[1].split("3.")[0]
    rows = []
    for line in section.splitlines():
        match = re.search(r"(\S+)\s+(\d+)\s+(\d+)\s+(\d+)\s*$", line)
        if match:
            name, demand, exam, rec = match.groups()
            rows.append(
                entry(
                    name,
                    name,
                    "表 2",
                    int(demand),
                    int(exam) + int(rec),
                    int(rec),
                    int(exam),
                )
            )
    expected = {
        2022: [20, 1089, 246, 74, 320],
        2023: [21, 937, 272, 48, 320],
        2024: [22, 689, 287, 48, 335],
    }
    check([len(rows), *totals(rows, [3, 6, 5, 4])] == expected[year], "UIR routes")
    return rows


def hainan(text, year):
    groups = []
    for table, desc in [(7, "学术学位"), (8, "专业学位")]:
        lines = text.split(f"表{table} ")[-1].split("总计")[0].splitlines()
        rows = []
        for i, line in enumerate(lines):
            cells = line.split()
            if year == 2022:
                if len(cells) < 6 or not re.fullmatch(r"\d{6}", cells[1]):
                    continue
                _, code, name, base, first, admitted, *rec = cells
                # Blank recommendation cells are left unknown.
                recommended = int(rec[0]) if rec else None
            else:
                if not cells or not re.fullmatch(r"\d{6}", cells[0]):
                    continue
                if cells[0] == "050211":
                    cells.insert(1, lines[i - 1].strip() + lines[i + 1].strip())
                check(len(cells) == (7 if table == 7 else 8), "Review Hainan row")
                code, name, base, admitted, first, *_ = cells
                recommended = int(cells[-1])
            check(int(first) <= min(int(base), int(admitted)), "Invalid first choice")
            rows.append(
                entry(
                    code,
                    name,
                    desc,
                    int(base),
                    int(admitted),
                    recommended,
                    first=int(first),
                )
            )
        expected = {
            (2022, 7): [16, 1493, 334, 215],
            (2022, 8): [30, 3119, 594, 432],
            (2023, 7): [20, 1696, 367, 262],
            (2023, 8): [34, 4172, 665, 500],
        }
        check(
            [len(rows), *totals(rows, [3, 4, 7])] == expected[year, table],
            "Hainan table total",
        )
        groups.extend(rows)
    # Overall intake exceeds table totals by three each year. Only the
    # independently reconciled first-choice and exam-eligible counts are paired.
    return groups


def baoding(text):
    rows = []
    for i, label, expected in [
        (9, "全日制学硕", [22, 1415, 569, 569]),
        (10, "全日制专硕", [14, 2794, 835, 836]),
        (11, "非全日制专硕", [13, 1067, 402, 402]),
    ]:
        lines = (
            text.split(f"表 1-{i} 2021 年")[-1]
            .split(f"表 1-{i+1}")[0]
            .split("1.3.2")[0]
            .splitlines()
        )
        width = 10 if i == 11 else 12
        part = []
        for j, line in enumerate(lines):
            cells = line.split()
            if len(cells) < width or not all(
                v.isdigit() or v == "-" for v in cells[-width:]
            ):
                continue
            values = cells[-width:]
            if values[1] == values[3] == values[5] == "-":
                continue
            name = (
                cells[0]
                if len(cells) > width
                else lines[j - 1].strip() + lines[j + 1].strip()
            )
            demand, plan, admitted = map(int, values[1:6:2])
            full = name + " · " + label
            part.append(entry(full, full, "保定校区", demand, admitted) + [None, plan])
        check(
            [len(part), *totals(part, [3, 4, 12])] == expected, "NCEPU table mismatch"
        )
        rows.extend(part)
    return rows


def xinjiang(text):
    section = text.split("近五年我校硕士研究生报考总数及本校报录情况")[-1]
    results = {}
    for line in section.splitlines():
        if not re.match(r"^ *20\d\d 年 +\d+ +\d+ +[\d.]+%", line):
            continue
        year, _, total, home, p, n, h, q, overall, same = line.split()
        a, b, c, d = map(int, (total, home, n, h))
        check(0 < b < a and 0 < d < c and d <= b, "XJNU subgroup bounds")
        for actual, printed in [
            (100 * b / a, p),
            (100 * d / c, q),
            (a / c, overall),
            (b / d, same),
        ]:
            # Only the printed 2022 aggregate ratio is truncated, 6787/1326.
            if year == "2022" and printed == overall:
                check((a, c, printed) == (6787, 1326, "5.11"), "Review XJNU 2022")
            else:
                check(
                    abs(actual - float(printed.strip("%"))) <= 0.0051,
                    "XJNU share " + year,
                )
        results[int(year)] = [
            entry("home", "本校应届生", "表 4", b, d),
            entry("other", "其他考生", "总数减本校应届生", a - b, c - d),
        ]
    check(set(results) == set(range(2019, 2024)), "Missing XJNU year")
    return results


def build(cache):
    data = {}
    for stem, pin in json.loads((DATA / "quality-inputs.json").read_text()).items():
        check(re.fullmatch(r"[a-z0-9]+", stem), "Invalid cache name")
        pdf = cache / (stem + ".pdf")
        check(checksum(pdf) == pin["pdf"], "PDF changed " + stem)
        if stem == "njnu24":
            check(checksum(DATA / "njnu24.csv") == pin["csv"], "Check transcription")
            school, scope, years = "njnu", "department", {2024: njnu()}
        else:
            raw = subprocess.check_output(["pdftotext", "-layout", str(pdf), "-"])
            check(
                hashlib.sha256(raw).hexdigest() == pin["text"],
                "PDF layout changed " + stem,
            )
            text = raw.decode()
            if stem == "xjnu":
                school, scope, years = "xjnu", "homeCohort", xinjiang(text)
            else:
                school, year = stem[:-2], 2000 + int(stem[-2:])
                scope, parser = {
                    "ncepu": ("baoding", baoding),
                    "uir": ("namedExam", uir),
                    "hainnu": ("eligibleFirst", hainan),
                }[school]
                years = {
                    year: parser(text) if school == "ncepu" else parser(text, year)
                }
        for y, rows in years.items():
            check(y not in data.setdefault(school, {}), "Duplicate release")
            check(
                len({r[0] for r in rows}) == len(rows)
                and all(r[1] and r[3] >= 0 and r[4] >= 0 for r in rows),
                "Check rows",
            )
            data[school][y] = dict(url=pin["url"], scope=scope, rows=rows)
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    data = build(parser.parse_args().cache)
    dest = DATA / "quality-graduate.json"
    temp = dest.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
    temp.replace(dest)
