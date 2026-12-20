"""Regenerate public aggregates from archived university and government notices.

Run python -m scripts.history_supplement <private source directory>. Filenames and
hashes are listed in historical-inputs.json. Never store applicant lists here.
"""

from collections import defaultdict
from pathlib import Path
import argparse, hashlib, json, re
from scripts.regional_lists import DATA, clean, condition, location, sheets, add
from scripts.school_intake import row
from scripts.major_scores import parse


def pinned(folder, meta):
    f = folder / meta["file"]
    if hashlib.sha256(f.read_bytes()).hexdigest() != meta["sha256"]:
        raise ValueError(f.name)
    return f


def civil(p, year, item, folder):
    cols = {
        "江苏": (4, 10, 11),
        "天津": (1, 5, 6),
        "重庆": (2, 4, 8),
        "山西": (1, 3, 5),
        "湖北": (1, 6, 7),
    }
    a, n, e = cols[p]
    regions = defaultdict(lambda: [0] * 5)
    agencies = defaultdict(lambda: [0] * 5)
    rest = [0] * 5
    codes = set()
    extract = set()
    for src in item["files"]:
        for name, rs in sheets(pinned(folder, src)):
            t = name.strip()
            for raw in rs:
                r = [clean(v) for v in raw]
                if len(r) <= e or not r[n].isdigit():
                    continue
                if p == "湖北":
                    if t == "市生态环境局":
                        extract.add(r[4])
                        continue
                    if r[4] in codes:
                        raise ValueError((year, t, r[4]))
                    codes.add(r[4])
                agency = (
                    r[2] + "·" + r[a]
                    if p == "江苏"
                    else r[a] or (r[0] if p == "山西" else "")
                )
                if not agency or agency[0] in "=+-@" or not int(r[n]):
                    raise ValueError((p, t, agency))
                area = t if p == "江苏" and t.endswith("市") else location(p, t, r[1])
                s = r[e]
                if s == "大学专科以上" or ("高中" in s and "以上" in s):
                    b, g = 1, 0
                elif s in ("大专（仅限大专）", "大专"):
                    b, g = 0, 0
                else:
                    b, g = condition(p, s)
                num = int(r[n])
                v = [1, num, num, b * num, g * num]
                add(agencies[agency], v)
                add(regions[area] if area else rest, v)
    if not extract <= codes:
        raise ValueError(("unmatched extract", extract - codes))
    totals = [sum(v[i] for v in agencies.values()) for i in range(2)]
    if totals != [item["listings"], item["places"]]:
        raise ValueError((p, year, totals))
    files = [src["url"] for src in item["files"]]
    page = item["files"][0]["page"]
    d = dict(
        page=page,
        url=files[0] if len(files) == 1 else page,
        files=files,
        rows=[[k, *v] for k, v in sorted(agencies.items())],
    )
    if regions:
        d.update(
            cities=[[k, *v] for k, v in sorted(regions.items())], outsideCities=rest
        )
    return d


def graduate(k, y, item, folder):
    f = pinned(folder, item)
    rows = []
    scope = "applications"
    measures = ["admissions"]
    if k == "upc":
        g = [
            [clean(x) for x in r]
            for r in next(iter(sheets(f)))[1]
            if any(clean(v) for v in r)
        ]
        j = 1 if y == "2014" else 0
        dept = ""
        for r in g[2:-1]:
            dept = r[j] or dept
            rows.append(row(r[j + 2], r[j + 3], dept, a=r[5], t=r[6 if j else 4]))
        totals(rows, [4, 5], [g[-1][5], g[-1][6 if j else 4]])
        scope = "intake"
        measures = ["size", "recommended"]
    else:
        g = max(parse(f), key=len)
        if k == "cufe":
            i = 2 if int(y) <= 2012 else 3
            for r in g[1:-1]:
                name = r[0] if i == 2 else r[2]
                code = r[1] or "未列·" + name
                rows.append(row(code, name, r[0] if i == 3 else "", d=r[i], a=r[-1]))
            totals(rows, [3, 4], [g[-1][i], g[-1][-1]])
        elif k == "seu":
            for r in g:
                if len(r) == 6 and r[1] != "专业代码" and "汇总" not in r[0]:
                    rows.append(row(r[1], r[2], r[0], d=r[3], a=r[4], t=r[5]))
            measures.append("recommended")
        elif k == "shisu":
            scope = "examOnlyTotal"
            measures = ["exam", "recommended"]
            for r in g:
                if not r[0].isdigit():
                    continue
                rows.append(
                    row(
                        r[0],
                        r[1],
                        d=r[2] if r[2].isdigit() else None,
                        a=r[6],
                        t=r[5],
                        e=r[3] if r[2].isdigit() else None,
                    )
                )
        elif k == "spu" and y == "2010":
            scope = "demandOnly"
            measures = ["demandSize"]
            for r in g[1:-1]:
                rows.append(row(r[2], r[3], r[0], d=r[7], plan=r[4]))
            totals(rows, [3, 12], [g[-1][7], g[-1][4]])
        elif k == "spu":
            for r in g[3:-1]:
                if "方向" in r[3]:
                    continue
                rows.append(
                    row(r[2], r[3], r[0], d=r[4], a=r[11], t=r[5], l=r[7], plan=r[10])
                )
            totals(rows, [3, 4, 5, 9, 12], [g[-1][i] for i in [4, 11, 5, 7, 10]])
            measures.append("recommended")
    if not rows:
        raise ValueError((k, y))
    d = dict(
        name=item["name"], scope=scope, measures=measures, url=item["url"], rows=rows
    )
    if k == "cufe" and y in ("2010", "2011"):
        d.update(
            note="原表未列专业代码的方向按名称单列，未推断所属代码。",
            noteEn="Directions without a published code are kept under their own names.",
        )
    if k == "shisu":
        d.update(
            note="统考报考与统考录取按原表口径，少民骨干计划单列。缺少统考报考数的增招调剂仅计入总录取。",
            noteEn="The separate minority plan is excluded. Additional transfers without a matching application count contribute only to total intake.",
        )
    if k == "spu":
        d.update(
            note="报名总数含推免。招生计划与实际录取分列，专业下的方向不重复计算。",
            noteEn="Applications include recommendations. Plans are separate from admissions. Nested directions are excluded from programme totals.",
        )
    return d


