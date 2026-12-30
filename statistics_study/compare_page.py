"""Compare what the published dashboard reports having shown (its `page` document) with the local test page.
     python3 -I compare_page.py <page document file> <local html from web/text.cjs>"""
import sys, json, re, html, difflib
line = open(sys.argv[1]).read().split("\n")[0]
real = json.loads(line[line.index("{"):])["data"]["html"]
local = open(sys.argv[2]).read()
def words(s):
    s = re.sub(r"<(script|style)\b.*?</\1>", " ", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip().split(" ")
a, b = words(real), words(local)
print("words: published", len(a), "local", len(b))
print("svg:", real.count("<svg"), local.count("<svg"), " tr:", real.count("<tr"), local.count("<tr"), " path:", real.count("<path"), local.count("<path"), " rect:", real.count("<rect"), local.count("<rect"), " circle:", real.count("<circle"), local.count("<circle"), " text:", real.count("<text"), local.count("<text"))
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
n = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal": continue
    n += 1
    if n <= 40: print(tag, "| published:", " ".join(a[i1:i2])[:160], "| local:", " ".join(b[j1:j2])[:160])
print("differences:", n, " ratio", round(sm.ratio(), 4))
