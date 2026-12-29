"""out/bikes-page.html: the "bicycles on trains" page for the blog, from data/bikes.yaml (IDEA-40, D-93).

Made exactly as the dogs page is: the checks of the file, the escaping of every text, the anchors and
the layout are src/make_dogs.py's (D-92). This file has only the words above the contents box.

    python3 src/make_bikes.py           # checks data/bikes.yaml, then writes out/bikes-page.html
"""
from __future__ import annotations

import sys
from pathlib import Path

import make_dogs

SEAT61 = "https://www.seat61.com/bike-by-train.htm"
ECF = "https://ecf.com/media/ecf%20at%20velo-city/CLT/Cyclists%20Love%20Trains%202025%20Report.pdf"
RAILEUROPE = "https://help.raileurope.com/article/41750-taking-bikes-on-the-train"    # no entry draws on it (Matti, 29.12.2026)
NIGHT_TRAINS = "https://night-trains.eu/en/lines/bikes/"                              # nor on this one

# The words above the contents box (Claude's, 29.12.2026). {date} and {mark} as in make_dogs.INTRO.
INTRO = (
    "<p>How to take a bicycle on trains in Europe: which trains carry bicycles, what the bicycle "
    "ticket costs, whether a space must be reserved, what holds for folding and packed bicycles, "
    "and where to buy the ticket. The first part goes country by country, the second covers "
    "international trains.</p>"
    '<p class="dot-note">Compiled on {date}. Good pages to consult on the whole subject:</p>'
    '<ul class="dot-note">'
    '<li><a href="' + SEAT61 + '">The Man in Seat 61&#39;s guide to taking a bike by train</a>, '
    "one of the two starting points of this page</li>"
    '<li>the European Cyclists&#39; Federation&#39;s report <a href="' + ECF + '">Cyclists Love Trains 2025</a>, '
    "the other starting point; it rates long-distance trains only</li>"
    '<li>Rail Europe&#39;s <a href="' + RAILEUROPE + '">Can you bring bikes on trains in Europe and UK?</a></li>'
    '<li>night-trains.eu&#39;s list of <a href="' + NIGHT_TRAINS + '">night trains that take bikes in Europe</a></li>'
    "</ul>"
    '<p class="dot-note">The railways&#39; own pages were read for some countries. '
    "Every entry links its sources and says what it rests on. Where it says {mark}, that detail is "
    "still open. Rules and prices change, so check the operator&#39;s page before you travel.</p>"
)


def build(root: Path, out: Path | None = None, quiet: bool = False) -> Path:
    return make_dogs.build(root, out, quiet, name="bikes", intro=INTRO)


if __name__ == "__main__":                   # python3 src/make_bikes.py -> out/bikes-page.html, to paste into the blog page
    build(Path(__file__).resolve().parent.parent, Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None)
