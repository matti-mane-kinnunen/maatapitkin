"""The bicycles page in numbers: counts made from data/bikes.yaml (IDEA-41, D-94).

bikes.yaml is written for people: its cells are sentences. So the numbers come in two kinds:
  * counted here straight from the file: entries, sources, "< to be checked >" marks, sizes;
  * coded by hand in data/bikes_coding.txt: one value per line, with the exact words of the cell it rests
    on. A line whose words are not in its cell is refused, so a coded value cannot outlive a change to its
    cell without someone reading it again. What has no line counts as "not known" - never a guess.

src/make_bikes.py puts the result at the end of the page as the part "In numbers" (section() here). The
same blocks make a text to read (markdown()), and the numbers themselves can be written out as JSON.

    python3 src/bikes_stats.py          # checks the coding, writes out/bikes-stats.json and out/bikes-stats.md
"""
from __future__ import annotations

import collections
import html
import json
import re
import statistics
import sys
from pathlib import Path

import make_dogs
from make_dogs import MARK, SECTIONS

CODING = "bikes_coding.txt"                    # in data/
TITLE, ANCHOR = "In numbers", "in-numbers"     # the part of the page, and what follows # in a link to it

# Euro reference rates, units per euro: only for comparing prices, nobody pays these rates. ECB, 29.12.2026
# (ecb.europa.eu, "Euro foreign exchange reference rates", read 30.12.2026). The dinar is not an ECB
# currency: the National Bank of Serbia's middle rate for 22.12.2026, as reported by biznis.kurir.rs.
RATES = {"EUR": 1.0, "CZK": 24.544, "DKK": 7.4758, "GBP": 0.83415, "HUF": 365.35, "PLN": 4.4350,
         "SEK": 11.2380, "CHF": 0.9242, "NOK": 10.6435, "RSD": 117.7912}
RATES_NOTE = ("the European Central Bank's reference rates of 29.12.2026; "
              "the Serbian dinar at the National Bank of Serbia's middle rate for 22.12.2026")

# What each coded variable means, and its values in the order they are shown.
CODEBOOK = {
    "ordinary": ("An ordinary (assembled) bicycle on at least some trains", {
        "yes": "yes", "no": "no"}),
    "ld": ("An ordinary bicycle on the main operator's long-distance day trains", {
        "all": "all or nearly all", "most": "most: a train type or a stated share is left out",
        "yes_unspecified": "yes, but the entry does not say on how many",
        "some": "only some trains or train types", "none": "none"}),
    "night": ("An ordinary bicycle on night trains", {
        "all": "all", "most": "most", "yes_unspecified": "yes, but the entry does not say on how many",
        "some": "some", "none": "none", "no_night_trains": "no night trains listed for the operator"}),
    "folding": ("A folding bicycle, folded", {
        "free": "free, as luggage", "luggage": "as luggage; the entry names no charge"}),
    "packed": ("A dismantled or packed bicycle", {
        "free": "free, as luggage", "luggage": "as luggage; the entry names no charge",
        "paid": "for a fee or with a bicycle ticket"}),
    "ebike": ("E-bikes", {"yes": "carried", "no": "not carried"}),
    "tandem": ("Tandems", {"yes": "carried", "restricted": "only on some trains or operators", "no": "not carried"}),
    "cargo": ("Cargo bikes", {"yes": "carried", "restricted": "only on some trains", "no": "not carried"}),
    "trailer": ("Trailers", {"yes": "carried", "restricted": "only on some trains", "no": "not carried"}),
    "res": ("Reservation of the bicycle space on long-distance trains", {
        "compulsory": "compulsory", "some": "compulsory on some trains, lines or seasons",
        "optional": "possible, not compulsory", "none": "none: not possible or not needed"}),
    "rush": ("Rush hours", {
        "closed": "bicycles are shut out of some trains at peak times",
        "dearer": "not shut out, but a ticket or a higher price at peak times"}),
    "price_model": ("How the bicycle ticket is priced", {
        "free": "free", "flat": "one price, or one per kind of train", "range": "by distance, route or demand",
        "share": "a share of the passenger fare", "day": "a day ticket"}),
    "buy_online": ("The bicycle ticket can be bought online", {
        "yes": "yes", "no": "no: at a ticket office or on the train only", "not_needed": "nothing to buy"}),
    "carried": ("An ordinary bicycle on this international train", {
        "yes": "yes", "some": "only some trains, routes or seasons", "no": "no"}),
}
# Coded values that are not one of a few words: an amount, a range, a name.
OTHER = {"price": "Price of the bicycle ticket for an ordinary bicycle: '3-5 EUR', '8.50 EUR', '7.99-? EUR'",
         "resfee": "Fee for the reservation alone, written as a price",
         "spaces": "Bicycle spaces per train, the lowest and highest figure in the cell: '2-16', '?-10'",
         "maxlen": "Greatest length of a bicycle, cm", "maxkg": "Greatest weight of a bicycle, kg",
         "excluded": "A train or operator named as taking no assembled bicycles",
         "price_then_now": "ECF's 2025 price against the price read in December 2026: '7.50 > 8.50 EUR'"}
MANY = {"excluded"}                             # may have several lines per entry
ONLY = {"carried": "international", "ordinary": "countries", "ld": "countries"}
# The field whose whole-cell mark means that nothing can be coded for the variable.
FIELD_OF = {"night": "night_trains", "folding": "folding", "packed": "packed", "buy_online": "buy",
            "price_model": "ticket", "res": "reservation"}
# Kind of each source; one not listed here is a railway's own page (or its joint site or blog).
SOURCE_KIND = {"ecf": "report", "seat61-bikes": "guide", "cykelframjandet": "association",
               "railyo-iryo": "third party", "vozovi-bikes": "third party"}

