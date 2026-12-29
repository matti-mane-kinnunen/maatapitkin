"""Load the leg/place data and build complete journeys from Helsinki.

A journey is built for a real travel date: each leg runs on the days its timetable
says (weekdays, validity period), changes take a realistic minimum time that depends
on the station, and any wait that spans the night becomes an explicit hotel stay
with a sensible earliest departure next morning.

Times inside the router are minutes since 00:00 on the start date (day 1).
"""
from __future__ import annotations

import datetime as dt
import functools
import heapq
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from zoneinfo import ZoneInfo

DAY = 1440
WEEKDAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


# time zone per country; everything not listed uses Central European Time
TZ = {"FI": "Europe/Helsinki", "EE": "Europe/Tallinn", "LV": "Europe/Riga", "LT": "Europe/Vilnius",
      "RO": "Europe/Bucharest", "MD": "Europe/Chisinau", "BG": "Europe/Sofia", "GR": "Europe/Athens",
      "UA": "Europe/Kyiv", "TR": "Europe/Istanbul", "CY": "Asia/Nicosia",
      "GB": "Europe/London", "IE": "Europe/Dublin", "PT": "Europe/Lisbon", "IS": "Atlantic/Reykjavik",
      "MA": "Africa/Casablanca", "TN": "Africa/Tunis", "DZ": "Africa/Algiers"}


def zone_name(place: dict) -> str:
    """The time zone of a place: its own `tz` first (the Canaries), else its country's in TZ, else
    Central European Time. The one rule - the build, and the Transitous lookups (transitous.tz_of)."""
    return place.get("tz") or TZ.get(str(place.get("country") or "").upper(), "Europe/Berlin")


