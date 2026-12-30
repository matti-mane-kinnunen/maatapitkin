"""The build history as the repository holds it: every commit of the update workflow ("maatapitkin-bot")
that touched out/summary.json, with what the build reached and the door-to-door times of its route tables."""
import json
import re
import subprocess

from common import OUT, REPO
import whats_changed as wc           # of the repository: common.py has put it on the path

def git(*a):
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, check=True).stdout

rows = []
log = git("log", "--format=%H|%aI|%an|%s", "--", "out/summary.json").splitlines()
print("commits touching out/summary.json:", len(log))
for line in reversed(log):
    sha, when, who, subj = line.split("|", 3)
    try:
        summ = json.loads(git("show", f"{sha}:out/summary.json"))
    except Exception as e:
        print("no summary at", sha[:7], e); continue
    names = [n for n in git("ls-tree", "-r", "--name-only", sha, "out/").split("\n") if re.fullmatch(r"out/routes(-[\w-]+)?\.md", n)]
    maps = {}
    for n in names:
        p = wc.parse(git("show", f"{sha}:{n}"))
        if p["origin"]:
            maps[p["origin"]] = {"date": p["date"].isoformat() if p["date"] else None,
                                 "modes": {m: {"label": v["label"], "times": v["times"]} for m, v in p["modes"].items()}}
    try:
        pairs = sum(1 for l in git("show", f"{sha}:pairs.txt").splitlines() if "->" in l and not l.lstrip().startswith("#"))
    except Exception:
        pairs = None
    origins = {}
    top = {k: summ.get(k) for k in ("generated", "dates", "departures", "warnings", "capitals", "places_reached", "draft")}
    main_origin = "Helsinki"
    origins[main_origin] = top
    for o, v in (summ.get("origins") or {}).items():
        origins[o] = {k: v.get(k) for k in ("generated", "dates", "departures", "warnings", "capitals", "places_reached", "draft")}
    rows.append({"sha": sha[:7], "when": when, "who": who, "subject": subj, "pairs_lines": pairs,
                 "departures": summ.get("departures"), "summary": origins, "maps": maps})
json.dump(rows, open(OUT / "history.json", "w"))
print("builds:", len(rows), "first", rows[0]["when"], "last", rows[-1]["when"])
for r in rows[:: max(1, len(rows) // 12)]:
    s = r["summary"].get("Helsinki", {})
    caps = s.get("capitals") or {}
    first = next(iter(caps.values()), None)
    print(r["when"][:10], r["sha"], "departures", r["departures"], "pairs", r["pairs_lines"], "maps", len(r["maps"]), "Helsinki capitals", first, "places", (list((s.get("places_reached") or {}).values()) or [None])[0] if isinstance(s.get("places_reached"), dict) else s.get("places_reached"))
