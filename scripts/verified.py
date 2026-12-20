"""Rebuild official archives found while checking private source material.

No commercial login, purchased worksheet or exam candidate records are inputs.
"""

import argparse
import json
import re
from pathlib import Path
from bs4 import BeautifulSoup
from scripts.allocations import check, DATA
from scripts.archive_refresh import cached_download
from scripts.local_exams import sheets
from scripts.more_programmes import entry, table, num


def score_bands(rows, count_col, year, track):
    values = [
        (int(r[0]), int(r[count_col] or 0), int(r[count_col + 1] or 0)) for r in rows
    ]
    while values and not values[0][2]:
        check(values[0][1] == 0, "Non-zero count without total")
        values.pop(0)
    check(values, "Empty score table")
    top, count, cumulative = values[0]
    # Where the highest published exact score already has candidates above it,
    # the first difference supplies one interval. Do not repeat it per score.
    prior = cumulative - count
    check(0 <= prior < cumulative and top < 750, "Check upper bound")
    bands = [[top + 1, 750, prior]] if prior else []
    for i, (score, at, total) in enumerate(values):
        check(
            score == top - i and total == prior + at and at >= 0,
            f"Invalid {year} {track} score {score}",
        )
        bands.append([score, score if bands else 750, total])
        prior = total
    check(
        bands[-1][0]
        == {
            2017: 180,
            2018: 180,
            2019: 170,
        }.get(year, 150),
        "Review lower threshold",
    )
    return bands


def shandong(path, year):
    if year <= 2018:
        lines = path.read_text().splitlines()
        rows = [s.split() for s in lines if re.match(r"^ *\d{3} ", s)]
        columns = {"理科": 3, "文科": 1}
    elif year == 2020:
        # The authority's .xls is an HTML export.
        doc = BeautifulSoup(path.read_bytes(), "html.parser")
        grid = [
            [c.get_text(strip=True) for c in tr.select("td")] for tr in doc.select("tr")
        ]
        check(grid[1][-1] == "全体", "Unexpected 2020 population")
        rows = [r for r in grid if r and r[0].isdigit()]
        columns = {"综合": 13}
    else:
        sheet, grid = next(sheets(path))
        rows = [r for r in grid if isinstance(r[0], (int, float))]
        columns = {"理科": 5, "文科": 1} if year == 2019 else {"综合": 1}
    return {
        track: score_bands(rows, col, year, track) for track, col in columns.items()
    }


def university_table(file, school, year):
    grid = table(file.read_text())
    rows = []
    # Repeated labels are normal. Repeated measurements from rowspan are unsafe.
    for i, raw in enumerate(grid):
        r = [s for s, _ in raw]
        if not re.fullmatch(r"\d{4}[A-Z0-9]{2}" if school == "hznu" else r"\d+", r[0]):
            continue

        def independent(a, b):
            check(
                all(index == i for text, index in raw[a:b] if text),
                "Shared measurement",
            )

        if school == "dhu":
            independent(6, 9)
            scope = "examDemand" if year == 2024 else "applications"
            rec = int(r[8]) if year == 2025 else None
            rows.append(
                entry(
                    r[2], r[3], " · ".join([r[1], *r[4:6]]), int(r[6]), int(r[7]), rec
                )
            )
        elif school == "ujs":
            independent(6, 12 if year == 2024 else 11)
            scope = "applications" if year <= 2024 else "examIntake"
            prefix = (r[3], r[4], " · ".join(filter(None, [r[1], r[5]])))
            if year == 2023:
                check(
                    int(r[10]) == int(r[7]) + int(r[9]) and int(r[8]) <= int(r[7]),
                    "UJS intake",
                )
                rows.append(entry(*prefix, int(r[6]), int(r[10]), int(r[8])))
            else:
                second = 8 if year == 2024 else 9
                pairs = [(r[j], r[j + 1]) for j in (6, second) if r[j] or r[j + 1]]
                check(
                    pairs and all(x.isdigit() and y.isdigit() for x, y in pairs),
                    "Incomplete study mode",
                )
                demand = sum(int(x) for x, _ in pairs)
                admitted = sum(int(y) for _, y in pairs)
                if year == 2024:
                    check(int(r[11]) == admitted + int(r[10] or 0), "UJS mode totals")
                    rows.append(entry(*prefix, demand, int(r[11]), num(r[10])))
                else:
                    rows.append(entry(*prefix, demand, None, num(r[8]), admitted))
        elif school == "scnu":
            independent(5, 6)
            scope = "modeConfirmed" if year >= 2025 else "modeApplications"
            check(r[4] in ("全日制", "非全日制") and int(r[5]) > 0, "Review SCNU modes")
            rows.append(
                entry(r[2], r[3], r[1] + " · " + r[4], int(r[5]))
                + [int(r[5]) if r[4] == "非全日制" else 0]
            )
        elif school == "hznu":
            independent(2, 5)
            scope = "modeFirst"
            check(int(r[2]) == int(r[3]) + int(r[4]), "HZNU mode totals")
            rows.append(entry(r[0], r[1], "一志愿", int(r[2])) + [int(r[4])])
        else:
            raise ValueError(school)
    if school == "hznu":
        for idx, position in ((3, 2), (11, 4)):
            check(
                sum(r[idx] for r in rows) == int(grid[1][position][0]),
                "HZNU overall total",
            )
    return scope, rows


