# Helping with Maata pitkin

Thank you for your interest! These maps show people that long trips by train, ferry and bus are possible,
and roughly how to make them. You don't need to write code to help: knowing trains, ferries or languages
is just as useful.

You can write in English or Finnish.

## Without any code

| You noticed or know … | What to do |
|---|---|
| A wrong time, or a train that doesn't run | On the map, open the journey and press *Report a problem* next to the leg. It opens a GitHub issue with the details filled in (you need a free GitHub account). |
| A missing connection or times | [Open an issue](https://github.com/matti-mane-kinnunen/maatapitkin/issues/new) with the towns, times, days, and **where the times come from** (operator, bahn.de, Seat61 …) and when you looked. |
| A clumsy or wrong translation | Open an issue: which page, what it says now, what it should say. The Swedish, Danish, German, French and Italian texts all need a native speaker's eye. |
| An idea | Look first in [BACKLOG.md](BACKLOG.md) and [DECISIONS.md](DECISIONS.md) – it may be planned, or already decided against, with the reason. Then open an issue. |

No GitHub account? The Facebook group *maata pitkin matkustavat* works too.

## What fits the project

- **An encouraging map, not a journey planner** (D-37). Journeys are realistic and comfortable, not the
  fastest possible to the minute.
- **The network stays about its present size** (D-66). A new place on the map should open a capital or make
  one clearly faster. Other towns can become *nearby* entries (D-64).
- **Light and private.** The pages must work on a phone, without cookies or scripts from other sites (D-56).

For anything bigger than a small fix, please open an issue before you start, so that you don't spend an
evening on something that doesn't fit.

## Changing files

Small changes to data or texts can be made on github.com: open the file, press the pencil, and GitHub
guides you to a pull request. For code you need:

- **Git** and **Python 3.10 or newer** (GitHub runs 3.12).
- **PyYAML**, the only package needed to build the maps and run the tests (`requirements.txt`, exact version).
- **pyflakes** if you want the lint test to run on your machine (`requirements-dev.txt`); without it that test is
  skipped, and the check on your pull request runs it.
- **Node 18 or newer** for the JavaScript half of the tests; no npm packages. Without Node those tests are
  skipped, but the check on your pull request runs them.
- **Playwright** only if you want to run the browser check yourself (see the [README](README.md)). The check
  on your pull request does it for you.

The project is developed on macOS and Linux. On Windows, WSL is the safest choice; plain Windows is untested.


```
git clone https://github.com/YOUR-NAME/maatapitkin.git      # your own fork
cd maatapitkin
pip install -r requirements.txt                             # -r requirements-dev.txt adds lint and the browser check
git config core.hooksPath .githooks                         # checks the data before each commit
git checkout -b my-change
python3 -m unittest discover -s tests                       # takes seconds
python3 build.py only=Hamburg starts=17:00                  # one map into out/site/; takes minutes
```

The [README](README.md) explains what each file does and how journeys are built.

### Where to change what

| Change | File |
|---|---|
| A connection | `pairs.txt` – the format is in [pairs.example.txt](pairs.example.txt) |
| Page texts | `data/i18n/<language>.yaml`; the trip planner's are in `data/i18n/trip/` |
| The user guide on a map | `src/guide/<language>.html` |
| A place name in some language | `data/names.yaml` |
| A town near a place on the map | `data/nearby.yaml` |
| A city's description | `data/wiki/overrides.yaml` – the other files in `data/wiki/` are fetched automatically |
| Interrail prices and reservation fees | `data/fares.yaml` |
| Rules for taking a dog on trains (the page on the blog) | `data/dogs.yaml` – its first lines say how |
| Rules for taking a bicycle on trains (the page on the blog) | `data/bikes.yaml` – its first lines say how |

### Good first code tasks

Details are in [BACKLOG.md](BACKLOG.md). Open an issue to say you are taking one, so that two people don't
do the same work.

| Task | What | Where |
|---|---|---|
| FIX-03 | Show run days as "mon-sat" instead of "mon-fri,sat" | `add_leg.py` – cosmetic |
| FIX-21 | Show the clock time on each line of the lookup log | `add_leg.py` – small |
| FIX-23 | Don't mark an evening bus that arrives just after midnight as a night service | `add_leg.py` – small, the rule exists already (D-27) |
| FIX-22 | A stay in the trip planner can end too early in the morning | `src/router.js` – harder; needs a case in `tests/trip_cases.yaml` |

### Rules that are easy to miss

- **Leave `data/legs.yaml` and `out/` out of your pull request.** The weekly run writes them, and changes
  there collide with it. (`git checkout -- out` undoes what a test build changed.)
- **To try a `pairs.txt` line safely,** run `python3 add_leg.py "A -> B : *"`. It shows what it found and asks
  before adding it: answer `n`. Don't use `--file` or `--yes`, which write without asking. Afterwards
  `git status` should not list `data/legs.yaml` or `data/places.yaml`; if it does,
  `git checkout -- data/legs.yaml data/places.yaml` puts them back (also undoing your own edits there).
- **Prefer looked-up trains:** `A -> B : *`. Type times by hand only when the timetable source, Transitous,
  lacks them, and add the source and date as a comment (D-46):
  `Tarvisio -> Udine : Example 10:00-11:20   # operator's site, Jan 2027`
- **A routing rule lives in two places,** `src/journeys.py` and `src/router.js` (D-62). Change both and add
  a case to `tests/router_cases.yaml`.
- **New page texts** go into `data/i18n/en.yaml` first. Missing translations show in English, so add only the
  languages you know.
- **Workflows:** pin actions to a full commit SHA, give only the permissions needed, and never put text from
  issues or pull requests into a shell command (D-47).

## Your pull request

1. Keep it to one topic, and say what changes and why. For timetables, say where the times come from.
2. *Check pull request* runs by itself: the tests, the data files, and one map built and opened in a real
   browser. If this is your first pull request here, Matti may have to press a button to start it.
3. New connections are looked up only after the merge, so the check cannot tell whether Transitous has
   the train.
4. Matti reviews and merges. This is a spare-time project, so an answer can take a while; a friendly
   reminder is fine.

Please be kind and patient with each other, in issues and in reviews.

## Licence

The project is under the [GNU General Public License](LICENSE), version 3 or later. By sending a
contribution you agree that it is published under the same licence, and confirm that you have the right to
share it. Don't copy texts, pictures or whole timetables from other sites. You keep the copyright to your
own work, and Git keeps your name with it. Material from others has its own terms, listed in the
[README](README.md#licence).
