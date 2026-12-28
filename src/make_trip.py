"""out/site/trip.html: the trip planner page (IDEA-28, D-75).

One self-contained page beside the maps: the basemap and every place's position (projected as
in make_map.py), the words the sentence reader knows (places.yaml aliases, names.yaml, nearby.yaml)
and data/fares.yaml (+ fares_rates.yaml) go into the page; the network comes from router-data.js (build.py writes it
for the maps' own settings, D-62), loaded with a <script> tag. router.js, fares.js and
trip_parse.js are put into the page as they are.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

import make_map


# Example sentences under "Examples" (Matti, 11.12.2026). Each was planned on the real data when
# added (all reach their end); tests/test_parse_cases.py checks that each still reads cleanly.
EXAMPLES = [
    "From Stockholm to London via Amsterdam, Lyon and Paris and back",
    "Start from Helsinki and visit Berlin, Prague and Vienna, two nights in each, and return to Helsinki",
    "From Hamburg to Rome via Munich and Venice, 3 nights in Rome and back",
    "From Munich to Vienna and back, 3 nights in Vienna, no night trains",
    "From Berlin via Prague and Vienna to Budapest",
    "Copenhagen, Hamburg 2, Amsterdam, Brussels, Paris 3 and back to Copenhagen",
    "From London to Rome via Paris, change in Turin, Florence 2 nights, without night trains",
    "From Helsinki to Lisbon via Stockholm, Copenhagen, Cologne, Paris and Madrid",
]


def vocab(data: Path) -> list:
    """[[name, place, near?], ...]: every name a visitor may write for a place."""
    P = yaml.safe_load((data / "places.yaml").read_text())["places"]
    out = []
    for k, v in P.items():
        out.append([k, k])
        for a in (v or {}).get("aliases") or []:
            out.append([str(a), k])
    f = data / "names.yaml"
    for place, names in ((yaml.safe_load(f.read_text()) or {}) if f.exists() else {}).items():
        if place in P:
            for name in (names or {}).values():
                out.append([str(name), place])
    f = data / "nearby.yaml"
    for hub, towns in ((yaml.safe_load(f.read_text()) or {}) if f.exists() else {}).items():
        if hub not in P:
            continue
        for t in towns or []:
            near = {"town": t["name"], "by": t.get("by", "train"), "time": str(t.get("time", ""))}
            for n in [t["name"], *(t.get("aliases") or [])]:
                out.append([str(n), hub, near])
    return out


TITLE = "Overland train, ferry and bus trip planner without AI – Maata pitkin"
OG_TITLE = "Plan a trip in one sentence without AI"
DESC = ("Write your trip in one sentence - \"From Stockholm to London via Amsterdam, Lyon and Paris and back\" - and get it "
        "day by day by train, ferry and bus, with a rough answer to: is an Interrail pass cheaper than separate tickets?")


def head_tags(root: Path, data: Path) -> str:
    """<title>, description and Open Graph tags for link previews (as make_map.head_tags for the maps, IDEA-11).
    The picture is static/preview-trip.png (made by hand); without it the preview has no picture."""
    import html
    e = lambda x: html.escape(x, quote=True)
    tags = [f"<title>{e(TITLE)}</title>", f'<meta name="description" content="{e(DESC)}">',
            '<meta property="og:type" content="website">', f'<meta property="og:title" content="{e(OG_TITLE)}">',
            f'<meta property="og:description" content="{e(DESC)}">', '<meta name="twitter:card" content="summary_large_image">']
    # the home-screen app (works offline): manifest and icons, written by offline_files()
    tags += ['<link rel="manifest" href="trip.webmanifest">', '<link rel="icon" href="trip-icon-192.png" type="image/png">',
             '<link rel="apple-touch-icon" href="trip-apple-touch-icon.png">',
             f'<meta name="apple-mobile-web-app-title" content="{e(APP_SHORT)}">',
             '<meta name="theme-color" content="#2b5d8a">']
    base = ((yaml.safe_load((data / "places.yaml").read_text()).get("settings") or {}).get("site_url") or "").rstrip("/") + "/"
    if base != "/":
        tags += [f'<meta property="og:url" content="{e(base + "trip.html")}">', f'<link rel="canonical" href="{e(base + "trip.html")}">']
        if (root / "static" / "preview-trip.png").exists():
            tags += [f'<meta property="og:image" content="{e(base + "preview-trip.png")}">',
                     '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
                     '<meta property="og:image:alt" content="The trip planner: a trip from Stockholm via Amsterdam, Lyon, Paris and London drawn on a map of Europe">']
    return "\n".join(tags)


LANGS = ("en", "fi", "sv", "da", "de", "fr", "it")     # as the maps (D-50); the page's language menu (D-79)


def texts(data: Path) -> dict:
    """data/i18n/trip/<lang>.yaml: the page's texts in each language; English is the master."""
    out = {}
    for lang in LANGS:
        f = data / "i18n" / "trip" / f"{lang}.yaml"
        if f.exists():
            out[lang] = yaml.safe_load(f.read_text()) or {}
    return out


