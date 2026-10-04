"""
Builds terrain_data.json for the expanded Berry / Mahantango region.

  1. DEM  : AWS Terrain Tiles (Terrarium PNG, zoom 12 ~29 m/px) -> resampled grid
  2. OSM  : Overpass API -> roads, streams, rivers/lakes, rail, county & township
            boundaries, named places, peaks and ridges
  3. Merge: keeps the hand-written feature descriptions from v1 and adds every
            OSM place, ridge and major creek with township/county context.

Raw downloads are cached in ./cache so re-runs are fast and offline.
Run with:  python fetch_region.py
"""
import base64
import io
import json
import math
import os
import time

import numpy as np
import requests
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(OUT_DIR, "cache")
os.makedirs(CACHE, exist_ok=True)

# Duncannon / Juniata confluence (S)  ->  Line Mtn / Herndon (N)
# Liverpool & Perry Co. (W)           ->  Hegins / Tower City (E)
LAT_MIN, LAT_MAX = 40.375, 40.775
LON_MIN, LON_MAX = -77.120, -76.420
ZOOM = 12
TARGET_SPACING_M = 80.0
UA = {"User-Agent": "appalachian3d-builder/2.0 (personal terrain viewer)"}

KM_PER_DEG_LAT = 111.32
KM_PER_DEG_LON = 111.32 * math.cos(math.radians((LAT_MIN + LAT_MAX) / 2))
WIDTH_KM = (LON_MAX - LON_MIN) * KM_PER_DEG_LON
HEIGHT_KM = (LAT_MAX - LAT_MIN) * KM_PER_DEG_LAT
COLS = int(round(WIDTH_KM * 1000 / TARGET_SPACING_M))
ROWS = int(round(HEIGHT_KM * 1000 / TARGET_SPACING_M))


# ----------------------------------------------------------------------------
# 1. DEM
# ----------------------------------------------------------------------------
def lonlat_to_px(lon, lat, z):
    n = 256 * 2 ** z
    x = (lon + 180.0) / 360.0 * n
    lat_r = np.radians(lat)
    y = (1.0 - np.log(np.tan(lat_r) + 1.0 / np.cos(lat_r)) / math.pi) / 2.0 * n
    return x, y


def fetch_tile(z, x, y):
    path = os.path.join(CACHE, f"terrarium_{z}_{x}_{y}.png")
    if not os.path.exists(path):
        url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
        for attempt in range(4):
            r = requests.get(url, headers=UA, timeout=30)
            if r.status_code == 200:
                with open(path, "wb") as f:
                    f.write(r.content)
                break
            time.sleep(2 * (attempt + 1))
        else:
            raise RuntimeError(f"tile failed: {url}")
    rgb = np.asarray(Image.open(path).convert("RGB"), dtype=np.float64)
    return rgb[..., 0] * 256 + rgb[..., 1] + rgb[..., 2] / 256 - 32768  # metres


def build_dem():
    px0, py0 = lonlat_to_px(LON_MIN, LAT_MAX, ZOOM)
    px1, py1 = lonlat_to_px(LON_MAX, LAT_MIN, ZOOM)
    tx0, ty0 = int(px0 // 256), int(py0 // 256)
    tx1, ty1 = int(px1 // 256), int(py1 // 256)
    print(f"DEM: {(tx1 - tx0 + 1) * (ty1 - ty0 + 1)} tiles at z{ZOOM}")

    mosaic = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256))
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            mosaic[(ty - ty0) * 256:(ty - ty0 + 1) * 256,
                   (tx - tx0) * 256:(tx - tx0 + 1) * 256] = fetch_tile(ZOOM, tx, ty)

    # Grid source pixels are ~29 m; target is ~80 m, so pre-blur to avoid aliasing.
    mosaic = gaussian_filter(mosaic, sigma=1.1)

    lats = np.linspace(LAT_MAX, LAT_MIN, ROWS)
    lons = np.linspace(LON_MIN, LON_MAX, COLS)
    LON_G, LAT_G = np.meshgrid(lons, lats)
    gx, gy = lonlat_to_px(LON_G, LAT_G, ZOOM)
    gx -= tx0 * 256
    gy -= ty0 * 256
    elev_m = map_coordinates(mosaic, [gy, gx], order=1, mode="nearest")
    return lats, lons, elev_m * 3.28084


# ----------------------------------------------------------------------------
# 2. OSM
# ----------------------------------------------------------------------------
OVERPASS = [
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]


