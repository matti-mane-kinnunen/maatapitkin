# The network in numbers – night trains, where the time goes, which connections matter (30.12.2026)

*The working note of the study, copied here on 31.12.2026 from Matti's Claude project, where it is kept. It tells how
the study was asked for, made and checked, in the order things happened. The findings alone are in
[RESULTS.md](RESULTS.md), the files in [README.md](README.md).*

## Where this comes from, and where things are
- Asked by Matti, 30.12.2026: "We have lots of data in legs.yaml and also in the logs of GutHub updated builds. What
  kind of statistics could we derive from the data? […] Tell whether taking nights trains shorten travel times and
  how much (absolutely, relatively), per starting capital? Estimate how much time one spends on trains, waiting for
  train and staying overnight? […] Tell which connections would make a big difference, improve travel times? This
  is hard, I would think. How to decide which candidates to study? Anything else worthwhile? Gather the results in
  an artifact, so that we can study them and see which kinds of presentations would be interesting."
- **The results are a Claude artifact, not files of the repository**: the dashboard *Maata pitkin in numbers*,
  https://claude.ai/artifact/YN6BM2x7Nxuyd1ucCRpVLJ (a Claude "Data" dashboard). It is Matti's and private until he
  shares it; whoever can open it can also read its sixteen data files. Its numbers are files, not live queries:
  they stay as they were worked out from the data of 29.12.2026 until somebody runs the scripts again.
- **The scripts and results are on GitHub's main since 30.12.2026, about 23:35 Helsinki time.** Claude committed
  them at 23:30 on a branch of the Mac's clone; Matti merged (fast-forward) and pushed within minutes: GitHub's
  main, fetched from the cloud at 23:39, stood at `6d016e2`, and so did main and origin/main of the Mac's clone.
  On Matti's "create a new folder statistics_study and
  put scripts and results there. And then commit, I will push. […] We do not want to lose anything": branch
  `feature/statistics-study` in ~/Code/maatapitkin, two commits on top of main `4dd6407` – `f7d9046` (the folder,
  111 files) and `6d016e2` (stats.py gives the same tables in every Python version; all sixteen of the dashboard's
  copies kept) – 123 files, 16 MB on disk, nothing outside `statistics_study/`. The working copy was switched to
  that branch for the commit; since Matti's merge it is on main again, clean but for his own two untracked files.
- How it got there: made and tested in a fresh clone in the cloud workspace, brought over as two git bundles
  (`Claude outputs/statistics-study-f7d9046.bundle` and `-6d016e2.bundle`, git-ignored, left there) with
  `git fetch`, then `git switch` and `git merge --ff-only` – so the commits on the Mac are the tested ones, hash
  for hash. Author and committer Matti Kinnunen, no Co-Authored-By line, as main's commits. For that chat Matti
  allowed the folder and deleting in it (git removes its own lock files); nothing was deleted by hand. README,
  BACKLOG and DECISIONS of the repository do not mention the folder, and it has no IDEA or D number yet.
- The zip sent in the chat earlier (`maatapitkin-network-statistics.zip`, 81 files) is the scripts as they ran in
  the cloud workspace, with that workspace's paths. The folder in the repository replaces it.
- Read for it: GitHub's main at `4dd6407` (30.12.2026), cloned read-only; `data/legs.yaml` as generated on
  29.12.2026 (5,337 entries, 27,573 departures, 303 places, 49 capitals, 624 connections); the git history of the
  bot's builds. Travel dates as in the build: Tue 12.1.2027, and Fri 15.1., Sat 16.1., Sun 17.1.
- Main, GitHub and the site are as they were: the study changed nothing there.

## The story (31.12.2026)
- The findings as a page read by scrolling, "A night train is a hotel night that moves", a Claude artifact of its
  own: https://claude.ai/artifact/6LPpiKgqJknxvbbxWnNLjd (private to Matti). The dashboard stays as it is; the two
  are separate. Its median with night trains is 36.2 h, the dashboard's 36.7 h: the story counts only the 2,304
  pairs reached both ways.
