"""Parse reviewed university tables. Run python -m scripts.university_archive DIRECTORY."""

import re, json, argparse
from collections import defaultdict
from scripts.school_intake import row, num
from scripts.major_scores import DATA, pinned, grid, BeautifulSoup, Path


def totals(rows, indices, expected):
    for i, t in zip(indices, expected):
        v = sum(r[i] or 0 for r in rows)
        if t and v != int(t):
            raise ValueError((i, v, t))


def pdf_tables(folder, key, m):
    import subprocess, hashlib

    p = Path(folder) / (key + ".pdf")
    if hashlib.sha256(p.read_bytes()).hexdigest() != m["sha256"]:
        raise ValueError(key)
    t = subprocess.check_output(["pdftotext", "-layout", str(p), "-"]).decode()
    rows = []
    year = m["years"][0]
    if m["id"] == "ucass":
        t = re.sub(r"运动\s*\n\s*学术型", "运动 学术型", t)
        for line in t.splitlines():
            p = re.search(
                r"\b(\d{4}[A-Z0-9]{2})\s+(\S+)\s+(?:学术型|专业型)\s+(.*?)\s*(非?全日制)\s+([0-9 ]+)$",
                line,
            )
            if not p:
                continue
            code, name, track, mode, nums = p.groups()
            d, e = nums.split()[-2:]
            rows.append(row(code, name, track + " · " + mode, d, e=e))
        if len(rows) != 159:
            raise ValueError(len(rows))
    elif m["id"] == "usst":
        for line in t.splitlines():
            p = re.search(
                r"(\d{4}[A-Z0-9]{2})\s*(.+?)\s+(\d+) +(\d+) +(\d+) +\d+\s*$", line
            )
            if p:
                code, name, d, a, f = p.groups()
                rows.append(row(code, name, "", d, a, f=f))
        if len(rows) != len(re.findall(r"\b\d{4}[A-Z0-9]{2}\b", t)):
            raise ValueError(len(rows))
    elif m["id"] == "spu":
        for line in t.splitlines():
            p = re.search(r"(\d{4}[A-Z0-9]{2})\s+(\S+)\s+(.*?)\s*(\d+)\s*$", line)
            if p:
                code, name, track, d = p.groups()
                rows.append(
                    row(
                        code,
                        name,
                        (
                            re.split(r"\s{2,}", track)[0]
                            if not track[0:1].isdigit() or "方向" in track
                            else ""
                        ),
                        d,
                    )
                )
        totals(rows, [3], [2195])
    return [(year, rows)]


