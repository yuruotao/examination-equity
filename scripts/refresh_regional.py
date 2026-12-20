"""Rebuild the additional graduate and provincial releases from reviewed sources."""

import argparse
import subprocess
import json
from pathlib import Path
from urllib.parse import urlsplit

from scripts import regional_lists, school_intake
from scripts.archive_refresh import cached_download
from scripts.regional_lists import DATA


def inputs():
    files = {}
    for school in json.loads((DATA / "school-inputs.json").read_text()).values():
        for record in school.values():
            key = record["file"]
            entry = (record["url"], record["sha256"])
            if files.setdefault(key, entry) != entry:
                raise ValueError("Conflicting pins for " + key)
    for province in json.loads((DATA / "regional-inputs.json").read_text()).values():
        for release in province.values():
            for key, record in release["files"].items():
                entry = (record["url"], record["sha256"])
                if files.setdefault(key, entry) != entry:
                    raise ValueError("Conflicting pins for " + key)
    for key, (url, sha) in files.items():
        parsed = urlsplit(url)
        if (
            Path(key).name != key
            or parsed.scheme != "https"
            or not parsed.hostname
            or not parsed.hostname.endswith((".edu.cn", ".gov.cn"))
            or parsed.username
            or parsed.port
            or parsed.fragment
        ):
            raise ValueError("Unreviewed source for " + key)
        yield key, url, sha


def refresh(cache, fetch=False):
    if fetch:
        failures = []
        for name, url, sha in inputs():
            try:
                cached_download(url, cache / name, sha)
            except (
                ValueError,
                OSError,
                RuntimeError,
                subprocess.SubprocessError,
            ) as exc:
                failures.append((name, str(exc)))
        if failures:
            raise ValueError(
                f"Review {len(failures)} inputs before rebuilding: {failures}"
            )
    reports = school_intake.build(cache)
    regions = regional_lists.build(cache)
    for name, data in (("school-intake", reports), ("regional-lists", regions)):
        dest = DATA / (name + ".json")
        tmp = dest.with_suffix(".tmp")
        tmp.write_text(
            json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"
        )
        tmp.replace(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument(
        "--fetch", action="store_true", help="Download missing public originals"
    )
    args = parser.parse_args()
    refresh(args.cache, args.fetch)
