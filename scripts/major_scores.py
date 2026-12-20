"""Aggregate university disclosures locally. Keep originals out of the repository."""

import argparse, hashlib, json, re, statistics
from collections import defaultdict
from pathlib import Path
from bs4 import BeautifulSoup

DATA = Path(__file__).resolve().parents[1] / "data"


def clean(s):
    return re.sub(r"\s+", "", s)


def pinned(folder, key, meta):
    p = Path(folder) / (key + ".html")
    if hashlib.sha256(p.read_bytes()).hexdigest() != meta["sha256"]:
        raise ValueError(key)
    return parse(p)


def grid(tb):
    data = []
    spans = {}
    for tr in tb.select("tr"):
        if tr.find("tr"):
            continue
        cells = tr.find_all(["th", "td"], recursive=False)
        if not cells:
            continue
        row = []
        i = len(data)
        for cell in cells:
            while (i, len(row)) in spans:
                row.append(spans[i, len(row)])
            val = clean(cell.get_text())
            for _ in range(min(int(cell.get("colspan") or "1"), 80)):
                for j in range(1, min(int(cell.get("rowspan") or "1"), 5000)):
                    spans[i + j, len(row)] = val
                row.append(val)
        while (i, len(row)) in spans:
            row.append(spans[i, len(row)])
        data.append(row)
    return data


def parse(f):
    html = f.read_bytes()
    if not re.search("tr[ >]", html.decode(errors="ignore"), re.I):
        return []
    s = BeautifulSoup(html, "lxml")
    return [
        a
        for t in s.find_all("table")
        if not t.find("table") and len((a := grid(t))) > 4
    ]


def scheme(g):
    for i, r in enumerate(g[:8]):
        idx = lambda pat: next(
            (j for j, x in enumerate(r) if re.fullmatch(pat, x)), None
        )
        w = idx(r"(?:考生)?初试(?:总成绩|总分|成绩|分数|分|总分数)(?:[（(].*)?")
        v = idx(r"(?:考生)?复试(?:总成绩|总分|成绩|分数|分|总分数)(?:[（(].*)?")
        if w is None or v is None:
            continue
        m = idx(
            r"(?:考生)?(?:复试|报考|拟录取|录取|拟录|考试|招生)?(?:专业|学科)(?:名称|信息|/方向|代码及名称|名|领域)?"
        )
        d = idx(
            r"学院意见|学院录取意见|录取建议|是否拟录取|录取结果|是否录取|拟录取意见|拟录取结果|拟录取状态|录取意见|建议录取|录取情况|拟录取情况|拟录取|录取状态"
        )
        if d is None:
            d = idx("公示备注|备注")
        c = idx(
            r"(?:考生)?(?:复试|报考|拟录取|录取|拟录|考试|招生)?(?:专业|学科)(?:代码|码)"
        )
        if m is None:
            continue
        if m + 1 < len(r) and r[m + 1] == r[m]:
            c = m
            m += 1
        return i, m, w, v, d, c


def val(z):
    try:
        return float(z)
    except:
        return None


def ranks(x):
    order = sorted(range(len(x)), key=x.__getitem__)
    result = [0.0] * len(x)
    i = 0
    while i < len(x):
        j = i + 1
        while j < len(x) and x[order[j]] == x[order[i]]:
            j += 1
        for k in order[i:j]:
            result[k] = (i + j - 1) / 2
        i = j
    return result


def corr(a, b):
    if min(a) == max(a) or min(b) == max(b):
        return None
    return round(statistics.correlation(a, b), 4)


def summary(pairs):
    n = len(pairs)
    if n < 5:
        return
    x, y, _ = zip(*pairs)
    u, v = ranks(x), ranks(y)
    out = dict(
        n=n,
        written=round(statistics.mean(x), 2),
        retest=round(statistics.mean(y), 2),
        rho=corr(u, v),
        shift=round(sum(abs(a - b) for a, b in zip(u, v)) * 100 / (n * (n - 1)), 2),
    )
    both = [p for p in pairs if p[2] is not None]
    yes = sum(p[2] for p in both)
    if min(yes, len(both) - yes) >= 5:
        a, b, c = zip(*both)
        out.update(decisions=len(c), yes=yes, rWritten=corr(a, c), rRetest=corr(b, c))
    return out


def aggregate(tables):
    groups = defaultdict(list)
    for g in tables:
        z = scheme(g)
        if not z:
            continue
        i, m, w, v, d, c = z
        h = g[i]
        if h.count(h[v]) != 1 or h.count(h[w]) != 1:
            continue
        dept = next(
            (
                j
                for j, a in enumerate(h)
                if a in ("学院", "报考学院", "院系名称", "培养单位", "报考院系所名称")
            ),
            None,
        )
        for row in g[i + 1 :]:
            if len(row) != len(h):
                continue
            a, b = val(row[w]), val(row[v])
            if a is None or b is None or not (0 < a <= 500 and 0 < b <= 1000):
                continue
            name = row[m]
            code = row[c] if c is not None else ""
            if s := re.match(r"^\[?([0-9]{4}[0-9A-Z]{2})[\]|\-：:]*", name):
                code = s[1]
                name = name[s.end() :]
            if not re.fullmatch("[0-9]{4}[0-9A-Z]{2}", code):
                code = ""
            unit = row[dept] if dept is not None else ""
            if (
                not re.search("[一-龥]", name)
                or len(name) > 90
                or re.search(r"\d{7}|姓名|[=@]", unit + name)
            ):
                continue
            flag = row[d] if d is not None else ""
            if d is not None and "备注" in h[d] and flag in ("是", "否"):
                flag = ""
            result = (
                1
                if flag in ("是", "录取", "拟录取", "同意录取", "建议录取")
                else 0 if flag in ("否", "不录取", "未录取", "不予录取") else None
            )
            groups[unit, code, name, h[w], h[v]].append((a, b, result))
    return [
        dict(unit=u, code=c, major=m, firstLabel=w, secondLabel=v, **data)
        for (u, c, m, w, v), pairs in groups.items()
        if (data := summary(pairs))
    ]


def rebuild(folder, manifest="score-sources", output="major-scores"):
    out = []
    for k, meta in json.loads((DATA / (manifest + ".json")).read_text()).items():
        from scripts.score_pdfs import read

        rows = (
            read(folder, k, meta)
            if "layout" in meta
            else aggregate(pinned(folder, k, meta))
        )
        if not rows:
            raise ValueError(k)
        out.append({**{a: b for a, b in meta.items() if a != "sha256"}, "rows": rows})
    (DATA / (output + ".json")).write_text(
        json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder")
    rebuild(p.parse_args().folder)
