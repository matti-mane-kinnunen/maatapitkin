#!/usr/bin/env python3
"""Open every built map page in a real browser and check it works (FIX-14).

    python3 tests/check_pages.py out/site        # Markdown report; exit 1 if something is wrong

For each map page (index.html, stockholm.html, ...):
  * the page loads without JavaScript errors and has its language (<html lang>)
  * no unfilled text markers ({{key}}, __ORIGIN__, __GUIDE__) and no "undefined" / "NaN"
  * every journey - each travel day x start time x with / without night trains, the
    alternatives too - can be opened from its link (#rome/2026-11-17/no-night/0600),
    shows its timetable, and each "Check on bahn.de" link starts at a departure of
    that journey on the right date
  * the controls (night trains, start time, travel day, arrive by, search, copy link)
    can be used without errors

Needs Playwright:  pip install playwright && python3 -m playwright install chromium
And the trip planner's page, trip.html, when it is in the folder (check_trip below): it loads, plans
one of its own example sentences, the link opens the same trip again, the calendar file downloads, the
trip can be saved, a damaged link does no harm, and every language has all its texts.

The weekly workflow runs it after the build, next to check_build.py: a problem holds
the update back, like a lost capital does.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import yaml
from playwright.sync_api import sync_playwright

# Runs inside the page: open every journey from its link and check what is shown.
# Returns {journeys, links, problems: [..]}.
CHECK_JOURNEYS = r"""
() => {
  const problems = [], P = s => { if (problems.length < 200) problems.push(s); };
  const two = n => String(n).padStart(2, "0");
  let journeys = 0, links = 0;
  const dates = (typeof VARS !== "undefined" && VARS) ? Object.keys(VARS) : [curDate];
  for (const date of dates) {
    for (const start of [DEF_START, ...STARTS.filter(t => t !== DEF_START)]) {
      for (const night of [true, false]) {
        const sv = varOf(date, start), v = sv && sv[night ? "yes" : "no"];
        if (!v) continue;
        for (const r of [...v.routes, ...(v.city_routes || [])]) {
          const opts = [null, ...(r.alternatives || []).map(a => slug(a.label))];
          for (const opt of opts) {
            const h = "#" + [slug(r.capital), date, night ? "night" : "no-night", start.replace(":", ""), opt]
              .filter(Boolean).join("/");
            const where = `${r.capital} ${date} ${start}${night ? "" : " no-night"}${opt ? " " + opt : ""}`;
            try {
              history.replaceState(null, "", h);
              fromHash();
            } catch (e) { P(`${where}: ${e.message}`); continue; }
            journeys++;
            if (!curRoute || curRoute.capital !== r.capital) { P(`${where}: not selected`); continue; }
            if (curDate !== date || curStart !== start || (F.nightTrains === false) === night) P(`${where}: wrong view`);
            const legs = curRoute.steps.filter(s => s.kind === "leg");
            const shown = document.querySelectorAll("#steps li:not(.dayhead):not(.pause):not(.stay):not(.bahn):not(.cont)").length;
            if (!legs.length || shown !== legs.length) P(`${where}: ${shown} rows for ${legs.length} legs`);
            const text = document.querySelector(".itin").innerText;
            for (const bad of ["undefined", "NaN", "{{", "__ORIGIN", "null"])
              if (text.includes(bad)) P(`${where}: shows "${bad}"`);
            // a booking link where bahn.de has no station numbers (US, D-67): the operator's site, and
            // the departure it names must be one of this journey's
            for (const a of document.querySelectorAll("#steps li.booking a")) {
              links++;
              if (!NET.booking || a.href !== new URL(NET.booking.url).href) { P(`${where}: booking link goes to ${a.href}`); continue; }
              if (!legs.some(s => a.textContent.includes(s.dep_txt))) P(`${where}: booking link names no departure of the journey: ${a.textContent}`);
            }
            for (const a of document.querySelectorAll("#steps li.bahn:not(.booking) a")) {
              links++;
              const u = decodeURIComponent(a.href.split("#")[1] || "");
              const m = u.match(/so=([^&]*)&zo=([^&]*)&soid=A=1@L=(\d+)@&zoid=A=1@L=(\d+)@&hd=(\d{4}-\d\d-\d\d)T(\d\d:\d\d):00&hza=D$/);
              if (!m) { P(`${where}: bad bahn.de link ${u}`); continue; }
              const leg = legs.find(s => s.from === m[1] && s.dep_txt.endsWith(m[6]));
              if (!leg) { P(`${where}: bahn.de link ${m[1]} ${m[6]} matches no departure`); continue; }
              const d = new Date(date + "T12:00:00Z"); d.setUTCDate(d.getUTCDate() + Math.floor(leg.dep / 1440));
              const want = `${d.getUTCFullYear()}-${two(d.getUTCMonth() + 1)}-${two(d.getUTCDate())}`;
              if (m[5] !== want) P(`${where}: bahn.de link date ${m[5]}, departure on ${want}`);
            }
          }
        }
      }
    }
  }
  return { journeys, links, problems };
}
"""

STATIC = r"""
() => ({
  lang: document.documentElement.lang, netLang: NET.lang || "en",
  hasI18n: !!(NET.i18n && Object.keys(NET.i18n).length),
  html: document.documentElement.outerHTML.match(/\{\{\w+\}\}|__ORIGIN(_FROM)?__|__GUIDE__/g) || [],
  text: ["undefined", "NaN"].filter(w => document.body.innerText.includes(w)),
})
"""

CONTROLS = [   # (what, selector, usage event it counts - D-72) - clicked one after another; a JavaScript error counts as a problem
    ("night trains: avoid", '#f-night button[data-n="0"]', "night-avoid"),
    ("night trains: allowed", '#f-night button[data-n="1"]', "night-allowed"),
    ("first start time", "#f-start button:nth-of-type(1)", "start-"),
    ("same trip on another day", "#days button:nth-of-type(2)", "day-compare"),   # IDEA-05
    ("second travel day", "#f-date button:nth-of-type(2)", "day-"),
    ("arrive by day 3", "#f-day button:nth-of-type(3)", "arrive-by"),
    ("no hotel nights", "#f-nohotel", "no-hotel-nights-on"),
    ("other cities", "#f-cities", "other-cities-on"),
    ("all connections", "#f-alllegs", "all-connections-on"),
    ("copy link", "#share", "copy-link"),
    ("user guide link", "#guide-link", "user-guide"),
]


def check_own(page) -> list[str]:
    """Own settings (IDEA-21): the day after the first travel date at 09:15, changes 30 min. The
    journeys are worked out in the browser (router-data.js, a background worker); the note must
    appear, a journey must show without undefined/NaN, and "back" must return to the map's view."""
    if page.query_selector("#own") is None:
        return []
    out = []
    date = page.evaluate("""() => { const d = new Date(NET.dates[0] + "T12:00:00Z"); d.setUTCDate(d.getUTCDate() + 1);
                                     return d.toISOString().slice(0, 10); }""")
    page.evaluate("() => { const o = document.getElementById('own'); o.open = true; }")
    page.fill("#own-date", date)
    page.fill("#own-time", "09:15")
    page.select_option("#own-transfer", "30")
    page.click("#own-go")
    try:
        page.wait_for_selector("#own-note:not([hidden])", timeout=60000)
    except Exception:  # noqa: BLE001
        return [f"own settings ({date} 09:15): no journeys after 60 s - {page.inner_text('#own-status')!r}"]
    text = page.inner_text(".itin")
    if not page.query_selector_all("#steps li"):
        out.append(f"own settings ({date} 09:15): no timetable shown")
    for bad in ("undefined", "NaN", "[object"):
        if bad in text:
            out.append(f"own settings ({date} 09:15): the timetable shows '{bad}'")
    link = page.evaluate("() => hashFor(curRoute.capital, 0)")
    if f"/{date}/0915/t30" not in link:
        out.append(f"own settings: link {link!r} does not keep them")
    page.click("#own-reset")
    page.wait_for_timeout(200)
    if page.is_visible("#own-note"):
        out.append("own settings: 'back to the map's journeys' left the note on screen")
    return out


