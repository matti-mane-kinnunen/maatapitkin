"""out/dogs-page.html: the "dogs on trains" page for the blog, from data/dogs.yaml (IDEA-39, D-92).

Not a page of the site: a piece of HTML that is pasted into a page on the blog (Blogger, *HTML view*).
So it has no <html> or <head>, takes its fonts and colours from the blog's theme (only borders and
spacing are set here, under the class `dot`), and is written as one line of plain ASCII: Blogger has
turned line breaks in pasted HTML into <br> - blank space above every table - and a file without a
charset is read wrongly by some editors otherwise.

Each entry of data/dogs.yaml becomes a small two-column table with its own anchor (#france,
#nightjet) under a contents box: a 12-column table fits neither a blog column nor a phone.

The texts are typed by hand from other people's pages. Every one of them is escaped, an anchor is
made of a-z, 0-9 and "-" only, and a link can only start with https:// (as D-47 for the timetable data).

    python3 src/make_dogs.py            # checks data/dogs.yaml, then writes out/dogs-page.html

The page ends with a part of its own, "In numbers": counts made from the entries (src/dogs_stats.py and
data/dogs_coding.txt, D-95). `python3 src/make_dogs.py --without-numbers` leaves it out.

src/make_bikes.py makes the "bicycles on trains" page from data/bikes.yaml with this same code (D-93):
it has its own words above the contents box and calls build() here. It also hands over one more part,
"In numbers", which page() puts after the entries and into the contents box (`more`, D-94).
"""
from __future__ import annotations

import datetime as dt
import html
import re
import sys
import unicodedata
from pathlib import Path

import yaml

SECTIONS = ("countries", "international")      # the two parts of the page, in this order
MARK = "< to be checked >"                     # a detail that is still open (never guessed)
OWN_KEYS = ("name", "checked")                 # what an entry may have besides its section's fields
SEAT61 = "https://www.seat61.com/dogs-by-train.htm"
HTTPS = re.compile(r"https://[A-Za-z0-9.-]+\.[A-Za-z]{2,}(/[^\s<>\"']*)?")     # the whole address must fit (fullmatch)
ANCHOR = re.compile(r"[a-z][a-z0-9-]*$")

# What the page sets itself. Everything is under .dot, so that nothing leaks into the blog, and the
# headings undo what older Blogger themes do to every h2 (small capitals).
CSS = (
    ".dot{line-height:1.5}"
    ".dot *{box-sizing:border-box}"
    ".dot h2{font-size:1.5em;font-weight:700;line-height:1.25;margin:2em 0 .7em;padding:0;"
    "text-transform:none;letter-spacing:normal;border:0}"
    ".dot h3{font-size:1.2em;font-weight:700;line-height:1.3;margin:0 0 .5em;padding:0;"
    "text-transform:none;letter-spacing:normal;border:0}"
    ".dot h2,.dot h3,.dot .dot-toc{scroll-margin-top:4.5em}"
    ".dot .dot-note{font-size:.92em}"
    ".dot .dot-toc{border:1px solid rgba(128,128,128,.4);border-radius:6px;padding:.7em 1em;"
    "margin:1em 0 1.5em;background:rgba(128,128,128,.08)}"
    ".dot .dot-toc p{margin:.35em 0}"
    ".dot .dot-toc ul{margin:.2em 0 .4em 1.3em;padding:0}"
    ".dot .dot-toc li{margin:.15em 0;padding:0}"
    ".dot .dot-card{border:1px solid rgba(128,128,128,.4);border-radius:6px;"
    "padding:.9em 1em .5em;margin:0 0 1.2em}"
    ".dot table{width:100%;border-collapse:collapse;border:0;margin:0;table-layout:fixed}"
    ".dot th,.dot td{border:0;border-top:1px solid rgba(128,128,128,.3);padding:.45em .5em;"
    "text-align:left;vertical-align:top;font-size:.95em;line-height:1.45;background:none;"
    "overflow-wrap:anywhere}"
    ".dot th{width:34%;font-weight:700}"
    ".dot .dot-tbc{font-style:italic;opacity:.65;white-space:nowrap}"
    ".dot .dot-top{font-size:.85em;margin:.5em 0 0;text-align:right}"
    "@media (max-width:560px){.dot th,.dot td{display:block;width:auto}"
    ".dot th{padding-bottom:0}.dot td{border-top:0;padding-top:.15em}}"
)

