"""Keep published school lines independent of intake counts and equity measures."""

import base64, csv, gzip, json, re
from collections import defaultdict
from pathlib import Path
from scripts.allocations import DATA, REJECT, SLUG, check, BASE
from scripts.archive_refresh import cached_download

TRACKS = {"物理类", "历史类", "理科", "文科", "综合", "蒙授理科", "蒙授文科"}


def positive(raw):
    return (
        int(raw.split(".")[0])
        if re.fullmatch(r"[0-9]+(?:\.0+)?", raw) and int(raw.split(".")[0]) > 0
        else None
    )


def valid(s):
    return s not in ("", "<NA>", "nan", "-", "--", "无", "None", "null")


def build(folder, fetch=False, save=None):
    manifest = json.loads((DATA / "allocation-inputs.json").read_text())
    out = {}
    if save:
        output = csv.writer(save)
        output.writerow(
            [
                "province",
                "year",
                "school_label",
                "track",
                "batch",
                "minimum_low",
                "minimum_high",
                "best_rank",
                "last_rank",
                "unique_records",
                "with_rank",
                "source",
            ]
        )
    for province, slug in SLUG.items():
        values = defaultdict(set)
        urls = {}
        for year in range(2017, 2026):
            rel = f"data/{year}/{slug}/school-admission.csv"
            if rel not in manifest or ("reported", str(year), province) in REJECT:
                continue
            path = folder / rel
            check(fetch or path.exists(), "Missing " + rel)
            cached_download(BASE + rel, path, manifest[rel])
            with path.open(encoding="utf-8-sig") as f:
                for r in csv.DictReader(f):
                    if (
                        r["year"] != str(year)
                        or (r["province"] if r["province"] != "内蒙" else "内蒙古")
                        != province
                    ):
                        continue
                    name, batch, track = [
                        r[k].strip() for k in ("university_name", "batch", "category")
                    ]
                    track = {"文": "文科", "理": "理科"}.get(track, track)
                    score = positive(r["min_score"])
                    if not (
                        valid(name)
                        and valid(batch)
                        and re.search("[一-龥]", name)
                        and track in TRACKS
                        and score
                        and 100 < score <= (900 if province == "海南" else 750)
                    ):
                        continue
                    check(
                        not any(
                            s.startswith(("=", "+", "-", "@")) for s in (name, batch)
                        ),
                        "Review spreadsheet label",
                    )
                    ranking = positive(r["min_rank"])
                    if ranking and ranking > 2000000:
                        ranking = None
                    values[year, name, track, batch].add(
                        (
                            score,
                            ranking,
                            r["university_code"],
                            r["major_group"],
                            r["subject_req"],
                        )
                    )
                    urls[year] = BASE + rel
        if not values:
            continue
        names = {}
        tracks = {}
        batches = {}
        rows = []
        for (y, name, track, batch), v in sorted(values.items(), reverse=True):
            scores = [x[0] for x in v]
            ranks = [x[1] for x in v if x[1]]
            fields = [
                min(scores),
                max(scores),
                min(ranks, default=None),
                max(ranks, default=None),
                len(v),
                len(ranks),
            ]
            rows.append(
                [
                    y,
                    names.setdefault(name, len(names)),
                    tracks.setdefault(track, len(tracks)),
                    batches.setdefault(batch, len(batches)),
                    *fields,
                ]
            )
            if save:
                output.writerow([province, y, name, track, batch, *fields, urls[y]])
        raw = json.dumps(
            [list(names), list(tracks), list(batches), rows],
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode()
        out[province] = dict(
            urls=urls,
            names=len(names),
            records=len(rows),
            blob=base64.b64encode(
                gzip.compress(raw, compresslevel=6, mtime=0)
            ).decode(),
        )
        print(province, len(rows), len(names), flush=True)
    return out


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--csv", type=Path)
    p.add_argument("--fetch", action="store_true")
    a = p.parse_args()
    from contextlib import nullcontext

    with (
        a.csv.open("w", encoding="utf-8-sig", newline="")
        if a.csv
        else nullcontext(None)
    ) as f:
        obj = build(a.folder, a.fetch, f)
    check(len(obj) >= 25, "Review province coverage")
    (DATA / "cutoffs.json").write_text(
        json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
