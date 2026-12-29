#!/usr/bin/env python3
"""Publish a new trip.html without building the maps again (D-89).

The trip planner is built in a second from data/ and src/; the eight maps take most of an hour.
But GitHub Pages is published as one bundle - the whole site at once. So a trip-only update takes
the bundle that is published now, checks it, puts the new trip page into it, and publishes that.
Used by .github/workflows/update-trip.yml:

    python3 publish_trip.py find                    # which published bundle to start from (GitHub API)
    python3 publish_trip.py find --expect RUN_ID    # ... and is it still that one? (just before publishing)
    python3 publish_trip.py build bundle out/site   # unpack bundle/artifact.tar, check it, build the trip page into it

It refuses rather than guesses (exit code 1, nothing is published) when
  - a full map update is running or waiting (it will publish the trip page too),
  - no published bundle is left to start from (they are kept 45 days),
  - the bundle lacks a page, or a page in it is suspiciously small,
  - the timetable data in this commit is not the data that is published (router-data.js differs:
    legs.yaml or places.yaml changed, or the code that writes it) - then the maps must be built too,
  - building the trip page changed any file that is not the trip planner's own.
"""
from __future__ import annotations

import argparse
import fnmatch
import functools
import hashlib
import json
import os
import re
import sys
import tarfile
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

MAPS_WORKFLOW = "update-map.yml"
BUNDLE = "github-pages"                  # the artifact actions/upload-pages-artifact makes; in it, artifact.tar
DEPLOY_JOB = "deploy"                    # the job that publishes, in both workflows
MIN_PAGE = 100_000                       # bytes: a map page is megabytes, router-data.js most of one
MIN_TRIP = 50_000
# what a trip-only update may change (src/make_trip.py writes exactly these)
TRIP_FILES = ("trip.html", "trip-sw.js", "trip.webmanifest", "wiki-*.json", "trip-*.png")


# --- which published bundle to start from (GitHub API) ----------------------------------------
def maps_busy(runs: list[dict]) -> list[dict]:
    """The runs of the map workflow that are not finished (running, queued, waiting ...)."""
    return [r for r in runs if r.get("status") != "completed"]


def newest_published(artifacts: list[dict], jobs_of, branch: str) -> dict | None:
    """The newest bundle that was really published: not expired, made on `branch`, and its run's
    deploy job succeeded. jobs_of(run_id) gives that run's jobs."""
    live = [a for a in artifacts if a.get("name") == BUNDLE and not a.get("expired")
            and (a.get("workflow_run") or {}).get("head_branch") == branch]
    for a in sorted(live, key=lambda a: a["created_at"], reverse=True):
        jobs = jobs_of(a["workflow_run"]["id"])
        if any(j.get("name") == DEPLOY_JOB and j.get("conclusion") == "success" for j in jobs):
            return a
    return None


def find(get, repo: str, branch: str) -> dict:
    """{go, why, run_id?, created?} - get(path) reads the GitHub API."""
    runs = get(f"/repos/{repo}/actions/workflows/{MAPS_WORKFLOW}/runs?per_page=20")["workflow_runs"]
    busy = maps_busy(runs)
    if busy:
        return {"go": False, "why": f"A map update is {busy[0]['status'].replace('_', ' ')} (run {busy[0]['id']}): it publishes "
                                    "the trip page as well. Run this again when it has finished."}
    arts = get(f"/repos/{repo}/actions/artifacts?name={BUNDLE}&per_page=50")["artifacts"]
    a = newest_published(arts, lambda run: get(f"/repos/{repo}/actions/runs/{run}/jobs?per_page=100")["jobs"], branch)
    if a is None:
        return {"go": False, "why": f"No published site bundle is left to start from ({len(arts)} '{BUNDLE}' artifacts seen, "
                                    "none of them published from this branch and still kept). Run *Update map* once."}
    return {"go": True, "why": f"Starting from the site published by run {a['workflow_run']['id']} ({a['created_at']}).",
            "run_id": a["workflow_run"]["id"], "created": a["created_at"]}