# The words above the contents box (Claude's, 29.12.2026). {date}: the newest `checked`, {mark}: MARK as shown.
INTRO = (
    "<p>Rules for taking a dog on trains in Europe: which trains take dogs, what counts as a "
    "small dog, what the ticket costs and where to buy it. The first part goes country by "
    "country, the second covers international trains.</p>"
    '<p class="dot-note">Compiled on {date}, mostly from the railways&#39; own pages; '
    'the starting point was <a href="' + SEAT61 + '">The Man in Seat 61&#39;s guide to taking a '
    "dog by train</a>. Every entry links its sources and says how it was checked. Where it "
    "says {mark}, that detail is still open. Rules and prices change, so check the "
    "operator&#39;s page before you travel.</p>"
)


def load(path: Path) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def anchor(key: str) -> str:
    """'United Kingdom' -> 'united-kingdom': what follows # in a link to the entry."""
    s = unicodedata.normalize("NFKD", str(key)).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()


def day(d: dt.date) -> str:
    return f"{d.day}.{d.month}.{d.year}"


def check(data) -> list:
    """What a hand edit gets wrong, as sentences; empty when the file is fine."""
    if not isinstance(data, dict):
        return ["dogs.yaml: nothing to read"]
    bad = []
    sources = data.get("sources")
    if not isinstance(sources, dict) or not sources:
        bad.append("sources: missing")
        sources = {}
    for sid, s in sources.items():
        if not isinstance(sid, str):
            bad.append(f"sources: the name {sid!r} is not text - write it in quotes")
        s = s if isinstance(s, dict) else {}
        if not (isinstance(s.get("label"), str) and s["label"].strip()):
            bad.append(f"sources, {sid}: needs a label (the words of the link)")
        if not (isinstance(s.get("url"), str) and HTTPS.fullmatch(s["url"])):
            bad.append(f"sources, {sid}: the url must be a whole address that starts with https://")
    used, taken = set(), {"toc": "the contents box"}
    for sec in SECTIONS:
        S = data.get(sec)
        if not isinstance(S, dict):
            bad.append(f"{sec}: missing")
            continue
        if not (isinstance(S.get("title"), str) and S["title"].strip()):
            bad.append(f"{sec}: needs a title")
        a = S.get("anchor")
        if not (isinstance(a, str) and ANCHOR.match(a)):
            bad.append(f"{sec}: the anchor must be small letters, digits and '-'")
        elif taken.setdefault(a, f"the part {sec}") != f"the part {sec}":
            bad.append(f"{sec}: the anchor #{a} is already {taken[a]}")
        fields = S.get("fields")
        if not (isinstance(fields, dict) and all(isinstance(k, str) and isinstance(v, str) and v.strip() for k, v in fields.items())):
            bad.append(f"{sec}: fields must be 'key: \"Label\"' lines")
            fields = {}
        for must in ("status", "src"):
            if fields and must not in fields:
                bad.append(f"{sec}: fields must have {must}")
        if not (isinstance(S.get("entries"), dict) and S["entries"]):
            bad.append(f"{sec}: no entries")
            continue
        for key, e in S["entries"].items():
            where = f"{sec}, {key}"
            if not isinstance(key, str):
                bad.append(f"{sec}: the name {key!r} is not text - write it in quotes")    # NO: is false in YAML
                continue
            if not isinstance(e, dict):
                bad.append(f"{where}: nothing under it")
                continue
            a = anchor(key)
            if not ANCHOR.match(a):
                bad.append(f"{where}: no anchor can be made from this name - start it with a letter")
            elif taken.setdefault(a, where) != where:
                bad.append(f"{where}: the anchor #{a} is already {taken[a]}")
            if not (isinstance(e.get("name", key), str) and e.get("name", key).strip()):
                bad.append(f"{where}: name must be text")
            for f in fields:
                if f == "src":
                    continue
                v = e.get(f)
                if f not in e:
                    bad.append(f'{where}: {f} is missing - write "{MARK}" for what is not known')
                elif isinstance(v, bool) or not isinstance(v, (str, int)) or (isinstance(v, str) and not v.strip()):
                    bad.append(f"{where}: {f} is {v!r} - write a text in quotes (or a whole number)")
            for f in e:
                if f not in fields and f not in OWN_KEYS:
                    bad.append(f"{where}: {f} is not one of the fields of {sec}")
            if type(e.get("checked")) is not dt.date:
                bad.append(f"{where}: checked must be a date, as 2026-12-29")
            src = e.get("src")
            if not (isinstance(src, list) and src):
                bad.append(f"{where}: src must name at least one of the sources, as [oebb, nightjet]")
                continue
            for s in src:
                if isinstance(s, str) and s in sources:
                    used.add(s)
                else:
                    bad.append(f"{where}: src {s!r} is not in sources")
    for sid in sources:
        if sid not in used:
            bad.append(f"sources, {sid}: no entry uses it")
    return bad


