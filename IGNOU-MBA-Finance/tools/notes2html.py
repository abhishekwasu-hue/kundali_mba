# usage: python3 notes2html.py <notes.md> <out.html> [<out.pdf>]
# Markdown notes -> standalone offline HTML (interactive markmap mindmaps) and optional PDF.
# Mindmaps: fenced blocks ```markmap ... ``` containing markdown headings / bullet lists.
import sys, re, html, base64, json, subprocess, os, tempfile, markdown

S = "/tmp/claude-0/s/384638282085/scratchpad"
NM = S + "/mm/node_modules"
src, out_html = sys.argv[1], sys.argv[2]
out_pdf = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else None
md = open(src, encoding="utf-8").read()
PAPER = bool(re.match(r"# .*Solved Paper", md))

# 1. pull out markmap blocks
maps = []
def grab(m):
    maps.append(m.group(1).strip("\n"))
    return f"\n\n@@MARKMAP{len(maps)-1}@@\n\n"
md = re.sub(r"```markmap\n([\s\S]*?)```", grab, md)


if PAPER: md = re.sub(r"^(#{3,4} .*?) (\([^()\n]*[\u0900-\u097f][^\n]*\)) ?(\[\d+ marks\])[ ]*$", r"\1 \3 \2", md, flags=re.M)
# 1a. solved papers: a simple chain of steps -> a row of boxes that wraps (saves half a page)
def _chain(m):
    lab, edges = {}, []
    for l in m.group(1).strip().split("\n")[1:]:
        l = l.strip().rstrip(";")
        if not l or l.startswith(("%%", "style", "classDef", "class ")): continue
        if re.search(r"--\s|\|", l) or "&" in l or "subgraph" in l: return m.group(0)
        ids = []
        for part in re.split(r"\s*-->\s*", l):
            k = re.fullmatch(r'(\w+)(?:\s*[\[({]+"?(.*?)"?[\])}]+)?', part.strip())
            if not k: return m.group(0)
            if k.group(2): lab[k.group(1)] = k.group(2)
            ids.append(k.group(1))
        edges += list(zip(ids, ids[1:]))
    src = {a for a, b in edges}
    if len(src) == 1 and 3 <= len(edges) <= 8 and all(x in lab for e in edges for x in e):  # one root, only leaves
        return ('\n\n<div class="fan"><div class="stp root">' + lab[edges[0][0]] + '</div><div class="ar">&#8595;</div><div class="steps">' +
                "".join(f'<div class="stp">{lab[b]}</div>' for a, b in edges) + "</div></div>\n\n")
    nxt = dict(edges)
    if len(nxt) != len(edges) or len(set(nxt.values())) != len(edges) or len(edges) < 2: return m.group(0)
    st = [a for a in nxt if a not in nxt.values()]; loop = not st
    cur = st[0] if st else edges[0][0]; seq = []
    while cur and cur not in seq: seq.append(cur); cur = nxt.get(cur)
    if len(seq) != len(set(sum(map(list, edges), []))) or any(x not in lab for x in seq): return m.group(0)
    clean = lambda x: re.sub(r"<br\s*/?>", "<br>", x)
    return ('\n\n<div class="steps">' + "".join(f'<div class="stp">{clean(lab[x])}</div>' + ('<div class="ar">&#10142;</div>' if i < len(seq) - 1 else "") for i, x in enumerate(seq)) +
            ('<div class="ar">&#8634; back to start</div>' if loop else "") + "</div>\n\n")
