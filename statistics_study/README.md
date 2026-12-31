# statistics_study – the network in numbers (a study of 30.12.2026)

What the timetable data says about three questions: how much night trains shorten journeys between the capitals,
where the door-to-door time goes (riding, waiting, hotel nights), and which connections matter most – those the
network leans on, and those that would shorten journeys if they existed. The findings are in
[RESULTS.md](RESULTS.md); this file says what is in the folder and how it was made.

**A study, not a part of the build.** Nothing else in the repository reads this folder, the weekly update does
not run it, and nothing here writes outside the folder. The numbers are a snapshot: they do not follow the
weekly data. The one tie to the rest of the repository: `tests/test_lint.py` reads every tracked `.py` and `.js`
file, these too, so the Python here has to stay clean for pyflakes.

The results were shown as a Claude dashboard, *Maata pitkin in numbers* (an artifact in Matti's Claude account,
private). Its page is `web/`, its sixteen data files are `out/stats/`, and `out/docs/` holds the documents that
were written into it – enough to make it again.

## What the results are made from

- The repository at commit `4dd6407` (30.12.2026): `data/legs.yaml` as the weekly update generated it on
  29.12.2026 – 27,573 departures, 303 places, 49 capitals – and the routing rules of `src/journeys.py` /
  `src/router.js` of that commit. Travel dates as in that build: Tue 12.1.2027, and Fri 15.1., Sat 16.1.,
  Sun 17.1.2027.
- `router-data.json` is that network as `src/router.js` reads it (the export the map pages carry), and
  `out/made-from.json` names the commit and the SHA-256 of the two data files. Both are written by `snapshot.py`.
- **The stored journeys only mean something with that data.** `out/batch*.jsonl` names each leg by its place in
  that network. So `lib.py` refuses to read them once `data/legs.yaml` or `data/places.yaml` has changed – which
  the weekly update does every Monday – and says what to do: use that commit's files (in the repository's folder
  `git worktree add ../maatapitkin-4dd6407 4dd6407`, then here `MAATAPITKIN_REPO=../../maatapitkin-4dd6407 python3 stats.py`),
  or work everything out again from the new data (*Order* below). The Node scripts read `router-data.json` and
  are not affected.

## Needs

Python 3.10 or newer with PyYAML (`requirements.txt` of the repository) and, for `candidates.py` only, numpy;
Node 22. The page tools in `web/` need d3 (`npm ci` there) and, for the screenshots, Playwright and sharp:
`PLAYWRIGHT=/path/to/node_modules/playwright`, `SHARP=/path/to/node_modules/sharp` and `CHROME=/path/to/chrome`
say where they are, if Node does not find them by itself.

Run the scripts from inside `statistics_study/` (the page tools from `statistics_study/web/`).
`MAATAPITKIN_REPO` makes them use the `data/` and `src/` of another checkout than the one this folder is in.

## Order

```
python3 snapshot.py                          # 0. router-data.json and out/made-from.json: fix which data this is
node check_fast.cjs 60 7                     # the fast search against src/router.js: 60 searches, seed 7
node batch2.cjs all out/batch0.jsonl 0 2     # 1. the journeys of 49 capitals and Hamburg: worker 0 of 2 ...
node batch2.cjs all out/batch1.jsonl 1 2     #    ... and worker 1 beside it (half an hour on two cores)
node patch.cjs 0 2 out/patch0.jsonl out/batch*.jsonl    # 2. weekly services: a second pass over the Tuesday
node patch.cjs 1 2 out/patch1.jsonl out/batch*.jsonl    #    (six to eight minutes each)
python3 check_routes.py                      # against out/routes*.md of the repository
python3 check_python.py                      # against src/journeys.py, Router.search (a few minutes)
python3 check_best.py                        # four "shortest journeys of the day", with the Python router
python3 history.py                           # 3. out/history.json: the bot's builds, from the git history (2 min)
node allpairs.cjs 0 1 out/allpairs.jsonl     # 4. all places to all places, to screen candidates (7 min)
node hubarr.cjs 0 2 out/hubarr0.jsonl        #    morning arrivals from the hubs of out/hubs.json ...
node hubarr.cjs 1 2 out/hubarr1.jsonl        #    ... for the night-train candidates
python3 candidates.py                        #    out/scenarios.json, out/scenario_info.json: 246 what-if runs
node whatif.cjs out/scenarios.json out/whatif0.jsonl 0 2    # 5. the what-if runs: worker 0 of 2 ...
node whatif.cjs out/scenarios.json out/whatif1.jsonl 1 2    #    ... and worker 1 (three quarters of an hour)
node check_whatif.cjs                        # the fast search on changed networks against src/router.js
python3 stats.py                             # 6. out/stats/*.json: the sixteen tables, each {rows, meta}
cd web && npm ci && node harness.cjs         # 7. the page on a stand-in for the dashboard: web/test.html
node shot.cjs test.html shot.png 1200 Helsinki          #    a screenshot of it (text.cjs: its content as HTML)
cd .. && python3 make_docs.py out/urls.json  # the dashboard's documents, once the data files are uploaded
```