def extract(folder, key, m):
    year = m["years"][0]
    if m.get("pdf"):
        return pdf_tables(folder, key, m)
    g = max(pinned(folder, key, m), key=len)
    out = []
    id = m["id"]
    if id == "fudan" and year == 2008:
        return [
            (
                year,
                [
                    row(r[0], r[0], "", r[1], r[2])
                    for r in g[2:]
                    if r[0] and (r[1].isdigit() or r[2].isdigit())
                ],
            )
        ]
    if id == "fudan":
        for start in (2, 6, 10):
            y = int(g[1][start][:4])
            rows = []
            if y not in m["years"]:
                continue
            for r in g[4:]:
                nums = r[start : start + 3]
                if "合计" in r[:2]:
                    totals(rows, [3, 4, 5], nums)
                    break
                if r[0] and any(nums):
                    rows.append(row(*r[:2], m["track"], *nums))
            out.append((y, rows))
        return out
    rows = []
    if id == "sufe":
        # Some departments publish a single demand cell spanning several codes.
        # Preserve the whole block when summing intake or measuring disparity.
        doc = BeautifulSoup((Path(folder) / (key + ".html")).read_bytes(), "lxml")
        tb = max(doc.select("table"), key=lambda t: len(t.select("tr")))
        for i, c in enumerate(tb.select("td,th")):
            c.string = str(i)
        positions = grid(tb)
        blocks = defaultdict(list)
        for p, r in zip(positions[2:-1], g[2:-1], strict=True):
            blocks[p[4 if len(r) == 9 else 3]].append(r)
        for block in blocks.values():
            first = block[0]

            def joined(j):
                return "、".join(dict.fromkeys(r[j] for r in block))

            def count(j):
                return sum(num(r[j].split("含")[0]) or 0 for r in block)

            # Blank recommendation cells stay missing. Only derive when a total is reported.
            tm = count(-2) if any(r[-2] for r in block) else None
            if len(first) == 9:
                tm = count(-3) - count(-1)
            rows.append(
                row(
                    joined(1),
                    joined(2),
                    joined(0),
                    first[4 if len(first) == 9 else 3].split("含")[0],
                    count(-1) + tm if tm != None else None,
                    tm,
                    count(-1) if any(r[-1] for r in block) else None,
                )
            )
        totals(rows, [3, 5, 6], [g[-1][4 if len(g[-1]) == 9 else 3], *g[-1][-2:]])
    elif id == "njfu":
        for dep, code, name, mode, d, t, e, a in g[1:]:
            if dep == "总计":
                totals(
                    rows, [3, 5, 6, 4], [None if key == "furt12v2n7" else d, t, e, a]
                )
                break
            if not code or dep.startswith("注"):
                continue
            rows.append(
                row(code, name, dep + mode, None if key == "furt12v2n7" else d, a, t, e)
            )
    elif id == "shmtu":
        for r in g[1:]:
            if "计" in r[0] and not r[1]:
                totals(rows, [4], r[-1:])
                break
            if len(r) == 5:
                rows.append(row(r[1], r[2], r[0] + r[3], a=r[4]))
            elif r[0]:
                rows.append(row(*r[:2], a=r[2]))
    elif id == "tjnu":
        for dep, code, name, track, mode, d, t in g[1:]:
            rows.append(row(code, name, " · ".join([dep, mode, track]), d, t=t))
    elif id == "shnu":
        dep = ""
        for code, name, d in g[1:]:
            if len(code) == 3:
                dep = name
            elif code and d:
                rows.append(row(code, name, dep, d))
    elif id == "hbmu":
        for a, b, code, name, mode, n in g[2:]:
            if n.isdigit():
                rows.append(row(code or a, name or b, mode, a=n))
    elif id == "njupt":
        g = [[a.replace("\u200b", "") for a in r] for r in g]
        for r in g:
            if "合计" in r or "总计" in r:
                if year == 2013:
                    totals(rows, [3, 4], [r[4], r[6]])
                else:
                    totals(rows, [3, 4, 5], [r[di], r[ai], r[ti]])
                break
            if year == 2013:
                if not r[2].isdigit() and not re.match(r"^\d{4}", r[2]):
                    continue
                rows.append(row(r[2], r[3], r[1], r[4], r[5]))
                continue
            ci, di, ai, ti = {
                2014: (1, 4, 6, 7),
                2015: (2, 5, 7, 8),
                2018: (3, 7, 11, 9),
                2020: (2, 6, 12, 10),
                2021: (2, 7, 13, 11),
            }[year]
            if not re.match(r"^\d{4}", r[ci]):
                continue
            rows.append(
                row(
                    r[ci],
                    r[ci + 1],
                    r[0 if ci == 1 else 1]
                    + (" · " + r[di - 1] if year >= 2018 else ""),
                    r[di],
                    r[ai],
                    r[ti],
                    l=r[di + 1],
                )
            )
    elif id == "cueb":
        h = g[0]
        ni = h.index("专业名称")
        di = next(i for i, v in enumerate(h) if "报名人数" in v)
        for r in g[1:]:
            if not re.match(r"^\d{4}", r[1]):
                continue
            rows.append(
                row(
                    r[1],
                    r[ni].replace("★", ""),
                    r[0] + (" · " + r[ni - 1] if ni > 2 else ""),
                    *r[di : di + 3]
                )
            )
        if year == 2013:
            totals(rows, [3, 4, 5], g[-1][3:6])
    elif id == "ucass":
        if year == 2019:
            for dep, code, name, d, e, t in g[1:-1]:
                rows.append(row(code, name, dep, d, t=t, e=e))
            totals(rows, [3, 6, 5], g[-1][3:])
        if year == 2021:
            for _, dep, code, name, t, d, f, x in g[1:-1]:
                rows.append(
                    row(
                        code,
                        name,
                        dep,
                        d,
                        t=t,
                        e=int(f or 0) + int(x or 0) if f or x else None,
                        f=f,
                        x=x,
                    )
                )
            totals(rows, [5, 3, 7, 8], g[-1][4:])
    elif id == "spu":
        for r in g[2:-1]:
            if r[3][:1].isdigit():
                continue
            directions = [q for q in g[2:-1] if q[2] == r[2] and q[3][:1].isdigit()]
            if directions:
                assert sum(int(q[6] or 0) for q in directions) == int(r[6])
            tm = sum(int(q[5] or 0) for q in directions) if directions else r[5]
            rows.append(row(r[2], r[3], r[0], r[6], t=tm, plan=r[4]))
        totals(rows, [12, 5, 3], g[-1][4:7])
    elif id == "ruc":
        for r in g[1:]:
            if not r[0].isdigit():
                continue
            rows.append(row(*r[:5]) if len(r) == 6 else row(*r[:2], "专业学位", *r[2:]))
        if "合计" in g[-1][0]:
            totals(rows, [3, 4], g[-1][-2:])
    else:
        raise ValueError(key)
    assert rows
    return [(m["years"][0], rows)]


def rebuild(folder, fetch=False):
    out = {}
    for key, m in json.loads((DATA / "university-sources.json").read_text()).items():
        if fetch:
            from scripts.archive_refresh import cached_download

            suffix = ".pdf" if m.get("pdf") else ".html"
            cached_download(m["url"], Path(folder) / (key + suffix), m["sha256"])
        reports = out.setdefault(m["id"], {})
        for y, rows in extract(folder, key, m):
            obj = reports.setdefault(
                y,
                {
                    a: m[a]
                    for a in ("name", "scope", "measures", "url", "note", "noteEn")
                    if a in m
                }
                | dict(rows=[]),
            )
            if obj["url"] != m["url"]:
                obj.setdefault("extraUrls", {})[m["track"]] = m["url"]
            obj["rows"].extend(rows)
    (DATA / "university-archive.json").write_text(
        json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder")
    p.add_argument(
        "--fetch", action="store_true", help="Fetch missing reviewed aggregate reports"
    )
    args = p.parse_args()
    rebuild(args.folder, args.fetch)
