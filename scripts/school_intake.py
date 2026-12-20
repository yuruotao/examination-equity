"""Extract aggregate, public university reports. Rebuild with a directory of pinned originals."""

import xml.etree.ElementTree as ET
import re, json, subprocess, hashlib, argparse
from pathlib import Path
from bs4 import BeautifulSoup
from scripts.regional_lists import clean, sheets, DATA


def num(x):
    s = clean(x)
    if not s or s in ("—", "/", "-", "--"):
        return None
    if not s.isdigit():
        raise ValueError(s)
    return int(s)


def row(
    code,
    name,
    dept="",
    d=None,
    a=None,
    t=None,
    e=None,
    f=None,
    x=None,
    l=None,
    part=None,
    plan=None,
):
    code = clean(code)
    if code.isdigit() and len(code) == 5:
        code = "0" + code
    if not code or not name or code[0] in "=+-@":
        raise ValueError((code, name))
    r = [
        code,
        clean(name),
        clean(dept),
        *map(num, (d, a, t, e, f, x, l, None, part, plan)),
    ]
    while len(r) > 10 and r[-1] == None:
        r.pop()
    return r


def html(p):
    b = p.read_bytes()
    try:
        s = b.decode()
    except UnicodeError:
        s = b.decode("gb18030")
    dom = BeautifulSoup(s, "html.parser")
    tb = max(dom.select("table"), key=lambda t: len(t.select("tr")))
    return [
        [clean(td.get_text()) for td in tr.find_all(["td", "th"], recursive=False)]
        for tr in tb.select("tr")
        if not tr.select("tr")
    ]


def tabs(p):
    for t, rows in sheets(p):
        r = [[clean(x) for x in a] for a in rows if any(clean(x) for x in a)]
        if r:
            yield t, r


def mining(p, y):
    for sheet, rs in tabs(p):
        part = "非全" in sheet
        dept = code = name = ""
        for r in rs[1:]:
            if (
                "计" in r[0]
                or "院系名称" in r
                or "汇总" in r[1]
                or (2013 <= y <= 2016 and not any(r[:4]))
            ):
                continue
            i = 3 if y == 2018 else 2
            if r[1]:
                dept = r[1]
            if r[i]:
                code, name = r[i : i + 2]
            elif not (y == 2025 and part and r[4]):
                raise ValueError((sheet, r[:6]))
            desc = (
                dept
                + " "
                + (r[4] if y == 2024 else (sheet if y >= 2017 else ""))
                + (" " + r[4] if part and y == 2025 else "")
            )
            t = e = f = x = plan = None
            if y <= 2016:
                d, a, t = r[4:7]
            elif y == 2017 and part:
                a, d = r[4:6]
            elif y <= 2018:
                d, a = r[5:7]
                if not part:
                    t = r[7]
            elif y <= 2023:
                d, a = r[4:6]
                if y <= 2020 and not part:
                    t = r[6]
                if y in (2021, 2022) and len(r) > 6 and r[6] and a:
                    e = r[6]
                    t = int(a) - int(e)
                if y == 2023:
                    if part:
                        f, x = r[6:8]
                    else:
                        e, t, f, x = r[6:10]
            elif y == 2024 or (y == 2026 and not part):
                d, a, t, f, x = r[8:13]
                if y == 2026:
                    plan = r[5]
            elif y == 2025:
                if part:
                    d, a, f, x = r[5:9]
                else:
                    d, a, t, f, x = r[4:9]
            else:
                plan, d, a, t, f = r[4:9]
            # Only recover a blank subcount from a complete, exhaustive partition.
            if y in (2025, 2026) and a and not part:
                if sum(num(v) or 0 for v in [t, f, x]) == int(a):
                    t, f, x = t or 0, f or 0, x or 0
            if (
                y == 2026
                and not part
                and code in ("081901", "085705")
                and dept == "矿业工程学院"
            ):
                # Route components differ from the published intake by -2 and +2.
                t = f = x = None
            yield row(code, name, desc, d, a, t, e, f, x, plan=plan)


