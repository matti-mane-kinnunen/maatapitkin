"""Pages for a social-media picture of train ticket prices per 100 km, from data/fares_rates.yaml
(Greenpeace's 2025 fare survey, via fares_from_greenpeace.py). Writes ticket-prices-en.html and
ticket-prices-fi.html next to this file; social/render.sh turns them into JPGs.

    python3 social/make_ticket_prices.py [path/to/fares_rates.yaml]
"""
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "data" / "fares_rates.yaml"
ONE_ROUTE = 6   # fares behind a value; at most this many is a single route (a few travel dates)

NAMES = {  # code: (English, Finnish)
    "AT": ("Austria", "Itävalta"), "BE": ("Belgium", "Belgia"), "BG": ("Bulgaria", "Bulgaria"),
    "CH": ("Switzerland", "Sveitsi"), "CZ": ("Czechia", "Tšekki"), "DE": ("Germany", "Saksa"),
    "DK": ("Denmark", "Tanska"), "EE": ("Estonia", "Viro"), "ES": ("Spain", "Espanja"),
    "FI": ("Finland", "Suomi"), "FR": ("France", "Ranska"), "GB": ("United Kingdom", "Iso-Britannia"),
    "HR": ("Croatia", "Kroatia"), "HU": ("Hungary", "Unkari"), "IT": ("Italy", "Italia"),
    "LT": ("Lithuania", "Liettua"), "LU": ("Luxembourg", "Luxemburg"), "LV": ("Latvia", "Latvia"),
    "MD": ("Moldova", "Moldova"), "ME": ("Montenegro", "Montenegro"), "NL": ("Netherlands", "Alankomaat"),
    "NO": ("Norway", "Norja"), "PL": ("Poland", "Puola"), "PT": ("Portugal", "Portugali"),
    "RO": ("Romania", "Romania"), "RS": ("Serbia", "Serbia"), "SE": ("Sweden", "Ruotsi"),
    "SI": ("Slovenia", "Slovenia"), "SK": ("Slovakia", "Slovakia"),
}
REGIONS = {  # key: (English, Finnish, examples en, examples fi)
    "british": ("British Isles", "Brittein saaret", "UK, Ireland", "Iso-Britannia, Irlanti"),
    "southwest": ("South-west", "Lounais-Eurooppa", "France, Spain, Italy, Portugal", "Ranska, Espanja, Italia, Portugali"),
    "nordic": ("Nordic countries", "Pohjoismaat", "Finland, Sweden, Norway, Denmark", "Suomi, Ruotsi, Norja, Tanska"),
    "central": ("Central", "Keski-Eurooppa", "Germany, Austria, Switzerland, Benelux", "Saksa, Itävalta, Sveitsi, Benelux"),
    "east": ("East", "Itä-Eurooppa", "Poland, Baltics, Balkans, Hungary, Czechia …", "Puola, Baltia, Balkan, Unkari, Tšekki …"),
}

T = {
    "en": dict(
        title="What does a train ticket cost per 100 km?",
        sub="Cheapest fares found, 2nd class, € per 100 km · from Greenpeace's 2025 fare survey",
        regions="By region", countries="By country", where="Where", dom="Domestic", xb="Across a border",
        all="All of Europe", foot_l=("Crossing a border costs about twice as much per km. Booked within a week: about +{soon}%.<br>"
                                     "<sup>1</sup> one route only – a rough figure. “–” = no route in the survey."),
        src=("Data: Greenpeace CEE, <i>Ticket prices of planes vs trains</i> (Aug 2025): cheapest train fares, "
             "{routes} routes × several dates ({fares} fares). Per-km figures: Maata pitkin, on straight-line distance × 1.2."),
        brand="<b>Maata pitkin</b> – overland maps", dec=".",
    ),
    "fi": dict(
        title="Paljonko junalippu maksaa 100 km:llä?",
        sub="Halvimmat löydetyt hinnat, 2. luokka, € / 100 km · Greenpeacen hintaselvitys 2025",
        regions="Alueittain", countries="Maittain", where="Maat", dom="Kotimaassa", xb="Rajan yli",
        all="Koko Eurooppa", foot_l=("Rajan yli matka maksaa kilometriltä noin kaksi kertaa enemmän. Alle viikkoa ennen ostettuna noin +{soon} %.<br>"
                                     "<sup>1</sup> vain yksi reitti – suuntaa antava. ”–” = ei reittiä selvityksessä."),
        src=("Lähde: Greenpeace CEE, <i>Ticket prices of planes vs trains</i> (elokuu 2025): halvimmat junaliput, "
             "{routes} reittiä × useita päiviä ({fares} hintaa). Kilometrihinnat: Maata pitkin, linnuntie × 1,2."),
        brand="<b>Maata pitkin</b> – junalla Euroopan pääkaupunkeihin", dec=",",
    ),
}

CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { width: 1080px; background: #f4f1ea; font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; color: #1f2a30; }
  .card { margin: 36px; background: #fff; border-radius: 18px; padding: 40px 44px 30px; box-shadow: 0 2px 10px rgba(0,0,0,.06); }
  h1 { font-size: 40px; line-height: 1.15; letter-spacing: -.5px; }
  .sub { font-size: 20px; color: #5b6870; margin: 10px 0 24px; }
  h2 { font-size: 15px; text-transform: uppercase; letter-spacing: .8px; color: #7a868c; margin: 26px 0 6px; }
  table { width: 100%; border-collapse: collapse; font-size: 20px; }
  th { text-align: left; font-size: 15px; text-transform: uppercase; letter-spacing: .8px; color: #7a868c; padding: 0 10px 8px; border-bottom: 2px solid #1f2a30; }
  td { padding: 7px 10px; border-bottom: 1px solid #ebe8e1; vertical-align: middle; }
  th.v, td.v { text-align: right; width: 230px; white-space: nowrap; }
  td.v { font-weight: 700; font-variant-numeric: tabular-nums; }
  td.r { font-weight: 700; } .n { color: #7a868c; font-size: 17px; font-weight: 400; }
  tr.all td { border-top: 2px solid #d8d3c8; background: #faf8f3; }
  .bar { display: inline-block; height: 12px; border-radius: 3px; margin-left: 10px; vertical-align: 1px; }
  .bw { display: inline-block; width: 72px; text-align: left; }
  .d { background: #6c9a8b; } .x { background: #d08b5b; }
  .s { display: inline-block; width: 12px; text-align: left; line-height: 0; }
  sup { font-size: 12px; color: #7a868c; font-weight: 400; line-height: 0; }
  .cols { display: flex; gap: 28px; } .cols table { font-size: 19px; align-self: flex-start; } .cols th.v, .cols td.v { width: 96px; }
  .foot { margin-top: 20px; font-size: 16px; color: #5b6870; line-height: 1.45; }
  .foot .row { display: flex; justify-content: space-between; gap: 30px; margin-top: 10px; }
  .foot b { color: #1f2a30; }
"""


def per100(v, dec):
    return f"{v * 100:.1f}".replace(".", dec)


def cell(v, n, dec, kind, scale):
    if v is None:
        return '<td class="v">–' + ('' if scale else '<span class="s"></span>') + '</td>'
    one = "" if scale else '<span class="s">' + ("<sup>1</sup>" if n is not None and n <= ONE_ROUTE else "") + ("" if scale else "</span>")
    bar = f'<span class="bw"><span class="bar {kind}" style="width:{v * scale:.0f}px"></span></span>' if scale else ""
    return f'<td class="v">{per100(v, dec)}{one}{bar}</td>'


def page(lang, data):
    t, li, dec = T[lang], 0 if lang == "en" else 1, T[lang]["dec"]
    scale = 60 / 0.19  # px of bar per EUR/km: the dearest (UK across a border, 0.187) about 60 px
    rows = []
    for key in sorted(REGIONS, key=lambda k: -data["regions"][k]["domestic"]):
        r, names = data["regions"][key], REGIONS[key]
        rows.append(f'<tr><td class="r">{names[li]} <span class="n">{names[2 + li]}</span></td>'
                    + cell(r["domestic"], None, dec, "d", scale) + cell(r["cross_border"], None, dec, "x", scale) + "</tr>")
    a = data["all"]
    rows.append(f'<tr class="all"><td class="r">{t["all"]}</td>' + cell(a["domestic"], None, dec, "d", scale)
                + cell(a["cross_border"], None, dec, "x", scale) + "</tr>")
    regions = (f'<table><tr><th>{t["where"]}</th><th class="v">{t["dom"]}</th><th class="v">{t["xb"]}</th></tr>'
               + "".join(rows) + "</table>")

    cs = sorted(data["countries"].items(), key=lambda kv: NAMES[kv[0]][li])
    half = (len(cs) + 1) // 2
    tables = []
    for part in (cs[:half], cs[half:]):
        body = "".join(f'<tr><td>{NAMES[c][li]}</td>' + cell(v.get("domestic"), v.get("n_domestic"), dec, "d", 0)
                       + cell(v.get("cross_border"), v.get("n_cross_border"), dec, "x", 0) + "</tr>" for c, v in part)
        tables.append(f'<table><tr><th></th><th class="v">{t["dom"]}</th><th class="v">{t["xb"]}</th></tr>{body}</table>')

    soon = round((data["soon_factor"] - 1) * 100)
    return f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="card">
<h1>{t["title"]}</h1>
<div class="sub">{t["sub"]}</div>
<h2>{t["regions"]}</h2>
{regions}
<h2>{t["countries"]}</h2>
<div class="cols">{tables[0]}{tables[1]}</div>
<div class="foot">
  <div>{t["foot_l"].format(soon=soon)}</div>
  <div class="row"><div>{t["src"].format(routes=data["routes_used"], fares=data["fares_used"])}</div>
  <div style="text-align:right;white-space:nowrap">{t["brand"]}<br>matti-mane-kinnunen.github.io/maatapitkin</div></div>
</div>
</div></body></html>
"""


data = yaml.safe_load(SRC.read_text(encoding="utf-8"))
for lang in T:
    out = HERE / f"ticket-prices-{lang}.html"
    out.write_text(page(lang, data), encoding="utf-8")
    print(out.name)
