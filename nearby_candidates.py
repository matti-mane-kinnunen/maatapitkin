#!/usr/bin/env python3
"""Candidate nearby towns and sights around each capital, from Wikidata - a list for a person to review.

    python3 nearby_candidates.py                       # every capital in places.yaml
    python3 nearby_candidates.py --only Vienna,Prague  # some places (any key in places.yaml)
    python3 nearby_candidates.py --radius 150 --min-sitelinks 30 --top 20

For each place one Wikidata query finds items within --radius km that have an English Wikivoyage
article (a travel destination) and at least --min-sitelinks Wikipedia/Wikimedia sitelinks (how widely
known it is), ranked by sitelinks. A second query sorts them into town / sight / nature / region.
Each candidate is marked when it is already a place on the map (places.yaml) or already in
data/nearby.yaml. Nothing is decided here: the output is a review list, and what is kept goes into
data/nearby.yaml by hand with real travel times (D-64). Distance is straight-line, not travel time.

Writes out/nearby-candidates.md (and .json). Runs where Wikidata can be reached (GitHub Actions:
.github/workflows/nearby-candidates.yml) - not from Claude's shells. The results are third-party
data: written into Markdown as text only, never passed to a shell (D-47).
Wikidata is CC0, so the lists may be kept in the repo if wanted.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
UA = "maatapitkin/0.3 (https://github.com/matti-mane-kinnunen/maatapitkin; nearby-town candidates, run by hand)"
ENDPOINT = "https://query.wikidata.org/sparql"

# The kinds, checked in this order: the first that matches wins (a town on an island is a town).
KINDS = [
    ("town", ["Q486972"]),                                   # human settlement
    ("nature", ["Q473972", "Q23397", "Q8502", "Q46831", "Q23442", "Q40080", "Q39816"]),
    #           protected area, lake, mountain, mountain range, island, beach, valley
    ("region", ["Q56061", "Q82794", "Q6256", "Q3624078"]),   # admin. entity, geographic region, country, state
]


def around_query(lat: float, lon: float, radius: float, min_links: int, wikivoyage: str, limit: int) -> str:
    return f"""
SELECT ?item ?itemLabel ?links ?dist ?wv WHERE {{
  SERVICE wikibase:around {{
    ?item wdt:P625 ?loc .
    bd:serviceParam wikibase:center "Point({lon} {lat})"^^geo:wktLiteral ;
                    wikibase:radius "{radius:g}" ; wikibase:distance ?dist .
  }}
  ?item wikibase:sitelinks ?links .
  FILTER(?links >= {min_links})
  ?wv schema:about ?item ; schema:isPartOf <https://{wikivoyage}.wikivoyage.org/> .
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,mul". }}
}} ORDER BY DESC(?links) LIMIT {limit}"""


def kinds_query(qids: list[str]) -> str:
    pairs = " ".join(f'(wd:{q} "{k}")' for k, qs in KINDS for q in qs)
    items = " ".join(f"wd:{q}" for q in qids)
    return f"""
