# Maata pitkin – decision log

What we decided, why, and what follows from it. Newest decisions go at the end; the
table below is the index. When a decision is changed, don't rewrite the old entry:
add a new one and mark the old one **Superseded by D-xx**.

**Statuses:** Accepted · Superseded · Open (still to decide)

| # | Decision | Date | Status |
|---|---|---|---|
| D-01 | Keep a curated network of connections, fill in the trains automatically | 30.10.2026 | Accepted |
| D-02 | YAML data files are the single source of truth | 30.10.2026 | Accepted |
| D-03 | Transitous is the timetable source | 30.10.2026 | Accepted |
| D-04 | Build real journeys for a travel date, not sums of leg durations | 30.10.2026 | Accepted |
| D-05 | Realistic change times, longer at some stations | 30.10.2026 | Accepted |
| D-06 | A wait through the night is a hotel night | 30.10.2026 | Accepted (updated by D-42) |
| D-07 | Show alternatives only when they are worth it | 30.10.2026 | Accepted (updated 2–3.11.) |
| D-08 | A connection holds all its departures, not one train | 30.10.2026 | Accepted |
| D-09 | Add trains as `A -> B : train`; pairs.txt is the main input | 30.10.2026 | Accepted |
| D-10 | The checker reports; people decide what changes | 30.10.2026 | Accepted |
| D-11 | Guard against wrong places when names are looked up | 30–31.10.2026 | Accepted |
| D-12 | The interactive map is the main output | 30.10.2026 | Accepted |
| D-13 | Remove the Graphviz graph | 31.10.2026 | Accepted |
| D-14 | Git workflow: Claude commits on the Mac, Matti pushes | 30.10.2026 | Accepted (maintainer's own workflow; contributors: CONTRIBUTING.md) |
| D-15 | Which places count as capitals | 30.10.2026 | Accepted (updated 3.11.) |
| D-16 | Time zones in door-to-door times | 31.10.2026 | Accepted |
| D-17 | Trains that do not run every day | – | Superseded by D-24 |
| D-18 | The map fits itself to the data; labels never overlap | 31.10.2026 | Accepted |
| D-19 | Capitals are coloured by arrival day | 31.10.2026 | Accepted |
| D-20 | Zoom and pan on the map | 31.10.2026 | Accepted |
| D-21 | Show day boundaries and hotel nights on the selected journey | 31.10.2026 | Accepted |
| D-22 | A connection's departures on hover | 31.10.2026 | Accepted |
| D-23 | Search and filter the destinations | 31.10.2026 | Accepted |
| D-24 | Look trains up on sample days and record the days they run | 31.10.2026 | Accepted |
| D-25 | No ordinary travel at night (quiet hours 00:00–05:00) | 31.10.2026 | Accepted |
| D-26 | Journeys leave Helsinki with the evening train | 31.10.2026 | Accepted |
| D-27 | Journeys with or without night trains | 31.10.2026 | Accepted |
| D-28 | Several travel dates on the map | 31.10.2026 | Accepted |
| D-29 | Weekly automatic update, published on GitHub Pages | 31.10.2026 | Accepted (time changed by D-70) |
| D-30 | Shareable links to a journey | 31.10.2026 | Accepted |
| D-31 | Weekly lookup within a time budget, oldest first | 31.10.2026 | Accepted |
| D-32 | Morning or evening departure from Helsinki | 31.10.2026 | Accepted |
| D-33 | A "direct train" must really run from A to B | 31.10.2026 | Accepted |
| D-34 | Namesakes and impossible speeds when adding legs | 31.10.2026 | Accepted |
| D-35 | Every leg comes from a pairs.txt line | 1.11.2026 | Accepted |
| D-36 | More time for changes, with exceptions at small stations | 1.11.2026 | Accepted (which Eurostar has the check-in: D-91) |
| D-37 | Purpose: an encouraging map, not a journey planner | 1.11.2026 | Accepted |
| D-38 | An issue only when the lookup needs a person | 1.11.2026 | Accepted |
| D-39 | A hotel night lasts at least 8 hours | 1.11.2026 | Accepted |
| D-40 | Draft maps, parallel build, automatic tidy | 2.11.2026 | Accepted |
| D-41 | Rough CO₂ per journey, compared with flying | 3.11.2026 | Method accepted, factors **superseded by D-51** |
| D-42 | Waiting for weekly services instead of looping | 3.11.2026 | Accepted |
| D-43 | One map per origin | 1–3.11.2026 | Accepted |
| D-44 | Draw only the connections a map's journeys use | 2.11.2026 | Accepted |
| D-45 | City names, not station names | 2.11.2026 | Accepted |
| D-46 | Times by hand where Transitous has none, with a source | 2–3.11.2026 | Accepted |
| D-47 | Supply-chain hygiene and a safety net before commits | 1–2.11.2026 | Accepted |
| D-48 | A faster build and a smaller page | 2.11.2026 | Accepted |
| D-49 | One issue per week, not one per run | 3.11.2026 | Accepted |
| D-50 | Place names in each map's language | 3.11.2026 | Accepted |
| D-51 | CO₂ factors from Chalmers, ferries included | 3.11.2026 | Accepted |
| D-52 | Weekdays, not dates, and how long the timetables hold | 4.11.2026 | Accepted |
| D-53 | Each map's texts in its own language | 4.11.2026 | Accepted |
| D-54 | DB station numbers for places, from Trainline's open list | 4.11.2026 | Accepted |
| D-55 | "Check on bahn.de" link under each rail stretch | 4.11.2026 | Accepted |
| D-56 | Visitor counts with GoatCounter, sent by our own code | 9.11.2026 | Accepted |
| D-57 | Paris as the sixth map, in French | 11.11.2026 | Accepted |
| D-58 | Rome as the seventh map, in Italian | 11.11.2026 | Accepted |
| D-59 | Hamburg as the eighth map, in German | 12.11.2026 | Accepted |
| D-60 | Four small usability features: hours slider, calendar file, continue link, problem report | 12.11.2026 | Accepted |
| D-61 | City texts from Wikivoyage / Wikipedia, fetched on GitHub, stored in the repo | 13.11.2026 | Accepted |
| D-62 | The router in the browser for own settings, checked against the build | 14.11.2026 | Accepted |
| D-63 | Sailings longer than a day, and a time zone per place | 17.11.2026 | Accepted |
| D-64 | Nearby towns as a list, not as places on the map | 17.11.2026 | Accepted |
| D-65 | Build and check each map in a job of its own | 17.11.2026 | Accepted |
| D-66 | Keep the network about its present size | 18.11.2026 | Accepted |
| D-67 | A USA map from Amtrak's and Greyhound's GTFS, as a network of its own | 19.11.2026 | Accepted (live 19.11.2026) |
| D-68 | Faster buses: an option, off by default | 20.11.2026 | Accepted |
| D-69 | A stopover on one journey, worked out in the browser | 25.11.2026 | Accepted |
| D-70 | Weekly run at 00:17 UTC, off the full hour | 30.11.2026 | Accepted |
| D-71 | A trip bar for the settings, filters by the map, the stopover beside the journey options | 2.12.2026 | Accepted |
| D-72 | Usage counts per control (GoatCounter events) | 4.12.2026 | Accepted |
| D-73 | A backup schedule for the weekly run | 7.12.2026 | Accepted |
| D-74 | The same journey on the other travel days, under the journey options | 8.12.2026 | Accepted |
| D-75 | A trip planner page beside the maps (amends D-37) | 11.12.2026 | Accepted |
| D-76 | Separate-ticket prices from Greenpeace's 2025 fare survey | 11.12.2026 | Accepted |
| D-77 | Youth and senior travellers in the trip planner; 1st class left out | 11.12.2026 | Accepted |
| D-78 | The cheapest route in the trip planner | 11.12.2026 | Accepted |
| D-79 | The trip planner in seven languages | 13.12.2026 | Accepted |
| D-80 | No "with a bike" option: Transitous' bike data is too patchy | 16.12.2026 | Accepted |
| D-81 | The timetable lookup skips holiday weeks | 17.12.2026 | Accepted |
| D-82 | The project's licence: GPL, version 3 or later | 24.12.2026 | Accepted |
| D-83 | Pull requests are checked automatically, without write access | 24.12.2026 | Accepted |
| D-84 | The Interrail Plus Pass in the ticket comparison | 27.12.2026 | Accepted |
| D-85 | Tickets bought early or late, and the break-even | 27.12.2026 | Accepted |
| D-86 | Saved trips in the visitor's own browser ("My trips") | 28.12.2026 | Accepted |
| D-87 | Places east of the maps' Europe ("far"), and Ankara - Tehran | 28.12.2026 | Accepted |
| D-88 | When the pass starts: the planner does not choose the day (journey out over two days, Helsinki - Stockholm) | 28.12.2026 | Accepted |
| D-89 | A short workflow for the trip planner alone | 28.12.2026 | Accepted |
| D-90 | Combining saved trips into one journey | 28.12.2026 | Accepted |
| D-91 | The Eurostar check-in only for trains to or from Great Britain | 29.12.2026 | Accepted |
| D-92 | Dog rules as data: data/dogs.yaml, and a blog page made from it | 29.12.2026 | Accepted |
| D-93 | Bicycle rules as data: data/bikes.yaml, its page made by the dogs page's code | 29.12.2026 | Accepted |
| D-94 | The bicycles page in numbers: values coded by hand, each with the words of its cell | 30.12.2026 | Accepted |
| D-95 | The dogs page in numbers: the same method, on the bicycles page's code | 30.12.2026 | Accepted |

---

## D-01 Keep a curated network of connections, fill in the trains automatically
**Date:** 30.10.2026 · **Status:** Accepted

**Context.** The first version (MaataPitkin v1.9, April 2023) was built by hand: pick sensible
connections, look up trains on bahn.de and others, draw them in Graphviz. It looked good but
could not be kept up to date. The alternative was to ask a journey planner for complete
Helsinki → capital journeys.

**Decision.** Keep the human part – which city-to-city connections make sense, which ferries,
where to stop overnight – and automate the rest: the trains and times for each connection,
and how they combine into journeys.

**Why.** Journey planners do not plan multi-day trips with hotel stops, often skip ferries, and
do not know the preference for direct, sensible routes. The hand-picked network is the
valuable part of the old work; the timetables are the part that goes stale.

**Consequences.** The network grows by adding lines to pairs.txt (D-09). Full journeys from a
planner can still be used to cross-check results.

## D-02 YAML data files are the single source of truth
**Date:** 30.10.2026 · **Status:** Accepted

**Decision.** `data/legs.yaml` holds every connection and its departures; `data/places.yaml`
holds every place (coordinates, country, capital flag, change time, aliases) and the routing
settings. Everything else – routes.md, the map, network.json – is generated from them.

**Why.** Text files are easy to read, edit by hand, review in git and fix. The 83 arrows of the
v1.9 graph were converted into legs.yaml as the starting data; the original .dot file is kept
in `data/` for reference.

## D-03 Transitous is the timetable source
**Date:** 30.10.2026 · **Status:** Accepted

**Context.** Options were bahn.de (its old API was shut down; the unofficial `db-vendo-client`
replaces it, rate-limited), operator websites, or Transitous – a free, community-run
European journey planner (MOTIS) with an open API.

**Decision.** Use Transitous for looking up and checking trains (`src/transitous.py`).

**Why.** Free, open, covers most of Europe in one API, no scraping.

**Consequences.**
- Transitous is blocked from Claude's sandbox, so every tool that talks to it runs in
  Terminal on Matti's Mac.
- It lacks some data: Spain–Portugal, Turkey, Greece and most ferries had no timetables in our
  checks, and Romania, Moldova and Croatia–Slovenia showed buses only. These connections get
  manually entered times (`A -> B : name HH:MM-HH:MM ferry`). `coverage_check.py` and
  `out/coverage.md` track what is covered.
- Be polite: requests are spaced out (`--pause`), and the tools identify themselves.

## D-04 Build real journeys for a travel date, not sums of leg durations
**Date:** 30.10.2026 · **Status:** Accepted

**Decision.** The router builds journeys for a real travel date (default: next Monday):
it waits for the next departure, respects the days a train runs (`runs`, `valid_from/to`),
and finds the earliest arrival with a shortest-path search on clock times (Dijkstra over
place + incoming train, so staying on the same train needs no change).

**Why.** The point is realistic, complete journeys with waits, changes and overnight stays –
"how long is each leg" is not enough.

## D-05 Realistic change times, longer at some stations
**Date:** 30.10.2026 · **Status:** Accepted

**Decision.** Default minimum change 10 min. Ferries need 30 min check-in, Eurostar 45 min.
Stations where you change between stations have their own, longer time: Paris 60, London 60,
Istanbul 60, Madrid 40. A station's time is a minimum (since 30.10.2026): a larger
`transfer=N` on the command line applies everywhere.

**Why.** Tight connections in the data must not produce journeys nobody could make.

## D-06 A wait through the night is a hotel night
**Date:** 30.10.2026 · **Status:** Accepted

**Decision.** A wait that runs through 03:00 (`night_point`, or `night=T` on the command line)
is a hotel night. After a hotel night nothing departs before 06:00. Nobody waits more than 2
nights in one place. Night trains and night ferries count as nights on board, not hotel
nights.

**See also** D-25 (quiet hours).

**Update 3.11.2026 (D-42).** The 2-night limit is now 6 (`max_stay_nights`), so weekly services can be
waited for; and a wait that ends by boarding a night train or ferry after midnight is not a hotel night.

**Why / history.** First set to 07:00; changed to 06:00 the same day because the 06:20 AVE
from Barcelona made Madrid and Lisbon unreachable – 06:00 is still a realistic start after a
hotel.

## D-07 Show alternatives only when they are worth it
**Date:** 30.10.2026 · **Status:** Accepted

**Decision.** Besides the fastest journey, each destination may get "fewest changes" and
"fewest hotel nights". The router keeps every journey not beaten on all three of arrival time,
changes and hotel nights (a Pareto search), and shows an alternative only if it really saves a
change or a night and is at most 12 h slower (`alternative_max_extra_hours`).

**Why.** The first version picked alternatives that saved one change by waiting a whole day
(e.g. all day in Stockholm for the night train). The 12 h limit removes those.

**Update 2.11.2026 (FIX-10).** The option cards show "leave … · arrive …" above the door-to-door
time. Door-to-door counts from each option's own departure, so an option that sleeps at home and
leaves next morning looked faster than the fastest one (Berlin → Rome: 17 h 05 vs 25 h 03, though
it arrives 5 h later). **Update 3.11.2026 (D-42):** an alternative that passes the same place twice
(riding a night train back and forth to avoid a hotel) is skipped; the next best one is shown.

## D-08 A connection holds all its departures, not one train
**Date:** 30.10.2026 · **Status:** Accepted

**Context.** After the timetable update, journeys to Bern, Rome and Brussels got a day longer:
with one train per connection, a few minutes' shift broke the change (arrive Basel 08:21, the
only Bern train 08:30).

**Decision.** One legs.yaml entry can hold a list of departures (`times: [...]`) or a pattern
(`every: 30, first, last, duration`). `A -> B : *` fills it with all direct trains of the day.

**Why.** Frequent routes (Eurostar, Öresundståg, Swiss IC) should be typed once and give the
router real choice.

## D-09 Add trains as `A -> B : train`; pairs.txt is the main input
**Date:** 30.10.2026 · **Status:** Accepted

**Decision.** `add_leg.py` takes `A -> B : X2 523`, `A -> B : *`, `A -> B : EST*` or
`A -> B : name HH:MM-HH:MM ferry`, looks the train up in Transitous and writes legs.yaml.
`--file pairs.txt` processes a whole list and ends with a summary; `--new` skips lines already
in the data; rerunning updates entries in place and keeps names given by hand (entries remember
their request, `query: "*"`).

**Why.** Editing legs.yaml by hand was tedious; a list of city pairs is how the network is
actually thought about.

**Consequences.** `*` takes only direct trains and skips buses unless the line says `bus`.
Removing a line from pairs.txt does not remove its trains – delete the entry in legs.yaml.

## D-10 The checker reports; people decide what changes
**Date:** 30.10.2026 · **Status:** Accepted

**Decision.** `check_timetables.py` compares legs with Transitous and writes a report; it never
edits the data. Updates are applied after review (48 legs updated on 30.10.2026, each marked
`checked:`). Trains are matched by number (EN345 = "EN 000345", NJ471 = 40471), metro and walks
at the ends are ignored, and local clock times are compared.

**Why.** The first run reported 53 of 77 trains as "different service" because of naming
differences. Automatic edits would have spread those errors into the data.

## D-11 Guard against wrong places when names are looked up
**Date:** 30–31.10.2026 · **Status:** Accepted

**Context.** Typos in pairs.txt created duplicate and wrong places (Tallin, Warsw, "Osko" in
Poland, ": Nice"). Later, correctly spelt names were matched to the wrong place: Porto → Porto
Alegre, Genoa → Canada, Tirana → a street in Sofia.

**Decision.**
- places.yaml lists aliases (Vienna: [Wien], Munich: [München], Prague: [Praha] …).
- A misspelt known city is matched to it (Tallin → Tallinn); `--file` lists every guess,
  interactive use asks first.
- A new place is accepted only if the station name resembles what was typed, it lies in
  Europe or around the Mediterranean (lat 27–72, lon −32–45), and a station in the town of
  that name is preferred.
- Malformed lines get an error instead of a guess.

**Consequences.** Always read the "Names I guessed" and "New places" parts of the summary.
Wrong places are fixed by hand in places.yaml (seven were on 31.10.2026).

## D-12 The interactive map is the main output
**Date:** 30.10.2026 · **Status:** Accepted

**Decision.** `out/map.html` is a single self-contained page: country outlines from Natural
Earth, no map tiles (the published page may not load external images). The left list shows
arrivals to capitals; every capital and city on the map shows its journey on hover and opens
the itinerary on click, with tabs for alternatives. It is also published as the "Maata pitkin"
page in claude.ai.

**Why.** Easier to explore and share than a static graph; works offline.

## D-13 Remove the Graphviz graph
**Date:** 31.10.2026 · **Status:** Accepted

**Decision.** `build.py` no longer generates the day-by-day .dot/.svg/.png graph.

**Why.** With 1,500 departures it became too cluttered to be of practical use; the map and
routes.md replace it. Graphviz is no longer needed.

## D-14 Git workflow: Claude commits on the Mac, Matti pushes
**Date:** 30.10.2026 · **Status:** Accepted – how the maintainer works, not a rule for contributors, who send pull requests
(CONTRIBUTING.md, D-83)

**Decision.** The repository is github.com/matti-mane-kinnunen/maatapitkin. The working copy
is ~/Code/maatapitkin; Claude works and commits there through the linked folder, Matti reviews
and pushes from Terminal (`git push --follow-tags`). Versions are tagged (v0.1 on 31.10.2026).

**Why.** Claude's environment has no GitHub login; Matti's Mac does. Data changes from Matti's
own runs are committed only after he has looked at them.

## D-15 Which places count as capitals
**Date:** 30.10.2026 · **Status:** Accepted

**Decision.** `capital: true` in places.yaml. Taken over from v1.9 with small changes: Amsterdam
is the capital of the Netherlands (The Hague is kept as seat of government, not a capital);
Belfast and the Vatican are included. Capitals with no connections yet are listed under
`not_yet_covered` and shown dashed on the map; when a connection is added they move over
automatically.

**Update 3.11.2026 (Facebook feedback).** All four UK nations count: Edinburgh (Scotland) and
Cardiff (Wales) are capitals like Belfast (Northern Ireland), each with `note: capital of …`.

## D-16 Time zones in door-to-door times
**Date:** 31.10.2026 · **Status:** Accepted