def extract(s, y, p):
    if s == "cumt":
        yield from mining(p, y)
        return
    if s in ("hbut", "ksu", "shnu"):
        dept = ""
        for r in html(p)[1:]:
            if s == "hbut":
                if r[-2] in ("小计", "总计"):
                    continue
                if len(r) == 3:
                    dept = r[0]
                yield row(r[-2], r[-2], dept, a=r[-1])
            elif s == "ksu":
                yield row(r[0][:4], r[0][4:], r[2] + r[3], a=r[1])
            else:
                if len(r[0]) == 3:
                    dept = r[1]
                    continue
                yield row(r[0], r[1], dept, d=r[2])
        return
    if s == "ustb" and y == 2024:
        text = subprocess.check_output(["pdftotext", "-layout", str(p), "-"]).decode()
        for line in text.splitlines():
            m = re.search(r"\b(\d{4}[0-9A-Za-z]{2})\s+(.+?)\s+(\d+)\s*$", line)
            if not m:
                continue
            c, details, d = m.groups()
            n, *info = details.split()
            yield row(c, n, clean(line[: m.start()]) + "".join(info), d=d)
        return
    if s in ("whu", "ustb"):
        dept = ""
        for r in html(p)[2:]:
            n = 8 if s == "ustb" else 5
            if len(r) < n:
                if len(r) > 1:
                    raise ValueError(r)
                continue
            if len(r) > n:
                dept = r[0]
            if s == "ustb":
                c, name, _, a, t, e, d, _ = r[-n:]
            else:
                c, name, d, a, t = r[-n:]
                e = None
                if y == 2024:
                    e = a
                    a = int(e) + int(t)
            yield row(c, name, dept, d, a, t, e)
    elif s in ("shisu", "nxu", "fzu"):
        _, rs = next(tabs(p))
        for r in rs[2:]:
            if r[0].startswith(("注", "合计", "备注")):
                continue
            if s == "shisu":
                c, n, d, e, t, a = r[:6]
                if (y, c) == (2013, "125100"):
                    e = t = None
                yield row(c, n, "", d, a, t, e)
            if s == "nxu":
                yield row(r[0], r[0], "", r[1], r[2])
            if s == "fzu":
                dept, n, c, title, mode, d, a, f, t, x = r[:10]
                yield row(c, title, n + mode, d, a, t, None, f, x)
    elif s not in ("lzu", "suda", "neu"):
        yield from more(s, y, p)
    elif p.suffix == ".pdf":
        text = subprocess.check_output(["pdftotext", "-layout", str(p), "-"]).decode()
        yield from pdfrows(s, y, text)
    else:
        raise ValueError(s)


def pdfrows(s, y, text):
    for line in text.splitlines():
        m = re.search(r"(?<![0-9A-Za-z])([0-9]{4}[A-Za-z0-9]{2})\s+(.+?)\s*$", line)
        if not m:
            continue
        code, tail = m.groups()
        dept = clean(line[: m.start()])
        if s == "lzu":
            parts = tail.rsplit(None, 3 if y == 2023 else 4)
            if y == 2023:
                n, d, a, t = parts
                l = None
            else:
                n, d, l, a, t = parts
            yield row(code, n, dept, d, a, t, l=l)
        if s in ("neu", "suda"):
            title, mode, counts = re.split("(非?全日制)", tail)
            parts = counts.split()
            if s == "suda":
                (d,) = parts
                yield row(
                    code, title, dept + mode, d, part=d if mode.startswith("非") else 0
                )
            else:
                d, a, t = parts
                name, *direction = title.split() or [code]
                yield row(
                    code,
                    "通信工程" if code == "085402" and name == code else name,
                    dept + "".join(direction) + mode,
                    d,
                    a,
                    t,
                )


