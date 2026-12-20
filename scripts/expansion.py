"""Rebuild the extended university, Guangdong and provincial-service aggregates."""

import argparse, json
from pathlib import Path
from scripts.allocations import DATA, check
from scripts.archive_refresh import cached_download
from scripts import local_exams, more_programmes, guangdong

SCHOOLS = {
    "dl": "dlut",
    "fj": "fjnu",
    "cu": "cueb",
    "nj": "njupt",
    "tj": "tongji",
    "dg": "dgut",
}
REGIONS = {"bj": "北京", "gd": "广东", "hb": "湖北", "hn": "河南", "ln": "辽宁"}
ROUND_FILES = {
    2022: ["gk9.pdf", "gk1.pdf"],
    2023: ["gg23.zip"],
    2024: ["gg24.zip"],
    2025: ["gdk25h.pdf", "gdk25p.pdf"],
    2026: ["gg26h.pdf", "gg26p.pdf"],
}
TOTALS = {
    "广东": [12308, 13708, 15801, 18258, 17307, 17419, 11779],
    "北京": [3620, 3553, 4266, None, 4361, 4487, 3694],
    "湖北": [None] * 4 + [10457, 10008, 8027],
    "河南": [None] * 3 + [9134, 9900, 10993, 10429],
    "辽宁": [None] * 3 + [7492, 6996, 7841, 6007],
}


def build(folder, fetch=False):
    pins = json.loads((DATA / "expansion-inputs.json").read_text())
    local = {}
    pg = {}
    for name, s in pins.items():
        path = folder / name
        check(fetch or path.exists(), "Missing " + name)
        cached_download(s["url"], path, s["hash"], s.get("pdf"))
        key = path.stem[:2]
        year = "20" + path.stem[2:4]
        if key in REGIONS and path.stem.endswith("t"):
            region = REGIONS[key]
            rows = local_exams.jobs(path)
            check(
                sum(r[2] for r in rows) == TOTALS[region][int(year) - 2020],
                "Position total changed",
            )
            local.setdefault(region, {})[year] = dict(
                rows=rows, url=s["url"], page=s["page"]
            )
            if region == "辽宁":
                groups = local_exams.liaoning(path)
                for i in range(1, 6):
                    check(
                        sum(r[i] for r in groups["cities"])
                        + groups["outsideCities"][i - 1]
                        == sum(r[i] for r in rows),
                        "City balance",
                    )
                local[region][year].update(groups)
        elif key in SCHOOLS:
            scope, rows = more_programmes.extract(path.stem, path.read_text())
            check(
                len(rows) >= (20 if key == "dg" else 40)
                and all(r[0] and r[1] for r in rows),
                "Review graduate row coverage " + name,
            )
            pg.setdefault(SCHOOLS[key], {})[year] = dict(
                scope=scope, rows=rows, url=s["url"]
            )
    filings = [
        guangdong.report(y, [folder / k for k in ks], [pins[k]["url"] for k in ks])
        for y, ks in ROUND_FILES.items()
    ]
    for name, obj in [
        ("filing-extra", filings),
        ("graduate-extension", pg),
        ("local-exams", local),
    ]:
        target = DATA / (name + ".json")
        temp = target.with_suffix(".tmp")
        temp.write_text(
            json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n"
        )
        temp.replace(target)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--fetch", action="store_true")
    opt = p.parse_args()
    build(opt.folder, opt.fetch)
