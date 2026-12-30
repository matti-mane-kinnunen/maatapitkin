"""The dashboard's documents as files for db_write_files: dash/meta, dash/params, datasets/<id>, files/<name>.
   python3 make_docs.py urls.json   (urls.json: {dataset id: "/_blob/<id>"} from upload_asset)"""
import datetime as dt
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = str(HERE / "out" / "docs"); os.makedirs(OUT, exist_ok=True)
urls = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else {}
now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
DS = {
 "summary": ("Headline numbers", "The page's headline figures, one row: pairs of capitals, share and hours that night trains save, the split of the time."),
 "origins": ("Starting cities", "One row per starting city (49 capitals and Hamburg): its journeys to the other capitals summed up."),
 "od": ("Pairs of cities", "One row per pair of cities: the shortest journey of Tue 12.1.2027 with and without night trains, and what its time is made of."),
 "budget": ("Time by kind", "Share of door-to-door hours by kind (trains, ferries, buses, waiting, hotels) per starting city, with and without night trains."),
 "dest": ("Destinations", "One row per destination capital: journeys from the other 48 capitals summed up, with its coordinates."),
 "places": ("Places on the way", "Per place: how many of the shortest capital-to-capital journeys pass through, spend a night or wait there."),
 "links": ("Connections ridden", "Per connection between two places: how many of the shortest capital-to-capital journeys ride it."),
 "reach": ("Capitals within N hours", "How many capitals are reached within a number of hours, per starting city, with and without night trains."),
 "direction": ("There and back", "Each pair of capitals in both directions: the shortest journey each way and the gap."),
 "weekday": ("Day of travel", "Mean hours from being ready (06:00, 17:00) until arrival on Tue, Fri, Sat and Sun, per starting city."),
 "dephour": ("Hour of departure", "Number of shortest journeys by hour of first departure, with and without night trains."),
 "length": ("Saving by journey length", "Night-train saving by the length of the journey without night trains."),
 "history": ("Build history", "Every build the update workflow committed since 31.10.2026: size of the network and what it reached from Helsinki."),
 "network": ("Network in numbers", "Counts of places, capitals, timetable entries, departures and connections in the data."),
 "whatif": ("What-if runs", "Connections taken out of the data, or synthetic ones put in, with every baseline journey worked out again: hours of later or earlier arrival."),
 "basemap": ("Country outlines", "Country outlines for the maps on the page, from the repository's data/basemap.geojson (Natural Earth, public domain)."),
}
files = []
def doc(path, data):
    fn = os.path.join(OUT, path.replace("/", "__") + ".json")
    json.dump(data, open(fn, "w"), ensure_ascii=False)
    files.append({"op": "set", "path": path, "file_path": fn}); return fn
doc("dash/meta", {"title": "Maata pitkin in numbers", "lang": "en"})
doc("dash/params", {"origin": "Helsinki", "ntm": "hours", "bm": "with"})
for i, (title, desc) in DS.items():
    if i not in urls:
        print("no url for", i); continue
    doc(f"datasets/{i}", {"title": title, "description": desc,
                          "source": {"kind": "file", "url": urls[i], "name": f"{i}.json", "format": "json"},
                          "updated": {"at": now, "by": "Claude"}, "fixed": True})
W = str(HERE / "web")
for name in ("index.html", "style.css", "app.js"):
    text = open(os.path.join(W, name)).read()
    assert len(text.encode()) < 250_000, name
    doc(f"files/{name}", {"text": text})
json.dump(files, open(os.path.join(OUT, "_files.json"), "w"), indent=1)
print(len(files), "documents;", sum(os.path.getsize(f["file_path"]) for f in files) // 1024, "KB")
