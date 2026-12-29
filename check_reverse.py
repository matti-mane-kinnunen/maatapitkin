#!/usr/bin/env python3
"""Which pairs.txt lines have no line back (B -> A), and which places nothing leaves from.

    python3 check_reverse.py

Reads pairs.txt with the names and aliases of places.yaml and names.yaml. Only reports;
it never edits pairs.txt. A place with lines in but none out cannot be a start in trip.html."""
import yaml,re,collections,unicodedata
P=yaml.safe_load(open('data/places.yaml'))['places']
def f(x): return unicodedata.normalize('NFKD',x).encode('ascii','ignore').decode().lower().strip()
key={}
for k,v in P.items():
    for a in [k]+list(v.get('aliases') or []): key[f(a)]=k
names=yaml.safe_load(open('data/names.yaml')) or {}
for k,v in names.items():
    if isinstance(v,dict):
        for x in v.values(): key.setdefault(f(str(x)),k)
pairs=collections.defaultdict(set)   # (a,b) -> kinds
for l in open('pairs.txt',encoding='utf-8'):
    if l.lstrip().startswith('#') or '->' not in l: continue
    m=re.match(r'\s*(.+?)\s*->\s*(.+?)\s*:\s*(.*)',re.split(r'\s#', l)[0])
    if not m: continue
    a,b,svc=m.groups()
    A,B=key.get(f(a)),key.get(f(b))
    if not A or not B: print("??",l.strip()[:80]); continue
    kind='*' if '*' in svc else ('bus' if re.search(r'\bbus\b',svc) else 'ferry' if re.search(r'\bferry\b',svc) else 'own')
    pairs[(A,B)].add(kind)
outd=collections.Counter(a for a,b in pairs); ind=collections.Counter(b for a,b in pairs)
miss=sorted(((a,b),k) for (a,b),k in pairs.items() if (b,a) not in pairs)
star=[(a,b) for (a,b),k in miss if '*' in k]; other=[((a,b),k) for (a,b),k in miss if '*' not in k]
print(f"pairs {len(pairs)}, one-way {len(miss)}: '*' lines {len(star)}, own times {len(other)}\n")
print("== '*' lines with no way back (could add the reverse as '*'):")
for a,b in star: print(f"  {b} -> {a}")
print("\n== own-time/ferry/bus lines with no way back (need times):")
for (a,b),k in other: print(f"  {b} -> {a}    [{','.join(sorted(k))}]")
print("\n== places nothing leaves from:", sorted(p for p in ind if not outd[p]))
print("== places nothing arrives at:", sorted(p for p in outd if not ind[p]))
dead={p for p in ind if not outd[p]}
sub=[(b,a) for a,b in star if b in dead]
print("\n== reverse '*' lines out of dead ends:",len(sub),"lines,",len({x for x,_ in sub}),"places")
for x,y in sub: print(f"  {x} -> {y}")
print("dead ends with no '*' line in:",sorted(dead-{x for x,_ in sub}))