# Where a value is a reading rather than the entry's own word (Matti went through these on 30.12.2026).
# Shown on the page under "How these numbers were made". {rates} is RATES_NOTE.
READINGS = [
    "The numbers are counted from the entries above. Each value rests on the words of one entry; what an entry "
    "does not say is counted as not known, never guessed. A country is counted by its first-named operator "
    "unless the words name another.",
    "Long-distance trains are 'all or nearly all' when the entry says all, every, nearly all or almost every "
    "train, or gives 95 % or more, and names no long-distance train type that is left out. They are 'most' when "
    "it says most, gives 75–95 %, or leaves a named type out (Finland: the Pendolino; Poland: 427 of 477 "
    "trains have spaces). They are 'only some' when the entry names certain trains or a share under 75 %: Germany "
    "is here because only about 55 % of the ICE services take bicycles, though all InterCity and EuroCity "
    "trains do.",
    "Austria and the Netherlands: the entries say that long-distance trains take bicycles, but not how many of "
    "them. They are counted apart.",
    "Spain counts as 'none' on long-distance trains: Media Distancia and Avant, which take bicycles, are not "
    "counted as long-distance. Sweden is 'none' on long-distance trains (SJ) and 'yes' on at least some trains "
    "(the regional ones).",
    "Night trains: Bulgaria is 'most', not 'all', because its entry leaves the Sofia–Istanbul express out. "
    "Romania's entry says only 'None (ECF 2025)': read as no bicycles on its night trains, not as no night trains.",
    "Folded bicycles count by the first rule of an entry: as luggage, without a bicycle ticket. Some entries go on "
    "to name exceptions: France's OUIGO charges €5 for one, Spain's Avlo takes it only with the paid extra-luggage "
    "add-on, and a folding bicycle that is too large pays as a bicycle in the Netherlands and on the DB-ÖBB trains "
    "between Munich and northern Italy.",
    "Reservation counts as compulsory in Denmark ('The Cykelpladsbillet is the reservation'), Finland ('is "
    "booked in advance') and Portugal ('with a booked seat beside them'): readings, not the entries' own word.",
    "Prices: one number per country hides a lot. Czechia's upper figure is the all-day ticket (99 Kč), as the "
    "entry has no dearer single ticket. Norway's 27–275 kr are the floor and the ceiling of Vy's 'generally "
    "50 % of an adult single ticket'. Spain's 'free to €3' is ECF's figure for the trains that take bicycles, "
    "which are not the long-distance ones. The Netherlands and Switzerland are counted by their day ticket; "
    "Switzerland's entry also names a reduced ticket for short journeys, without a price. Austria, Estonia, "
    "Latvia and Lithuania charge a share of the fare: there is no amount, and they are not in the averages.",
    "Amounts in other currencies are turned into euros at one day's rates ({rates}). The averages move a little "
    "with the day.",
    "Spaces per train are the lowest and the highest figure anywhere in an entry, mostly ECF's, and not always "
    "for the same kind of train.",
]

# What the notes above say of single entries, as words of their cells. A note is typed by hand, so it is held to
# its entry as a coded value is: stats() stops when one of these is no longer in its cell (check_readings()).
READINGS_REST_ON = [
    ("Finland", "trains", "Pendolino: none"),
    ("Poland", "trains", "387 trains with 6–8 spaces, 40 with 4, 50 with none"),
    ("Germany", "trains", "All InterCity and EuroCity trains"),
    ("Germany", "trains", "ICE: about 55 % of the services"),
    ("Austria", "trains", "long-distance trains (Railjet, ICE, InterCity, Nightjet on selected routes) with a reservation"),
    ("Netherlands", "trains", "NS trains with bicycle spaces"),
    ("Spain", "trains", "Regional and Media Distancia trains, and Avant"),
    ("Spain", "trains", "Not on AVE, Avlo, Alvia, Euromed or Intercity."),
    ("Sweden", "trains", "SJ, VR Snabbtåg and Vy Tåg: no assembled bicycles on any train"),
    ("Sweden", "trains", "on most regional trains"),
    ("Bulgaria", "night_trains", "The Sofia–Istanbul express, run with TCDD: none."),
    ("Romania", "night_trains", "None (ECF 2025)."),
    ("France", "folding", "OUIGO: €5 per passenger and journey"),
    ("Spain", "folding", "Avlo: only with the paid extra-luggage add-on."),
    ("Netherlands", "folding", "A larger folding bicycle needs the Fietskaart Dal."),
    ("Germany", "folding", "On the DB-ÖBB trains Munich–northern Italy only up to 90 × 60 × 40 cm; a larger one travels unfolded as a paying bicycle."),
    ("Denmark", "reservation", "The Cykelpladsbillet is the reservation"),
    ("Finland", "reservation", "is booked in advance"),
    ("Portugal", "trains", "with a booked seat beside them"),
    ("Czechia", "ticket", "an all-day bicycle ticket 99 Kč"),
    ("Norway", "ticket", "generally 50 % of an adult single ticket, at least 27 kr and at most 275 kr"),
    ("Spain", "ticket", "ECF 2025: free up to 100 km, €3 beyond"),
    ("Netherlands", "ticket", "Fietskaart Dal, valid for the day"),
    ("Switzerland", "ticket", "Bike Day Pass CHF 16"),
    ("Switzerland", "ticket", "For short journeys a reduced point-to-point bike ticket."),
]