SELECT ?item ?kind (MAX(?p) AS ?pop) WHERE {{
  VALUES ?item {{ {items} }}
  OPTIONAL {{ VALUES (?cls ?kind) {{ {pairs} }} ?item wdt:P31/wdt:P279* ?cls . }}
  OPTIONAL {{ ?item wdt:P1082 ?p . }}
}} GROUP BY ?item ?kind"""


def sparql(query: str, retries: int = 3) -> list[dict]:
    data = urllib.parse.urlencode({"query": query, "format": "json"}).encode()
    for attempt in range(retries):
        req = urllib.request.Request(ENDPOINT, data=data, headers={
            "User-Agent": UA, "Accept": "application/sparql-results+json",
            "Content-Type": "application/x-www-form-urlencoded"})
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)["results"]["bindings"]
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                wait = int(e.headers.get("Retry-After") or 0) or 10 * (attempt + 1)
                time.sleep(min(wait, 120))
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if attempt < retries - 1:
                time.sleep(10 * (attempt + 1))
                continue
            raise
    return []


def qid(uri: str) -> str:
    return uri.rsplit("/", 1)[-1]


def val(row: dict, key: str) -> str | None:
    return (row.get(key) or {}).get("value")


def parse_around(rows: list[dict]) -> list[dict]:
    """One dict per item (an item with two Wikivoyage links appears once)."""
    seen, out = set(), []
    for r in rows:
        q = qid(val(r, "item") or "")
        if not q or q in seen:
            continue
        seen.add(q)
        label = val(r, "itemLabel") or q
        out.append({"qid": q, "label": q if re.fullmatch(r"Q\d+", label) else label,
                    "links": int(float(val(r, "links") or 0)), "km": round(float(val(r, "dist") or 0), 1),
                    "wikivoyage": val(r, "wv") or ""})
    return out


def parse_kinds(rows: list[dict]) -> dict[str, dict]:
    """{qid: {"kind": first matching kind or "sight", "pop": int|None}}."""
    order = [k for k, _ in KINDS]
    found: dict[str, dict] = {}
    for r in rows:
        q = qid(val(r, "item") or "")
        f = found.setdefault(q, {"kinds": set(), "pop": None})
        if val(r, "kind"):
            f["kinds"].add(val(r, "kind"))
        if val(r, "pop"):
            try:
                f["pop"] = max(f["pop"] or 0, int(float(val(r, "pop"))))
            except ValueError:
                pass
    return {q: {"kind": next((k for k in order if k in f["kinds"]), "sight"), "pop": f["pop"]}
            for q, f in found.items()}


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()


def known_names(places: dict, nearby: dict, wikidata: dict) -> tuple[dict, dict, dict]:
    """Names and Wikidata ids already used: {norm name: place}, {norm name: hub}, {qid: place}."""
    on_map, listed, ids = {}, {}, {}
    for name, p in places.items():
        for n in [name, *((p or {}).get("aliases") or [])]:
            on_map[norm(n)] = name
        if (p or {}).get("wd"):
            ids[str(p["wd"])] = name
    for name, w in (wikidata or {}).items():
        if (w or {}).get("wd"):
            ids.setdefault(str(w["wd"]), name)
    for hub, towns in (nearby or {}).items():
        for t in towns or []:
            for n in [t.get("name", ""), *(t.get("aliases") or [])]:
                listed[norm(n)] = hub
    return on_map, listed, ids


def mark(c: dict, on_map: dict, listed: dict, ids: dict) -> str:
    n = norm(c["label"])
    if c["qid"] in ids:
        return f"on the map ({ids[c['qid']]})"
    if n in on_map:
        return f"on the map ({on_map[n]})"
    if n in listed:
        return f"in nearby.yaml under {listed[n]}"
    return ""


def md_cell(s) -> str:
    """Text for a Markdown table cell: no pipes, no line breaks, no HTML."""
    return re.sub(r"[|\r\n<>]", " ", str(s)).strip()


def markdown(results: list[dict], args) -> str:
    lines = ["# Nearby candidates from Wikidata", "",
             f"Within {args.radius:g} km (straight line), at least {args.min_sitelinks} sitelinks, with an "
             f"article on {args.wikivoyage}.wikivoyage.org; at least {args.min_km:g} km from the place "
             f"(closer ones are sights in the city itself). Ranked by sitelinks. Regions are listed under "
             f"each table. A review list, not data: keep what fits in data/nearby.yaml with real travel times.",
             ""]
    for r in results:
        lines += [f"## {r['place']}", ""]
        if r.get("error"):
            lines += [f"Query failed: {md_cell(r['error'])}", ""]
            continue
        rows = [c for c in r["candidates"] if c["kind"] != "region"][:args.top]
        regions = [c for c in r["candidates"] if c["kind"] == "region"]
        if rows:
            lines += ["| # | Name | Kind | km | Sitelinks | Population | Already | Links |",
                      "|---|---|---|---|---|---|---|---|"]
            for i, c in enumerate(rows, 1):
                pop = f"{c['pop']:,}".replace(",", " ") if c.get("pop") else ""
                links = f"[wd](https://www.wikidata.org/wiki/{c['qid']})"
                if c["wikivoyage"].startswith("https://"):
                    links += f" · [wv]({md_cell(c['wikivoyage'])})"
                lines.append(f"| {i} | {md_cell(c['label'])} | {c['kind']} | {c['km']:g} | {c['links']} | "
                             f"{pop} | {md_cell(c['already'])} | {links} |")
        else:
            lines.append("No candidates.")
        if regions:
            lines += ["", "Regions: " + ", ".join(f"{md_cell(c['label'])} ({c['km']:g} km)" for c in regions[:12])]
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--only", default="", help="places, comma-separated (keys in places.yaml); default: every capital")
    ap.add_argument("--radius", type=float, default=200, help="km around the place (default 200)")
    ap.add_argument("--min-km", type=float, default=15, help="leave out items closer than this (default 15)")
    ap.add_argument("--min-sitelinks", type=int, default=20, help="default 20")
    ap.add_argument("--wikivoyage", default="en", help="which Wikivoyage must have an article (default en)")
    ap.add_argument("--top", type=int, default=25, help="rows per place, regions not counted (default 25)")
    ap.add_argument("--pause", type=float, default=1.0, help="seconds between queries (default 1)")
    ap.add_argument("--out", default="out/nearby-candidates", help="output path without extension")
    args = ap.parse_args()
    if not 1 <= args.radius <= 500 or not re.fullmatch(r"[a-z]{2,3}", args.wikivoyage):
        ap.error("radius must be 1-500 km and --wikivoyage a language code such as en")

    places = yaml.safe_load((ROOT / "data/places.yaml").read_text())["places"]
    nearby = yaml.safe_load((ROOT / "data/nearby.yaml").read_text()) if (ROOT / "data/nearby.yaml").exists() else {}
    wdf = ROOT / "data/wiki/wikidata.yaml"
    wikidata = (yaml.safe_load(wdf.read_text()) or {}) if wdf.exists() else {}
    on_map, listed, ids = known_names(places, nearby, wikidata)

    if args.only.strip():
        wanted = [s.strip() for s in args.only.split(",") if s.strip()]
        unknown = [w for w in wanted if w not in places]
        if unknown:
            print(f"not in places.yaml: {', '.join(unknown)}", file=sys.stderr)
            return 2
    else:
        wanted = [n for n, p in places.items() if (p or {}).get("capital")]

    results = []
    for i, name in enumerate(wanted):
        p = places[name]
        if i:
            time.sleep(args.pause)
        try:
            # ask for more than --top: some go as too close, regions or duplicates
            cands = parse_around(sparql(around_query(p["lat"], p["lon"], args.radius, args.min_sitelinks,
                                                     args.wikivoyage, args.top * 3 + 20)))
            cands = [c for c in cands if c["km"] >= args.min_km]
            kinds = {}
            if cands:
                time.sleep(args.pause)
                try:
                    kinds = parse_kinds(sparql(kinds_query([c["qid"] for c in cands])))
                except Exception as e:          # kinds are a help, not a must
                    print(f"{name}: kinds failed ({e}); all shown as '?'")
            for c in cands:
                k = kinds.get(c["qid"], {"kind": "?" if not kinds else "sight", "pop": None})
                c.update(kind=k["kind"], pop=k["pop"], already=mark(c, on_map, listed, ids))
            results.append({"place": name, "candidates": cands})
            new = sum(1 for c in cands if not c["already"] and c["kind"] != "region")
            print(f"{name}: {len(cands)} candidates, {new} not yet on the map or in nearby.yaml")
        except Exception as e:
            results.append({"place": name, "error": str(e)[:200], "candidates": []})
            print(f"{name}: failed - {e}")

    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".md").write_text(markdown(results, args))
    out.with_suffix(".json").write_text(json.dumps(results, ensure_ascii=False, indent=1))
    print(f"wrote {out.with_suffix('.md').relative_to(ROOT)} and .json")
    return 1 if results and all(r.get("error") for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
