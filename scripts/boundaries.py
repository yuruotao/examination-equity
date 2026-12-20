"""Derive local review layers from an unmodified WGS84 district shapefile.

Run with a private input path and a separate output directory. Requires
pyshp >= 3, shapely >= 2.1 (GEOS >= 3.12), numpy and pyproj.
"""

import argparse
from collections import defaultdict
from pathlib import Path
import json
import zipfile

import numpy as np
from pyproj import Transformer
import shapefile
import shapely as sh
from shapely.geometry import shape, mapping

# Albers equal-area conic. Web display paths are projected, GIS exports remain WGS84.
PROJECT = Transformer.from_crs(
    4326,
    "+proj=aea +lat_1=25 +lat_2=47 +lat_0=35 +lon_0=105 +datum=WGS84 +units=m",
    always_xy=True,
)


def short(name):
    for suffix in (
        "壮族自治区",
        "维吾尔自治区",
        "回族自治区",
        "自治区",
        "特别行政区",
        "省",
        "市",
    ):
        if name.endswith(suffix):
            return name[: -len(suffix)]
    return name


def merge(parts):
    geom = sh.coverage_union_all(parts)
    if not geom.is_valid:
        geom = sh.union_all(parts)
    if (
        geom.is_empty
        or geom.geom_type not in ("Polygon", "MultiPolygon")
        or not geom.is_valid
    ):
        raise ValueError("Invalid merged geometry")
    return geom


def simplify(source, tol):
    groups = defaultdict(list)
    with shapefile.Reader(str(source)) as sf:
        for x in sf.iterShapeRecords():
            r = x.record
            g = shape(x.shape.__geo_interface__)
            if not g.is_valid:
                g = sh.union_all([q for q in sh.get_parts(sh.make_valid(g)) if q.area])
            groups[r.pr_adcode, r.pr_name, r.ct_adcode, r.ct_name].append(g)
    orig = [merge(p) for p in groups.values()]
    if not sh.coverage_is_valid(orig):
        raise ValueError("City polygons overlap or have unmatched edges")
    simple = sh.coverage_simplify(orig, tol)
    if not sh.coverage_is_valid(simple) or not all(sh.is_valid(simple)):
        raise ValueError("Simplification broke shared borders")
    cities = dict(zip(groups, simple, strict=True))
    subs = defaultdict(list)
    for key, geom in cities.items():
        subs[key[:2]].append(geom)
    provinces = {k: merge(v) for k, v in subs.items()}
    if len(provinces) != 34 or not sh.coverage_is_valid(list(provinces.values())):
        raise ValueError("Invalid province coverage")
    area = lambda a: sum(sh.area(sh.transform(a, PROJECT.transform, interleaved=False)))
    drift = 100 * (area(simple) / area(orig) - 1)
    if abs(drift) > 0.2:
        raise ValueError("Area drift exceeds tolerance")
    print(
        f"{sum(map(len,groups.values()))} districts, {len(cities)} city groups, {len(provinces)} provinces. Area change {drift:.5f}%"
    )
    return provinces, cities


def write_shape(dest, layer, source):
    path = dest / layer
    with shapefile.Writer(
        str(path), shapeType=shapefile.POLYGON, encoding="utf-8"
    ) as out:
        for k, length in zip(
            ("pr_adcode", "pr_name", "ct_adcode", "ct_name"), (6, 80, 6, 100)
        ):
            out.field(k, "C", size=length)
            if k == "pr_name" and layer == "provinces":
                break
        for key, g in source.items():
            out.shape(mapping(sh.orient_polygons(g, exterior_cw=True)))
            out.record(*key)
    with shapefile.Reader(str(path)) as check:
        assert len(check) == len(source)
        assert all(shape(s.__geo_interface__).is_valid for s in check.iterShapes())
    path.with_suffix(".cpg").write_text("UTF-8")


def make_paths(provs, cities):
    def project(g):
        return sh.transform(g, PROJECT.transform, interleaved=False)

    # Separate the southern offshore polygons into an inset without changing the GIS shapes.
    mainland = [
        g for geom in provs.values() for g in sh.get_parts(geom) if g.bounds[3] >= 18
    ]
    west, south, east, north = sh.total_bounds(project(mainland))
    scale = 710 / (east - west)

    def xy(x, y):
        return (x - west) * scale + 25, (north - y) * scale + 15

    def draw(parts):
        paths = []
        for poly in parts:
            for ring in [poly.exterior, *poly.interiors]:
                coords = np.array(ring.coords[:-1])
                xx, yy = xy(*PROJECT.transform(coords[:, 0], coords[:, 1]))
                pts = np.rint(np.stack([xx, yy], axis=1) * 10).astype(int)
                pts = pts[np.any(pts != np.roll(pts, 1, axis=0), axis=1)]
                if len(pts) < 3:
                    # Tiny islands that collapse at web resolution still have an SVG mark.
                    paths.append(f"M{round(xx[0]*10)} {round(yy[0]*10)}h1v1h-1Z")
                    continue
                delta = np.diff(pts, axis=0)
                paths.append(
                    "M%d %dl" % tuple(pts[0])
                    + " ".join("%d %d" % tuple(d) for d in delta)
                    + "Z"
                )
        return "".join(paths)

    out = {}
    for key, g in provs.items():
        big = [p for p in sh.get_parts(g) if p.bounds[3] >= 18]
        islands = [p for p in sh.get_parts(g) if p.bounds[3] < 18]
        main = project(big)
        l, b, r, t = sh.total_bounds(main)
        x, y = xy(l, t)
        pos = sh.maximum_inscribed_circle(
            max(main, key=lambda p: p.area), tolerance=1500
        ).coords[0]
        record = {
            "path": draw(big),
            "center": [round(i) for i in xy(*pos)],
            "box": [round(v, 2) for v in (x, y, (r - l) * scale, (t - b) * scale)],
            "cities": [],
        }
        if islands:
            record["offshore"] = draw(islands)
            il, ib, ir, it = sh.total_bounds(project(islands))
            record["inset"] = [
                round(i) for i in (*xy(il, it), (ir - il) * scale, (it - ib) * scale)
            ]
        for k, city in cities.items():
            if k[:2] == key:
                record["cities"].append([k[2], k[3], draw(sh.get_parts(city))])
        out[short(key[1])] = record
    return out


def build(source, dest, web, tol):
    if "WGS_1984" not in source.with_suffix(".prj").read_text():
        raise ValueError("Expected geographic WGS84 coordinates")
    dest.mkdir(parents=True, exist_ok=True)
    provs, cities = simplify(source, tol)
    for layer, items in [("provinces", provs), ("cities", cities)]:
        write_shape(dest, layer, items)
        (dest / (layer + ".prj")).write_bytes(source.with_suffix(".prj").read_bytes())
        with zipfile.ZipFile(dest / (layer + ".zip"), "w", zipfile.ZIP_DEFLATED) as z:
            for ext in (".shp", ".shx", ".prj", ".dbf", ".cpg"):
                z.write(dest / (layer + ext), layer + ext)
    web.write_text(
        json.dumps(make_paths(provs, cities), ensure_ascii=False, separators=(",", ":"))
        + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("dest", type=Path)
    parser.add_argument("web", type=Path)
    parser.add_argument("--tolerance", type=float, default=0.045)
    a = parser.parse_args()
    build(a.source, a.dest, a.web, a.tolerance)