# The page's own rules for the tables of numbers, added to make_dogs.CSS: several columns that stay columns
# on a phone (the entries' two-column tables are stacked there), and may be scrolled sideways.
CSS = (
    ".dot .dot-wide{overflow-x:auto;margin:0 0 1.1em}"
    ".dot table.dot-num{table-layout:auto}"
    ".dot .dot-num th,.dot .dot-num td{display:table-cell;width:auto;font-size:.9em;padding:.4em .45em;"
    "border-top:1px solid rgba(128,128,128,.3);overflow-wrap:normal;word-break:normal}"
    ".dot .dot-num th{border-top:0;border-bottom:1px solid rgba(128,128,128,.55);vertical-align:bottom}"
    ".dot .dot-num th:first-child,.dot .dot-num td:first-child{padding-left:0}"
    ".dot .dot-num .dot-n{text-align:right;white-space:nowrap}"
    ".dot .dot-num .dot-k{white-space:nowrap}"
    ".dot .dot-num .dot-says{border-top:0;padding-top:0;font-size:.85em;opacity:.8}"
    ".dot .dot-card ul{margin:.3em 0 .9em 1.3em;padding:0}"
    ".dot .dot-card li{margin:.35em 0;padding:0}"
    ".dot .dot-cap{margin:1.1em 0 .3em}"
)


class Ref(str):
    """An entry's key: shown as the entry's name, and on the page as a link to the entry."""


class Num(str):
    """A figure: set to the right in a table."""


class Keep(str):
    """A short text that stays on one line in a table, as a size does."""


# --- reading the coded values -------------------------------------------------------------------------

def _num(s: str):
    s = s.strip()
    return None if s == "?" else float(s)


def span(text: str):
    """'3-5' -> (3.0, 5.0); '8.50' -> (8.5, 8.5); '?-10' -> (None, 10.0); '7.99-?' -> (7.99, None)."""
    a, sep, b = text.partition("-")
    return (_num(a), _num(b)) if sep else (_num(a), _num(a))


def money(value: str) -> dict:
    """'3-5 EUR' -> the lowest and highest amount, the currency, and both in euros."""
    amount, _, cur = value.rpartition(" ")
    if cur not in RATES:
        raise ValueError(f"no rate for {cur!r} in RATES")
    lo, hi = span(amount)
    if lo is None:
        raise ValueError("a price needs its lowest amount")
    eur = lambda x: None if x is None else round(x / RATES[cur], 2)
    return {"low": lo, "high": hi, "currency": cur, "low_eur": eur(lo), "high_eur": eur(hi)}


def then_now(value: str) -> dict:
    before, sep, rest = value.partition(" > ")
    after, _, cur = rest.rpartition(" ")
    if not sep or cur not in RATES:
        raise ValueError("write it as '7.50 > 8.50 EUR'")
    lo, hi = span(after)
    out = {"ecf_2025": float(before), "now_low": lo, "now_high": hi, "currency": cur}
    if lo is not None and lo == hi:
        out["change_pct"] = round(100 * (lo / float(before) - 1), 1)
    return out


def _spaces(value: str):
    lo, hi = span(value)
    if hi is None:
        raise ValueError("spaces need their highest figure")
    return lo, hi


PARSE = {"price": money, "resfee": money, "spaces": _spaces, "maxlen": float, "maxkg": float,
         "price_then_now": then_now, "excluded": str}
# What may be coded for this page. Another page brings a book of its own (src/dogs_stats.py, D-95).
BOOK = {"name": "bikes", "codebook": CODEBOOK, "other": OTHER, "many": MANY, "only": ONLY, "parse": PARSE}


def read_coding(text: str, data: dict, book: dict | None = None):
    """({entry: {variable: [{value, field, words, marked}]}}, what is wrong as sentences, lines read).
    `data` must have passed make_dogs.check(). `book`: what may be coded; this page's BOOK if not given."""
    book = book or BOOK
    CODEBOOK, OTHER, MANY, ONLY, PARSE = (book[k] for k in ("codebook", "other", "many", "only", "parse"))
    section_of = {}
    for sec in SECTIONS:
        for name in data[sec]["entries"]:
            section_of.setdefault(name, sec)
    coding = collections.defaultdict(lambda: collections.defaultdict(list))
    bad, n = [], 0
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = [p.strip() for p in line.split(" | ", 4)]
        at = f"line {i}"
        if len(parts) != 5 or not all(parts):
            bad.append(f"{at}: write it as 'entry | variable | value | field | words'")
            continue
        name, var, value, field, words = parts
        sec = section_of.get(name)
        if sec is None:
            bad.append(f"{at}: {book['name']}.yaml has no entry {name!r}")
        elif var not in CODEBOOK and var not in OTHER:
            bad.append(f"{at}: {var!r} is not a variable (see CODEBOOK and OTHER in src/{book['name']}_stats.py)")
        elif var in CODEBOOK and value not in CODEBOOK[var][1]:
            bad.append(f"{at}: {var} cannot be {value!r} - one of: {', '.join(CODEBOOK[var][1])}")
        elif ONLY.get(var, sec) != sec:
            bad.append(f"{at}: {var} is for the entries of {ONLY[var]}, and {name} is in {sec}")
        elif field in ("status", "src") or field not in data[sec]["fields"]:
            bad.append(f"{at}: {field!r} is not a field of {sec} that can be coded")
        else:
            cell = str(data[sec]["entries"][name].get(field, ""))
            try:
                if var in PARSE:
                    PARSE[var](value)
            except (ValueError, TypeError) as e:
                bad.append(f"{at}: {var} {value!r}: {e}")
                continue
            if cell.strip() == MARK:
                bad.append(f'{at}: {name} / {field} is "{MARK}" - there is nothing to code')
            elif words not in cell:
                bad.append(f"{at}: these words are not in {name} / {field} (any more): {words}")
            elif coding[name][var] and var not in MANY:
                bad.append(f"{at}: {name} / {var} is coded twice")
            else:
                coding[name][var].append({"value": value, "field": field, "words": words, "marked": MARK in cell})
                n += 1
    return coding, bad, n


# --- counting -------------------------------------------------------------------------------------------

def _first(coding, name, var):
    v = coding[name].get(var)
    return v[0] if v else None


