"""The dogs page in numbers: counts made from data/dogs.yaml (IDEA-42, D-95).

The method is that of the bicycles page (D-94), and its reading, checking and writing code is used here
(src/bikes_stats.py). dogs.yaml is sentences, so the numbers come in two kinds:
  * counted here straight from the file: entries, sources, "< to be checked >" marks, the sizes of carriers;
  * coded by hand in data/dogs_coding.txt: one value per line, with the exact words of the cell it rests on.
    A line whose words are not in its cell is refused. What has no line counts as "not known" - never a guess.

"Small" means a dog that travels in its carrier, "large" a dog outside one: that is where the railways draw
their line, each in its own way. src/make_dogs.py puts the result at the end of the page as the part
"In numbers" (section() here). The same blocks make a text to read (markdown()), and the numbers themselves
can be written out as JSON.

    python3 src/dogs_stats.py          # checks the coding, writes out/dogs-stats.json and out/dogs-stats.md
"""
from __future__ import annotations

import collections
import json
import re
from pathlib import Path

import bikes_stats as engine
import make_dogs
from bikes_stats import Keep, Num, Ref, _amt, _eur, _euros, _given, _refs, _summary, money, span
from make_dogs import MARK

CODING = "dogs_coding.txt"                     # in data/
RATES_NOTE = engine.RATES_NOTE.split(";")[0]   # the same day's rates as the bicycles page; no dinar here

# What is coded as one of a few values: variable -> (what it says, {value: how it is shown}).
CODEBOOK = {
    "small_ticket": ("A small dog in its carrier", {
        "free": "free", "luggage": "as hand luggage; the entry names no charge", "paid": "a ticket or a charge"}),
    "small_def": ("What counts as a small dog", {
        "size": "a carrier with given measures", "weight_size": "a weight limit and a carrier with given measures",
        "weight": "a weight limit", "height": "the dog's height",
        "carrier": "any carrier or hand luggage; no measure given", "lap": "small enough for the lap or the arms",
        "none": "no size classes: small and large dogs alike"}),
    "large_ticket": ("How the ticket of a large dog is priced", {
        "free": "free", "flat": "one price, or one per kind of train or day", "range": "by distance",
        "share": "a share of the passenger fare", "child": "a child's ticket", "day": "a day ticket",
        "charge": "charged; the entry gives no amount"}),
    "muzzle": ("A muzzle for a dog outside a carrier", {
        "always": "required", "part": "required at times, or with an exception", "recommended": "recommended, not required",
        "not_mentioned": "the railway's page does not mention one"}),
    "lead": ("A lead for a dog outside a carrier", {
        "yes": "required", "not_mentioned": "the railway's page does not mention one"}),
    "first": ("A dog outside a carrier in first class", {"yes": "allowed", "no": "not allowed"}),
    "zone": ("A place of their own in the train", {
        "marked": "dogs only in marked places, coaches or zones",
        "apart": "a large dog only in a vestibule, a lobby or the guard's van"}),
    "night": ("Dogs in sleeping and couchette cars", {
        "yes": "yes: in pet cabins or in ordinary compartments", "private": "only with a compartment to yourself", "no": "no"}),
    "buy_online": ("The dog's ticket or place can be booked online", {
        "yes": "yes", "no": "no: at a station, by phone or on the train", "not_needed": "nothing to buy"}),
    "carried": ("Dogs on this international train", {
        "yes": "yes", "private": "only with a compartment to yourself", "no": "no"}),
}
# What is coded as a number, a price or a few words.
OTHER = {"price": "Price of the ticket for a large dog: '3 EUR', '30-50 CZK'",
         "small_price": "Price for a small dog in its carrier, where one is charged",
         "daypass": "Price of a day pass for a dog, where it is another way to pay",
         "small_kg": "Greatest weight of a small dog, kg", "small_cm": "Greatest height of a small dog at the shoulder, cm",
         "large_kg": "Greatest weight of a dog outside a carrier, kg",
         "max": "Dogs per passenger, the lowest and the highest figure in the cell: '2', '1-2'",
         "no_dining": "Not in the restaurant, dining, bistro or café car: 'yes'",
         "no_seat": "Never on a seat: 'yes'", "consent": "Fellow passengers may object or must agree: 'yes'",
         "papers": "Papers asked for a dog outside a carrier, in a few words",
         "breeds": "Breeds: 'banned', or the condition in a few words",
         "onboard": "Buying the ticket from the conductor: 'same' or 'dearer'"}
FLAGS = ("no_dining", "no_seat", "consent", "papers", "breeds", "onboard")     # said of an entry or not: listed, not tallied
ONLY = {"carried": "international", "night": "countries"}
# The field whose whole-cell mark means that nothing can be coded for the variable.
FIELD_OF = {"small_ticket": "small_ticket", "small_def": "small_dog", "large_ticket": "large_ticket",
            "muzzle": "large_dog", "night": "night_trains", "buy_online": "buy"}
# Kind of each source; one not listed here is a railway's own page (or its joint site or blog).
SOURCE_KIND = {"seat61": "guide", "raileurope-sj": "third party"}

