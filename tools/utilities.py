"""Turn notebook inline styles into token-based utility classes. Usage: utilities.py <site dir> <page.html> [...]"""
import re, sys, os, json
from html.parser import HTMLParser
root, pages = sys.argv[1], [x for x in sys.argv[2:] if x != "--strict"]
STRICT = "--strict" in sys.argv
FAMILY = lambda p: next((f for f in ("margin","padding","border","flex","gap","row-gap","column-gap","font","background","text-decoration","grid","overflow","inset","list-style","outline") if p == f or p.startswith(f + "-")), p)
FAMILY_FIX = {"row-gap":"gap","column-gap":"gap","flex-direction":"flex","flex-wrap":"flex","flex-grow":"flex","flex-shrink":"flex","flex-basis":"flex","font-size":"font","font-family":"font","font-weight":"font","font-style":"font","line-height":"font"}
def family(p): return FAMILY_FIX.get(p, FAMILY(p))
FONTS = {"'silkscreen', monospace":"mono","silkscreen, monospace":"mono","'excalifont', cursive":"hand","'figtree', sans-serif":"sans","'newsreader', georgia, serif":"serif"}
def util(tag, p, v):
    lv = v.lower()
    if p == "font-family": return FONTS.get(lv)
    if p == "font-size":
        m = re.fullmatch(r"(\d+)px", lv); return f"fs-{m.group(1)}" if m else None
    if p == "letter-spacing":
        m = re.fullmatch(r"0\.(0\d|1)0?em", lv); return {"0.04em":"ls-04","0.06em":"ls-06","0.08em":"ls-08","0.1em":"ls-10"}.get(lv)
    if p == "line-height":
        m = re.fullmatch(r"(\d(?:\.\d{1,2})?)", lv); return f"lh-{round(float(m.group(1))*100)}" if m else None
    if p == "color":
        if tag == "a": return None
        m = re.fullmatch(r"var\(--([a-z0-9-]+)\)", lv); return f"c-{m.group(1)}" if m else None
    if p == "font-weight": return f"fw-{lv}" if lv in ("400","500","600","700","800","900") else None
    if p == "font-style": return "italic" if lv == "italic" else None
    if p == "text-decoration": return "no-underline" if lv == "none" else None
    if p == "text-align": return {"center":"ta-center","right":"ta-right","left":"ta-left"}.get(lv)
    if p == "white-space": return "nowrap" if lv == "nowrap" else None
    if p == "text-transform": return "upper" if lv == "uppercase" else None
    if p == "margin": return {"0":"m-0"}.get(lv)
    if p == "margin-top": return {"0":"mt-0","auto":"mt-auto"}.get(lv)
    if p == "padding": return {"0":"p-0"}.get(lv)
    if p == "display": return {"flex":"flex","block":"block","grid":"grid","inline-flex":"inline-flex","inline-block":"inline-block"}.get(lv)
    if p == "flex-direction": return "col" if lv == "column" else None
    if p == "gap":
        m = re.fullmatch(r"(\d+)px", lv); return f"gap-{m.group(1)}" if m else None
    if p == "align-items": return {"center":"items-center","flex-start":"items-start","baseline":"items-baseline","flex-end":"items-end"}.get(lv)
    if p == "justify-content": return {"space-between":"justify-between","center":"justify-center","flex-start":"justify-start","flex-end":"justify-end"}.get(lv)
    if p == "flex-wrap": return "wrap" if lv == "wrap" else None
    if p == "flex": return {"1":"flex-1","0 0 auto":"flex-none"}.get(lv)
    if p == "width": return "w-full" if lv == "100%" else None
    if p == "height": return "h-auto" if lv == "auto" else None
    if p == "position": return "relative" if lv == "relative" else None
    if p == "box-sizing": return "border-box" if lv == "border-box" else None
    if p == "list-style": return "list-none" if lv == "none" else None
    return None
def parse(s):
    out = []
    for part in s.split(";"):
        if ":" in part:
            k, v = part.split(":", 1); out.append((k.strip().lower(), re.sub(r"\s+", " ", v.strip())))
    return out
VOID = {"img","br","hr","meta","link","input","source","area","col","embed","param","track","wbr"}
class Finder(HTMLParser):
    def __init__(s, text):
        super().__init__(convert_charrefs=False); s.stack = []; s.hits = []
        s.lines = [0]
        for line in text.splitlines(True): s.lines.append(s.lines[-1] + len(line))
    def handle_starttag(s, tag, attrs):
        a = dict(attrs)
        guarded = any(g for _, g in s.stack) or "data-keep" in a or tag == "svg"
        hooked = "id" in a or any(k.startswith("data-") for k in a) or (tag == "li" and s.stack and s.stack[-1][0] == "ol")
        if "style" in a and not guarded and "class" not in a and not (STRICT and hooked):
            line, col = s.getpos(); s.hits.append((s.lines[line-1] + col, s.get_starttag_text(), tag))
        if tag not in VOID: s.stack.append((tag, guarded))
    def handle_startendtag(s, tag, attrs): s.handle_starttag(tag, attrs); s.stack.pop() if tag not in VOID else None
    def handle_endtag(s, tag):
        for i in range(len(s.stack) - 1, -1, -1):
            if s.stack[i][0] == tag: del s.stack[i:]; break
used = {}
report = {}
for pg in pages:
    path = os.path.join(root, pg); t = open(path, encoding="utf-8").read()
    fm_end = t.index("\n---\n", 4) + 5; head, body = t[:fm_end], t[fm_end:]
    fd = Finder(body); fd.feed(body)
    out = []; last = 0; moved = kept = 0; emptied = 0
    for off, raw, tag in fd.hits:
        assert body[off:off+len(raw)] == raw, "offset mismatch"
        m = re.search(r'\sstyle="([^"]*)"', raw); decls = parse(m.group(1))
        props = dict(decls)
        mapped = {p: util(tag, p, v) for p, v in props.items()}
        stay_fams = {family(p) for p, u in mapped.items() if not u}
        classes, inline = [], []
        for p, v in props.items():
            u = mapped[p]
            if u and family(p) not in stay_fams: classes.append(u); used[u] = (p, v)
            else: inline.append(f"{p}: {v}")
        if not classes: continue
        moved += len(classes); kept += len(inline)
        new = raw[:m.start()] + f' class="{" ".join(classes)}"' + (f' style="{"; ".join(inline)}"' if inline else "") + raw[m.end():]
        if not inline: emptied += 1
        out.append(body[last:off]); out.append(new); last = off + len(raw)
    out.append(body[last:])
    open(path, "w", encoding="utf-8").write(head + "".join(out))
    report[pg] = dict(elements=len(fd.hits), declarations_moved=moved, declarations_left_inline=kept, style_attrs_removed=emptied)
json.dump({u: list(pv) for u, pv in sorted(used.items())}, open(os.path.join(os.path.dirname(__file__), "used-utilities.json"), "w"), indent=1)
print(json.dumps(report, indent=1)); print(len(used), "utility classes used")