def entries(data):
    """(section, its key, entry key, entry, anchor, name) for every entry, in the page's order."""
    for sec in SECTIONS:
        for key, e in data[sec]["entries"].items():
            yield data[sec], sec, key, e, anchor(key), e.get("name", key)


def page(data, intro: str = INTRO, more: dict | None = None) -> str:
    """The whole piece of HTML. `data` must have passed check(). `intro`: the words above the contents box.
    `more`: one more part after the entries, with a line of its own in the contents box (D-94) -
    {title, anchor, contents: [(title, anchor)], html, css}. Its html is taken as it is: whoever makes it
    escapes its texts (src/bikes_stats.py does, and tests/test_bikes_stats.py checks it)."""
    def esc(s):
        return html.escape(str(s), quote=True)

    mark = '<span class="dot-tbc">' + esc(MARK) + "</span>"
    rows = list(entries(data))
    # "see Sweden", "see International trains" in a text become links to that part of the page
    names = [(data[sec]["title"], data[sec]["anchor"]) for sec in SECTIONS] + [(name, a) for _, _, _, _, a, name in rows]
    names.sort(key=lambda p: -len(p[0]))

    def text(v, own):
        out = esc(v).replace(esc(MARK), mark)
        for name, a in names:
            if a != own:
                out = re.sub(r"\b(see )(" + re.escape(esc(name)) + r")(?![\w-])",
                             lambda m, a=a: f'{m.group(1)}<a href="#{a}">{m.group(2)}</a>', out)
        return out.replace("\n", "<br>")

    def links(ids):
        return " &middot; ".join(f'<a href="{esc(data["sources"][s]["url"])}">{esc(data["sources"][s]["label"])}</a>' for s in ids)

    newest = max(e["checked"] for _, _, _, e, _, _ in rows)
    if more:                                   # its anchors must be new ones, or links would land in the wrong place
        taken = {"toc"} | {data[sec]["anchor"] for sec in SECTIONS} | {a for _, _, _, _, a, _ in rows}
        own = [more["anchor"]] + [a for _, a in more["contents"]]
        wrong = sorted({a for a in own if a in taken or not ANCHOR.match(a) or own.count(a) > 1})
        if wrong:
            raise SystemExit(f"the part {more['title']!r}: these anchors are taken or not anchors: {', '.join(wrong)}")
    p = [f"<style>{CSS}{more['css'] if more else ''}</style>", '<div class="dot">', intro.format(date=day(newest), mark=mark),
         '<div class="dot-toc" id="toc"><p><strong>Contents</strong></p>']
    for sec in SECTIONS:
        S = data[sec]
        items = [f'<a href="#{a}">{esc(name)}</a>' for s, _, _, _, a, name in rows if s is S]
        head = f'<a href="#{S["anchor"]}"><strong>{esc(S["title"])}</strong></a>'
        if max(len(name) for s, _, _, _, _, name in rows if s is S) <= 24:      # short names: one flowing line
            p.append(f"<p>{head}: " + " &middot; ".join(items) + "</p>")
        else:
            p.append(f"<p>{head}</p><ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>")
    if more:
        p.append(f'<p><a href="#{more["anchor"]}"><strong>{esc(more["title"])}</strong></a>: '
                 + " &middot; ".join(f'<a href="#{a}">{esc(t)}</a>' for t, a in more["contents"]) + "</p>")
    p.append("</div>")
    for sec in SECTIONS:
        S = data[sec]
        p.append(f'<h2 id="{S["anchor"]}">{esc(S["title"])}</h2>')
        for s, _, _, e, a, name in rows:
            if s is not S:
                continue
            p.append(f'<div class="dot-card"><h3 id="{a}">{esc(name)}</h3><table>')
            for f, label in S["fields"].items():
                if f == "src":
                    value = links(e["src"])
                else:
                    value = text(e[f], a)
                if f == "status":
                    label = f'{label} (read {day(e["checked"])})'
                p.append(f'<tr><th scope="row">{esc(label)}</th><td>{value}</td></tr>')
            p.append('</table><p class="dot-top"><a href="#toc">&uarr; Contents</a></p></div>')
    if more:
        p.append(f'<h2 id="{more["anchor"]}">{esc(more["title"])}</h2>' + more["html"])
    p.append("</div>")
    out = "".join(p)
    assert "\n" not in out and "\r" not in out
    return "".join(c if ord(c) < 128 else f"&#{ord(c)};" for c in out)