# Where a value is a reading rather than the entry's own word. Shown on the page under "How these numbers
# were made". {rates} is RATES_NOTE; {taking} the number of international trains that take dogs.
READINGS = [
    "The numbers are counted from the entries above. Each value rests on the words of one entry; what an entry "
    "does not say is counted as not known, never guessed. A country is counted by its first-named operator "
    "unless the words name another.",
    "Small and large: 'small' here means a dog that travels in its carrier, 'large' a dog outside one. The "
    "railways draw the line each in its own way - by the carrier, by weight, by height, or not at all. Where a "
    "railway has no size classes (Estonia, Finland, Latvia, Sweden, the United Kingdom) its one rule is counted "
    "on both sides. The Netherlands and Portugal are counted as 'any carrier': the measures in their entries are "
    "NS International's and the Celta train's. 'The dog's height' is the shoulder height in Norway's entry and the "
    "height at the withers in Switzerland's; Slovenia's says only 'in height'.",
    "A small dog 'pays' where the main trains charge for it: in Finland on long-distance trains (commuter trains "
    "are free), in France on TGV INOUI, Intercités and OUIGO (regions set their own prices for TER trains), in "
    "Spain on AVE, Larga Distancia and Avlo (free with a Premium fare on the first two; a quarter of the general "
    "fare on Avant and Media Distancia; nothing on Cercanías trains), in Latvia as a piece of baggage, with no "
    "amount in the entry.",
    "A large dog's ticket: 'a share of the passenger fare' runs from a tenth (Austria) to the full fare (Portugal's "
    "Alfa Pendular and Intercidades; half on its regional trains); most charge half. Hungary's price is for trains "
    "without seat reservation; the fee on the others is not in the entry. Italy's lower figure is the Saturday "
    "price. Spain's price is for AVE, Avlo and Larga Distancia; on Avant and Media Distancia the dog pays a "
    "general-fare ticket, and Cercanías trains are free. France's price is that of TGV INOUI, Intercités and "
    "OUIGO; TER trains differ by region. Switzerland is counted by its half fare; a day pass is the other way to "
    "pay. Sweden counts as free: a dog that fits on the floor by the seat pays nothing, and more room is an "
    "extra seat at a youth ticket's price. The United Kingdom is free for up to two animals.",
    "Muzzle: 'required at times, or with an exception' is Ireland (a muzzle, or a ventilated case, in the guard's "
    "van), Lithuania (not for a dog that has passed a socialisation test) and Spain (in the station and when "
    "boarding, not on board). 'Does not mention one' is the entry's own remark about the railway's page. Where "
    "an entry itself says nothing of a muzzle, the answer is not known. Ireland's 'collar, chain' in the guard's "
    "van is counted as a lead.",
    "First class: 'not allowed' includes Norway, whose entry rules out Vy's Pluss coaches, and Hungary, where a "
    "dog travels in first class only in a closed carrier. Belgium counts as allowed because its supplement is "
    "valid whatever the class.",
    "Night trains: 'only with a compartment to yourself' includes France, where dogs also travel in the seated "
    "cars of Intercités night trains but not in shared couchettes, and the United Kingdom, where the Caledonian "
    "Sleeper adds a cleaning fee. Sweden is 'yes' for its couchettes; of the sleeping car its entry has only "
    "Seat61's 'not the sleeping car'. Germany's and Poland's entries say too little to be counted.",
    "Dogs per passenger: Bulgaria's and Portugal's figure is for a small dog or a carrier; Hungary and Norway "
    "allow one or two, by the kind of train. The United Kingdom's two are the animals that travel free; more "
    "may cost a fee.",
    "International trains: a train that takes no dogs at all is left out of the other counts, which are of the "
    "{taking} trains that do. Snälltåget's entry is about its night trains, and names private compartments on the "
    "night trains to Germany and to the mountains: it is counted as 'only with a compartment to yourself', although "
    "the entry also speaks of marked pet areas.",
    "Amounts in other currencies are turned into euros at one day's rates ({rates}). The averages move a little "
    "with the day.",
]
# What the notes above say of single entries, as words of their cells (see READINGS_REST_ON in bikes_stats.py).
READINGS_REST_ON = [
    ("Estonia", "small_dog", "makes no difference between small and large pets"),
    ("Finland", "small_dog", "VR makes no difference between small and large pets"),
    ("Latvia", "small_dog", "No size classes."),
    ("Sweden", "small_dog", "No size classes."),
    ("United Kingdom", "small_dog", "No size classes."),
    ("Netherlands", "small_dog", "Small pets in a bag, basket or on your lap (NS). NS International's page: a cage, bag or basket of at most"),
    ("Portugal", "small_dog", "Celta: 10 kg at most, carrier of 60 × 35 × 35 cm."),
    ("Norway", "small_dog", "Shoulder height under 40 cm."),
    ("Switzerland", "small_dog", "Up to 30 cm at the withers"),
    ("Slovenia", "small_dog", "Large means over 30 cm in height."),
    ("Finland", "small_ticket", "Commuter trains: free."),
    ("France", "small_ticket", "€10 per train on TGV INOUI and Intercités; €10 on OUIGO."),
    ("France", "small_ticket", "TER: regional pages show their own prices"),
    ("Spain", "small_ticket", "on AVE and Larga Distancia free with a Premium fare, €10 with Básico or Elige. Avlo: €10."),
    ("Spain", "small_ticket", "Avant and Media Distancia: 25% of the general fare."),
    ("Spain", "small_ticket", "Cercanías and metre-gauge: free, no ticket."),
    ("Latvia", "small_ticket", "Charged as one piece of baggage"),
    ("Austria", "large_ticket", "10% of the full (standard) fare, at least €2"),
    ("Portugal", "large_ticket", "Alfa Pendular and Intercidades: full fare in the class travelled. Regional and InterRegional: half fare."),
    ("Hungary", "large_ticket", "Seat-reservation trains: fee not on the page"),
    ("Italy", "large_ticket", "€5 Sunday to Friday, €1 on Saturday"),
    ("Spain", "large_ticket", "Avant and Media Distancia: the price of a general-fare ticket. Cercanías: free."),
    ("France", "large_ticket", "€10 on OUIGO whatever the weight. TER: by region"),
    ("Switzerland", "large_ticket", "or Day Pass Dogs CHF 27"),
    ("Sweden", "large_ticket", "an extra seat, booked as a youth ticket (16–25 years)"),
    ("United Kingdom", "large_ticket", "More than 2: a fee may apply"),
    ("Ireland", "large_dog", "collar, chain and a muzzle, or in a ventilated case"),
    ("Lithuania", "large_dog", "unless the dog has passed the socialisation test"),
    ("Spain", "large_dog", "in the station and when boarding; on board on a lead at its window seat, no muzzle needed"),
    ("Norway", "trains", "Not in Sove (sleeper), Pluss"),
    ("Hungary", "trains", "1st class: only in a closed carrier."),
    ("Belgium", "large_ticket", "whatever the distance or class"),
    ("France", "night_trains", "€19 flat in the seated cars; not in couchette cars"),
    ("United Kingdom", "night_trains", "£30 cleaning fee per room and journey"),
    ("Germany", "night_trains", "Special conditions may apply"),
    ("Poland", "night_trains", "The page says only that"),
    ("Sweden", "night_trains", "Couchettes: a shared or a private compartment"),
    ("Sweden", "night_trains", "Seat61: seat or couchette, not the sleeping car."),
    ("Bulgaria", "max_per_passenger", "1 small dog as hand luggage."),
    ("Portugal", "max_per_passenger", "1 container per passenger."),
    ("Hungary", "max_per_passenger", "2 dogs on trains without seat reservation; 1 on seat-reservation trains."),
    ("Norway", "max_per_passenger", "up to 2 smaller pets on local and regional trains without seat reservation"),
    ("United Kingdom", "max_per_passenger", "2 free"),
    ("snalltaget", "trains", "Marked pet areas or compartments; private compartments on the night trains to Germany and to the mountains"),
]


