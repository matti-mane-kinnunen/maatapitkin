# The network in numbers – what came out (30.12.2026)

Night trains, where the time goes, and which connections matter: worked out from `data/legs.yaml` as generated on
29.12.2026 (commit `4dd6407`: 27,573 departures, 303 places, 49 capitals), with the project's own routing rules, for
Tuesday 12.1.2027. How it was made, file by file, is in [README.md](README.md). The same numbers, with charts and
maps and a menu for the starting city, were shown as a Claude dashboard, *Maata pitkin in numbers*.

The network is a curated backbone, not every train in Europe: **a connection missing from the data shows up here
as a slow journey**, and one Tuesday in January is not a year.

## The method

- **The project's own routing rules.** Every journey follows the rules of `src/journeys.py` / `src/router.js`
  (change times, check-ins, hotel nights, quiet hours, run days). For speed the search was written once more and
  checked label by label against `src/router.js`.
- **A journey = the shortest one that leaves on the Tuesday**: the least time from first departure to arrival,
  whatever the hour of leaving. (The maps ask another question – ready at a fixed hour. That was worked out too,
  and is used where it says so.)
- **Night trains**: each journey twice, with night trains and night buses allowed and without them; night ferries
  stay in both, as on the maps. "Helped" means at least 30 minutes shorter.
- **Where the time goes**: each journey taken apart into day trains, night trains, ferries, buses, waiting at
  changes and hotel nights (a wait through the night counts as a hotel night in full).
- **Which connections matter**: change the data, work the same journeys out again, add up the difference. The
  baseline is a traveller in each of the 49 capitals, ready at 06:00 and at 17:00 on the Tuesday, night trains
  allowed – 118,063 hours in all. A figure below is hours of later or earlier arrival summed over all pairs of
  capitals, the mean of the two start times.
  - Taken out: each night train in turn (95 runs), and each of the forty most-ridden connections (40 runs).
  - Put in (111 runs, chosen by a funnel): *direct links the data lacks* – about 4,000 pairs of places 50–500 km
    apart with no direct entry were screened with a cheap rule, and the best 45 worked out properly, as a train
    every two hours at 90 km/h over 1.3 × the straight line; *more departures* on the 30 thinnest connections;
    30 *new night trains* between capitals and hubs 450–900 km apart; and six named projects with their published
    target times.
  - Every speed and frequency of a put-in service is an assumption. The hours rank candidates; they are not
    forecasts.

## Night trains

They shorten 1,251 of the 2,304 pairs of capitals that can be reached both ways (54.3 %) by half an hour or more:
6.4 hours a pair on average (14.2 % of all door-to-door hours), 11.8 hours where they help. The median journey is
36.7 h with them and 44.9 h without. It is a matter of length:

| Journey without night trains | Pairs | Helped by night trains |
|---|---|---|
| under 16 h | 386 | 4 |
| 16–24 h | 137 | 25 % |
| 24–36 h | 439 | 57 % |
| 36–48 h | 304 | 58 % |
| 48–72 h | 638 | 72 % |
| over 72 h | 400 | 81 % |

61 % of the shortest journeys ride a night train; a third include a hotel night.

| From | Median, h | Without night trains | Saved, mean h | Of the time | Capitals helped | Night train used |
|---|---|---|---|---|---|---|
| Helsinki | 50.2 | 53.3 | 6.1 | 10.3 % | 33 of 48 | 83 % |
| Stockholm | 32.9 | 38.4 | 6.3 | 14.7 % | 40 | 85 % |
| Copenhagen | 26.7 | 31.5 | 5.2 | 14.1 % | 29 | 67 % |
| London | 24.2 | 26.7 | 3.6 | 11.6 % | 19 | 44 % |
| Berlin | 20.8 | 24.4 | 3.4 | 12.8 % | 18 | 38 % |
| Paris | 19.9 | 21.6 | 3.5 | 12.7 % | 15 | 33 % |
| Rome | 26.6 | 29.0 | 2.4 | 8.1 % | 16 | 33 % |
| Hamburg (not a capital) | 20.5 | 23.7 | 3.4 | 12.5 % | 18 of 49 | 43 % |

All 49 capitals are in `out/stats/origins.json`. Most saved: Kyiv 27.3 h (39 %), Valletta 22.9, Chisinau 20.3,
Podgorica 12.8, Sarajevo 12.6, Pristina 12.3, Bucharest 11.5. Least: Rome 2.4, Vatican 2.7, Lisbon 3.0. From Ankara
nothing is reached without night trains in this data (see *Noticed in the data*).