def _tally(coding, names, var, codebook=None):
    """[{value, label, n, entries}] in the codebook's order, then the entries with no value: 'not known'."""
    got = {n: coding[n][var][0]["value"] for n in names if coding[n].get(var)}
    rows = [{"value": v, "label": label, "entries": [n for n in names if got.get(n) == v]}
            for v, label in (codebook or CODEBOOK)[var][1].items()]
    rows.append({"value": "unknown", "label": "not known", "entries": [n for n in names if n not in got]})
    for r in rows:
        r["n"] = len(r["entries"])
    assert sum(r["n"] for r in rows) == len(names), var
    return rows


def _summary(values):
    values = [v for v in values if v is not None]
    return None if not values else {"n": len(values), "mean": round(statistics.mean(values), 2),
                                    "median": round(statistics.median(values), 2), "min": min(values), "max": max(values)}


def _completeness(section: dict) -> dict:
    fields = [f for f in section["fields"] if f not in ("status", "src", "operator")]
    E = section["entries"]
    whole = lambda e, f: str(e.get(f, "")).strip() == MARK
    partly = lambda e, f: MARK in str(e.get(f, "")) and not whole(e, f)
    by_field = {f: {"label": section["fields"][f], "whole": [n for n, e in E.items() if whole(e, f)],
                    "partly": [n for n, e in E.items() if partly(e, f)]} for f in fields}
    for v in by_field.values():
        v["known"] = len(E) - len(v["whole"]) - len(v["partly"])
    by_entry = {n: {"clear": sum(1 for f in fields if MARK not in str(e.get(f, ""))),
                    "partly": sum(1 for f in fields if partly(e, f)),
                    "whole": sum(1 for f in fields if whole(e, f))} for n, e in E.items()}
    cells, w, p = len(E) * len(fields), sum(len(v["whole"]) for v in by_field.values()), sum(len(v["partly"]) for v in by_field.values())
    return {"fields": len(fields), "cells": cells, "whole": w, "partly": p, "clear": cells - w - p,
            "marks": sum(str(e.get(f, "")).count(MARK) for e in E.values() for f in fields),
            "by_field": by_field, "by_entry": by_entry}


def _sources(data: dict, sec: str) -> dict:
    kind = {k: SOURCE_KIND.get(k, "railway") for k in data["sources"]}
    E = data[sec]["entries"]
    own = [n for n, e in E.items() if any(kind[s] == "railway" for s in e["src"])]
    return {"with_a_railway_page": own, "without": [n for n in E if n not in own],
            "only_ecf": [n for n, e in E.items() if e["src"] == ["ecf"]],
            "uses": {k: sum(1 for e in E.values() if k in e["src"]) for k in ("ecf", "seat61-bikes")}}


def _sizes(section: dict) -> list:
    """Every 'a × b [× c] cm' in the folding and packed cells, with its sentence."""
    out = []
    for n, e in section["entries"].items():
        for f in ("folding", "packed"):
            cell = str(e.get(f, ""))
            for m in re.finditer(r"\d+(?:[.,]\d+)? × \d+(?:[.,]\d+)?(?: × \d+(?:[.,]\d+)?)? cm", cell):
                start = cell.rfind(". ", 0, m.start())
                end = cell.find(". ", m.end())
                out.append({"entry": n, "field": f, "size": m.group(0),
                            "sentence": cell[start + 2 if start >= 0 else 0:end + 1 if end >= 0 else len(cell)].strip()})
    return out


