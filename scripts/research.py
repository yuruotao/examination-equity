"""Build reviewed cross-exam snapshots. Raw inputs stay outside the repository."""

import argparse
import csv
import json
import subprocess
from collections import defaultdict
from pathlib import Path
import xlrd
from scripts.allocations import check, checksum, DATA, match
from scripts.archive_refresh import cached_download
from scripts import civil_service, graduate_tables, national_history, discipline


def filings(folder, manifest, export=None):
    out = []
    for name, metadata in manifest.items():
        if not name.startswith(("zjfile", "sdfile")):
            continue
        path = folder / name
        is_zj = name.startswith("zj")
        year = "20" + name[6:8]
        # Hash before decompression. The two reviewed RARs each contain one XLS.
        if path.suffix == ".rar":
            raw = subprocess.check_output(["bsdtar", "-xOf", str(path)])
        else:
            raw = path.read_bytes()
        doc = xlrd.open_workbook(file_contents=raw)
        sh = doc.sheet_by_index(0)
        header = sh.row_values(0 if is_zj else 1)
        check(
            header
            == (
                [
                    "学校代号",
                    "学校名称",
                    "专业代号",
                    "专业名称",
                    "计划数",
                    "分数线",
                    "位次",
                ]
                if is_zj
                else ["专业代号及名称", "院校代号及名称", "选考科目要求", "最低位次"]
            ),
            "Review columns",
        )
        records = defaultdict(list)
        seen = set()
        for i in range(1 if is_zj else 2, sh.nrows):
            row = sh.row_values(i)
            if is_zj:
                code, school, prog, _, plan, score, rank = row
                if plan == "":
                    check(
                        not "".join(row).strip() or "".join(row).startswith("注"),
                        "Review missing plan",
                    )
                    continue
                check(
                    (code, prog) not in seen and plan > 0 and int(plan) == plan,
                    "Duplicate or bad plan",
                )
                seen.add((code, prog))
            else:
                _, label, _, rank = row
                code, school, plan, score = label[:4], label[4:], None, None
            check(code and school, "Blank school")
            records[code, school].append((plan, score, rank))
        if export:
            export.mkdir(exist_ok=True, parents=True)
            with (export / (name[:2] + year + "-programmes.csv")).open(
                "w", encoding="utf-8-sig", newline=""
            ) as f:
                writer = csv.writer(f)
                writer.writerow(header + ["source"])
                for i in range(1 if is_zj else 2, sh.nrows):
                    row = sh.row_values(i)
                    if is_zj and row[4] == "":
                        continue
                    writer.writerow(
                        [int(x) if isinstance(x, float) else x for x in row]
                        + [metadata["page"]]
                    )
        rows = []
        for (code, label), group in records.items():
            scores = [int(s) for _, s, _ in group if s]
            ranks = [
                int(r) for _, _, r in group if r and str(r).replace(".0", "").isdigit()
            ]
            rows.append(
                [
                    0,
                    "综合",
                    code,
                    label,
                    sum(int(g[0]) for g in group) if is_zj else None,
                    None,
                    match(label),
                    len(group),
                    min(scores, default=None),
                    max(scores, default=None),
                    min(ranks, default=None),
                    max(ranks, default=None),
                ]
            )
        print(name, len(rows), sum(x[7] for x in rows))
        out.append(
            dict(
                year=year,
                region="浙江" if is_zj else "山东",
                scope="section" if is_zj else "rankOnly",
                urls=[metadata["page"]],
                rows=rows,
            )
        )
    return out


def refresh(folder, fetch=False, export=None):
    manifest = json.loads((DATA / "research-inputs.json").read_text())
    for name, m in manifest.items():
        path = folder / name
        if fetch:
            # Public Git blob URLs identify the reviewed workbook or census file.
            # Fall back to the pinned raw URL only on transport failure.
            if "blob" in m and not path.exists():
                try:
                    cached_download(m["blob"], path, m["hash"])
                except subprocess.CalledProcessError:
                    cached_download(m["url"], path, m["hash"])
            else:
                cached_download(m["url"], path, m["hash"], m.get("pdf"))
        check(path.exists() and checksum(path) == m["hash"], "Review source " + name)
    snapshots = {
        "filing-extension": filings(folder, manifest, export),
        "graduate-programmes": graduate_tables.build(folder, manifest),
        "civil-service": civil_service.build(folder),
    }
    snapshots.update(national_history.build(folder, manifest))
    snapshots["disciplines"] = discipline.build(folder, manifest, snapshots["snapshot"])
    for key, value in snapshots.items():
        path = DATA / (key + ".json")
        tmp = path.with_suffix(".tmp")
        opts = (
            {"indent": 2}
            if key in ("snapshot", "sources")
            else {"separators": (",", ":")}
        )
        tmp.write_text(json.dumps(value, ensure_ascii=False, **opts) + "\n")
        tmp.replace(path)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--export", type=Path)
    args = p.parse_args()
    refresh(args.cache, args.fetch, args.export)