def ecnu(text, year):
    lines = text.splitlines()
    rows = []
    for i, s in enumerate(lines):
        m = re.search(r"(学术学位|专业学位)\s+(非?全日制)\s+(\d+)\s+(\d+)\b", s)
        if not m:
            continue
        degree, mode, base, first = m.groups()
        prefix = s[: m.start()].split()
        if len(prefix) == 2:
            dept, programme = prefix
        elif len(prefix) == 1:
            # On some rows either the department or the programme wraps over
            # the lines immediately above and below the numeric cells.
            wrapped = lines[i - 1].strip() + lines[i + 1].strip()
            if re.match(r"^\d{3}\D", prefix[0]):
                dept, programme = prefix[0], wrapped
            else:
                dept, programme = wrapped, prefix[0]
        else:
            raise ValueError("Review ECNU grouping")
        check(
            re.match(r"^\d{3}[^0-9]", dept)
            and re.match(r"^\d{4}[A-Z0-9]{2}[^0-9]", programme),
            "ECNU codes",
        )
        check(int(first) <= int(base), "First-choice intake exceeds demand")
        rows.append(
            entry(
                programme[:6],
                programme[6:],
                " · ".join([dept, degree, mode]),
                int(base),
                first=int(first),
            )
        )
    check(len(rows) == len(re.findall(r"学位\s+非?全日制", text)), "ECNU coverage")
    return ("first" if year == 2024 else "firstExam"), rows


def ymu(text, year):
    rows = []
    if year == 2023:
        text = re.sub(
            r"(085401-.*)\n\s*(17\s+10)\n\s*院\s+\(全日制\)", r"\1(全日制) \2", text
        )
    for line in text.splitlines():
        if not re.search(r"\d+\s+\d+\s*$", line):
            continue
        label, demand, admitted = line.split()[-3:]
        if year == 2023:
            code, title = label.split("-", 1)
            check(re.fullmatch(r"[0-9A-Z]{6}", code), "YMU code")
            name, mode = (
                title.replace("（国际中文教育）全日制", "（国际中文教育）(全日制)")
                .rstrip(")")
                .rsplit("(", 1)
            )
            rows.append(entry(code, name, mode, int(demand), int(admitted)))
        else:
            # 2025 omits programme codes. Pool only by the printed name.
            desc = "按专业名称"
            if label == "电子信息":
                desc = {"61": "电气信息工程学院", "187": "数学与计算机科学学院"}[demand]
            rows.append(entry(label, label, desc, int(demand), int(admitted)))
    return ("applications" if year == 2023 else "named"), rows


def refresh(cache, fetch):
    pins = json.loads((DATA / "verified-inputs.json").read_text())
    history = json.loads((DATA / "score-history.json").read_text())["years"]
    history.update(json.loads((DATA / "scores.json").read_text())["years"])
    programmes = {}
    scores = {}
    for name, source in pins.items():
        check(Path(name).name == name, "Cache input must be a filename")
        path = cache / name
        url = source["url"]
        check(path.is_file() or fetch, "Missing cached input " + name)
        cached_download(url, path, source["hash"], source.get("pdf"))
        school = source["series"]
        year = source["year"]
        if school == "sd":
            check(year not in scores, "Duplicate score report")
            tracks = shandong(path, year)
            old = history[str(year)]["山东"]["tracks"]
            check(old.keys() == tracks.keys(), "Review track definitions")
            for key, bands in tracks.items():
                if old[key]:
                    prior = old[key]["bands"]
                    # A secondary 2021 series appends 0–149 at unchanged cumulative.
                    if year == 2021 and prior[-1] == [0, 149, prior[-2][2]]:
                        prior = prior[:-1]
                    check(prior == bands, "Score series conflict")
            scores[year] = {k: {"url": url, "bands": v} for k, v in tracks.items()}
            continue
        if school in ("ecnu", "ymu"):
            scope, rows = {"ecnu": ecnu, "ymu": ymu}[school](path.read_text(), year)
        else:
            scope, rows = university_table(path, school, year)
        check(len(rows) == source["count"], f"Review rows for {name}")
        check(year not in programmes.setdefault(school, {}), "Duplicate annual release")
        for row in rows:
            check(
                row[0]
                and row[1]
                and type(row[3]) is int
                and all(v is None or type(v) is int and v >= 0 for v in row[3:]),
                "Invalid counts",
            )
            check(
                row[4] is None or row[5] is None or row[5] <= row[4],
                "Recommendations exceed intake",
            )
        programmes[school][year] = dict(scope=scope, url=url, rows=rows)
    for suffix, data in [("scores", scores), ("graduate", programmes)]:
        dest = DATA / f"verified-{suffix}.json"
        tmp = dest.with_suffix(".tmp")
        tmp.write_text(
            json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"
        )
        tmp.replace(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    refresh(args.cache, args.fetch)