def numbers(data, root: Path) -> dict:
    """The part "In numbers" of the dogs page (D-95), as page() takes it. Stops with what is wrong in dogs_coding.txt."""
    import dogs_stats                            # here and not at the top: dogs_stats needs this module
    return dogs_stats.section(dogs_stats.stats(data, root / "data" / dogs_stats.CODING))


def build(root: Path, out: Path | None = None, quiet: bool = False, name: str = "dogs", intro: str = INTRO,
          more=None, with_numbers: bool = True) -> Path:
    """data/<name>.yaml -> out/<name>-page.html (or `out`). Stops with what is wrong if the file does not pass check().
    `more`: a function that makes page()'s `more` from the checked data. The dogs page gets its own part
    "In numbers" unless `with_numbers` is off; another page (bicycles) hands over its own `more`."""
    if more is None and name == "dogs" and with_numbers:
        more = lambda data: numbers(data, root)
    data = load(root / "data" / f"{name}.yaml")
    bad = check(data)
    if bad:
        raise SystemExit(f"data/{name}.yaml - fix these first:\n  " + "\n  ".join(bad))
    out = out or root / "out" / f"{name}-page.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(data, intro, more(data) if more else None), encoding="ascii", newline="")
    if not quiet:
        rows = list(entries(data))
        marks = sum(str(v).count(MARK) for _, _, _, e, _, _ in rows for v in e.values())
        print(f"{out.relative_to(root) if out.is_relative_to(root) else out}: {len(rows)} entries, "
              f"{marks} details still to be checked, newest check {day(max(e['checked'] for _, _, _, e, _, _ in rows))}")
    return out


if __name__ == "__main__":                   # python3 src/make_dogs.py -> out/dogs-page.html, to paste into the blog page
    args = [a for a in sys.argv[1:] if a != "--without-numbers"]
    build(Path(__file__).resolve().parent.parent, Path(args[0]).resolve() if args else None,
          with_numbers="--without-numbers" not in sys.argv[1:])