def reports():
    yield "whu", "武汉大学", 2024, "km5", "applications", "recommended"
    yield "whu", "武汉大学", 2023, "a5_0n40", "inclusive", "recommended admissions"
    yield "ustb", "北京科技大学", 2019, "a23_3n46", "first", "recommended exam"
    for i in range(1, 15):
        yield "shisu", "上海外国语大学", 2024 - i, "bl9_" + str(i), (
            "first" if i == 1 else "examOnlyTotal"
        ), "exam recommended"
    for y, i in enumerate(
        [6, 8, 10, 12, 14, 16, 18, 17, 15, 13, 11, 9, 7, 5, 35], 2012
    ):
        scope = (
            "noRec"
            if 2015 <= y <= 2019
            else "inclusive" if y == 2024 else "first" if y >= 2025 else "applications"
        )
        measures = (
            "admissions"
            if y <= 2022
            else (
                "recommended transfer admissions"
                if y <= 2024
                else "firstChoice recommended transfer"
                + (" planFill" if y == 2026 else "")
            )
        )
        yield "cumt", "中国矿业大学", y, "a16_" + str(i), scope, measures
    yield "nxu", "宁夏大学", 2024, "a43_4", "named", "admissions"
    yield "fzu", "福州大学", 2024, "a44_7", "applications", "recommended transfer admissions"
    for i in range(7):
        yield "lzu", "兰州大学", 2026 - i, "p26_" + str(i), (
            "attendance" if i < 3 else "applications" if i == 3 else "first"
        ), "recommended admissions" + (" aboveLine" if i > 3 else "")
    for i in range(5):
        yield "neu", "东北大学", 2026 - i, "p36_" + str(
            i
        ), "applications", "recommended admissions"
        yield "suda", "苏州大学", 2022 + i, "p61_" + str(
            i
        ), "modeApplications", "partTime"
    for y in (2018, 2019, 2020, 2021, 2023, 2024, 2025, 2026):
        yield "nku", "南开大学", y, "p56_0", (
            "fullTimeNamed" if y <= 2020 else "namedExamOnly"
        ), ("admissions" if y <= 2020 else "exam")
    for y, k in enumerate(["a12_6p", "a12_5p", "a12_4p", "a12_3p", "s39"], 2021):
        yield "xisu", "西安外国语大学", y, k, "intake", "recommended"
    yield "zjnu", "浙江师范大学", 2024, "p15_0", "intake", "recommended transfer"
    yield "ccmu", "首都医科大学", 2024, "p54_0", "intake", "recommended"
    for y, k in enumerate(["a55_0n64p", "a55_0n62p", "p55_0", "s78"], 2022):
        yield "spu", "沈阳药科大学", y, k, "examOnlyTotal", "exam recommended"
    for y, k in enumerate(["s91", "s94", "s30"], 2023):
        yield "cufe", "中央财经大学", y, k, "namedExam", "exam recommended"
    for y, k in enumerate(["z22", "z23", "p70_0", "s93", "z26"], 2022):
        yield "zjgsu", "浙江工商大学", y, k, "applications" if y < 2024 else "intake", (
            "admissions recommended transfer" if y < 2024 else "size"
        )
    for s, name, y, k in [
        ("njmu", "南京医科大学", 2024, "p40_0"),
        ("hbmu", "湖北民族大学", 2024, "s216"),
        ("hbmu", "湖北民族大学", 2025, "s710"),
        ("hbnu", "湖北师范大学", 2024, "xx4_0"),
        ("sit", "上海应用技术大学", 2015, "rs10_282"),
        ("sit", "上海应用技术大学", 2016, "rs10_281"),
        ("qlu", "齐鲁工业大学", 2020, "rs110_164"),
        ("qlu", "齐鲁工业大学", 2021, "rs110_163"),
    ]:
        yield s, name, y, k, "intakeNamed" if s == "sit" else "intake", "size"
    yield "hbut", "湖北工业大学", 2018, "rs16_95", "intakeNamed", "size"
    yield "ksu", "喀什大学", 2023, "all6", "intakeDiscipline", "size"
    yield "shnu", "上海师范大学", 2024, "km66", "demandOnly", "demandSize"
    yield "ustb", "北京科技大学", 2024, "p23_0", "eligibleOnly", "demandSize"
    yield "ccmu", "首都医科大学", 2023, "tjb1", "intake", "recommended"
    for y in (2023, 2024, 2025):
        yield "nchu", "南昌航空大学", y, "p19_0", "examSize", "examSize"
    for y in (2022, 2023):
        yield "ctbu", "重庆工商大学", y, "s95", "intake", "size"
    for y, k in [(2019, "rs110_165"), (2022, "rs110_162")]:
        yield "qlu", "齐鲁工业大学", y, k, "intake", "size"


