"""Import reviewed, cached HTML and CSV releases. Input archives stay outside the repo."""

import argparse
import csv
import json
import re
from pathlib import Path
from bs4 import BeautifulSoup

if __package__:
    from .scores import (
        G3,
        HF,
        REVISION,
        TRACK,
        SLUG,
        NAMES,
        DATA,
        normalize,
        parse_table,
        check,
    )
else:
    from scores import (
        G3,
        HF,
        REVISION,
        TRACK,
        SLUG,
        NAMES,
        DATA,
        normalize,
        parse_table,
        check,
    )

PAPERS = {
    2017: "https://gaokao.eol.cn/news/201612/t20161227_1479436.shtml",
    2018: "https://mianyang.xdf.cn/middleschool/gz/gkzx/201806/8416191.html",
    2019: "https://gaokao.eol.cn/shiti/zhenti/201906/t20190609_1663001.shtml",
    **{
        y: f"https://gaokao.eol.cn/e_html/gk/gkst/{y}st.shtml"
        for y in range(2020, 2024)
    },
}


def metadata(year, name):
    # Core paper series. Do not infer a paper for the rest of the country
    # from the early Guangxi-only archive.
    if year < 2017:
        paper = None
        if name == "广西":
            paper = "大纲" if year <= 2014 else "II" if year == 2015 else "III"
        return dict(
            paper=paper,
            mode="3+综合" if paper else None,
            max=750 if paper else None,
            tracks={"理科": None, "文科": None},
        )
    unified = (
        name in ("上海", "浙江")
        or year >= 2020
        and name in ("北京", "天津", "山东", "海南")
    )
    split = year >= 2021 and name in "河北 辽宁 江苏 福建 湖北 湖南 广东 重庆".split()
    if (
        name in ("北京", "天津", "上海")
        or name == "江苏"
        and year < 2021
        or name == "浙江"
        and year < 2023
    ):
        paper = name
    elif year < 2021:
        if name == "山东" and year == 2017:
            paper = "鲁混"
        elif year == 2020 and name in ("山东", "海南"):
            paper = "新I" if name == "山东" else "新II"
        elif name in "安徽 湖北 福建 湖南 山西 河北 江西 广东 河南 山东".split():
            paper = "I"
        elif name in "云南 四川 广西 贵州".split() or year >= 2018 and name == "西藏":
            paper = "III"
        else:
            paper = "II"
    elif name in "山东 广东 湖南 湖北 河北 江苏 福建".split() or name == "浙江":
        paper = "新I"
    elif (
        name in ("海南", "辽宁", "重庆")
        or year == 2023
        and name in "云南 西藏 山西 安徽 吉林 黑龙江".split()
    ):
        paper = "新II"
    elif name in "四川 广西 贵州 云南 西藏".split():
        paper = "甲"
    else:
        paper = "乙"
    tracks = (
        ["综合"] if unified else ["物理类", "历史类"] if split else ["理科", "文科"]
    )
    maximum = (
        480
        if name == "江苏" and year < 2021
        else {"上海": 660, "海南": 900}.get(name, 750)
    )
    return dict(
        paper=paper,
        mode="3+3" if unified else "3+1+2" if split else "3+综合",
        max=maximum,
        tracks=dict.fromkeys(tracks),
    )


def classic(path, key):
    rows = []
    count = 1
    if 2012 <= int(key[:4]):
        raw = (path / (key + ".htm")).read_text()
        pages = re.search(r'var _PAGE_COUNT\s*=\s*"(\d+)"', raw)
        if pages:
            count = int(pages[1])
    for i in range(count):
        raw = (path / (key + ("_" + str(i) if i else "") + ".htm")).read_text()
        h = BeautifulSoup(raw, "html.parser")
        for r in h.select("tr"):
            if r.select_one("tr"):
                continue
            values = r.get_text(" ", strip=True).split()
            if len(values) not in (3, 4) or not all(v.isdigit() for v in values):
                continue
            s, n, cum = map(int, values[:3])
            if key.startswith("2006"):
                cum += n - 1  # third column is first rank that year
            if len(values) == 4:
                check(int(values[3]) == cum - n + 1, "Wrong first rank")
            rows.append((str(s), n, cum))
    return normalize(rows, 750)


# File order of ordinary tracks, science then humanities. Separate specialty
# and vocational series must not enter the cumulative totals.
ORDER = {
    2017: {"广东": (1, 0), "四川": (1, 0), "云南": (1, 0)},
    2018: {"广东": (1, 0), "四川": (1, 0), "云南": (1, 0), "广西": (1, 0)},
    2019: {"广东": (1, 0), "四川": (1, 0), "云南": (1, 0), "甘肃": (1, 0)},
    2020: {
        "北京": (0,),
        "上海": (0,),
        "天津": (1,),
        "河北": (2, 3),
        "内蒙古": (2, 0),
        "吉林": (0, 3),
        "河南": (1, 0),
        "黑龙江": (1, 0),
        "山西": (1, 0),
        "广西": (0, 2),
    },
}


