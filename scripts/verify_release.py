"""Guard the Pages upload against an offline review payload or unexpected files."""

from pathlib import Path
import json
import os

root = Path(__file__).resolve().parents[1]
out = root / "dist"
if os.environ.get("EXAM_REVIEW_PATH"):
    raise SystemExit("A private source was configured")
index = out / "index.html"
if set(out.iterdir()) != {index} or index.is_symlink():
    raise SystemExit("Expected just the standard index.html")
html = index.read_text(encoding="utf8")
for marker in (
    "85490d65c34ba310adaa559bfc5bb89817176c94",
    'paperRefs":',
    'paperRefs\\":',
    "EXAM_REVIEW_PATH",
    "/Users/",
    "dist-review/",
):
    if marker in html:
        raise SystemExit("Unexpected local review material")
if "https://github.com/yuruotao/examination-equity" not in html:
    raise SystemExit("Unexpected repository link in the public dashboard")
for release in ("score-additions", "graduate-history", "jobs-history"):
    data = json.loads((root / "data" / (release + ".json")).read_text())
    sample = next(iter(next(iter(data.values())).values()))
    url = (
        next(iter(sample["tracks"].values()))["url"]
        if "tracks" in sample
        else sample["url"]
    )
    if url not in html:
        raise SystemExit("Missing source from " + release)
print("Standard site with all three public datasets verified")