def totals(rows, cols, printed):
    computed = [sum(r[i] or 0 for r in rows) for i in cols]
    if computed != list(map(int, printed)):
        raise ValueError((computed, printed))


def save(name, d):
    (DATA / (name + ".json")).write_text(
        json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n"
    )


def score_tables(folder):
    out = {}
    for meta in json.loads((DATA / "score-history-inputs.json").read_text()):
        g = parse(pinned(folder, meta))[meta["table"]]
        bands = []
        prev = 0
        last = 751
        for label, n, m in g[1:]:
            if label == "分数段":
                continue
            scores = list(map(int, re.findall(r"\d+", label)))
            hi = 750 if "以上" in label or ">=" in label else scores[0]
            lo = scores[-1]
            if not (0 <= lo <= hi < last and int(n) + prev == int(m)):
                raise ValueError((label, n, m))
            bands.append([lo, hi, int(m)])
            last = lo
            prev = int(m)
        if prev != meta["total"]:
            raise ValueError(meta["track"])
        region = out.setdefault(str(meta["year"]), {}).setdefault(
            meta["region"],
            dict(
                max=750,
                mode="3+综合",
                paper=meta["paper"],
                paperUrl=meta["paperUrl"],
                tracks={},
            ),
        )
        region["tracks"][meta["track"]] = dict(
            bands=bands, url=meta["url"], excludesBonus=meta["region"] == "广东"
        )
    return out


def shanghai(folder):
    import subprocess

    out = {}
    for year, meta in json.loads(
        (DATA / "shanghai-score-inputs.json").read_text()
    ).items():
        path = pinned(folder, meta)
        text = subprocess.check_output(["pdftotext", "-raw", str(path), "-"]).decode()
        rows = []
        previous = 0
        for line in text.splitlines():
            m = re.fullmatch(r"(\d{3})(分及以上)? +(\d+) +(\d+)", line.strip())
            if not m:
                continue
            score, n, cum = map(int, (m[1], m[3], m[4]))
            if (
                (not rows) != bool(m[2])
                or (rows and rows[-1][0] != score + 1)
                or previous + n != cum
            ):
                raise ValueError((year, score))
            rows.append([score, 660 if not rows else score, cum])
            previous = cum
        if previous != meta["total"]:
            raise ValueError(year)
        out[year] = {"综合": {"bands": rows, "url": meta["url"]}}
    return out


def build(folder):
    save("shanghai-scores", shanghai(folder))
    from scripts.major_scores import rebuild

    rebuild(folder, "paired-history-inputs", "score-expansion")
    save("score-additions", score_tables(folder))
    pins = json.loads((DATA / "historical-inputs.json").read_text())
    for category, func, target in [
        ("graduate", graduate, "graduate-history"),
        ("civil", civil, "jobs-history"),
    ]:
        out = {}
        for p, years in pins[category].items():
            for year, item in years.items():
                print(p, year, flush=True)
                out.setdefault(p, {})[year] = func(p, year, item, folder)
        save(target, out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    build(parser.parse_args().folder)