def overpass(name, body):
    path = os.path.join(CACHE, f"osm_{name}.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    q = f"[out:json][timeout:240];\n{body}\nout geom;"
    last = None
    for url in OVERPASS:
        for attempt in range(2):
            try:
                print(f"  overpass {name} -> {url.split('/')[2]}")
                r = requests.post(url, data={"data": q}, headers=UA, timeout=300)
                if r.status_code == 200 and r.text.lstrip().startswith("{"):
                    data = r.json()
                    with open(path, "w", encoding="utf-8") as f:
                        json.dump(data, f)
                    return data
                last = f"{r.status_code}: {r.text[:200]}"
            except requests.RequestException as e:
                last = str(e)
            time.sleep(5)
    raise RuntimeError(f"Overpass failed for {name}: {last}")


BB = f"({LAT_MIN},{LON_MIN},{LAT_MAX},{LON_MAX})"
QUERIES = {
    "roads": f'way["highway"~"^(motorway|trunk|primary|secondary|tertiary|motorway_link|trunk_link|primary_link)$"]{BB};',
    "water": f'(way["waterway"~"^(river|stream|canal)$"]{BB};'
             f'way["natural"="water"]{BB};relation["natural"="water"]{BB};'
             f'way["waterway"="riverbank"]{BB};relation["waterway"="riverbank"]{BB};);',
    "rail": f'way["railway"="rail"]{BB};',
    "places": f'(node["place"~"^(city|town|village|hamlet)$"]{BB};'
              f'node["natural"~"^(peak|saddle)$"]["name"]{BB};'
              f'way["natural"="ridge"]["name"]{BB};'
              f'node["natural"="ridge"]["name"]{BB};'
              f'node["tourism"="viewpoint"]["name"]{BB};'
              f'node["historic"]["name"]{BB};'
              f'way["leisure"~"^(park|nature_reserve)$"]["name"]{BB};'
              f'relation["boundary"="protected_area"]["name"]{BB};);',
    "admin": f'relation["boundary"="administrative"]["admin_level"~"^(6|8)$"]{BB};',
}


# ----------------------------------------------------------------------------
# Geometry helpers
# ----------------------------------------------------------------------------
def dp_simplify(pts, tol_deg):
    """Douglas-Peucker on [(lon,lat), ...] in a locally scaled plane."""
    if len(pts) < 3:
        return pts
    a = np.array(pts)
    sx = math.cos(math.radians(a[0, 1]))
    keep = np.zeros(len(a), dtype=bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(a) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        p0, p1 = a[i], a[j]
        seg = np.array([(p1[0] - p0[0]) * sx, p1[1] - p0[1]])
        seg_len = np.hypot(*seg) or 1e-12
        mid = a[i + 1:j]
        d = np.abs(((mid[:, 0] - p0[0]) * sx) * seg[1] - (mid[:, 1] - p0[1]) * seg[0]) / seg_len
        k = int(np.argmax(d))
        if d[k] > tol_deg:
            idx = i + 1 + k
            keep[idx] = True
            stack += [(i, idx), (idx, j)]
    return [tuple(p) for p in a[keep]]


def line_len_km(pts):
    return sum(math.hypot((b[0] - a[0]) * KM_PER_DEG_LON, (b[1] - a[1]) * KM_PER_DEG_LAT)
               for a, b in zip(pts, pts[1:]))


def flat(pts):
    out = []
    for lon, lat in pts:
        out += [round(lon, 5), round(lat, 5)]
    return out


def geom_pts(g):
    return [(p["lon"], p["lat"]) for p in g]


def assemble_rings(ways):
    """Join way fragments end-to-end into closed rings."""
    segs = [list(w) for w in ways if len(w) >= 2]
    rings = []
    while segs:
        ring = segs.pop(0)
        changed = True
        while ring[0] != ring[-1] and changed:
            changed = False
            for i, s in enumerate(segs):
                if s[0] == ring[-1]:
                    ring += s[1:]
                elif s[-1] == ring[-1]:
                    ring += s[::-1][1:]
                elif s[-1] == ring[0]:
                    ring = s[:-1] + ring
                elif s[0] == ring[0]:
                    ring = s[::-1][:-1] + ring
                else:
                    continue
                segs.pop(i)
                changed = True
                break
        if len(ring) >= 4:
            rings.append(ring)
    return rings


def point_in_ring(lon, lat, ring):
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi + 1e-15) + xi:
            inside = not inside
        j = i
    return inside


def in_bbox(lon, lat, pad=0.0):
    return LON_MIN - pad <= lon <= LON_MAX + pad and LAT_MIN - pad <= lat <= LAT_MAX + pad


def densify(pts, step_deg=0.002):
    out = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step_deg))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return out + pts[-1:]


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    print(f"Region {WIDTH_KM:.1f} km x {HEIGHT_KM:.1f} km -> grid {COLS} x {ROWS}")
    lats, lons, elev = build_dem()

    def sample(lat, lon):
        r = (LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * (ROWS - 1)
        c = (lon - LON_MIN) / (LON_MAX - LON_MIN) * (COLS - 1)
        return float(map_coordinates(elev, [[r], [c]], order=1, mode="nearest")[0])

    osm = {k: overpass(k, q) for k, q in QUERIES.items()}
    TOL = 0.00018  # ~15-20 m

    # --- Admin boundaries (counties = 6, municipalities = 8) ---
    admin = []
    for rel in osm["admin"]["elements"]:
        if rel["type"] != "relation":
            continue
        outers = [geom_pts(m["geometry"]) for m in rel.get("members", [])
                  if m["type"] == "way" and m.get("role") in ("outer", "") and "geometry" in m]
        rings = assemble_rings(outers)
        if not rings:
            continue
        t = rel["tags"]
        admin.append({"name": t.get("name", ""), "level": int(t["admin_level"]),
                      "border_type": t.get("border_type", ""), "rings": rings})
    counties = [a for a in admin if a["level"] == 6]
    munis = [a for a in admin if a["level"] == 8]

    def locate(lon, lat):
        county = next((c["name"] for c in counties if any(point_in_ring(lon, lat, r) for r in c["rings"])), "")
        muni = next((m for m in munis if any(point_in_ring(lon, lat, r) for r in m["rings"])), None)
        return (muni["name"] if muni else ""), county

    boundaries = []
    for a in admin:
        for ring in a["rings"]:
            # clip loosely to bbox so we don't ship whole counties
            pts = [p for p in ring if in_bbox(p[0], p[1], 0.02)]
            if len(pts) < 2:
                continue
            boundaries.append({"lvl": a["level"], "name": a["name"],
                               "p": flat(dp_simplify(pts, TOL * 1.5))})

    # --- Roads ---
    roads = []
    for w in osm["roads"]["elements"]:
        if w["type"] != "way" or "geometry" not in w:
            continue
        t = w["tags"]
        cls = t["highway"].replace("_link", "")
        pts = dp_simplify(geom_pts(w["geometry"]), TOL)
        roads.append({"c": cls, "r": t.get("ref", ""), "n": t.get("name", ""), "p": flat(pts)})

    # --- Rail ---
    rails = [{"n": w["tags"].get("name", w["tags"].get("operator", "")),
              "p": flat(dp_simplify(geom_pts(w["geometry"]), TOL))}
             for w in osm["rail"]["elements"] if w["type"] == "way" and "geometry" in w]

    # --- Streams & water polygons ---
    streams, water_polys, stream_lengths = [], [], {}
    for e in osm["water"]["elements"]:
        t = e.get("tags", {})
        if e["type"] == "way" and t.get("waterway") in ("river", "stream", "canal"):
            pts = geom_pts(e["geometry"])
            L = line_len_km(pts)
            if L < 0.4 and not t.get("name"):
                continue
            name = t.get("name", "")
            streams.append({"k": t["waterway"], "n": name, "p": flat(dp_simplify(pts, TOL))})
            if name:
                s = stream_lengths.setdefault(name, {"len": 0, "best": None, "kind": t["waterway"]})
                s["len"] += L
                if s["best"] is None or L > line_len_km(s["best"]):
                    s["best"] = pts
        elif e["type"] == "way" and (t.get("natural") == "water" or t.get("waterway") == "riverbank"):
            pts = geom_pts(e["geometry"])
            if len(pts) >= 4:
                water_polys.append({"n": t.get("name", ""), "rings": [flat(dp_simplify(pts, TOL * 0.6))]})
        elif e["type"] == "relation":
            outer = assemble_rings([geom_pts(m["geometry"]) for m in e.get("members", [])
                                    if m["type"] == "way" and m.get("role") == "outer" and "geometry" in m])
            inner = assemble_rings([geom_pts(m["geometry"]) for m in e.get("members", [])
                                    if m["type"] == "way" and m.get("role") == "inner" and "geometry" in m])
            rings = [flat(dp_simplify(r, TOL * 0.6)) for r in outer + inner]
            if rings:
                water_polys.append({"n": t.get("name", ""), "rings": rings})

    # ------------------------------------------------------------------
    # Features
    # ------------------------------------------------------------------
    with open(os.path.join(OUT_DIR, "v1_backup", "terrain_data.json"), encoding="utf-8") as f:
        v1 = json.load(f)
    curated = {f["name"].split(" (")[0]: f for f in v1["features"]}
    with open(os.path.join(OUT_DIR, "region_curated.json"), encoding="utf-8") as f:
        extra = json.load(f)
    curated_extra = {f["name"]: f for f in extra["features"]}

    features, seen = [], set()

    def add(feat):
        group = "s:" if feat["category"] == "settlement" else "t:"
        key = group + feat["name"].lower().replace(" mountain ridge", " mountain")
        if key in seen:
            return
        seen.add(key)
        feat["elev_ft"] = int(round(sample(feat["lat"], feat["lon"])))
        if feat["category"] == "settlement" or feat["type"] in ("peak", "mountain", "landmark", "park", "gap"):
            muni, county = locate(feat["lon"], feat["lat"])
            feat["muni"], feat["county"] = muni, county
        features.append(feat)

    # Named ridge lines from OSM, densified so ways that only cross the box still count
    ridge_pts = {}
    for e in osm["places"]["elements"]:
        t = e.get("tags", {})
        if t.get("natural") == "ridge" and e["type"] == "way" and t.get("name"):
            pts = [p for p in densify(geom_pts(e["geometry"])) if in_bbox(*p)]
            ridge_pts.setdefault(t["name"], []).extend(pts)

    # v1 geomorphic features first; ridge pins snap to the real crest near their v1 spot
    for f in v1["features"]:
        if f["category"] == "geomorphic":
            f = dict(f)
            base = f["name"].replace(" Ridge", "")
            if f["type"] == "mountain" and ridge_pts.get(base):
                near = [p for p in ridge_pts[base] if abs(p[0] - f["lon"]) < 0.06] or ridge_pts[base]
                hi = max(near, key=lambda p: sample(p[1], p[0]))
                f["lon"], f["lat"] = round(hi[0], 5), round(hi[1], 5)
            add(f)
    for f in extra["features"]:
        if f["category"] == "geomorphic":
            add(dict(f))

    # Places
    place_rank = {"city": 0, "town": 1, "village": 2, "hamlet": 3}
    places = [e for e in osm["places"]["elements"] if e["type"] == "node" and "place" in e.get("tags", {})]
    places.sort(key=lambda e: place_rank.get(e["tags"]["place"], 9))
    for e in places:
        t = e["tags"]
        name = t.get("name")
        if not name:
            continue
        muni, county = locate(e["lon"], e["lat"])
        # PA boroughs are their own municipality; townships are always "... Township"
        is_borough = muni == name or any(m["name"] == name and m["border_type"] in ("borough", "city")
                                         for m in munis)
        base = curated.get(name) or curated_extra.get(name)
        if is_borough:
            ftype = "borough"
        elif t["place"] == "hamlet":
            ftype = "hamlet"
        else:
            ftype = "village"
        if base:
            desc = base["desc"]
            if base.get("type") == "borough":
                ftype = "borough"
        else:
            where = f"{muni}, {county}" if muni and county else (county or "the region")
            kind = {"borough": "Incorporated borough", "village": "Village",
                    "hamlet": "Rural hamlet"}[ftype]
            desc = f"{kind} in {where}."
            if t.get("population"):
                desc += f" Population ~{int(t['population']):,}." if t["population"].isdigit() else ""
        add({"name": name, "lat": e["lat"], "lon": e["lon"], "type": ftype,
             "category": "settlement", "desc": desc, "osm_place": t["place"]})

    # Curated settlements that OSM didn't return (rare) -- keep v1 coverage complete
    for src in (v1["features"], extra["features"]):
        for f in src:
            if f["category"] == "settlement" and "s:" + f["name"].split(" (")[0].lower() not in seen:
                add(dict(f, name=f["name"].split(" (")[0]))

    # Peaks & named ridges from OSM
    for e in osm["places"]["elements"]:
        t = e.get("tags", {})
        name = t.get("name")
        if not name:
            continue
        if e["type"] == "node" and t.get("natural") == "peak":
            add({"name": name, "lat": e["lat"], "lon": e["lon"], "type": "peak", "category": "terrain",
                 "desc": f"Named summit. Mapped elevation {t['ele']} m." if t.get("ele") else "Named summit."})
        elif e["type"] == "node" and t.get("natural") == "saddle":
            add({"name": name, "lat": e["lat"], "lon": e["lon"], "type": "gap", "category": "terrain",
                 "desc": "Mountain gap / saddle used as a historic crossing."})
        elif t.get("natural") == "ridge" and e["type"] == "way":
            pts = ridge_pts.get(name)
            if not pts:
                continue
            hi = max(pts, key=lambda p: sample(p[1], p[0]))
            info = curated_extra.get(name)
            add({"name": name, "lat": hi[1], "lon": hi[0], "type": "mountain", "category": "terrain",
                 "desc": info["desc"] if info else f"Folded sandstone ridge of the Ridge-and-Valley Province; high point shown."})
        elif t.get("historic") and e["type"] == "node" and t["historic"] not in (
                "memorial", "wayside_cross", "boundary_stone", "milestone", "vehicle", "aircraft", "locomotive"):
            kind = "site" if t["historic"] == "yes" else t["historic"].replace("_", " ")
            add({"name": name, "lat": e["lat"], "lon": e["lon"], "type": "landmark", "category": "culture",
                 "desc": f"Historic {kind}."})
        elif t.get("tourism") == "viewpoint" and e["type"] == "node":
            add({"name": name, "lat": e["lat"], "lon": e["lon"], "type": "landmark", "category": "culture",
                 "desc": "Scenic overlook."})
        elif t.get("leisure") in ("park", "nature_reserve") or t.get("boundary") == "protected_area":
            g = e.get("geometry") or (e.get("members") or [{}])[0].get("geometry")
            if not g:
                continue
            pts = geom_pts(g)
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            if in_bbox(cx, cy) and line_len_km(pts) > 3:
                add({"name": name, "lat": cy, "lon": cx, "type": "park", "category": "culture",
                     "desc": "Public land / protected area (State Game Lands, state forest or park)."})

    # Curated ridges (positions refined to the DEM high point within a small search box)
    for f in extra["features"]:
        if f["type"] == "mountain" and "t:" + f["name"].lower() not in seen:
            best = (f["lat"], f["lon"], -1)
            for dlat in np.linspace(-0.012, 0.012, 13):
                for dlon in np.linspace(-0.02, 0.02, 11):
                    e_ = sample(f["lat"] + dlat, f["lon"] + dlon)
                    if e_ > best[2]:
                        best = (f["lat"] + dlat, f["lon"] + dlon, e_)
            add(dict(f, lat=round(best[0], 5), lon=round(best[1], 5)))

    # Named creeks/rivers longer than 6 km get a label at the middle of their longest piece
    for name, s in sorted(stream_lengths.items(), key=lambda kv: -kv[1]["len"]):
        if s["len"] < 6:
            continue
        pts = [p for p in s["best"] if in_bbox(*p)]
        if not pts:
            continue
        mid = pts[len(pts) // 2]
        info = curated_extra.get(name)
        is_river = name.endswith("River")
        noun = "River" if is_river else "Canal" if "Canal" in name else "Stream"
        add({"name": name, "lat": mid[1], "lon": mid[0], "type": "river" if is_river else "stream",
             "category": "water",
             "desc": info["desc"] if info else f"{noun} with ~{s['len']:.0f} km ({s['len'] * 0.621:.0f} mi) of channel inside the model area."})

    counts = {}
    for f in features:
        counts[f["type"]] = counts.get(f["type"], 0) + 1

    out = {
        "title": "Appalachian Ridge-and-Valley: Berry & Mahantango Mountains, Lykens Valley and the Susquehanna Gaps",
        "bounds": {"lat_min": LAT_MIN, "lat_max": LAT_MAX, "lon_min": LON_MIN, "lon_max": LON_MAX},
        "size_km": [round(WIDTH_KM, 2), round(HEIGHT_KM, 2)],
        "shape": [ROWS, COLS],
        "elev_min_ft": float(elev.min()),
        "elev_max_ft": float(elev.max()),
        "elevations_ft": np.round(elev).astype(int).tolist(),
        "lats": np.round(lats, 6).tolist(),
        "lons": np.round(lons, 6).tolist(),
        "features": features,
        "feature_counts": counts,
        "border_corridors": extra["border_corridors"],
        "overlays": {"roads": roads, "streams": streams, "water": water_polys,
                     "rails": rails, "boundaries": boundaries},
        "sources": "Elevation: AWS Terrain Tiles (USGS 3DEP/NED). Map data © OpenStreetMap contributors (ODbL).",
    }
    path = os.path.join(OUT_DIR, "terrain_data.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    print(f"Wrote {path} ({os.path.getsize(path) / 1e6:.2f} MB)")
    print(f"  elev {out['elev_min_ft']:.0f} - {out['elev_max_ft']:.0f} ft")
    print(f"  roads {len(roads)}, streams {len(streams)}, water polys {len(water_polys)}, "
          f"rail {len(rails)}, boundary rings {len(boundaries)}")
    print(f"  features {len(features)}: {counts}")


if __name__ == "__main__":
    main()
