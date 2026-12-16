# usage: python3 -I notes2html.py <notes.md> <out.html> [<out.pdf>]
# Markdown notes -> standalone offline HTML (interactive markmap mindmaps) and optional PDF.
# Mindmaps: fenced blocks ```markmap ... ``` containing markdown headings / bullet lists.
import sys, re, html, base64, json, subprocess, os, tempfile, markdown

S = "/tmp/claude-0/s/384638282085/scratchpad"
NM = S + "/mm/node_modules"
src, out_html = sys.argv[1], sys.argv[2]
out_pdf = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else None
md = open(src, encoding="utf-8").read()

# 1. pull out markmap blocks
maps = []
def grab(m):
    maps.append(m.group(1).strip("\n"))
    return f"\n\n@@MARKMAP{len(maps)-1}@@\n\n"
md = re.sub(r"```markmap\n([\s\S]*?)```", grab, md)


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
    cfg={"themeCSS":".section-root text{fill:#ffffff !important}.section-root span{color:#ffffff !important}.section-root rect,.section-root circle,.section-root path,.section-root polygon{fill:#b45309 !important}","theme":"dark","themeVariables":{"background":BG,"primaryColor":"#1f3a5f","primaryTextColor":"#ffffff","primaryBorderColor":"#5fa8ff","lineColor":"#9fb3c8","secondaryColor":"#2d2a4a","tertiaryColor":"#203030","fontSize":"18px","fontFamily":"Times New Roman, Liberation Serif, serif","pie1":"#5fa8ff","pie2":"#ffb454","pie3":"#7bd88f","pie4":"#ff6b8b","pie5":"#c792ea","pieTextColor":"#f2f4f8","pieLegendTextColor":"#f2f4f8","pieTitleTextColor":"#f2f4f8","cScale0":"#2563eb","cScaleLabel0":"#ffffff","cScale1":"#d97706","cScaleLabel1":"#ffffff","cScale2":"#059669","cScaleLabel2":"#ffffff","cScale3":"#db2777","cScaleLabel3":"#ffffff","cScale4":"#7c3aed","cScaleLabel4":"#ffffff","cScale5":"#0891b2","cScaleLabel5":"#ffffff","cScale6":"#dc2626","cScaleLabel6":"#ffffff","cScale7":"#65a30d","cScaleLabel7":"#ffffff","cScale8":"#c2410c","cScaleLabel8":"#ffffff","cScale9":"#4f46e5","cScaleLabel9":"#ffffff","cScale10":"#0d9488","cScaleLabel10":"#ffffff","cScale11":"#be185d","cScaleLabel11":"#ffffff"}}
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
# 4. table of contents from h2/h3
toc = []
for lvl, hid, txt in re.findall(r'<h([23]) id="([^"]+)">(.*?)</h\1>', body):
    t = re.sub(r"<[^>]+>", "", txt)
    toc.append(f'<a class="t{lvl}" href="#{hid}">{t}</a>')
title = re.search(r"<h1[^>]*>(.*?)</h1>", body)
title = re.sub(r"<[^>]+>", "", title.group(1)) if title else "Notes"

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
h1{{font-size:22pt;color:var(--acc);border-bottom:2px solid #3b82c4;padding-bottom:6px}}
h2{{font-size:16pt;color:#0f1115;background:var(--acc);padding:7px 12px;border-radius:5px;margin-top:34px}}
h3{{font-size:14pt;color:var(--org);margin:18px 0 6px}}h4{{font-size:13pt;color:#9fe0b0;margin:12px 0 4px}}
strong{{color:#f6e7b8;background:rgba(255,214,120,0.10);padding:0 2px;border-radius:2px;font-weight:bold}}h1 strong,h2 strong,h3 strong,th strong{{background:none;padding:0;color:inherit}}
table{{border-collapse:collapse;width:100%;margin:10px 0;font-size:12pt}}th,td{{border:1px solid #3c4658;padding:5px 7px;vertical-align:top}}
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
svg.mm{{width:100%;height:460px;display:block}}
.markmap-foreign,.markmap-foreign div{{color:#e6e9ef!important;opacity:1}}svg.mm text{{fill:#e6e9ef}}
.markmap{{--markmap-text-color:#e6e9ef;--markmap-font:500 15px 'Times New Roman','Liberation Serif',MarathiLocal,MarathiFont,serif;--markmap-circle-open-bg:#14171f;--markmap-code-bg:#1a1e28;--markmap-code-color:#7bd88f;--markmap-a-color:#7cc4ff}}
@media print{{
 @page{{size:A4;margin:0}}
 svg.mm{{width:180mm!important}}
 #toc,#toggle,.mmbar{{display:none!important}}
 main{{margin:0;max-width:none;padding:12mm 13mm;-webkit-box-decoration-break:clone;box-decoration-break:clone}}
 h2,h3,h4{{break-after:avoid}}table,blockquote,.mmwrap{{break-inside:avoid}}
 svg.mm{{height:420px}}
 body{{line-height:1.38}} h2{{margin-top:18px}} h3{{margin:12px 0 4px}} p{{margin:6px 0}} blockquote{{margin:6px 0;padding:5px 10px}} table{{margin:6px 0}} .dg{{margin:6px 0}} .dg img{{max-height:440px}} .mmwrap{{margin:6px 0}} ul,ol{{margin:4px 0}}
}}"""
page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>{css}</style></head>
<body><nav id="toc"><div class="tt">Contents</div>{''.join(toc)}</nav>
<button id="toggle" onclick="document.getElementById('toc').classList.toggle('open')">☰ Contents</button>
<main>{body}</main>
<script>{js}</script>
<script>
const MAPS={json.dumps(maps, ensure_ascii=False)};
const tr=new markmap.Transformer(); const MM=[];
function setAll(n,f){{n.payload={{...(n.payload||{{}}),fold:f}};(n.children||[]).forEach(c=>setAll(c,f));}}
MAPS.forEach((m,i)=>{{const {{root}}=tr.transform(m);
  const opts={{duration:PRINT?0:300,maxWidth:260,initialExpandLevel:PRINT?-1:2,spacingVertical:8,paddingX:10,fitRatio:0.95}};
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
await p.emulateMedia({{media:'print'}});await p.evaluate(()=>MM.forEach(o=>o.mm.fit()));await p.waitForTimeout(800);
await p.pdf({{path:'{out_pdf}',format:'A4',printBackground:true,margin:{{top:'0',bottom:'0',left:'0',right:'0'}}}});await b.close();}})();"""
    open(w + "/r.js", "w").write(jsr)
    subprocess.run(["node", w + "/r.js"], check=True, cwd=w)
    print("pdf", out_pdf)
