"""Provincial recruitment, by agency. Never export contact or free-text fields."""

from collections import defaultdict, Counter
import io, re, zipfile, subprocess
import openpyxl, xlrd
from scripts.allocations import check


def pages(payload):
    if payload[:2] == b"PK":
        doc = openpyxl.load_workbook(
            io.BytesIO(payload), read_only=True, data_only=True
        )
        for sheet in doc:
            yield sheet.title, list(sheet.values)
        doc.close()
    else:
        for sheet in xlrd.open_workbook(file_contents=payload).sheets():
            yield sheet.name, [sheet.row_values(i) for i in range(sheet.nrows)]


def workbooks(path):
    """Read reviewed files in memory. Some BIFF spreadsheets use WPS extensions."""
    extensions = (".xls", ".xlsx", ".et")
    if path.suffix == ".rar":
        # Unpack only pinned workbooks to stdout. No archive paths are created.
        names = (
            subprocess.check_output(["bsdtar", "-tf", str(path)]).decode().splitlines()
        )
        for name in names:
            if name.lower().endswith(extensions):
                yield name, subprocess.check_output(
                    ["bsdtar", "-xOf", str(path), "--", name]
                )
    elif path.suffix == ".zip":
        with zipfile.ZipFile(path) as z:
            for info in z.infolist():
                name = info.filename
                if name.lower().endswith(extensions):
                    if path.name == "ln23t.zip" and not info.flag_bits & 0x800:
                        name = name.encode("cp437").decode("gb18030")
                    yield name, z.read(info)
    else:
        yield path.name, path.read_bytes()


def sheets(path):
    for _, b in workbooks(path):
        yield from pages(b)


CITIES = (
    "沈阳 大连 鞍山 抚顺 本溪 丹东 锦州 营口 阜新 辽阳 铁岭 朝阳 盘锦 葫芦岛".split()
)


def liaoning(path):
    """Reconcile city-specific file groups and the separate provincial lists."""
    grouped = defaultdict(list)
    for name, b in workbooks(path):
        folder = re.sub(r"^\d+\.?", "", name.split("/")[-2])
        city = folder if folder in CITIES else "其他"
        if "各市" in name:
            check(
                city in CITIES and city + "市" in name.split("/")[-1],
                "Check city naming " + folder,
            )
        for title, grid in pages(b):
            if not grid:
                continue
            check(
                any(
                    any(clean(x) in ("招考计划", "报考计划") for x in r)
                    for r in grid[:10]
                ),
                "Unrecognised job sheet " + name,
            )
            grouped[city].append((title, grid))
    check(set(grouped) == set(CITIES + ["其他"]), "Incomplete Liaoning city coverage")

    def subtotal(city):
        rows = jobs(path, grouped[city])
        return [city, *[sum(r[i] for r in rows) for i in range(1, 6)]]

    totals = [subtotal(city) for city in CITIES + ["其他"]]
    return {"cities": totals[:-1], "outsideCities": totals[-1][1:]}


def clean(s):
    return re.sub(r"\s+", "", str(s or ""))


def jobs(path, subset=None):
    agencies = defaultdict(Counter)
    seen = set()
    for sheet, (title, rs) in enumerate(sheets(path) if subset is None else subset):
        for k, row in enumerate(rs[:10]):
            h = [clean(x) for x in row]
            # Huludao's 2024 and 2025 lists call the planned posts 报考计划.
            if path.name in ("ln24t.rar", "ln25t.zip") and "报考计划" in h:
                h[h.index("报考计划")] = "招考计划"
            if "职位代码" not in h and "招考计划" not in h:
                continue
            c = h.index("职位代码" if "职位代码" in h else "序号")
            n = next(
                i
                for i, s in enumerate(h)
                if s
                in (
                    "招考人数",
                    "录用人数",
                    "招录数量",
                    "选调人数",
                    "招录人数",
                    "招考计划",
                )
            )
            a = next(
                i
                for i, s in enumerate(h)
                if s
                in (
                    "招考单位",
                    "招录主管部门",
                    "单位名称",
                    "招录机关",
                    "选调单位",
                    "招录机关（单位）",
                    "招录单位",
                    "机关（单位）名称",
                )
            )
            e = next(
                (
                    i
                    for i, s in enumerate(h)
                    if s in ("学历", "学历要求", "学历（学位）要求")
                ),
                None,
            )
            for row in rs[k + 1 :]:
                if not clean(row[n]):
                    continue
                check(
                    clean(row[c])
                    and clean(row[a])
                    and float(row[n]).is_integer()
                    and int(float(row[n])) > 0,
                    "Missing position or agency",
                )
                key = (sheet if "招考计划" in h else None, clean(row[c]))
                check(
                    key not in seen, "Position repeated " + path.name + " " + str(key)
                )
                seen.add(key)
                agency = clean(row[a])
                edu = clean(row[e]) if e is not None else ""
                check(
                    not re.search(r"\d{7}", agency) and len(agency) < 75,
                    "Unexpected organisation",
                )
                counts = agencies[agency]
                size = int(float(row[n]))
                counts["posts"] += 1
                counts["total"] += size
                if not edu:
                    continue
                if "本科" in edu or edu in [
                    "大专以上",
                    "大专及以上",
                    "大学专科以上",
                    "高中、职业中专、技工学校及以上",
                ]:
                    counts["bachelor"] += size
                elif "研究生" in edu or "硕士" in edu or "博士" in edu:
                    counts["graduate"] += size
                elif edu != "大专":
                    raise ValueError("Review education " + edu)
                counts["known"] += size
            break
    result = [
        [key, *[c[k] for k in ("posts", "total", "known", "bachelor", "graduate")]]
        for key, c in sorted(agencies.items())
    ]
    check(len(result) > (0 if subset is not None else 100), "Missing data " + path.name)
    return result