def compute(data: dict, coding, coded: int = 0) -> dict:
    """Everything that is counted, as plain lists and numbers (it goes into JSON as it is)."""
    C, I = data["countries"], data["international"]
    names, trains = list(C["entries"]), list(I["entries"])
    rows = list(make_dogs.entries(data))
    # "ordinary" follows from "ld" unless a line says otherwise (Spain, Sweden: none on long-distance trains, yes on others)
    for n in names:
        ld = _first(coding, n, "ld")
        if ld and ld["value"] != "none" and not coding[n].get("ordinary"):
            coding[n]["ordinary"].append(dict(ld, value="yes", derived="from ld"))
    st = {"meta": {"countries": len(names), "international_trains": len(trains), "sources": len(data["sources"]),
                   "coded_values": coded, "newest_check": max(e["checked"] for *_, e, _, _ in rows).isoformat(),
                   "rates": RATES, "rates_note": RATES_NOTE, "mark": MARK},
          "names": {key: name for *_, key, _, _, name in rows}, "anchors": {key: a for *_, key, _, a, _ in rows},
          "codebook": {k: {"label": v[0], "values": v[1]} for k, v in CODEBOOK.items()} | {k: {"label": v} for k, v in OTHER.items()},
          "readings": [r.format(rates=RATES_NOTE) for r in READINGS]}
    st["tallies"] = {var: _tally(coding, names, var) for var in CODEBOOK if var != "carried"}
    # a cell with text that gave no value is listed, so that nothing is left out without a word
    st["text_but_no_value"] = {var: [n for n in names if not coding[n].get(var) and str(C["entries"][n].get(f, "")).strip() != MARK]
                               for var, f in FIELD_OF.items()}

    price = []
    for n in names:
        pm, p = _first(coding, n, "price_model"), _first(coding, n, "price")
        if not pm:
            continue
        row = {"entry": n, "model": pm["value"], "words": (p or pm)["words"], "marked": (p or pm)["marked"]}
        if p:
            row.update(money(p["value"]))
        elif pm["value"] == "free":
            row.update({"low": 0.0, "high": 0.0, "currency": "EUR", "low_eur": 0.0, "high_eur": 0.0})
        fee = _first(coding, n, "resfee")
        if fee:
            row["reservation_fee"] = dict(money(fee["value"]), words=fee["words"])
        price.append(row)
    priced = [r for r in price if r.get("high_eur") is not None]
    paid = [r for r in priced if r["model"] != "free"]
    mid = lambda r: round((r["low_eur"] + r["high_eur"]) / 2, 2)
    st["prices"] = {
        "rows": sorted(price, key=lambda r: (r.get("high_eur") is None, r.get("high_eur") or 0, r["entry"])),
        "free": [r["entry"] for r in priced if r["model"] == "free"], "paid_with_an_amount": [r["entry"] for r in paid],
        "without_an_amount": [r["entry"] for r in price if r.get("high_eur") is None],
        "paid": {"lowest": _summary([r["low_eur"] for r in paid]), "highest": _summary([r["high_eur"] for r in paid]),
                 "middle": _summary([mid(r) for r in paid])},
        "paid_single_journey": {"middle": _summary([mid(r) for r in paid if r["model"] != "day"])},
        "paid_and_free": {"middle": _summary([mid(r) for r in priced])},
        "ecf_2025_against_now": [dict(then_now(t["value"]), entry=n, words=t["words"])
                                 for c, ns in ((coding, names), (coding, trains)) for n in ns
                                 for t in c[n].get("price_then_now", [])]}

    sp = []
    for n in names:
        s = _first(coding, n, "spaces")
        if s:
            lo, hi = _spaces(s["value"])
            sp.append({"entry": n, "low": lo, "high": hi, "words": s["words"]})
    st["spaces"] = {"rows": sorted(sp, key=lambda r: (-r["high"], r["entry"])), "highest": _summary([r["high"] for r in sp]),
                    "highest_at_most_10": [r["entry"] for r in sp if r["high"] <= 10],
                    "lowest_under_4": [r["entry"] for r in sp if r["low"] is not None and r["low"] < 4]}
    st["limits"] = {v: sorted(({"entry": n, "value": float(x["value"]), "words": x["words"]}
                               for n in names + trains for x in coding[n].get(v, [])), key=lambda r: (r["value"], r["entry"]))
                    for v in ("maxlen", "maxkg")}
    st["no_assembled_bicycles_on"] = [{"entry": n, "train": x["value"], "words": x["words"]}
                                      for n in names for x in coding[n].get("excluded", [])]
    st["sizes"] = _sizes(C) + _sizes(I)
    st["completeness"] = {"countries": _completeness(C), "international": _completeness(I)}
    st["source_basis"] = {"countries": _sources(data, "countries"), "international": _sources(data, "international"),
                          "kinds": dict(collections.Counter(SOURCE_KIND.get(k, "railway") for k in data["sources"]))}
    it = {var: _tally(coding, trains, var) for var in ("carried", "res", "folding", "packed", "ebike", "tandem", "cargo", "trailer")}
    it["prices"] = [dict(money(p["value"]), entry=n, words=p["words"], marked=p["marked"])
                    for n in trains for p in coding[n].get("price", [])]
    it["spaces"] = [{"entry": n, "low": _spaces(s["value"])[0], "high": _spaces(s["value"])[1], "words": s["words"]}
                    for n in trains for s in coding[n].get("spaces", [])]
    st["international"] = it
    st["coded"] = {n: {v: xs for v, xs in coding[n].items()} for n in names + trains if coding[n]}
    st["in_short"] = in_short(st)
    return st


def check_readings(data: dict, rest_on=None, where: str = "src/bikes_stats.py") -> list:
    """What is wrong with the notes on readings: words of a cell that a note rests on and that are no longer there."""
    bad = []
    for entry, field, words in READINGS_REST_ON if rest_on is None else rest_on:
        cells = next((data[sec]["entries"][entry] for sec in ("countries", "international")      # a country or an international train
                      if entry in data.get(sec, {}).get("entries", {})), {})
        if words not in str(cells.get(field, "")):
            bad.append(f"the notes on readings (READINGS in {where}) rest on {entry} / {field}: '{words}' - "
                       "these words are no longer in the cell: read the note again, then put the cell's new words in READINGS_REST_ON")
    return bad


def stats(data: dict, coding_path: Path, rest_on=None) -> dict:
    """The numbers for `data` (which has passed make_dogs.check()). Stops with what is wrong in the coding or the notes."""
    coding, bad, n = read_coding(Path(coding_path).read_text(encoding="utf-8"), data)
    bad += check_readings(data, rest_on)
    if bad:
        raise SystemExit(f"data/{CODING} - fix these first (the page can be made without its numbers: "
                         "python3 src/make_bikes.py --without-numbers):\n  " + "\n  ".join(bad))
    return compute(data, coding, n)


# --- saying it --------------------------------------------------------------------------------------------

def _eur(x) -> str:
    return "–" if x is None else ("free" if x == 0 else f"€{x:.2f}")


def _amt(x) -> str:
    return "?" if x is None else (f"{x:.0f}" if float(x).is_integer() else f"{x:.2f}")


def _given(r: dict) -> str:
    if r["low"] == r["high"]:
        return f"{_amt(r['low'])} {r['currency']}"
    if r["high"] is None:
        return f"from {_amt(r['low'])} {r['currency']}"
    return f"{_amt(r['low'])}–{_amt(r['high'])} {r['currency']}"


def _euros(r: dict) -> str:
    if r.get("low_eur") is None:
        return "–"
    if r["low_eur"] == r["high_eur"]:
        return _eur(r["low_eur"])
    if r["high_eur"] is None:
        return f"from {_eur(r['low_eur'])}"
    return f"{_eur(r['low_eur'])}–{_eur(r['high_eur'])}"


