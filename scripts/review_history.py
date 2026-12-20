"""Extend an offline review from a locally supplied CSV. No dataset is downloaded.

python -m scripts.review_history archive.csv review.json output.json audit.csv
Keep private inputs, outputs and audit outside this repository.
"""

from pathlib import Path
from collections import defaultdict, Counter
import argparse, csv, hashlib, json, subprocess

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://github.com/sdgedfegw/Gaokao-score-distribution/tree/85490d65c34ba310adaa559bfc5bb89817176c94"
CHECKSUM = "50b24bd8872107620b659f9da97517daeac58e01e83945dce20a8370ade28f25"


def bands(records, maximum):
    out = []
    last = maximum + 1
    previous = 0
    for hi, lo, count, total in records:
        if not all(x.isdecimal() for x in (hi, lo, count, total)):
            return "missing_value"
        hi, lo, count, total = map(int, (hi, lo, count, total))
        if not 0 <= lo <= hi < last:
            return "range_or_order"
        if previous + count != total:
            return "inconsistent_cumulative"
        previous = total
        last = lo
        out.append([lo, hi, total])
    if not previous or len(out) < 5:
        return "insufficient"
    return out


def compare(records, known):
    ref = {lo: n for lo, hi, n in records}
    matches = [ref[lo] == n for lo, n in known if lo in ref]
    return len(matches), sum(matches)


def extend(path, private, public):
    if hashlib.sha256(path.read_bytes()).hexdigest() != CHECKSUM:
        raise ValueError("Different source snapshot")
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig") as f:
        rows = csv.reader(f)
        next(rows)
        for hi, lo, count, total, region, track, year, mx, mode in rows:
            track = "综合" if track.endswith("综合") else track
            groups[year, region, track, int(mx), mode].append((hi, lo, count, total))
    audit = [
        [
            "year",
            "province",
            "track",
            "rows",
            "status",
            "overlapping_thresholds",
            "identical_counts",
            "source",
        ]
    ]
    extra = {}
    for (y, p, t, m, mode), rs in sorted(groups.items()):
        table = bands(rs, m)
        meta = public.get(y, {}).get(p, {})
        ref = meta.get("tracks", {}).get(t)
        local = private.get("bands", {}).get(y, {}).get(p, {}).get(t)
        compared = same = 0
        if isinstance(table, str):
            status = table
        elif ref:
            compared, same = compare(table, [(lo, n) for lo, hi, n in ref["bands"]])
            status = (
                "existing_match" if compared and compared == same else "existing_other"
            )
        elif meta.get("max") and (meta["max"] != m or t not in meta["tracks"]):
            status = "different_population"
        elif mode == "3+3" and t != "综合" and int(y) >= 2020:
            status = "different_population"
        else:
            if local:
                compared, same = compare(table, local[-1])
            if local and (compared != same or compared < 5):
                status = "review_conflict_or_sparse"
            else:
                status = "supplement_matched" if local else "supplement_single_source"
                region = extra.setdefault(y, {}).setdefault(
                    p, dict(mode=mode, max=m, paper=None, tracks={})
                )
                if m != region["max"] or t in region["tracks"]:
                    raise ValueError((y, p, t))
                region["tracks"][t] = dict(
                    bands=table, url=ORIGIN, secondary=True, checked=compared
                )
        audit.append([y, p, t, len(rs), status, compared, same, ORIGIN])
    return extra, audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["csv", "review", "output", "audit"]:
        parser.add_argument(name, type=Path)
    opts = parser.parse_args()
    paths = [p.resolve() for p in vars(opts).values()]
    if any(p.is_relative_to(ROOT) for p in paths) or len(set(paths)) != 4:
        raise ValueError("Use distinct, external paths")
    review = json.loads(opts.review.read_text())
    public = json.loads(
        subprocess.check_output(
            [
                "node",
                "--input-type=module",
                "-e",
                "import {archive} from './src/scores.js';console.log(JSON.stringify(archive))",
            ],
            cwd=ROOT,
        )
    )
    extra, audit = extend(opts.csv, review, public)
    opts.output.write_text(
        json.dumps(
            dict(**{k: v for k, v in review.items() if k != "extra"}, extra=extra),
            ensure_ascii=False,
            separators=(",", ":"),
        )
    )
    opts.output.chmod(0o600)
    with opts.audit.open("w", encoding="utf-8-sig") as f:
        csv.writer(f).writerows(audit)
    print(Counter(r[4] for r in audit[1:]))
    print(
        min(extra),
        max(extra),
        len(set(p for year in extra.values() for p in year)),
        sum(
            len(t["bands"])
            for year in extra.values()
            for region in year.values()
            for t in region["tracks"].values()
        ),
    )
