# Maata pitkin

Overland journeys to the capitals in Europe and around the Mediterranean by train, ferry and bus – an interactive map for each
starting city, updated every week.

**Maps.** https://matti-mane-kinnunen.github.io/maatapitkin/ – one page per origin, listed under
`origins` in places.yaml: `index.html` (Helsinki), `stockholm.html` (Tågsemester),
`copenhagen.html` (Togferie), `london.html` (Train holiday), `berlin.html` (Zugurlaub), `paris.html`
(Voyage en train), `rome.html` (Viaggio in treno), `hamburg.html` (Zugreise ab Hamburg). Each map is in its city's language – Finnish, Swedish, Danish, English, German,
French, Italian (D-53) – links to the others at the
top, has a short user guide at the end, and under each stretch of trains a *Check on bahn.de* link
that opens Deutsche Bahn's planner at that departure (D-55).

**USA and Canada.** https://matti-mane-kinnunen.github.io/maatapitkin/us/ – five maps from Chicago, New York, Seattle,
New Orleans and Miami by Amtrak, VIA Rail and Flix/Greyhound (D-67). It is a network of its own, built by the same
code from `data/us/` and the operators' own timetable files; pairs.txt and Transitous are only for Europe.

**Trip planner.** https://matti-mane-kinnunen.github.io/maatapitkin/trip.html – a whole trip with stops,
on the same network as the maps, and what it costs with an Interrail pass or separate tickets (IDEA-28,
D-75 – D-79). See *Trip planner* below.

**The network in numbers.** https://matti-mane-kinnunen.github.io/maatapitkin/night-trains.html – what night trains do to
journeys between the capitals – and https://matti-mane-kinnunen.github.io/maatapitkin/standing-still.html – how much of
the time is spent waiting and in hotels. Snapshots of 30.12.2026 (`statistics_study/`, D-96).

**Purpose.** To help people wondering how to plan an Interrail trip get over the first fear
that train travel is difficult and slow: a map that shows it can be done, how long it takes,
and a sensible way to do it. It is not a journey planner – for booking, use the operators,
bahn.de or Transitous. So the network is a curated backbone of good trains, journeys are
realistic rather than optimal to the minute, and the map has to stay readable on a phone.
This started from a hand-made Graphviz graph (MaataPitkin v1.9, April 2023, kept as data/original_MaataPitkin_v1.9.dot) and replaces it
with data, a journey router and interactive maps.

See DECISIONS.md for what was decided and why, BACKLOG.md for what is still open. Want to help? See
[CONTRIBUTING.md](CONTRIBUTING.md) – no code needed.