def utc_offset(place: dict, date: dt.date, clock: int) -> int:
    """Minutes ahead of UTC at a place, on a date at a local clock time (handles summer time)."""
    z = ZoneInfo(zone_name(place))
    t = dt.datetime.combine(date, dt.time((clock // 60) % 24, clock % 60), z)
    return int(t.utcoffset().total_seconds() // 60)


def hm(s: str) -> int:
    h, m = str(s).strip().split(":")
    return int(h) * 60 + int(m)


def fmt_clock(t: int) -> str:
    t %= DAY
    return f"{t // 60:02d}:{t % 60:02d}"


def fmt_dur(mins: int) -> str:
    return f"{mins // 60} h {mins % 60:02d} min"


@functools.lru_cache(maxsize=None)
def norm_service(s: str) -> str:
    return re.sub(r"\s+", "", str(s or "")).upper()


EUROSTAR_RE = re.compile(r"(EST(?![A-Za-z])|EUROSTAR)", re.I)


def is_eurostar(service) -> bool:
    """A Eurostar by its name: "EST 9010", "EST GBSPX", "Eurostar". A name that only begins with ES is
    not one: European Sleeper's trains are "ES 452", a Lapland bus "Eskelisen 11:45" (29.12.2026).
    The same rule in router.js (isEurostar); the check-in and the CO2 figure use it."""
    return bool(EUROSTAR_RE.match(str(service or "").strip()))


def uk_eurostar(service, a: dict | None, b: dict | None) -> bool:
    """A Eurostar to or from Great Britain (a, b: the leg's two places): the one with passport and
    luggage checks before boarding, so with the check-in. A Eurostar that stays on the Continent
    (Paris - Brussels - Amsterdam / Köln, the former Thalys) is boarded like any train (D-91)."""
    return is_eurostar(service) and "GB" in (str((p or {}).get("country") or "").upper() for p in (a, b))


def overnight(dep: int, duration: int) -> bool:
    """A departure counts as a night service when it runs through 01:00-05:00 and takes at
    least 3 hours (22:11-08:21 yes; 23:13-00:43 no; a 02:35 local train no)."""
    if duration < 180:
        return False
    a, b = dep, dep + duration
    for d in range(a // DAY - 1, b // DAY + 1):
        if max(a, d * DAY + 60) < min(b, d * DAY + 300):
            return True
    return False


def parse_weekdays(spec) -> set[int] | None:
    """'mon-fri', 'daily', 'sat,sun', 'tue-thu,sat' -> {0..6}. None = every day."""
    if not spec or str(spec).lower() in ("daily", "all"):
        return None
    out: set[int] = set()
    for part in str(spec).lower().replace(" ", "").split(","):
        if "-" in part:
            a, b = (WEEKDAYS.index(x[:3]) for x in part.split("-"))
            out |= {d % 7 for d in range(a, b + 1 if b >= a else b + 8)}
        else:
            out.add(WEEKDAYS.index(part[:3]))
    return out


@dataclass
class Leg:
    idx: int
    frm: str
    to: str
    service: str
    mode: str = "train"
    dep: int | None = None          # clock minutes
    arr: int | None = None          # clock minutes (may be < dep: next day)
    duration: int = 0               # minutes travelling
    night: bool = False
    highlight: str | None = None
    note: str | None = None
    issue: str | None = None
    checked: str | None = None
    group: int = -1                 # index of the legs.yaml entry this departure came from
    group_size: int = 1             # number of departures in that entry
    weekdays: set[int] | None = None
    valid_from: dt.date | None = None
    valid_to: dt.date | None = None
    alternative: bool = False       # a faster bus where a train also goes: only when asked (D-68)
    uk_eurostar: bool = False       # a Eurostar to or from Great Britain: check-in before boarding (D-91)

    @property
    def timed(self) -> bool:
        return self.dep is not None

    def runs_on(self, d: dt.date) -> bool:
        if self.valid_from and d < self.valid_from:
            return False
        if self.valid_to and d > self.valid_to:
            return False
        return self.weekdays is None or d.weekday() in self.weekdays


@dataclass
class Network:
    places: dict
    legs: list[Leg]
    settings: dict
    not_covered: dict = field(default_factory=dict)
    window: dict | None = None      # legs.yaml `window: {from, to}`: the days a GTFS import covers (US, D-67)

    @property
    def capitals(self) -> list[str]:
        return [p for p, v in self.places.items() if v.get("capital")]


def _date(v):
    if v is None or isinstance(v, dt.date):
        return v
    return dt.date.fromisoformat(str(v))


def load(data_dir: Path) -> tuple[Network, list[str]]:
    """Return the network and a list of validation warnings."""
    pl = yaml.safe_load((data_dir / "places.yaml").read_text())
    lg = yaml.safe_load((data_dir / "legs.yaml").read_text())
    places = pl["places"]
    defaults = lg.get("defaults", {})
    warnings: list[str] = []
    for name, p in places.items():
        # YAML reads NO without quotes as false: Norway's trains then lose their CO2 factor, their
        # reservation fee and their ticket prices (Bodø, Moskenes, Kristiansand until 29.12.2026)
        c = (p or {}).get("country")
        if c not in (None, "") and not (isinstance(c, str) and re.fullmatch(r"[A-Za-z]{2}", c)):
            warnings.append(f"place {name}: country {c!r} is not a two-letter code - write it in quotes in places.yaml (country: \"NO\")")
    legs: list[Leg] = []
    for i, raw in enumerate(lg["legs"]):
        r = {**defaults, **raw}
        for end in ("from", "to"):
            if r[end] not in places:
                warnings.append(f"leg {i}: unknown place '{r[end]}' - add it to places.yaml")

        # One entry can hold one departure (dep/arr), a list of departures
        # (times: ["06:12-10:47", ...]) or a pattern (every: 30, first, last, duration).
        if "times" in r:
            slots = []
            for t in r["times"]:
                d, a_ = str(t).replace("–", "-").split("-")
                slots.append((hm(d), hm(a_)))
        elif "every" in r:
            step, first, last = int(r["every"]), hm(r.get("first", "06:00")), hm(r.get("last", "22:00"))
            dur = hm(r["duration"])
            slots = [(t, (t + dur) % DAY) for t in range(first, last + 1, step)]
        elif "dep" in r and "arr" in r:
            slots = [(hm(r["dep"]), hm(r["arr"]))]
        elif "duration" in r:
            slots = [None]
        else:
            warnings.append(f"leg {i} {r['from']}->{r['to']}: needs dep+arr, times, every or duration")
            continue

        for slot in slots:
            leg = Leg(idx=len(legs), frm=r["from"], to=r["to"], service=str(r.get("service", "")),
                      mode=r.get("mode", "train"), night=bool(r.get("night")),
                      highlight=r.get("highlight"), note=r.get("note"), issue=r.get("issue"),
                      checked=str(r.get("checked", "")), weekdays=parse_weekdays(r.get("runs")),
                      valid_from=_date(r.get("valid_from")), valid_to=_date(r.get("valid_to")),
                      alternative=bool(r.get("alternative")),
                      uk_eurostar=uk_eurostar(r.get("service"), places.get(r["from"]), places.get(r["to"])),
                      group=i, group_size=len(slots))
            if slot is None:
                leg.duration = hm(r["duration"])
            else:
                leg.dep, leg.arr = slot
                leg.duration = (leg.arr - leg.dep) % DAY + DAY * int(r.get("days", 0))
                if not leg.night and overnight(leg.dep, leg.duration):
                    leg.night = True          # a night train hidden in a list of day trains
            legs.append(leg)
        if r.get("issue"):
            warnings.append(f"{r['from']} -> {r['to']} ({r.get('service', '')}): {r['issue']}")
    return Network(places, legs, pl.get("settings", {}), pl.get("not_yet_covered", {}), lg.get("window")), warnings


class Router:
    """Earliest-arrival search with realistic changes and overnight stays.

    Rules (all configurable in places.yaml `settings`, per-place overrides allowed):
      * change between trains: `min_transfer` (place may override, e.g. Paris needs
        a cross-city transfer between stations)
      * staying on the same train (same service name with a number, dep == arr): no change time;
        a bare kind of train ("ICE" from a '*' lookup) gets the change time (29.12.2026)
      * ferry: `ferry_checkin` before departure; a Eurostar to or from Great Britain: `eurostar_checkin` (D-91)
      * to or from a bus: `bus_transfer` if set (place may override; US network, D-67)
      * if the wait at a place spans the night (contains `night_point`, 03:00), it is a
        hotel stay: the next departure must be at or after `morning_departure` (07:00;
        a place may set its own, e.g. Budapest 05:00 for the only day train to Bucharest)
        and at least `min_hotel_stay` after arriving (8 h: arrive 01:00, leave 09:00 at
        the earliest), unless it is a night train/ferry you board the same evening
      * `max_stay_nights`: never wait more than this many nights at one place
      * `quiet_hours` (00:00-05:00): nobody travels then except on night trains and
        night ferries; a wait that touches these hours before an ordinary train is a
        hotel night too
    """

    def __init__(self, net: Network, start_date: dt.date, night_trains: bool = True, alternatives: bool = False):
        self.net = net
        self.alternatives = alternatives      # True: faster buses where a train also goes (legs marked `alternative`)
        self.night_trains = night_trains      # False: no night trains or night buses (night ferries stay)
        self.start_date = start_date
        s = net.settings
        self.min_transfer = int(s.get("min_transfer", 10))
        self.ferry_checkin = int(s.get("ferry_checkin", 30))
        self.eurostar_checkin = int(s.get("eurostar_checkin", 45))
        # a change to or from a bus (US: Greyhound stops up to 6 km from the station, D-67); unset = min_transfer
        self.bus_transfer = int(s["bus_transfer"]) if s.get("bus_transfer") is not None else None
        self.night_point = hm(s.get("night_point", "03:00"))
        self.morning = hm(s.get("morning_departure", "07:00"))
        self.min_stay = hm(s.get("min_hotel_stay", "0:00"))    # FIX-07: at least this long in the hotel
        self.max_nights = int(s.get("max_stay_nights", 2))
        q0, q1 = str(s.get("quiet_hours", "00:00-05:00")).replace("–", "-").split("-")
        self.quiet = (hm(q0), hm(q1))
        self.out: dict[str, list[Leg]] = {}
        self._place_ct: dict[str, tuple] = {}
        self._runs: dict[tuple[int, int], bool] = {}
        # only departures that can run in the next `search_days` days (14): a GTFS import holds months of
        # timetable in date-bound entries, and the search skipping them one by one was 9x slower (US, D-67)
        last = start_date + dt.timedelta(days=int(s.get("search_days", 14)))
        for leg in net.legs:
            if not night_trains and leg.night and leg.mode != "ferry":
                continue
            if leg.alternative and not alternatives:
                continue
            if (leg.valid_to and leg.valid_to < start_date) or (leg.valid_from and leg.valid_from > last):
                continue
            self.out.setdefault(leg.frm, []).append(leg)

    def runs(self, leg: Leg, day: int) -> bool:
        """leg.runs_on() for day `day` of the search (0 = start date), remembered: the same
        departure is asked about millions of times per search."""
        key = (leg.idx, day)
        r = self._runs.get(key)
        if r is None:
            r = self._runs[key] = leg.runs_on(self.start_date + dt.timedelta(days=day))
        return r

    def date_of(self, t: int) -> dt.date:
        return self.start_date + dt.timedelta(days=t // DAY)

    # -- connection rules ---------------------------------------------------
    def change_time(self, place: str, incoming: Leg | None, nxt: Leg) -> int:
        if incoming is None:
            return 0
        if (incoming.dep is not None and nxt.dep is not None and incoming.arr == nxt.dep
                and norm_service(incoming.service) == norm_service(nxt.service)
                and re.search(r"\d", norm_service(incoming.service))):
            return 0                                          # stay on the same train - a name with a number (router.js)
        pc = self._place_ct.get(place)
        if pc is None:
            pc = self._place_ct[place] = self._change_times_at(place)
        if nxt.mode == "ferry":                       # a port next to the station may have its own (D-36)
            return pc[0]
        if nxt.uk_eurostar:
            return self.eurostar_checkin
        if (incoming.mode == "bus" or nxt.mode == "bus") and pc[2] is not None:
            return pc[2]                              # Lamy, Maricopa: Amtrak's own bus waits for the train
        return pc[1]

    def _change_times_at(self, place: str) -> tuple:
        """(ferry check-in, change time, bus change time or None) at a place, for change_time() -
        worked out once per place and search (18.12.2026)."""
        here = self.net.places.get(place, {})
        bus = (int(here.get("bus_transfer", self.bus_transfer))
               if ("bus_transfer" in here or self.bus_transfer is not None) else None)
        # a station's own change time wins: longer where you change station (Paris), shorter at
        # small border stations with planned same-platform connections (Valga, Mockava) (D-36)
        return (int(here.get("ferry_checkin", self.ferry_checkin)),
                int(here["min_transfer"]) if "min_transfer" in here else self.min_transfer, bus)

    def morning_at(self, place: str) -> int:
        """Earliest departure after a hotel night at this place: its own `morning_departure`
        (Budapest 05:00, the 05:05 day train to Bucharest) or the general setting."""
        here = self.net.places.get(place, {})
        return hm(here["morning_departure"]) if "morning_departure" in here else self.morning

    def min_stay_at(self, place: str) -> int:
        """At least this long in the hotel at this place: its own `min_hotel_stay` (Vigo 6:00 - the IC
        from Porto arrives 22:40, the first train to Santiago leaves 05:08) or the general setting."""
        here = self.net.places.get(place, {})
        return hm(here["min_hotel_stay"]) if "min_hotel_stay" in here else self.min_stay

    def in_quiet(self, t: int) -> bool:
        """Is clock time t inside the quiet hours (default 00:00-05:00)?"""
        return self.quiet[0] <= t % DAY < self.quiet[1]

    def overlaps_quiet(self, a: int, b: int) -> bool:
        for d in range(a // DAY - 1, b // DAY + 1):
            if max(a, d * DAY + self.quiet[0]) < min(b, d * DAY + self.quiet[1]):
                return True
        return False

    def stay_nights(self, a: int, b: int, nxt: Leg | None = None) -> int:
        """Hotel nights in a wait from a to b before leg `nxt`: each 03:00 (night_point)
        passed counts one; a wait touching the quiet hours before an ordinary train
        counts one even without passing 03:00 (arrive 01:10, leave 06:20)."""
        if nxt is not None and nxt.night and self.in_quiet(b):
            # a night ferry/train leaving after midnight (Palermo 02:30): you wait at the port and board
            # around midnight - the night is spent on board, so only nights before that evening count
            cut = (b // DAY) * DAY + self.quiet[0] - 1
            return self.nights_between(a, cut) if cut > a else 0
        n = self.nights_between(a, b)
        if n == 0 and b > a and not (nxt is not None and nxt.night) and self.overlaps_quiet(a, b):
            n = 1
        return n

    def is_stay(self, arrival: int, dep: int, nxt: Leg | None = None) -> bool:
        return self.stay_nights(arrival, dep, nxt) > 0

    def board(self, arrival: int, ready: int, leg: Leg, first_leg: bool = False) -> int | None:
        """First departure of `leg` the traveller can realistically take."""
        if not leg.timed:
            t = ready
            if not leg.night and self.in_quiet(t):                # nothing ordinary runs at night
                t = (t // DAY) * DAY + self.quiet[1]
            if not first_leg and self.is_stay(arrival, t, leg):
                t = max(t, (t // DAY) * DAY + self.morning_at(leg.frm), arrival + self.min_stay_at(leg.frm))
            return t
        for k in range(0, self.max_nights + 2):
            t = (ready // DAY + k) * DAY + leg.dep
            if t < ready or not self.runs(leg, t // DAY):
                continue
            if not leg.night and self.in_quiet(t):               # no ordinary trains in the quiet hours
                continue
            if not first_leg and self.is_stay(arrival, t, leg):
                if (t - arrival) // DAY >= self.max_nights:
                    return None
                if t % DAY < self.morning_at(leg.frm):         # no 05:00 starts after a hotel night
                    continue
                if t - arrival < self.min_stay_at(leg.frm):    # arrive 01:00 -> not before 09:00 (FIX-07)
                    continue
            return t
        return None

    # -- search ----------------------------------------------------------------
    OBJECTIVES = {
        "fastest":        lambda c, h, t: (t, c, h),
        "fewest_changes": lambda c, h, t: (c, t, h),
        "fewest_hotels":  lambda c, h, t: (h, t, c),
    }

    def nights_between(self, a: int, b: int) -> int:
        """How many night points (03:00) lie in the wait (a, b]."""
        first = (a - self.night_point) // DAY * DAY + self.night_point + DAY
        return 0 if first > b else (b - first) // DAY + 1

    def lower_bounds(self, target: str) -> dict[str, int]:
        """Least possible travel time from each place to `target`: leg durations only - no waits, no
        changes - over the legs this router uses. A true lower bound, so arriving at a place later than
        (target's arrival - bound) can never reach the target by then (the sweep's pruning, 17.12.2026)."""
        cache = self.__dict__.setdefault("_lbs", {})
        if target in cache:
            return cache[target]
        rev = self.__dict__.get("_rev")
        if rev is None:
            rev = {}
            for frm, legs in self.out.items():
                for leg in legs:
                    d = rev.setdefault(leg.to, {})
                    if leg.duration < d.get(frm, 1 << 60):
                        d[frm] = leg.duration
            self._rev = rev
        dist, pq = {target: 0}, [(0, target)]
        while pq:
            d, node = heapq.heappop(pq)
            if d > dist[node]:
                continue
            for frm, w in rev.get(node, {}).items():
                if d + w < dist.get(frm, 1 << 60):
                    dist[frm] = d + w
                    heapq.heappush(pq, (d + w, frm))
        cache[target] = dist
        return dist

    def search(self, origin: str, start: int = 0, objective: str = "fastest", until: int | None = None,
               deadline: dict[str, int] | None = None):
        """Dijkstra over states (place, incoming leg).

        Each state carries (changes, hotel nights, arrival time); `objective` decides
        which of them is minimised first (the others break ties). `until` ("fastest" only): stop
        once every arrival up to this time is settled - labels pop in arrival order, so nothing found
        later can arrive by then (the earlier-start sweep, 12.12.2026; as router.js).
        `deadline` (the sweep, 17.12.2026): {place: latest useful arrival}; a label arriving later
        (or at a place not listed) is dropped. With deadlines from lower_bounds() this drops only
        labels that cannot be part of a journey arriving by the targets' times - every label of such a
        journey, and its whole chain back to the origin, stays - so those journeys come out unchanged."""
        key = self.OBJECTIVES[objective]
        lab = {(origin, -1): (0, 0, start)}
        parent: dict = {(origin, -1): None}
        pq = [(key(0, 0, start), origin, -1)]
        done: set = set()                          # states popped with their final label
        while pq:
            k, node, inc = heapq.heappop(pq)
            if until is not None and objective == "fastest" and k[0] > until:
                break
            c, h, t = lab[(node, inc)]
            if key(c, h, t) < k or (node, inc) in done:
                continue
            done.add((node, inc))
            inc_leg = self.net.legs[inc] if inc >= 0 else None
            for leg in self.out.get(node, []):
                if (leg.to, leg.idx) in done:         # settled: a key only grows along a journey, so nothing
                    continue                          # found now can beat it - skip the boarding work (17.12.2026)
                ct = self.change_time(node, inc_leg, leg)
                dep = self.board(t, t + ct, leg, first_leg=inc_leg is None)
                if dep is None:
                    continue
                same_train = inc_leg is not None and ct == 0 and dep == t
                nc = c + (0 if inc_leg is None or same_train else 1)
                nh = h + (self.stay_nights(t, dep, leg) if inc_leg is not None else 0)
                nt = dep + leg.duration
                if deadline is not None and nt > deadline.get(leg.to, -1):
                    continue
                st = (leg.to, leg.idx)
                if st not in lab or key(nc, nh, nt) < key(*lab[st]):
                    lab[st] = (nc, nh, nt)
                    parent[st] = ((node, inc), dep)
                    heapq.heappush(pq, (key(nc, nh, nt), leg.to, leg.idx))
        best: dict[str, tuple] = {}
        for st, l in lab.items():
            if st[0] not in best or key(*l) < key(*lab[best[st[0]]]):
                best[st[0]] = st
        self._lab, self._parent, self._best = lab, parent, best
        self._dist = {st: l[2] for st, l in lab.items()}
        return best

    def _steps(self, legs: list[dict]) -> list[dict]:
        steps = []
        for i, s in enumerate(legs):
            if i:
                prev = legs[i - 1]
                n = self.stay_nights(prev["arr"], s["dep"], s["leg"])
                if n:
                    steps.append({"kind": "stay", "place": s["leg"].frm, "from": prev["arr"],
                                  "to": s["dep"], "nights": n})
                elif s["dep"] - prev["arr"] > 0 or s["leg"].service != prev["leg"].service:
                    steps.append({"kind": "change", "place": s["leg"].frm, "from": prev["arr"], "to": s["dep"]})
            steps.append({"kind": "leg", **s})
        return steps

    def journey(self, place: str) -> list[dict] | None:
        """Ordered list of steps: {'kind': 'leg'|'stay'|'change', ...} for the last search."""
        if place not in self._best:
            return None
        legs = []
        state = self._best[place]
        while self._parent.get(state):
            (prev, dep) = self._parent[state]
            legs.append({"leg": self.net.legs[state[1]], "dep": dep, "arr": self._dist[state]})
            state = prev
        legs.reverse()
        return self._steps(legs)

    # -- a stopover of the visitor's own choosing (IDEA-21 step 3, D-69) ---------
    def stopover(self, origin: str, stop: str, dest: str, start: int, nights: int,
                 leave_at: int | None = None) -> dict:
        """Fastest journey origin -> stop, `nights` nights there, then the fastest stop -> dest.

        The stay ends on the morning `nights` nights after arriving: the night is counted from
        `night_point`, so arriving at 00:30 the first night is the one already under way. The
        journey goes on from `leave_at` (default: the place's morning departure); the first
        departure after that is boarded as from home (no hotel-night rule). Returns
        {"steps": [...]} with a step {"kind": "stopover", place, from, to, nights}, or
        {"fail": "stop"} / {"fail": "dest"} when that half cannot be reached."""
        if stop in (origin, dest):
            return {"fail": "stop"}
        self.search(origin, start, "fastest")
        a = self.journey(stop)
        if not a:
            return {"fail": "stop"}
        arr = a[-1]["arr"]
        leave = leave_at if leave_at is not None else self.morning_at(stop)
        t = max(((arr - self.night_point) // DAY + nights) * DAY + leave, arr)
        self.search(stop, t, "fastest")
        b = self.journey(dest)
        if not b:
            return {"fail": "dest"}
        dep = b[0]["dep"]
        stay = {"kind": "stopover", "place": stop, "from": arr, "to": dep,
                "nights": self.nights_between(arr, dep)}
        return {"steps": a + [stay] + b}

    # -- all sensible trade-offs ------------------------------------------------
    def pareto(self, origin: str, start: int = 0, horizon_days: int = 10):
        """Keep every journey that is not beaten on all three of arrival time, changes
        and hotel nights. Returns {place: [label, ...]}; use pareto_journey(label)."""
        labels = [(0, 0, start, (origin, -1), None, None)]      # c, h, t, state, parent id, dep
        at_state: dict = {(origin, -1): [0]}
        pq = [(start, 0)]
        limit = start + horizon_days * DAY
        while pq:
            t, lid = heapq.heappop(pq)
            c, h, _, (node, inc), _, _ = labels[lid]
            if lid not in at_state.get((node, inc), []):
                continue                                         # dominated after it was queued
            inc_leg = self.net.legs[inc] if inc >= 0 else None
            for leg in self.out.get(node, []):
                ct = self.change_time(node, inc_leg, leg)
                cur = at_state.get((leg.to, leg.idx))
                if cur:
                    # Beaten before boarding? (18.12.2026) The leg leaves at the earliest at its next clock
                    # time after t + ct, changes and hotel nights can only grow (a change unless ct is 0) -
                    # if a label here already beats these lower bounds, the full check below would drop
                    # this one too, so skip the costly boarding rules. The same labels come out.
                    r = t + ct
                    lb_t = r + ((leg.dep - r) % DAY if leg.dep is not None else 0) + leg.duration
                    lb_c = c if inc_leg is None or ct == 0 else c + 1
                    if any(labels[o][0] <= lb_c and labels[o][1] <= h and labels[o][2] <= lb_t for o in cur):
                        continue
                dep = self.board(t, t + ct, leg, first_leg=inc_leg is None)
                if dep is None:
                    continue
                same_train = inc_leg is not None and ct == 0 and dep == t
                nc = c + (0 if inc_leg is None or same_train else 1)
                nh = h + (self.stay_nights(t, dep, leg) if inc_leg is not None else 0)
                nt = dep + leg.duration
                if nt > limit:
                    continue
                st = (leg.to, leg.idx)
                cur = at_state.setdefault(st, [])
                if any(labels[o][0] <= nc and labels[o][1] <= nh and labels[o][2] <= nt for o in cur):
                    continue
                cur[:] = [o for o in cur if not (nc <= labels[o][0] and nh <= labels[o][1] and nt <= labels[o][2])]
                labels.append((nc, nh, nt, st, lid, dep))
                cur.append(len(labels) - 1)
                heapq.heappush(pq, (nt, len(labels) - 1))
        self._plabels = labels
        out: dict[str, list] = {}
        for st, ids in at_state.items():
            for i in ids:
                out.setdefault(st[0], []).append(i)
        return {p: [(labels[i][0], labels[i][1], labels[i][2], i) for i in ids] for p, ids in out.items()}

    def pareto_journey(self, label_id: int) -> list[dict]:
        legs = []
        lid = label_id
        while self._plabels[lid][4] is not None:
            c, h, t, st, parent, dep = self._plabels[lid]
            legs.append({"leg": self.net.legs[st[1]], "dep": dep, "arr": t})
            lid = parent
        legs.reverse()
        return self._steps(legs)
