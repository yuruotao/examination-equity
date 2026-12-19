"""Build the public Gaokao score archive from aggregate tables only."""
import argparse
import csv
import json
import re
import subprocess
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from bs4 import BeautifulSoup

if __package__:
    from .refresh import ALLOWED, DATA, NAMES, check, fetch
else:
    from refresh import ALLOWED, DATA, NAMES, check, fetch

REVISION = "1c3163056dd8c83329bb50c5e00061676aa37821"
HF = "https://huggingface.co/datasets/choucsan/Gaokao-Compass-11M"
XJ = "https://aisou.yydl.com/tools/yifenyiduan/xinjiang.html"
G3 = "https://www.gaosan5.com/rank/"
SLUG = dict(zip(NAMES, (
    "beijing tianjin hebei shanxi neimenggu liaoning jilin heilongjiang shanghai jiangsu zhejiang "
    "anhui fujian jiangxi shandong henan hubei hunan guangdong guangxi hainan chongqing sichuan "
    "guizhou yunnan xizang shaanxi gansu qinghai ningxia xinjiang").split(), strict=True))
TRACK = dict(zip("物理类 历史类 综合 理科 文科".split(), "wuli lishi zonghe like wenke".split()))
PAPER_LINKS = {
    "2024": "https://gaokao.eol.cn/e_html/gk/gkst/2024st.shtml",
    "2025": "https://gaokao.eol.cn/e_html/gk/gkst/2025st.shtml",
    "2026": "https://kaosj.com/topics/2026-gaokao/",
}
OUT = DATA / "scores.json"


def format_for(year, region):
    local = region in ("北京", "天津", "上海")
    first = region in "河北 江苏 浙江 安徽 福建 江西 山东 河南 湖北 湖南 广东".split()
    special = year == "2024" and region == "西藏"
    a = year == "2024" and region in "四川 陕西 内蒙古 青海 宁夏".split()
    traditional = a or region in ("新疆", "西藏") or (
        year == "2024" and region in ("河南", "山西", "云南"))
    combined = local or region in ("山东", "浙江", "海南")
    paper = region if local else "混合" if special else "甲" if a else "I" if first else "II"
    mode = "3+3" if combined else "3+综合" if traditional else "3+1+2"
    tracks = ["综合"] if combined else ["理科", "文科"] if traditional else ["物理类", "历史类"]
    return {"paper": paper, "mode": mode, "max": {"上海": 660, "海南": 900}.get(region, 750),
            "tracks": dict.fromkeys(tracks)}


def normalize(rows, maximum):
    """Keep actual band endpoints. Derive counts only from contiguous cumulative ranks."""
    result = []
    last, prev = maximum + 1, 0
    for label, n, cumulative in rows:
        match = re.fullmatch(r"(\d+)(?:[-~](\d+)|(及以上|分以上))?", label)
        check(match, "Unexpected score label " + label)
        lo = int(match[1])
        hi = maximum if match[3] else int(match[2] or lo)
        check(0 <= lo <= hi < last, "Overlapping scores " + label)
        check(prev <= cumulative <= 2000000, "Invalid cumulative count")
        if n is None:
            check(last == hi + 1, "Cannot infer count across gap")
        else:
            check(cumulative - prev == n, "Inconsistent segment count " + label)
        result.append([lo, hi, cumulative])
        last, prev = lo, cumulative
    check(len(result) > 150 and prev > 1000, "Incomplete series")
    return result


def source(year, region, track):
    slug = SLUG[region]
    if region == "西藏":
        return None
    if region == "新疆" and year == "2026":
        return XJ
    if year == "2026" or region == "青海" or (
        year == "2024" and region in ("海南", "山东", "河北", "陕西")) or (
        year == "2025" and region in ("山西", "江苏")):
        return f"{G3}{slug}-{year}-{TRACK[track]}.html"
    return f"{HF}/resolve/{REVISION}/data/{year}/{slug}/score-range.csv"


def integer(value):
    check(re.fullmatch(r"\d+(?:\.0+)?", value), "Invalid number")
    return int(value.split(".")[0])


def historical(path, year, region, meta):
    # Several CSV files lose the track headings. Split only on reviewed cumulative resets.
    parts = []
    prev = 0
    with path.open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            check(r["year"] == year and {"内蒙": "内蒙古"}.get(r["province"], r["province"]) == region, "Wrong CSV region or year")
            if not r["cumulative_count"] and not r["score_range"]:
                continue
            total = integer(r["cumulative_count"])
            if not parts or total < prev:
                parts.append([])
            n = r["segment_count"]
            parts[-1].append((r["score_range"], integer(n) if n not in ("", "<NA>") else None,
                              total, r["category"]))
            prev = total
    if year == "2024" and region in ("北京", "天津", "上海"):
        # The second sequence is a separate three-subject vocational score.
        check(len(parts) == 2 and integer(parts[1][0][0].split("-")[0]) <= 450, "Check scope")
        parts = parts[:1]
    if year == "2024" and region == "新疆":
        check(len(parts) == 4 and parts[:2] == parts[2:], "Expected exact duplicates")
        parts = parts[:2]
    tracks = list(meta["tracks"])
    if year == "2024" and region in ("黑龙江", "内蒙古", "山西"):
        tracks.reverse()
    for track, rows in zip(tracks, parts, strict=True):
        check(all(row[3] in (track, "", "<NA>") for row in rows), "Wrong subject")
        yield track, [row[:3] for row in rows]


