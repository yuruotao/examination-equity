"""Link national discipline totals explicitly. Never infer origin from training location."""

from bs4 import BeautifulSoup
from scripts.refresh import check
import re

SUBJECTS = "哲学 经济学 法学 教育学 文学 历史学 理学 工学 农学 医学 军事学 管理学 艺术学 交叉学科".split()


def collect(path, ug=False):
    out = {}
    for tr in BeautifulSoup(path.read_text(), "html.parser").select("tr"):
        cells = [
            re.sub(r"\s+", "", td.get_text())
            for td in tr.find_all("td", recursive=False)
        ]
        if len(cells) < 5 or (not ug and len(cells) != 13):
            continue
        name = next(
            (
                x
                for x in SUBJECTS
                + ["总计", "其中：女", "#女", "#：女", "学术", "专业学位"]
                if cells[0].startswith(x)
            ),
            None,
        )
        if cells[0] == "管理Administrators":
            name = "管理学"
        if ug and cells[0].startswith(("职业教育试点", "本科层次职业")):
            name = "职业教育"
        if not name or cells[0].startswith("总计中"):
            continue
        if "女" in name:
            name = "女性"
        check(name not in out, "Ambiguous field " + name)
        values = [int(v) if v else None for v in cells[1 : 4 if ug else 10]]
        out[name] = values
    check(len(out) >= 14, "Incomplete fields " + str(path))
    for i, n in enumerate(out["总计"]):
        check(
            sum(
                (row[i] or 0)
                for key, row in out.items()
                if key in SUBJECTS + ["职业教育"]
            )
            == n,
            "Field total mismatch " + str(path) + " " + str(i),
        )
    return out


def build(folder, manifest, snapshot):
    results = {}
    for y in map(str, range(2013, 2023)):
        paths = [p + y + ".html" for p in ["disc", "fac", "inst", "sub"]]
        all_pg, college, inst, ug = [
            collect(folder / f, f.startswith("sub")) for f in paths
        ]
        for k, values in all_pg.items():
            for i, v in enumerate(values):
                check(
                    (college[k][i] or 0) + (inst[k][i] or 0) == (v or 0),
                    "University and institute split " + y + k + str(i),
                )
        for key, i in [
            ("masterNew", 5),
            ("doctorNew", 4),
            ("masterGrads", 2),
            ("doctorGrads", 1),
            ("pgNew", 3),
        ]:
            check(
                sum(r[key] for r in snapshot["regional"][y].values())
                == all_pg["总计"][i],
                "Province mismatch " + y + key,
            )
        results[y] = {
            "all": all_pg,
            "universities": college,
            "institutes": inst,
            "ug": ug,
            "urls": [manifest[f]["url"] for f in paths],
        }
    return results