The stored files were made in this order on 30.12.2026, in a cloud workspace on two cores. The journeys there were
made by `batch.cjs` (three cities) and by `batch2.cjs` with lists of cities, which is why they are in four files
(`out/batch0`–`3.jsonl`); `batch2.cjs all` came afterwards and gives the same journeys.

## Files

| File | What it does |
|---|---|
| `RESULTS.md`, `NETWORK-STATISTICS-2026-12.md` | What came out; and the working note of the study – how it was asked for, made and checked, what was noticed on the way (a copy of the one in Matti's Claude project, 31.12.2026). |
| `snapshot.py` | Step 0: writes `router-data.json` and `out/made-from.json`; `--check` says whether they still match the repository's data. |
| `common.py`, `lib.py` | Where things are; the project's router and data; reading the stored journeys (with the check above); taking a journey apart into riding, waiting and hotel time – the parts must add up to the door-to-door time, or the script stops. |
| `fast.cjs` | The search of `src/router.js` (objective "fastest") once more, with typed arrays and one shortcut that cannot change the result: a leg is skipped when the state's label already beats the best this leg could give. About 9 times faster (0.23 s a search). `withLegs` adds synthetic legs, `opt.skip` leaves legs out. |
| `jrec.cjs` | A journey as a record, and its first departure – with the rule for journeys that start with the Rome – Vatican metro, which has no timetable. |
| `batch2.cjs` | The journeys: per origin, travel date and night-train setting, the profile of the day (every departure worth taking, found by moving the start to one minute after the earliest first departure) and the journeys when ready at 06:00 / 17:00. `batch.cjs` is the first version, without the metro rule; kept for the record. |
| `patch.cjs` | Drops Tuesday departures that a later day's departure matches (weekly ferries) and finds the first journey after Tuesday where none is left. |
| `stats.py` | Every table of the dashboard. Each file it writes carries the code of the function that made it. `python3 stats.py <folder>` writes somewhere else, to compare. It gives the same files at every run and in every Python version tried: equal rows are ordered by name, and decimals are added up with `math.fsum`. |
| `history.py` | The build history from git: `out/summary.json`, `out/routes*.md` and `pairs.txt` at each commit of the update workflow. |
| `allpairs.cjs`, `hubarr.cjs`, `candidates.py` | Candidate connections: the screens and the scenario lists. The assumptions (speeds, frequencies, the named projects and their times) are in the first lines of `candidates.py` and in its `NAMED`. |
| `whatif.cjs` | A scenario removes legs or adds synthetic ones; the baseline journeys (ready at 06:00 and at 17:00 in each capital) are worked out again and compared. |
| `check_fast.cjs`, `check_whatif.cjs`, `check_routes.py`, `check_python.py`, `check_best.py` | The checks named above. `check_fast_60.log` is the run of 60 searches. |
| `exp_sweep.cjs`, `time_js.cjs`, `dbg1.cjs` | Small experiments from the way there (exact sweep against a 30-minute grid; timing; one journey looked at). Kept for the record. |
| `web/index.html`, `style.css`, `app.js` | The dashboard's page, as published. |
| `web/harness.cjs`, `shot.cjs`, `text.cjs`, `tiles.cjs`, `dbg.cjs` | A local stand-in for the dashboard, to look at the page: builds `test.html`, screenshots it, gives its content as HTML, cuts a tall screenshot into tiles, looks for empty drawings. |
| `story/` | The same findings as a page read by scrolling, a second Claude artifact. It has its own `README.md`. |
| `standing-still/` | One finding – how much of the time is spent not moving – as a visual analysis, a third Claude artifact. It has its own `README.md`. |
| `pages/` | Two of these as pages of the site: `static/night-trains.html` and `static/standing-still.html`, and how they are built. It has its own `README.md`. |
| `make_docs.py` | The dashboard's documents (`out/docs/`) from the page, the list of data sets and `out/urls.json`. |
| `compare_page.py`, `inspect_page.py` | The dashboard writes down what it has shown; these compare that, word for word and drawing for drawing, with the local test page. |

## Results, in `out/`

| File | What it holds |
|---|---|
| `made-from.json` | The commit and data the journeys were worked out from. |
| `batch0`–`3.jsonl` (+ `.log`) | The journeys: 50 origins × 4 dates × with and without night trains. A line is one profile (`k: "P"`) or one fixed start (`k: "F"`); a journey is `[departure, arrival, time-zone step, changes, hotel nights, [leg, departure, nights before, …]]`, minutes from Tuesday 00:00. |
| `patch0.jsonl`, `patch1.jsonl` (+ `.log`) | The second pass for weekly services. |
| `history.json` | The 106 builds of the update workflow, 31.10.–29.12.2026. |
| `allpairs.jsonl`, `hubs.json`, `hubarr0.jsonl`, `hubarr1.jsonl` | The screens for candidates. `hubs.json` – 48 capitals and 30 other places that many journeys pass through – was made by a one-line command that was not kept; the file is used as it is. |
| `scenarios.json`, `scenario_info.json` | The 246 what-if runs and what each assumes. |
| `whatif0.jsonl`, `whatif1.jsonl` (+ `.log`) | Their results. |
| `scenarios-variant.json`, `whatif-variant.jsonl` | Rail Baltica once more with the other published times (Vilnius – Warsaw 4 h 07, Riga – Vilnius 1 h 52): 6,324 h instead of 6,368 h. |
| `stats/*.json` | The sixteen tables of the dashboard, as `stats.py` writes them. |
| `stats-as-uploaded/*.json` | The same sixteen tables exactly as they went into the dashboard – see below. |
| `urls.json`, `docs/*.json` | Where the dashboard keeps each data file, and the documents written into the dashboard on 30.12.2026. |
| `check_python.log` | The run of `check_python.py`. |

**`out/stats/` is not byte for byte what the dashboard has, but no number differs.** `out/stats-as-uploaded/`
holds the sixteen files exactly as they went into the dashboard on 30.12.2026: their SHA-256 are the ones the
dashboard itself gives for its sixteen data files. `out/stats/` is what `stats.py` writes now, after two changes
made when the scripts moved here, so that it gives the same files at every run and in every Python version:

- Rows of equal value are ordered by name; their order used to be an accident of the run. So `places.json` has
  the same rows in another order, and `weekday.json` names Amsterdam instead of Skopje as the destination most
  sensitive to the travel day from Algiers – from Algiers every destination is equally sensitive (it is the
  weekly ferry).
- Decimals are added up with `math.fsum`. Plain `sum()` adds them up differently since Python 3.12, and a sum
  ending in …5 then rounds the other way: with Python 3.10 and 3.11, 25 cells of `budget.json`'s column `hours`
  came out 0.1 away from the dashboard's. With `fsum` every version gives the dashboard's numbers.

In the other fourteen tables the rows are identical. Eight files are byte for byte the dashboard's (basemap,
dephour, dest, direction, links, network, od, reach). The other eight (budget, history, length, origins, places,
summary, weekday, whatif) differ in the code they quote, because that code changed; two of those, `places.json`
and `weekday.json`, differ in their rows as said above.