**Decision.** All clock times stay local, as on tickets and timetables. Door-to-door times and
the journey times in the departures box are corrected for time zones (each place gets its
country's zone, Central European Time unless listed; summer time is handled). The arrivals
list is sorted by the real arrival moment.

**Effect.** Stockholm 12 h 55 → 13 h 55, London and Lisbon +2 h, Ankara −1 h; the Turku–
Stockholm night ferry takes 10 h 35, not 9 h 35. The routing itself was already right:
connections compare times at the same place, in that place's zone.

## D-17 Trains that do not run every day
**Status:** Superseded by D-24

`add_leg.py` looks trains up on one travel date and stores them as if they ran daily. Seasonal
trains (Snälltåget) and weekday-only services can be wrong. Options: query several dates and
derive `runs:`, or keep adding `runs:` / `valid_from/to` by hand.

## D-18 The map fits itself to the data; labels never overlap
**Date:** 31.10.2026 · **Status:** Accepted

**Context.** With the network grown to 113 places, Casablanca and Marrakech fell outside the
fixed map area, and labels ran into each other (Pristina/Sofia, Strasbourg/Offenburg,
Vienna/Bratislava).

**Decision.**
- The map area is fitted to all places in the data plus a margin (wider on the east for
  labels). Capitals without connections are included if they lie within 4° of the network;
  farther ones (Reykjavik) do not stretch the map and stay in the "not covered" list. The
  country outlines (`data/basemap.geojson`) now cover lat 25–72, lon −32–50.
- Each label tries up to eight spots around its marker and takes the first that overlaps no
  other label or marker. Helsinki and the capitals always get a label (earliest arrivals
  first); capitals without connections only where there is room; other cities only along the
  selected route and while hovered.
- Click targets of places that sit almost on top of each other are moved just beside the
  marker so every place stays clickable.

**Why.** The map should stay readable as pairs.txt grows, without hand-tuning positions.

## D-19 Capitals are coloured by arrival day
**Date:** 31.10.2026 · **Status:** Accepted

**Decision.** Each reached capital's marker is coloured by the day it is reached (day 1 =
the travel date), like the day clusters of the original graph. Arrival day is ordered, so it
uses one hue, light to dark (blue, so it does not clash with the orange route highlight);
days 6 and later share the darkest step. Dark mode has its own steps, with later days
brighter. Both ramps were checked with the dataviz validator (monotone lightness, visible
steps, contrast with the map). The day is also written out – in the legend with its date,
in the arrivals list and in the tooltip – so the colour is never the only cue.

**Why.** Shows at a glance how far you get in one, two or three days.

## D-20 Zoom and pan on the map
**Date:** 31.10.2026 · **Status:** Accepted

**Decision.** The map zooms (mouse wheel or trackpad pinch around the pointer, double-click,
+ / − buttons, up to 8×) and pans by dragging; "Fit" shows the whole map again. On a phone,
pinch zooms; one finger pans once zoomed in, and at full view it scrolls the page as before.
Labels, markers and lines keep their size on screen, so zooming in spreads crowded areas
out; labels are laid out again for the visible part, and from 2× the other cities get labels
where there is room. A drag that starts on a city pans – it never opens an itinerary.

**Why.** Central Europe and Italy were too dense to read at one scale. Zooming the drawing
itself (no map tiles) keeps the page self-contained and sharp at any zoom.

## D-21 Show day boundaries and hotel nights on the selected journey
**Date:** 31.10.2026 · **Status:** Accepted

**Decision.** On the selected journey, a numbered badge marks where each new day begins: on
the line where midnight passes on board (night train or ferry), or under the station if it
passes while waiting there. A bed badge marks each hotel night. Badges on a line slide along
it to stay clear of other badges; labels move out of the way of badges. Hovering a badge
explains it ("Day 3 begins on the night train Hamburg → Basel"). The itinerary below the map
is split into the same days with headings ("Day 2 · Tue 3.11.").

**Why.** The journey reads as daily stages, like the day clusters of the original graph, and
shows at a glance where the nights are spent.

## D-22 A connection's departures on hover
**Date:** 31.10.2026 · **Status:** Accepted

**Decision.** Hovering a line between two places (tapping it on a phone) shows its trains:
per service the number of departures, how often it runs (rounded, e.g. "every 30 min"), the
typical journey time, the departure times (shortened when there are many), "+1" for arrival
the next day, and when the timetable was last checked. Where lines lie on top of each other,
the box lists all of them (at most three) and all of them are highlighted. An invisible
12 px strip along each line makes thin lines easy to hit; places and labels stay on top, so
a click on a place still opens its itinerary.

**Why.** The map should show not only the fastest journey but what each connection offers –
the information that is in legs.yaml.

## D-23 Search and filter the destinations
**Date:** 31.10.2026 · **Status:** Accepted

**Decision.** Above the arrivals list: a search box (any place, also by alias – "Wien" finds
Vienna – ignoring accents; `/` focuses it, Enter opens the first match, Esc clears), "Arrive
by" day buttons, "No hotel nights" and "Include other cities". The list is capitals only by
default; a search also lists other cities, and places without a journey with the reason
("trains leave from here, none arrive"). "No hotel nights" also accepts a destination whose
fewest-hotel-nights alternative has none, and clicking it opens that alternative. Places
that do not pass the filters fade on the map. Filter settings are remembered per browser
(localStorage); nothing is shared or stored elsewhere.

**Why.** With 35 capitals and 70 other places the list and map needed a quick way to answer
"what can I reach in three days without a hotel?" and "is Gothenburg in the data?".

**Consequence noticed.** Göteborg has trains out but none in (`Stockholm -> Göteborg : *`
found nothing); the search now makes such gaps visible.

## D-24 Look trains up on sample days and record the days they run
**Date:** 31.10.2026 · **Status:** Accepted (settles D-17)

**Decision.** `add_leg.py` looks every line up on sample days of one week – Tuesday
(standing for Mon–Fri), Saturday and Sunday by default; `--days tue,fri,sat,sun` adds Friday
(Tuesday then stands for Mon–Thu); `--date` picks the week (default: next week). A train
found on every sample day is stored as daily; otherwise the entry gets `runs`
(`mon-fri`, `sat`, `mon-fri,sat` …). One request can therefore become several legs.yaml
entries (daily / Mon–Fri / Sat …); a rerun replaces all of them and keeps a name given by
hand. A train that runs at different times on different days gets one entry per time.
`check_timetables.py` checks each leg on a day it runs.

**Why.** Journeys should differ by travel date for real; until now every train was assumed
to run daily.

**Limits.** Fridays and Mondays are assumed to be like Tuesday unless Friday is sampled;
holidays and seasons are not detected (a second run with a `--date` in another season
would be needed). Mind the timetable change in mid-December when choosing `--date`.
A full pairs.txt run makes about three times as many requests.

## D-25 No ordinary travel at night (quiet hours 00:00–05:00)
**Date:** 31.10.2026 · **Status:** Accepted (extends D-06)

**Context.** With the run-day data, the router found journeys that rode ordinary trains in
the middle of the night (Malmö 23:53 → a 02:35 local train → Copenhagen 03:10 → wait until
06:22) without counting a hotel night, because the Copenhagen wait started after 03:00.

**Decision.** Between 00:00 and 05:00 (`quiet_hours` in places.yaml) only night trains and
night ferries may depart. A wait that touches the quiet hours before an ordinary train is a
hotel night, even if it does not pass 03:00. The map's hotel badges come from the router's
own count, so they always match.

**Why.** Nobody plans a trip through stations at night; the map must not suggest it.

## D-26 Journeys leave Helsinki with the evening train
**Date:** 31.10.2026 · **Status:** Accepted

**Context.** Once the data had all Helsinki–Turku trains, journeys started with the first
train of the day (05:26) and the day ferry, which made door-to-door times look longer and
did not match how the trip is actually planned.

**Decision.** Journeys leave Helsinki from 17:00 (`start_time` in places.yaml), i.e. with the
evening train and the night ferry, as in the original v1.9 graph. `build.py start=HH:MM`
chooses another start time.

## D-27 Journeys with or without night trains
**Date:** 31.10.2026 · **Status:** Accepted

**Context.** Not everyone wants to sleep on a train: they can be noisy, private space is
limited and the beds are short.

**Decision.** `build.py` computes every journey twice – with night trains, and without night
trains and night buses. Night ferries are always allowed (a cabin is close to a hotel room,
and Helsinki–Stockholm depends on it). The map has a switch "Night trains: allowed / avoid";
fastest, fewest changes and fewest hotel nights work in both modes, together with the
filters. Destinations that need a night train are faded and listed as "Not reachable without
night trains"; routes.md has a "Without night trains" table comparing the two.
A departure now counts as a night service on its own (runs through 01:00–05:00 and takes at
least 3 h), so a night train inside a `*` list of day trains is recognised too.

**Consequences.** On 31.10.2026, without night trains: most capitals the same or a few hours
later with a hotel night (Paris +30 min via Köln, Rome +5 h 50 via Hamburg); Bratislava,
Ljubljana and Tirana +24 h; Bern, Valletta, Bucharest, Chișinău, Sofia and Ankara not
reachable – their key links (Hamburg–Basel, Rome–Sicily, Budapest–Bucharest) exist only as
night trains in the data. Adding day trains to pairs.txt fixes that.

## D-28 Several travel dates on the map
**Date:** 31.10.2026 · **Status:** Accepted

**Decision.** `build.py` computes the journeys for several departure days – by default the
travel date and the Friday, Saturday and Sunday after it; `dates=…` or `travel_dates` in
places.yaml choose others – each with and without night trains. The map has a "Leave"
selector next to the night-train switch; the list, map, legend dates, itineraries and
filters follow it, and the choice is remembered per browser.

**Why.** With run days in the data (D-24), journeys really differ by departure day
(e.g. Paris 41 h on Tuesday, 45 h leaving on Saturday).

**Consequences.** The map page grows with each date (about 1 MB per date with both modes);
four dates give about 4 MB.

## D-29 Weekly automatic update, published on GitHub Pages
**Date:** 31.10.2026 · **Status:** Accepted

**Context.** The map is embedded in Matti's blog; copying it by hand after every timetable
change is tedious and easy to forget.