def check_stop(page) -> list[str]:
    """A stopover (IDEA-21 step 3): on the journey on screen, one night at its middle stop. The
    stopover row, the note, the "+X h" line and the link must appear; removing it brings the
    map's journey back."""
    if page.query_selector("#stop") is None:
        return []
    out = []
    page.evaluate("() => { const r = routeOf(Object.keys(buttons).find(c => routeOf(c) && routeOf(c).steps.filter(s => s.kind === 'leg').length > 2)); select(r.capital, 0); }")
    cap, stop = page.evaluate("() => { const l = curRoute.steps.filter(s => s.kind === 'leg'); return [curRoute.capital, l[Math.floor(l.length / 2)].from]; }")
    page.evaluate("() => { document.getElementById('stop').open = true; }")
    page.fill("#stop-place", page.evaluate("n => LN(n)", stop))
    page.select_option("#stop-nights", "1")
    page.click("#stop-go")
    what = f"stopover ({stop} on the way to {cap})"
    try:
        page.wait_for_selector("#stop-note:not([hidden])", timeout=60000)
    except Exception:  # noqa: BLE001
        return [f"{what}: nothing after 60 s - {page.inner_text('#stop-status')!r}"]
    text = page.inner_text(".itin")
    if not page.query_selector("#steps li.stopover"):
        out.append(f"{what}: no stopover row in the timetable")
    if page.is_hidden("#cmp"):
        out.append(f"{what}: no line comparing it with going straight")
    for bad in ("undefined", "NaN", "[object"):
        if bad in text:
            out.append(f"{what}: the timetable shows '{bad}'")
    link = page.evaluate("() => location.hash")
    if "/via-" not in link or "/n1" not in link:
        out.append(f"{what}: link {link!r} does not keep it")
    page.click("#stop-reset")
    page.wait_for_timeout(200)
    if page.is_visible("#stop-note") or page.query_selector("#steps li.stopover"):
        out.append(f"{what}: 'remove the stopover' left it on screen")
    return out