if PAPER: md = re.sub(r"```mermaid\n\s*((?:flowchart|graph)[\s\S]*?)```", _chain, md)
# 1b. mermaid diagrams -> inline SVG (same dark config as md2pdf)
if "```mermaid" in md:
    MMDC = "/root/.npm/_npx/668c188756b835f3/node_modules/.bin/mmdc"
    BG = "#14171f"
    w = tempfile.mkdtemp(dir=S + "/pdf")
    md = md.replace("flowchart LR", "flowchart TD")
    def _pie(m):
        b = m.group(1); t = re.search(r'^[ \t]*pie[ \t]+title[ \t]+(.+)$|^[ \t]*title[ \t]+(.+)$', b, re.M)
        if not t: return m.group(0)
        tt = (t.group(1) or t.group(2)).strip().strip('"')
        b = b[:t.start()] + ("pie" if t.group(1) else "") + b[t.end():]
        return f"```mermaid{b}```\n\n*{tt}*"
    md = re.sub(r"```mermaid(\s*pie[\s\S]*?)```", _pie, md)
    cfg={"flowchart":{"curve":"basis","padding":14,"nodeSpacing":36,"rankSpacing":46},"themeCSS":".node rect,.node polygon,.node path{stroke-width:1.6px !important;filter:none !important}.node .label-container{rx:9px;ry:9px}.edgeLabel,.edgeLabel p,.edgeLabel rect{background:#14171f !important;fill:#14171f !important;color:#ffd79a !important}.edgePath path,.flowchart-link{stroke:#8fb7e0 !important;stroke-width:1.8px !important}.section-root text{fill:#ffffff !important}.section-root span{color:#ffffff !important}.section-root rect,.section-root circle,.section-root path,.section-root polygon{fill:#b45309 !important}","theme":"base","themeVariables":{"darkMode":True,"background":BG,"mainBkg":"#1d3557","nodeBorder":"#5fa8ff","textColor":"#e6e9ef","titleColor":"#ffd79a","clusterBkg":"#191e2a","clusterBorder":"#4a5a75","nodeTextColor":"#ffffff","secondaryTextColor":"#ffffff","tertiaryTextColor":"#ffffff","primaryColor":"#1f3a5f","primaryTextColor":"#ffffff","primaryBorderColor":"#5fa8ff","lineColor":"#9fb3c8","secondaryColor":"#2d2a4a","tertiaryColor":"#203030","fontSize":"18px","fontFamily":"Times New Roman, Liberation Serif, serif","pie1":"#5fa8ff","pie2":"#ffb454","pie3":"#7bd88f","pie4":"#ff6b8b","pie5":"#c792ea","pieTextColor":"#f2f4f8","pieLegendTextColor":"#f2f4f8","pieTitleTextColor":"#f2f4f8","cScale0":"#2563eb","cScaleLabel0":"#ffffff","cScale1":"#d97706","cScaleLabel1":"#ffffff","cScale2":"#059669","cScaleLabel2":"#ffffff","cScale3":"#db2777","cScaleLabel3":"#ffffff","cScale4":"#7c3aed","cScaleLabel4":"#ffffff","cScale5":"#0891b2","cScaleLabel5":"#ffffff","cScale6":"#dc2626","cScaleLabel6":"#ffffff","cScale7":"#65a30d","cScaleLabel7":"#ffffff","cScale8":"#c2410c","cScaleLabel8":"#ffffff","cScale9":"#4f46e5","cScaleLabel9":"#ffffff","cScale10":"#0d9488","cScaleLabel10":"#ffffff","cScale11":"#be185d","cScaleLabel11":"#ffffff"}}
    open(f"{w}/cfg.json", "w").write(json.dumps(cfg))
    def run(text):
        open(f"{w}/in.md", "w").write(text)
        subprocess.run([MMDC, "-i", f"{w}/in.md", "-o", f"{w}/out.md", "-e", "svg", "-p", S + "/mmd/puppeteer.json",
                        "-c", f"{w}/cfg.json", "-b", BG], check=True, capture_output=True)
    run(md)
    def ratio(f):
        m = re.search(r'viewBox="([\d.\s-]+)"', open(f).read()); a = [float(x) for x in m.group(1).split()]; return a[2] / a[3]
    blocks = md.split("```mermaid"); ch = False
    for i in range(1, len(blocks)):
        f = f"{w}/out-{i}.svg"
        if os.path.exists(f) and ratio(f) > 3.2 and "flowchart TD" in blocks[i].split("```")[0]:
            blocks[i] = blocks[i].replace("flowchart TD", "flowchart LR", 1); ch = True
    if ch: run("```mermaid".join(blocks))
    md = open(f"{w}/out.md").read()
    def svgimg(m):
        f = os.path.join(w, os.path.basename(m.group(1)))
        return '\n\n<div class="dg"><img alt="diagram" src="data:image/svg+xml;base64,' + base64.b64encode(open(f, "rb").read()).decode() + '"></div>\n\n'
    md = re.sub(r"!\[[^\]]*\]\(([^)]+\.svg)\)", svgimg, md)

# keep neighbouring boxes (green / In short / tip) separate
md = re.sub(r"(\n>[^\n]*)\n[ \t]*\n(?=> \*\*(?:मराठीत|परीक्षेत|In short|Exam tip|Remember|Caution|Example|Data point))", r"\1\n\n<!-- -->\n\n", md)
# 2. blank line before lists (python-markdown needs it)
L, outl = md.split("\n"), []
isl = lambda s: re.match(r"\s*([-*+]|\d+\.)\s", s)
for l in L:
    if isl(l) and outl and outl[-1].strip() and not isl(outl[-1]) and not outl[-1].lstrip().startswith(("|", ">")):
        outl.append("")
    outl.append(l)
body = markdown.markdown("\n".join(outl), extensions=["tables", "fenced_code", "sane_lists", "toc", "attr_list"])

# 3. replace placeholders with mindmap containers
def mmdiv(m):
    i = int(m.group(1))
    return (f'<div class="mmwrap"><div class="mmbar"><button onclick="mmAct({i},\'fit\')">Fit</button>'
            f'<button onclick="mmAct({i},\'open\')">Expand all</button><button onclick="mmAct({i},\'close\')">Collapse</button>'
            f'<span class="mmhint">Click a circle to open / close a branch · drag to move · scroll or pinch to zoom</span></div>'
            f'<svg class="mm" id="mm{i}"></svg></div>')
body = re.sub(r"<p>@@MARKMAP(\d+)@@</p>", mmdiv, body)