```
pairs.txt             the connections ("A -> B : *" or own times) – the main input (pairs.example.txt: the format)
data/legs.yaml        every leg: from, to, dep+arr (or times: [...] or every: N), service, mode, night, runs
data/places.yaml      coordinates, capitals, DB station numbers (db:), change times per station, the maps (origins), routing and CO2 settings
data/names.yaml       place names in each map's language (Tukholma, Köpenhamn, København …), D-50
data/nearby.yaml      towns a short hop from a place on the map (Versailles, Pisa …): shown, searched, not routed (IDEA-24, D-64)
data/fares.yaml       the trip planner's prices: Interrail passes, reservation-fee rules, separate tickets, hotel night (D-75 – D-78)
data/fares_rates.yaml separate-ticket prices per km by country, from Greenpeace's 2025 fare survey (fares_from_greenpeace.py, D-76)
data/dogs.yaml        taking a dog on trains: the rules by country and for international trains – the master copy of the blog page (IDEA-39, D-92)
data/dogs_coding.txt  what the sentences of dogs.yaml say, as values that can be counted, each with the words of its cell (IDEA-42, D-95)
data/bikes.yaml       taking a bicycle on trains: the same for bicycles, 36 countries and 13 international trains (IDEA-40, D-93)
data/bikes_coding.txt what the sentences of bikes.yaml say, as values that can be counted, each with the words of its cell (IDEA-41, D-94)
data/us/              the USA and Canada network (D-67): its own places.yaml, legs.yaml (written by gtfs_import.py), basemap, guide
data/i18n/trip/       the trip planner's texts per language (D-79)
data/wiki/            city texts per language from Wikivoyage / Wikipedia (CC BY-SA, written by fetch_wiki.py), Wikidata items, overrides.yaml
data/i18n/<lang>.yaml page texts per language (en master; fi, sv, da, de, fr, it), D-53 – check_i18n.py lists gaps
src/guide/<lang>.html the user guide per language
data/basemap.geojson  country outlines for the map (Natural Earth, public domain)
data/sources/         route lists (Eurostar, Frecce, railjet …) used with routes_to_pairs.py
static/               files copied into the site as they are (link-preview pictures; night-trains.html and standing-still.html,
                      two pages of the statistics study, built by statistics_study/pages/ - D-96)
social/               pictures for social-media posts: HTML cards (ticket prices from data/fares_rates.yaml via
                      make_ticket_prices.py; reservation fees written by hand) -> JPGs with render.sh (Chrome, macOS).
                      Not part of the site or the weekly build
build.py              builds every map, route table and summary in out/ (class Journeys: the journeys;
                      routes_markdown, network_json, summary_of: the outputs; build_origin joins them, FIX-16)
add_leg.py            looks pairs.txt lines up in Transitous and writes legs.yaml (new places get a DB station number)
gtfs_import.py        the operators' timetable files (GTFS: Amtrak, Flix/Greyhound, VIA Rail) -> data/us/legs.yaml
fetch_wiki.py         city texts: Wikidata item per place, article intro per language -> data/wiki/ (runs on GitHub only)
nearby_candidates.py  candidate nearby towns per capital from Wikidata, for review (runs on GitHub only)
fill_db_ids.py        adds missing DB station numbers to places.yaml (one-off; add_leg.py does new places)
tidy_legs.py          legs.yaml entries that no pairs.txt line looks after any more; --apply removes them
lookup_report.py      from the lookup log, only what needs a person (the weekly issue)
check_thin.py         '*' lines that found few or no direct trains (a change, another station) – in the weekly issue; data/thin_ok.txt: accepted ones
check_stale.py        legs whose times have not been checked for 6 months (mostly own times) – in the weekly issue
check_reservations.py trains the timetable data marks 'reservation compulsory' but data/fares.yaml charges no fee for – a weekly issue; data/reservations_ok.txt: checked ones
check_build.py        is the new map at least as good as last week's? (holds the update back if not)
publish_trip.py       a new trip.html into the published site, without building the maps (update-trip.yml, D-89)
whats_changed.py      which capitals got faster, slower, reachable or unreachable since last week (IDEA-08)
routes_to_pairs.py    route lists ('Madrid – Zaragoza – Barcelona') -> pairs.txt lines
check_timetables.py   re-checks the legs against Transitous and writes a report
coverage_check.py     which European countries, links and ferries Transitous has timetables for
src/journeys.py       loading, validation and the journey router
src/router.js         the same router in JavaScript, for the map's own settings (IDEA-21, D-62)
src/router_data.py    the network as the browser reads it (out/site/router-data.js)
src/page_common.js    what the map pages and the trip planner share: bahn.de link, calendar file, visitor count (FIX-28)
src/make_trip.py      the trip planner page (out/site/trip.html, wiki-<lang>.json) from src/trip_template.html; build.py runs it
src/make_dogs.py      the "dogs on trains" page for the blog (out/dogs-page.html) from data/dogs.yaml; run by hand, pasted into Blogger
src/dogs_stats.py     the numbers of that page: checks data/dogs_coding.txt against dogs.yaml, counts, makes the part "In numbers" (D-95)
src/make_bikes.py     the "bicycles on trains" page for the blog (out/bikes-page.html) from data/bikes.yaml, with make_dogs.py's code
src/bikes_stats.py    the numbers of that page: checks data/bikes_coding.txt against bikes.yaml, counts, makes the part "In numbers" (D-94);
                      its reading, checking and writing code is also what dogs_stats.py runs on
src/trip_parse.js     the trip planner's sentence reader ("From Stockholm to Vienna, Trieste and Rome and back")
src/fares.js          the trip planner's prices: pass or separate tickets, travel days, the cheapest route
trip.py               the trip planner from the command line (python3 trip.py Stockholm Paris:2 Milan Stockholm --cheapest)
fares_from_greenpeace.py  per-km rates from the Greenpeace sheet -> data/fares_rates.yaml (only averages are committed)
tests/                routing tests (python3 -m unittest discover -s tests; router_cases.yaml runs through both routers;
                      trip_cases.yaml and parse_cases.yaml test the trip planner),
                      the browser check of the built pages (check_pages.py) and the router parity check (check_router.mjs)
src/make_map.py       the map pages (out/site/) from src/map_template.html (the page: HTML, CSS and JavaScript)
src/i18n.py           page texts in the map's language (data/i18n/), with English as the fallback
src/co2.py            rough CO2 per journey vs flying
src/geo.py            the distance between two places (the one copy of the formula, FIX-34)
src/transitous.py     talking to the Transitous API (used by add_leg.py and the checker)
src/db_stations.py    DB station numbers from Trainline's open station list (for bahn.de links, D-54)
.github/weekly_issue.py  one issue per week for the workflow's reports (D-49)
.githooks/pre-commit  refuses broken YAML, malformed pairs.txt lines and failing routing tests (git config core.hooksPath .githooks)
.github/workflows/update-map.yml  the weekly update (below)
.github/workflows/update-trip.yml the trip planner alone, in a minute or two (below, D-89)
.github/workflows/check-pr.yml    checks a pull request: tests, data files, one map in a browser; publishes nothing (D-83)
.github/workflows/fetch-wiki.yml  city texts by hand (Actions → Fetch city texts), e.g. for one place
.github/workflows/nearby-candidates.yml  the candidate lists by hand (Actions → Nearby candidates)
```

## Use