def grids(p):
    dom = ET.fromstring(subprocess.check_output(["pdftotext", "-bbox", str(p), "-"]))
    for page in dom.findall(".//{*}page"):
        yield sorted(
            [
                (
                    round((float(w.get("yMin")) + float(w.get("yMax"))) / 2, 1),
                    round((float(w.get("xMin")) + float(w.get("xMax"))) / 2),
                    w.text or "",
                )
                for w in page.findall(".//{*}word")
            ]
        )


def positions(s, y, p):
    for page, words in enumerate(grids(p)):
        if s == "cufe":
            if page not in (range(1, 4) if y == 2025 else range(3, 6)):
                continue
            cols = {
                2025: [243, 278, 312, 351],
                2024: [245, 281, 315, 353],
                2023: [243, 297, 348, 394],
            }[y]
            if y == 2024 and page == 5:
                # 数理统计 has applications only. Blank admissions stay unknown.
                yield row("数理统计", "数理统计", d=4)
            for yy, xx, a in words:
                if abs(xx - cols[-1]) > 6 or not a.isdigit():
                    continue
                line = [(x, v) for h, x, v in words if abs(h - yy) < 2]
                title = "".join(v for x, v in line if 106 < x < 222)
                if y == 2023 and page == 3 and abs(yy - 474.6) < 1:
                    title = "人口、资源与环境经济学"
                if not title or "合计" in title or title.isdigit():
                    continue
                d, e, t, a = [
                    next(
                        (int(v) for x, v in line if abs(x - c) < 6 and v.isdigit()),
                        None,
                    )
                    for c in cols
                ]
                if a is None or a != (e or 0) + (t or 0):
                    raise ValueError((page, yy, line))
                yield row(title, title, "", d, a, t or 0, e or 0)
            continue
        for yy, xx, tag in words:
            if s == "ctbu" and tag.startswith("125100工商管理"):
                tag = tag[:6]
            if s == "spu":
                m = re.match(r"(\d{4}[A-Za-z0-9]{2})【(.+?)】", tag)
                if not m:
                    continue
                c, title = m.groups()
            elif not re.fullmatch(r"\d{4}[0-9A-Za-z]{2}", tag):
                continue
            else:
                c = tag

            def at(point, radius=5):
                matches = [
                    v
                    for h, x, v in words
                    if abs(yy - h) < (7 if s == "spu" and y == 2025 else 2.5)
                    and abs(x - point) < radius
                    and v.isdigit()
                ]
                if len(matches) > 1:
                    raise ValueError(matches)
                return int(matches[0]) if matches else None

            def label(left, right):
                return "".join(
                    v for h, x, v in words if abs(yy - h) < 3 and left < x < right
                )

            if s == "ctbu":
                title = "".join(
                    v for h, x, v in words if abs(yy - h) < 10 and 175 < x < 250
                ).removeprefix(c)
                n = at(422 if y == 2022 else 272)
                if n != None:
                    yield row(c, title, a=n)
            elif s == "nchu":
                n = at({2023: 456, 2024: 668, 2025: 881}[y])
                if n != None:
                    yield row(c, label(230, 380), label(381, 435), e=n)
            elif s == "qlu":
                site = 457 if y == 2019 else 678
                v = [
                    int(v)
                    for h, x, v in words
                    if abs(yy - h) < 5 and abs(x - site) < 8 and v.isdigit()
                ]
                if len(v) != 1:
                    raise ValueError((c, yy, v))
                if y == 2019:
                    yield row(c, label(90, 204), label(208, 406), a=v[0])
                else:
                    name = "".join(
                        v for h, x, v in words if abs(yy - h) < 4 and 320 < x < 570
                    )
                    yield row(c, name, label(10, 252) + label(599, 630), a=v[0])
            elif s == "spu":
                coords = {
                    2022: [327, 355, 468, 496, 524],
                    2023: [417, 447, 567, 597, 627],
                    2024: [445, 471, 578, 607, 637],
                    2025: [437, 468, 528, 558, 587],
                }[y]
                d, l, e, t, a = map(at, coords)
                if not any([d, l, e, t, a]):
                    continue
                yield row(
                    c, title, label(0, 109) + tag.split("】")[-1], d, a, t, e, l=l
                )
            elif s == "zjnu":
                a, t, f, x = map(at, [406, 449, 494, 537])
                if a != sum(i or 0 for i in (t, f, x)):
                    raise ValueError((c, a, t, f, x))
                yield row(
                    c,
                    label(250, 385),
                    label(141, 200),
                    None,
                    a,
                    t or 0,
                    None,
                    f or 0,
                    x or 0,
                )
            elif s == "ccmu":
                a, e, t, f = map(
                    at, [523, 566, 611, 657] if y == 2024 else [514, 553, 594, 637]
                )
                if y == 2023 and a == None and e == 0:
                    yield row(c, label(280, 458), e=e)
                    continue
                if a != (e or 0) + (t or 0):
                    if (a, e, t) in ((1, None, None), (1, 1, 1)):
                        yield row(
                            c, label(303 if y == 2024 else 280, 458), "", None, a, f=f
                        )
                        continue
                    raise ValueError((c, a, e, t))
                yield row(
                    c,
                    label(303 if y == 2024 else 280, 458),
                    "",
                    None,
                    a,
                    t or 0,
                    e or 0,
                    f,
                )
            elif s == "xisu":
                tx, ex = {
                    2021: (290, 363),
                    2022: (364, 411),
                    2023: (432, 474),
                    2024: (411, 451),
                    2025: (423, 473),
                }[y]
                if c == "070500" and y in (2023, 2024):
                    if "人文地理方向" in label(xx + 15, tx - 20):
                        total = 40 if y == 2024 else 38
                        yield row(c, "地理学", "", None, total, 0, total)
                    continue
                if c == "050100" and y in (2023, 2024):
                    # The two Chinese Literature specialisms share one merged cell pair.
                    if "语言学类" in label(xx + 15, tx - 20):
                        continue
                    yield row(
                        c,
                        "中国语言文学",
                        "",
                        None,
                        67 if y == 2024 else 65,
                        5,
                        62 if y == 2024 else 60,
                    )
                    continue
                t, e = at(tx), at(ex)
                if t == None or e == None:
                    raise ValueError((page, yy, c, t, e))
                yield row(
                    c,
                    label(xx + 15, tx - 20)
                    or ("外国语言学及应用语言学-商务英语" if c == "050211" else c),
                    "",
                    None,
                    t + e,
                    t,
                    e,
                )