# keep at most 2 highlighted (bold) phrases per paragraph / list item / table cell
def _lim(m):
    n=[0]
    def k(s):
        n[0]+=1
        return s.group(0) if n[0]<=2 else s.group(1)
    return re.sub(r"<strong>(.*?)</strong>", k, m.group(0), flags=re.S)
body=re.sub(r"<(p|li|td)>.*?</\1>", _lim, body, flags=re.S)
body = re.sub(r"<blockquote>(\s*<p>\s*<strong>मराठी)", r'<blockquote class="mr">\1', body)
# 3b. visual structure: gloss colour, unit openers, numbered heads, cards
DV = "[\u0900-\u097f]"
def _gl(seg):
    parts = re.split(r"(<[^>]+>)", seg)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"\(([^()<>]*" + DV + r"[^()<>]*)\)", r'<span class="gl">(\1)</span>', parts[i])
    return "".join(parts)
body = re.sub(r"<(p|li|td|h4)( [^>]*)?>.*?</\1>", lambda m: _gl(m.group(0)), body, flags=re.S)
for key, cls in (("In short", "short"), ("Exam tip", "tip"), ("Caution", "warn"), ("Remember", "tip"), ("परीक्षेत लिहिताना", "tip"), ("Example", "exb"), ("Data point", "exb")):
    body = re.sub(r"<blockquote>(\s*<p>\s*(?:<strong>)?\s*" + key + ")", rf'<blockquote class="{cls}">\1', body)
def _split(txt):
    """'Title (मराठी) [§1.2]' -> title, marathi, section"""
    sec = ""; m = re.search(r"\s*\[(§[^\]]*)\]\s*$", txt)
    if m: sec = m.group(1); txt = txt[:m.start()]
    m = re.search(r"\s*\(([^()]*" + DV + r"[^()]*)\)\s*$", txt)
    return (txt[:m.start()], m.group(1), sec) if m else (txt, "", sec)
def _h2(m):
    i, x = m.group(1), m.group(2)
    mk = re.search(r"\s*\[(\d+ marks)\]\s*$", x)
    if mk: x = x[:mk.start()]
    a, mr, sec = _split(x)
    q = re.match(r"Q\.?\s*(\d+)\.?\s*(.*)", a, re.S)
    if PAPER and q:
        return (f'<h2 id="{i}" class="ques"><span class="kick">Question {q.group(1)}</span>' + (f'<span class="mk">{mk.group(1)}</span>' if mk else "") +
                f'<span class="ht">{q.group(2)}</span>' + (f'<span class="hm">{mr}</span>' if mr else "") + "</h2>")
    k = re.match(r"(Unit|Block)\s+(\d+)\s*(?:—|–|-|:)\s*(.*)", a, re.S)
    sub = f'<span class="hm">{mr}</span>' if mr else ""
    if k: return f'<h2 id="{i}" class="{k.group(1).lower()}"><span class="kick">{k.group(1)} {k.group(2)}</span><span class="ht">{k.group(3)}</span>{sub}</h2>'
    return f'<h2 id="{i}" class="plain"><span class="ht">{a}</span>{sub}</h2>'
def _h3(m):
    i, x = m.group(1), m.group(2); a, mr, sec = _split(x)
    k = re.match(r"(\d+)\.\s*(.*)", a, re.S)
    num = f'<span class="num">{k.group(1)}</span>' if k else ""
    if k: a = k.group(2)
    return (f'<h3 id="{i}">{num}<span class="hb"><span class="ht">{a}</span>' + (f' <span class="sec">{sec}</span>' if sec else "") +
            (f'<span class="hm">{mr}</span>' if mr else "") + "</span></h3>")
toc = []
def _plain(x): return re.sub(r"<[^>]+>", "", x)
for lvl, hid, txt in re.findall(r'<h([23]) id="([^"]+)">(.*?)</h\1>', body, re.S):
    a, mr, sec = _split(re.sub(r"\s*\[\d+ marks\]\s*$", "", _plain(txt))); toc.append((lvl, hid, a, mr))
body = re.sub(r'<h2 id="([^"]+)">(.*?)</h2>', _h2, body, flags=re.S)
body = re.sub(r'<h3 id="([^"]+)">(.*?)</h3>', _h3, body, flags=re.S)
# cards: everything from a special h3 to the next h2/h3
pc = re.split(r"(?=<h[23] )", body); out = []
for s in pc:
    h = _plain(s.split("</h3>")[0]) if s.startswith("<h3") else ""
    cls = "key" if re.match(r"1?\s*Key idea", h) else "ex" if re.search(r"^\d*\s*(Worked )?Example(?![a-z])", h) else \
          "exam" if "Exam importance" in h else "rev" if "5-line revision" in h else ""
    if PAPER and re.match(r"\s*Conclusion", h): cls = "con"
    if PAPER and cls in ("con", "ex"):  # the card ends before the Marathi / exam boxes and the source line
        c = re.search(r'<blockquote class="(?:mr|tip)"|<p><em>📘', s)
        if c: out.append(f'<section class="card {cls}">{s[:c.start()]}</section>' + s[c.start():]); continue
    out.append(f'<section class="card {cls}">{s}</section>' if cls else s)