- Source: `statistics_study/story/`, commit `400cd18` on the branch `feature/statistics-story`, on top of the bot's
  commit `cc8ae51`; on GitHub's main since the night of 31.12.2026.
- The old route tables: fixed in commit `a4d4986` on the branch `fix/stale-route-tables` (FIX-60): each map job
  deletes the checked-out `out/routes*.md` before its build. The hand-over acted out locally: 1 of 8 tables fresh
  before, 8 of 8 after. On GitHub's main since the night of 31.12.2026, and proven there the same night: the update's
  commit `ce95825` renewed all eight cities' tables. `out/changes.md` was affected
  too: it takes its week from the oldest table. Its first comparison after the fix still has old tables on one side.
- The update workflow run by hand on 30.12.2026 passed its tests on GitHub (`e3f86fa`) and committed `cc8ae51`. It
  built eight maps, yet of the European route tables only `out/routes.md` changed: this fits the reading below that
  the map jobs overwrite each other's tables. `data/legs.yaml` did not change.

## The visual analysis (31.12.2026)
- One finding read from top to bottom, "Standing still": 28 % of the time between capitals is waiting at changes or
  hotel nights on the way (41 % without night trains). A Claude artifact of its own:
  https://claude.ai/artifact/9QTijdp8gLj5mSYiCi9DMe (private to Matti). The dashboard stays as it is.
- Source: `statistics_study/standing-still/`, commit `7c92a9e` on the branch `feature/statistics-standing-still`, on
  top of main `a4d4986`; on GitHub's main since 31.12.2026.
- Its last chart: the ferries' extra departures are an assumption of two sailings a day. In the data Palermo – Tunis
  sails twice a week.

