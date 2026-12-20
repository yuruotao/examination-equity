"""Guard the Pages upload, including every deferred chunk, against private data."""

import gzip
import json
import os
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = root / "dist"
if os.environ.get("EXAM_REVIEW_PATH"):
    raise SystemExit("A private source was configured")
index = out / "index.html"
assets = out / "assets"
if set(out.iterdir()) != {index, assets} or not assets.is_dir():
    raise SystemExit("Expected the Pages entry point and asset directory only")
if index.is_symlink() or assets.is_symlink():
    raise SystemExit("Refusing symlinked release files")
files = [index]
for file in assets.iterdir():
    if (
        not file.is_file()
        or file.is_symlink()
        or not re.fullmatch(r"[\w.-]+-[\w-]{8}\.(js|css|woff2)", file.name)
        or file.name.lower().startswith(("review", "_virtual_review"))
    ):
        raise SystemExit(f"Unexpected asset {file.name}")
    if file.suffix == ".woff2":
        if file.read_bytes()[:4] != b"wOF2":
            raise SystemExit("Invalid font asset")
    else:
        files.append(file)

html = index.read_text(encoding="utf8")
refs = re.findall(r'(?:src|href)="\./assets/([\w.-]+)"', html)
if not any(x.endswith(".js") for x in refs) or not any(x.endswith(".css") for x in refs):
    raise SystemExit("Expected split public dashboard assets")
initial = [index] + [assets / name for name in set(refs)]
budget = sum(len(gzip.compress(f.read_bytes(), compresslevel=6)) for f in initial)
if budget > 200_000:
    raise SystemExit(f"Initial HTML, JS and CSS exceed the 200 kB budget ({budget})")
print(f"Initial HTML, JS and CSS: {budget:,} bytes gzip")

content = "\n".join(f.read_text(encoding="utf8") for f in files)
for marker in (
    "85490d65c34ba310adaa559bfc5bb89817176c94",
    'paperRefs":',
    'paperRefs\\":',
    "EXAM_REVIEW_PATH",
    "/Users/",
    "dist-review/",
):
    if marker in content:
        raise SystemExit("Unexpected local review material")
if "https://github.com/yuruotao/examination-equity" not in content:
    raise SystemExit("Unexpected repository link in the public dashboard")
for release in ("score-additions", "graduate-history", "jobs-history"):
    data = json.loads((root / "data" / (release + ".json")).read_text())
    sample = next(iter(next(iter(data.values())).values()))
    url = (
        next(iter(sample["tracks"].values()))["url"]
        if "tracks" in sample
        else sample["url"]
    )
    if url not in content:
        raise SystemExit("Missing source from " + release)
print("Standard site with all three public datasets verified")