def _count(value: str):
    lo, hi = span(value)
    if lo is None or hi is None:
        raise ValueError("write the number of dogs as '2' or '1-2'")
    return lo, hi


PARSE = {"price": money, "small_price": money, "daypass": money, "small_kg": float, "small_cm": float,
         "large_kg": float, "max": _count, **{f: str for f in FLAGS}}
BOOK = {"name": "dogs", "codebook": CODEBOOK, "other": OTHER, "many": set(), "only": ONLY, "parse": PARSE}


# --- counting -------------------------------------------------------------------------------------------

def _carriers(section: dict) -> list:
    """Every 'a × b [× c] cm' in the cells on small dogs, with its sentence."""
    out = []
    for n, e in section["entries"].items():
        cell = str(e.get("small_dog", ""))
        for m in re.finditer(r"\d+(?:[.,]\d+)? × \d+(?:[.,]\d+)?(?: × \d+(?:[.,]\d+)?)? cm", cell):
            start, end = cell.rfind(". ", 0, m.start()), cell.find(". ", m.end())
            out.append({"entry": n, "size": m.group(0),
                        "sentence": cell[start + 2 if start >= 0 else 0:end + 1 if end >= 0 else len(cell)].strip()})
    return out


def _sources(data: dict, sec: str) -> dict:
    kind = {k: SOURCE_KIND.get(k, "railway") for k in data["sources"]}
    E = data[sec]["entries"]
    own = [n for n, e in E.items() if any(kind[s] == "railway" for s in e["src"])]
    cells = lambda e: " ".join(str(v) for f, v in e.items() if f not in ("status", "src", "checked"))
    return {"with_a_railway_page": own, "without": [n for n in E if n not in own],
            "only_seat61": [n for n, e in E.items() if e["src"] == ["seat61"]],
            "uses_seat61": [n for n, e in E.items() if "seat61" in e["src"]],
            # not among the entry's sources, but named beside a detail ("On a lead (Seat61).")
            "names_seat61": [n for n, e in E.items() if "seat61" not in e["src"] and "Seat61" in cells(e)]}