def check_page(browser, path: Path) -> tuple[list[str], str]:
    problems: list[str] = []
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000}, locale="en-GB")
    page = ctx.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" and "Failed to load resource" not in m.text else None)
    page.goto(path.resolve().as_uri())
    page.wait_for_timeout(1000)

    s = page.evaluate(STATIC)
    if s["netLang"] != "en" and s["lang"] != s["netLang"]:
        problems.append(f'<html lang="{s["lang"]}"> but the map\'s language is {s["netLang"]}')
    if not s["hasI18n"]:
        problems.append("no page texts (NET.i18n) in the page")
    if s["html"]:
        problems.append(f"unfilled markers: {', '.join(sorted(set(s['html'])))}")
    if s["text"]:
        problems.append(f"page shows: {', '.join(s['text'])}")

    t0 = time.monotonic()
    j = page.evaluate(CHECK_JOURNEYS)
    secs = time.monotonic() - t0
    problems += j["problems"]

    page.evaluate("() => { history.replaceState(null, '', location.pathname); fromHash(); }")
    expected = ["search"]
    for what, sel, event in CONTROLS:
        el = page.query_selector(sel)
        if el is None:
            continue            # a page without that control (e.g. one travel day)
        expected.append(event)
        try:
            el.click(timeout=3000)
            page.wait_for_timeout(150)
        except Exception as e:  # noqa: BLE001 - report any click failure
            problems.append(f"control '{what}': {str(e).splitlines()[0]}")
    page.fill("#q", "zzzz")
    page.fill("#q", "")
    problems += check_stop(page)
    problems += check_own(page)
    # usage counts (D-72): every control used above left its event name (nothing is sent from a test browser)
    seen = page.evaluate("() => window.__uiEvents || []")
    if page.query_selector("#stop"):
        expected += ["stop-apply", "stop-remove"]
    if page.query_selector("#own"):
        expected += ["own-apply", "own-reset"]
    for event in expected:
        if not any(n == event or (event.endswith("-") and n.startswith(event)) for n in seen):
            problems.append(f"usage count: no event '{event}' (counted: {', '.join(seen) or 'none'})")
    problems += [f"JavaScript error: {e}" for e in dict.fromkeys(errors)]
    ctx.close()
    summary = f"{j['journeys']} journeys, {j['links']} bahn.de / booking links ({secs:.0f} s)"
    return problems, summary


