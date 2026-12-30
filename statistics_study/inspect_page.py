"""What the open dashboard showed (the type's `page` document): the lead, the headline numbers, any placeholder left."""
import sys, json, re, html
line = open(sys.argv[1]).read().split("\n")[0]
i = line.index("{"); doc = json.loads(line[i:])
d = doc["data"]
print({k: (v if k != "html" else f"{len(v)} chars") for k, v in d.items()})
h = d["html"]
text = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
m = re.search(r'<p class="mp-lead">(.*?)</p>', h, re.S); print("LEAD:", text(m.group(1)) if m else None)
for k in re.findall(r'<div class="mp-kpi"[^>]*>(.*?)</div>', h, re.S): print("KPI:", text(k))
for s in re.findall(r'<p class="mp-say">(.*?)</p>', h, re.S): print("SAY:", text(s)[:230])
draws = re.findall(r'data-draw="([^"]+)"[^>]*>([^<]{0,40})', h)
print("drawings:", len(draws), "still a dash:", [n for n, t in draws if t.strip() == "—"])
print("svg charts:", h.count("<svg"), "tables rows:", h.count("<tr"), "rb rows:", h.count('rb-row'))
print("skeletons left:", len(re.findall(r'class="[^"]*dash-skeleton', h)), "messages:", [text(x) for x in re.findall(r'<p class="mp-msg">(.*?)</p>', h)])