body = "".join(out)
# keep a heading with its first paragraph; the first unit of a block follows the block intro on the same page
body = re.sub(r"(<h[34][^>]*>(?:(?!</h[34]>).)*</h[34]>\s*(?:<h4[^>]*>(?:(?!</h4>).)*</h4>\s*)?(?:<p>(?:(?!</p>).)*</p>|<blockquote class=\"short\">(?:(?!</blockquote>).)*</blockquote>))", r'<div class="kp">\1</div>', body, flags=re.S)
_bl = re.split(r'(?=<h2 [^>]*class="block")', body)
body = _bl[0] + "".join(x.replace('class="unit"', 'class="unit first"', 1) for x in _bl[1:])
def _wide(m):
    n = len(re.findall(r"<th[ >]", m.group(0).split("</tr>")[0]))
    return m.group(0) if n < 7 else m.group(0).replace("<table", f'<table class="w{min(n,10)}"', 1)
body = re.sub(r"<table.*?</table>", _wide, body, flags=re.S)
body = re.sub(r'<pre>(?=<code[^>]*>(?:(?!</code>)[\s\S])*?(?:Dear |Subject|MEMO|Yours |Minutes|NOTICE|Agenda))', '<pre class="letter">', body)
# 4. table of contents from h2/h3
tocprint = "".join(f'<a class="{"tb" if x.startswith("Block") else "tu"}" href="#{h}"><b>{html.escape(x)}</b>' + (f'<i>{m}</i>' if m else "") + "</a>"
                   for l, h, x, m in ((l, h, html.unescape(x), m) for l, h, x, m in toc) if l == "2")
toc = [f'<a class="t{l}" href="#{h}">{x}</a>' for l, h, x, m in toc]
title = re.search(r"<h1[^>]*>(.*?)</h1>", body)
title = re.sub(r"<[^>]+>", "", title.group(1)) if title else "Notes"
# cover: h1 + first h3 + first italic paragraph
cm = re.match(r"\s*<h1[^>]*>(.*?)</h1>\s*(?:<div class=\"kp\">)?\s*<h3[^>]*>(.*?)</h3>\s*(<p>.*?</p>)(?:</div>)?", body, re.S)
if cm:
    k = re.match(r"(\S+)\s*—\s*(.*)", cm.group(1), re.S)
    code, nm = (k.group(1), k.group(2)) if k else ("", cm.group(1))
    nu = len(re.findall(r'class="unit(?: first)?"', body)); nd = body.count('class="dg"')
    sm = (re.search(r"Semester\s*(\d)", _plain(cm.group(2))) or re.search(r"Semester-(\d)", os.path.abspath(src)))
    st = [(nu, "Units"), (len(maps), "Mindmaps"), (nd, "Diagrams"), (body.count("<table"), "Tables")]
    cover = (f'<header class="cover"><div class="cv0">IGNOU MBA (Financial Management){" · Semester " + sm.group(1) if sm else ""}</div><h1 class="cvc">{code}</h1>'
             f'<div class="cvn">{nm}</div><div class="cvs">Study Notes <span class="gl">(परीक्षेसाठी सोप्या भाषेत समजावलेल्या नोट्स)</span></div>'
             '<div class="cvst">' + "".join(f"<div><b>{n}</b><span>{l}</span></div>" for n, l in st) + f'</div><div class="cvi">{cm.group(3)}</div>'
             '<div class="cvk"><span class="k1">Key idea</span><span class="k2">In short</span><span class="k3">मराठीत समजून घ्या</span><span class="k4">Example</span><span class="k5">Exam</span><span class="k6">Revision</span></div></header>'
             f'<nav class="ptoc"><div class="pth">Contents <span class="gl">(काय कुठे आहे)</span></div>{tocprint}</nav>')
    if not nu:  # a report, not notes: no unit counts or card key on the cover
        cover = re.sub(r'<div class="cvs">.*?</div>', f'<div class="cvs">{cm.group(2)}</div>', cover, flags=re.S)
        cover = re.sub(r'<div class="cvst">.*?</div>(?=<div class="cvi">)', '', cover, flags=re.S)
        cover = re.sub(r'<div class="cvk">.*?</div></header>', '</header>', cover, flags=re.S)
        title = "IGNOU MBA Notes - Audit Report"
    body = cover + body[cm.end():]