# --- the trip planner (trip.html) --------------------------------------------------------------
TRIP_STATIC = r"""
() => ({
  lang: document.documentElement.lang,
  html: document.documentElement.outerHTML.match(/\{\{\w+\}\}|__[A-Z]{1,12}__/g) || [],
  text: ["undefined", "NaN"].filter(w => document.body.innerText.includes(w)),
  empty: [...document.querySelectorAll("[data-i], [data-ih]")].filter(e => !e.textContent.trim()).map(e => e.dataset.i || e.dataset.ih),
  examples: document.querySelectorAll("#exul button").length,
})
"""
TRIP_RESULT = r"""
() => { const r = document.getElementById("result"); return {
  legs: r.querySelectorAll("li.leg").length, table: !!r.querySelector("table.t"), timeline: !!r.querySelector(".tl svg"),
  links: [...r.querySelectorAll("li.bahn a")].map(a => a.href),
  text: ["undefined", "NaN"].filter(w => r.innerText.includes(w)), hash: location.hash }; }
"""
PLANNED = "() => document.querySelectorAll('#result li.leg').length > 0"
BAD_LINK = "#k%C3%B/hamburg.1/k%C3%B6ln/2027-02-09/0600/0900/night/de"      # cut inside a %-sequence


def check_trip(browser, path: Path) -> tuple[list[str], str]:
    """trip.html in a real browser: see the top of the file."""
    problems: list[str] = []
    texts = yaml.safe_load((Path(__file__).resolve().parent.parent / "data" / "i18n" / "trip" / "en.yaml").read_text(encoding="utf-8"))
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000}, locale="en-GB", accept_downloads=True)
    errors: list[str] = []

    def new_page(link: str = ""):
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        # opened as a file, the page cannot fetch its city texts (wiki-<lang>.json): not an error of the page
        pg.on("console", lambda m: errors.append(m.text) if m.type == "error" and "Failed to load resource" not in m.text
              and "Fetch API cannot load file:" not in m.text else None)
        pg.goto(path.resolve().as_uri() + link)
        pg.wait_for_timeout(1000)
        return pg

    def button(pg, text: str):
        return pg.locator("#result button", has_text=text).first

    t0 = time.monotonic()
    page = new_page()
    s = page.evaluate(TRIP_STATIC)
    if s["html"]:
        problems.append(f"unfilled markers: {', '.join(sorted(set(s['html'])))}")
    if s["text"]:
        problems.append(f"page shows: {', '.join(s['text'])}")
    missing = lambda e: sorted({k for k in e["empty"] if texts.get(k)})     # a text that is empty in English too is meant to be
    if missing(s):
        problems.append(f"no text for: {', '.join(missing(s))}")
    if not s["examples"]:
        problems.append("no example sentences")
    legs = 0
    try:
        # one of the page's own examples (the fourth is a short trip), then Plan the trip
        page.click("#exbtn")
        page.locator("#exul button").nth(3 if s["examples"] > 3 else 0).click()
        page.wait_for_timeout(300)
        page.click("#plan")
        page.wait_for_function(PLANNED, timeout=180_000)
        page.wait_for_timeout(500)
        r = page.evaluate(TRIP_RESULT)
        legs = r["legs"]
        if not r["table"]:
            problems.append("no ticket table under the trip")
        if not r["timeline"]:
            problems.append("no timeline under the trip")
        if not r["links"] or any("bahn" not in h for h in r["links"]):
            problems.append(f"bahn.de links: {r['links'][:3] or 'none'}")
        if r["text"]:
            problems.append(f"the result shows: {', '.join(r['text'])}")
        if not r["hash"].startswith("#") or r["hash"].count("/") < 6:
            problems.append(f"no link to the trip in the address: {r['hash']!r}")
        else:                                                # the link opens the same trip
            again = new_page(r["hash"])
            again.wait_for_function(PLANNED, timeout=180_000)
            n = again.evaluate(TRIP_RESULT)["legs"]
            if n != legs:
                problems.append(f"the trip's link opens a trip of {n} legs, not {legs}")
            again.close()
        with page.expect_download(timeout=10_000) as dl:      # the calendar file
            button(page, texts["add_calendar"]).click()
        ics = Path(dl.value.path()).read_text(encoding="utf-8")
        if not ics.startswith("BEGIN:VCALENDAR") or ics.count("BEGIN:VEVENT") < legs:
            problems.append(f"calendar file: {ics.count('BEGIN:VEVENT')} events for {legs} legs")
        button(page, texts["save_trip"]).click()             # My trips
        page.wait_for_timeout(200)
        page.locator("#result button", has_text=texts["save_do"]).last.click()
        page.wait_for_timeout(300)
        if page.locator("#mytripsul li").count() != 1:
            problems.append(f"Save this trip: {page.locator('#mytripsul li').count()} trips in My trips, not 1")
        langs = page.evaluate("() => [...document.querySelectorAll('#lang option')].map(o => o.value)")
        for lang in langs:                                   # every language: all texts, no errors
            page.select_option("#lang", lang)
            page.wait_for_timeout(300)
            e = page.evaluate(TRIP_STATIC)
            if missing(e) or e["text"]:
                problems.append(f"language {lang}: no text for {', '.join(missing(e)) or '-'}; shows {', '.join(e['text']) or '-'}")
        bad = new_page(BAD_LINK)                             # a damaged link: the start view, no error
        if not bad.locator("#plan").is_visible():
            problems.append("a damaged link: the page did not start")
        bad.close()
    except Exception as e:  # noqa: BLE001 - whatever stopped the walk-through is the problem to report
        problems.append(f"stopped: {str(e).splitlines()[0]}")
        langs = []
    problems += [f"JavaScript error: {e}" for e in dict.fromkeys(errors)]
    ctx.close()
    return problems, f"a trip of {legs} legs planned, its link, calendar file and My trips, {len(langs)} languages ({time.monotonic() - t0:.0f} s)"


def main() -> int:
    site = Path(sys.argv[1] if len(sys.argv) > 1 else "out/site")
    pages = sorted(p for p in site.glob("*.html") if "const NET" in p.read_text(errors="ignore")[:4_000_000])
    if not pages:
        print(f"## Page check\n\nNo map pages found in {site}.")
        return 1
    lines, bad = ["## Page check", ""], 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for p in pages:
            problems, summary = check_page(browser, p)
            bad += len(problems)
            lines.append(f"- **{p.name}**: {summary} – " + ("OK" if not problems else f"{len(problems)} problem(s)"))
            lines += [f"  - {x}" for x in problems[:20]] + ([f"  - … and {len(problems) - 20} more"] if len(problems) > 20 else [])
        if (site / "trip.html").exists():                    # the trip planner, published in the same bundle
            problems, summary = check_trip(browser, site / "trip.html")
            bad += len(problems)
            lines.append("- **trip.html**: " + summary + " – " + ("OK" if not problems else f"{len(problems)} problem(s)"))
            lines += [f"  - {x}" for x in problems[:20]]
        browser.close()
    lines += ["", "All pages work." if not bad else f"**{bad} problem(s) – the update is held back.**"]
    print("\n".join(lines))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