```
pip install -r requirements.txt
python build.py             # travel date = next Monday
python build.py --date 2026-11-17
python build.py transfer=15        # minimum change time in minutes (default: settings, 20)
python build.py night=02           # a wait past 02:00 counts as a hotel night (default: settings, 01:00)
python build.py start=08:00        # leave in the morning (default: each origin's start_time)
python build.py dates=2026-12-08,2026-12-11,2026-12-12   # travel dates to switch between on the map
python build.py starts=06:00,17:00  # morning / evening switch on the map (default: each origin's start_times)
python build.py only=Copenhagen     # build just one origin's map (quick test; summary.json not written)
python build.py network=us only=Chicago   # a map of the USA and Canada network: data/us/ -> out/us/ and out/site/us/
python build.py --help             # all options
python add_leg.py "Stockholm -> Malmö : X2 523"   # add a train, looked up in Transitous
python add_leg.py "Copenhagen -> Malmö : *"       # all direct trains of the day as one entry
python add_leg.py                                 # add several, one per line
python add_leg.py --file pairs.txt --build        # a whole list; summary at the end, then rebuild
python add_leg.py --file pairs.txt --new          # only lines not in legs.yaml yet (quick)
python add_leg.py --file pairs.txt --oldest-first --budget 240
                                                  # oldest data first, stop starting lines after 240 min
python add_leg.py "A -> B : name every 60 07:00-21:00 2:17"          # your own regular departures
python add_leg.py "A -> B : name every 30 06:00-22:30 0:45 mon-fri"  # ...only on weekdays
python add_leg.py --file pairs.txt --date 2026-12-03 --days tue,fri,sat,sun
                                                  # sample week and days (default: next week, tue,sat,sun)
python check_timetables.py  # needs internet; compares legs.yaml with live timetables
python tidy_legs.py         # legs.yaml entries no pairs.txt line looks after; --apply removes covered old trains
python routes_to_pairs.py routes.txt   # route lists ('Madrid – Zaragoza – Barcelona') -> pairs.txt lines; --append adds them
```

Outputs in `out/`:

- `site/` – the map pages and pictures, as published on GitHub Pages (not committed).
- `routes.md`, `routes-<origin>.md` – the fastest journey from each origin to every capital, with full
  itineraries, waits and hotel nights, and a table of the journeys without night trains.
- `summary.json` – what each map reaches; the weekly check compares it with last week's.
- `map.html`, `network*.json` – the Helsinki map as a fragment, and the data behind each map (not committed).

## Automatic weekly update

Every Monday at 02:17 (Finnish winter time; 00:17 UTC, D-70) GitHub Actions looks up next week's trains,
rebuilds the map for Tue, Fri, Sat and Sun, checks it and publishes it at
https://matti-mane-kinnunen.github.io/maatapitkin/ (Helsinki), with `stockholm.html`,
`copenhagen.html`, `london.html`, `berlin.html`, `paris.html`, `rome.html` and `hamburg.html` next to it.
GitHub may start a scheduled run hours late or not at all, so a backup schedule runs at 11:43 (09:43 UTC,
D-73); every scheduled run first checks whether this week's update is already on main and, if so, does nothing.

The run has four jobs (D-65): *lookup* (routing tests, Transitous lookup, tidy, city texts), one *map*
job per origin side by side (build, page check, router check), *publish* (joins the summaries with
`build.py --merge`, compares with last week, commits the data, files issues) and *deploy*. Only
*publish* and *deploy* can write; nothing is committed until every map has passed its checks.

**The trip planner alone** (D-89). trip.html does not need the maps: it is built in a second from `data/` and
`src/`, and works its journeys out in the visitor's browser. So a change to the trip planner's own code or
texts has a short way to the site: Actions → *Update trip planner* → *Run workflow* (`update-trip.yml`). It
runs the tests, takes the site that is published now (GitHub Pages is published as one bundle; each
publishing run keeps its bundle for 45 days), puts the new trip page into it and publishes - a minute or two
instead of an hour. With *dry run* ticked (the default) it does everything except publishing and lists what
would change. `publish_trip.py` does the work and refuses rather than guesses; nothing is published
- while a map update is running or waiting (that run publishes the trip page too - run this after it),
- when no published bundle is left (none for 45 days: run *Update map* once),
- when the bundle lacks a page or a page in it is cut short,
- when the timetable data in the commit is not the published data (`router-data.js` differs: `legs.yaml` or
  `places.yaml` changed, or the code that writes the file) - then the maps must be built too,
- when building changed any file that is not the trip planner's own.

A change to files the maps share (`router.js`, `page_common.js`, the data) still needs *Update map*.
The job that builds can only read; only the *deploy* job may publish, and nothing here can write to the repository.

**In a blog post** (Blogger: *HTML view*), a link that opens the map full screen works best – a blog
column is too narrow for the map and the list side by side:

```html
<p><a href="https://matti-mane-kinnunen.github.io/maatapitkin/" target="_blank" rel="noopener">
  <img src="https://matti-mane-kinnunen.github.io/maatapitkin/preview-helsinki.png"
       alt="Map of train journeys from Helsinki to capitals in Europe and around the Mediterranean" style="width:100%;height:auto"></a></p>
<p><a href="https://matti-mane-kinnunen.github.io/maatapitkin/" target="_blank" rel="noopener">Open the map full screen</a></p>
```

or embed the map itself (it fits itself to the width, but is tall):

```html
<iframe src="https://matti-mane-kinnunen.github.io/maatapitkin/" style="width:100%;height:1600px;border:0"></iframe>
<p><a href="https://matti-mane-kinnunen.github.io/maatapitkin/" target="_blank" rel="noopener">Open the map full screen</a></p>
```