def display_names(data: Path) -> dict:
    """{lang: {place: name}} from data/names.yaml (D-50), "all" for the spelling in every language."""
    f = data / "names.yaml"
    out: dict = {}
    for place, names in ((yaml.safe_load(f.read_text()) or {}) if f.exists() else {}).items():
        for lang, name in (names or {}).items():
            out.setdefault(lang, {})[place] = str(name)
    return out


def wiki_files(data: Path, places: dict, site: Path) -> list[Path]:
    """City texts for the trip page's day-by-day list (Matti, 14.12.2026): one small file per language,
    wiki-<lang>.json, which the page loads only when it shows a trip, in the visitor's language - so the
    page itself does not grow. Same texts and rules as the maps (build.wiki_texts, IDEA-22):
    data/wiki/<lang>.yaml with data/wiki/overrides.yaml on top, only https urls, plain fields."""
    d, out = data / "wiki", []
    o = d / "overrides.yaml"
    over_all = (yaml.safe_load(o.read_text()) or {}) if o.exists() else {}
    for f in sorted(d.glob("*.yaml")):
        lang = f.stem
        if lang in ("overrides", "wikidata"):
            continue
        texts, over = yaml.safe_load(f.read_text()) or {}, over_all.get(lang) or {}
        w = {}
        for key in places:
            e = {**(texts.get(key) or {}), **(over.get(key) or {})}
            if e.get("text") and str(e.get("url", "")).startswith("https://"):
                w[key] = {"text": str(e["text"]), "source": str(e.get("source", "")), "url": str(e["url"])}
        path = site / f"wiki-{lang}.json"
        path.write_text(json.dumps(w, ensure_ascii=False, separators=(",", ":")))
        out.append(path)
    return out


def fares(data: Path) -> dict:
    """data/fares.yaml with the separate-ticket rates (data/fares_rates.yaml, fares_from_greenpeace.py) as "rates"."""
    f = yaml.safe_load((data / "fares.yaml").read_text())
    if (data / "fares_rates.yaml").exists():
        f["rates"] = yaml.safe_load((data / "fares_rates.yaml").read_text())
    return f


APP_NAME = "Maata pitkin trip planner"
APP_SHORT = "Trip planner"
ICONS = ("trip-icon-192.png", "trip-icon-512.png", "trip-icon-maskable-512.png", "trip-apple-touch-icon.png")


