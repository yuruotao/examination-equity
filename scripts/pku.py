"""Rebuild department and programme plans from checked PKU directory PDFs.

Optional fetch populates a local cache of pinned, public department tables only.
Files and totals must reconcile before the bundled snapshot is replaced.
"""

from pathlib import Path
import argparse, hashlib, json, re, subprocess, time
from urllib.request import urlopen

DATA = Path(__file__).resolve().parents[1] / "data"


def extract(s):
    if not re.search(r"计划招生数 +拟接收推免数", s):
        return "format", []
    data = []
    for l in s.splitlines():
        if re.search(r"\d+ +\d+ +\d+ +\d+(?:\s|$)", l) and not re.match(
            r"^\s*[A-Z0-9]{6,7}\s+", l
        ):
            return "unparsed", []
        if re.match(r"^\s*[A-Z0-9]{6,7}\s+", l):
            m = re.match(
                r"^\s*([A-Z0-9]{6,7})\s+.*?(\d+) +(\d+) +(\d+) +(\d+)(?:\s|$)", l
            )
            if not m:
                return "line", []
            code, a, b, c, d = m.groups()
            r = [int(x) for x in [a, b, c, d]]
            if r[0] < r[2] or r[1] < r[3]:
                return "out_of_range", []
            if [code, *r] in data:
                continue
            data.append([code, *r])
    if not data or len({r[0] for r in data}) != len(data):
        return "empty_or_dup", []
    header = re.search(r"计划招生数 +((?:非?全日制\d+人[，。]?){1,2})", s)
    tm = re.search(r"拟接收推免人数 +(\d+)人", s)
    sums = [sum(r[i] for r in data) for i in range(1, 5)]
    if not header and not tm:
        return "rows", data
    if not header or not tm:
        return "missing_header", []
    plan = dict(re.findall(r"(非?全日制)(\d+)人", header[1]))
    if [int(plan.get(m, 0)) for m in ["全日制", "非全日制"]] != sums[:2] or int(
        tm[1]
    ) != sum(sums[2:]):
        return "conflict", []
    return "totals", data


def rebuild(cache, fetch=False):
    sources = json.loads((DATA / "pku-inputs.json").read_text())
    records = {}
    for rel, info in sources.items():
        year, u = rel.split("/")
        key = Path(u).stem[-3:]
        path = cache / rel
        source = f"https://admission.pku.edu.cn/zsxx/sszs/zyml/{year}/yx/zsml_ss_yx_00{key}.pdf"
        if info["url"] != source:
            raise ValueError(rel)
        if fetch and not path.exists():
            time.sleep(1)
            with urlopen(source, timeout=25) as f:
                buf = f.read(20_000_000)
            if hashlib.sha256(buf).hexdigest() != info["sha256"]:
                raise ValueError(rel)
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(buf)
        if hashlib.sha256(path.read_bytes()).hexdigest() != info["sha256"]:
            raise ValueError(rel)
        text = subprocess.run(
            ["pdftotext", "-layout", str(path), "-"],
            capture_output=True,
            encoding="utf-8",
            check=True,
        ).stdout
        st, rows = extract(text)
        if st != ("totals" if int(year) <= 2024 else "rows") or not rows:
            raise ValueError((rel, st))
        departments = records.setdefault(year, {})
        if key in departments:
            raise ValueError(rel)
        departments[key] = [info["name"], st, rows]
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="Retrieve missing pinned PDFs from the university",
    )
    args = parser.parse_args()
    result = rebuild(args.cache, args.fetch)
    (DATA / "pku-plans.json").write_text(
        json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
