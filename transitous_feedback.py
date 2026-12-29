#!/usr/bin/env python3
"""What our lookups have learned about Transitous' data, gathered for feedback to Transitous (Matti, 29.12.2026).

    python3 transitous_feedback.py > transitous-feedback.md

Transitous (https://transitous.org) is run by volunteers. This does NOT report anything by itself: it
collects, from what is already in the repo, the cases worth a look, grouped by country, so that a person
can pick the clearest few, check them once more and report them by hand (GitHub issues, after looking
for open ones - a missing country is often known already). Sections:

  1. Trains Transitous lacks or has only partly - own-times lines in pairs.txt whose comment (or the
     comment block just above) says so, with the source we checked (bahn.de, the operator ...)
  2. Wrong labels - the same, where a comment says Transitous labels something wrongly
  3. Lookups that find nothing, too little or one way only - check_thin.py's report
  4. Station search - places whose first lookup took the wrong stop (places.yaml: "was ...")
  5. Reservation flags - services the data marks "compulsory" that are free (data/reservations_ok.txt)
"""
from __future__ import annotations

import collections
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
LINE = re.compile(r"^\s*(?P<a>.+?)\s*->\s*(?P<b>.+?)\s*:\s*(?P<rest>[^#]*?)\s*(?:#\s*(?P<note>.*))?$")
MISSING = re.compile(r"transitous[^.;]*?(lacks|has no|not in|no trains|found no|finds no|found none|"
                     r"does not offer|found nothing|may not see)|not in transitous|'\*' found nothing", re.I)
PARTLY = re.compile(r"transitous[^.;]*?\b(only|had it|has it|had only)\b", re.I)
LABEL = re.compile(r"transitous[^.;]*?\blabels?\b", re.I)


def places() -> dict:
    return yaml.safe_load((ROOT / "data" / "places.yaml").read_text(encoding="utf-8"))["places"]


def own_time_lines() -> list[dict]:
    """pairs.txt lines (own times, and '*' lines - used only for labels), each with its comment and the comment block above it."""
    out, block = [], []
    for n, raw in enumerate((ROOT / "pairs.txt").read_text(encoding="utf-8").splitlines(), 1):
        s = raw.strip()
        if not s:
            block = []
            continue
        if s.startswith("#"):
            if not LINE.match(s.lstrip("#")) or "->" not in s:     # a comment, not a line switched off
                block.append(s.lstrip("# ").strip())
            continue
        m = LINE.match(s)
        if not m:
            continue
        note = (m["note"] or "").strip()
        prev = out[-1] if out else None
        if not note and prev and prev["n"] == n - 1 and (prev["a"], prev["b"]) == (m["a"], m["b"]):
            note = prev["note"]                    # more trains of the same line under one comment
        out.append({"n": n, "a": m["a"], "b": m["b"], "rest": m["rest"].strip(), "note": note,
                    "star": m["rest"].strip().startswith("*"),
                    "block": "" if note else " ".join(block)})
        if note:
            block = []                             # a comment block heads the lines right under it, until one has its own
    return out


def country(p: dict, name: str) -> str:
    return str((p.get(name) or {}).get("country") or "?")


def section_trains(P: dict) -> str:
    groups = {"missing": collections.defaultdict(list), "partly": collections.defaultdict(list),
              "label": collections.defaultdict(list)}
    for l in own_time_lines():
        text = l["note"] or l["block"]
        both = text
        kind = ("label" if LABEL.search(both) else "missing" if MISSING.search(both)
                else "partly" if PARTLY.search(both) else None)
        if not kind or (l["star"] and kind != "label"):     # a '*' line counts only for a wrong label
            continue
        key = " - ".join(sorted({country(P, l["a"]), country(P, l["b"])}))
        groups[kind][key].append(f'- {l["a"]} -> {l["b"]}: {l["rest"]}  _(pairs.txt line {l["n"]}: {text})_')
    out = []
    for kind, title in (("missing", "1. Trains Transitous lacks (we checked them elsewhere)"),
                        ("partly", "1b. Trains Transitous has only on some days, or with other times"),
                        ("label", "2. Wrong labels")):
        g = groups[kind]
        if not g:
            continue
        out.append(f"## {title}\n")
        for key in sorted(g):
            out.append(f"**{key}**\n")
            out += sorted(set(g[key])) + [""]
    return "\n".join(out)


def section_thin() -> str:
    r = subprocess.run([sys.executable, str(ROOT / "check_thin.py")], capture_output=True, text=True, cwd=ROOT)
    if r.returncode or not r.stdout.strip():
        return "## 3. Lookups that find little\n\n_check_thin.py reported nothing" + \
               (f" (it failed: {r.stderr.strip().splitlines()[-1]})" if r.returncode and r.stderr.strip() else "") + "._\n"
    return "## 3. Lookups that find nothing, too little or one way only (check_thin.py)\n\n" + \
           "_Before reporting one: is there really a direct train? Often the journey changes, or leaves from another station._\n\n" + \
           r.stdout.strip() + "\n"


def section_stations() -> str:
    rows = []
    for raw in (ROOT / "data" / "places.yaml").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s+\"?([^\":]+)\"?:\s*\{.*\}\s*#\s*(.*)$", raw)
        if m and re.search(r"\(was |\bwas \d|the lookup took", m[2]):
            rows.append(f"- {m[1]}: {m[2]}")
    if not rows:
        return ""
    return ("## 4. Station search: the first match was the wrong stop\n\n"
            "_Our lookup asks Transitous' geocoder for the place name and takes its first answer. Where that was a "
            "bus stop, a park-and-ride or a namesake, its ranking may interest them (main stations first)._\n\n"
            + "\n".join(rows) + "\n")


def section_reservations() -> str:
    f = ROOT / "data" / "reservations_ok.txt"
    rows = [l for l in f.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")] if f.exists() else []
    if not rows:
        return ""
    return ("## 5. Reservation flags: \"compulsory\" in the data, free in fact\n\n"
            "_These come from the operators' feeds, so they are feedback for the feed rather than for Transitous._\n\n"
            + "\n".join(f"- {r.strip()}" for r in rows) + "\n")


def main() -> int:
    P = places()
    parts = ["# Feedback for Transitous - collected from Maata pitkin's lookups\n",
             "_Not to be sent as it is: pick the clearest cases, check them once more against the operator, "
             "look for an open issue, and report a few at a time. Countries are the ISO codes of both ends._\n",
             section_trains(P), section_thin(), section_stations(), section_reservations()]
    print("\n".join(p for p in parts if p))
    return 0


if __name__ == "__main__":
    sys.exit(main())
