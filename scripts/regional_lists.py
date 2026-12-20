"""Read reviewed public provincial job schedules. Keep only aggregate counts."""

import re, json, hashlib, argparse
from pathlib import Path
from collections import defaultdict
from scripts.local_exams import sheets

DATA = Path(__file__).resolve().parents[1] / "data"
COLUMNS = {
    "重庆": (2, 4, 8, 1),
    "宁夏": (1, 5, 7, None),
    "山西": (1, 3, 5, None),
    "新疆": (2, 7, 11, None),
    "云南": (1, 10, 16, None),
    "贵州": (1, 11, 12, 0),
    "黑龙江": (0, 5, 7, None),
    "江西": (2, 7, 10, None),
    "海南": (2, 7, 9, 5),
}


def clean(x):
    if x == None:
        return ""
    if isinstance(x, float) and x.is_integer():
        return str(int(x))
    return re.sub(r"\s+", "", str(x))


def condition(p, s):
    if "本科" in s or "专科及以上" in s or "大专及以上" in s:
        return (1, 0)
    if "研究生" in s or "硕士" in s or "博士" in s:
        return (0, 1)
    # Hunan gives a minimum qualification. Chongqing also has an exact associate-only entry.
    if p == "湖南" and s in ["高中、中专", "高中或中专", "专科", "大学专科", "大专"]:
        return (1, 0)
    if p == "重庆" and s == "专科":
        return (0, 0)
    raise ValueError((p, s))


def location(p, t, area):
    if p == "重庆":
        return area if area.endswith(("区", "县")) else None
    if p == "海南":
        return area if area not in ("省直", "海南省") else None
    if p == "贵州":
        return area if area != "省直" else None
    if p == "山西":
        return t if not t.startswith("省直") and "系统" not in t else None
    if p == "新疆":
        return t if not t.startswith("自治区") else None
    if p == "湖南":
        for (
            name
        ) in "长沙 衡阳 株洲 湘潭 邵阳 岳阳 常德 张家界 益阳 郴州 永州 怀化 娄底 湘西".split():
            if t in (name, name + "市", name + "州", name + "自治州") or area == name:
                return name
    return None


def positions(p, y, t, grid):
    if p == "湖南":
        h = next(r for r in grid[:6] if "招录人数" in r)
        a, n, e, c = (
            1,
            h.index("招录人数"),
            h.index("最低学历要求"),
            0 if y >= 2025 and t == "市州及以下机关" else None,
        )
    else:
        a, n, e, c = COLUMNS[p]
    sex_col = (
        next(
            (i for r in grid[:6] for i, v in enumerate(r) if v in ("性别", "性别要求")),
            None,
        )
        if p in ("湖南", "海南", "云南")
        else None
    )
    workplace = None
    previous = None
    for i, r in enumerate(grid):
        # Xinjiang changes columns between sections even on the same worksheet.
        if p == "新疆":
            if "录用人数" in r:
                n, e, workplace = (
                    r.index("录用人数"),
                    r.index("学历"),
                    r.index("工作地点"),
                )
                continue
            if not r[0].isdigit() and not r[1].isdigit():
                continue
            if not r[1].isdigit() or not r[n].isdigit():
                raise ValueError((p, y, t, i))
        if not r[n].isdigit():
            if r[n] and i >= 6 and r[n] != "录用人数":
                raise ValueError((p, y, t, i))
            continue
        if p == "宁夏" and i == len(grid) - 1 and not r[4]:
            continue
        name = r[a]
        if (
            not name
            and p == "湖南"
            and y <= 2021
            and t in ("省直", "省直机关")
            and not r[0]
        ):
            name = previous
        if not name or re.match("^[=+@-]", name) or int(r[n]) < 1:
            raise ValueError((p, y, t, i, name))
        previous = name
        num = int(r[n])
        b, g = condition(p, r[e])
        sex = None if sex_col is None else ["不限", "男", "女"].index(r[sex_col])
        yield name, location(p, t, r[c] if c != None else ""), [
            1,
            num,
            num,
            b * num,
            g * num,
        ], (r[workplace] if workplace is not None else None), sex


def add(target, values):
    for i, v in enumerate(values):
        target[i] += v


def build(cache):
    pins = json.loads((DATA / "regional-inputs.json").read_text())
    out = {}
    for p, years in pins.items():
        for y, item in years.items():
            agencies = defaultdict(lambda: [0] * 5)
            areas = defaultdict(lambda: [0] * 5)
            rest = [0] * 5
            sites = defaultdict(lambda: [0] * 5)
            eligibility = defaultdict(lambda: [0] * 3)
            for name, meta in item["files"].items():
                f = cache / name
                if hashlib.sha256(f.read_bytes()).hexdigest() != meta["sha256"]:
                    raise ValueError(name)
                for title, rs in sheets(f):
                    if p == "新疆" and title.strip() == "选调生":
                        continue
                    grid = [
                        [clean(v) for v in r] for r in rs if any(clean(x) for x in r)
                    ]
                    if not grid:
                        continue
                    for a, loc, v, site, sex in positions(
                        p, int(y), title.strip(), grid
                    ):
                        add(agencies[a], v)
                        if site:
                            add(sites[site], v)
                        if sex is not None:
                            eligibility[loc or "其他"][sex] += v[1]
                        add(areas[loc] if loc else rest, v)
            for i, key in enumerate(["listings", "places"]):
                if (
                    sum(r[i] for r in agencies.values()) != item[key]
                    or sum(r[i] for r in areas.values()) + rest[i] != item[key]
                ):
                    raise ValueError((p, y, key))
            d = dict(
                url=(
                    next(iter(item["files"].values()))["url"]
                    if len(item["files"]) == 1
                    else item["page"]
                ),
                page=item["page"],
                rows=[[k, *r] for k, r in sorted(agencies.items())],
                files=[z["url"] for z in item["files"].values()],
            )
            if p == "新疆":
                if sum(v[1] for v in sites.values()) != item["places"]:
                    raise ValueError((p, y, "workplaces"))
                d["sites"] = [[k, *r] for k, r in sorted(sites.items())]
            if p in ("湖南", "海南", "云南"):
                if sum(sum(v) for v in eligibility.values()) != item["places"]:
                    raise ValueError((p, y, "sex"))
                d["eligibility"] = [[k, *r] for k, r in sorted(eligibility.items())]
            if areas:
                d.update(
                    cities=[[k, *r] for k, r in sorted(areas.items())],
                    outsideCities=rest,
                )
            out.setdefault(p, {})[y] = d
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cache", type=Path)
    result = build(ap.parse_args().cache)
    (DATA / "regional-lists.json").write_text(
        json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