**Decision.**
- A GitHub Actions workflow (`.github/workflows/update-map.yml`) runs every Monday at 01:00
  UTC (03:00 Finnish winter time): it looks up next week's trains for every line in
  pairs.txt (Tue, Fri, Sat, Sun), builds the map for those four days, checks it, commits the
  timetable data and publishes the map on GitHub Pages
  (https://matti-mane-kinnunen.github.io/maatapitkin/). The blog embeds that page.
- It also runs when pairs.txt changes (only the new lines are looked up, so new connections
  appear within minutes) and by hand ("Run workflow", with options to refresh everything or
  to publish despite a failed check).
- `check_build.py` holds the update back – the old map stays online – if departures drop by
  more than 15 %, fewer capitals are reached, or warnings grow; the workflow then opens an
  issue (GitHub e-mails it).
- Generated map files are not committed any more (they would grow the repository by ~10 MB
  a week); only the data, routes.md and a small summary.json are.

**Update 30.11.2026 (D-70).** The schedule is now 00:17 UTC (02:17 Finnish winter time).

**Why GitHub Actions.** It reaches Transitous (Claude's environments cannot), does not
depend on the Mac being awake, and every update is a reviewable, revertible commit.

**Consequences.** Pull before editing locally (`git pull`), since the workflow commits too.
A full lookup takes a few hours; the job limit is six hours – if the network grows past
that, drop Friday from the sample days or split the run.

---

## D-30 Shareable links to a journey
**Date:** 31.10.2026 · **Status:** Accepted

**Context.** Blog readers want to send each other a specific journey, e.g. "Lisbon, leaving
on Saturday, without night trains".

**Decision.** The address after `#` holds the whole view: destination, travel day, night-train
mode and journey option – `#lisbon/sat/no-night/fewestchanges`. Everything after the place is
optional. The map keeps the address up to date as you click, and a "Copy link" button copies
it (inside the blog's iframe it copies the map's own address; if the browser blocks the
clipboard, the link is shown for copying by hand). A link given in the address wins over the
filters remembered in the browser.

**Why a weekday, not a date.** The dates move every week; `sat` keeps working after each
update and still means "the Saturday shown on the map". A full date (`2026-12-12`) is
accepted too and falls back to the same weekday.

**Consequences.** Old `#lisbon` links still work. The blog's iframe can point straight at a
journey, e.g. `.../maatapitkin/#rome/fri`.

---

## D-31 Weekly lookup within a time budget, oldest first
**Date:** 31.10.2026 · **Status:** Accepted

**Context.** A full lookup takes hours and grows with pairs.txt; a GitHub job is killed
after six hours and then commits nothing.

**Decision.** `add_leg.py --file pairs.txt --oldest-first --budget 240` looks up new lines
first, then the ones checked longest ago (by the `checked:` date in legs.yaml), and starts no
new line after 240 minutes. Lines not reached keep their earlier data. The weekly and the
full manual runs use this; runs started by a pairs.txt change still look up only new lines.

**Why.** Timetables change little from week to week, so a leg checked two weeks ago is
nearly always right; a run that always finishes is worth more than one that is complete but
sometimes killed. Considered: dropping Friday from the sample days (loses data), or splitting
the run into parallel jobs (more requests at once to a free community service).

**Consequences.** The job summary says how many lines were left for next time. If that number
stays high week after week, raise the budget (up to ~300) or trim pairs.txt. After the big
timetable change in December, start one or two extra manual runs so every line is refreshed
quickly.

---

## D-32 Morning or evening departure from Helsinki
**Date:** 31.10.2026 · **Status:** Accepted

**Context.** Every journey starts from 17:00 (D-26). Some readers would rather leave in the
morning, and for some destinations a morning start arrives a day earlier.

**Decision.** The map has a "From: morning / evening" switch (and `morning` in links). The
morning journeys allow leaving from 06:00 and give, for each place, the earliest arrival on
the latest departure that still makes it – no one is sent off at 06:26 to wait all day for
the same evening ferry. Where leaving in the morning doesn't arrive sooner, the evening
journey is shown and says so. Times are set with `build.py starts=06:00,17:00` or
`start_times` in places.yaml; the default start (17:00) stays the main one in routes.md,
summary.json and the weekly check.

**Why.** "Earliest arrival" alone picks the first train of the day even when it gains
nothing. The latest departure is found by moving the start later as long as the arrival
stays the same – a few extra searches per place rather than one per Helsinki departure.

**Consequences.** The build takes about 30 s instead of 5 s. Unchanged journeys are stored
as references, so the page stays about the same size. With today's data, only Tallinn, Riga
and Vilnius gain from a morning start; a morning Helsinki → Turku train (for the 08:45 day
ferry to Stockholm) is the obvious missing piece.

**Update 1.11.2026 (IDEA-02).** The morning option starts at 05:00 instead of 06:00 (`start_times` in places.yaml), so IC 941 Helsinki 05:26 → Turku 07:39 reaches the 08:45 Viking day ferry: Stockholm the same evening (18:55) and most of western Europe 2–14 h sooner. The latest-departure rule keeps everyone else on later trains.

---

## D-33 A "direct train" must really run from A to B
**Date:** 31.10.2026 · **Status:** Accepted

**Context.** Before deciding whether an answer is one direct train, the lookup drops walks and
city transport at both ends – and buses counted as city transport. So "AVE Madrid → Málaga,
then a bus to Algeciras" was stored as an AVE Madrid → Algeciras arriving at Málaga's time,
and the same mechanism produced the Tarifa trains, Helsinki → Tampere in 3 minutes, Madrid →
Santiago by Madrid commuter train and about 100 other impossible departures.

**Decision.**
- A train counts for A → B only if its first stop is near A and its last stop near B: within
  40 % of the A–B distance, at least 8 and at most 25 km (Istanbul Halkalı is 22 km out;
  Malmö → Copenhagen is 28 km in all). Applies to `*` lookups, single trains and
  check_timetables.py.
- The lookup says which answers it left out and where they really end
  ("Not counted … Málaga María Zambrano (3×)").
- When a `*` lookup gets answers from Transitous but none is a real direct train, the old
  entries for that line are removed (they were wrong, or the train is gone). If Transitous
  gives no answers at all, the old entries are kept.

**Why.** The stations' coordinates are in every answer, so this check is exact where a speed
or name rule would only guess.

**Consequences.** The next full lookup replaces the wrong departures. Lines that only ever
had wrong data get removed; the job summary lists them. Madrid → Algeciras should keep the
real Alvia 08:30–13:59; if it doesn't, give it by hand in pairs.txt.

---

## D-34 Namesakes and impossible speeds when adding legs
**Date:** 31.10.2026 · **Status:** Accepted

**Context.** "Bucharest -> Ruse" put Ruse at Ruše in Slovenia (the same letters without
accents): wrong map position and wrong time zone. Nothing warned about it.

**Decision.**
- A new place is looked up with the other end of the leg in mind: of namesakes, the one
  nearest to it wins (Ruse, Bulgaria, 65 km from Bucharest).
- When namesakes are far apart, the summary says which one was taken and where the others
  are ("Names I guessed").
- A leg that would need more than 300 km/h in a straight line (time zones corrected) is
  flagged in the summary as "Impossibly fast" – usually a wrong place.
- Data: Ruše → Ruse (BG, main station 43.821, 25.955) for the Bucharest – Ruse – Sofia legs
  (1095 10:46–13:40, IC 463 14:25–20:41, checked against BDŽ and Seat61).

**Consequences.** Lines whose both places are new still have nothing to compare with; the
summary warning is the safety net there.

---

## D-35 Every leg comes from a pairs.txt line
**Date:** 1.11.2026 · **Status:** Accepted

**Context.** 256 of 564 entries in legs.yaml had no pairs.txt line: 66 `*` lines and 18
own-time lines added with add_leg.py, and 78 single trains from the original v1.9 graph
(2023 times). The weekly run only refreshes pairs.txt lines, so these silently went stale.

**Decision.**
- pairs.txt is the list of everything: the add_leg.py lines were copied in, the original
  graph's pairs got `*` lines, and its connections stored as one leg ("ICE 228 + RE1") and
  ferries got own-time lines. Rome → Vatican (metro, no timetable) stays only in legs.yaml.
- `tidy_legs.py` lists entries no line looks after and, with `--apply`, removes old single
  trains that a `*` line covers (same time and days), that have moved (the `*` line has the
  pair's current trains, none at that time), or that have expired. 21 removed now; 8 changed
  arrivals in the comparison, all from TGV 6077 Paris – Marseille, which now leaves at 14:10
  and not on Sundays.
- "Partial" trains (the `*` line has them, but not on every day they claim, e.g. NJ 471 not
  on Sunday) are kept until checked by hand: removing them made 28 arrivals later, and a
  missing day can be a gap in Transitous rather than a real change.
- When add_leg.py replaces an entry, a hand-written note is kept. Service names must not
  contain the words ferry, bus, train or night (they are read as flags): "Croatia Ferry 53"
  became "Croatia Ferries 53".

**Consequences.** After the next lookup has added the 39 new `*` lines, run
`python3 tidy_legs.py --apply` again to drop the old trains they cover. pairs.txt now has
about 190 lines; the weekly time budget (D-31) spreads the lookups over more than one week
if needed.

---

## D-36 More time for changes, with exceptions at small stations
**Date:** 1.11.2026 · **Status:** Accepted

**Context.** Matti wants journeys with comfortable margins: 10 min changes and 30 min ferry
check-in were tight, and Eurostar's passport control is unpredictable.

**Decision.**
- Settings: change 20 min (was 10), ferry check-in 45 min (was 30; includes getting from the
  station to the port), Eurostar 60 min (was 45), a wait past 01:00 is a hotel night (was
  03:00). No departure before 06:00 after a hotel night (unchanged).
- A station's own `min_transfer` now wins in both directions (before it could only lengthen):
  longer where you change station (Paris, London, Madrid, Istanbul), shorter at small border
  stations whose connections are planned and often on the same platform: Valga, Riga,
  Mockava, Abrantes 10 min. Rome's 15 min was dropped (20 applies).
- A port may have its own `ferry_checkin`: Villa San Giovanni 30 min (the foot-passenger
  boats leave next to the station). Bari stays 45 (the port is a few km away).

**Consequences.** No destination is lost; 141 of 962 arrivals are later. Tirana and Durrës
are a day later (the Bari ferry 30 min after the train), Messina 19 h later and Florence
later (NJ 471 – Milan at Basel was a 12 min change). `build.py transfer=N` now sets the
normal change time but not at stations with their own.

---

## D-37 Purpose: an encouraging map, not a journey planner
**Date:** 1.11.2026 · **Status:** Accepted

**Context.** Growing the network from published route lists (e.g. Interrail's AVE routes)
raised the question of how big pairs.txt and the map should get, and whether to go
"every city to every city".

**Decision.** The map's purpose is to help people wondering how to plan an Interrail trip
get over the first fear that train travel is difficult and slow. It is not a journey planner
(that would be re-implementing Transitous or bahn.de). Choices follow from that:
- pairs.txt is a curated backbone of good trains, not complete coverage.
- Journeys are realistic, with comfortable margins (D-36), not optimal to the minute.
- The map must stay readable and light enough for a phone and a blog iframe.
- `routes_to_pairs.py` turns route lists into pairs.txt lines: neighbouring stops plus the
  whole way (so through trains count as one train), one direction unless `--both`, and it
  only prints suggestions unless `--append`.

**Limits to keep in mind.** About 47 s of lookup per `*` line: up to ~300 lines are refreshed
every week, ~600 within two weeks; Transitous is a free community service, so stay below
roughly 500–600 lines. The page (3.9 MB at 127 places) should stay under ~8 MB; beyond about
200 places, load each travel day's data on demand. A second origin (e.g. London) needs lines
in both directions and its own page; a few origins are fine, all-to-all is out of scope.

---

## D-38 An issue only when the lookup needs a person
**Date:** 1.11.2026 · **Status:** Accepted

**Context.** Transitous data is uneven (Spanish long-distance trains were missing as direct
trains; wrong stations slipped through before D-33). Reading the full lookup log every Monday
is too much to do reliably.

**Decision.** `lookup_report.py` reduces the log to what needs a person: lines that lost their
trains ("removed N old entries") or failed with an error, "Impossibly fast" legs, new places,
guessed names, and lines left for next time. The workflow opens a GitHub issue with that list
(GitHub emails it) and adds it to the job summary. A quiet week opens nothing. Lines that never
find direct trains and had nothing to lose are not reported. A held-back map still gets its
own issue (D-29), now naming the capitals and places it would lose.

**Why an issue.** It needs no extra secrets or services (the workflow's own GITHUB_TOKEN with
`issues: write`), it emails the owner, and it can be closed when handled – a small to-do list.
The report text comes from timetable data, so it is passed to `gh` as a file, never pasted
into the shell script.

---

## D-39 A hotel night lasts at least 8 hours
**Date:** 1.11.2026 · **Status:** Accepted

**Context.** Journeys sometimes arrived in the middle of the night and counted a short wait as
a hotel night, e.g. Köln 03:14 → 06:39 (3 h 25) on the way to Lisbon (FIX-07).

**Decision.** After a hotel night the next departure must be at least `min_hotel_stay` (8 h)
after arriving, as well as no earlier than `morning_departure` (06:00): arrive 01:00, leave 09:00
at the earliest; arrive 21:00, leave 06:00. Matti's rule: enough for at least a short sleep.

**Consequences.** No destination lost; 87 of 976 arrivals later (Helsinki map, 3.11.), the
largest in the no-night-train mode (Lisbon, Porto, Faro +1 day). With night trains the router
now prefers a night on board over a short hotel stop where one exists.

---

## D-40 Draft maps, parallel build, automatic tidy
**Date:** 2.11.2026 · **Status:** Accepted

**Context.** London and Berlin maps (IDEA-04) need many lines in the outward direction; gaps are
easier to see on a map than in pairs.txt. Five maps one after another would take 20+ minutes on
GitHub. And running tidy_legs.py by hand after each lookup was easy to forget.

**Decision.**
- An origin can be `draft: true` (London, Berlin): its link reads "London (draft)", the subtitle
  says connections may be missing, and a draft never holds the weekly update back.
- build.py builds the maps in parallel (one process per map, up to the number of cores; GitHub
  has 4); `jobs=N` overrides.
- The workflow runs `tidy_legs.py --apply` after every lookup (Matti: it needs no judgement);
  the issue lists what it removed. Only the removable groups are reported, so a quiet week
  still sends nothing.

**Consequences.** First drafts: London and Berlin reach 27 of 35 capitals; both miss the Nordic
and Baltic capitals and Bern, because many German, Baltic and Hamburg lines exist only one way.

## D-41 Rough CO₂ per journey, compared with flying
**Date:** 3.11.2026 · **Status:** Method accepted, factors superseded by D-51 (Chalmers instead of DESNZ)

**Context.** IDEA-07: showing the climate benefit supports the map's purpose (D-37) – getting people
over the step to travel by train. It must not pretend to a precision the data lacks.

**Decision.**
- Factors from the UK government's GHG conversion factors (DESNZ 2026, full set), kept in
  `places.yaml` → `settings.co2` with the rows they come from. Train: national rail; Eurostar:
  international rail; bus: coach; ferry: foot passenger; flight: short-haul economy *with* the non-CO₂
  effects (+70 %) – DESNZ counts all of Europe and North Africa as short-haul.
- Journey = Σ factor × straight-line leg distance × 1.2. Flight = direct, straight line + 8 %.
- Calculated in the build (`src/co2.py`), stored per journey (`co2`, `co2_flight`), shown as one line
  under the option cards with rounded kg and the saving to the nearest 5 %. A *How?* button opens a
  short explanation in place (factors filled in from `settings.co2`, link to the gov.uk source) –
  not a link to the repository, which means nothing to a map reader (Matti). Places with
  `no_flights: true` (Kyiv) show no comparison.

**Why.** DESNZ is open, documented and yearly, and needs no service at build time (no new moving
parts). EcoPassenger (UIC/IFEU) is more detailed – electricity mix per country – but has no open
interface; it stays a manual cross-check. One European train factor understates the saving on
electric lines and overstates it on diesel ones; the UK average is a fair middle.

**Consequences.** Typical saving shown: 55–65 % from Helsinki – modest, because the train route
zigzags and the train factor is conservative. Page +85 KB (3 %). Factors to refresh once a year
(DATA-12). The rough spots (cabins, long ferries, one rail factor) are listed in the README.

## D-42 Waiting for weekly services instead of looping
**Date:** 3.11.2026 · **Status:** Accepted

**Context.** Matti found Helsinki → Paris → London → Paris → Andorra (Sunday), a Copenhagen loop via
Berlin and London, and no Stockholm → Andorra at all. The Andorra sleeper runs on Saturdays only
(Transitous and bahn.de agree), and the router never waited more than 2 nights in one place, so it
killed time with round trips. Tunis (two sailings a week) was unreachable for the same reason, and its
Tuesday 02:30 sailing could never be used: waiting for it counted as a hotel night, and after a hotel
night nothing leaves before 06:00. "Fewest hotel nights" alternatives also rode night trains back and
forth (Frankfurt → Hamburg → Frankfurt) to avoid paying for a hotel.

**Decision.**
- `max_stay_nights: 6` – a week, so any weekly service can be waited for honestly ("4 nights in Paris").
- A wait that ends by boarding a night train or ferry inside the quiet hours (Palermo 02:30) counts
  only the nights before that evening: you wait at the port and sleep on board. The 02:30 sailing is
  marked `night`.
- An alternative that passes the same place twice is skipped; the next best one is taken.
- build.py prints a WARNING listing destinations whose journeys still pass a place twice.

**Why.** A loop is never advice anyone would follow; waiting in Paris is (and Paris is a fine place
to wait). The longer limit only matters when nothing earlier exists – the fastest journey never
waits without reason – and the build time did not change.

**Consequences.** All five maps, Friday and Sunday, both start times: no loops, 39 capitals each.
Andorra without night trains stays unreachable (the sleeper is the only way). Helsinki → Tunis
leaving Friday: 93 h instead of 197 h (Tuesday sailing).

## D-43 One map per origin
**Date:** 1–3.11.2026 · **Status:** Accepted

**Context.** IDEA-04: the Helsinki map is useful to people elsewhere only if it starts where they
are. Seat61 readers start in London, the Tågsemester group in Stockholm.

**Decision.**
- `settings.origins` in places.yaml lists the maps: Helsinki (`index.html`), Stockholm, Copenhagen,
  London and Berlin, each a page of its own from the same template, with its own title in the local
  language (Tågsemester, Togferie, Train holiday, Zugurlaub) and its own start times (`start_time`,
  `start_times`: e.g. Stockholm 06:00/16:00 for the ferries east and night trains south).
- A "Maps from:" line at the top links the pages; the credit line names the author and the blog.
- Each origin gets its own route table (`routes-<origin>.md`) and its own weekly check (D-40 for
  drafts); `build.py only=Berlin` builds a single map.
- The same network serves every map, so an origin needs lines in the outward direction too.

**Why.** Separate pages keep each map simple and shareable in its own community; one page with an
origin switch would be heavier and harder to link. All-to-all stays out of scope (D-37).

**Consequences.** pairs.txt grew to ~420 lines. All five maps reach 39 capitals (3.11.2026).
Paris is the next candidate.

## D-44 Draw only the connections a map's journeys use
**Date:** 2.11.2026 · **Status:** Accepted

**Context.** IDEA-12 (Matti): with five origins the network became cluttered (Italy, Germany), and
every map drew every connection, including ones its own journeys never use.

**Decision.** The build collects the connections used by any journey of that map – every travel
day, with and without night trains, morning and evening, fastest and alternatives – and draws only
those. An "All connections" checkbox shows the rest (for curating). The selected journey is
highlighted as before.

**Why.** The map is for reading journeys, not for inspecting the data; the full network is still
one click away. Bonus: the page carries only the timetables it needs, so it is smaller.

**Consequences.** Helsinki draws ~220 of ~330 connections. A connection no map uses is a hint that
its pairs.txt line may not be needed.

## D-45 City names, not station names
**Date:** 2.11.2026 (Matti: "by design") · **Status:** Accepted

**Context.** Several trains and ferries leave from a second station or a port: EC 59 to Wrocław and
Przemyśl from Berlin-Lichtenberg, Crete ferries from Piraeus, Paris has six stations.

**Decision.** Places on the map are towns and cities. A station or port in the same city belongs to
the city: the station check (D-33) accepts a first or last stop within its distance of the city's
point, and city transport at either end (S-Bahn, metro, tram) is trimmed off. Where the extra
journey to a port matters, the place gets a longer change time instead of a new dot – Athens has
`ferry_checkin: 75` (metro to Piraeus + 45 min), Paris a longer `min_transfer`. A port becomes a
place of its own only when it is really another town (Tanger Med, 40 km from Tanger; Tarifa;
Porto Torres; Cairnryan).

**Why.** The map answers "can I get from city to city", not "which platform". Extra dots for
Lichtenberg or Piraeus would clutter the map and confuse readers.

**Consequences.** A journey may hide a short city transfer; change times absorb it.

## D-46 Times by hand where Transitous has none, with a source
**Date:** 2–3.11.2026 · **Status:** Accepted

**Context.** Transitous lacks many ferries, buses and some trains (Kyiv, Sarajevo, San Marino,
Andorra's bus, Wrocław – Prague, all the new island and North Africa ferries).

**Decision.**
- Use own times (`A -> B : name HH:MM-HH:MM [days]`, or `every N first-last duration`) from Seat61,
  bahn.de or the operator, with the source and month as a note (`# Seat61, Nov 2026`). Seat61 is
  trusted for routes Transitous lacks. Two departures on one route need different names.
- Try `*` first where the operator's data may be in Transitous; switch to own times when the issue
  says nothing was found.
- New places whose name has namesakes get hand-set coordinates in places.yaml before the line is
  added (L'Hospitalet, Porto Torres, Bastia, Palma, Chania, Tunis, Algiers); capitals listed under
  `not_yet_covered` keep their coordinates when they become places (no geocoding – San Marino had
  become a namesake near Bologna).
- Places outside Europe (Tanger, Casablanca, Tunis, Algiers) are ordinary cities, shown with
  "Include other cities"; every country used gets its time zone (UA, TN, DZ added).

**Why.** Reaching every capital matters more than having every time from one source; the note
says where a time came from and when to check it again.

**Consequences.** DATA-12: a yearly check of hand-entered times. Usually only the outward direction
is entered.

## D-47 Supply-chain hygiene and a safety net before commits
**Date:** 1–2.11.2026 · **Status:** Accepted

**Context.** The workflow runs third-party GitHub actions with write access to the repository and
Pages; and a missing comma in places.yaml once broke a commit.

**Decision.**
- Every action in the workflow is pinned to a full commit SHA (with the version as a comment) and
  updated to the Node 24 versions (FIX-02); the workflow's `GITHUB_TOKEN` has only the permissions
  it needs; untrusted text (issue bodies) is passed as files, never into shell commands.
- A pre-commit hook (`.githooks/pre-commit`, enabled with `git config core.hooksPath .githooks`)
  refuses a commit whose YAML does not load (reporting line and column) or whose pairs.txt has a
  line that is not `A -> B : something`.

**Why.** A tag can be moved to other code; a SHA cannot. Broken data should stop at the commit, not
in the Monday run.

**Consequences.** Updating an action means changing its SHA on purpose (Dependabot could propose
it). The hook must be enabled once per clone.

## D-48 A faster build and a smaller page
**Date:** 2.11.2026 · **Status:** Accepted

**Context.** The morning views made the page 9 MB and the build took 10 minutes on GitHub.

**Decision.**
- The page stores journeys compactly (a leg is `["l", leg, dep, arr]`, a stay or change
  `["s"/"c", place, from, to, nights]`); the page rebuilds names and times from the timetable.
- The morning view reuses the journeys found while sweeping for the latest departure that still
  arrives first, and gets its alternatives from one Pareto search per view (FIX-09).
- The maps are built in parallel (D-40).

**Why.** Page weight matters for readers on phones; build time for the weekly run's budget.

**Consequences.** Page ~2.5–3 MB per map (it grows with the network – watch the ~8 MB limit, D-37);
one map builds in about a minute on GitHub.

---

## D-49 One issue per week, not one per run
**Date:** 3.11.2026 · **Status:** Accepted

**Context.** Every run opened a new issue (D-38), and a run also starts on each push to
pairs.txt and by hand. On 2.11. that made 17 issues "Check the timetable lookup (week of
2026-11-10)" and 17 emails – noise that hides the one that matters.

**Decision.** `.github/weekly_issue.py` keeps one open issue per kind and week. A later run's
report is added to it as a comment, or nothing is added when it says the same as the last one.
Open issues of the same kind for other weeks, and duplicates, are closed with "Superseded by
#N". A "Map update held back" issue works the same way and is closed when a later run
publishes the map.

**Why comments, not replacing the text.** A quick run after a push reports only its new
lines; replacing the issue text would drop the full weekly run's findings.

**Consequences.** At most one new issue a week per kind; further emails only when a run finds
something new. Closing an issue once handled is safe: a closed issue is left alone, and if a
later run that week finds something, it opens a fresh one.

## D-50 Place names in each map's language
**Date:** 3.11.2026 · **Status:** Accepted

**Context.** Matti: the maps have local titles (Tågsemester, Togferie …) but every place name was
English. Local names are a courtesy to readers; the rest of the page can stay English, since the
readers are very likely to manage the interface in English.

**Decision.**
- `data/names.yaml` lists, per place, only the names that differ from the key:
  `Copenhagen: {fi: Kööpenhamina, sv: Köpenhamn, da: København, de: Kopenhagen}`; `all` is the right
  spelling for every map (`Krakow: {all: Kraków, fi: Krakova, de: Krakau}`).
- Each origin has `lang` (Helsinki fi, Stockholm sv, Copenhagen da, Berlin de, London en). A map
  shows the name in its language, else `all`, else the key.
- Only the display changes: routing, pairs.txt, legs.yaml, places.yaml and the links in the address
  bar (`#rome/sat`) keep the English keys, so a link means the same on every map. Search accepts
  both; add_leg.py accepts local names in pairs.txt (`Tukholma -> Turku`).
- Page text (buttons, guide, footer) stays English.

**Why.** A separate file keeps places.yaml readable and lets a native speaker check one column.
Only differing names are listed – most places (Hamburg, Oslo) are the same everywhere.

**Consequences.** New places need a line only if their name differs. Exonyms that are politically
sensitive in one language (Danzig, Breslau) are not used: the Polish names are shown.

## D-51 CO₂ factors from Chalmers, ferries included
**Date:** 3.11.2026 · **Status:** Accepted

**Context.** Matti found the Chalmers figures behind Klimatsmart semester (Jörgen Larsson, method
report v5.1, 2026): flight 117 g CO₂e per person-km incl. high-altitude effects, electric train 19 (4 in
the Nordics), coach ~30 – and ferry 186. The UK figures used so far (D-41) had ferry at 19 g, an average
for foot passengers on short crossings. Taking Chalmers' flight and train figures but keeping the low
ferry figure would make every journey look better than either source supports.

**Decision.** The whole Chalmers set: train 19, Nordic electric train 4 (both ends in FI, SE or NO), bus
30, ferry 186, flight 117 with no extra detour allowance (their factor is per great-circle km). The
"How?" text names the source and says plainly that ferries weigh more per km than flying.

**Why.** One consistent, documented source; not greenwashing (Matti: ferry emissions are a hot topic
among overland travellers, and there are many ways to count them – we take the honest high one).

**Consequences.** From Helsinki: Stockholm by ferry shows more than flying (≈60 vs 45 kg); Berlin 40 %,
Rome 60 %, Lisbon 65 % less than flying; Athens and Algiers only 15–20 % less (long ferries). D-41's
method stands; its factors are replaced.

## D-52 Weekdays, not dates, and how long the timetables hold
**Date:** 4.11.2026 · **Status:** Accepted

**Context.** Matti: "Leave Tue 10.11." suggests the map is only for that date, while the trains are
those of a typical week. Readers also need to know how far ahead the times can be trusted.

**Decision.** The travel-day buttons show only the weekday (Tue, Fri, Sat, Sun); the full date is in
the tooltip. Below the settings bar: "Timetables valid until <date> (the European timetable change).
For later dates, check with the train and ferry companies." The build works out the date: the day
before the next change – the second Sunday of December (the big yearly change) or of June.

**Why.** Rail timetables in Europe change on these fixed dates; between them a week's trains are a
good guide. The weekly run keeps the date current.

**Consequences.** Seasonal and engineering changes between the two dates are not covered – the note
points readers to the operators. The itinerary still shows dates (Day 1 · Tue 17.11.), so a journey
stays concrete.

## D-53 Each map's texts in its own language
**Date:** 4.11.2026 · **Status:** Accepted (all five maps in their language: fi, sv, da, de, en)

**Context.** IDEA-13 (Matti): after the place names (D-50), the whole page in the map's language.

**Decision.**
- Texts in `data/i18n/<lang>.yaml`, English the master; a missing key shows in English. The user
  guide is one file per language (`src/guide/<lang>.html`). The build fills `{{key}}` markers in the
  page; the page script uses `T("key", {…})`, with one/other forms by the browser's plural rules.
- Finnish inflects the starting city: `from:` per origin in places.yaml (`Helsingistä`) fills
  `{origin_from}`. Destinations and stops keep their basic form – sentences are worded around them
  ("Hotelliyö · Köln", "Odotus 1 h 41 · Frankfurt").
- Links stay English (`#rome/fri/no-night/morning/fewestchanges`); option labels stay English in the
  data and are translated only when shown. Dates use the language's weekday names (pe 20.11.).
- `check_i18n.py` lists missing or unused texts per language.

**Why.** One mechanism for all languages; English fallback means a half-done language still works.
Step 1 (English only) was verified as invisible: 5 maps × 78 browser states, 702 fields identical.
Swedish, Danish and German (4.11.2026) are Claude's translations; Swedish, Danish and German use the
city's basic form (från/fra/ab Stockholm), so no `from:` is needed. Native speakers should check them.

**Consequences.** Every new page text needs a key in en.yaml and, in time, four translations.

---

## D-54 DB station numbers for places, from Trainline's open list
**Date:** 4.11.2026 · **Status:** Accepted

**Context.** IDEA-14: a "Check on bahn.de" link per rail stretch. A bahn.de link needs DB's station
numbers (EVA); names alone do not work (tested 4.11.2026).

**Decision.**
- `db:` per place in places.yaml. Cities with several stations get DB's city-wide number (PARIS 8796001
  covers every Paris station) – the map shows cities, not stations (D-45).
- Source: Trainline's open station list (github.com/trainline-eu/stations, ODbL), cached in `.cache/`.
  `src/db_stations.py` picks the city-wide number, else the station with the place's name (or its main
  station) nearest the place's coordinates; bus stations and other names only when nothing better.
- `fill_db_ids.py` filled 133 places (4.11.2026), 21 of them checked and set by hand (add_leg.py had put
  Stuttgart at a P+R stop, Genève at the airport…); 18 more from bahn.de's own station search in the
  browser (Oslo, Umeå, Dublin, Tallinn…). 18 places have none (ferry ports, islands, North Africa,
  Albania, Sarajevo, Andorra, San Marino) – no link there.
- add_leg.py looks up the number for each new place and says when it is unsure or missing.

**Why.** bahn.de cannot be asked by script (not reachable from the Mac or the cloud, and it blocks quick
repeated searches), so an open list is the only automatic source. One lookup per place, stored, means
the map never asks bahn.de anything.

**Consequences.** The ODbL asks for credit: README now, the user guide once the links are on the map.
Some numbers in the list can be outdated (London St Pancras 7004428 there, 7001424 at bahn.de) – city-wide
numbers avoid most of that.

---

## D-55 "Check on bahn.de" link under each rail stretch
**Date:** 4.11.2026 · **Status:** Accepted

**Context.** IDEA-14 (Matti): let people check and book what the map shows, without the map becoming
a journey planner (D-37).

**Decision.**
- Under the last train of each rail stretch – the trains between the start, a hotel night, a ferry or a
  bus – a link opens bahn.de's planner at that stretch's first departure: start and end by DB station
  number (D-54), date and time, departures from then (`hza=D`). No intermediate stops: in the tests,
  start, end and time were enough.
- Only when both ends have a number; metro legs belong to the stretch, ferries and buses end it.
- Link text "Check {from} → {to} on bahn.de" in the map's language; a tooltip says bahn.de may suggest
  other trains and may show no price.
- Links are kept where DB sells no tickets (Finnish, Swedish and UK trains, night trains, Eurostar):
  bahn.de still shows the times (Matti).

**Why.** In tests the link's first result was usually our journey, sometimes a better one; one link
per stretch keeps each search simple and gives a natural booking unit.

**Consequences.** The link format is bahn.de's own, not a documented interface. If it changes, the
links open an empty search; the weekly update cannot check this (bahn.de blocks scripts), so an
occasional click by hand is the check.

---

## D-56 Visitor counts with GoatCounter, sent by our own code
**Date:** 9.11.2026 · **Status:** Accepted

**Context.** IDEA-15 (Matti): how many people view the maps? GitHub Pages keeps no visitor statistics.

**Decision.**
- GoatCounter (open source, free for non-commercial sites): no cookies, no personal data, so no
  cookie banner. Account `maatapitkin` (Matti); address in places.yaml `settings.goatcounter`.
- The page sends the count request itself (path, title, referrer, screen width) instead of loading
  GoatCounter's count.js: the same data, but no outside code runs on the map, and we decide when
  not to count.
- Counted only on github.io; never in local files or automated browsers (`navigator.webdriver`:
  the weekly page check, FIX-14) and not when the browser sends Do Not Track or Global Privacy
  Control. One sentence in each user guide says so.
- Not Google Analytics: it needs cookies and a consent banner.

**Why.** Enough to see whether the maps are used and where people come from, with the least data and
no third-party code – the same thinking as pinned actions (supply chain).

**Consequences.** Counts are a little low: privacy settings, ad blockers and visits from automated
browsers are not counted. Checked 9.11.2026 with a simulated github.io visit: counted once, not
counted in the four other cases.

---

## D-57 Paris as the sixth map, in French
**Date:** 11.11.2026 · **Status:** Accepted

**Context.** Matti: Paris is Europe's biggest rail hub after the five Nordic, British and German
starting cities, and a French map reaches many more travellers.

**Decision.** `paris.html`, title *Voyage en train*, starts 06:00 (TGVs, Eurostar) and 17:00 (night
trains). Texts in data/i18n/fr.yaml and src/guide/fr.html; 47 French place names in names.yaml
(Londres, Bruxelles, Varsovie, Vienne, La Valette, Saint-Marin …); link-preview picture
static/preview-paris.png. No new legs were needed: a test build reached all 44 capitals on sensible
routes (Brussels 1 h 24, London 2 h 21, Rome 11 h 10, Berlin under 10 h).

**Why.** The data built for the other maps already runs outwards from Paris (London's journeys pass
through it). A Rome map, by contrast, needs new northbound legs first: a test build from Rome reached
everything only via Paris (Berlin 34 h, Vienna 39 h) – those lines were added to pairs.txt.

**Consequences.** Six maps for the weekly run to build and check (~2 min more each). French is the
fifth translation to keep up when page texts change (check_i18n.py lists gaps).

---

## D-58 Rome as the seventh map, in Italian
**Date:** 11.11.2026 · **Status:** Accepted

**Context.** After Paris, Matti wanted a map from the south. The first test build from Rome reached
northern Europe only via Paris (D-57), so 29 Rome-northwards and Riviera/Rhine lines were added to
pairs.txt and looked up on 11.11.2026.

**Decision.** `rome.html`, title *Viaggio in treno*, starts 06:00 (Frecciarossa) and 17:00 (night
trains). Texts in data/i18n/it.yaml and src/guide/it.html (informal *tu*, as Italian websites
usually write); 60 Italian place names in names.yaml (Parigi, Londra, Monaco di Baviera – while
*Monaco* stays the principality – Berlino, Lubiana, Vaticano …); preview picture
static/preview-rome.png. Test build 17.11.2026: all 44 capitals, 42 without night trains (not Valletta, Kyiv);
Vienna 11 h 47, Paris 13 h 13, Amsterdam 17 h 04 (same day), Berlin 17 h 40, Madrid 34 h via the
Paris–Marseille night train. Page check: 1,973 journeys, 3,646 bahn.de links, no errors.
Side fix: the version line under the title used the origin's data key; it now uses the shown name
("partenza da Roma", and on the Danish map "afgang fra København").

**Why.** Rome is the main hub for Italy and the south (Sicily, Malta, Bari–Greece ferries), and the
data built for it also strengthens the other maps' southern routes.

**Consequences.** Seven maps for the weekly run. Italian is the sixth translation to keep up.
Still open: Nightjets Rome → Munich / Vienna and Milan → Vienna, and Trieste → Ljubljana (Ljubljana
now 34 h via a hotel in Munich) – Matti finds own times.

## D-59 Hamburg as the eighth map, in German
**Date:** 12.11.2026 · **Status:** Accepted

**Context.** IDEA-16 (Matti): Hamburg is the main rail hub towards Scandinavia, and German texts and a
guide already existed (Berlin, D-53), so a map costs no translation.

**Decision.** `hamburg.html`, title *Zugreise ab Hamburg* (Matti; Berlin keeps *Zugurlaub*), starts
06:00 and 17:00 like Berlin. Test build 17.11./21.11.2026: all 45 capitals, 43 without night trains
(not Valletta, Kyiv), no loops. Gaps the test showed, filled in pairs.txt (Matti's OK): Köln → Brussels
(Brussels went via Osnabrück–Amsterdam and Eurostar, 10 h 21; this also helps the Berlin map),
Hamburg → Prague (3-h wait in Berlin), Hamburg → Vienna (change in Munich), Hamburg → Stockholm (the
night train; Helsinki's "fewest changes" waited 11 h 49 in Copenhagen to board it at 03:27). Own time
IC 306 Hamburg 09:51 → København 14:55 from bahn.de (the day's first train; the data started at 10:53).
Page check 1,849 journeys / 2,988 links OK; preview picture static/preview-hamburg.png with a German
text panel (the Berlin picture's panel is English).

**Why.** Hamburg is where many trips to Denmark, Sweden and Norway start or change, so it serves people
whose way north does not pass Berlin.

**Consequences.** Eight maps for the weekly run. Still odd: Lisbon in the evening goes Hamburg →
Berlin → Köln (night ICE), back east first; Oslo needs a hotel night in Göteborg (probably real).
The rebase over the bot's weekly commit stopped on legs.yaml – both sides had appended lines; keep both.

## D-60 Four small usability features: hours slider, calendar file, continue link, problem report
**Date:** 12.11.2026 · **Status:** Accepted

**Context.** IDEA-17…20 (Matti): small things that make the map more useful without turning it into a
journey planner (D-37).

**Decision.**
- **How far in N hours** (IDEA-17): a slider above the map, 6-hour steps, starting at no limit;
  capitals beyond the door-to-door time fade on the map and in the list. It uses the journeys already
  on the page and follows the travel day, start time and night-train choice.
- **Add to calendar** (IDEA-18): an .ics file built in the browser – one event per leg and per hotel
  night, with the journey link and "check and book with the operator". Times are written in UTC,
  worked out from each place's time zone (the TZ table from journeys.py is passed to the page), so no
  VTIMEZONE blocks are needed; lines are folded at 75 bytes as RFC 5545 asks.
- **Continue from X** (IDEA-19): when the destination has a map of its own, the timetable ends with a
  link to it – a multi-city trip by hand, map by map.
- **Report a problem** (IDEA-20): a link per leg to GitHub's new-issue page, with title
  "Data: A -> B service (weekday hh:mm)" and the map, journey link, leg and data version filled in;
  the address is `settings.repo_url` (remove it to switch the links off).

**Why.** All four reuse data the page already has and add no server, no outside script and no
tracking: the calendar file never leaves the browser, and the report link sends nothing until the
visitor submits it on GitHub. Issues go through GitHub's own form, so no form or service of ours
collects anything. UTC times were chosen over TZID + VTIMEZONE because every calendar app reads them
and the page needs no time-zone rules of its own. Issue text from visitors is untrusted: no workflow
reads issues, and one that does later must never put their text into a shell command (D-47).

**Consequences.** Ten new texts per language and four guide bullets in each of the seven languages.
tests/check_pages.py skips the new `li.cont` row when it counts timetable rows. Tested on the Hamburg
map (page check, .ics parsed with Python's icalendar, times checked in three time zones); the other
maps get the features at the next weekly build. A "report" issue is a lead to check, not a fact:
the fix still goes through pairs.txt or an own-time line.

## D-61 City texts from Wikivoyage / Wikipedia, fetched on GitHub, stored in the repo
**Date:** 13.11.2026 · **Status:** Accepted

**Context.** IDEA-22: a few sentences about each destination and hotel-night city make the map more
inviting ("4 nights in Paris – what to do"). The texts must be in each map's language, credited, and must
not make visitors' browsers call outside services (D-56 thinking).

**Decision.**
- `fetch_wiki.py` finds each place's Wikidata item – `wd:` in places.yaml by hand, else by name, accepted only
  within 25 km of our coordinates and preferring an item with a Wikivoyage article (Brest FR/BY, Monaco city/
  country) – and through its sitelinks the article in each map language.
- Text: Wikivoyage's intro; when that is a one-line teaser (< 250 chars, as on en/fr/fi/sv), plus the
  background section (heading starting with *Understand*, *Hintergrund*, *Comprendre*, *Da sapere*,
  *Fakta om …*, *Ymmärrä*); Wikipedia's intro if Wikivoyage still has < 200 chars and Wikipedia more.
  Cut at a sentence end near 420 chars (one long sentence more allowed while < 220, max 600).
- Stored in `data/wiki/<lang>.yaml` (text, source, title, url, revid, fetched, checked) and
  `data/wiki/wikidata.yaml` (items found, with label, description, km); hand fixes in
  `data/wiki/overrides.yaml` and `wd:` in places.yaml, never overwritten. The build only reads them.
- Fetched only on GitHub: weekly step (`--max-age 28`, about a quarter a week, `continue-on-error`) and
  *Fetch city texts* by hand. Neither Claude's cloud workspace nor the Mac's shell reaches Wikimedia.
- Page: the destination's text under the CO₂ line, an *About …* fold at hotel nights; always `textContent`,
  with "Text: Wikivoyage – contributors, CC BY-SA" linking the article.

**Why.** Committed data keeps builds reproducible and offline, shows every text change in the weekly diff
(vandalism, a wrong city), and pins the revision for the licence. Wikidata ids avoid matching by name in
seven languages (the Ruše/Ruse, Stuttgart P+R kind of mistake). Wikivoyage reads like travel advice;
Wikipedia's intros lead with population figures, so it is only the fallback. REST summaries and the bare
intro were tried first (13.11.2026, on Lisbon): one sentence in five languages.

**Consequences.** `data/wiki/` is CC BY-SA 4.0 (README), not the repository's licence. About 2,000
requests for a first full run, ~500 a week after. A workflow_dispatch workflow must exist on the default
branch to be listed in Actions (the cause of a mistaken *Update map* run on the branch, 13.11.). Texts are
third-party data: never HTML, never into a shell (D-47). Finnish and Danish fall back to Wikipedia more
often (thin fi.wikivoyage, no Danish Wikivoyage).

---

## D-62 The router in the browser for own settings, checked against the build
**Date:** 14.11.2026 · **Status:** Accepted

**Context.** IDEA-21: the map shows journeys the build worked out for four travel days and two start
times. Visitors ask for other dates, times and comfort settings, but D-37 says the map is not a planner.

**Decision.**
- *Other date or time …* under the settings: any date until the timetable change, any start time, the
  change time (10–60 min; stations with their own keep it, as `build.py transfer=N`), no ferries, no
  buses, then *Show journeys*. The whole map follows – list, colours, hours slider, timetables, links –
  with a note "Your own settings, worked out in your browser" and *Back to the map's journeys*.
- Not offered: other origins, "arrive by", several stopovers, other hotel-night rules (stopovers are
  IDEA-21 step 3, left for later).
- `src/router.js` is a port of journeys.py's Router and build.py's Journeys (fastest, alternatives,
  latest departure for an earlier start, CO₂, time zones), not a new design. Python stays the
  reference and the only thing that builds the published journeys.
- The page loads the whole network only when asked: `router-data.js` (~250 KB, ~55 KB gzipped), one file
  for all maps, written by build.py from what load() expanded – the browser never reads legs.yaml. A
  script, not JSON, so it loads from a local file too. Work runs in a background worker made from the
  router's source in the page; where a browser refuses the worker, on the page.
- Drift is caught twice: shared cases (tests/router_cases.yaml) through both routers, and a weekly
  parity check (tests/check_router.mjs) of every map's journeys; a difference holds the update back.
- A link keeps the settings: `#rome/2026-12-03/1430/t30/noferry`. A full date that is not one of the
  map's days is now worked out, no longer mapped to its weekday (D-30).

**Why.** The JS port over Pyodide (Matti): Pyodide would run journeys.py itself but costs a 6–10 MB
download; the port is ~20 KB in the page. The parity check makes the second router safe: on 14.11.2026
Helsinki and Rome, 2 days × 2 start times, 2,800 journeys and unreached places were identical, including
CO₂ and door-to-door times. Whole-map recompute (Matti) because one search from the origin gives every
destination at once.

**Consequences.** Every change to a routing rule must be made in both journeys.py and router.js (the
tests say where). Speed: an evening start ~0.5 s, an earlier-than-usual start ~2 s (the latest-departure
sweep), measured with Node on the Mac; slower on phones. Page +20 KB; router-data.js only on demand.
Found while porting: Python's tie-breaking (heap order on equal keys) decides between identical
departures in different legs.yaml entries, so the port copies it exactly.

---

## D-63 Sailings longer than a day, and a time zone per place
**Date:** 17.11.2026 · **Status:** Accepted

**Context.** Matti found Baleària's ferries from Cádiz to the Canaries: Tue 16:00 → Las Palmas Thu 02:30
(35 h 30) and Sat 12:00 → Santa Cruz de Tenerife Sun 20:00 (about 33 h). Own times in pairs.txt could
only arrive the same day or the next one, and time zones came from the country alone – Spain's, while the
Canaries are an hour behind (Atlantic/Canary).

**Decision.**
- Own times take `+N` on the arrival: `16:00-02:30+1` arrives one day later than the next morning.
  add_leg.py writes `days: N` in legs.yaml (the routers already added `days` to the duration) and marks
  such a leg `night`. The map's departures box shows `+2`, worked out from the duration.
- A place may have its own `tz:` (an IANA zone) in places.yaml; it wins over the country's. Used by
  journeys.py, transitous.py, router.js (passed in router_data.PLACE_KEYS) and the page's calendar times.
  Las Palmas and Santa Cruz de Tenerife have `tz: Atlantic/Canary`.

**Why.** Small changes in the places that already handled days and zones; no change to the routing.
Checked: the two sailings come out at 35 h 30 and 33 h real time; router tests pass.

**Consequences.** Madeira and the Azores, if ever added, need `tz:` too. Arrecife (Lanzarote) and the
Tuesday sailing's arrival in Tenerife are left out until their times are clear (the operator's two pages
differ by an hour).

---

## D-64 Nearby towns as a list, not as places on the map
**Date:** 17.11.2026 · **Status:** Accepted

**Context.** IDEA-24 (Matti, 17.11.2026): the Benelux, northern Italy and the Balkans are getting crowded, yet many
of the most visited places are small towns a short hop from a hub (Pisa and Siena from Florence, Cinque
Terre from Genoa, Bruges from Brussels, Kotor from Podgorica).

**Decision.**
- `data/nearby.yaml` lists, per place on the map, towns one short trip away: name, `by` (train, bus,
  ferry), typical `time`, `every` N minutes or `daily: N`, and `aliases` for the search. First list:
  50 towns from 35 places.
- They are not routed, drawn or looked up. The page shows them under the itinerary ("Nearby: Pisa
  1 h 00 by train, every 30 min · …"), in the place's tooltip, and in the search: "Bruges" (or Brugge)
  lists Brussels → 1 h 00 by train, and Enter opens the Brussels journey.
- Names in other languages come from names.yaml as for places; nine new texts per language; one
  bullet in each user guide.

**Why.** Answers "can I get to Pisa?" without a dot, a line and a weekly lookup for every town, so the
map stays readable and the lookup budget (D-37) goes to the backbone.

**Consequences.** The times are approximate (written by Claude from general knowledge, Nov 2026) and
need the yearly check of own times (DATA-12). A crowded routed place (Bochum, Duisburg…) could later be
turned into a nearby entry instead.

---

## D-65 Build and check each map in a job of its own
**Date:** 17.11.2026 · **Status:** Accepted (FIX-17; supersedes the single job of D-29 and the per-map parallel build of D-40)

**Context.** The weekly run took 1 h 34 min to build and 52 min to check the pages (17.11.2026), with eight
maps and 11,700 legs. Helsinki and Stockholm took 93 min each; the other six together just as long on the
remaining cores. One job per map alone would still wait 93 min for Helsinki.

**Decision.**
- build.py works in two rounds on the machine's cores: every map × travel day (the slow, independent part),
  then each map's page, route table and summary. One map (`only=`) uses every core for its days. Each map's
  summary is written to out/parts/; `build.py --merge` joins them into out/summary.json.
- The workflow has four jobs: **lookup** (tests, lookup, tidy, city texts; hands data/ on as an artifact),
  **map** (a matrix, one job per origin in places.yaml: build, page check, router check; results as files),
  **publish** (joins the summaries, check_build.py, commits, prepares the site, issues) and **deploy**.
- Write rights only where needed: lookup and map jobs read; publish may write contents and issues; deploy
  may write pages. Nothing is committed until every map has been built and checked.

**Why.** Public repositories get the runners free and up to 20 at a time; splitting by day as well as by
map removes the long tail. Least privilege: the jobs that run the most code (build, browser) cannot change
the repository or the site.

**Consequences.** Build and checks ~30–35 min instead of ~2.5 h (estimate; Helsinki's job is the longest).
A new origin needs no workflow change. A failed map job holds the update back like a failed check; the
report says which map. Outputs checked identical to the old build (8 maps). If Helsinki's job gets slow
again, FIX-18 (a faster morning sweep) is next.

---

## D-66 Keep the network about its present size
**Date:** 18.11.2026 · **Status:** Accepted (Matti)

**Context.** The network grew from 127 places (1.11.) to 212 places and ~615 pairs.txt lines (18.11.).
On an iPhone 16 Pro Max the map works, but zooming is visibly slow; the first load is fine (a page is
2–5 MB, about 0.3–0.6 MB compressed). Measured 18.11.2026 in Chromium with iPhone emulation (Helsinki
map: 1,408 SVG elements, 217 labels): one zoom step takes ~150 ms (about 6 frames a second) – ~80 ms
laying out the labels and click areas again (layoutCities ~45, layoutMain ~20, placeHits ~15), the rest
drawing the SVG at the new viewBox. More places and lines make both parts grow.

**Decision.**
- Keep the network at roughly its present size: about 200–220 places and 600 pairs.txt lines.
- A new routed place only when it opens a capital or makes one clearly faster.
- Towns people ask about become *nearby* entries (D-64): itinerary, tooltip and search, but no dot, line,
  routing or lookup.
- Anything else new replaces something: a place or line no journey uses ("connections unused" in the
  build log, D-44) is the first candidate to go.

**Why.** The purpose is an encouraging map (D-37), not complete coverage; each extra place costs every
visitor zooming smoothness, and every weekly run lookup time, for little benefit.

**Consequences.** Zooming itself is fixed separately (FIX-20: move the drawing with a CSS transform during
a pinch or wheel and lay the labels out once at the end – 16 ms a frame instead of ~150 ms in the same
test). The limits are a guide, not a hard check; revisit them if FIX-20 leaves a lot of room.

---

## D-67 A USA map from Amtrak's and Greyhound's GTFS, as a network of its own
**Date:** 19.11.2026 · **Status:** Accepted – the US map went live 19.11.2026 (weekly workflow ran fine on GitHub)

**Context.** IDEA-25 (Matti): the same kind of map for the United States. His experiment (18.11.2026) ran
timetable_kit (github.com/neroden/timetable_kit, AGPL) on Amtrak's GTFS feed (valid 19.11.2026–15.11.2027):
1,031 stations, 599 legs between the 82 "major" stations (bold in Amtrak's printed timetables), and a check of
the state capitals – 30 have an Amtrak train, Phoenix and Santa Fe only an Amtrak Thruway bus, 18 nothing in the
feed. Two gaps: 36 of 69 timetable specs failed (stale train numbers – among them the Northeast Corridor,
Keystone, Pennsylvanian, Silver Service, Capitol Corridor, San Joaquins), and only ~11 of the 30 rail capitals
are major stations (Topeka, Jefferson City, Lincoln, Harrisburg, Trenton, Providence, Hartford, Austin, Montpelier
are not).

**Decision (plan).**
- **Origin and destinations** (Matti): first map from Chicago, Amtrak's hub; destinations the 50 state capitals
  and Washington DC (`capital: true`, `note: capital of <state>`). Big cities (New York, New Orleans, Los Angeles,
  Seattle …) are ordinary places, shown with *Include other cities*. Honolulu is `not_yet_covered` (as Reykjavik);
  Juneau by the Alaska Marine Highway ferry from Bellingham if the times can be found.
- **Data straight from GTFS, with an importer of our own** (`gtfs_import.py`): reads Amtrak's feed and Greyhound's
  (FlixBus US, gtfs.gis.flix.tech/gtfs_generic_us.zip), and for each trip writes legs between the places in
  data/us/places.yaml that it stops at – every pair along the trip, so a through train stays one train (as
  routes_to_pairs.py does). Run days and validity from calendar.txt/calendar_dates.txt; times local, `+N` days
  for long-distance trains (D-63). Not Transitous: the feeds are the operators' own, complete, and read in seconds
  instead of ~47 s per line; not timetable_kit: specs go stale and its code is AGPL. Its output stays a cross-check.
- **A network of its own, same code**: data/us/ holds places.yaml (with `settings.origins`), legs.yaml, names.yaml
  if needed, basemap.geojson (Natural Earth, lower 48 + southern Alaska); `load()` already takes a data folder.
  Europe keeps D-66's size limit and its pages do not grow. One router, one page template, the same checks.
- **What differs in the US**: English only; an Amtrak link instead of bahn.de per rail stretch (if a stable search
  URL exists, else the route page); time zones per place (`tz:`, D-63); CO₂ – Amtrak long distance runs on
  diesel, so a diesel train factor (Chalmers 96 g) except on the electrified Northeast Corridor and Keystone; the
  "in Europe" coordinate check in add_leg.py (D-11) per network; Greyhound stops become places only where a
  capital needs them.
- **Weekly update**: the importer downloads both feeds in the lookup job (no Transitous calls); the US map is one
  more origin in the map matrix (D-65).

**Why.** The European network was hand-picked because no single feed covers Europe; in the US two operators carry
nearly all intercity trains and buses and publish full GTFS, so the backbone can come from the feeds themselves.
A separate network keeps both maps light and their weekly checks independent.

**To settle when built.** How many through-train pairs the importer writes (page weight, D-48); whether long-
distance trains (once a day, often late) need longer change times than 20 min – Amtrak's own guaranteed connections
are 60–90 min; the Thruway buses missing from Amtrak's GTFS (Nashville, Des Moines, Madison, Augusta) – Greyhound
may cover them.

**Built 19.11.2026 (importer).** `gtfs_import.py` reads both feeds from `amtrak_source_data_for_git_to_ignore/`
(downloaded by hand: the session's network allowlist blocks both hosts) and writes data/us/legs.yaml; tests in
tests/test_gtfs_import.py. Found on the way:
- Amtrak's stop_times are in Eastern time for every agency (Zephyr: 15:00 in the feed = 14:00 CST, as timetable_kit
  prints). Arizona stops carry stop_timezone America/Denver and their Eastern times are made from the Arizona clock as
  if Arizona kept summer time; read back through America/Denver they give the Arizona clock (Sunset Limited at Maricopa
  07:35 in winter, 06:35 from 14.3.2027, as its Los Angeles time stays). So Amtrak clock times are read through the
  feed's stop_timezone, Flix's through the place's `tz:`.
- Flix gives agency_timezone UTC; read as UTC the departures come out in daytime (Chicago -> Madison 09:00, 12:30,
  15:00), read as local they would be at night – so UTC (inferred, not checked against a published timetable).
- Flix/Greyhound legs only *to* places no Amtrak train serves; otherwise a bus capital (Columbus) becomes a bus hub and
  Chicago -> Washington goes by Greyhound. Amtrak Thruway buses are kept.
- Greyhound/Flix reach 13 of the 20 capitals without Amtrak trains. No service: Frankfort, Carson City, Helena,
  Bismarck, Pierre (plus Juneau, Honolulu).
- Size: 120 days of timetable = ~12,000 departures over ~480 place pairs (Europe: ~11,700); legs.yaml ~12,000 lines,
  2 MB, mostly because a train whose times change on some dates becomes one-day entries. A `dates:` field in
  legs.yaml would shrink it.

**Settled with Matti 19.11.2026.** data/us/legs.yaml is committed (as data/legs.yaml, D-02). Change time 60 min
(`min_transfer`); 45 min to or from a bus (`bus_transfer`, new in both routers; a place may set its own – Lamy and
Maricopa 10, where Amtrak's own bus waits for the train). Frankfort, Carson City, Helena, Bismarck and Pierre go to
not_yet_covered with Juneau and Honolulu. `build.py network=us` builds data/us/ into out/us/ (DATA/OUT in build.py,
data/out in make_map.build); the map's extent comes from data/us/basemap.geojson (Natural Earth 1:50m states and
provinces, Mexico, simplified). First build (8.12.2026 from 06:00 only): 44 capitals reached, the two routers agree
(check_router.mjs); one travel day and one start time take 2.5 min.

**US texts, links and site (19.11.2026).** A network may set `texts:` (page texts over its language's), `other_maps:`
(links between the Europe and US maps), `booking:` (a link per rail stretch where bahn.de has no station numbers:
amtrak.com with the station codes to type in – Amtrak has no documented deep link) and `timetable_change: legs`
(timetables hold until the last imported day, not the European change). `build.py network=us` writes its pages to
out/site/us/, so one Pages site holds both (…/maatapitkin/us/). CO₂ for US trains (Matti's source): US EPA GHG
Emission Factors Hub 2025, Northeast Corridor 0.02305 and other routes 0.1504 kg/passenger-mile = 14 and 94 g/pkm
(`rail`, `rail_diesel`; a train between two `electric_places` counts as electric); bus and flight stay Chalmers. The
legend and the "No ferries" option are hidden where a network has no ferries; the route table says only what applies.

**Weekly workflow (19.11.2026).** update-map.yml has a job `us` beside the lookup: download both feeds from their own
addresses (Flix: https, else http), unzip into amtrak_source_data_for_git_to_ignore/, `gtfs_import.py --start today
--days 120`, `build.py network=us` for next week's Tue/Fri/Sat/Sun, then the same checks as the other maps
(check_pages.py out/site/us – booking links checked too; check_router.mjs out/us out/site/us; check_build.py
--summary out/us/summary.json). The publish job takes its artifact and holds the update back if the US map failed
– publishing without it would drop us/ from the site. It commits data/us/legs.yaml, map_layers.json and out/us/.
Ran fine on GitHub 19.11.2026 (Matti): the runners reach both feeds.

**Polish (19.11.2026).**
- Flix times are UTC: checked – FlixBus Chicago 09:00 → Madison 12:45 and 12:30 → 15:35/15:50 local, as listed by
  Omio, CheckMyBus and Busbud for the same buses; the import gives 09:00 and 12:30.
- Station names that clash with a place or another station get their state from the basemap outlines
  ("Lincoln, IL" next to Lincoln, Nebraska); Vancouver WA set by hand (on the state line).
- Phone zoom (D-66): iPhone emulation, CPU 4× slower, a zoom step's long tasks: Europe (Helsinki) 540–690 ms, US
  before 550–1,400 ms – every station label was tried, ~800 ms at 4× zoom. Now only stations in view and at most
  25 × zoom are tried: US 210–370 ms.
- legs.yaml has `window: {from, to}`; the page's "valid until" is its last day. US preview picture
  data/us/static/preview-chicago.png. The EPA is linked next to Chalmers in the CO₂ box. booking_* and co2_diesel
  translated.

**More origins and the ends of the lines (Matti 19.11.2026).** Compared on the network of 19.11. (best of 06:00 /
13:00 on Tue 8.12., median door-to-door time to a capital; within 24 h / 48 h): Chicago 25.9 h (19 / 38), Washington
30.7 h (15 / 33), New York 32.0 h (17 / 34), Boston 37.7 h, New Orleans 39.5 h (6 / 27), Denver 53.3 h, Atlanta 54.6 h,
Miami 58.5 h, Austin 60.7 h, Los Angeles 67.0 h, Seattle 71.9 h, Emeryville 75.8 h. Matti chose New York, Seattle, New
Orleans and Miami besides Chicago (pages new-york, seattle, new-orleans, miami.html; start times after each city's
long-distance departures). 26 places added where Amtrak trains start or end (Miami, San Antonio, Savannah, Charlotte,
Norfolk, Newport News, Roanoke, Springfield MA, St. Albans, Burlington VT, Brunswick ME, Niagara Falls, Montreal,
Toronto, Pontiac, Port Huron, Grand Rapids, Milwaukee, Quincy, Carbondale, Mobile, San Diego, San Luis Obispo,
San Jose, Eugene, Vancouver), so every line is used; left out: short runs, the Auto Train, the Winter Park ski train.
Network 59 → 85 places, 428 → 689 place pairs, departures +17 %. Mobile is Central time though Amtrak's stop_timezone
says New_York; its clock comes out right (Mardi Gras Service 07:35 → 11:18, as Amtrak's timetable). A network may have
its own user guide (data/us/guide/en.html). The US job builds five maps: timeout 240 min.

**Canada (Matti 20.11.2026).** VIA Rail's GTFS (viarail.zip, Open Government Licence – Canada; feed 2.11.2026–3.3.2027,
83 trips) is the third feed: times in Toronto time as GTFS says (checked: The Canadian at Sioux Lookout, Winnipeg,
Edmonton match the published timetable), read through each place's tz. Ottawa and the provincial capitals count as
capitals: Toronto, Ottawa, Québec City, Winnipeg, Edmonton, Halifax by VIA, Regina by Flix/Greyhound – 51 capitals
from Chicago; Victoria, Fredericton, Charlottetown, St. John's and the territorial capitals are not_yet_covered.
Also Kingston, London, Windsor, Sarnia, Sudbury, White River, Jonquière, Senneterre, Moncton, Saskatoon, Jasper,
Prince Rupert, Churchill. The Maple Leaf into Toronto comes from VIA (Amtrak's feed sells no ride into Toronto);
VIA legs need a Canadian end (`needs_country`). Basemap extended to lat 60 / lon −57 (provinces). The credit line
is in the footer and the guide. VIA trains have no booking link (VIA's feed has Google-style ticketing links, untested).
Chicago → Toronto 45 h by rail (via New York); Winnipeg 126 h (via Vancouver) – buses would be faster, but
Flix/Greyhound legs go only to places without trains.

**Search speed (20.11.2026).** With Canada the US job ran over 2 h (Matti). Not a loop: every search went through all
~15,000 departures of the 120-day import, most of them date-bound entries that cannot run in the travel week. The
routers (journeys.py and router.js) now take only departures that can run within `search_days` (default 14) of the
travel date: a search from Chicago 49 s → 5.5 s, Miami 40 → 5.5 s, same journeys (checked against all departures
for Chicago, Miami, Seattle, Helsinki; the longest journey ends on day 8). A whole Chicago map (4 days × 2 starts)
builds in 83 s on the Mac; both routers agree (1,648 journeys). Europe is unchanged (its legs have no dates).

## D-68 Faster buses: an option, off by default
**Date:** 20.11.2026 · **Status:** Accepted

**Context.** The US map leaves out Greyhound/FlixBus where a train goes (D-67), so Chicago → Toronto takes until
day 3 by train when a train and an overnight bus arrive the next morning. Europe has the same case (Tallinn → Warsaw
by Lux Express). Matti: "Faster buses should be off by default."

**Decision.** A leg can be marked `alternative: true` in legs.yaml. Both routers leave such legs out unless asked
(journeys.py `Router(..., alternatives=True)`, router.js `opt.alternatives`), so the built maps are unchanged. Under
**Other date or time** the visitor can tick **Faster buses**; the browser then works the journeys out with them
(link: `.../fastbus`). "No buses" wins over it. The checkbox shows only on a network that has such legs (Europe: not yet).
gtfs_import.py now keeps the Flix/Greyhound legs to train-served places and marks them `alternative` instead of
dropping them. Alternative legs are not among "All connections"; a journey that uses one draws it.

**Why.** Trains are what the map is about, and buses everywhere turn small capitals into bus hubs (D-67, Columbus);
but a visitor who just wants to get there fast should be able to see the bus. Worked out in the browser, so no
extra maps to build.

**Consequences.** To make buses useful, Flix/Greyhound stops were added to 22 places (Toronto, Montreal, Ottawa,
Vancouver, Milwaukee, Charlotte, San Antonio …) and Detroit and Buffalo became hubs (Flix's Toronto buses start in
Detroit). With faster buses from Chicago 06:00 on Tue 24.11.: Toronto Wed 06:15 instead of Thu 19:43, Montreal and
Ottawa a day earlier, Washington Wed 00:50 instead of 13:10. The default maps: 508 of 510 capital journeys (5
origins × 2 starts) identical; Seattle → Madison 6 min faster by a new Milwaukee – Madison bus (a bus-only
capital, so an ordinary leg). The browser's timetable file grows ~121 → ~170 KB gzipped; the map page does not.
Next: mark European hand-entered buses (e.g. Tallinn – Riga – Vilnius – Warsaw) with `alternative: true`.

**Update 12.12.2026 (trip planner).** trip.html has the same **Faster buses** option (off by default; link `.../fastbus`;
trip.py `--fastbus`). First hand-entered European alternatives beside the Lux Express ones: Vitoria-Gasteiz <-> Bilbao
buses (~1 h; the train takes ~3 h with a change) - Madrid -> Bilbao arrives 14:13 instead of 15:53 when ticked.

## D-69 A stopover on one journey, worked out in the browser
**Date:** 25.11.2026 · **Status:** Accepted

**Context.** IDEA-21 step 3: visitors plan Interrail trips with stops ("2 nights in Vienna on the
way to Rome"). D-62 left stopovers out. Two ways were weighed: a stopover for the whole map (every
capital routed via the place – odd detours for capitals behind it, Helsinki → Tallinn via Vienna) or
for the one journey on screen.

**Decision (Matti, 25.11.2026).**
- *Stop over on the way …* under the itinerary: any place in the network (a search box over all
  ~200 places, not only the stops of the journey shown), 1–7 nights, and optionally when to go on;
  then *Show journey*. Only that journey changes; the map and the list stay.
- The rule (`Router.stopover` in journeys.py and router.js): the fastest journey to the stop with the
  settings on screen (date, start, change time, no ferries/buses, faster buses, night trains); the
  stay ends on the morning `nights` nights after arriving – the night counted from `night_point`,
  so arriving at 00:30 the night under way is the first; then the fastest journey on from the
  visitor's time, or the stop's morning departure (06:00, Budapest 05:00), boarded as from home.
  If nothing runs that morning, the wait just gets longer (the stopover shows the real number of
  nights). No alternatives (fewest changes / hotel nights) for a stopover journey.
- In the timetable a stopover row ("2 nights in Vienna", chip *Stopover*), the city text, a hotel
  mark on the map, a calendar entry; not counted as a change or a hotel night.
- A line above the itinerary compares: a stopover with going straight on the same settings
  ("45 h 40 longer than going straight (17 h 29)"); own settings (D-62) with the map's own journey
  of the same weekday ("7 h 12 longer than the map's journey"). The "+X h" line of the handover.
- The link keeps it: `#rome/via-vienna/n2/l0900` (place, nights, leaving time if not the morning),
  also after own settings (`#rome/2026-12-03/0900/via-vienna/n1`).

**Why.** One journey keeps the map honest (D-37: encourage, don't plan) and needs no new map
variant; the visitor asks a question about a trip they already have in mind. Any place, not only the
journey's stops, because a stopover often is the reason to go another way (Rome via Vienna, not via
Munich). Both routers carry the rule, so the shared cases (tests/router_cases.yaml, 8 new) keep
them together, although only the browser uses it.

**Consequences.** tests/check_pages.py stops over one night at the middle stop of a journey and checks
the row, the compare line, the link and *Remove the stopover*. 20 new texts × 7 languages
(Claude's translations, native check still open) and a guide bullet per language. Possible later: two
or more stopovers, a stopover for the whole map.

---

## D-70 Weekly run at 00:17 UTC, off the full hour
**Date:** 30.11.2026 · **Status:** Accepted (Matti)

**Context.** The scheduled run (`cron: "0 1 * * 1"`, D-29) started late: on 23.11. at 10:33 Finnish
time instead of 03:00, and on 30.11. it had not started by 10:00, so Matti started it by hand.
GitHub may delay scheduled runs when it is busy, most of all at the start of an hour.

We decided to run the weekly update on 17 past full hour to avoid rush in Github
`cron: "17 0 * * 1"` – Mondays 00:17 UTC = 02:17 in Finland in winter (03:17 in summer).

---

## D-71 A trip bar for the settings, filters by the map, the stopover beside the journey options
**Date:** 2.12.2026 · **Status:** Accepted (Matti, after trying the Hamburg map)

**Context.** The controls had grown one feature at a time: about 30 in six places, settings that change
the journeys mixed with filters that only change what is shown ("No hotel nights" next to "Night trains:
avoid"), the stopover far down under the itinerary, and visitors asking why the days are Tue, Fri, Sat
and Sun (UI review 1.12.2026, project doc UI-REVIEW-2026-12.md).

**Decision.**
- The bar above the map holds only settings: the day chips say what they stand for – the sampled
  Tuesday shows as *Mon–Thu* when Friday is sampled too (D-24), with a tooltip that explains the four
  days; an *Other date …* chip opens the date form and shows the own date and time while they are on;
  the time chips show the time (*morning 06:00*); night trains; *More: time, change time, ferries,
  buses …* (the D-62 form, still with its button).
- *No hotel nights*, *Include other cities* and *All connections* move to the row above the map,
  under the *How far in* slider.
- The stopover (D-69) is a *+ Stop over* chip after the journey options; its form opens right under
  them and closes once the stopover is worked out; the chip then reads *Via Vienna · 2 nights* and the
  settings bar repeats it with *Remove the stopover*.
- Element ids, links (#…/tue/…, /via-…/n2) and the router are unchanged, so tests/check_pages.py
  and old links work as before. Texts and user guides in all seven languages.

**Why.** One place for "how do I travel", one for "what do I want to see"; a stopover is another way
to do the journey on screen, so it belongs with the journey options. The day labels answer the
"why Tuesday?" question on the page itself.

**Consequences.** The sv, da, fr, it (and fi, de) texts are Claude's – a native-speaker check is
welcome. Still open from the review: one "Arrive within" filter instead of the slider + Day chips,
the list row wording ("Option: …"), a compact settings bar on phones, a shorter header. A Thursday
departure that reaches Friday-only trains is still only approximated by the Mon–Thu day.

---

## D-72 Usage counts per control (GoatCounter events)
**Date:** 4.12.2026 · **Status:** Accepted

**Context.** The UI review (UI-REVIEW-2026-12.md, D-71) asked which controls people actually use – the day chips,
*Other date*, the stopover, night trains, the filters. Page views (D-56) do not show it.

**Decision.**
- The page sends a GoatCounter **event** per control: `p=ui-<name>`, `e=true`, `t=<origin>` (e.g. `ui-day-fri`,
  `ui-night-avoid`, `ui-stop-apply`, `ui-more-open`, `ui-bahn-link`, `ui-list-pick`). Names are fixed English words
  in the template (`usageCounts()`), the same on every map; the map is the title.
- Each name at most **once per page view**, so the dashboard reads "page views in which X was used", not clicks.
- Only the control's name is sent – never what was typed or chosen (no search text, places, dates, times).
- Same rules as the visit count (`COUNTING`): only on github.io, not in automated browsers, not with Do Not
  Track / Global Privacy Control. Only real user input counts (`isTrusted`); a `<details>` opened by a link does
  not (it must follow a key or pointer press within 1.5 s).
- The names are also kept in `window.__uiEvents`; tests/check_pages.py checks that each control it clicks left its
  name. Nothing is sent from the test browser.

**Why.** A few weeks of counts show which controls earn their place before the next UI round (phone summary,
merging the hours slider with *Arrive by*) – with no more data than the page views already send.

**Consequences.** Events appear in the GoatCounter dashboard next to the pages (as paths starting `ui-`) and may
add to its totals; read page views from the map paths. Checked 4.12.2026 on a Hamburg build (Tue + Fri): page
check OK (2,319 journeys, every clicked control left its name); served as github.io with the counts caught: one
page view plus one event per control, a second click not sent again, the search sent as `ui-search` only.

---

## D-73 A backup schedule for the weekly run
**Date:** 7.12.2026 · **Status:** Accepted (Matti)

**Context.** Moving the run off the full hour (D-70) did not help: on 7.12. the 00:17 UTC run had not started by
09:30 Finnish time – the third Monday in a row (23.11. 7.5 h late, 30.11. never). GitHub says scheduled runs can be
delayed or, under heavy load, dropped; a dropped run does not fail, it just does not happen, so nothing alerts.
Night hours UTC are reported as the busiest.

**Decision.**
- A second schedule, `43 9 * * 1` (Mondays 11:43 Finnish winter time), as a backup.
- A first job `gate`: for a *scheduled* run it works out next week's Tuesday (as the lookup does) and looks for the
  commit "Weekly update: trains for the week of <Tuesday>" in the last 30 commits on main. If it is there, `go=false`:
  lookup and the US job are skipped, and so map, publish and deploy (they need lookup). Pushes and runs by hand
  always go ahead.
- So a late night run that arrives after the backup has run (or after a run by hand) does nothing either; and a
  backup that fires while another run is going waits for it (concurrency group) and then finds the commit.

**Why.** Catches a dropped night run the same morning without Matti, and costs one ~10-second job in a normal week.

**Consequences.** Limits: a Monday push run (pairs.txt, `--new` only) commits the same message and would make that
day's scheduled runs skip the full lookup – push pairs.txt changes on other days, or start a full run by hand. A
run held back by the page check commits nothing, so the backup tries again (as it should). Checked with actionlint.

**Update 8.12.2026.** The late 7.12. night run did arrive (~9 h late, after the run by hand) and failed only when
pushing: it had built from Friday's main and its commit clashed with that day's update. A run keeps the commit it
was triggered on, so the gate as first written (checking out that commit) would have missed it too. The gate now
checks out the default branch as it is when the gate runs.

---

## D-74 The same journey on the other travel days, under the journey options
**Date:** 8.12.2026 · **Status:** Accepted (Matti)

**Context.** IDEA-05: which weekday to travel? Each map already holds the journeys of every sampled travel day
(D-24: Tue standing for Mon–Thu, Fri, Sat, Sun), but a visitor sees only one day at a time. A mockup on the
Hamburg map (8.12.) showed how much it can matter: Hamburg → Algiers takes 106 h leaving Mon–Thu and 53 h leaving
on Friday (ferry days); Tunis 112 h vs 56 h.

**Decision (Matti).**
- Under the journey option cards (and the *+ Stop over* chip): *Same trip on other days* – one small chip per
  travel day the map was worked out for: the day (as on the trip bar), door-to-door time, a bar scaled to the
  slowest day, arrival (`→ Sa 17:00`); ★ on the fastest day; the day on screen framed like the trip bar's chips.
- Same start time and night-train choice as on screen; the fastest journey of each day (not the alternatives).
- A click travels that day (the same as the day chip in the trip bar). Shown whenever a map has two or more
  travel days; hidden with own settings (D-62) or a stopover (D-69).
- No new data: it reads the variants already in the page. Usage event `ui-day-compare` (D-72).

**Why.** It answers "when should I go?" where the question comes up – on the journey – and needs no extra build.

**Consequences.** 3 texts × 7 languages, one bullet in each user guide (and the US guide); the page check clicks
a day chip (tests/check_pages.py). Translations are Claude's – native-speaker check welcome.

---

## D-75 A trip planner page beside the maps (amends D-37)
**Date:** 11.12.2026 · **Status:** Accepted (Matti)

**Context.** IDEA-28: a common question in the Facebook groups is "are separate tickets cheaper than
Interrail, and if not, which pass?". Answering it needs a multi-city trip (start, cities with nights,
back home) worked out on our data, which D-37 ("not a journey planner") ruled out. Design:
IDEA-27-trip-planner-design.md in the claude.ai project (written as "IDEA-27" before that number was
found taken in the repo).

**Decision.**
- A separate page, `trip.html`: a sentence ("start from Stockholm, visit Paris, Milan, Vienna and
  Berlin, one night each, back to Stockholm") fills an editable list of cities and nights; the list is
  the real input. The eight maps stay as they are (D-37 still holds for them).
- It is a sketch and a rough price comparison, not a booking system: check and book elsewhere
  (bahn.de links per stretch, D-55).
- Matti's choices for v1: English only; leave each city at 09:00 by default, changeable per city;
  1 night when none is given, and a night is added when the arrival is at 22:00 or later (before the
  night point); the user's order is kept (suggesting a better order later); country of residence asked,
  defaulting to the start city's; adult 2nd class only; separate tickets at a simple guess (about
  €10 per 100 km) until a price-collecting system is built after v1; ferries and uncovered buses shown
  as "not included" with an estimate; the sentence is read by our own parser - never an LLM, since
  the list is there to fix mistakes.
- `Router.trip()` in src/router.js only: the weekly build makes no trips, so there is no Python twin;
  tests/trip_cases.yaml runs it in Node on networks loaded with the real load(). The single journeys it
  chains are the same code as the maps' (D-62).

**Why.** Reuses the browser router (D-62) and stopovers (D-69): any start city works because
router-data.js holds the whole network. A deterministic parser keeps the visitor's text in the browser
and the results testable.

**Consequences.** trip.py tries trips from the command line before the page exists. Next steps: pass
travel days and the cost comparison, the parser, then the page.

## D-76 Separate-ticket prices from Greenpeace's 2025 fare survey
**Date:** 11.12.2026 · **Status:** Accepted

**Context.** The planner's separate tickets were a flat guess (about €10 per 100 km, D-75). Collecting
our own prices would be a large job; Greenpeace CEE has already collected them: the cheapest train fare
on 142 European routes for 9 travel dates in three booking horizons (Ticket prices of planes vs trains -
a Europe-wide analysis, Aug 2025). Matti shared their datasheet.

**Decision.** fares_from_greenpeace.py turns the sheet into data/fares_rates.yaml (generated, not edited
by hand): per country the median €/km of domestic routes and of cross-border routes touching it, on our
own distances (straight line × route_factor between our places; routes to places we don't have are left
out), from fares bought a week or more ahead; a country with fewer than 6 fares falls back to its region,
a region to all routes. A domestic leg uses its country's domestic rate, a cross-border leg the mean of
the two countries' cross-border rates. The range is the 25th-75th percentile spread (×0.65-×1.45).
Trains leaving within a week of today cost ×1.22 - the median short-term (2-7 days) over mid-term (about a
month) ratio per route, as Matti asked. Greenpeace is credited with a link in the page footer and in "How
is this worked out?". The raw sheet is not kept in the repo (it carries no licence); only these
averages are.

**Why.** No point repeating Greenpeace's work. Country rates catch the big differences (cheap east,
dear west, Britain dearest) that a single rate missed.

**Consequences.** The rates are cheapest-fare medians, so a real booking is often dearer - hence the
range and "check before you buy". To refresh: run the script on a newer sheet. Places in the survey
that we lack (e.g. Salzburg, Graz, Cluj) could be added as aliases to use more of it.

## D-77 Youth and senior travellers in the trip planner; 1st class left out
**Date:** 11.12.2026 · **Status:** Accepted

**Context.** The planner compared passes and separate tickets for an adult in 2nd class only (D-75, Q-7).

**Decision.** A "Traveller" choice: adult (28-59), youth (12-27), senior (60+), 2nd class. The pass price is
Interrail's 2026 list price for the age group (CFR Calatori's list for adults, HZPP's for youth and senior;
their adult columns agree). Separate tickets: the adult rates (D-76) × a flat factor - youth 0.75, senior
0.9 - a rough guess shown as such in "How?", applied to the ticket, not to a night-train berth. The choice
is kept in the trip's link (an extra last part, only when not adult; older links still open as adult).
1st class is left out for now (Matti): there is no data for separate 1st-class tickets.

**Why.** Youth and seniors ask the same question in the FB groups, and the pass prices are exact. Real
youth/senior discounts on ordinary tickets differ by country and often need a railcard, so a single
factor is the honest level of detail for now.

**Consequences.** Per-country youth/senior rules could replace the factors later; 1st class would need
1st-class fares and 1st-class reservation fees. Next: the cheapest route (up to a day slower, hotel
nights on the way counted at a rough price).

## D-78 The cheapest route in the trip planner
**Date:** 11.12.2026 · **Status:** Accepted

**Context.** The planner showed the fastest route only. People planning a cheap holiday (Matti's example:
Stockholm to Rome) want the cheapest way that is still sensible.

**Decision.** The trip is also worked out without trains that need a paid reservation (a known fee in
data/fares.yaml; a stretch with no other train keeps them), with the fewest hotel nights (search
objective fewest_hotels), and both. Each way is priced as the ticket comparison does - the best option
plus the ferries and buses no pass covers - plus €60 (Matti: a cheap bed) for every night the route itself
adds. A way is suggested when it is home at most a day after the fastest (Matti) and saves at least €20
(Claude's choice, in fares.yaml: €9 for 18 h longer is not worth it); routes that pass the same place
twice on one stretch are dropped (a night train out and back instead of a hotel). The page shows the
fastest plan at once and the comparison right after it ("Show the cheaper route"); the choice is kept in
the link. A way is skipped when it cannot differ: no fee train on the fastest route, or no night added.
From A to B with no stops can now be planned. Router: opt.skip (constructor), opt.objective and
opt.fallback (trip) - JS only.

**Why.** A few alternative searches give honest, checkable alternatives in the router we have; a real
lowest-price search would be a much bigger change. Our network holds mostly fast trains (the lookups ask
for direct trains between hubs), so a cheaper route shows up only where the data has one: from Stockholm,
6 of 47 capitals (11.12.2026), e.g. Prague (a night on the overnight train instead of a hotel) and Monaco
(no TGV). Stockholm to Rome: none - Milan to Rome has only Frecciarossas in our data.

**Consequences.** Slower, cheaper lines in pairs.txt (Italian Intercity, regional routes) would give it more
to find. The comparison roughly doubles the work for trips with fee trains; it runs after the plan is shown.

---

## D-79 The trip planner in seven languages
**Date:** 13.12.2026 · **Status:** Accepted

**Context.** The maps are in seven languages (en, fi, sv, da, de, fr, it); trip.html was English only.

**Decision.** trip.html gets a language menu in the top right corner. Its texts are in `data/i18n/trip/<lang>.yaml`, English the master; a text missing in a language shows in English. A value with `one`/`other` is chosen by the number (`Intl.PluralRules`). The language comes from `?lang=` in the address (not the `#` link, where residence codes such as `fi` would clash), else the visitor's last choice, else the browser's language, else English. Place names show as on the maps (names.yaml, D-50); country names and weekdays come from the browser (`Intl`). Links, slugs and routing keep the English place keys. Interrail pass names stay English (Interrail's own names). The sentence box still reads English only, and the page says so in each language.

**Why.** One page for everyone, like the maps. A separate folder keeps the maps' own `check_i18n.py` as it is. fares.js keeps its English notes for trip.py and adds the same notes as keys (`noteKeys`) for the page.

**Consequences.** New page texts need a key in en.yaml and ideally in the six other files. The translations were written by Claude; native speakers should check them. Next: the sentence reader in other languages (step 3), one language at a time – Swedish and German first, then Finnish.

## D-80 No "with a bike" option: Transitous' bike data is too patchy
**Date:** 16.12.2026 · **Status:** Accepted

**Context.** Matti asked whether the trip planner could show trips on which a bike can be taken along.
Transitous (MOTIS) has the means: the plan query takes `requireBikeTransport=true`, and every leg in the
answer carries `bikesAllowed` (true/false) and `reservation` (NONE / COMPULSORY / …). To see how well the
data fills these in, one weekly lookup (week of 22.12.2026) counted them per timetable feed, each trip once.

**Findings.**
- Bikes: only a few feeds fill the field in - the Netherlands (OpenOV: 1,783 of 2,004 trips "yes"),
  Denmark (Rejseplanen: 1,194 of 1,295), Czech Republic (CZPTT: 393 of 559), Finland (digitraffic: 418 of
  518), Berlin (VBB), Lithuania (LTG Link), the Provence TER. The big long-distance feeds say "no" to every
  trip: Germany (DELFI: 3 "yes" of 6,472), SNCF, Trenitalia, SBB, ÖBB, Renfe, SJ - although many of their
  trains do take bikes. `bikesAllowed: false` there means "not filled in"; the API has no "unknown".
- Reservations: closer to useful. "Compulsory" is set for Trenitalia's EC / Frecciarossa, SNCF's TGV /
  OUIGO / ICE, Eurostar, Nightjets (ÖBB, Czech, Slovak), Norway's long-distance trains, Romania's IR-N,
  FlixBus and BlaBlaCar - in line with data/fares.yaml. But Renfe's AVE and SJ show "none" throughout,
  so the field cannot replace the hand-made fee rules.

**Decision.** No bike option in the planner or the maps. The counting code was removed again after the
one run (it added some 230 lines to every lookup log).

**Why.** A bike option would work in five or six countries and wrongly say "no bikes" across Germany,
France, Italy, Switzerland and Spain - worse than no option. Filling the gaps by hand is far too much work.

**Consequences.** Recheck in about a year (the feeds improve; the counting is easy to bring back from
git: commit a45a4b9 "Lookup: count what Transitous says about bikes and seat reservations"). The
reservation field could later be used to check fares.yaml (trains marked compulsory but given no fee
by our rules) - not done now.

**Update 30.12.2026 (asked again, now with data/bikes.yaml).** Matti asked whether the rules by train
type in `data/bikes.yaml` (D-93) could give the legs a `bicycles: yes/no` and trip.html a "bicycles
allowed" filter. Tested without changing anything: `Claude outputs/bike_filter_test.py` sorts every train
departure by country and train name with a draft rule table read from bikes.yaml (main `3e32640`; a quick
reading, not checked rule by rule) and routes from Helsinki and Berlin to every capital (Monday 11.1.2027).
- Of 27,063 train departures: yes 24 %, most trains 25 %, some trains of the type 35 %, no 11 %, not to be
  told from the name 4.5 %. The "some" are mostly ICE (7,045 departures): bikes.yaml says about 55 % of
  the ICE services, by the kind of ICE, and legs.yaml says only "ICE". Not to be told: Swedish trains
  named by a number only (SJ or Norrtåg), "RJ" in Czechia (RegioJet or ČD's railjet).
- As a filter it either breaks the planner or hardly filters. Only yes/most trains: 36 of 48 capitals are
  reached from Helsinki, 32 of them over 12 hours slower (Helsinki - Paris 195 h, by way of Ireland). Only
  the "no" trains removed: 44 are reached, and 40 of those journeys still ride a "some" or unknown train
  or a bus. From Berlin: 36 and 23; 44 and 40.
- legs.yaml holds the fastest trains; with a bicycle one often takes slower ones, and most of those are
  not in it. bikes.yaml has no rules for ferries and buses.

Matti, 30.12.2026: the bicycle data is still too patchy - "The promise is to give exact routes and times.
With the current data we cannot really do that." The decision stands. Instead the trip planner's intro
links to the bicycle and dog pages on the blog (D-92, D-93): a link, no filter and no promise.

What would change it: "bicycles allowed" per train in the timetable feeds (the feed publishers' matter
more than Transitous'), and slower trains in legs.yaml. For later: Transitous' answer names the operator
(an agency name, in MOTIS's API description - not checked against a live answer) and the train number.
The lookups never read the operator (`label()` in src/transitous.py reads the display name and the
route's and the trip's short names), and they drop the number where an entry holds a day's departures
(`service_type()` in add_leg.py: "ICE 27 ICE 1027" becomes "ICE"). Keeping the operator would tell SJ from
Norrtåg and RegioJet from ČD. Which kind of ICE runs is in no field.

## D-81 The timetable lookup skips holiday weeks
**Date:** 17.12.2026 · **Status:** Accepted

**Context.** The lookup samples next week's Tue, Fri, Sat and Sun. The runs from 14.12. sampled 22., 25., 26. and 27.12.2026: Christmas Day and Boxing Day. Many trains don't run then, so they were stored as not running on Fridays or Saturdays at all - of the departures looked up from 14.12., only 59 % run on Fridays and 63 % on Saturdays, against 72 % on Sundays (Matti noticed Belgrade - Subotica: no trains on any of the four days).

**Decision.** `lookup_week.py` picks the week: next week, or the first later week with no holiday in it (24.-26.12., 31.12., 1.1., 6.1., 1.5., Good Friday to Easter Monday, Ascension, Whitsun). add_leg.py uses it when no `--date` is given, and the workflow uses it for the lookup, the maps' dates and the "Weekly update: trains for the week of ..." check. In December 2026 that is the week of 12.1.2027.

**Why.** A holiday timetable is not a typical week. Skipping a week costs nothing: Transitous has the new timetable year a month ahead.

**Consequences.** The weekly runs of 21.12., 28.12. and 4.1. find "week of 2027-01-12" already done and skip (D-73). The data looked up from 14.12. stays wrong on Fridays and Saturdays until the lines are looked up again for 12.1.2027. Other holidays (national ones, e.g. 17 May in Norway) are not in the list.

## D-82 The project's licence: GPL, version 3 or later
**Date:** 24.12.2026 · **Status:** Accepted

**Context.** The repository is public but had no licence, so nobody else had permission to copy, change or share the code. CONTRIBUTING.md invites people to do just that.

**Decision.** GPL (Matti), version 3 or later: `LICENSE` holds the text, README *Licence* lists the third-party material with its own terms. Contributions come under the same licence; no separate contributor agreement.

**Why.** Anyone may use and change the project, and whoever distributes a changed version must share its source under the same terms. "Or later" is the FSF's usual wording and leaves room for a future version.

**Consequences.** Contributors keep their copyright, so moving to another licence later would need their consent too.

## D-83 Pull requests are checked automatically, without write access
**Date:** 24.12.2026 · **Status:** Accepted

**Context.** The workflows ran only on a schedule, by hand, or after a push to main. A mistake in a pull request would have shown up only after the merge.

**Decision.** `.github/workflows/check-pr.yml` runs on every pull request to main, in two jobs. *tests*: the unit tests, the pre-commit hook on exactly the pull request's changes, and check_i18n.py. *map*: builds Hamburg for one day with an evening start, then the page check and the router check. It has no lookup, commits nothing and publishes nothing.

**Why.** A pull request brings its own code, and the check runs it. So the event is `pull_request`, not `pull_request_target`: GitHub gives a fork a read-only token and no secrets. The workflow asks only for `contents: read` and leaves no token on disk. The hook is reused so that the data rules live in one place.

**Consequences.** New pairs.txt lines are checked for form only; whether Transitous has the train is seen after the merge. A pull request can change the workflow and the tests themselves, so a green check is not a review. The other maps are built only in the full run.

## D-84 The Interrail Plus Pass in the ticket comparison
**Date:** 27.12.2026 · **Status:** Accepted

**Context.** Since 2026 Interrail sells a Global Plus Pass (beta): a Flexi pass for 5 or 7 travel days in
a month on which most seat reservations cost nothing when they are booked through Interrail, with three
"credits" for the dear ones. The trip planner answers "pass or separate tickets, and which pass?", so this
pass belongs in its table (IDEA-33).

**Facts** (read 27.12.2026).
- Prices, 2nd class, adult / youth / senior: 5 days €417 / €338 / €385, 7 days €480 / €385 / €442 – the
  Flexi price + €99 throughout (the Interrail shop, Matti's screenshots).
- Three credits per pass; past them a reservation is paid as with any pass (Plus Pass purchase conditions,
  version 4, 1.5.2026).
- Interrail's table of carriers (plus.interrail.com/en/global-plus-pass): one credit – Eurostar, the ICE
  Germany – France, EuroCity Switzerland – Italy, SNCF's international trains (two in 1st class France –
  Italy); "0 or 1, depending on demand" – SNCF's trains inside France, Nightjet and European Sleeper seats;
  no credits – ÖBB, SNCB, ČD, DSB, DB, MÁV, Trenitalia, NS, PKP Intercity, SŽ, RENFE, SJ, Vy Tåg,
  Snälltåget, SBB; HŽ, CFR and ZSSK on international trains only.
- Not covered: couchettes and sleepers, paper reservations, and any train Interrail's own system cannot
  reserve (so nothing changes in Portugal, Norway, Finland, Greece, the Baltic countries …).

**Decision.**
- data/fares.yaml: two passes with `plus: true, credits: 3`. A fee rule gets `plus: 0` (the reservation
  is included), `plus: 1` (included for one credit) or no `plus` (the Plus Pass changes nothing).
- Trains inside France count as included (Matti); Nightjet, EuroNight and European Sleeper seats as one
  credit; OUIGO keeps its fee, now a rule of its own (whether a Plus Pass can reserve one is not checked).
  A fee that is a guess "as" another train's takes that train's `plus`.
- src/fares.js: a Plus Pass's days are chosen as a Flexi pass's, with included reservations at nothing;
  then its credits go to the reservations that save most (`spendCredits` tries every set – a trip has a
  handful) and the rest are paid. The option's kind is `plus`.
- A Plus row is shown only when the pass would save a reservation fee on the trip – otherwise it is the
  Flexi pass + €99. Under its name: reservations included, credits used, reservations still to pay. A
  paragraph in *How is this worked out?*.

**Why.** With Eurostar or TGVs across a border the Plus Pass can be the cheapest answer (Amsterdam – London
– Paris – Barcelona – Milan – Amsterdam, May 2027: Plus 5 days €417, against Flexi 4 days + one day's
tickets €471); without such trains it is not, and the table shows that by its price. One more key on the
rules keeps the fee data in one place and one form.

**Consequences.** A beta product: prices and terms can change – recheck with the yearly check (DATA-12).
Not modelled: whether a reservation can still be had through Interrail, the "depending on demand" rule, a
child's Plus Pass (about €99; free on the ordinary pass), 1st class, the Italy and Germany Plus Passes,
whether a sale (`sale_pct`) applies. Four texts × 7 languages (Claude's translations). Four cases in
tests/trip_cases.yaml.

## D-85 Tickets bought early or late, and the break-even
**Date:** 27.12.2026 · **Status:** Accepted

**Context.** The separate-ticket rates are the cheapest fares found a month or more ahead (D-76); only
trains leaving within a week of today were priced higher (×1.22). A pass is most useful in the other
case – deciding on the way – and "it depends on when you book" is how the answer to "pass or tickets?"
usually begins (IDEA-34). A peer calculator (railcalc.pages.dev) gives exactly that as its third verdict.

**What buying late costs** (read 27.12.2026).

| Source | Compared | Ratio |
|---|---|---|
| Greenpeace's 2025 sheet (our rates) | 2–7 days ahead / a month ahead, cheapest fare, 127 routes | ×1.22 (median) |
| priceoftravel.com, 15 routes, March 2014 | a week / a month ahead | ×1.18 (median) |
| same | the next day / a month ahead | ×1.71 |
| same | the next day / three months ahead | ×2.21 |
| UTK, Poland's rail regulator, Feb 2026 (as reported by railmarket.com) | Warsaw – Kraków, 1 day / 30 days ahead | ×3.3; London – Birmingham "more than tripling" |
| zug-ticket-kaufen.de 2026 against our German rate | 11.3 ct/km 1–3 days ahead / 2.81 ct/km | ×4 (distances may be counted differently; our rate rests on 12 fares) |

A week ahead is about ×1.2 – two sources agree, so the existing factor is right for what it measures.
The day before is about ×1.8 against our rates, and ×3 or more on some routes.

**Decision.**
- An option *Tickets bought*: *early (a month or more ahead)* – as before, the default – or *late (the
  day before or on the day)*. Link part `late`; `trip.py --late`.
- data/fares.yaml `separate.late_factor: 2` (Matti) and `late_high: 3.3`. Late: every separate ticket
  × 2, not a berth, not a ferry cabin. It replaces the within-a-week factor, which stays for *early* and
  is now worded "bought a few days ahead".
- `F.verdict()` works the trip out both ways, and under the table the page says one of three things: a
  pass is the cheapest option either way; separate tickets are, even bought late; or it depends, with
  both prices.
- The break-even: the factor on the cheapest fares from which a pass is the cheapest option, found by
  halving between 1 and `late_high`. Shown with "it depends", and with "separate tickets" when it lies
  between 2 and 3.3.
- The cheapest-route comparison (D-78) prices its routes the chosen way.

**Why.** The break-even comes from the trip itself, so the answer does not hang on whether 2 is the right
number: the factor only decides which sentence is shown. A dearer ticket never makes separate tickets
better against a pass, so there is one break-even to find.

**Consequences.** The 2014 sample is old and the 2026 figures are single routes: a better source for
last-day fares is welcome. Eight texts × 7 languages (Claude's translations); `howto_7` is a sentence
longer. Layout: the option has a row of its own under its label; a select can no longer widen the options
block, and the ticket table's headings wrap – in Finnish and German the table was wider than a phone
screen before. Five cases in tests/trip_cases.yaml.

## D-86 Saved trips in the visitor's own browser ("My trips")
**Date:** 28.12.2026 · **Status:** Accepted

**Context.** Interrail took its web Trip Planner offline on 4.5.2026. In the thread announcing it
(community.interrail.com, read 27.12.2026) users missed three things: the map, the link that could be
shared without an account, and their plans – the tool kept no copy, so routes people were working on
were lost. The trip planner has the first two. Opened from a phone's home screen it starts empty, and
there is no address bar or bookmark to get back to a trip (IDEA-35).

**Decision.**
- *Save this trip* beside *Add to calendar* and *Share*: a name is offered (the places in order and the
  first day) and can be changed; Enter or *Save* keeps it.
- *My trips* under the sentence box, shown when something is saved: a click opens the trip and plans it
  again, × removes it. Open on the start view, folded when the page opens on a trip.
- Kept: the name, the trip's link part and the day it was saved – in `localStorage` under `mp-trip-saved`,
  the newest first, at most 30 (the oldest falls off). Saving the same trip again renames it.
- The explicit list, not only "the last trip" (Matti).
- `src/trip_saved.js` holds the list's rules and is tested in Node; the page reads, writes and draws.
  What is read back is checked – the shape, the characters a trip link can have, the lengths – and names
  are put on the page as text, never as HTML.
- Nothing is sent anywhere, and saving is not counted in GoatCounter.

**Why.** The link already holds the whole trip, so saving is a name and a link: no new format, no
server, no account, and "nothing you type leaves your browser" stays true. The store can be changed by
the visitor, by another tab, or by any other page under the same github.io host, so it is read as
untrusted text (D-47 thinking).

**Consequences.** The list belongs to one browser on one device; clearing site data or a private window
loses it, and a browser may drop the storage of a site not visited for long (Safari is said to; not checked). What is saved is the
request, not the result: opening it plans the trip again on the current timetables. A saved trip whose
place has left the map says so instead of opening. A second open tab follows what the first saves.
Nine texts × 7 languages (Claude's translations). 12 tests (tests/test_trip_saved.py).

## D-87 Places east of the maps' Europe ("far"), and Ankara - Tehran
**Date:** 28.12.2026 · **Status:** Accepted

**Context.** Matti added the Ankara - Tatvan - Van - Tehran trains (Van Gölü Express, buses round Lake Van, the Iranian sleeper 427/426). Every map is fitted to the places it reaches; with Tehran (51.4° E) the maps would end at about 55° E instead of 36° E, a third wider, and Europe a quarter smaller on every map. The land outline also stopped at 50° E.

**Decision.** A place may have `far: true` (Tatvan, Van, Tehran). The maps and the trip page leave such places out when they choose their extent (`make_map.fit`), so Europe keeps its size; the places are still projected, routed, priced and listed like any other. On the maps a line to them runs off the east edge; on the trip page the map pans and zooms to them. The land outline (data/basemap.geojson) now reaches 56° E: Kazakhstan, Russia, Iran, Azerbaijan and Saudi Arabia re-clipped from Natural Earth 1:110m, and Turkmenistan, Uzbekistan, Qatar and the UAE added; the other 58 countries are unchanged. Tehran is an ordinary place, not a capital (the maps are about European capitals), with `tz: Asia/Tehran`. Iran is not in Interrail (`cover: none`).

**Why.** The trains are real and the trip planner can use them; the maps are about Europe and should not shrink for one route.

**Consequences.** The Tatvan - Van buses are an estimate (every 2 h, 07:00-19:00, 2 h) until real times are found; the Lake Van ferry has no timetable. The Van Gölü Express counts as a night train with a berth fee. Separate-ticket prices in Iran use the all-Europe average rate (no Greenpeace routes there) - probably too high.

## D-88 When the pass starts: the planner does not choose the day
**Date:** 28.12.2026 · **Status:** Accepted

**Context.** A Global Pass covers one travel day out of the country of residence and one back, with as many trains as it takes on each (FIX-40). Two cases came up where travellers do something cleverer than the planner (Matti, 28.12.2026):

- *The journey out takes two days* (a night on the way before the border). The planner puts the first day on the pass and gives the second day's home-country trains a ticket of their own. In practice people buy a ticket for the first day and start the pass on the second.
- *Starting from Helsinki.* Finnish travellers usually start their pass only in Stockholm: a separate ticket Helsinki - Turku costs less than a day of Interrail.

**Decision.** The planner is left as it is. It does not work out the best day to start the pass, and it does not swap which of two days in the home country goes on the pass. A visitor who wants the exact sum starts the trip where the pass starts (Stockholm instead of Helsinki, or the town of the second day).

**Why.** The comparison is rough on purpose (D-75): it answers "a pass or separate tickets, and which pass", not how to use the pass to the last euro. The common case is already close: with a Flexi pass the planner puts the dearest travel days on the pass and prices the others as separate tickets, so a cheap first day such as Helsinki - Turku is bought separately whenever that is cheaper. What is missing is only the two-day journey out (always the first day on the pass) and the starting day of a continuous pass, and both are rare next to the size of the other estimates. Considered: trying both days and keeping the cheaper - more rules in fares.js for a few euros' difference.

**Consequences.** For a journey out or back over two days the sum can be a little high. The note under the comparison says that the pass covers only one of the days; it does not say which is better. If visitors ask, the cheap fix is a sentence in the note or the "How is this worked out?" text ("you can also buy a ticket for the first day and start the pass later"), not a new calculation.

## D-89 A short workflow for the trip planner alone
**Date:** 28.12.2026 · **Status:** Accepted

**Context.** There are two products on one site: the maps and the trip planner. The only way to publish either was the map workflow (`update-map.yml`): lookup, eight maps, publish - about 57 minutes (28.12.2026), also for a one-line fix to trip.html (Matti). trip.html does not depend on the maps: `make_trip.build` makes it in a second from `data/` and `src/`, and it was being built eight times, once in every map job. It needs the looked-up timetable data, but that is committed (`data/legs.yaml`) by every successful run, so a change to code alone needs no lookup. The obstacle is GitHub Pages: a deployment is one bundle, the whole site, so a trip-only update must publish the maps again, unchanged.

**Decision.** A second workflow, `update-trip.yml` ("Update trip planner"), with the work in `publish_trip.py`:

1. tests; 2. find the newest bundle that was really published (an unexpired `github-pages` artifact from `main` whose run's `deploy` job succeeded - from either workflow); 3. download and unpack it; 4. check it; 5. build the trip page into it; 6. look once more that no newer site was published meanwhile; 7. publish.

It refuses, and publishes nothing, when a map update is running or waiting; when no bundle is left; when the bundle lacks a page or a page is cut short; when `router-data.js` built from the commit is not byte for byte the published one; when building changed a file that is not the trip planner's own (`trip.html`, `trip-sw.js`, `trip.webmanifest`, `wiki-*.json`, `trip-*.png`). When the trip page is already the published one it publishes nothing either.

Both workflows keep their bundle 45 days (`retention-days`; the default is 1). The new workflow has a queue of its own (`update-trip`), reads the repository and earlier runs' artifacts (`actions: read`) in its first job and may publish only in its second (`pages: write`, `id-token: write`); it never writes to the repository.

In two stages: first it starts only by hand, with a dry run as the default (everything except publishing; the summary lists what would change). After a dry run and a real run have gone well, the triggers in the file are switched on: a push to `main` that touches the trip planner's own files, and the end of every map update.

**Why.**
- *The bundle from an earlier run, not the live site or a `gh-pages` branch.* Fetching the live pages needs no permission, but the CDN may serve an older copy for some minutes after a publish - old maps could go back up. A `gh-pages` branch would let each workflow commit only its own files, but changes how the site is published and gives the publishing job write access to the repository.
- *Its own queue, and stepping aside, instead of the map update's queue.* In one queue the two could never overlap, but a queue holds one waiting run: a trip run arriving would push a waiting map update (a pairs.txt push) out, and its lookup would be lost until the next one. `queue: max` (GitHub, May 2026) keeps every waiting run, but then several pairs.txt pushes in a row would each get an hour-long run instead of the newest replacing the others. So the trip run has its own queue and does nothing while a map update is running or waiting. The jobs are capped at 10 and 5 minutes and a map update takes far longer, so a trip run cannot start before a map update and finish after it; the second look (step 6) covers a map update that publishes in the last minute.
- *A map update publishes the trip page of the commit it started from.* If the trip planner changed on `main` while it ran, the site would go back to the older trip page. Hence the second trigger of stage 2: after every map update a trip run puts the newest trip page back, or finds nothing to do.
- *The data must be the published data.* The trip page reads `router-data.js`, and so do the map pages. Publishing new data under old map pages (or a new trip page over old data) could break either; comparing the file is cheap and exact, and when it differs the answer is always the same: the maps need building.
- *The checks in a script with tests, the workflow thin.* A workflow file cannot be tried on a branch (it runs from `main`); a Python file can. tests/test_publish_trip.py covers every refusal.

**Consequences.**
- A change to `router.js`, `page_common.js`, `router_data.py`, `journeys.py` or the data still needs *Update map* - as before.
- A hand edit to `places.yaml` or `legs.yaml` without a map update blocks trip updates until the maps are built (the message says so).
- If nothing is published for 45 days, the next trip update fails with "run *Update map* once". The longest gap in sight is five weeks: in spring 2027 four holiday weeks in a row give the weekly run the same week to look up, and it then does nothing (FIX-39).
- Bundles are about 10 MB each (28.12.2026); 45 days of them is some hundreds of MB of artifact storage.
- Possible later, not built: publishing the previous site again from its bundle, should a bad update go out.
- trip.html still has no browser check in either workflow (IDEA-28 step 7): the unit tests are its guard.
- The tests take about 6 seconds longer (tests/test_publish_trip.py reads the whole network once).

## D-90 Combining saved trips into one journey
**Date:** 28.12.2026 · **Status:** Accepted

**Context.** A long journey is best planned in parts (Matti): a trip of ten or more cities takes long to
work out and is hard to edit. With *My trips* (D-86) the parts can be saved; what was missing is a way to
put them together (IDEA-37).

**Decision.**
- In *My trips*, when two or more trips are saved, each has a checkbox, and under the list is *Combine the
  ticked trips*. Beside the button: what to do, or - with two or more ticked - the places of the combined
  trip and its first day.
- Order: the lowest ticked trip in the list comes first, the highest last (Matti). The list has the newest
  first, so parts saved in the order travelled combine in that order.
- Where one part ends and the next starts: a stop of one night, to be changed in the list like any other.
  When the two places differ (one part ends in Rome, the next starts in Palermo), both become stops of one
  night and the planner finds the way between them.
- Dates are not looked at (Matti: people do not bother with exact dates in the parts). The date is the
  first part's - and so are the start time, "go on at", night trains, country of residence, traveller,
  tickets early or late, ferries, faster buses and "cheapest". Each stop keeps its nights and its own
  leaving time.
- The combined trip goes into the list and is *not* planned: the page says which places got a night and
  asks for *Plan the trip*. The address changes only then, as with any edit. A result on the page greys out.
- The parts stay in *My trips*; the combined trip is saved only with *Save this trip*.
- `split` and `combine` in `src/trip_saved.js` work on the links alone and are tested in Node; the page
  ticks, shows and loads. Nothing is sent or counted.

**Why.**
- *Ticks, not "all saved trips".* The list holds up to 30 trips: other journeys, and two versions of the
  same part. Combining everything would mean removing the rest first.
- *One night at the joint.* A saved part has no nights for its last place, and the days between two parts'
  dates are not to be used. One night is what a "via" city gets in a sentence; 0 would read as a change of trains.
- *Not planned at once.* The joint nights are a guess to check first, and the long trip is the slow one:
  it is worked out once, when asked.
- *The first part's settings.* One trip has one set of settings; the part that gives the date gives the
  rest. The other choice was the settings on the page, which would depend on what was opened last.

**Consequences.**
- The order follows the list. Saving a part again (a new name, or after an edit) moves it to the top (D-86),
  so it would then come last; the line beside the button shows the order before anything is combined.
  Moving trips in the list is not built.
- Parts that are round trips from home combine into a trip that passes home in the middle (Helsinki - … -
  Helsinki - … - Helsinki). The home-country rule of the pass (one journey out, one in) was written for a
  trip that leaves home once; what the ticket table says for such a trip is not checked.
- A part whose place has left the map cannot be combined (the page says so, the button stays off).
- A combined link over 2,000 characters - far more places than a trip has - is refused, as it could not be saved.
- Five texts × 7 languages (Claude's translations). 6 more tests (tests/test_trip_saved.py, 18 in all).

## D-91 The Eurostar check-in only for trains to or from Great Britain
**Date:** 29.12.2026 · **Status:** Accepted

**Context.** D-36 gave every Eurostar a 60 min check-in because "Eurostar's passport control is
unpredictable". Since the Thalys trains became Eurostar, most Eurostar entries in legs.yaml are not London
trains: 81 of the 127 `EST` entries do not touch Great Britain (Paris - Brussels - Amsterdam / Köln), and
they too needed 60 min before boarding (seen while checking a finding of Gemini's review, FIX-43, FIX-44).
Eurostar's own page (eurostar.com, travel info - check-in, read 29.12.2026): passport and luggage checks
are for journeys to and from London; between Belgium, France, the Netherlands and Germany there is no
check-in, one should be ready to board 5 min before departure (10 at Paris Gare du Nord).

**Decision.** `eurostar_checkin` (60 min) applies only to a Eurostar whose leg starts or ends in Great
Britain (`country: GB` in places.yaml). Any other Eurostar is boarded like any train: the ordinary change
time, or the station's own (Paris 60 min as before). The rule is `uk_eurostar()` in journeys.py and
`ukEurostar` in router.js; the page's footer and the method text say "Eurostar to or from London".

**Why.** The 60 minutes are for the border, not for the train's name (Matti, 29.12.2026: "valid").
Without this the maps missed good connections through Köln and Brussels for no reason.

**Consequences.**
- Measured with the Python router, 8 starts x their start times on 12.1.2027: 14 of 4,530 journeys
  change, none arrives later. 10 arrive 16 - 107 min earlier (Berlin 06:00 - Paris 46 min via Köln, and
  Bordeaux, Toulouse, Nantes, Montpellier, Rennes, Tours behind it; Helsinki - Brussels 60 min; London -
  Rotterdam 47 and 107 min with a change in Brussels), 4 arrive at the same time by other trains.
- 97 of the 428 Eurostar departures in the network keep the check-in; router.js marks exactly the same ones.
- A leg is judged by its own two places. A Eurostar leg entered between two places on the Continent is
  boarded without a check-in also when the train itself comes from London (Lille - Brussels on a London
  train): there the traveller does not pass the British border.
- D-36 stays for the rest (change 20 min, ferry check-in 45 min, the 60 min for London trains).
- The footer text changed in 7 languages (Claude's translations).
- tests/router_cases.yaml: 2 new cases (no check-in on the Continent; from Great Britain too), the two
  older Eurostar cases now go to Great Britain; tests/test_journeys.py likewise.

## D-92 Dog rules as data: data/dogs.yaml, and a blog page made from it
**Date:** 29.12.2026 · **Status:** Accepted

**Context.** What does it take to bring a dog on a train? Matti collected it with Claude on 29.12.2026 for
17 countries and 14 international trains: which trains, small and large dogs, ticket and price, where to
buy. The starting point was Seat61's page (seat61.com/dogs-by-train.htm), then each railway's own page;
whatever could not be checked is marked `< to be checked >`, never guessed (Matti). It was a spreadsheet
first, then a *page* on the blog – easy to share, and it brings readers to the blog (Matti). Where does the
information live from now on – a Markdown file in the repository (Matti's question)?

**Decision.**
- `data/dogs.yaml` is the master copy (D-02) (Matti, 29.12.2026: "YAML is a better choice"). One entry per
  country or train with the same fields in each, plus `status` (how it was checked), `checked` (when) and
  `src` (which pages, from a `sources` table).
- `src/make_dogs.py` makes the blog page from it: `out/dogs-page.html`, not committed, pasted into Blogger
  by hand. It is not part of the site or of any workflow.
- New information: Matti tells Claude, and Claude changes the YAML and makes the page again (Matti,
  29.12.2026). The spreadsheet is not kept up.
- The spreadsheet's column of what Seat61 says about each country is left behind: not stored and not on the
  page, which credits and links Seat61 (Claude's proposal).

**Why.** In a Markdown table a country is one very long line, so any change shows as the whole row; in YAML
a price is one line, with a date beside it. The page, a readable list or a note in the trip planner can all
be made from one file. The spreadsheet could not stay the master: its export keeps only the first link of a
cell, so the sources would not survive (seen 29.12.2026). Seat61's wording is theirs (CONTRIBUTING.md: no
texts from other sites); the rules are the railways'.

**Consequences.**
- The page on the blog is a copy. It changes only when the HTML is pasted again (README, *Dogs on trains*).
- A link to the page ends in an anchor made from the entry's key (`#france`, `#nightjet`): renaming a key
  breaks links people have shared. `tests/test_dogs.py` lists the anchors that are out there.
- The page made from the YAML is the page made from the spreadsheet, except that two links to one address
  now have the same words (checked 29.12.2026; 327 cells read back equal).
- 76 details were `< to be checked >` on 29.12.2026 (all of Greece; SJ's and NS's own pages were not read).
  Prices are those read that day – the NS one is from its 2026 list. Nothing checks the railways' pages by itself.
- The texts are typed from other people's pages: `check()` refuses a file with a missing field, an unknown
  source or a link that is not https, and the page escapes every text (25 tests; as D-47).
- Not in the trip planner. A dog note per country there would be a new idea.

## D-93 Bicycle rules as data: data/bikes.yaml, its page made by the dogs page's code
**Date:** 29.12.2026 · **Status:** Accepted

**Context.** After the dogs page (D-92) Matti asked for the same for bicycles (29.12.2026): a table by
country – which trains take bicycles; folding, ordinary and packed bicycles; whether a ticket is needed,
what it costs, where to buy it – as a YAML file and a script that makes a page for the blog. The starting
points, named by Matti: Seat61's page (seat61.com/bike-by-train.htm) and the European Cyclists'
Federation's report *Cyclists Love Trains 2025* (results by operator from p. 57). Nothing guessed: what is
not known is `< to be checked >` (Matti).

**Decision.**
- `data/bikes.yaml` is the master copy, built as `data/dogs.yaml` is: a `sources` table, entries by
  country and by international train, each with `status`, `checked` and `src`.
- The fields: operator; trains that take bicycles; night trains; ticket and price; reservation of a
  space; limits (rush hours, size, weight, groups); folding bicycle; packed bicycle; e-bikes, tandems,
  cargo bikes and trailers; where to buy. Claude's proposal – reservation, limits, night trains and
  special bicycles are not in Matti's list; Matti, 29.12.2026: "The fields are fine."
- A country is in the file when one of the two starting points says something about it: 36 countries
  and 13 international trains on 29.12.2026.
- `src/make_bikes.py` makes `out/bikes-page.html` with the code of `src/make_dogs.py`, whose `page()` and
  `build()` now take the words above the contents box and the file's name (Claude's proposal, committed
  at Matti's word on 29.12.2026).

**Why.** With a bicycle it is usually the space, not the ticket, that runs out, and the rush hours that
stop you: hence the two added fields. One place checks a file and escapes its texts (D-47); two copies
would have to be kept alike by hand. ECF's scores, and its counts of languages and booking channels, are
left out: they rate a railway, they are not rules.

**Consequences.**
- ECF rates long-distance trains only, so regional trains are often `< to be checked >`: 224 marks on
  29.12.2026, 176 of them whole cells.
- Most entries rest on ECF's report (June 2025) and on Seat61 alone. The railways' own pages were read
  for Finland, Germany and the Netherlands, and as search excerpts for Belgium and Denmark. All of it was
  read through Claude's page reader, which answers with a summary and not the page's text; where the
  sources disagree, the entry says so.
- Prices change every year; nothing here watches them (as D-92).
- A third topic would be a third small file like `src/make_bikes.py`; `make_dogs.py` would then deserve
  a neutral name.

## D-94 The bicycles page in numbers: values coded by hand, each with the words of its cell
**Date:** 30.12.2026 · **Status:** Accepted

**Context.** bikes.yaml had grown to 36 countries, 13 international trains and 58 sources, and Matti saw
material in it for statistics and a blog post (30.12.2026): in how many countries which kind of bicycle
travels, what the ticket costs, "and many more". But the file is written for people. A cell is a sentence
("ICE: about 55 % of the services, namely ICE 4 and ICE 3neo ..."), not a value, so nothing can be counted
from it as it is. After reading the first counts Matti asked for them at the end of the page itself, from
"In short" on, as a part of their own in the contents box.

**Decision.**
- `data/bikes_coding.txt` says what the sentences say as values: one per line, `entry | variable | value |
  field | words`, the words being the exact words of the cell that the value rests on. 344 lines on
  30.12.2026. What has no line counts as *not known* - never a guess, as in bikes.yaml itself.
- `src/bikes_stats.py` checks every line against bikes.yaml - the words must be in the cell, a cell that is
  wholly `< to be checked >` cannot be coded, a value must be one the codebook has - and counts. Counted
  without coding: entries, sources, marks, and sizes such as "90 × 60 × 40 cm".
- It makes the part *In numbers*: nine cards, from *In short* to *How these numbers were made*. Every
  sentence of *In short* is made from the counts; none is typed. `make_bikes.py` hands the part to
  `make_dogs.page()` (`more`), which puts it after the entries and gives it a line in the contents box. The
  dogs page comes out as before, byte for byte.
- In the tables a country's name is a link to its entry. The entry's own words are repeated only where a
  limit or a size cannot be read without them.
- A country is counted by its first-named operator. Where a value is a reading and not the entry's own word
  - Germany "only some" because of the ICE, Spain "none" on long-distance trains, reservation "compulsory" in
  Denmark, Finland and Portugal, the upper price in Czechia - `READINGS` says so, and the page shows it.
  Matti went through them on 30.12.2026 ("your thinking makes sense"). The notes are typed by hand too, so
  what they say of single entries is held to those entries in the same way: `READINGS_REST_ON` lists the
  words of the cells, and the page is not made when one of them is gone. (Reading the cells again for the
  blog post the same day found two notes that said more than their entries - Switzerland "not a ticket per
  journey", Norway "half your own fare" - and one that was missing: the operators that do charge for a folded
  bicycle. They were put right.)
- Amounts in other currencies become euros at the ECB's reference rates of 29.12.2026 (the dinar: the
  National Bank of Serbia's middle rate), kept in the script as `RATES`.

**Why.** Coding by hand is the only way to count sentences without guessing; the quoted words let anyone
check a value, and keep it from outliving its cell. On the page rather than in a file beside it: the
numbers are then always those of the entries above them, and a reader gets from a number to its entry in
one click. Not considered: a language model reading the cells when the page is made - the build must give
the same answer every time (as the trip planner's sentence reader, D-75).

**Consequences.**
- A change to a cell whose words are quoted stops `make_bikes.py` until that entry's lines in
  bikes_coding.txt have been read again and corrected. That is the point, and it is work: about seven lines
  an entry. `python3 src/make_bikes.py --without-numbers` makes the page without the part meanwhile.
- A new entry has no lines and counts as *not known* throughout until it is coded. Nothing warns of that.
- The page grows from about 130 KB to about 188 KB, and by about a third in length on a phone.
- The price figures rest on 20 countries and on one day's exchange rates; four countries that charge a share
  of the fare have no amount. The part says so. `RATES`, and "December 2026" in the comparison with ECF's
  report, are fixed in the script: to be looked at when prices are read again.
- tests/test_bikes_stats.py (26 tests): every line and every note rests on its cell, the counts add up, what
  is all mark is *not known*, what read_coding refuses, and that nothing typed by hand becomes HTML. The
  page's own tests (tests/test_bikes.py) now run on the page with the part; `in-numbers` joined the anchors
  that must stay.
- A blog post was written from the same numbers on 30.12.2026, in English and in Finnish. It is a text of its
  day and is not made by the build; the script that made it is kept outside the repository, in Matti's
  `Claude outputs/bikes-stats/make_bikes_post.py`, and works from a copy of `out/bikes-stats.json`.

## D-95 The dogs page in numbers: the same method, on the bicycles page's code
**Date:** 30.12.2026 · **Status:** Accepted

**Context.** The same day that the bicycles page got its numbers (D-94), Matti asked for the dogs: "prepare
comprehensive statistics on dogs and trains as well. In similar manner as you did with bikes." dogs.yaml is
sentences too: 26 countries, 14 international trains, 53 sources.

**Decision.**
- The method of D-94, unchanged: `data/dogs_coding.txt` holds one value per line with the exact words of the
  cell it rests on (332 lines on 30.12.2026), `src/dogs_stats.py` checks every line and counts, and the dogs
  page ends with the part *In numbers* (nine cards). What has no line counts as *not known*.
- No second copy of the machinery. Reading and checking the coding, the tallies and the writing of the part
  stay in `src/bikes_stats.py`, which now takes another page's "book" (what may be coded) and its blocks.
  `dogs_stats.py` brings the dogs' own codebook, counts, sentences and notes. The bicycles page comes out
  byte for byte as before.
- "Small" means a dog that travels in its carrier, "large" a dog outside one. That is where the railways draw
  their line, each in its own way: by the carrier's size, by weight, by height, or not at all. A railway
  without size classes is counted alike on both sides.
- Counted as one of a few values: the small dog's ticket, what counts as small, how the large dog's ticket
  is priced, muzzle, lead, first class, a place of their own, sleeping cars, booking online; for an
  international train whether it takes dogs at all. Listed rather than tallied, because an entry either
  says it or says nothing: not in the restaurant car, never on a seat, fellow passengers' consent, papers,
  breeds, buying from the conductor.
- A train that takes no dogs (Eurostar to and from London) is left out of the other counts. Snälltåget's entry
  is about its night trains and names private compartments on them: it is counted with Nightjet and European
  Sleeper as "only with a compartment to yourself", though the entry also speaks of marked pet areas. The note
  under *How these numbers were made* says so.
- The notes on readings are held to their entries (`READINGS_REST_ON`), as in D-94; a note may now rest on the
  cell of an international train too.
- Seat61's guide is counted as a source where an entry lists it (3 international trains rest on it alone), and
  the entries that only name it beside a detail are listed apart (4 countries).
- Matti read the readings that decide most - small and large, Snälltåget's night trains, first class (Norway and
  Hungary "not allowed", Belgium "allowed"), France's night trains as "only with a compartment to yourself" -
  and found them OK (30.12.2026).

**Why.** One method for both pages: a reader, and whoever changes a file, meets the same rule twice. Keeping
the machinery in one place means that a fault is mended once.

**Consequences.**
- As in D-94: a change to a cell of dogs.yaml whose words are quoted stops `make_dogs.py` until that entry's
  lines in dogs_coding.txt have been read again. `python3 src/make_dogs.py --without-numbers` makes the page
  without the part meanwhile.
- The page grows from about 77 KB to about 130 KB.
- The machinery lives in a module named for the bicycles. It works and it reads oddly: to be moved to a
  module of its own if a third page comes.
- Run as a script, make_dogs.py is loaded twice - once as the script and once as the module that
  dogs_stats.py asks for. Harmless: nothing in it keeps state.
- The price figures rest on the 9 countries whose entry has an amount; 12 more charge a share of the fare, a
  child's ticket or a charge without an amount. Exchange rates as in D-94.
- tests/test_dogs_stats.py (27 tests). `in-numbers` joined the anchors of the dogs page that must stay.

## D-96 The study's pages on the site: built once, committed in static/
**Date:** 31.12.2026 · **Status:** Accepted

**Context.** The statistics study (`statistics_study/`) had its findings as Claude artifacts. Matti wants to publish two
of them, the story about night trains and "Standing still", for readers without a Claude account, interactive as they
are.

**Decision.**
- Each is one self-contained HTML file on the site beside the maps: `night-trains.html` and `standing-still.html`.
- They are built by `statistics_study/pages/build.cjs` and committed in `static/`, which every build of the maps
  copies to the site. The workflows are not changed.
- Only the columns a page uses go into it (about 0.5 MB a page instead of 2.3).
- Nothing is loaded from other servers, and a Content-Security-Policy in the page says so. The one exception is the
  visitor count, by the same functions as the maps' (D-56).
- The numbers stay those of 30.12.2026, and the pages say so.

**Why.** Building them in the weekly run would need d3 from npm in a job that may write to the repository or publish,
for pages whose numbers do not change. Committed files need nothing, and a pull request shows what will be published.

**Consequences.**
- They reach the site with a run of *Update map*, not with *Update trip planner* (which changes its own files only,
  and keeps these once they are there).
- A changed text needs a new build; `tests/test_study_pages.py` fails until the page is built again.
- `tests/check_pages.py` does not open them (they have no map). `statistics_study/pages/check.cjs` does, by hand.
- New numbers mean running the study again (`statistics_study/README.md`), then building the pages.

## Template for a new decision

```
## D-xx Title in a few words
**Date:** d.m.yyyy · **Status:** Accepted

**Context.** What problem or question came up.

**Decision.** What we do.

**Why.** The reasons, and what else was considered.

**Consequences.** What follows – new work, limits, things to watch.
```
