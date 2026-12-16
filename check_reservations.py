#!/usr/bin/env python3
"""Trains the timetable data marks "reservation compulsory" but our fee rules charge nothing for
(Matti, 16.12.2026; D-80). Reads the lookup log, where add_leg.py lists every direct train that
Transitous marked COMPULSORY, and runs each through the same rules as the trip page
(data/fares.yaml `rules`, classify() in src/fares.js, via Node).

    python3 check_reservations.py lookup.log > reservations.md     # empty when nothing to report

Reported: trains an Interrail pass covers in our rules with no fee (or an unknown fee) although the
data says a reservation is compulsory - probably a missing rule in data/fares.yaml, as the night trains
were (13.12.2026). Trains our rules treat as not covered by the pass (buses, Morocco) are left out.
The data is not always right either (Renfe's AVE is marked "none", for one): check before adding a rule.
data/reservations_ok.txt lists services checked and found free ('A -> B | service' or 'service', # why).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import make_trip  # noqa: E402

HEAD = "Compulsory reservation in the timetable data"
LINE = re.compile(r"^\s+(.+?) -> (.+?) \| (.*?) \| (day|night) \| (.*)$")

NODE = r"""
const F = require(process.argv[1]); const inp = JSON.parse(require("fs").readFileSync(0, "utf8"));
const out = inp.rows.map(r => { const c = F.classify({ frm: r.from, to: r.to, service: r.service, mode: "train", night: r.night }, inp.places, inp.cfg);
  return { cover: c.cover, fee: c.fee, unknown: !!c.unknownFee }; });
process.stdout.write(JSON.stringify(out));
"""


def rows_from(log: str) -> list[dict]:
    rows, on = [], False
    for line in log.splitlines():
        if line.startswith(HEAD):
            on = True
            continue
        if on:
            m = LINE.match(line)
            if not m:
                if line.strip() and not line.startswith(" "):
                    on = False
                continue
            rows.append({"from": m[1], "to": m[2], "service": m[3], "night": m[4] == "night", "labels": m[5]})
    return rows


def ok_list() -> list[str]:
    f = ROOT / "data" / "reservations_ok.txt"
    return [l.split("#", 1)[0].strip() for l in f.read_text(encoding="utf-8").splitlines()] if f.exists() else []


def main() -> int:
    log = Path(sys.argv[1]).read_text(encoding="utf-8") if len(sys.argv) > 1 else sys.stdin.read()
    rows = rows_from(log)
    if not rows:
        return 0
    places = {k: {"country": str(v.get("country", ""))} for k, v in
              (yaml.safe_load((ROOT / "data" / "places.yaml").read_text())["places"] or {}).items() if isinstance(v, dict)}
    cfg = make_trip.fares(ROOT / "data")
    res = subprocess.run(["node", "-e", NODE, str(ROOT / "src" / "fares.js")], input=json.dumps(
        {"rows": rows, "places": places, "cfg": cfg}), capture_output=True, text=True, check=True)
    ok = [x for x in ok_list() if x]
    miss = []
    for r, c in zip(rows, json.loads(res.stdout)):
        if c["cover"] != "pass":
            continue
        if not c["unknown"] and c["fee"] and max(c["fee"]) > 0:
            continue
        key = f"{r['from']} -> {r['to']} | {r['service']}"
        if key in ok or r["service"] in ok:
            continue
        miss.append((r, "fee unknown" if c["unknown"] else "no fee"))
    if not miss:
        return 0
    print("Trains the timetable data marks *reservation compulsory*, but our rules in data/fares.yaml charge no fee "
          "for with an Interrail pass. Probably a missing rule - check the real fee (interrail.eu, the operator) and add "
          "a rule, or list the service in data/reservations_ok.txt if it really is free.\n")
    print("| From → to | Service | | Our rules | Trains, e.g. |\n|---|---|---|---|---|")
    for r, why in sorted(miss, key=lambda x: (x[0]["service"], x[0]["from"])):
        print(f"| {r['from']} → {r['to']} | {r['service']} | {'night' if r['night'] else 'day'} | {why} | {r['labels']} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