pm = PAPER and re.match(r"\s*<h1[^>]*>\s*(MMP\w-\d+):\s*(.*?)\s*—\s*Solved Paper,?\s*(.*?)</h1>\s*(<p>.*?</p>)?", body, re.S)
if pm:
    sm = re.search(r"MMPC-0(\d\d)", pm.group(1)); sem = (1 if int(sm.group(1)) <= 7 else 2) if sm else ""
    st = [(body.count('class="ques"'), "Questions"), (body.count('class="dg"') + body.count('class="steps"'), "Diagrams"), (body.count("<table"), "Tables"), (180, "Minutes")]
    cover = (f'<header class="cover"><div class="cv0">IGNOU MBA (Financial Management) · Semester {sem}</div><h1 class="cvc">{pm.group(1)}</h1>'
             f'<div class="cvn">{pm.group(2)}</div><div class="cvp">Solved Paper · {pm.group(3)}</div>'
             '<div class="cvst">' + "".join(f"<div><b>{n}</b><span>{l}</span></div>" for n, l in st) + f'</div><div class="cvi">{pm.group(4) or ""}</div>'
             '<div class="cvk"><span class="k2">In short</span><span class="k1">Answer</span><span class="k4">Example</span><span class="k6">Conclusion</span><span class="k3">मराठीत समजून घ्या</span><span class="k5">परीक्षेत लिहिताना</span></div></header>')
    body = cover + body[pm.end():].replace("<p><em>📘", '<p class="src"><em>📘')
    body = re.sub(r'(<blockquote class="tip">(?:(?!</blockquote>).)*</blockquote>\s*<p class="src">.*?</p>)', r'<div class="kp">\1</div>', body, flags=re.S)
    title = f"{pm.group(1)} — Solved Paper {pm.group(3)}"
    body = body.replace("<table>", '<table class="glance">', 1)
    body = re.sub(r"<table>(?:(?!</table>).)*</table>", lambda m: m.group(0).replace("<table>", '<table class="tight">', 1) if m.group(0).count("<tr>") <= 12 else m.group(0), body, flags=re.S)

font = base64.b64encode(open(S + "/fonts/sakal.ttf", "rb").read()).decode()
js = "\n".join(open(NM + p, encoding="utf-8").read() for p in
               ["/d3/dist/d3.min.js", "/markmap-lib/dist/browser/index.iife.js", "/markmap-view/dist/browser/index.js"])
