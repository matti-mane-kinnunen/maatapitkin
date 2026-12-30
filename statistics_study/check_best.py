"""The 'shortest journey of the day' against the Python router: leaving at its departure time gives its arrival,
and leaving one minute later arrives later (so it is the latest departure for that arrival)."""
import datetime as dt

from lib import DAY, fmt, fmt_clock, NET, read_batch, Router, TUE

P, F, steps = read_batch()
ok = n = 0
for o, d, nt in (("Berlin", "Rome", 1), ("Paris", "Warsaw", 0), ("Vatican", "Vienna", 1), ("Lisbon", "Madrid", 1)):
    pairs = P[(o, TUE, nt)][d]
    best = min(pairs, key=lambda p: (p[1] - p[0] - p[2], p[0]))
    r = Router(NET, dt.date.fromisoformat(TUE), night_trains=bool(nt))
    b = r.search(o, best[0], "fastest"); a0 = r._lab[b[d]][2]
    b = r.search(o, best[0] + 1, "fastest"); a1 = r._lab[b[d]][2] if d in b else None
    good = a0 == best[1] and (a1 is None or a1 > best[1])
    n += 1; ok += good
    print(f"{o} -> {d} nt={nt}: batch leaves {fmt_clock(best[0])}, arrives day {best[1] // DAY} {fmt_clock(best[1])} ({fmt(best[1] - best[0] - best[2])}); "
          f"python from that minute: {a0 == best[1]}, a minute later arrives {'never' if a1 is None else 'day %d %s' % (a1 // DAY, fmt_clock(a1))} -> {'ok' if good else 'DIFFERENT'}; pairs that day: {len(pairs)}")
print(ok, "of", n, "confirmed")