def compute(data: dict, coding, coded: int = 0) -> dict:
    """Everything that is counted, as plain lists and numbers (it goes into JSON as it is)."""
    C, I = data["countries"], data["international"]
    names, trains = list(C["entries"]), list(I["entries"])
    rows = list(make_dogs.entries(data))
    first = lambda n, var: (coding[n].get(var) or [None])[0]
    tally = lambda ns, var: engine._tally(coding, ns, var, CODEBOOK)
    taking = [t for t in trains if (first(t, "carried") or {}).get("value") != "no"]
    st = {"meta": {"countries": len(names), "international_trains": len(trains), "sources": len(data["sources"]),
                   "coded_values": coded, "newest_check": max(e["checked"] for *_, e, _, _ in rows).isoformat(),
                   "rates": engine.RATES, "rates_note": RATES_NOTE, "mark": MARK},
          "keys": {"countries": names, "international": trains},
          "names": {key: name.split(" (")[0] for *_, key, _, _, name in rows},      # "European Sleeper (Amsterdam / ...)": the part in
          "full_names": {key: name for *_, key, _, _, name in rows},                 # brackets is left out of the tables, which link to the entry
          "anchors": {key: a for *_, key, _, a, _ in rows},
          "codebook": {k: {"label": v[0], "values": v[1]} for k, v in CODEBOOK.items()} | {k: {"label": v} for k, v in OTHER.items()},
          "readings": [r.format(rates=RATES_NOTE, taking=len(taking)) for r in READINGS]}
    assert len(set(st["names"].values())) == len(st["names"]), "two entries with one short name"
    st["tallies"] = {var: tally(names, var) for var in CODEBOOK if var != "carried"}
    # a cell with text that gave no value is listed, so that nothing is left out without a word
    st["text_but_no_value"] = {var: [n for n in names if not coding[n].get(var) and str(C["entries"][n].get(f, "")).strip() != MARK]
                               for var, f in FIELD_OF.items()}

    def priced(ns):
        """The ticket of a large dog, entry by entry: how it is priced and, where the entry has one, the amount."""
        out = []
        for n in ns:
            pm, p = first(n, "large_ticket"), first(n, "price")
            if not pm:
                continue
            row = {"entry": n, "model": pm["value"], "words": (p or pm)["words"], "marked": (p or pm)["marked"]}
            if p:
                row.update(money(p["value"]))
            elif pm["value"] == "free":
                row.update({"low": 0.0, "high": 0.0, "currency": "EUR", "low_eur": 0.0, "high_eur": 0.0})
            out.append(row)
        return sorted(out, key=lambda r: (r.get("high_eur") is None, r.get("high_eur") or 0, r["entry"]))

    amounts = lambda ns, var: [dict(money(x["value"]), entry=n, words=x["words"], marked=x["marked"]) for n in ns for x in coding[n].get(var, [])]
    price = priced(names)
    with_amount = [r for r in price if r.get("high_eur") is not None]
    paid = [r for r in with_amount if r["model"] != "free"]
    mid = lambda r: round((r["low_eur"] + r["high_eur"]) / 2, 2)
    st["prices"] = {
        "rows": price, "free": [r["entry"] for r in with_amount if r["model"] == "free"],
        "paid_with_an_amount": [r["entry"] for r in paid],
        "without_an_amount": [r["entry"] for r in price if r.get("high_eur") is None],
        "paid": {"lowest": _summary([r["low_eur"] for r in paid]), "highest": _summary([r["high_eur"] for r in paid]),
                 "middle": _summary([mid(r) for r in paid])},
        "small": amounts(names, "small_price"), "daypass": amounts(names, "daypass")}
    st["limits"] = {v: sorted(({"entry": n, "value": float(x["value"]), "words": x["words"]}
                               for n in names + trains for x in coding[n].get(v, [])), key=lambda r: (r["value"], r["entry"]))
                    for v in ("small_kg", "small_cm", "large_kg")}
    per = lambda ns: [{"entry": n, "low": _count(x["value"])[0], "high": _count(x["value"])[1], "words": x["words"]}
                      for n in ns for x in coding[n].get("max", [])]
    st["per_passenger"] = {"countries": per(names), "international": per(trains)}
    st["named"] = {f: [{"entry": n, "value": x["value"], "words": x["words"]} for n in names + trains for x in coding[n].get(f, [])]
                   for f in FLAGS}
    st["carriers"] = _carriers(C) + _carriers(I)
    st["completeness"] = {"countries": engine._completeness(C), "international": engine._completeness(I)}
    st["source_basis"] = {"countries": _sources(data, "countries"), "international": _sources(data, "international"),
                          "kinds": dict(collections.Counter(SOURCE_KIND.get(k, "railway") for k in data["sources"]))}
    it = {"carried": tally(trains, "carried"), "taking": taking}
    for var in ("small_ticket", "small_def", "large_ticket", "muzzle", "lead", "first", "buy_online"):
        it[var] = tally(taking, var)
    it["prices"], it["small_prices"] = priced(taking), amounts(taking, "small_price")
    st["international"] = it
    st["coded"] = {n: {v: xs for v, xs in coding[n].items()} for n in names + trains if coding[n]}
    st["in_short"] = in_short(st)
    return st