The night services that carry the saving, by taking each out in turn (hours later, all pairs): Belgrade – Podgorica
1,348, Belgrade – Skopje night bus 1,089, Belgrade – Pristina night bus 925, Rome – Syracuse 843, Bucharest –
Budapest 781, Istanbul – Sofia 740.

## Where the time goes

All capitals, night trains allowed:

| | Share | Hours a journey |
|---|---|---|
| Day trains | 36.1 % | 14.2 |
| Night trains | 19.3 % | 7.6 |
| Ferries | 10.3 % | 4.1 |
| Buses | 6.0 % | 2.4 |
| Waiting at changes | 17.4 % | 6.8 |
| Hotel nights | 10.9 % | 4.3 |

Moving is 71.7 % of the time. Without night trains the hotel nights grow to 30.5 % (13.8 h a journey) and waiting
falls to 10.4 %: a night train is a hotel night that moves.

From Helsinki: day trains 35.9 %, night trains 18.8 %, ferries 21.4 %, buses 2.0 %, waiting 18.5 %, hotel nights
3.4 % (19.1, 10.0, 11.3, 1.1, 9.8 and 1.8 hours a journey). The extremes: hotel nights are 33.6 % of the time from
Lisbon and 32.2 % from Rabat; ferries 46.3 % from Algiers; waiting 27.8 % from Valletta. A journey has 5.2 changes
on average; the median speed is 38 km/h over the straight line.

Where one sleeps: Paris (120 journeys), Madrid (106), Barcelona (95), Kaunas (84), Szeged (64). Where one waits
long: Munich, Belgrade, Budapest, Paris, Warsaw.

## Which connections the network leans on

Each taken out of the data in turn, hours of later arrival over all pairs: Mockava – Warsaw 4,502, Subotica –
Szeged 3,904, Budapest – Szeged 3,904, Mockava – Vilnius 1,964, Istanbul – Sofia 1,609, Belgrade – Skopje 1,587,
Barcelona – Madrid 1,306, Budapest – Vienna 1,298. Six cut capitals off altogether (96 pairs each): Rome – Vatican,
Monaco – Nice, Rome – Syracuse, Pozzallo – Syracuse, Pozzallo – Valletta, Ankara – Istanbul. These are the lines
whose timetable lookups are worth watching.

Share of all shortest journeys that pass through: Budapest 24.5 %, Paris 22.9 %, Munich 22.3 %, Belgrade 17.9 %,
Subotica and Szeged 17.7 %.

## Which connections would matter

Hours of earlier arrival over all pairs, with the assumptions above:

- **Named projects**: Rail Baltica 6,368 (349 pairs gain half an hour or more; 5 % of the baseline's hours), a direct
  Lisbon – Madrid day train 1,371, the Fehmarnbelt tunnel 1,298, the Lyon – Turin base tunnel 1,120, a Helsinki –
  Tallinn tunnel 331, the Brenner base tunnel 199.
- **Direct links the data lacks**: Vienna – Belgrade 2,635, Vienna – Subotica 2,370, Budapest – Subotica 2,333,
  Sofia – Szeged 2,329, Vienna – Novi Sad 2,253, Budapest – Novi Sad 2,121, Budapest – Belgrade 2,064, Bratislava –
  Subotica 1,719, Zagreb – Salzburg 1,032.
- **More departures**: Palermo – Tunis ferry 4,292, Algiers – Marseille ferry 2,898, Belgrade – Sofia bus 1,660,
  Barcelona – Paris 1,484, Riga – Vilnius 1,342, Milan – Paris 1,265.
- **New night trains**: Belgrade – Munich 1,648, Munich – Subotica 1,598, Stuttgart – Subotica 1,482, Munich –
  Podgorica 1,371, Sofia – Vienna 1,344.

Read together, three areas hold nearly everything: Budapest – Belgrade and on into the Balkans, the Baltic states to
Warsaw, and the weekly ferries to North Africa. All 246 runs are in `out/stats/whatif.json`.

### Where the times of the named projects come from (looked up 30.12.2026)

- Fehmarnbelt: Hamburg – Copenhagen 2 ½ h – Femern A/S, fact sheet of June 2026
  (femern.com/media/z0cpqsch/2606_factsheet_fehmarnbelt-tunnel_june2026.pdf); the German transport ministry has
  the same (bmv.de). A train every two hours is an assumption.
- Rail Baltica: Tallinn – Riga 1:42, Riga – Vilnius 1:54, Tallinn – Vilnius 3:38 (railbaltica.org); Tallinn – Warsaw
  6 h 30, Vilnius – Kaunas – Warsaw 3 h 52, the capitals every two hours, four trains a day Tallinn – Warsaw (its
  service plan, railjournal.com/regions/europe/rail-baltica-publishes-passenger-service-plan/). Riga – Warsaw 4:45
  is derived. Another page of the project (info.railbaltica.org) has Riga – Vilnius 1 h 52 and Vilnius – Warsaw
  4 h 07; with those the result is 6,324 h instead of 6,368 h.
- Lyon – Turin: Turin – Lyon 1 h 47 without stops, Milan – Paris 4 ½ h
  (fsitaliane.it/en/strategic-projects/turin-lyon-base-tunnel.html). The frequencies are assumptions.
- Brenner: Munich – Verona about 3 h instead of about 5 (press reports, for one trans.info; one report says 2 ½).
  A train every two hours is an assumption.
- A Helsinki – Tallinn tunnel (30 minutes, hourly) and a direct Lisbon – Madrid day train (6 h, every four hours)
  have no source: time and frequency are assumptions.

## Other things worked out

- **Best-connected capital**, by the median hours to the other 48: Budapest 19.8, Paris 19.9, Vienna 20.5, Berlin
  20.8. Farthest: Ankara 70.1, Algiers 69.5, Tunis 68.2, Rabat 68.1, Lisbon 64.8. Helsinki 50.2.
- **There and back are not the same**: the two directions of a pair differ by 2.5 h at the median, and by two hours
  or more for 56 % of pairs (San Marino → Tunis 32 h, back 90 h: weekly ferries).
- **The hour of being ready**: from Helsinki a traveller ready at 06:00 on the Tuesday arrives at 44 of the 48
  capitals at the same minute as one ready at 17:00 – everything leaves in the evening. From Copenhagen the same
  eleven hours cost 20 hours on average. (From the fixed starts in `out/stats/od.json`; this count is not on the
  dashboard.)
- **The day of travel** (Tue, Fri, Sat, Sun), the capitals reached within N hours, speed against distance and the
  most-ridden connections: `out/stats/weekday.json`, `reach.json`, `od.json`, `links.json`.
- **The growth of the data** over the update workflow's 106 builds from 31.10. to 29.12.2026: departures 2,626 →
  27,573, places reached from Helsinki 126 → 300, its capitals 35 → 48.

## Noticed in the data and the repository (left as they are)

- **Istanbul → Sofia has only the night train** (12503 / 492 / 102, 21:35–10:08), while Sofia → Istanbul also has
  the Kamil Koç day bus (11:00–20:30) and a night bus (`pairs.txt`). That is why nothing is reached from Ankara or
  Istanbul without night trains. Whether the buses run back was not looked up.
- **Sofia → Ruse** is the only connection in `legs.yaml` with no way back.
- **Budapest – Belgrade.** The blind screen's best candidates are all this one line (Vienna / Budapest – Subotica /
  Novi Sad / Belgrade), and the two connections the network leans on most after Mockava – Warsaw are its detour,
  Budapest – Szeged – Subotica. Looked up 30.12.2026: direct trains were planned from 13.12.2026 and deferred again
  (seat61.com/trains-and-routes/budapest-to-belgrade-by-train.htm, vienna.at); one report has passenger trains on
  the Hungarian section running again from 9.1.2027, every two hours towards Kelebia
  (dailynewshungary.com/budapest-belgrade-railway-reopen-date/). `pairs.txt` has no Budapest – Kelebia – Subotica
  line; when the trains run, such a line, or the direct trains, would change many journeys.
- **The other cities' route tables are old.** `out/routes.md` is from 29.12.2026, but `out/routes-stockholm.md`,
  `-london.md` and `-hamburg.md` were last committed on 17.11.2026, `-berlin.md` on 7.12., `-rome.md` on 12.12.,
  `-copenhagen.md` on 13.12. and `-paris.md` on 15.12., and `out/changes.md` is headed "What changed since Tue
  17.11.2026". A reading of `.github/workflows/update-map.yml`, **not tested on GitHub**: every map job uploads
  `out/routes*.md` – its own fresh table and the checked-out copies of the seven others – and the publish job
  downloads the eight artifacts into one folder (`merge-multiple: true`), so of the eight copies of each table one
  wins, and seven of the eight are old. Something to try: let each map job upload only its own table.
