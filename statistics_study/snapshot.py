"""Step 0, before any journey is worked out: fix which data the study is made from.

Writes router-data.json - the network as src/router.js reads it, the same export the map pages carry
(src/router_data.py) - and out/made-from.json: the commit and the SHA-256 of data/legs.yaml and data/places.yaml.
The journeys in out/ name each leg by its place in that network, so lib.py refuses to read them when the data
of the repository is no longer the data named in out/made-from.json.

    python3 snapshot.py            # from the repository this folder is in (or MAATAPITKIN_REPO)
    python3 snapshot.py --check    # change nothing; say whether the two files still match the repository's data
"""
import json
import sys

from common import HERE, MADE_FROM, REPO, data_now, network, same_data
import router_data                   # of the repository: common.py has put src/ on the path


def export_text(net) -> str:
    return json.dumps(router_data.export(net), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    net, warnings = network()
    text = export_text(net)
    target = HERE / "router-data.json"
    if "--check" in sys.argv:
        ok, why = same_data()
        same_export = target.exists() and target.read_text(encoding="utf-8") == text
        print("out/made-from.json:", "matches the repository's data" if ok else "DOES NOT MATCH\n" + why)
        print("router-data.json:", "is this data's export" if same_export else "IS NOT this data's export")
        sys.exit(0 if ok and same_export else 1)
    summary = json.loads((REPO / "out" / "summary.json").read_text(encoding="utf-8"))
    target.write_text(text, encoding="utf-8")
    made = {**data_now(), "data_generated": summary.get("generated"), "travel_dates": summary.get("dates"),
            "departures": len(net.legs), "places": len(net.places),
            "capitals": sum(1 for p in net.places.values() if p.get("capital"))}
    MADE_FROM.write_text(json.dumps(made, indent=1) + "\n", encoding="utf-8")
    print(f"router-data.json: {len(text.encode()) // 1024} KB; out/made-from.json: {made}")
