"""Build Shandong initial municipal, workplace and separate provincial aggregates.

Read the government's position workbooks from a local cache only. A missing table,
changed digest or inconsistent total invalidates the entire release.
"""

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

from scripts.allocations import DATA, check, checksum
from scripts.local_exams import clean, sheets

CITIES = "济南 青岛 淄博 枣庄 东营 烟台 潍坊 济宁 泰安 威海 日照 临沂 德州 聊城 滨州 菏泽".split()
FIELDS = "职位代码 招录计划 工作地点 学历要求 性别要求 招录对象 户籍或生源地要求 基层工作最低年限 政治面貌".split()


def eligibility(r):
    degree, sex, target, residence, experience, politics = (r[k] for k in FIELDS[3:])
    check(degree in {"大学本科以上", "大学专科以上", "研究生"}, "Review education")
    check(sex in {"男性", "女性", "不限"}, "Review sex field")
    check(residence in {"无限制", "山东省", "烟台市长岛综合试验区"}, "Review residence")
    check(experience in {"无限制", "2年"}, "Review service")
    check(
        politics in {"不限", "中共党员", "中共党员或共青团员", "非中共党员"},
        "Review politics",
    )
    return [
        degree != "研究生",
        degree == "研究生",
        sex == "男性",
        sex == "女性",
        sex == "不限",
        "应届" in target or "届" in target,
        residence == "无限制",
        experience == "无限制",
        politics == "不限",
        target == "不限",
    ]


def parse(grid, pin, seen):
    year, city = pin["year"], pin["city"]
    title = clean(grid[0][0])
    check(
        title.startswith(str(year))
        and "职位表" in title
        and "优秀本土" not in title
        and ("省级机关" if city == "省直" else city + "市") in title,
        "Wrong list",
    )
    i = next(i for i, row in enumerate(grid[:5]) if "招录计划" in list(map(clean, row)))
    header = list(map(clean, grid[i]))
    check(all(header.count(k) == 1 for k in FIELDS), "Missing or ambiguous columns")
    areas = defaultdict(lambda: [0] * 12)
    for raw in grid[i + 1 :]:
        r = dict(zip(header, map(clean, raw)))
        check(all(r.get(k) for k in FIELDS), "Missing field")
        key = (year, r["职位代码"])
        check(
            re.fullmatch(r"\d{17}", key[1]) and key not in seen,
            "Invalid or repeated code",
        )
        seen.add(key)
        n = int(r["招录计划"].removesuffix(".0"))
        check(n > 0, "Nonpositive plan")
        values = areas[r["工作地点"]]
        for j, v in enumerate([1, n, *(n * ok for ok in eligibility(r))]):
            values[j] += v
    totals = list(map(sum, zip(*areas.values())))
    check(totals[:2] == [pin["count"], pin["places"]], "Unexpected count")
    check(sum(totals[2:4]) == sum(totals[4:7]) == totals[1], "Eligibility mismatch")
    return dict(
        total=totals,
        workplaces=[[name, *values] for name, values in sorted(areas.items())],
        page=pin["page"],
        url=pin["url"],
        copy=pin["copy"],
    )


def build(cache):
    pins = json.loads((DATA / "shandong-inputs.json").read_text())
    groups = {2027: {}, 2026: {}, 2025: {}}
    seen = set()
    for filename, pin in pins.items():
        year, city = pin["year"], pin["city"]
        check(
            filename == f"{city}{year}.xlsx" and city not in groups[year], "Review list"
        )
        path = cache / filename
        check(checksum(path) == pin["sha256"], "Check digest " + filename)
        [(_, grid)] = sheets(path)
        groups[year][city] = parse(grid, pin, seen)
    for year, lists in groups.items():
        expected = CITIES + ["省直"] if year == 2027 else ["烟台"]
        check(set(lists) == set(expected), "Incomplete coverage")
        groups[year] = {c: lists[c] for c in expected}
    check(
        [sum(groups[2027][c]["total"][i] for c in CITIES) for i in (0, 1)]
        == [5307, 7006],
        "Regular municipal release mismatch",
    )
    return groups


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    data = build(parser.parse_args().cache)
    path = DATA / "shandong.json"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
    tmp.replace(path)