def stats(data: dict, coding_path: Path, rest_on=None) -> dict:
    """The numbers for `data` (which has passed make_dogs.check()). Stops with what is wrong in the coding or the notes."""
    coding, bad, n = engine.read_coding(Path(coding_path).read_text(encoding="utf-8"), data, BOOK)
    bad += engine.check_readings(data, READINGS_REST_ON if rest_on is None else rest_on, "src/dogs_stats.py")
    if bad:
        raise SystemExit(f"data/{CODING} - fix these first (the page can be made without its numbers: "
                         "python3 src/make_dogs.py --without-numbers):\n  " + "\n  ".join(bad))
    return compute(data, coding, n)


# --- saying it --------------------------------------------------------------------------------------------

def _per(r: dict) -> str:
    return f"{r['low']:g}" if r["low"] == r["high"] else f"{r['low']:g}–{r['high']:g}"


def in_short(st: dict) -> list:
    """The main findings as sentences, each made from the numbers - never typed by hand."""
    t = {var: {r["value"]: r for r in rows} for var, rows in st["tallies"].items()}
    n = lambda var, value: t[var][value]["n"]
    who = lambda var, value: ", ".join(st["names"][x] for x in t[var][value]["entries"])
    N, M = st["meta"]["countries"], st["meta"]["international_trains"]
    known = lambda var: N - n(var, "unknown")
    here = set(st["keys"]["countries"])
    named = lambda f: len({r["entry"] for r in st["named"][f] if r["entry"] in here})
    p, c, it = st["prices"], st["completeness"]["countries"], st["international"]
    paid = [r for r in p["rows"] if r["entry"] in p["paid_with_an_amount"]]
    cheapest, dearest = min(paid, key=lambda r: r["high_eur"]), max(paid, key=lambda r: r["high_eur"])
    per = st["per_passenger"]["countries"]
    most = max(len(v["whole"]) for v in c["by_field"].values())
    least = [f"'{v['label']}'" for v in c["by_field"].values() if len(v["whole"]) == most]
    i = {var: {r["value"]: r for r in it[var]} for var in ("carried", "small_ticket", "large_ticket")}
    names_of = lambda rows: ", ".join(st["names"][x] for x in rows["entries"])
    flat = [r for r in it["prices"] if r["model"] == "flat" and r.get("high_eur") is not None]
    banned = len({r["entry"] for r in st["named"]["breeds"] if r["entry"] in here and r["value"] == "banned"})
    dearer = [r["entry"] for r in st["named"]["onboard"] if r["entry"] in here and r["value"] == "dearer"]
    return [
        f"A small dog in its carrier travels free in {n('small_ticket', 'free')} of {N} countries. {n('small_ticket', 'paid')} "
        f"charge for it ({who('small_ticket', 'paid')}); in {n('small_ticket', 'luggage')} it goes as hand luggage with no "
        f"charge named ({who('small_ticket', 'luggage')}); not known: {who('small_ticket', 'unknown') or 'none'}.",
        f"What counts as small: a carrier with given measures in {n('small_def', 'size') + n('small_def', 'weight_size')} "
        f"countries ({n('small_def', 'weight_size')} of them with a weight limit too), a weight limit alone in "
        f"{n('small_def', 'weight')}, the dog's height in {n('small_def', 'height')}, any carrier or hand "
        f"luggage in {n('small_def', 'carrier')}, the lap or the arms in {n('small_def', 'lap')}. {n('small_def', 'none')} "
        f"make no difference between small and large dogs ({who('small_def', 'none')}).",
        f"The ticket of a large dog is free in {n('large_ticket', 'free')} countries ({who('large_ticket', 'free')}), a share "
        f"of the passenger fare in {n('large_ticket', 'share')}, one price in {n('large_ticket', 'flat')}, priced by distance "
        f"in {n('large_ticket', 'range')}, a child's ticket in {n('large_ticket', 'child')} and a day ticket in "
        f"{n('large_ticket', 'day')}; {n('large_ticket', 'charge')} charge without an amount in the entry; not known in "
        f"{n('large_ticket', 'unknown')}.",
        f"Where the entry has an amount for a large dog ({p['paid']['middle']['n']} countries), the middle of the lowest and "
        f"highest price has a median of €{p['paid']['middle']['median']:.2f} and a mean of €{p['paid']['middle']['mean']:.2f}; "
        f"a country's highest price runs from €{cheapest['high_eur']:.2f} ({st['names'][cheapest['entry']]}) to "
        f"€{dearest['high_eur']:.2f} ({st['names'][dearest['entry']]}).",
        f"A muzzle for a dog outside a carrier: required in {n('muzzle', 'always')} countries, required at times or with an "
        f"exception in {n('muzzle', 'part')}, recommended in {n('muzzle', 'recommended')}; the railway's page does not mention "
        f"one in {n('muzzle', 'not_mentioned')}; not known in {n('muzzle', 'unknown')}.",
        f"A lead is required in {n('lead', 'yes')} of the {known('lead')} countries with an answer; in "
        f"{n('lead', 'not_mentioned')} the railway's page does not mention one.",
        f"First class: a dog outside a carrier is allowed there in {n('first', 'yes')} countries ({who('first', 'yes')}) and "
        f"not allowed in {n('first', 'no')}; not known in {n('first', 'unknown')}.",
        f"Dogs travel only in marked places, coaches or zones in {n('zone', 'marked')} countries ({who('zone', 'marked')}); "
        f"in {n('zone', 'apart')} a large dog travels only in a vestibule, a lobby or the guard's van ({who('zone', 'apart')}).",
        f"Also said in the entries: not in the restaurant, bistro or café car in {named('no_dining')} countries, never on a "
        f"seat in {named('no_seat')}, fellow passengers may object or must agree in {named('consent')}, papers for the dog "
        f"in {named('papers')}, some breeds banned in {banned}.",
        f"Sleeping and couchette cars: known for {known('night')} countries - only with a compartment to yourself in "
        f"{n('night', 'private')}, in pet cabins or ordinary compartments in {n('night', 'yes')} ({who('night', 'yes')}), "
        f"not at all in {n('night', 'no')} ({who('night', 'no')}).",
        f"Dogs per passenger: a figure for {len(per)} countries - one in {sum(1 for r in per if r['low'] == r['high'] == 1)}, "
        f"two in {sum(1 for r in per if r['low'] == r['high'] == 2)}, one or two by the kind of train in "
        f"{sum(1 for r in per if r['low'] != r['high'])}.",
        f"The dog's ticket or place can be booked online in {n('buy_online', 'yes')} of the {known('buy_online')} countries "
        f"with an answer; in {n('buy_online', 'not_needed')} there is nothing to buy. Buying from the conductor costs more in "
        f"{len(dearer)} ({', '.join(st['names'][x] for x in dearer)}).",
        f"International trains ({M}): dogs travel on {M - i['carried']['no']['n']}; not on {names_of(i['carried']['no'])}; "
        f"only with a compartment to yourself on {i['carried']['private']['n']} ({names_of(i['carried']['private'])}). On "
        f"the {len(it['taking'])} trains that take dogs, a small dog in its carrier is free on "
        f"{i['small_ticket']['free']['n']} and pays on {i['small_ticket']['paid']['n']}; a large dog pays one price on "
        f"{i['large_ticket']['flat']['n']} (from €{min(r['high_eur'] for r in flat):g} to €{max(r['high_eur'] for r in flat):g}), "
        f"a share of the fare on {i['large_ticket']['share']['n']} and nothing on {i['large_ticket']['free']['n']}.",
        f"Still to be checked: {c['whole']} of {c['cells']} details are wholly unknown ({100 * c['whole'] / c['cells']:.0f} %) "
        f"and {c['partly']} more partly; the least known {'is' if len(least) == 1 else 'are'} "
        f"{', '.join(least[:-1]) + ' and ' if len(least) > 1 else ''}{least[-1]} "
        f"({most} of {N} countries{'' if len(least) == 1 else ' each'}).",
        f"{len(st['source_basis']['countries']['with_a_railway_page'])} of {N} countries rest on at least one page of a "
        f"railway; of the international trains, {len(st['source_basis']['international']['only_seat61'])} rest on Seat61's "
        "guide alone.",
    ]