def github_get(path: str):
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
    req = urllib.request.Request(os.environ.get("GITHUB_API_URL", "https://api.github.com") + path,
                                 headers={"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
                                          **({"Authorization": f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


# --- the bundle: unpack, check, build the trip page into it --------------------------------------
def unpack(tar_path: Path, site: Path) -> None:
    """artifact.tar -> site/. Only ordinary files and folders inside site/ (tarfile's 'data' filter
    refuses links, devices and paths that lead outside), into a folder that must be new or empty."""
    if site.exists() and any(site.iterdir()):
        raise ValueError(f"{site} is not empty")
    site.mkdir(parents=True, exist_ok=True)
    with tarfile.open(tar_path) as t:
        if HAS_DATA_FILTER:
            t.extractall(site, filter="data")
        else:                                   # Python before 3.9.17 / 3.10.12 / 3.11.4 (macOS's own 3.9)
            t.extractall(site, members=safe_members(t, site))


# tarfile's 'data' filter came in Python 3.12 and in 3.8.17, 3.9.17, 3.10.12, 3.11.4; older Pythons
# (macOS's own python3 is 3.9.6) get the same rules from safe_members (Matti's commit hook, 29.12.2026)
HAS_DATA_FILTER = hasattr(tarfile, "data_filter")


def safe_members(t: tarfile.TarFile, site: Path) -> list[tarfile.TarInfo]:
    """The 'data' filter's rules by hand: only ordinary files and folders, nothing that leads out of
    site/ (absolute paths, '..'), no special permission bits. Every member is checked before anything
    is written, so a bad archive leaves the folder empty."""
    root = site.resolve()
    out = []
    for m in t.getmembers():
        if not (m.isfile() or m.isdir()):
            raise tarfile.TarError(f"{m.name}: not an ordinary file or folder")
        target = (root / m.name).resolve()
        if m.name.startswith(("/", "\\")) or (target != root and root not in target.parents):
            raise tarfile.TarError(f"{m.name}: leads outside {site}")
        m.mode = 0o755 if m.isdir() or m.mode & 0o100 else 0o644      # no set-uid / group / world-write bits
        out.append(m)
    return out


def expected_files(root: Path) -> list[str]:
    """Every page the site must have: one per origin in data/places.yaml and data/us/places.yaml
    (as build.py names them), and each network's router-data.js."""
    out = []
    for data, prefix in ((root / "data", ""), (root / "data" / "us", "us/")):
        if not (data / "places.yaml").exists():
            continue
        origins = (yaml.safe_load((data / "places.yaml").read_text(encoding="utf-8")).get("settings") or {}).get("origins") or {}
        for name, cfg in origins.items():
            slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")          # as build.py's slugify
            out.append(prefix + ((cfg or {}).get("page") or f"{slug}.html"))
        out.append(prefix + "router-data.js")
    return out


def check_site(site: Path, root: Path, trip: bool) -> list[str]:
    """What is wrong with the site folder (empty list: nothing)."""
    problems = []
    for f in expected_files(root) + (["trip.html"] if trip else []):
        p, least = site / f, MIN_TRIP if f == "trip.html" else MIN_PAGE
        if not p.is_file():
            problems.append(f"`{f}` is missing")
        elif p.stat().st_size < least:
            problems.append(f"`{f}` is only {p.stat().st_size:,} bytes (at least {least:,} expected)")
    return problems


@functools.lru_cache(maxsize=2)
def network_js(root: Path) -> str:
    """router-data.js as this commit's data gives it (reading legs.yaml takes a second or two: once)."""
    from journeys import load
    from router_data import to_js
    return to_js(load(root / "data")[0])


def network_differs(site: Path, root: Path) -> str | None:
    """Is the published router-data.js what this commit's data gives? None when it is."""
    ours, theirs = network_js(root).encode(), (site / "router-data.js").read_bytes()
    if ours == theirs:
        return None
    return (f"the timetable data in this commit is not the published one (router-data.js: {len(theirs):,} bytes published, "
            f"{len(ours):,} from this commit) - legs.yaml or places.yaml changed, or the code that writes the file. "
            "The maps must be built too: run *Update map*")


def hashes(site: Path) -> dict[str, str]:
    return {p.relative_to(site).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(site.rglob("*")) if p.is_file()}


def assemble(tar_path: Path, site: Path, root: Path = ROOT) -> dict:
    """Unpack the published bundle into `site`, check it, build the trip page into it.
    {problems: [...], changed: [...], files: n, bytes: n} - publish only when there are no problems
    and something changed."""
    unpack(tar_path, site)
    problems = check_site(site, root, trip=False)
    if not problems:
        d = network_differs(site, root)
        problems += [d] if d else []
    before = hashes(site)
    if problems:
        return {"problems": problems, "changed": [], "files": len(before), "bytes": sum(p.stat().st_size for p in site.rglob("*") if p.is_file())}
    import make_trip
    make_trip.build(root, site)
    after = hashes(site)
    changed = sorted(f for f in after if before.get(f) != after[f])
    gone = sorted(f for f in before if f not in after)
    foreign = [f for f in changed + gone if not any(fnmatch.fnmatch(f, pat) for pat in TRIP_FILES)]
    if foreign:
        problems.append("building the trip page changed files that are not its own: " + ", ".join(f"`{f}`" for f in foreign))
    problems += check_site(site, root, trip=True)
    return {"problems": problems, "changed": changed, "files": len(after),
            "bytes": sum(p.stat().st_size for p in site.rglob("*") if p.is_file())}


# --- command line -------------------------------------------------------------------------------
def say(text: str) -> None:
    """To the log and to the run's summary page."""
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text + "\n")


def output(**kv) -> None:
    """Step outputs for the workflow (key=value lines in $GITHUB_OUTPUT)."""
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.writelines(f"{k}={v}\n" for k, v in kv.items())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], epilog=__doc__.split("\n\n", 1)[1],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("find", help="the published bundle to start from")
    f.add_argument("--expect", metavar="RUN_ID", help="fail unless it is still the bundle of this run")
    f.add_argument("--branch", default=os.environ.get("DEFAULT_BRANCH", "main"))
    b = sub.add_parser("build", help="unpack the bundle, check it, build the trip page into it")
    b.add_argument("tar", type=Path, help="artifact.tar, or the folder it was downloaded into")
    b.add_argument("site", type=Path)
    a = ap.parse_args()

    if a.cmd == "find":
        repo = os.environ.get("GITHUB_REPOSITORY")
        if not repo:
            sys.exit("GITHUB_REPOSITORY is not set (owner/name) - this command is for the workflow")
        r = find(github_get, repo, a.branch)
        if a.expect:
            if r["go"] and str(r.get("run_id")) == str(a.expect):
                print(f"Still the newest published site (run {a.expect}).")
                return 0
            say(f"**Not published.** The site changed while this run worked: {r['why']}")
            return 1
        say("## Trip planner update\n\n" + r["why"])
        output(go=str(r["go"]).lower(), run_id=r.get("run_id", ""))
        return 0                           # "a map update is running" is not a failure: nothing to do now

    tar = a.tar
    if tar.is_dir():                       # wherever `gh run download` put it
        found = sorted(tar.rglob("artifact.tar"))
        if len(found) != 1:
            say(f"\n**Not published** - expected one artifact.tar under `{tar}`, found {len(found)}.")
            output(publish="false")
            return 1
        tar = found[0]
    r = assemble(tar, a.site)
    mb = r["bytes"] / 1e6
    if r["problems"]:
        say("\n**Not published** - the site stays as it is:\n\n" + "\n".join(f"- {p}" for p in r["problems"]))
        output(publish="false")
        return 1
    if not r["changed"]:
        say(f"\nThe trip page is already the published one ({r['files']} files, {mb:.0f} MB checked) - nothing to publish.")
        output(publish="false")
        return 0
    say(f"\nNew in the site ({r['files']} files, {mb:.0f} MB; the maps as they were):\n\n" + "\n".join(f"- `{f}`" for f in r["changed"]))
    output(publish="true")
    return 0


if __name__ == "__main__":
    sys.exit(main())
