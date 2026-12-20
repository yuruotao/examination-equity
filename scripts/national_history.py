"""Add fixed, sourced national participation counts. Registration and attendance differ."""

import json
import re
from decimal import Decimal
from bs4 import BeautifulSoup
from scripts.refresh import DATA, check


def table(path):
    rows = {}
    for tr in BeautifulSoup(path.read_text(), "html.parser").select("tr"):
        cells = [td.get_text("", strip=True) for td in tr.select("td")]
        if not cells:
            continue
        y = cells[0].removesuffix("年")
        if y.isdigit() and len(y) == 4:
            check(y not in rows, "Duplicate year")
            rows[y] = cells
    return rows


def build(folder, manifest):
    data, sources = [
        json.loads((DATA / (k + ".json")).read_text()) for k in ["snapshot", "sources"]
    ]

    def insert(group, y, n, url):
        check(n > 0 and data[group].get(y, n) == n, "Recheck " + group + y)
        data[group][y] = n
        sources[group][y] = url

    def wan(v):
        check(re.fullmatch(r"\d+(?:\.\d+)?万?", v), "Check unit")
        return int(Decimal(v.removesuffix("万")) * 10000)

    graduate = table(folder / "ky.html")
    early = table(folder / "ky2.html")
    chsi = table(folder / "ky3.html")
    for i in range(2000, 2020):
        y = str(i)
        n = wan(graduate[y][1])
        check(n == wan((early if i <= 2015 else chsi)[y][1]), "Graduate count differs")
        insert(
            "graduate", y, n, manifest["ky2.html" if i <= 2015 else "ky3.html"]["url"]
        )
    civil = table(folder / "cs0.html")
    for i in range(2003, 2019):
        y = str(i)
        attendance = civil[y][4]
        n = int(attendance) if y == "2003" else wan(attendance)
        check(n <= wan(civil[y][3]), "More attendees than qualified")
        insert("civil", y, n, manifest["cs0.html"]["url"])
    # Hunan HR bureau article, reviewed aggregate from text, no automated fetch.
    insert(
        "civil",
        "2019",
        920000,
        "https://rst.hunan.gov.cn/xxgk/gzdt/zwdt/201812/t20181203_5227244.html",
    )
    for obj in [data, sources]:
        for k in ["graduate", "civil"]:
            obj[k] = dict(sorted(obj[k].items()))
    return {"snapshot": data, "sources": sources}
