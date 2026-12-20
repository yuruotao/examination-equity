"""First regular Guangdong filing rounds by school code and subject."""

from collections import defaultdict
import re, subprocess, zipfile
import xml.etree.ElementTree as ET
from scripts.allocations import check, match

# Number of published group lines and forwarded files in each table.
EXPECTED = {
    2022: ((1448, 78163), (2566, 195409)),
    2023: ((1511, 74488), (2666, 198537)),
    2024: ((1560, 70827), (3121, 209754)),
    2025: ((1637, 66013), (3503, 218024)),
    2026: ((1797, 74979), (4250, 239161)),
}


def line_items(pdf):
    xml = subprocess.run(
        ["pdftotext", "-bbox", "-", "-"], input=pdf, capture_output=True, check=True
    ).stdout
    for page in ET.fromstring(xml).findall(".//{*}page"):
        lines = []
        for word in sorted(
            page.findall(".//{*}word"), key=lambda w: float(w.get("yMin"))
        ):
            if word.text in list("广东省教育考试院"):
                continue
            if (
                not lines
                or float(word.get("yMin")) - float(lines[-1][0].get("yMin")) > 2
            ):
                lines.append([])
            lines[-1].append(word)
        for line in lines:
            r = [v.text for v in sorted(line, key=lambda w: float(w.get("xMin")))]
            if not re.fullmatch("[0-9]{5}", r[0]):
                continue
            check(len(r) >= 7, "Unexpected PDF layout")
            # Some long parenthetical annotations wrap onto a second line.
            name = re.split(r"[(（]", "".join(r[1:-5]))[0]
            yield r[0], name, *r[-5:]


def documents(paths):
    if len(paths) == 2:
        yield from (p.read_bytes() for p in paths)
    else:
        with zipfile.ZipFile(paths[0]) as archive:
            files = {}
            for n in archive.namelist():
                try:
                    label = n.encode("cp437").decode("gbk")
                except UnicodeError:
                    label = n
                if "普通类" in label and label.endswith(".pdf"):
                    files["历史" if "历史" in label else "物理"] = n
            for s in ["历史", "物理"]:
                yield archive.read(files[s])


def report(year, paths, urls):
    rows = []
    for i, (track, pdf) in enumerate(zip(["历史类", "物理类"], documents(paths))):
        groups = defaultdict(list)
        seen = set()
        for code, name, key, plan, forwarded, score, rank in line_items(pdf):
            check((code, key) not in seen, "Repeated school group")
            seen.add((code, key))
            groups[code].append([name, int(plan), int(forwarded), score, rank])
        check(
            (len(seen), sum(r[2] for g in groups.values() for r in g))
            == EXPECTED[year][i],
            "Check primary table totals",
        )

        def span(group, k):
            active = [r[k] for r in group if r[2] > 0]
            if not active or not all(s.isdigit() for s in active):
                return [None, None]
            return [min(map(int, active)), max(map(int, active))]

        for code, g in groups.items():
            names = list(dict.fromkeys(r[0] for r in g))
            name = " / ".join(names)
            rows.append(
                [
                    i if len(paths) > 1 else 0,
                    track,
                    code,
                    name,
                    sum(r[1] for r in g),
                    sum(r[2] for r in g),
                    match(name),
                    len(g),
                    *span(g, 3),
                    *span(g, 4),
                ]
            )
    return dict(year=str(year), region="广东", scope="groups", urls=urls, rows=rows)