## Two pages for the site (31.12.2026, IDEA-43, D-96)
- Matti asked how to publish the visualisations; answer: as HTML pages on the project's own site, since Claude links
  of this type show no data to readers who are not signed in (from the type's guide, not tested). He looked at the two
  files ("They look good") and asked for a branch.
- `static/night-trains.html` (the story) and `static/standing-still.html` (a second take of "Standing still", first a
  draft in that artifact), with preview pictures; built by `statistics_study/pages/` (build.cjs, preview.cjs,
  check.cjs). Commit `c72f5c4` on the branch `feature/statistics-pages`, on top of main `ce95825`; on GitHub's main
  since 31.12.2026. update-map.yml is unchanged: every map build copies `static/` to the site. The pages go online with
  the next run of *Update map*, not of *Update trip planner*.
- Noticed, not changed: `tests/check_pages.py` ignores the trip planner's "cannot fetch a file" messages by their
  wording, and Chrome 159 words them differently. GitHub's pinned Playwright (1.66.1) is not affected so far; a newer
  one could hold an update back.

## The folder statistics_study/ – what is in it, and what changed on the way in
- `README.md` (what each file is, the order they were made in, the checks), `RESULTS.md` (the findings of this
  note, without the chat), the scripts, `router-data.json`, `web/` (the dashboard's page and a local stand-in to
  look at it), and `out/`: the journeys, the second pass, the screens, the 246 what-if runs and their results,
  `stats/` (the sixteen tables), `stats-as-uploaded/` (the same sixteen exactly as the dashboard has them: their
  SHA-256 are the ones the dashboard gives for its files), `docs/` (the 21 documents written into the dashboard).
  Not kept: screenshots, `node_modules`, the local test pages (the folder's own `.gitignore`).
- Paths are relative to the folder and to the repository it is in; `MAATAPITKIN_REPO` names another checkout.
- The Python has no star imports and no unused ones: `tests/test_lint.py` runs pyflakes on every tracked `.py`.
- New `snapshot.py` writes `router-data.json` and `out/made-from.json` (commit and SHA-256 of legs.yaml and
  places.yaml). **`lib.py` refuses to read the stored journeys once the repository's data is other than that** –
  they name each leg by its place in that network – and says how to use the files of `4dd6407` instead
  (`git worktree add`, `MAATAPITKIN_REPO=…`). After Monday's update this is the normal case.
- `stats.py` gives the same files at every run and in every Python version tried (3.10 on the Mac, 3.11–3.13 in
  the cloud): equal rows are ordered by name, and decimals are added up with `math.fsum` (plain `sum()` changed in
  Python 3.12; with 3.10, 25 cells of budget.json's column `hours` were 0.1 off). No number differs from the
  dashboard's: `places.json` has the same rows in another order, `weekday.json` names Amsterdam instead of Skopje
  for Algiers (a tie), eight files differ in the code they quote, eight are byte for byte the same.
- `check_routes.py` now compares only the table of the study's own Tuesday and names the others;
  `batch2.cjs all out/batch0.jsonl 0 2` works out all 50 cities split over workers.

## The method
- **The project's own routing rules.** Every journey was worked out with the rules of `src/journeys.py` /
  `src/router.js` (change times, check-ins, hotel nights, quiet hours, run days). For speed the search was written
  once more (typed arrays, 0.23 s a search instead of 2 s) and checked label by label against `src/router.js`.
- **A journey = the shortest one that leaves on the Tuesday**: least time from first departure to arrival, whatever
  the hour of leaving. Found exactly, by moving the start to one minute after each first departure. (The maps ask
  another question: ready at a fixed hour. Both were worked out; the dashboard says which is which.)
- **Night trains**: each journey twice, with night trains and night buses allowed and without them; night ferries
  stay in both, as on the maps. "Helped" = at least 30 minutes shorter.
- **Where the time goes**: each journey taken apart into day trains, night trains, ferries, buses, waiting at
  changes and hotel nights (a wait through the night counts as a hotel night in full). The parts add up to the
  door-to-door time for every journey; the script stops if they do not.
- **Which connections matter – two questions, one method**: change the data, work the same journeys out again,
  add up the difference. Baseline: a traveller in each of the 49 capitals, ready at 06:00 and at 17:00 on the
  Tuesday, night trains allowed (118,063 hours in all). The figure is hours of later or earlier arrival summed
  over all pairs of capitals, mean of the two start times.
  - Taken out: each night train in turn (95 runs), and each of the forty most-ridden connections (40 runs).
  - Put in, 111 runs chosen by a funnel: (1) *direct links the data lacks* – pairs of places 50–500 km apart with
    no direct entry; about 4,000 pairs were screened with a cheap rule (does a direct ride beat the present
    journey between the two?) and the best 45 worked out properly, as a train every two hours at 90 km/h over
    1.3 × the straight line; (2) *more departures* on the 30 thinnest connections (hourly; ferries twice a day);
    (3) *new night trains* between capitals and hubs 450–900 km apart, 30 of them; (4) six named projects with
    their published target times.
  - All speeds and frequencies of the put-in services are assumptions. The hours rank candidates; they are not
    forecasts.

## The numbers (shortest journey of Tue 12.1.2027; 49 capitals, 2,352 pairs)
**Night trains.** They shorten 1,251 of the 2,304 pairs that can be reached both ways (54.3 %) by half an hour or
more; 6.4 hours per pair on average (14.2 % of all door-to-door hours), 11.8 hours where they help. Median journey
36.7 h with, 44.9 h without. It is a matter of length: of journeys under 16 hours without night trains almost none
gain (4 of 386); 16–24 h: 25 %; 24–36 h: 57 %; 36–48 h: 58 %; 48–72 h: 72 %; over 72 h: 81 %.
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

Most saved: Kyiv 27.3 h (39 %), Valletta 22.9, Chisinau 20.3, Podgorica 12.8, Sarajevo 12.6, Pristina 12.3,
Bucharest 11.5. Least: Rome 2.4, Vatican 2.7, Lisbon 3.0. From Ankara nothing is reached without night trains in
this data (see below). The night services that carry the saving, by taking each out: Belgrade – Podgorica 1,348 h,
Belgrade – Skopje night bus 1,089, Belgrade – Pristina night bus 925, Rome – Syracuse 843, Bucharest – Budapest 781,
Istanbul – Sofia 740.

**Where the time goes** (all capitals, night trains allowed): day trains 36.1 %, night trains 19.3 %, ferries
10.3 %, buses 6.0 % – moving 71.7 %; waiting at changes 17.4 %; hotel nights 10.9 %. Per journey that is 14.2 h,
7.6 h, 4.1 h, 2.4 h, 6.8 h and 4.3 h. Without night trains the hotel nights grow to 30.5 % (13.8 h a journey)
and waiting falls to 10.4 %: a night train is a hotel night that moves.
From Helsinki: 35.9 / 18.8 / 21.4 / 2.0 % moving, 18.5 % waiting, 3.4 % hotel (19.1, 10.0, 11.3, 1.1, 9.8 and
1.8 h a journey). Extremes: hotel nights are 33.6 % of the time from Lisbon and 32.2 % from Rabat; ferries 46.3 %
from Algiers; waiting 27.8 % from Valletta. On average 5.2 changes; median speed 38 km/h over the straight line.
Where one sleeps: Paris (120 journeys), Madrid (106), Barcelona (95), Kaunas (84), Szeged (64). Where one waits
long: Munich, Belgrade, Budapest, Paris, Warsaw.

**Which connections the network leans on** (taken out, hours later): Mockava – Warsaw 4,502, Subotica – Szeged
3,904, Budapest – Szeged 3,904, Mockava – Vilnius 1,964, Istanbul – Sofia 1,609, Belgrade – Skopje 1,587,
Barcelona – Madrid 1,306, Budapest – Vienna 1,298. Six cut capitals off altogether (96 pairs each): Rome – Vatican,
Monaco – Nice, Rome – Syracuse, Pozzallo – Syracuse, Pozzallo – Valletta, Ankara – Istanbul. Share of all shortest
journeys passing through: Budapest 24.5 %, Paris 22.9 %, Munich 22.3 %, Belgrade 17.9 %, Subotica and Szeged 17.7 %.

**Which connections would matter** (put in, hours earlier):
- Named: Rail Baltica 6,368 (349 pairs gain half an hour or more), a direct Lisbon – Madrid day train 1,371,
  Fehmarnbelt tunnel 1,298, Lyon – Turin base tunnel 1,120, a Helsinki – Tallinn tunnel 331, Brenner base tunnel 199.
- Direct links the data lacks: Vienna – Belgrade 2,635, Vienna – Subotica 2,370, Budapest – Subotica 2,333,
  Sofia – Szeged 2,329, Vienna – Novi Sad 2,253, Budapest – Novi Sad 2,121, Budapest – Belgrade 2,064,
  Bratislava – Subotica 1,719, Zagreb – Salzburg 1,032.
- More departures: Palermo – Tunis ferry 4,292, Algiers – Marseille ferry 2,898, Belgrade – Sofia bus 1,660,
  Barcelona – Paris 1,484, Riga – Vilnius 1,342, Milan – Paris 1,265.
- New night trains: Belgrade – Munich 1,648, Munich – Subotica 1,598, Stuttgart – Subotica 1,482,
  Munich – Podgorica 1,371, Sofia – Vienna 1,344.
- Read together: three areas hold nearly everything – Budapest – Belgrade and on to the Balkans, the Baltic
  states to Warsaw, and the weekly ferries to North Africa.

**Other things worked out** (all on the dashboard): best-connected capital by median hours to the other 48 –
Budapest 19.8, Paris 19.9, Vienna 20.5, Berlin 20.8; farthest – Ankara 70.1, Algiers 69.5, Tunis 68.2, Rabat 68.1,
Lisbon 64.8; Helsinki 50.2. The two directions of a pair differ by 2.5 h at the median and by two hours or more
for 56 % of pairs (San Marino → Tunis 32 h, back 90 h: weekly ferries). The day of travel (Tue, Fri, Sat, Sun)
and the hour of being ready (06:00, 17:00) per city: from Helsinki a traveller ready at 06:00 arrives at 44 of 48
capitals at the same minute as one ready at 17:00 (everything leaves in the evening); from Copenhagen the same
eleven hours cost 20 h on average. Reach within N hours, speed against distance, most-ridden connections, and
the growth of the data over the bot's 106 builds from 31.10. to 29.12.2026 (departures 2,626 → 27,573, places
reached from Helsinki 126 → 300, its capitals 35 → 48).

## Where the times of the named what-ifs come from (looked up 30.12.2026)
- Fehmarnbelt: Hamburg – Copenhagen 2 ½ h (Femern A/S fact sheet June 2026,
  femern.com/media/z0cpqsch/2606_factsheet_fehmarnbelt-tunnel_june2026.pdf; the German transport ministry says
  the same, bmv.de). A train every two hours is an assumption.
- Rail Baltica: Tallinn – Riga 1:42, Riga – Vilnius 1:54, Tallinn – Vilnius 3:38 (railbaltica.org); Tallinn –
  Warsaw 6 h 30, Vilnius – Kaunas – Warsaw 3 h 52, capitals every two hours, four trains a day Tallinn – Warsaw
  (its service plan, railjournal.com/regions/europe/rail-baltica-publishes-passenger-service-plan/). Riga – Warsaw
  4:45 is derived. Another page of the project (info.railbaltica.org) has Riga – Vilnius 1 h 52 and Vilnius –
  Warsaw 4 h 07; run with those the result is 6,324 h instead of 6,368 h.
- Lyon – Turin: Turin – Lyon 1 h 47 without stops, Milan – Paris 4 ½ h
  (fsitaliane.it/en/strategic-projects/turin-lyon-base-tunnel.html). Frequencies assumed.
- Brenner: Munich – Verona about 3 h instead of about 5 (press reports, e.g. trans.info; one report says 2 ½).
  A train every two hours is an assumption.
- Helsinki – Tallinn tunnel (30 minutes, hourly) and a direct Lisbon – Madrid day train (6 h, every four hours):
  no source; time and frequency are assumptions.

## What was checked, and what was not
- The fast search against `src/router.js`: 77 searches (72 on the network as it is, 5 on changed networks), every
  label, parent and journey identical.
- Against `src/journeys.py` (`Router.search`): 288 journeys the same in arrival, changes and hotel nights.
- Against the repository's own table `out/routes.md` (Helsinki, generated 29.12.2026): 122 of 122 door-to-door
  times identical, the tables "without night trains" and "from 05:00" included.
- Four "shortest journeys of the day" confirmed with the Python router: leaving at that minute gives that arrival,
  a minute later a later one.
- The Rail Baltica run made twice gives the same 6,368 h.
- The dashboard: its own check says "passed"; what it reports having shown (open at 806 px, Helsinki and Rome
  chosen) is the local test page's content word for word; the local page was looked at in light and dark at 400,
  806 and 1200 px.
- Not checked: the timetables themselves (the data is taken as it is); the other cities' tables
  `out/routes-<city>.md` (older builds, see below); the dashboard by eye in Claude's own viewer (the tool for
  that could not open this kind of artifact). Nobody but Claude has read the scripts.
- Limits to keep in mind: one Tuesday in January; a missing connection in the data shows up as a slow journey,
  so "direct links the data lacks" is partly a list of gaps in the data.
- The folder in the repository (30.12.2026). In a fresh clone the scripts ran from `statistics_study/` and gave
  the stored files again: `router-data.json`, `patch0/1.jsonl`, `history.json`, `scenarios.json`,
  `scenario_info.json` and `hubarr0/1.jsonl` byte for byte; `allpairs.jsonl`, Helsinki's journeys (32 records) and
  the two Rail Baltica runs the same as data; `make_docs.py` the 21 documents but for their time stamp;
  `stats.py` the committed tables byte for byte with Python 3.11, 3.12 and 3.13, and with 3.10 on the Mac. The
  five checks were run again from the folder (fast search 12 + 5 + 3 on the Mac, Python router 288 journeys, 4
  shortest journeys, Helsinki's 122 times) and pass. pyflakes finds nothing in the folder. The repository's tests
  with the folder give what they give without it: 477 of 478 where pyflakes is installed (see below), and on the
  Mac, where the lint test is skipped, 478 OK with one skipped. On the Mac the folder's tree is `a4a0720…` as in
  the cloud, 123 files in the commit and on disk, `git fsck` reports nothing, no lock file is left.
- Not checked there: nothing was run on GitHub, and `candidates.py` (numpy) was run in the cloud only.

## Noticed while counting, and left as it is (for Matti to decide)
- **Main failed its own lint test for some hours on 30.12.2026 – found while the folder was prepared, fixed the
  same evening (`e3f86fa`, on GitHub's main since about 23:46 Helsinki time). Until then the next run of the
  update workflow would have stopped on it.** At `4dd6407`, where pyflakes is installed (tried with GitHub's versions: Python 3.12, pyflakes 4.0.3),
  `tests/test_lint.py` fails: `src/bikes_stats.py:21: 'sys' imported but unused` and
  `src/dogs_stats.py:25: 'bikes_stats._amt' imported but unused`. Both came with the day's two "In numbers"
  commits, whose tests ran in the Mac's sandbox, which has no pyflakes: there the lint test is skipped (the
  "one skipped" of those notes). From reading the workflows, not from a run: `update-map.yml` runs the tests in
  its lookup job before anything is looked up, so every run that gets past the gate would stop there – a push
  that changes pairs.txt, a run by hand, and the scheduled run of Mon 11.1.2027 at the latest. (The scheduled run
  of Mon 4.1. looks for "Weekly update: trains for the week of 2027-01-12" among main's last 30 commits and does
  nothing if it is there, D-73; on 30.12. it was the 22nd from the top.) `check-pr.yml` would fail a pull
  request; and the commit hook refuses a commit of code wherever pyflakes is installed. With the two names
  removed all 478 tests pass and the hook passes (tried in the cloud on main alone and on top of the folder's
  commits). The change was first left as `Claude outputs/lint-unused-imports-4dd6407.patch`, not applied.
  **Committed on Matti's "Please do this patch" (30.12.2026, 23:36): branch `fix/lint-unused-imports` in the
  Mac's clone, one commit `e3f86fa` on top of main `6d016e2` – two lines in `src/bikes_stats.py` and
  `src/dogs_stats.py`, nothing else.** Matti merged and pushed it ("I have pushed", 23:47): GitHub's main,
  fetched from the cloud at 23:48, stood at `e3f86fa`, and so did main and origin/main of the Mac's clone, whose
  working copy is on main and clean but for his two untracked files; the tests on that working copy, with
  pyflakes in the sandbox: 478 OK, none skipped.
  Made in the cloud through the repository's own commit hook (Python 3.12, pyflakes 4.0.3) and brought over as a
  bundle (`Claude outputs/lint-unused-imports-e3f86fa.bundle`), like the folder's commits; author and committer
  Matti Kinnunen, no Co-Authored-By line. Checked: pyflakes finds nothing in any tracked `.py`; all 478 tests pass
  with Python 3.12 and 3.13 in the cloud and, in a clone of the branch inside the Mac's sandbox, with Python
  3.10 – none skipped, because pyflakes 4.0.3 was installed there for that session (`pip install --user`; it
  goes with the session). In the same sandbox main's lint test fails with the two findings, so the failure is
  seen on the Mac too. `make_dogs.py` and `make_bikes.py` on the fix write `Claude outputs/dogs-page-with-numbers.html`
  (130,759 bytes) and `Claude outputs/bikes-page.html` (187,998 bytes) byte for byte, and the two pages' numbers
  (`out/*-stats.json`, `.md`) are the same before and after. Not run: anything on GitHub.
- **The other cities' route tables in the repository are old.** `out/routes.md` is from 29.12.2026, but
  `out/routes-stockholm.md`, `-london.md` and `-hamburg.md` were last committed 17.11.2026, `-berlin.md` 7.12.,
  `-rome.md` 12.12., `-copenhagen.md` 13.12., `-paris.md` 15.12. (git log; the weekly commit `79f91c5` of 29.12.
  touched none of them), and `out/changes.md` is headed "What changed since Tue 17.11.2026". Claude's reading of
  `.github/workflows/update-map.yml`, **not tested on GitHub**: every map job uploads `out/routes*.md` – its own
  fresh table and the checked-out copies of the seven others – and the publish job downloads the eight artifacts
  into one folder (`merge-multiple: true`), so of the eight copies of each table one wins, and seven of the eight
  are old. A fix to try: let each map job upload only its own table (or delete `out/routes*.md` before the build).
- **Istanbul → Sofia has only the night train** (12503 / 492 / 102, 21:35–10:08), while Sofia → Istanbul also has
  the Kamil Koç day bus (11:00–20:30) and night bus (pairs.txt lines 405–408). That is why nothing is reached from
  Ankara or Istanbul without night trains. Whether the buses run back was not looked up.
- **Sofia → Ruse is the only connection with no way back** in legs.yaml.
- **Budapest – Belgrade.** The blind screen's best candidates are all this line (Vienna / Budapest – Subotica /
  Novi Sad / Belgrade), and the two connections the network leans on most after Mockava – Warsaw are its detour,
  Budapest – Szeged – Subotica. Looked up 30.12.2026: direct trains were planned from 13.12.2026 and deferred
  again (seat61.com/trains-and-routes/budapest-to-belgrade-by-train.htm, vienna.at); passenger trains on the
  Hungarian section are to run again from 9.1.2027, every two hours towards Kelebia
  (dailynewshungary.com/budapest-belgrade-railway-reopen-date/). pairs.txt has no Budapest – Kelebia – Subotica
  line; when the trains run, such a line (or the direct trains) would change many journeys.

## Next (ideas, nothing decided)
- Done 30.12.2026: the folder and the lint fix are on GitHub's main (`e3f86fa`). Not seen: a run on GitHub.
  Nothing was run there, and the chat could not read GitHub's list of runs (no access to its API or to the
  Actions page), so the first run of either workflow – a pull request, a push of pairs.txt, a run by hand, or
  Mon 11.1.2027 – is the first sight of the tests passing on GitHub. The branches `feature/statistics-study` and
  `fix/lint-unused-imports` are merged and can be deleted, as can the three bundles and the patch in
  `Claude outputs/`.
- Every later session in the Mac's sandbox: install pyflakes before running the tests there
  (`python3 -m pip install --user pyflakes==4.0.3`), or the lint test is skipped again.
- Matti reads the dashboard and says which views are worth keeping, and where they should live (the site, a
  blog post, or only here). He said on 30.12.2026 that he will study the results before saying how to go on.
- If the numbers should follow the weekly update, the folder needs one command instead of the README's list.
  On two cores of the cloud workspace the journeys took about half an hour (their logs: 18:55–19:27), the second
  pass for weekly ferries six to eight minutes, and the 246 what-if runs about 43 minutes.
- Possible next questions: the same for all 303 places, not only capitals; summer timetable against winter;
  the real planned timetables for Budapest – Belgrade as a named what-if.