def in_short(st: dict) -> list:
    """The main findings as sentences, each made from the numbers - never typed by hand."""
    t = {var: {r["value"]: r for r in rows} for var, rows in st["tallies"].items()}
    n = lambda var, value: t[var][value]["n"]
    who = lambda var, value: ", ".join(st["names"][x] for x in t[var][value]["entries"])
    N, p, s, c = st["meta"]["countries"], st["prices"], st["spaces"], st["completeness"]["countries"]
    known = lambda var: N - n(var, "unknown")
    comparable = [r for r in p["ecf_2025_against_now"] if "change_pct" in r]
    up = [r for r in comparable if r["change_pct"] > 0]
    least = max(c["by_field"].values(), key=lambda v: len(v["whole"]))
    named = {r["entry"] for r in st["no_assembled_bicycles_on"]}
    paid = [r for r in p["rows"] if r["entry"] in p["paid_with_an_amount"]]
    cheapest, dearest = min(paid, key=lambda r: r["high_eur"]), max(paid, key=lambda r: r["high_eur"])
    it = {r["value"]: r["n"] for r in st["international"]["carried"]}
    sign = lambda x: ("+" if x > 0 else "") + format(x, "g") + " %"
    return [
        f"An ordinary bicycle travels on at least some trains in {n('ordinary', 'yes')} of {N} countries; in "
        f"{n('ordinary', 'no')} it does not ({who('ordinary', 'no')}); not known: {who('ordinary', 'unknown') or 'none'}.",
        f"On the main operator's long-distance trains: all or nearly all in {n('ld', 'all')} countries, most in {n('ld', 'most')}, "
        f"only some in {n('ld', 'some')}, none in {n('ld', 'none')}; for {n('ld', 'yes_unspecified')} the entry does not say how many.",
        f"{len(named)} countries have at least one train or operator named as taking no assembled bicycles "
        f"({len(st['no_assembled_bicycles_on'])} names in all).",
        f"Night trains: known for {known('night')} countries, of which {n('night', 'no_night_trains')} have no night trains "
        f"listed. In the other {known('night') - n('night', 'no_night_trains')}, bicycles go on all or most night trains in "
        f"{n('night', 'all') + n('night', 'most')}, on some in {n('night', 'some')}, on none in {n('night', 'none')}; "
        f"{n('night', 'yes_unspecified')} say yes without a number.",
        f"A folded bicycle travels as luggage, without a bicycle ticket, in all {known('folding')} countries with an answer; "
        f"{n('folding', 'unknown')} have none.",
        f"A packed bicycle: an answer for only {known('packed')} countries - as luggage in "
        f"{n('packed', 'free') + n('packed', 'luggage')}, for a fee or with a bicycle ticket in {n('packed', 'paid')}.",
        f"E-bikes: carried in {n('ebike', 'yes')} countries, refused in {n('ebike', 'no')}, not known in {n('ebike', 'unknown')}.",
        f"The bicycle ticket is free in {n('price_model', 'free')} countries, one price in {n('price_model', 'flat')}, priced by "
        f"distance, route or demand in {n('price_model', 'range')}, a share of the fare in {n('price_model', 'share')}, a day "
        f"ticket in {n('price_model', 'day')}; not known in {n('price_model', 'unknown')}.",
        f"Where a paid amount is known ({p['paid']['middle']['n']} countries), the middle of the lowest and highest price has "
        f"a median of €{p['paid']['middle']['median']:.2f} and a mean of €{p['paid']['middle']['mean']:.2f}; a country's "
        f"highest price runs from €{cheapest['high_eur']:.2f} ({st['names'][cheapest['entry']]}) to "
        f"€{dearest['high_eur']:.2f} ({st['names'][dearest['entry']]}).",
        f"ECF's 2025 report against the price read in December 2026: higher now in {len(up)} of the {len(comparable)} cases "
        f"with one price on each side ({', '.join(st['names'][r['entry']] + ' ' + sign(r['change_pct']) for r in comparable)}).",
        f"Reservation of the bicycle space: compulsory in {n('res', 'compulsory')} countries, on some trains, lines or seasons "
        f"in {n('res', 'some')}, none in {n('res', 'none')}, possible in {n('res', 'optional')}; not known in {n('res', 'unknown')}.",
        f"Rush hours: bicycles are shut out of some trains in {n('rush', 'closed')} countries; in {n('rush', 'dearer')} more "
        "they pay extra then.",
        f"The ticket can be bought online in {n('buy_online', 'yes')} of the {known('buy_online')} countries with an answer; in "
        f"{n('buy_online', 'no')} only at a ticket office or on the train.",
        f"Spaces per train ({s['highest']['n']} countries): the highest figure has a median of {s['highest']['median']:g} and "
        f"runs from {s['highest']['min']:g} to {s['highest']['max']:g}; the lowest figure is under 4 in {len(s['lowest_under_4'])} countries.",
        f"International trains ({st['meta']['international_trains']}): an ordinary bicycle on {it['yes']}, on only some trains, "
        f"routes or seasons on {it['some']}, on none on {it['no']}.",
        f"Still to be checked: {c['whole']} of {c['cells']} details are wholly unknown ({100 * c['whole'] / c['cells']:.0f} %) "
        f"and {c['partly']} more partly; the least known is '{least['label']}' ({len(least['whole'])} of {N} countries).",
        f"{len(st['source_basis']['countries']['with_a_railway_page'])} of {N} countries rest on at least one page of a railway; "
        f"{len(st['source_basis']['countries']['only_ecf'])} on ECF's report alone.",
    ]