## Checks

Made in the cloud workspace on 30.12.2026, on the files as they are here:

- The fast search against `src/router.js`: 84 searches on the network as it is (72 while the study was made, 12
  more from this folder with another seed) and 5 on changed networks (run again from this folder) – every label,
  every parent and every journey identical.
- Against `src/journeys.py` (`Router.search`): 288 journeys the same in arrival, changes and hotel nights.
- Against `out/routes.md` (Helsinki, generated 29.12.2026): 122 of 122 door-to-door times identical, the tables
  "without night trains" and "from 05:00" included. The seven other `out/routes-<city>.md` are builds of earlier
  weeks and cannot be compared; `check_routes.py` says so.
- Four shortest journeys of the day confirmed with the Python router: leaving at that minute gives that arrival,
  a minute later a later one.
- Made again from this folder, in a fresh clone of the repository, and compared with the stored files:
  `router-data.json`, `out/patch0.jsonl`, `out/patch1.jsonl`, `out/history.json`, `out/scenarios.json` and
  `out/scenario_info.json`, `out/hubarr0.jsonl` and `out/hubarr1.jsonl` come out byte for byte;
  `out/allpairs.jsonl`, the journeys of Helsinki (32 records) and the two Rail Baltica runs come out the same as
  data; `make_docs.py` gives the 21 documents of `out/docs/` again but for their time stamp; `stats.py` gives
  `out/stats/` byte for byte with Python 3.11, 3.12 and 3.13 and with several hash seeds.
- The dashboard: its own check says "passed", and what it reports having shown – open at 806 px, Helsinki and
  Rome chosen – is the local test page's content word for word. The local page was looked at in light and dark at
  400, 806 and 1200 px.
- Not checked: the timetables themselves (the data is taken as it is). Nobody but Claude has read the scripts.

Not kept: the screenshots, `web/node_modules/`, the local test pages (`web/test*.html`) – all made again by the
commands above, and ignored by this folder's `.gitignore`.