BG = "#14171f"
css = f"""
@font-face{{font-family:'MarathiLocal';src:local('DVOT-SurekhMR'),local('DVOT-Surekh MR'),local('Surekh MR');size-adjust:80%;unicode-range:U+0900-097F,U+1CD0-1CFF,U+A8E0-A8FF,U+200C-200D,U+25CC}}
@font-face{{font-family:'MarathiFont';src:url(data:font/ttf;base64,{font}) format('truetype');size-adjust:86%;unicode-range:U+0900-097F,U+1CD0-1CFF,U+A8E0-A8FF,U+200C-200D,U+25CC}}
:root{{--bg:{BG};--fg:#e6e9ef;--acc:#7cc4ff;--org:#ffb454}}
html,body{{background:var(--bg);color:var(--fg);margin:0}}
body{{font-family:'Times New Roman','Liberation Serif',MarathiLocal,MarathiFont,serif;font-size:13pt;line-height:1.55}}
#toc{{position:fixed;top:0;left:0;bottom:0;width:270px;overflow:auto;background:#0e1016;border-right:1px solid #2a3142;padding:14px 10px;font-size:11pt}}
#toc a{{display:block;color:#b9c6d8;text-decoration:none;padding:3px 6px;border-radius:4px}}#toc a:hover{{background:#1f2633}}
#toc a.t3{{padding-left:20px;font-size:10.5pt;color:#8d9bb0}}#toc .tt{{color:var(--org);font-weight:bold;margin:4px 6px 10px}}
#toggle{{display:none}}
main{{margin-left:290px;max-width:960px;padding:22px 28px 80px}}
@media (max-width:900px){{#toc{{display:none;width:80%;z-index:9}}#toc.open{{display:block}}main{{margin-left:0;padding:14px}}
 #toggle{{display:block;position:fixed;right:12px;bottom:12px;z-index:10;background:var(--acc);color:#000;border:0;border-radius:20px;padding:10px 14px;font-size:12pt}}}}
.gl{{color:#8fd8c4}}
.cover{{border:1px solid #2f4a6d;border-radius:14px;background:linear-gradient(150deg,#15233a,#14171f 60%,#1b2a2a);padding:34px 30px;margin-bottom:22px;text-align:center}}
.cv0{{color:#9fb3c8;font-size:12pt;letter-spacing:.04em}}.cover h1.cvc{{font-size:40pt;border:0;margin:14px 0 0;color:#7cc4ff;padding:0}}
.cvn{{font-size:23pt;font-weight:bold;color:#ffd79a;line-height:1.25;margin:4px 0 12px}}.cvs{{font-size:14pt}}
.cvst{{display:flex;justify-content:center;gap:14px;margin:22px 0;flex-wrap:wrap}}.cvst div{{background:#1a2333;border:1px solid #31435f;border-radius:10px;padding:8px 18px;min-width:78px}}
.cvst b{{display:block;font-size:20pt;color:#fff}}.cvst span{{color:#9fb3c8;font-size:11pt}}.cvi p{{text-align:center}}
.cvk span{{display:inline-block;margin:4px;padding:3px 11px;border-radius:12px;font-size:11pt;border:1px solid;white-space:nowrap}}
.k1{{color:#7cc4ff}}.k2{{color:#ffd79a}}.k3{{color:#5fdba6}}.k4{{color:#c9b3ff}}.k5{{color:#ff9db0}}.k6{{color:#f2d56b}}
.ptoc{{border:1px solid #2a3142;border-radius:12px;padding:12px 18px;margin-bottom:20px}}.pth{{font-size:16pt;font-weight:bold;color:#fff;margin-bottom:6px}}
.ptoc a{{display:block;text-decoration:none;color:#dfe6f0;padding:4px 0 4px 18px;border-bottom:1px solid #222a38;line-height:1.3}}.ptoc a b{{font-weight:normal}}.ptoc a i{{display:block;font-style:normal;color:#8fd8c4;font-size:11.5pt}}
.ptoc a.tb{{padding-left:0;margin-top:8px}}.ptoc a.tb b{{color:#7cc4ff;font-weight:bold}}
.fan{{text-align:center;margin:14px 0;break-inside:avoid}}.fan .steps{{margin:4px 0 0;gap:8px 10px}}.fan .root{{display:inline-block;background:#33291a;border-color:#ffb454;max-width:320px;font-weight:bold}}.fan .ar{{line-height:1.1}}.tight{{break-inside:avoid}}.glance td:first-child{{white-space:nowrap}}
.steps{{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:8px 6px;margin:14px 0;break-inside:avoid}}.stp{{background:#1c3557;border:1.6px solid #7cc4ff;border-radius:9px;padding:7px 12px;text-align:center;max-width:150px;font-size:12pt;line-height:1.3;color:#fff}}.ar{{color:#ffb454;font-size:14pt}}
.cvp{{font-size:17pt;color:#fff;margin-bottom:4px}}h2.ques{{background:linear-gradient(100deg,#1c3a60,#1a2333);border:1px solid #37608f;border-radius:12px;padding:12px 18px;font-size:15pt;line-height:1.35}}h2.ques .kick{{background:#7cc4ff;color:#0f1115}}h2.ques .mk{{float:right;font-size:11.5pt;color:#ffd79a;border:1px solid #6b5a33;border-radius:11px;padding:1px 12px}}.exb{{background:#1e1a2e!important;border-left-color:#a98cff!important;color:#e8e0ff!important}}.con{{background:#242013;border-color:#7d6a2c}}.con h3 .ht{{color:#f2d56b}}.src{{font-size:11.5pt}}
.short{{background:none!important;border-left:3px solid #ffd79a!important;color:#ffe9c4!important;padding:3px 12px!important}}
.tip{{background:#2a1c26!important;border-left-color:#ff9db0!important;color:#ffe3e8!important}}.warn{{background:#2c1b18!important;border-left-color:#ff8a65!important;color:#ffe2d8!important}}
.card{{border:1px solid;border-radius:10px;padding:2px 16px 10px;margin:18px 0;-webkit-box-decoration-break:clone;box-decoration-break:clone}}.card h3{{margin-top:10px}}
.card blockquote:not(.mr):not(.tip){{background:none;border-left:0;padding:0;color:inherit}}
.key{{background:#142033;border-color:#335a86}}.ex{{background:#1e1a2e;border-color:#5a4a8c}}.ex .num,.ex h3 .ht{{color:#c9b3ff}}
.exam{{background:#241820;border-color:#80485a}}.exam h3 .ht{{color:#ff9db0}}.rev{{background:#242013;border-color:#7d6a2c}}.rev h3 .ht{{color:#f2d56b}}
.rev ol{{list-style:none;padding:0;counter-reset:q}}.rev ol>li{{counter-increment:q;position:relative;padding-left:34px;margin:6px 0}}
.rev ol>li::before{{content:counter(q);position:absolute;left:0;top:1px;width:22px;height:22px;line-height:22px;border-radius:50%;background:#f2d56b;color:#14171f;text-align:center;font-weight:bold;font-size:11pt}}
#q{{width:92%;margin:0 4px 10px;padding:6px 8px;border-radius:6px;border:1px solid #31435f;background:#171c27;color:#fff;font:inherit}}
h1{{font-size:22pt;color:var(--acc);border-bottom:2px solid #3b82c4;padding-bottom:6px}}
h2{{font-size:18pt;color:#fff;margin:38px 0 12px;line-height:1.25}}h2 .ht{{display:block}}.hm{{display:block;color:#8fd8c4;font-weight:normal;font-size:12.5pt;line-height:1.35;margin-top:2px}}
h2 .kick{{display:inline-block;font-size:11.5pt;font-weight:bold;letter-spacing:.06em;padding:1px 12px;border-radius:11px;margin-bottom:6px}}
h2.unit{{background:linear-gradient(100deg,#1c3a60,#1a2333);border:1px solid #37608f;border-radius:12px;padding:14px 18px;font-size:20pt}}h2.unit .kick{{background:#7cc4ff;color:#0f1115}}
h2.block{{border-top:3px solid var(--org);border-bottom:1px solid #4a3c22;padding:12px 2px;font-size:20pt;color:#ffd79a}}h2.block .kick{{background:var(--org);color:#14171f}}
h2.plain{{border-bottom:2px solid #3b82c4;padding-bottom:6px;color:#7cc4ff}}
h3{{font-size:15pt;color:var(--org);margin:24px 0 8px;display:flex;gap:10px;align-items:flex-start;line-height:1.3}}h3 .hb{{flex:1}}
pre{{background:#171c27;border:1px solid #31435f;border-radius:8px;padding:10px 14px;white-space:pre-wrap;line-height:1.4}}pre code{{color:#dfe6f0}}pre.letter code{{font-family:'Times New Roman','Liberation Serif',MarathiLocal,MarathiFont,serif;font-size:13pt;color:#eef2f8}}pre.letter{{border-left:4px solid #7cc4ff}}h5,h6{{font-size:13pt;color:#c9b3ff;margin:12px 0 4px;break-after:avoid}}h3 .num{{flex:none;min-width:27px;height:27px;line-height:27px;text-align:center;border-radius:7px;background:#33291a;color:#ffd79a;font-size:12.5pt}}
.sec{{font-size:10pt;font-weight:normal;color:#8d9bb0;border:1px solid #39455a;border-radius:8px;padding:0 6px;white-space:nowrap;vertical-align:2px}}h4{{font-size:13pt;color:#9fe0b0;margin:12px 0 4px}}
strong{{color:#fbe3a6;font-weight:bold}}strong .gl{{font-weight:normal}}h1 strong,h2 strong,h3 strong,th strong{{background:none;padding:0;color:inherit}}
.w7{{font-size:10.8pt!important}}.w8{{font-size:10pt!important}}.w9{{font-size:9.2pt!important}}.w10{{font-size:8.4pt!important}}.w8 td,.w8 th,.w9 td,.w9 th,.w10 td,.w10 th{{padding:4px 3px!important}}tr:nth-child(even) td{{background:#1f2531!important}}table{{border-collapse:collapse;width:100%;margin:10px 0;font-size:12pt}}th,td{{border:1px solid #3c4658;padding:5px 7px;vertical-align:top}}
th{{background:#1f3a5f;color:#fff}}td{{background:#1a1e28}}
p,li,blockquote{{text-align:justify;text-justify:inter-word}}td,th,.mmbar,figure,em:only-child{{text-align:left}}
blockquote{{background:#2a2414;border-left:4px solid var(--org);margin:10px 0;padding:8px 12px;color:#f3e7cf}}
blockquote.mr,.mr{{background:#142a22;border-left-color:#3ccf8e;color:#d9f5e7}}
em{{color:#9fb3c8}}a{{color:var(--acc)}}hr{{border:0;border-top:1px dashed #3c4658;margin:22px 0}}code{{color:#7bd88f}}
.dg{{text-align:center;margin:12px 0;break-inside:avoid}}.dg img{{max-width:100%;max-height:430px}}
.mmwrap{{border:1px solid #2f3a4d;border-radius:8px;margin:12px 0;background:#10131a}}
.mmbar{{padding:6px 8px;border-bottom:1px solid #2f3a4d;font-size:10.5pt}}
.mmbar button{{background:#1f3a5f;color:#fff;border:0;border-radius:4px;padding:4px 10px;margin-right:6px;font-family:inherit;cursor:pointer}}
.mmhint{{color:#8d9bb0;font-size:9.5pt}}
svg.mm{{width:100%;height:520px;display:block}}svg.mm foreignObject div{{font-family:'Times New Roman','Liberation Serif',MarathiLocal,MarathiFont,serif!important;line-height:1.3}}
.markmap-foreign,.markmap-foreign div{{color:#e6e9ef!important;opacity:1}}svg.mm text{{fill:#e6e9ef}}
.markmap{{--markmap-text-color:#e6e9ef;--markmap-font:500 17px 'Times New Roman','Liberation Serif',MarathiLocal,MarathiFont,serif;--markmap-circle-open-bg:#14171f;--markmap-code-bg:#1a1e28;--markmap-code-color:#7bd88f;--markmap-a-color:#7cc4ff}}
@media print{{
 @page{{size:A4;margin:0}}
 svg.mm{{width:180mm!important}}
 #toc,#toggle,.mmbar{{display:none!important}}
 main{{margin:0;max-width:none;padding:12mm 13mm;-webkit-box-decoration-break:clone;box-decoration-break:clone}}
 h2,h3,h4{{break-after:avoid;break-inside:avoid}}.ex>h3,.exam>h3{{display:block}}.ex>blockquote:not(.mr){{break-inside:auto}}h2.unit,h2.block,h2.ques{{break-before:page}}pre{{break-inside:avoid}}.con{{break-inside:avoid}}.kp{{break-inside:avoid}}h2.unit.first{{break-before:auto;margin-top:16px}}.key,.rev{{break-inside:avoid}}tr{{break-inside:avoid}}
 .cover{{min-height:236mm;box-sizing:border-box;display:flex;flex-direction:column;justify-content:center;margin:0}}.ptoc{{break-before:page;border:0;padding:0}}blockquote,.mmwrap{{break-inside:avoid}}thead{{display:table-header-group}}
 svg.mm{{height:590px}}
 body{{line-height:1.38}} h2.plain{{margin-top:20px}} h2.unit,h2.block,h2.ques{{margin-top:0}} h3{{margin:15px 0 5px}} p{{margin:6px 0}} blockquote{{margin:6px 0;padding:5px 10px}} table{{margin:6px 0}} .card{{margin:12px 0;padding:0 12px 8px}} .dg{{margin:6px 0}} .dg img{{max-height:440px}} .mmwrap{{margin:6px 0}} ul,ol{{margin:4px 0}}
}}"""
page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>{css}</style></head>
<body><nav id="toc"><div class="tt">Contents</div><input id="q" placeholder="Search topic…" oninput="var v=this.value.toLowerCase();document.querySelectorAll('#toc a').forEach(a=>a.style.display=a.textContent.toLowerCase().includes(v)?'':'none')">{''.join(toc)}</nav>
<button id="toggle" onclick="document.getElementById('toc').classList.toggle('open')">☰ Contents</button>
<main>{body}</main>
<script>{js}</script>
<script>
const MAPS={json.dumps(maps, ensure_ascii=False)};
const tr=new markmap.Transformer(); const MM=[];
function setAll(n,f){{n.payload={{...(n.payload||{{}}),fold:f}};(n.children||[]).forEach(c=>setAll(c,f));}}
MAPS.forEach((m,i)=>{{const {{root}}=tr.transform(m);
  const opts={{duration:PRINT?0:300,maxWidth:PRINT?210:280,initialExpandLevel:PRINT?-1:2,spacingVertical:PRINT?7:9,paddingX:8,spacingHorizontal:PRINT?38:70,fitRatio:0.95}};
  MM[i]={{mm:markmap.Markmap.create('#mm'+i,opts,root),root}};}});