def blocks(st: dict) -> list:
    """The part "In numbers" as blocks, in the form of bikes_stats.blocks()."""
    N, M, p, it = st["meta"]["countries"], st["meta"]["international_trains"], st["prices"], st["international"]
    label = lambda var: st["codebook"][var]["label"]
    here = set(st["keys"]["countries"])
    B = []

    def tally(rows, total, caption, what="Countries"):
        body = [[r["label"], Num(r["n"]),
                 [Ref(x) for x in r["entries"]] if r["value"] != "unknown" or r["n"] <= 12 else f"{r['n']} of {total}"]
                for r in rows if r["n"]]
        B.append(("table", caption, ["", what, "Which"], body))

    def said(flag, text):
        """A line that names the countries of which an entry says something."""
        who = [r["entry"] for r in st["named"][flag] if r["entry"] in here]
        return [f"{text}: {len(who)} countries - "] + _refs(who) + ["."]

    kind = {"day": " (a day ticket)", "share": "a share of the fare", "child": "a child's ticket", "charge": "charged; no amount in the entry"}

    def priced(r):
        if r["model"] == "free":
            return "free"
        return kind[r["model"]] if r.get("currency") is None else _given(r) + (kind["day"] if r["model"] == "day" else "")

    B.append(("part", "In short", "numbers-in-short"))
    B.append(("list", st["in_short"]))

    B.append(("part", "A small dog in its carrier", "numbers-small"))
    tally(st["tallies"]["small_ticket"], N, "What a small dog in its carrier pays")
    if p["small"]:
        B.append(("table", "Where a small dog pays, and the entry has the amount", ["Country", "Price", "In euros"],
                  [[Ref(r["entry"]), _given(r), Num(_euros(r))] for r in p["small"]]))
    tally(st["tallies"]["small_def"], N, label("small_def"))
    B.append(("quoted", "Limits of weight and height for a small dog", ["", "Limit", "As the entry says"],
              [[Ref(r["entry"]), Num(f"{r['value']:g} kg"), r["words"]] for r in st["limits"]["small_kg"]]
              + [[Ref(r["entry"]), Num(f"{r['value']:g} cm"), r["words"]] for r in st["limits"]["small_cm"]]))
    B.append(("quoted", "Sizes named for the carrier", ["", "Size", "As the entry says"],
              [[Ref(r["entry"]), Keep(r["size"]), r["sentence"]] for r in st["carriers"]]))

    B.append(("part", "A dog outside a carrier", "numbers-large"))
    for var in ("muzzle", "lead", "first"):
        tally(st["tallies"][var], N, label(var))
    zone = {r["value"]: r for r in st["tallies"]["zone"]}
    B.append(("list", [
        [f"Dogs only in marked places, coaches or zones: {zone['marked']['n']} countries - "] + _refs(zone["marked"]["entries"]) + ["."],
        [f"A large dog only in a vestibule, a lobby or the guard's van: {zone['apart']['n']} countries - "] + _refs(zone["apart"]["entries"]) + ["."],
        said("no_dining", "Not in the restaurant, dining, bistro or café car"),
        said("no_seat", "Never on a seat"),
        said("consent", "Fellow passengers may object, or must agree")]))
    B.append(("quoted", "Papers asked for a dog outside a carrier", ["", "What", "As the entry says"],
              [[Ref(r["entry"]), r["value"], r["words"]] for r in st["named"]["papers"]]))
    B.append(("quoted", "Breeds", ["", "Rule", "As the entry says"],
              [[Ref(r["entry"]), r["value"], r["words"]] for r in st["named"]["breeds"]]))
    B.append(("quoted", "Limits of weight for a dog outside a carrier", ["", "Limit", "As the entry says"],
              [[Ref(r["entry"]), Num(f"{r['value']:g} kg"), r["words"]] for r in st["limits"]["large_kg"]]))

    B.append(("part", "What the ticket of a large dog costs", "numbers-prices"))
    tally(st["tallies"]["large_ticket"], N, label("large_ticket"))
    B.append(("p", f"An amount is known for {len(p['free']) + len(p['paid_with_an_amount'])} countries: {len(p['free'])} "
                   f"where the dog travels free and {len(p['paid_with_an_amount'])} with a price. In euros at "
                   f"{st['meta']['rates_note']}."))
    B.append(("table", "The ticket of a large dog by country", ["Country", "Price", "In euros"],
              [[Ref(r["entry"]), priced(r) + (" *" if r["marked"] else ""), Num(_euros(r))] for r in p["rows"]]))
    if any(r["marked"] for r in p["rows"]):
        B.append(("p", "* The entry also has a detail that is still to be checked."))
    line = lambda name, x: [f"{name} ({x['n']} countries)", Num(f"€{x['median']:.2f}"), Num(f"€{x['mean']:.2f}"),
                            Num(_eur(x["min"])), Num(f"€{x['max']:.2f}")]
    B.append(("table", "The prices together", ["", "Median", "Mean", "Smallest", "Largest"], [
        line("Paid tickets, the lowest price", p["paid"]["lowest"]),
        line("Paid tickets, the highest price", p["paid"]["highest"]),
        line("Paid tickets, the middle of the two", p["paid"]["middle"])]))
    if p["daypass"]:
        B.append(("table", "A day pass as another way to pay", ["Country", "Price", "In euros"],
                  [[Ref(r["entry"]), _given(r), Num(_euros(r))] for r in p["daypass"]]))
    tally(st["tallies"]["buy_online"], N, label("buy_online"))
    B.append(("quoted", "Buying the ticket from the conductor", ["", "Price", "As the entry says"],
              [[Ref(r["entry"]), "dearer" if r["value"] == "dearer" else "no extra charge named", r["words"]]
               for r in st["named"]["onboard"]]))

    B.append(("part", "Night trains, and how many dogs", "numbers-night"))
    tally(st["tallies"]["night"], N, label("night"))
    B.append(("quoted", "Dogs per passenger", ["Country", "Dogs", "As the entry says"],
              [[Ref(r["entry"]), Num(_per(r)), r["words"]] for r in st["per_passenger"]["countries"]]))

    B.append(("part", "International trains", "numbers-international"))
    tally(it["carried"], M, label("carried"), "Trains")
    T = len(it["taking"])
    B.append(("p", f"The counts below are of the {T} trains that take dogs."))
    for var in ("small_ticket", "large_ticket", "muzzle", "buy_online"):
        tally(it[var], T, label(var), "Trains")
    small = {r["entry"]: _euros(r) for r in it["small_prices"]}
    free_small = {x for r in it["small_ticket"] if r["value"] == "free" for x in r["entries"]}
    B.append(("table", "The dog ticket on international trains", ["Train", "Small dog", "Large dog"],
              [[Ref(r["entry"]), Num(small.get(r["entry"], "free" if r["entry"] in free_small else "–")),
                Num(_euros(r) if r.get("currency") else kind[r["model"]])] for r in it["prices"]]))
    if st["per_passenger"]["international"]:
        B.append(("quoted", "Dogs per passenger on international trains", ["Train", "Dogs", "As the entry says"],
                  [[Ref(r["entry"]), Num(_per(r)), r["words"]] for r in st["per_passenger"]["international"]]))

    B.append(("part", "Still to be checked", "numbers-open"))
    for sec, name in (("countries", "By country"), ("international", "International trains")):
        c = st["completeness"][sec]
        B.append(("p", f"{name}: {c['cells']} details ({c['fields']} for each entry, the operator's name left out). "
                       f"{c['clear']} are without a mark, {c['partly']} have a mark beside some text, and {c['whole']} are "
                       f"wholly {MARK}."))
        B.append(("table", f"{name}: what is known, detail by detail", ["Detail", "Known", "Partly", "Not known"],
                  [[v["label"], Num(v["known"]), Num(len(v["partly"])), Num(len(v["whole"]))]
                   for v in sorted(c["by_field"].values(), key=lambda v: (-len(v["whole"]), v["label"]))]))
    be = st["completeness"]["countries"]["by_entry"]
    B.append(("table", f"Countries by the number of details without a mark (of {st['completeness']['countries']['fields']})",
              ["Details", "Countries"],
              [[Num(k), [Ref(n) for n in be if be[n]["clear"] == k]] for k in sorted({v["clear"] for v in be.values()}, reverse=True)]))

    sb = st["source_basis"]
    how_many = lambda k, one, many: f"no {one}" if not k else f"{k} {one if k == 1 else many}"
    B.append(("part", "What the entries rest on", "numbers-sources"))
    lines = [
        f"The page has {st['meta']['sources']} sources: " + ", ".join(f"{v} of the kind '{k}'" for k, v in sb["kinds"].items()) + ".",
        f"{len(sb['countries']['with_a_railway_page'])} of {N} countries rest on at least one page of a railway. Seat61's "
        f"guide is among the listed sources of {how_many(len(sb['countries']['uses_seat61']), 'country', 'countries')} and of "
        f"{how_many(len(sb['international']['uses_seat61']), 'international train', 'international trains')}."]
    beside = sb["countries"]["names_seat61"] + sb["international"]["names_seat61"]
    if beside:
        lines.append(["Not listed as a source, but named in the entry beside a detail, Seat61's guide is in: "] + _refs(beside) + ["."])
    if sb["countries"]["without"]:
        lines.append(["Countries without a railway's page: "] + _refs(sb["countries"]["without"]) + ["."])
    lines.append([f"International trains: {len(sb['international']['with_a_railway_page'])} of {M} rest on a railway's page. "
                  "On Seat61's guide alone: "] + _refs(sb["international"]["only_seat61"]) + ["."])
    B.append(("list", lines))

    B.append(("part", "How these numbers were made", "numbers-method"))
    gaps = [(st["codebook"][var]["label"], ns) for var, ns in st["text_but_no_value"].items() if ns]
    B.append(("list", st["readings"] + ([
        ["Counted as not known although the cell is not empty - the answer itself is still to be checked there, or the "
         "words do not give one: "]
        + [x for k, (lab, ns) in enumerate(gaps) for x in ([("; " if k else "") + lab + ": "] + _refs(ns))] + ["."]] if gaps else [])))
    return B