def offline_files(root: Path, site: Path) -> list[Path]:
    """The trip page as a home-screen app that works without a network (Matti, 16.12.2026).

    trip.webmanifest: name, icons (static/trip-*.png, made once by hand), opens trip.html on its own
    without the browser's bars. trip-sw.js: a service worker for trip.html only (the page registers it
    with scope "trip", so the maps are not touched). It keeps trip.html, router-data.js, the city texts
    (wiki-*.json) and the icons, and answers from them first - the page opens at once, also with no
    network. Its version is a hash of those files, so every build that changes them makes a new
    worker: the browser fetches the new files the next time the page is opened online, and the page
    then offers "Reload" (it never reloads by itself - the visitor may be typing)."""
    import hashlib
    for f in ICONS:                                   # make_map copies static/ too; this makes trip.html alone work
        src = root / "static" / f
        if src.exists():
            (site / f).write_bytes(src.read_bytes())
    files = ["trip.html", "router-data.js", *sorted(p.name for p in site.glob("wiki-*.json")),
             *(f for f in ICONS if (site / f).exists()), "trip.webmanifest"]
    manifest = {"name": APP_NAME, "short_name": APP_SHORT, "description": DESC,
                "start_url": "trip.html", "scope": "trip.html", "id": "trip.html", "display": "standalone",
                "background_color": "#ffffff", "theme_color": "#2b5d8a",
                "icons": [{"src": "trip-icon-192.png", "sizes": "192x192", "type": "image/png"},
                          {"src": "trip-icon-512.png", "sizes": "512x512", "type": "image/png"},
                          {"src": "trip-icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}
    mf = site / "trip.webmanifest"
    mf.write_text(json.dumps(manifest, ensure_ascii=False, indent=1))
    h = hashlib.sha256()
    for f in files:
        if (site / f).exists():
            h.update(f.encode() + b"\0" + (site / f).read_bytes())
    have = [f for f in files if (site / f).exists()]
    sw = (root / "src" / "trip_sw.js").read_text()
    sw = sw.replace('"__VERSION__"', json.dumps(h.hexdigest()[:16])).replace("[/*__FILES__*/]", json.dumps(have))
    path = site / "trip-sw.js"
    path.write_text(sw)
    return [mf, path]


def build(root: Path, site: Path, data: Path | None = None) -> Path:
    data = data or root / "data"
    P = yaml.safe_load((data / "places.yaml").read_text())["places"]
    base = json.loads((data / "basemap.geojson").read_text())
    pts = {k: v for k, v in P.items() if v and "lat" in v and "lon" in v}
    make_map.fit(pts, {}, tuple(base.get("extent", (-32, 25, 50, 72))))   # far places (D-87) left out of the fit, so placed east of the map
    places = {}
    for k, v in pts.items():
        x, y = make_map.project(v["lon"], v["lat"])
        places[k] = {"x": x, "y": y, "c": v.get("country")}
        if v.get("db"):
            places[k]["db"] = v["db"]                 # DB station number, for the bahn.de links (as the maps, D-54)
        if v.get("capital"):
            places[k]["cap"] = 1
        places[k]["la"], places[k]["lo"] = round(v["lat"], 3), round(v["lon"], 3)   # CO2 distances (Matti 16.12.2026)
        if (v.get("min_transfer") or 0) >= 40:
            places[k]["mt"] = v["min_transfer"]     # a change of station inside the city (Paris, London, Madrid, Istanbul)
        if v.get("no_flights"):
            places[k]["nf"] = 1
    w, h = make_map.size()
    settings = yaml.safe_load((data / "places.yaml").read_text()).get("settings") or {}
    page_data = {"places": places, "vocab": vocab(data), "fares": fares(data), "co2": settings.get("co2"),
                 "examples": EXAMPLES, "i18n": texts(data), "display": display_names(data),
                 "goatcounter": (yaml.safe_load((data / "places.yaml").read_text()).get("settings") or {}).get("goatcounter")}
    tpl = (root / "src" / "trip_template.html").read_text().replace("<!--__HEAD__-->", head_tags(root, data))
    src = {k: (root / "src" / f).read_text() for k, f in
           (("ROUTER", "router.js"), ("FARES", "fares.js"), ("PARSE", "trip_parse.js"), ("COMMON", "page_common.js"),
            ("SAVED", "trip_saved.js"))}
    page = (tpl.replace("/*__ROUTER__*/", src["ROUTER"]).replace("/*__FARES__*/", src["FARES"])
               .replace("/*__PARSE__*/", src["PARSE"]).replace("/*__COMMON__*/", src["COMMON"])
               .replace("/*__SAVED__*/", src["SAVED"])
               .replace("/*__DATA__*/null", make_map.script_json(page_data))
               .replace("__BASEMAP__", make_map.basemap_paths(base))
               .replace("__W__", str(w)).replace("__H__", str(h)))
    site.mkdir(parents=True, exist_ok=True)
    path = site / "trip.html"
    path.write_text(page)
    wiki_files(data, places, site)
    offline_files(root, site)                 # after everything it keeps: its version is their hash
    return path


if __name__ == "__main__":                   # python3 src/make_trip.py -> out/site/trip.html (+ router-data.js), then open it
    import sys
    root = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(root))
    from journeys import load
    import build as full_build
    net, _ = load(root / "data")
    full_build.write_router_data(net)
    print(build(root, root / "out" / "site"))
