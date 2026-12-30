"""Shared by the statistics scripts: where things are, and the project's own router and data.

The repository whose data/ and src/ are used is the one this folder sits in. To use another checkout (the
commit the stored journeys were made from, say), set MAATAPITKIN_REPO to its path.
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent                                   # statistics_study/
REPO = Path(os.environ.get("MAATAPITKIN_REPO") or HERE.parent).resolve()
OUT = HERE / "out"
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "src"))
import geo  # noqa: E402
from journeys import DAY, Router, fmt_clock, load, overnight, utc_offset  # noqa: E402

__all__ = ["HERE", "REPO", "OUT", "DAY", "Router", "fmt_clock", "geo", "load", "overnight", "utc_offset",
           "network", "data_now", "MADE_FROM", "same_data"]
MADE_FROM = OUT / "made-from.json"                # which data the stored journeys were worked out from (snapshot.py)


def network():
    return load(REPO / "data")


def data_now() -> dict:
    """The data files of REPO as they are now: their SHA-256, and the commit if git knows it."""
    sha = lambda name: hashlib.sha256((REPO / "data" / name).read_bytes()).hexdigest()
    try:
        commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        commit = None
    return {"commit": commit, "legs_yaml_sha256": sha("legs.yaml"), "places_yaml_sha256": sha("places.yaml")}


def same_data() -> tuple:
    """(True, "") if REPO's data is what the stored journeys were made from, else (False, why)."""
    if not MADE_FROM.exists():
        return False, f"{MADE_FROM} is missing - run snapshot.py when the journeys are worked out"
    then, now = json.loads(MADE_FROM.read_text()), data_now()
    for k in ("legs_yaml_sha256", "places_yaml_sha256"):
        if then[k] != now[k]:
            short = then["commit"][:7]
            other = REPO.parent / f"maatapitkin-{short}"
            return False, (f"data/{k.split('_yaml')[0]}.yaml of {REPO} is not the file the stored journeys were worked out from "
                           f"(commit {short}, data generated {then.get('data_generated')}).\n"
                           "The journeys in out/ name the legs by their place in that file, so with other data they mean nothing.\n"
                           f"Either use that commit's files:  git -C {REPO} worktree add {other} {short}\n"
                           f"                                 MAATAPITKIN_REPO={other} python3 ...\n"
                           "or work the journeys out again from today's data (README.md, Order).")
    return True, ""