def section(st: dict) -> dict:
    """The part "In numbers" for make_dogs.page()."""
    return engine.section(st, blocks(st))


def markdown(st: dict) -> str:
    """The same blocks as a text to read."""
    m = st["meta"]
    return engine.markdown(st, blocks(st), [
        "# Dogs on trains in numbers", "",
        f"From `data/dogs.yaml` (newest check {m['newest_check']}): {m['countries']} countries, {m['international_trains']} "
        f"international trains, {m['sources']} sources; {m['coded_values']} values coded in `data/{CODING}`, each with the "
        "words of the cell it rests on. The same numbers are the part *In numbers* of the dogs page.", ""])


if __name__ == "__main__":                    # python3 src/dogs_stats.py -> out/dogs-stats.json, out/dogs-stats.md
    root = Path(__file__).resolve().parent.parent
    data = make_dogs.load(root / "data" / "dogs.yaml")
    wrong = make_dogs.check(data)
    if wrong:
        raise SystemExit("data/dogs.yaml - fix these first:\n  " + "\n  ".join(wrong))
    st = stats(data, root / "data" / CODING)
    (root / "out").mkdir(exist_ok=True)
    (root / "out" / "dogs-stats.json").write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    (root / "out" / "dogs-stats.md").write_text(markdown(st), encoding="utf-8")
    print(f"{st['meta']['coded_values']} coded values checked against their cells; out/dogs-stats.json and out/dogs-stats.md written")
    print("\n".join("- " + line for line in st["in_short"]))