def blocks(st: dict) -> list:
    """The part "In numbers" as blocks that the page and the text to read are both made from:
    ("part", title, anchor) · ("list", [text]) · ("p", text) · ("table", caption, [headings], [[cells]]) ·
    ("quoted", caption, [headings], [[cells]]): a table whose last column is the entry's own words, which the
    page shows under each row. A cell is a text, a Num, a Keep, a Ref, or a list of them."""
    N, M, p, s = st["meta"]["countries"], st["meta"]["international_trains"], st["prices"], st["spaces"]
    label = lambda var: st["codebook"][var]["label"]
    B = []

    def tally(rows, total, caption, what="Countries"):
        body = [[r["label"], Num(r["n"]),
                 [Ref(x) for x in r["entries"]] if r["value"] != "unknown" or r["n"] <= 12 else f"{r['n']} of {total}"]
                for r in rows if r["n"]]
        B.append(("table", caption, ["", what, "Which"], body))

    B.append(("part", "In short", "numbers-in-short"))
    B.append(("list", st["in_short"]))

    B.append(("part", "Which bicycles travel", "numbers-bicycles"))
    for var in ("ordinary", "ld", "night", "folding", "packed", "ebike", "tandem", "cargo", "trailer"):
        tally(st["tallies"][var], N, label(var))
    B.append(("table", "Trains and operators named as taking no assembled bicycles", ["Country", "Train or operator"],
              [[Ref(r["entry"]), r["train"]] for r in st["no_assembled_bicycles_on"]]))

    B.append(("part", "Reservation, rush hours, where to buy", "numbers-reservation"))
    for var in ("res", "rush", "buy_online"):
        tally(st["tallies"][var], N, label(var))

    B.append(("part", "What the bicycle ticket costs", "numbers-prices"))
    tally(st["tallies"]["price_model"], N, label("price_model"))
    B.append(("p", f"An amount is known for {len(p['free']) + len(p['paid_with_an_amount'])} countries: {len(p['free'])} "
                   f"where the bicycle travels free and {len(p['paid_with_an_amount'])} with a price. In euros at "
                   f"{st['meta']['rates_note']}."))
    kind = {"day": " (a day ticket)", "share": " (a share of the fare)"}

    def priced(r):
        if r["model"] == "free":
            return "free"
        return "a share of the fare" if r.get("currency") is None else _given(r) + kind.get(r["model"], "")
    B.append(("table", "The bicycle ticket by country", ["Country", "Price", "In euros"],
              [[Ref(r["entry"]), priced(r) + (" *" if r["marked"] else ""), Num(_euros(r))] for r in p["rows"]]))
    if any(r["marked"] for r in p["rows"]):
        B.append(("p", "* The entry also has a detail that is still to be checked."))
    line = lambda name, x: [f"{name} ({x['n']} countries)", Num(f"€{x['median']:.2f}"), Num(f"€{x['mean']:.2f}"),
                            Num(_eur(x["min"])), Num(f"€{x['max']:.2f}")]
    B.append(("table", "The prices together", ["", "Median", "Mean", "Smallest", "Largest"], [
        line("Paid tickets, the lowest price", p["paid"]["lowest"]),
        line("Paid tickets, the highest price", p["paid"]["highest"]),
        line("Paid tickets, the middle of the two", p["paid"]["middle"]),
        line("The middle, without the day tickets", p["paid_single_journey"]["middle"]),
        line("The middle, paid and free together", p["paid_and_free"]["middle"])]))
    B.append(("table", "ECF's 2025 report against the price read in December 2026", ["", "ECF 2025", "Now", "Change"],
              [[Ref(r["entry"]), Num(f"{_amt(r['ecf_2025'])} {r['currency']}"),
                Num((_amt(r["now_low"]) if r["now_low"] == r["now_high"] else f"{_amt(r['now_low'])}–{_amt(r['now_high'])}") + " " + r["currency"]),
                Num("" if "change_pct" not in r else ("+" if r["change_pct"] > 0 else "") + f"{r['change_pct']:g} %")]
               for r in p["ecf_2025_against_now"]]))

    B.append(("part", "Spaces and sizes", "numbers-spaces"))
    B.append(("p", f"A figure is known for {s['highest']['n']} countries. The highest figure per country has a median of "
                   f"{s['highest']['median']:g} and runs from {s['highest']['min']:g} to {s['highest']['max']:g}; it is 10 or "
                   f"less in {len(s['highest_at_most_10'])} countries. The lowest figure is under 4 in {len(s['lowest_under_4'])}."))
    B.append(("table", "Bicycle spaces per train: the lowest and the highest figure in the entry", ["Country", "Fewest", "Most"],
              [[Ref(r["entry"]), Num("–" if r["low"] is None else f"{r['low']:g}"), Num(f"{r['high']:g}")] for r in s["rows"]]))
    B.append(("quoted", "Greatest length and weight of a bicycle, where an entry gives one", ["", "Limit", "As the entry says"],
              [[Ref(r["entry"]), Num(f"{r['value']:g} cm"), r["words"]] for r in st["limits"]["maxlen"]]
              + [[Ref(r["entry"]), Num(f"{r['value']:g} kg"), r["words"]] for r in st["limits"]["maxkg"]]))
    B.append(("quoted", "Sizes named for folded and packed bicycles", ["", "Folded or packed", "Size", "As the entry says"],
              [[Ref(r["entry"]), "folded" if r["field"] == "folding" else "packed", Keep(r["size"]), r["sentence"]] for r in st["sizes"]]))

    it = st["international"]
    B.append(("part", "International trains", "numbers-international"))
    for var, cap in (("carried", label("carried")), ("res", "Reservation of the bicycle space"),
                     ("folding", label("folding")), ("packed", label("packed"))):
        tally(it[var], M, cap, "Trains")
    B.append(("table", "The bicycle ticket on international trains, where a price is known", ["Train", "Price", "In euros"],
              [[Ref(r["entry"]), _given(r) + (" *" if r["marked"] else ""), Num(_euros(r))] for r in it["prices"]]))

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
    B.append(("part", "What the entries rest on", "numbers-sources"))
    B.append(("list", [
        f"The page has {st['meta']['sources']} sources: " + ", ".join(f"{v} of the kind '{k}'" for k, v in sb["kinds"].items()) + ".",
        f"{len(sb['countries']['with_a_railway_page'])} of {N} countries rest on at least one page of a railway. ECF's report is a "
        f"source of {sb['countries']['uses']['ecf']} countries, Seat61's guide of {sb['countries']['uses']['seat61-bikes']}.",
        ["Without a railway's page: "] + _refs(sb["countries"]["without"]) + ["."],
        ["On ECF's report alone: "] + _refs(sb["countries"]["only_ecf"]) + ["."],
        [f"International trains: {len(sb['international']['with_a_railway_page'])} of {M} rest on a railway's page. Without one: "]
        + _refs(sb["international"]["without"]) + ["."]]))

    B.append(("part", "How these numbers were made", "numbers-method"))
    gaps = [(st["codebook"][var]["label"], ns) for var, ns in st["text_but_no_value"].items() if ns]
    B.append(("list", st["readings"] + ([
        ["Entries that say something on a subject, but nothing that could be counted: "]
        + [x for i, (lab, ns) in enumerate(gaps) for x in ([("; " if i else "") + lab + ": "] + _refs(ns))] + ["."]] if gaps else [])))
    return B