def legacy_csv(path, year, name, meta):
    with path.open(encoding="utf-8-sig") as f:
        raw = list(csv.DictReader(f))
    check(
        all(
            int(r["year"]) == year
            and r["province"] in [name, "内蒙" if name == "内蒙古" else name]
            for r in raw
        ),
        "Wrong scope",
    )
    labels = list(meta["tracks"])
    if raw[0]["category"] in labels:
        for label in labels:
            # These releases contain contradictions within the central range
            # (Anhui at 510/412, Fujian humanities at 509). Omit those tracks.
            if (year, name) == (2017, "安徽") or (year, name, label) == (
                2019,
                "福建",
                "文科",
            ):
                continue
            # Historical labelled files often pad both tails. Keep validated
            # central points only, with a single explicitly grouped upper tail.
            tab = {
                int(float(r["score"])): r
                for r in raw
                if r["category"] == label and r["cumulative_count"]
            }
            rows = [
                (
                    "601-750",
                    int(tab[601]["cumulative_count"]),
                    int(tab[601]["cumulative_count"]),
                )
            ]
            for s in range(600, 399, -1):
                row = tab[s]
                rows.append(
                    (str(s), int(row["segment_count"]), int(row["cumulative_count"]))
                )
            yield label, normalize(rows, meta["max"])
        return
    parts = []
    prev = 0
    for r in raw:
        if not r["cumulative_count"]:
            continue
        total = int(r["cumulative_count"])
        if not parts or total < prev:
            parts.append([])
        score = r["score_range"]
        if "-" in score:
            ends = sorted(map(int, score.split("-")))
            score = f"{ends[0]}-{ends[1]}"
        parts[-1].append((score, None, total))
        prev = total
    for track, idx in zip(
        labels, ORDER[year].get(name, range(len(labels))), strict=True
    ):
        rows = parts[idx]
        if (year, name, track) == (2020, "吉林", "文科"):
            check(
                rows[-1][0] == "0-100" and rows[-2][0] == "100", "Check Jilin overlap"
            )
            rows = rows[:-1]
        if year == 2017 and name in ("云南", "广东"):
            check(len(rows) > 85, "Short table")
            # The source uses five-point bands. Preserve both endpoints.
            if name == "广东":
                check(
                    rows[-1][0] == "0-153" and rows[-2][0] == "150-154",
                    "Check Guangdong overlap",
                )
                rows = rows[:-1]
            bands = []
            last = 751
            for score, _, total in rows:
                lo, hi = int(score.split("-")[0]), int(score.split("-")[-1])
                check(
                    lo <= hi and hi + 1 == last and lo >= 0,
                    "Noncontiguous five-point bands",
                )
                last = lo
                bands.append([lo, hi, total])
            yield track, bands
        else:
            yield track, normalize(rows, meta["max"])


def build(base, gx):
    papers = {
        **{
            y: "https://gaokao.eol.cn/guang_xi/dongtai/201406/t20140609_1128864.shtml"
            for y in range(2006, 2015)
        },
        2015: "https://gaokao.com/e/20150310/54fe6bd67b7dd.shtml",
        2016: "https://www.xinhuanet.com/politics/2016-06/09/c_129048594.htm",
        **PAPERS,
    }
    links = json.loads((DATA / "guangxi-sources.json").read_text())
    years = {}
    for year in range(2006, 2024):
        group = years[year] = {}
        for name, slug in SLUG.items():
            m = group[name] = metadata(year, name)
            if year < 2017 and name != "广西":
                continue
            if year >= 2021 and name in ("新疆", "西藏"):
                continue
            if 2017 <= year <= 2020:
                f = base / str(year) / (slug + ".csv")
                if not f.exists() or name == "山东":
                    continue
                url = f"{HF}/resolve/{REVISION}/data/{year}/{slug}/score-range.csv"
                for track, bands in legacy_csv(f, year, name, m):
                    m["tracks"][track] = dict(url=url, bands=bands)
                continue
            for track in m["tracks"]:
                if year < 2017:
                    key = str(year) + ("L" if track == "理科" else "W")
                    url = links[key]
                    bands = classic(gx, key)
                else:
                    file = f"{slug}-{year}-{TRACK[track]}.html"
                    url = G3 + file
                    raw = (base / file).read_text()
                    rows = list(parse_table(raw, str(year), name, track))
                    if name == "云南":
                        if year == 2023:
                            check(
                                rows[-2][0] == "109-100" and rows[-1][0] == "0-100",
                                "Check Yunnan overlap",
                            )
                            rows.pop()
                        for i, (score, n, total) in enumerate(rows):
                            if "-" in score:
                                rows[i] = (
                                    "-".join(
                                        map(str, sorted(map(int, score.split("-"))))
                                    ),
                                    n,
                                    total,
                                )
                    if (year, name, track) == (2023, "湖南", "历史类"):
                        check(
                            rows[-1] == ("0-100", 1165, 159489)
                            and rows[-2][2] == 158323,
                            "Review revised Hunan total",
                        )
                        rows.pop()
                    bands = normalize(rows, m["max"])
                m["tracks"][track] = dict(url=url, bands=bands)
        print(
            year,
            sum(any(m["tracks"].values()) for m in group.values()),
            sum(
                len(t["bands"])
                for m in group.values()
                for t in m["tracks"].values()
                if t
            ),
        )
    return dict(years=years, papers=papers)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("base", type=Path)
    p.add_argument("gx", type=Path)
    a = p.parse_args()
    data = build(a.base, a.gx)
    (DATA / "score-history.json").write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