def parse_table(html, year, region, track):
    page = BeautifulSoup(html, "html.parser")
    title = page.title.get_text(strip=True) if page.title else ""
    check(all(part in title for part in (year, region, "一分一段", track)), "Unexpected title " + title)
    if region == "新疆":
        tables = page.select("table")
        check(len(tables) == 2 and "理科、文科" in title, "Unexpected Xinjiang layout")
        for row in tables[track == "文科"].select("tr")[1:]:
            label, n, cumulative = [c.get_text(strip=True) for c in row.select("td")]
            yield label, integer(n), integer(cumulative)
    else:
        for row in page.select(".tbl .rm:not(.hd)"):
            label, n, ranks = [c.get_text(strip=True) for c in row.select("span")]
            start, end = map(integer, ranks.split("-"))
            check(end - start == max(0, integer(n) - 1), "Inconsistent ranks")
            yield label, integer(n), end


def build(cache):
    # Public, pinned dataset download. The two HTML sources share the site's rate limiter.
    ALLOWED.update({"www.gaosan5.com", "aisou.yydl.com"})
    archive = {}
    for year in PAPER_LINKS:
        archive[year] = {}
        for region in NAMES:
            meta = format_for(year, region)
            archive[year][region] = meta
            slug = SLUG[region]
            try:
                for track in meta["tracks"]:
                    url = source(year, region, track)
                    if not url:
                        continue
                    if url.startswith(HF):
                        path = cache / year / (slug + ".csv")
                        if not path.exists():
                            path.parent.mkdir(parents=True, exist_ok=True)
                            subprocess.run(["curl", "-fsSL", "--proto", "=https", "--max-time", "40",
                                            "--max-filesize", "1200000", url, "-o", str(path)], check=True)
                        for name, rows in historical(path, year, region, meta):
                            meta["tracks"][name] = {"url": url, "bands": normalize(rows, meta["max"])}
                        break
                    path = cache / ("xj26.html" if url == XJ else url.split("/")[-1])
                    if not path.exists():
                        path.write_text(fetch(url), encoding="utf-8")
                    rows = parse_table(path.read_text(encoding="utf-8"), year, region, track)
                    meta["tracks"][track] = {"url": url, "bands": normalize(rows, meta["max"])}
            except Exception as e:
                raise ValueError(f"{year} {region} {track}: {e}") from e
    return {"papers": PAPER_LINKS, "years": archive}


def extension(previous, incoming):
    """Only allow additional lower bands with an unchanged published prefix."""
    check(incoming[:len(previous)] == previous, "Scores changed or removed, review manually")
    check(len(incoming) == len(previous) or incoming[len(previous)][1] == previous[-1][0] - 1,
          "New bands leave a gap")
    return incoming


def refresh():
    # Rotate over a quarter of the latest cycle per run, with a hard time budget.
    archive = json.loads(OUT.read_text(encoding="utf-8"))
    ALLOWED.update({"www.gaosan5.com", "aisou.yydl.com"})
    year = max(PAPER_LINKS)
    today = date.today()
    group = (2 * today.month + int(today.day >= 17)) % 4
    cache = {}
    start = monotonic()
    for i, region in enumerate(NAMES):
        if i % 4 != group or monotonic() - start >= 105:
            continue
        meta = archive["years"][year][region]
        for track, table in meta["tracks"].items():
            if table is None:
                continue
            url = source(year, region, track)
            check(url == table["url"] and url.startswith((G3, XJ)), "Unreviewed source")
            try:
                if url not in cache:
                    cache[url] = fetch(url)
                rows = parse_table(cache[url], year, region, track)
                new = normalize(rows, meta["max"])
                table["bands"] = extension(table["bands"], new)
                print("Checked", year, region, track, len(new))
            except (ValueError, subprocess.SubprocessError, OSError) as e:
                print(f"::warning::Kept {year} {region} {track}. {e}")
    return archive


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, help="Private cache of downloaded inputs")
    parser.add_argument("--refresh", action="store_true", help="Check a rotating set of the latest tables")
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        archive = refresh() if args.refresh else build(args.cache or Path(temp))
    OUT.write_text(json.dumps(archive, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