def _refs(keys) -> list:
    """Ref, ", ", Ref, ... - for a sentence that names entries."""
    out = []
    for i, k in enumerate(keys):
        out += ([", "] if i else []) + [Ref(k)]
    return out


def section(st: dict, the_blocks: list | None = None) -> dict:
    """The part "In numbers" for make_dogs.page(): its title and anchor, its lines in the contents box, its
    HTML (one line; every text escaped; the tags are those of the page) and its CSS.
    `the_blocks`: another page's blocks, in the form of blocks() here; this page's if not given."""
    esc = lambda x: html.escape(str(x), quote=True)
    mark = '<span class="dot-tbc">' + esc(MARK) + "</span>"

    def cell(c, sep=", "):
        if isinstance(c, Ref):
            return f'<a href="#{st["anchors"][c]}">{esc(st["names"][c])}</a>'
        if isinstance(c, (list, tuple)):
            return sep.join(cell(x) for x in c)
        return esc(c).replace(esc(MARK), mark)

    top = '<p class="dot-top"><a href="#toc">&uarr; Contents</a></p></div>'
    out, parts, open_ = [], [], False
    for b in blocks(st) if the_blocks is None else the_blocks:
        if b[0] == "part":
            out.append((top if open_ else "") + f'<div class="dot-card"><h3 id="{b[2]}">{esc(b[1])}</h3>')
            parts.append((b[1], b[2]))
            open_ = True
        elif b[0] == "list":
            out.append("<ul>" + "".join(f"<li>{cell(x, '')}</li>" for x in b[1]) + "</ul>")
        elif b[0] == "p":
            out.append(f"<p>{cell(b[1], '')}</p>")
        else:
            what, caption, heads, body = b
            if what == "quoted":                 # the last column goes under its row, across the table
                said = [row[-1] for row in body]
                heads, body = heads[:-1], [row[:-1] for row in body]
            cls = lambda c: ' class="dot-n"' if isinstance(c, Num) else ' class="dot-k"' if isinstance(c, Keep) else ""
            figures = [bool(body) and all(isinstance(row[i], Num) for row in body) for i in range(len(heads))]
            rows = []
            for k, row in enumerate(body):
                rows.append("<tr>" + "".join(f"<td{cls(c)}>{cell(c)}</td>" for c in row) + "</tr>")
                if what == "quoted":
                    rows.append(f'<tr><td class="dot-says" colspan="{len(heads)}">{cell(said[k])}</td></tr>')
            out.append(f'<p class="dot-cap"><strong>{esc(caption)}</strong></p><div class="dot-wide"><table class="dot-num"><tr>'
                       + "".join(f'<th scope="col"{" class=" + chr(34) + "dot-n" + chr(34) if f else ""}>{esc(h)}</th>'
                                 for h, f in zip(heads, figures)) + "</tr>" + "".join(rows) + "</table></div>")
    return {"title": TITLE, "anchor": ANCHOR, "contents": parts, "html": "".join(out) + (top if open_ else ""), "css": CSS}


def markdown(st: dict, the_blocks: list | None = None, head: list | None = None) -> str:
    """The same blocks as a text to read. `the_blocks` and `head` (its first lines): another page's, as in section()."""
    def cell(c, sep=", "):
        if isinstance(c, Ref):
            return st["names"][c]
        if isinstance(c, (list, tuple)):
            return sep.join(cell(x) for x in c)
        return str(c).replace("|", "/")

    m = st["meta"]
    L = head or ["# Bicycles on trains in numbers", "",
         f"From `data/bikes.yaml` (newest check {m['newest_check']}): {m['countries']} countries, {m['international_trains']} "
         f"international trains, {m['sources']} sources; {m['coded_values']} values coded in `data/{CODING}`, each with the "
         "words of the cell it rests on. The same numbers are the part *In numbers* of the bicycles page.", ""]
    L = list(L)
    for b in blocks(st) if the_blocks is None else the_blocks:
        if b[0] == "part":
            L += [f"## {b[1]}", ""]
        elif b[0] == "list":
            L += [f"- {cell(x, '')}" for x in b[1]] + [""]
        elif b[0] == "p":
            L += [cell(b[1], ""), ""]
        else:
            _, caption, heads, body = b
            L += [f"**{caption}**", "", "| " + " | ".join(heads) + " |", "|" + "---|" * len(heads)]
            L += ["| " + " | ".join(cell(c) for c in row) + " |" for row in body] + [""]
    return "\n".join(L)


if __name__ == "__main__":                    # python3 src/bikes_stats.py -> out/bikes-stats.json, out/bikes-stats.md
    root = Path(__file__).resolve().parent.parent
    data = make_dogs.load(root / "data" / "bikes.yaml")
    wrong = make_dogs.check(data)
    if wrong:
        raise SystemExit("data/bikes.yaml - fix these first:\n  " + "\n  ".join(wrong))
    st = stats(data, root / "data" / CODING)
    (root / "out").mkdir(exist_ok=True)
    (root / "out" / "bikes-stats.json").write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    (root / "out" / "bikes-stats.md").write_text(markdown(st), encoding="utf-8")
    print(f"{st['meta']['coded_values']} coded values checked against their cells; out/bikes-stats.json and out/bikes-stats.md written")
    print("\n".join("- " + line for line in st["in_short"]))