def more(s, y, p):
    if s in ("zjnu", "ccmu", "spu", "xisu", "cufe", "ctbu", "nchu") or (
        s == "qlu" and p.suffix == ".pdf"
    ):
        yield from positions(s, y, p)
    elif s in ("hbmu", "hbnu", "sit"):
        rs = html(p)
        if s == "sit":
            for n, a in zip(rs[0][1:-1], rs[-1][1:-1], strict=True):
                yield row(n, n, a=a)
            return
        dept = ""
        for r in rs[1:]:
            if r[0] == "总计":
                continue
            if s == "hbnu":
                if len(r) == 6:
                    dept = r[0]
                c, n, b, d = r[-4:]
                if b and d:
                    raise ValueError(r)
                yield row(c, n, dept, a=b or d)
            elif y == 2024:
                i = next(
                    i for i, v in enumerate(r) if re.fullmatch("[0-9A-Za-z]{6}", v)
                )
                if i >= 2:
                    dept = r[0]
                yield row(r[i], r[i + 1], dept, a=r[i + 2])
            else:
                if len(r) == 5:
                    dept = r[0]
                c, _, n, a = r[-4:]
                yield row(c, n, dept, a=a)
    elif s in ("qlu", "zjgsu") and p.suffix.startswith(".xls"):
        _, rs = next(tabs(p))
        dept = ""
        for r in rs[1:]:
            if s == "qlu":
                if not r[0] or "计" in r[0]:
                    continue
                if y == 2021:
                    c, n, _, dept = r[:4]
                else:
                    _, dept, c, n = r[:4]
                yield row(c, n, dept + r[5] + r[6], a=r[7])
            else:
                if "招生专业代码" in r or not r[1]:
                    continue
                if r[0]:
                    dept = r[0]
                yield row(
                    r[1], r[2], dept + r[3], r[4], r[10], r[6], None, r[7], r[8], r[5]
                )
    else:
        text = subprocess.check_output(["pdftotext", "-layout", str(p), "-"]).decode()
        if s == "nku":
            sections = re.split(
                r"(20\d\d)年(?:南开大学|全日制)硕士研究生报考录取人数统计", text
            )
            lines = sections[sections.index(str(y)) + 1].splitlines()
            for j, line in enumerate(lines):
                if not re.search(r"\d+\s+\d+\s*$", line):
                    continue
                line = re.sub(r"）(?=\d+\s+\d+$)", "） ", line.strip())
                parts = line.split()
                if len(parts) == 2:
                    parts = lines[j - 1].split() + parts
                elif len(parts) == 3 and y == 2026:
                    parts = lines[j + 1].split()[:2] + parts
                elif len(parts) == 3 and y <= 2020:
                    parts = [clean(lines[j - 1])] + parts
                if len(parts) < 4:
                    raise ValueError(parts)
                if parts[1] in ("学硕", "专硕") and y in (2021, 2023):
                    parts.insert(0, "国家经济战略研究院与阿拉斯加国际合作项目")
                dept, n = parts[:2]
                if y == 2024 and n == "不区分研究方向":
                    n = "资源利用与植物保护"
                d, a = parts[-2:]
                if y <= 2020:
                    yield row(n, n, dept, d, a)
                else:
                    yield row(n, n, dept + "".join(parts[2:-2]), d, e=a)
            return
        for line in text.splitlines():
            m = re.search(r"\b(\d{4}[0-9A-Za-z]{2})\s+(.+)", line)
            if not m:
                continue
            c, tail = m.groups()
            if s == "njmu":
                a = re.search(r"\d+\.\d+\s+(\d+)", tail)
                if not a:
                    raise ValueError(tail)
                yield row(c, tail.split()[0], clean(line[: m.start()]), a=a[1])
            elif s == "zjgsu":
                if y == 2026 and c == "085402" and len(tail.split()) == 3:
                    tail = "通信工程（含宽带网络、移动通信等） " + tail
                n, typ, mode, a = tail.rsplit(None, 3)
                yield row(c, n, clean(line[: m.start()]) + mode, a=a)


