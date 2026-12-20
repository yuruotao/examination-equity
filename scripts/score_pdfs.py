"""Local layout parsers. Match only department, programme and paired scores.
Retain neither names nor applicant numbers. Use only explicit decisions in verified columns.
"""

import re, subprocess, hashlib
from collections import defaultdict
from pathlib import Path
from scripts.major_scores import summary


def pattern(tokens):
    terms = {
        "id": r"\d{15}",
        "x": r"\S+",
        "num": r"\d+(?:\.\d+)?",
        "dep": r"\d{3}",
        "unit": r"(?P<unit>[^\s\d]{2,40})",
        "code2": r"\d{4}[0-9A-Z]{2}",
        "code": r"(?P<code>\d{4}[\dA-Z]{2})",
        "name": r"(?P<name>[^\s\d]{2,40})",
        "bracketed": r"[(（](?P<code>\d{4}[0-9A-Z]{2})[)）](?P<name>[^\s\d]{2,40})",
        "department": r"\d{3}【(?P<unit>[^】\s]+)】",
        "field": r"(?P<code>\d{4}[0-9A-Z]{2})【(?P<name>[^】\s]+)】",
        "total": r"(?P<total>\d{3}(?:\.\d+)?)",
        "combined": r"(?P<code>\d{4}[\dA-Z]{2})(?P<name>[^\s\d]{2,40})",
        "written": r"(?P<written>\d{3}(?:\.0+)?)",
        "retest": r"(?P<retest>\d{1,3}(?:\.\d+)?)",
    }
    return re.compile(
        r"(?:^|\s)" + r"\s+".join(terms[x] for x in tokens.split()) + r"(?=\s|$)"
    )


layouts = {
    k: pattern(s)
    for k, s in {
        "sdau": "id x dep unit code name written retest num",
        "hbut": "unit x x code name id x written retest num",
        "nuaa16": "id x x name written retest num",
        "nuaa18": "id x x x unit name written retest num",
        "henu25": "id x code name num x x written retest num",
        "hnu": "id x code name x written retest num",
        "hnu24": "id x code name x x written retest num",
        "zstu": "id x written retest num bracketed",
        "ujs": "id x code name num x written retest num",
        "ujs22": "id x code name code2 x num x written retest num",
        "njupt23": "unit code name id x written retest num",
        "ustb": "id x code name x x x written num num num retest num",
        "spu": "department field x written num num retest total",
        "spu_no_direction": "department field written num num retest total",
        "spu19": "id code name num x num num num num written x retest total",
        "xjmu": "id x x x x code name num x x written retest num",
        "nju": "unit name id x x x x num num num num written retest num",
        "ncu": "id x dep unit code name x written retest num",
        "njfu": "dep unit code name x id written retest num",
        "jlu": "dep unit id x code name written retest num",
        "henu": "dep unit code name x id x written retest num",
        "cqu": "dep unit code name x written retest num",
        "swjtu": "dep unit id x num code name written num num num num retest num",
        "cau": "id x written retest num dep unit code name",
        "bupt": "id written retest num unit code name",
        "bupt25": "id x written retest num unit combined",
        "nwpu": "unit code name x id written retest num",
        "sxu": "dep unit code name id x written retest num",
        "utibet": "dep unit code name x x written retest num",
        "uestc": "id x num num written num num num retest num dep code name",
        "usst": "id x dep unit code name written retest num",
    }.items()
}


def read(folder, key, m):
    p = Path(folder) / (key + ".pdf")
    if hashlib.sha256(p.read_bytes()).hexdigest() != m["sha256"]:
        raise ValueError(key)
    text = subprocess.check_output(["pdftotext", "-layout", str(p), "-"]).decode()
    return parse(text, m["layout"])


def join_jilin(lines, index):
    # Wrapped programme and college cells straddle the numeric row in these two PDFs.
    # Read only the flanking fragments at their designated column offsets.
    line = lines[index]
    if index < 1 or index + 1 >= len(lines) or not re.search(r"\d{15}", line):
        return line
    above, below = lines[index - 1], lines[index + 1]
    if re.search(r"\d{15}", above + below):
        return line

    def merge(lo, hi):
        pieces = []
        for adjacent in (above, below):
            words = [
                m[0]
                for m in re.finditer(r"\S+", adjacent)
                if lo <= m.start() < hi and re.fullmatch(r"[一-龥（）()、]+", m[0])
            ]
            if len(words) != 1:
                return ""
            pieces.extend(words)
        return "".join(pieces)

    dep = re.match(r"^\s*\d{3}\s+(?=\d{15})", line)
    code = re.search(r"\s\d{4}[0-9A-Z]{2}\s+(?=\d{3}\s)", line)
    if code:
        name = merge(45, 58)
        if name:
            line = line[: code.end()] + name + " " + line[code.end() :]
    if dep:
        unit = merge(5, 14)
        if unit:
            line = line[: dep.end()] + unit + " " + line[dep.end() :]
    return line


def parse(text, layout):
    groups = defaultdict(list)
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if layout == "jlu":
            line = join_jilin(lines, index)
        a = layouts[layout].search(line)
        if layout == "spu" and not a:
            a = layouts["spu_no_direction"].search(line)
        if not a:
            continue
        x = float(a["written"])
        y = float(a["retest"])
        if not (100 <= x <= 500 and 0 < y <= 500):
            continue
        if "total" in a.groupdict() and abs(x + y - float(a["total"])) > 0.11:
            continue
        name = a["name"]
        unit = a.groupdict().get("unit", "")
        if layout == "nju" and not name.startswith(("学硕-", "专硕-")):
            continue
        if not re.search("[一-龥]", name) or re.search(r"[*=@]|^[-+]", name + unit):
            continue
        if any(
            s.count("（") != s.count("）") or s.count("(") != s.count(")")
            for s in (name, unit)
        ):
            continue
        outcome = None
        if layout == "ustb":
            # Only these three workbooks have a verified final decision column.
            flag = line.split()[-1]
            if flag in ("拟录取", "是"):
                outcome = 1
            elif flag in ("未录取", "否"):
                outcome = 0
        groups[unit, a.groupdict().get("code", ""), name].append((x, y, outcome))
    return [
        dict(unit=u, code=c, major=n, firstLabel="初试", secondLabel="复试", **data)
        for (u, c, n), pairs in groups.items()
        if (data := summary(pairs))
    ]
