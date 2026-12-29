#!/usr/bin/env python3
"""Which page texts are missing in which language (IDEA-13).

    python3 check_i18n.py          # all languages
    python3 check_i18n.py fi       # one

Lists, per language: keys English has but the language lacks (they show in English), keys the
language has that English doesn't (typos or leftovers), and whether its user guide exists.
Also: keys the page or the build use that are not in en.yaml (they would show as the bare key).
The same for the trip planner's texts (data/i18n/trip/, src/trip_template.html, src/fares.js).
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).parent
I18N = ROOT / "data" / "i18n"
en = yaml.safe_load((I18N / "en.yaml").read_text(encoding="utf-8"))

used = set()
for f in ["src/map_template.html", "src/make_map.py", "build.py"]:
    s = (ROOT / f).read_text(encoding="utf-8")
    used |= set(re.findall(r"\{\{(\w+)\}\}", s))                       # {{key}} in the page
    used |= set(re.findall(r"\bT\(\s*\"(\w+)\"\s*[,)]", s))          # T("key", …) in the script
    used |= set(re.findall(r"\bi18n\.t\(\s*\w+,\s*\"(\w+)\"", s))     # i18n.t(tx, "key", …)
used.discard("key")                                                # the word in comments: {{key}}
used |= {"weekdays_short", "_locale", "part_morning", "part_afternoon", "part_evening",
         "opt_fastest", "opt_fewest_changes", "opt_fewest_hotels",      # looked up indirectly
         "stop_no_stop", "stop_no_dest", "cmp_longer", "cmp_shorter", "cmp_same",
         "veh_train", "veh_night_train", "veh_ferry", "veh_night_ferry", "veh_bus", "veh_metro",
         "chip_metro", "chip_ferry", "chip_night_ferry", "co2_no_flight", "co2_less", "co2_same", "co2_more"}
problems = 0
missing_en = sorted(k for k in used if k not in en)
if missing_en:
    problems += 1
    print("Used but not in en.yaml:", ", ".join(missing_en))
unused = sorted(k for k in en if k not in used and not k.startswith("_"))
if unused:
    print("In en.yaml but not used:", ", ".join(unused))

langs = sys.argv[1:] or sorted(p.stem for p in I18N.glob("*.yaml") if p.stem != "en")
for lang in langs:
    f = I18N / f"{lang}.yaml"
    d = yaml.safe_load(f.read_text(encoding="utf-8")) if f.exists() else {}
    d = d or {}
    gaps = [k for k in en if k not in d]
    extra = [k for k in d if k not in en]
    guide = (ROOT / "src" / "guide" / f"{lang}.html").exists()
    print(f"\n{lang}: {len(en) - len(gaps)}/{len(en)} texts, user guide {'yes' if guide else 'NO (English shown)'}")
    if gaps:
        print("  missing (shown in English):", ", ".join(gaps))
    if extra:
        problems += 1
        print("  not in English (typo?):", ", ".join(extra))
# The two links the script looks for are inside translated texts (Gemini's review, 29.12.2026)
for lang in ["en"] + langs:
    f = I18N / f"{lang}.yaml"
    d = (yaml.safe_load(f.read_text(encoding="utf-8")) if f.exists() else {}) or {}
    if "credit" in d and 'id="guide-link"' not in str(d["credit"]):
        problems += 1
        print(f"\n{lang}: `credit` has no link with id=\"guide-link\" - the user guide could not be opened from the page")

# --- the trip planner: data/i18n/trip/<lang>.yaml against src/trip_template.html and src/fares.js ---
TRIP = I18N / "trip"
ten = yaml.safe_load((TRIP / "en.yaml").read_text(encoding="utf-8"))
page = (ROOT / "src" / "trip_template.html").read_text(encoding="utf-8")
code = page + "".join((ROOT / "src" / f).read_text(encoding="utf-8") for f in ("fares.js", "trip_saved.js", "trip_parse.js"))
tused = set(re.findall(r"\bT\(\s*\"(\w+)\"\s*[,)]", page))                 # T("key", …)
tused |= set(re.findall(r"data-i[a-z]*=\"(\w+)\"", page))                    # data-i="key" and data-ia / -ih / -ip
tused |= set(re.findall(r"\bk:\s*\"(\w+)\"", code))                        # fares.js: noteKeys {k: "note_…"}
prefixes = tuple(set(re.findall(r"\bT\(\s*\"(\w+_)\"\s*\+", page)))        # T("mode_" + m): any key that begins so
print(f"\ntrip planner: {len(ten)} texts")
tmissing = sorted(k for k in tused if k not in ten)
if tmissing:
    problems += 1
    print("  used but not in trip/en.yaml:", ", ".join(tmissing))
for pre in prefixes:
    if not any(k.startswith(pre) for k in ten):
        problems += 1
        print(f"  no text in trip/en.yaml begins with {pre}")
tunused = sorted(k for k in ten if not k.startswith("_") and k not in tused and not k.startswith(prefixes) and f'"{k}"' not in code)
if tunused:
    print("  in trip/en.yaml but not used:", ", ".join(tunused))
for lang in sys.argv[1:] or sorted(p.stem for p in TRIP.glob("*.yaml") if p.stem != "en"):
    f = TRIP / f"{lang}.yaml"
    d = (yaml.safe_load(f.read_text(encoding="utf-8")) if f.exists() else {}) or {}
    gaps = [k for k in ten if k not in d]
    extra = [k for k in d if k not in ten]
    print(f"  {lang}: {len(ten) - len(gaps)}/{len(ten)} texts")
    if gaps:
        print("    missing (shown in English):", ", ".join(gaps))
    if extra:
        problems += 1
        print("    not in English (typo?):", ", ".join(extra))
sys.exit(1 if problems else 0)