def totals(rs):
    return [len(rs)] + [
        (
            sum(r[i] or 0 for r in rs if i < len(r))
            if any(i < len(r) and r[i] is not None for r in rs)
            else None
        )
        for i in [3, 4, 5, 6, 7, 8, 9, 11, 12]
    ]


def build(cache):
    pins = json.loads((DATA / "school-inputs.json").read_text())
    out = {}
    for s, name, y, k, scope, metrics in reports():
        item = pins[s][str(y)]
        f = cache / item["file"]
        if f.stem != k or hashlib.sha256(f.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f.name)
        rows = list(extract(s, y, f))
        if totals(rows) != item["counts"]:
            raise ValueError((name, y, "Check totals", totals(rows)))
        for r in rows:
            if any(v is not None and v < 0 for v in r[3:]):
                raise ValueError((name, y, r[0]))
            a, t, e = r[4:7]
            if a is not None and (
                (t or 0) + (e or 0) > a
                or (t is not None and e is not None and t + e != a)
            ):
                raise ValueError((name, y, r))
        out.setdefault(s, {})[y] = dict(
            name=name, scope=scope, measures=metrics.split(), url=item["url"], rows=rows
        )
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    result = build(parser.parse_args().cache)
    (DATA / "school-intake.json").write_text(
        json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