function mmAct(i,a){{const o=MM[i];if(a==='fit')return o.mm.fit();
  setAll(o.root,a==='open'?0:1);if(a==='close')o.root.payload.fold=0;o.mm.setData(o.root).then(()=>o.mm.fit());}}
document.querySelectorAll('#toc a').forEach(a=>a.addEventListener('click',()=>document.getElementById('toc').classList.remove('open')));
</script></body></html>"""

def write(p, printing):
    open(p, "w", encoding="utf-8").write(page.replace("PRINT?", "true?" if printing else "false?"))

write(out_html, False)
print("html", out_html, f"{os.path.getsize(out_html)//1024} KB, {len(maps)} mindmaps")

if out_pdf:
    w = tempfile.mkdtemp(dir=S + "/pdf")
    write(w + "/p.html", True)
    jsr = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();
const p=await b.newPage({{viewport:{{width:900,height:1200}}}});
await p.goto('file://{w}/p.html',{{waitUntil:'load'}});await p.waitForTimeout(1500);
await p.evaluate(()=>MM.forEach(o=>o.mm.fit()));await p.waitForTimeout(800);
await p.emulateMedia({{media:'print'}});
await p.evaluate(()=>MM.forEach((o,i)=>{{const s=document.getElementById('mm'+i),g=s.querySelector('g').getBBox(),w=s.clientWidth;if(g.width>0)s.style.height=Math.max(200,Math.min(640,Math.round(g.height*Math.min(w*0.95/g.width,1.5)+30)))+'px';}}));await p.waitForTimeout(300);await p.evaluate(()=>MM.forEach(o=>o.mm.fit()));await p.waitForTimeout(800);
await p.pdf({{path:'{out_pdf}',format:'A4',printBackground:true,outline:true,tagged:true,margin:{{top:'0',bottom:'0',left:'0',right:'0'}}}});await b.close();}})();"""
    open(w + "/r.js", "w").write(jsr)
    subprocess.run(["node", w + "/r.js"], check=True, cwd=w)
    # page numbers + running title
    import io; from pypdf import PdfReader, PdfWriter; from reportlab.pdfgen import canvas
    wr = PdfWriter(clone_from=PdfReader(out_pdf)); N = len(wr.pages); short = html.unescape(title).split("—")
    for i, pg in enumerate(wr.pages):
        if i == 0: continue
        W, H = float(pg.mediabox.width), float(pg.mediabox.height); b = io.BytesIO(); c = canvas.Canvas(b, pagesize=(W, H))
        c.setFont("Times-Roman", 9.5); c.setFillColorRGB(.52, .59, .68)
        c.drawString(37, 15, " - ".join(x.strip() for x in short)); c.drawRightString(W - 37, 15, f"{i+1} / {N}"); c.save(); b.seek(0)
        pg.merge_page(PdfReader(b).pages[0])
    [pg.compress_content_streams() for pg in wr.pages]; wr.compress_identical_objects(); wr.write(out_pdf)
    print("pdf", out_pdf, N, "pages")