**Link previews** (Facebook, LinkedIn, WhatsApp, Slack …): each page carries Open Graph tags – title,
a one-line description with the number of capitals, and a picture, `static/preview-<origin>.png`
(1200 × 630). The pictures are made by hand, not every week: refresh them when a map is added or the
network changes a lot (ask Claude, or screenshot the map). Facebook keeps a preview once a link has
been shared; to refresh it, paste the link into the
[Sharing Debugger](https://developers.facebook.com/tools/debug/) and press *Scrape again*.

- Add a connection: edit `pairs.txt` (on github.com or locally + push); a run starts by itself,
  looks up only the new lines, and the map is updated when it finishes (lookup, build and page check).
- Run it now: Actions → *Update map* → *Run workflow*.
- If an update looks broken (far fewer trains), it is not published and an issue is opened.
- What changed since last week (capitals 30 min or more faster/slower, newly reached or lost, from
  each map's route tables) is in the run summary and in `out/changes.md` (IDEA-08). Any two weeks:
  `python3 whats_changed.py --base <commit> --new <commit>`, e.g. around the December timetable change.
- Before publishing, a real browser opens every map and every journey in it – each travel day,
  start time, with and without night trains, the alternatives – and checks that the timetable
  shows, every bahn.de link starts at a departure of that journey, the controls work and there
  are no JavaScript errors (`tests/check_pages.py`, FIX-14; ~2 min per map). A problem holds the
  update back like a lost capital. Locally: `pip install -r requirements-dev.txt && python3 -m playwright
  install chromium`, then `python3 tests/check_pages.py out/site`.
- If the lookup finds something that needs you (a line lost its trains, an impossibly fast leg,
  a new place), an issue lists just that; GitHub emails it. No email means nothing to do.
  There is one issue per week: later runs that week add a comment only when they find something
  new, and last week's issue is closed.
- `git pull` before editing locally – the workflow commits the new timetable data.
- A full run stops starting new lines after 4 hours; the lines it didn't reach keep last
  week's data and are looked up first next time.

Links to a journey: `…/maatapitkin/#lisbon/sat/no-night/fewestchanges` – place, then
optionally the day (`tue`, `fri`, `sat`, `sun`), `no-night`, `morning`, and the journey option. The
map's *Copy link* button gives the link for whatever is on screen.
With own settings (*Other date …* and *More …* in the settings bar, D-62, D-71) the link carries them instead of the weekday:
`#rome/2026-12-03/1430/t30/noferry/nobus` – date, start time, change time, no ferries, no buses;
the browser works the journey out when the link is opened.
A stopover (*+ Stop over* next to the journey options, D-69, D-71) adds `/via-vienna/n2` – the place and
the nights – and `/l0900` when the journey goes on at another time than the morning.

## Safety net before each commit

`.githooks/pre-commit` refuses a commit when a YAML file doesn't read, a pairs.txt line isn't
`A -> B : train`, or – when `src/journeys.py`, `src/router.js`, `add_leg.py` or `tests/` change – the tests fail. Turn it on
once per clone:

```
git config core.hooksPath .githooks
```

(`git commit --no-verify` skips it in an emergency.)

**Reading a pairs.txt line** (FIX-26): `parse_line()` in add_leg.py is the one place that knows the line's
syntax (name, flags, `@08:30`, own times, `every …`, run days); `tests/test_add_leg.py` checks it and the
entries made from own times, without Transitous. A new kind of line: change `parse_line()` and add a test.

**Text from the data is never code** (FIX-31, D-47): service names come from Transitous. The pages' data goes
into the `<script>` through `make_map.script_json()` (no `<` in it), and where map_template.html builds HTML
from a service name, note or issue it goes through `esc()`. `tests/test_page_safety.py` checks both.

**Lint and pinned packages.** `tests/test_lint.py` runs pyflakes on every Python file and checks that every
JavaScript file and every `<script>` in the page templates reads as JavaScript; it runs with the other tests
(pre-commit hook, pull-request check, weekly run). The Python packages are pinned to exact versions in
`requirements.txt` (PyYAML) and `requirements-dev.txt` (Playwright, pyflakes); Dependabot
(`.github/dependabot.yml`) opens a pull request when one of them, or an action in the workflows, has an
update, and the pull-request check tries it. To update by hand, change the number and run the tests.

**Routing tests** (FIX-15): `tests/test_journeys.py` checks the router's rules one by one on tiny
made-up networks – change times (per station, ferry and Eurostar check-in), hotel nights, the morning
rule (and a place's own, Budapest 05:00), the 8-hour minimum hotel stay, quiet hours, night trains and
ferries, run days, `every`/`times` entries, the search objectives. Run them with

```
python3 -m unittest discover -s tests -v
```

The weekly workflow runs them first and stops if one fails. When you change a rule on purpose, change
its test too.

**Two routers** (IDEA-21, D-62): the map can also work journeys out in the visitor's browser
(*Other date …*, *More …*), with `src/router.js`, a JavaScript port of `src/journeys.py` and of the
`Journeys` class in build.py; the same router also adds a stopover to one journey (*Stop over on
the way …*, D-69, `Router.stopover` in both). Python stays the reference; two checks keep them together:

- `tests/router_cases.yaml` – small cases run through **both** routers by `tests/test_router_cases.py`
  (the JavaScript half needs Node; without it only Python is checked). Change a rule → change it in
  both files and add a case here.
- `tests/check_router.mjs` – after a build, works out every map's journeys again with router.js (every
  date, start time, with and without night trains, alternatives, CO₂) and compares them with
  `out/network*.json`. The weekly workflow runs it next to the page check; a difference holds the
  update back. Locally: `python3 build.py …` then `node tests/check_router.mjs out` (only maps built
  in the same run can be compared – an older network*.json has other leg numbers).

## How journeys are built

Each journey is built for a real travel date, not just by adding up leg durations:

- A leg runs only on its `runs` weekdays and inside `valid_from`/`valid_to`.
- A change takes `min_transfer` minutes (20), or a station's own time: longer where you change station (Paris 60 min, London 60, Madrid 40, Istanbul 60), shorter at small border stations with planned connections (Valga, Riga, Mockava, Abrantes 10). Staying on the same train needs no change time. Ferries need 45 min check-in, or the port's own (Umeå 75 with the bus to Holmsund, Athens 75 to Piraeus, Villa San Giovanni 30, Tarifa 15), and a Eurostar to or from London 60 min (passport control; a Eurostar that stays on the Continent is boarded like any train, D-91).
- A wait that runs through 01:00 counts as a **hotel night**, and lasts at least 8 hours (`min_hotel_stay`: arrive 01:30, leave 09:30 at the earliest). After a hotel night, nothing departs before 06:00 – or a place's own `morning_departure` (Budapest 05:00, for the only day train to Bucharest).
- Between 00:00 and 05:00 (`quiet_hours`) only night trains and night ferries run; a wait that touches those hours before an ordinary train is a hotel night too.
- No one waits more than 6 nights at one place (`max_stay_nights`): enough for a train that runs once a week.
- Night trains and night ferries count as nights on board, not hotel nights – also a ferry that leaves after midnight (Palermo 02:30): you board in the evening.

- Besides the fastest journey, each capital can get two alternatives: **fewest changes** and
  **fewest hotel nights**. They are shown only when they really save a change or a night and are at most
  `alternative_max_extra_hours` (12 h) slower. The router keeps every journey that is not beaten on all
  of arrival time, changes and hotel nights, and picks the alternatives from those.

All of these settings are in `places.yaml` → `settings`.

## CO2 estimates

Each journey on the map shows a rough CO₂ figure and compares it with flying, e.g.
*"CO₂ about 100 kg – roughly 60 % less than flying (about 260 kg)"*. It is meant to inform, not to
account: the numbers are rounded (kg to 5 or 10, percentages to 5 %). On the map, *How?* opens a short
version of this explanation under the CO₂ line.

**Source** (D-51). [Klimatsmart semester](https://klimatsmartsemester.se/sa-har-vi-raknat), Chalmers
(Jörgen Larsson), method report v5.1, factors for 2026 – one documented set for every mode, in g CO₂e per
person-km. The values are in `places.yaml` → `settings` → `co2`.

| Mode | g CO₂e per person-km | Their category |
|---|---|---|
| Electric train | 19 | El Europa (European electricity mix) |
| Electric train within FI, SE, NO | 4 | El Norden (Nordic electricity mix) |
| Bus | 30 | Diesel coach (29–32) |
| Ferry | 186 | Standard value; emissions shared between passengers and freight by revenue |
| Flight | 117 | Scheduled, economy, standard fuel, incl. high-altitude effects (×1.5) and fuel production |

**Method.**
- Journey: for each train, bus or ferry leg, the factor × the straight-line distance between the two
  places × 1.2 (tracks, roads and sea routes are longer than the straight line). A train leg between two
  places in Finland, Sweden or Norway uses the Nordic figure.
- Flight: a direct flight between the same two cities, straight-line distance (their factor is per
  great-circle km).
- Places with no flights at all (Kyiv – Ukrainian airspace is closed) get `no_flights: true` and show the
  journey's figure without a comparison.

**What it means.** Trains weigh little; **ferries weigh a lot** – per kilometre more than flying. From
Helsinki, the overnight ferry is often most of a journey's total, and Helsinki → Stockholm by ferry shows
*more* than flying. Long journeys still save 40–65 %. Ferry figures vary hugely between sources (the UK
government's 19 g is an average for foot passengers on short crossings); we use Chalmers' higher figure on
purpose, so that the map does not greenwash.

**Rough spots.** One European train figure for all electric lines (France and Switzerland are cleaner,
Poland dirtier); diesel lines (96 g) are not told apart; a cabin on a night train takes more space than a
seat; getting to and from airports and stations is left out on both sides.

To update the factors, read the new table on the Klimatsmart semester page and change the numbers in
`places.yaml` (yearly check, DATA-12).

## Visitor counts

The maps count page views with [GoatCounter](https://www.goatcounter.com) (IDEA-15, D-56):
dashboard at https://maatapitkin.goatcounter.com – views per map (`/maatapitkin/` is Helsinki,
`/maatapitkin/stockholm.html` …), where visitors came from (Facebook, the blog) and countries.
No cookies and no personal data, so no cookie banner. The page sends the request itself – the same
one GoatCounter's `count.js` would – so no outside script runs on the map. It counts only on github.io,
not in local files, automated browsers (the weekly page check) or when the browser asks not to be
tracked (Do Not Track, Global Privacy Control). The address is `settings.goatcounter` in
places.yaml; remove it to switch counting off.

It also counts which controls are used (D-72): a GoatCounter event per control, such as `ui-day-fri`,
`ui-stop-apply` or `ui-bahn-link`, at most once per page view and only the control's name – never what was
typed or chosen. They show in the dashboard as paths starting `ui-`; the list of names is in `usageCounts()` in
src/map_template.html.

## DB station numbers

Each place in `places.yaml` can have `db:`, its station number in Deutsche Bahn's planner (EVA), so that
a journey can link to a ready search on bahn.de (IDEA-14). For cities with several stations it is DB's
city-wide number (PARIS 8796001, LONDON 7096001), as the map shows cities, not stations (D-45).

The numbers come from Trainline's open station list,
[trainline-eu/stations](https://github.com/trainline-eu/stations) (Open Database License, ODbL),
downloaded to `.cache/` when needed. Places it does not cover were looked up by hand in bahn.de's own
station search. Places with no `db:` (ferry ports, islands, North Africa, Albania, Sarajevo, Andorra,
San Marino) get no bahn.de link; `db: 0` keeps a place without one.

## Trip planner

`trip.html` plans a whole trip – a start, stops with a number of nights, an end – on the same network
and router as the maps (`Router.trip` in src/router.js), entirely in the visitor's browser: nothing they
type leaves it. It is one page in seven languages (English, Finnish, Swedish, Danish, German, French,
Italian; D-79), with a short *How to use* section.

**Entering a trip.** Type one sentence – *From Stockholm to Vienna, Trieste and Rome and back*, also with
nights, *via*, a date and *without night trains* (*From Helsinki: 2 nights in Berlin, Prague 3, Vienna and
back on 3 May*) – or add cities one by one, or click dots on the map (hovering a dot
shows its name and its nearby towns). A nearby town (Versailles, Pisa …) is replaced by its place on the
map, and the page says so. Each stop can have its own number of nights and leaving time. Options: travel
date and start time, night trains, no ferries, faster buses (D-68), country of residence, traveller
(adult, youth, senior; D-77) and whether the separate tickets are bought early or late (D-85). The address
bar keeps the whole trip, so a trip can be shared as a link.

**Saving a trip** (D-86). *Save this trip*, beside *Add to calendar* and *Share*, keeps the trip under a
name in *My trips*, a list under the sentence box: a click opens and plans it again, × removes it. What is
kept is the name and the trip's link, in the browser's own storage (`localStorage`, key `mp-trip-saved`,
at most 30 trips) – nothing is sent anywhere, and the list is that browser's alone. The list's rules are in
`src/trip_saved.js`; the page reads, writes and draws.

**Combining saved trips** (D-90). A long journey is easier to plan in parts. With two or more trips saved,
each has a checkbox in *My trips*; *Combine the ticked trips* joins the ticked ones into one trip, the
lowest in the list first. Where two parts meet, the place becomes a stop of one night (two stops when one
part ends somewhere else than the next starts). The date and the options are the first part's; the other
parts' dates are not used. The trip is put into the list, not planned: check the nights, then *Plan the
trip*. The parts stay saved.

**The result.** A day-by-day list: each train, ferry and bus with its times, hotel nights on the way,
waits, a *Check on bahn.de* link per stretch of trains (as the maps), and under each stop and the
destination a folded *About …* with the city's text (see *City texts*; the page loads `wiki-<lang>.json`
only when it shows a trip, so the page itself stays small). Above it, the price:

- **Interrail pass or separate tickets.** Interrail Global Pass list prices (2nd class) and which pass and
  travel days the trip needs, plus the reservation fees a pass holder pays (data/fares.yaml `rules`, checked by hand 13.12.2026: the first
  matching rule by train name and countries wins – Eurostar, TGV, AVE, night-train berths …). Separate
  tickets are average prices per km by country from Greenpeace's 2025 Europe-wide fare survey (D-76),
  buses at 0.6 × the train price, a night on a ferry €60 per night on board. Trains outside Interrail
  (Morocco, private buses) are priced as separate tickets in both. Rough by design: the page says so.
- **The Plus Pass** (D-84): Interrail's beta pass of 2026 with most seat reservations included gets a row
  when it would save a reservation fee on the trip. In data/fares.yaml a rule's `plus: 0` means the
  reservation is included and `plus: 1` that it takes one of the pass's three credits (Eurostar, TGVs
  across a border …); the credits go to the reservations that save most, the rest are paid. Night-train
  berths and trains Interrail cannot reserve itself stay as they are.
- **Bought early or late** (D-85): the rates are the cheapest advance fares. With *Tickets bought: late*
  every separate ticket costs × 2 (`separate.late_factor`: the day before or on the day). Under the table
  the page says whether a pass or separate tickets win either way, or that it depends – with the
  break-even: how much dearer than the cheapest fares the tickets must be before a pass is the cheapest.
- **The cheapest route** (D-78): the trip is also worked out without trains that need a paid reservation
  (TGV, Frecciarossa, Eurostar, AVE …), with the fewest hotel nights, and both; a way at most a day slower
  than the fastest is suggested when it saves at least €20, counting €60 for each hotel night it adds.

**Data and build.** `src/make_trip.py` (run by `build.py`, so the weekly update publishes it with the maps)
puts the page together from `src/trip_template.html`, `router.js`, `fares.js`, `trip_parse.js` and `trip_saved.js`, the
place names (places.yaml aliases, names.yaml, nearby.yaml), data/fares.yaml with data/fares_rates.yaml and
the texts in data/i18n/trip/; the network itself comes from `router-data.js`, shared with the maps.
`trip.py` runs the same planner from the command line, for testing before a change reaches the page.

### The sentence reader

`src/trip_parse.js` turns the sentence into a start, stops with nights, an end and a date. It is a set of
fixed rules that runs in the browser: no AI, nothing sent anywhere (D-75). The result fills the list of
cities, and that list is what the trip is worked out from, so a mistake can be corrected there.

In the code `parse()` is four steps, each a function of its own (FIX-29): `tokenise` (the words become places,
numbers and other words; misspelt names in `fuzzyPlace`), `findRoles` (start, end, turning point, pass, stop),
`readNights` (which number of nights belongs to which place) and `assemble` (the trip and its notes);
`nightTrains` reads the yes or no to night trains. A new rule usually belongs in just one of them.

**How it works.**

1. The first date is found and taken out of the text.
2. Every word, or group of words, is compared with about 1,100 place names: the places on the maps, their
   names in the map languages, and nearby towns. Case and accents don't matter.
3. A word of at least four letters that matches nothing may be a typo: one wrong letter is accepted, two in
   words of seven letters or more. The page says so (*"Vianna" read as Vienna*).
4. The words around each place decide whether it is the start, a stop or the end; numbers near it, the nights.
5. What is missing gets a default: the first place is the start, a stop is one night, the trip ends where it
   began.

**Keywords** (English only; place names work in every map language):

| Meaning | Words |
|---|---|
| Start | *from, start, starting, leave, leaving, depart, departing, begin, beginning* before the first place |
| End | *back, return, returning, end, ending, finish, finishing, home*, then the place, with or without *to / in / at* |
| Round trip | *back, return, returning, round, home* anywhere |
| Turning point | *From X to Y via A, B and back*: Y comes last, after the *via* places. *From X to Y, A and B* is a plain list and keeps its order |
| One-way trip | *From X to Y*, also with *via A, B*, and no round-trip word |
| Passing through, 0 nights | *through X*, *change in X*. *Via X* is an ordinary stop with a night |
| Nights | *2 nights in X, X for 2 nights, X 2, overnight*; *2 nights in each / every* for all. Numbers as digits or *one* – *seven*; *days* count as nights |
| Night trains off | *no, without, avoid, avoiding, not, don't, skip, hate, dislike* before *night trains* or *sleepers*, also *don't like …*, *not by …* |
| Night trains on | *with, by, love, like* before them, or *ok, fine, allowed, welcome* after |
| Date | *3 May, May 3rd, 3.5., 2027-05-03*; without a year, the next such day |

**Weaknesses** (each tried on 24.12.2026):

- **Stops on the way back can move.** In a *via* sentence every stop is put before the turning point: *From
  Stockholm to Paris via Hamburg, and on the way back stop in Berlin* gives Hamburg, Berlin, Paris.
- **Ordinary words can be places.** *Nice* is always the city: *a nice trip* adds a stop there.
- **The start must come first.** *Visit Paris and Rome from Stockholm* starts in Paris.
- **It doesn't understand *not* or *or*.** *Not via Hamburg* adds Hamburg; *Paris or Rome* adds both.
- **Numbers are guessed.** *Paris, 2 adults* gives two nights in Paris, and *5/3* five nights. Weeks, number
  words above seven and *a couple of* are not understood.
- **Dates:** only the first one counts. *Tomorrow, next Friday* and *in May* are ignored.
- **Unknown places are easy to miss.** They are listed only when written with a capital letter: *Atlantis* is
  reported, *atlantis* silently left out. Countries are not known at all.
- **Only cities, nights, the date and night trains are read.** *Without ferries* or a time of day has no
  effect; use the options.

Tests: `tests/parse_cases.yaml` (sentence → expected trip), run by `tests/test_parse_cases.py` with the real
place names. When a sentence is misread, add it there first and then change the rule.

## City texts

Under each destination, and behind *About …* at a hotel night, the map shows two or three sentences
about the city (IDEA-22, D-61). They come from [Wikivoyage](https://www.wikivoyage.org) in the map's
language – the intro, plus the background section (*Understand*, *Hintergrund*, *Comprendre*, *Fakta om …*)
when the intro is a one-line teaser – or from Wikipedia where Wikivoyage has little or no article
(Danish has no Wikivoyage). Texts are cut at a sentence end near 420 characters.

**How.** `fetch_wiki.py` finds each place's Wikidata item – `wd:` in places.yaml if set by hand, else by
name, accepted only within 25 km of our coordinates (`data/wiki/wikidata.yaml`, with label, description and
distance to review) – and through it the article in each language. The weekly run refreshes texts not
checked for four weeks (about a quarter each week); a failure keeps last week's texts and never stops
the update. The build only reads `data/wiki/`; visitors' browsers never contact the wikis. The trip planner shows the
same texts under its stops, from `wiki-<lang>.json` beside trip.html. Wikimedia's
servers are not reachable from Claude's shells, so fetching runs only on GitHub
(Actions → *Fetch city texts* does one place by hand).

**Fixing a text.** A wrong city: put the right `wd:` on the place in places.yaml. A poor text:
`data/wiki/overrides.yaml`, e.g. `de: {Lisbon: {text: "…", url: "https://…"}}` – it wins over the
fetched one and is never overwritten.

**Licence and safety.** The texts are by Wikivoyage / Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); each carries its article link, shown
under the text, and `data/wiki/` is under that licence, not the repository's. They are third-party data:
the page sets them as plain text, never as HTML, and no workflow passes them to a shell (D-47).

## Dogs on trains

A page on the blog, not on this site: what it takes to bring a dog on trains in 26 countries and on 14
international trains – which trains take dogs, what counts as a small dog, what the ticket costs and where
to buy it (IDEA-39, D-92). `data/dogs.yaml` is the master copy; the page is made from it and pasted into
Blogger by hand. Nothing here runs by itself and nobody watches the railways' pages: the file is as good
as its last check, and each entry says when that was.

**Changing it.** Edit `data/dogs.yaml`; its first lines say how. What nobody has checked stays
`< to be checked >` – never a guess. Say in `status` what was read, and change the entry's `checked` date. Then:

```
python3 src/make_dogs.py                 # checks both files, then writes out/dogs-page.html
python3 -m unittest tests.test_dogs tests.test_dogs_stats
```

**In numbers.** The page ends with a part of its own, *In numbers* (IDEA-42, D-95): in how many countries a
small dog travels free, what a large dog's ticket costs, where a muzzle is required, how much is still to
be checked. It is made as the same part of the bicycles page is (see below, D-94): `data/dogs_coding.txt`
says what the sentences of dogs.yaml say as values, one per line, each with the exact words of the cell it
rests on, and `src/dogs_stats.py` checks the lines against the file and counts. "Small" means a dog in its
carrier, "large" a dog outside one. So a change to a cell needs a second look here too: `make_dogs.py`
refuses to make the page while a line of dogs_coding.txt, or a note under *How these numbers were made*,
quotes words that are no longer in the cell, and names the line. `python3 src/make_dogs.py --without-numbers`
makes the page without the part meanwhile; `python3 src/dogs_stats.py` writes the numbers to
`out/dogs-stats.json` and a text to read to `out/dogs-stats.md`.

**Into the blog.** In Blogger open the page, switch to *HTML view*, replace everything there with the
contents of `out/dogs-page.html` and publish from that view. The file is one long line of plain ASCII on
purpose: Blogger has turned line breaks in pasted HTML into blank space above tables. Going back to
*Compose view* has been reported to break links inside a page, so click one link in the contents box after
publishing. (Both reports are old – 2009 and 2015 – and were not tried on today's editor.)

**Links to the page** end in an entry's anchor: `…/p/<the page>.html#france`, `#nightjet`. The anchor is
made from the entry's key in dogs.yaml, so a renamed key breaks links that people have shared;
`tests/test_dogs.py` lists the anchors that are out there and fails when one goes missing.

**Sources and safety.** The rules are the railways' own, each entry linking the pages it rests on; the
starting point was [The Man in Seat 61](https://www.seat61.com/dogs-by-train.htm), credited on the page.
The texts are our own wording (CONTRIBUTING.md: no texts copied from other sites). They are still typed
from outside, so the page escapes every one of them and takes only `https://` links (tests, as D-47).

## Bicycles on trains

The same for bicycles (IDEA-40, D-93). `data/bikes.yaml` says, for 36 countries and 13 international trains,
which trains carry bicycles, what the bicycle ticket costs, whether a space must be reserved, the limits
(rush hours, size, weight), what holds for folding, packed and special bicycles, and where to buy. It
started from Seat61's guide and the European Cyclists' Federation's report *Cyclists Love Trains 2025*,
which rates long-distance trains only; each entry's `status` says what it rests on.

```
python3 src/make_bikes.py                # checks both files, then writes out/bikes-page.html
python3 -m unittest tests.test_bikes tests.test_bikes_stats
```

The page is made by the code of the dogs page (`src/make_dogs.py`), so what is said above about changing
the file, pasting into Blogger, anchors and safety holds here too.

**In numbers.** The page ends with a part of its own, *In numbers* (IDEA-41, D-94): in how many countries
which bicycles travel, what the ticket costs, where a space must be reserved, how much is still to be
checked. bikes.yaml is sentences, so nothing can be counted from it as it is: `data/bikes_coding.txt` says
what the sentences say as values, one per line, each with the exact words of the cell it rests on, and
`src/bikes_stats.py` checks the lines against the file and counts. What has no line counts as *not known*.

So a change to a cell needs a second look: read that entry's lines in bikes_coding.txt again. `make_bikes.py`
refuses to make the page while a line's words are not in its cell, and names the line; the first lines of
bikes_coding.txt say how to write one. The notes under *How these numbers were made* are held to their
entries in the same way (`READINGS` and `READINGS_REST_ON` in bikes_stats.py). Until then `python3 src/make_bikes.py --without-numbers` makes the page
without the part. `python3 src/bikes_stats.py` writes the numbers to `out/bikes-stats.json` and a text to read
to `out/bikes-stats.md`. Amounts in other currencies become euros at one day's reference rates (`RATES` in
bikes_stats.py): look at them when prices are read again.

## Licence

Copyright (C) 2023–2026 Matti Kinnunen and contributors. The project is free software under the
[GNU General Public License](LICENSE), version 3 or (at your option) any later version (D-82). It comes
without any warranty. Material from others keeps its own terms:

- `data/wiki/`: texts from Wikivoyage and Wikipedia, CC BY-SA 4.0 (see *City texts*).
- `data/basemap.geojson`: Natural Earth, public domain.
- DB station numbers (`db:` in `data/places.yaml`): from Trainline's station list, ODbL.
- Timetables looked up from Transitous or imported from the operators' GTFS feeds (`data/legs.yaml`,
  `data/us/`): the terms of those sources.

## Next steps

Open work is tracked in [BACKLOG.md](BACKLOG.md) (FIX, DATA and IDEA items), and the choices made
along the way in [DECISIONS.md](DECISIONS.md).

