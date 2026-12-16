# usage: python3 -I md2pdf.py <input.md> <output.pdf> <footer-title>
import sys,os,re,subprocess,tempfile,shutil,markdown
src,dst,title=sys.argv[1:4]
S="/tmp/claude-0/s/384638282085/scratchpad"
MMDC="/root/.npm/_npx/668c188756b835f3/node_modules/.bin/mmdc"
BG="#14171f"
w=tempfile.mkdtemp(dir=S+"/pdf")
md=open(src).read()
# print layout: vertical chains read better on A4
md=md.replace("flowchart LR","flowchart TD")
def _pie(m):
    body=m.group(1); t=re.search(r'^[ \t]*pie[ \t]+title[ \t]+(.+)$|^[ \t]*title[ \t]+(.+)$',body,re.M)
    if not t: return m.group(0)
    title=(t.group(1) or t.group(2)).strip().strip('"')
    body=body[:t.start()]+("pie" if t.group(1) else "")+body[t.end():]
    return f"```mermaid{body}```\n\n**{title}**"
md=re.sub(r"```mermaid(\s*pie[\s\S]*?)```",_pie,md)
open(f"{w}/in.md","w").write(md)
cfg={"themeCSS":".section-root text{fill:#ffffff !important}.section-root span{color:#ffffff !important}.section-root rect,.section-root circle,.section-root path,.section-root polygon{fill:#b45309 !important}","theme":"dark","themeVariables":{"background":BG,"primaryColor":"#1f3a5f","primaryTextColor":"#ffffff","primaryBorderColor":"#5fa8ff","lineColor":"#9fb3c8","secondaryColor":"#2d2a4a","tertiaryColor":"#203030","fontSize":"18px","fontFamily":"Times New Roman, Liberation Serif, serif","pie1":"#5fa8ff","pie2":"#ffb454","pie3":"#7bd88f","pie4":"#ff6b8b","pie5":"#c792ea","pieTextColor":"#f2f4f8","pieLegendTextColor":"#f2f4f8","pieTitleTextColor":"#f2f4f8","cScale0":"#2563eb","cScaleLabel0":"#ffffff","cScale1":"#d97706","cScaleLabel1":"#ffffff","cScale2":"#059669","cScaleLabel2":"#ffffff","cScale3":"#db2777","cScaleLabel3":"#ffffff","cScale4":"#7c3aed","cScaleLabel4":"#ffffff","cScale5":"#0891b2","cScaleLabel5":"#ffffff","cScale6":"#dc2626","cScaleLabel6":"#ffffff","cScale7":"#65a30d","cScaleLabel7":"#ffffff","cScale8":"#c2410c","cScaleLabel8":"#ffffff","cScale9":"#4f46e5","cScaleLabel9":"#ffffff","cScale10":"#0d9488","cScaleLabel10":"#ffffff","cScale11":"#be185d","cScaleLabel11":"#ffffff"}}
import json; open(f"{w}/cfg.json","w").write(json.dumps(cfg))
subprocess.run([MMDC,"-i",f"{w}/in.md","-o",f"{w}/out.md","-e","svg","-p",S+"/mmd/puppeteer.json","-c",f"{w}/cfg.json","-b",BG],check=True,capture_output=True)
# wide TD trees -> re-render as LR
def ratio(f):
    m=re.search(r'viewBox="([\d.\s-]+)"',open(f).read()); a=[float(x) for x in m.group(1).split()]; return a[2]/a[3]
blocks=md.split("```mermaid"); changed=False
for i in range(1,len(blocks)):
    f=f"{w}/out-{i}.svg"
    if os.path.exists(f) and ratio(f)>3.2 and "flowchart TD" in blocks[i].split("```")[0]:
        blocks[i]=blocks[i].replace("flowchart TD","flowchart LR",1); changed=True
if changed:
    open(f"{w}/in.md","w").write("```mermaid".join(blocks))
    subprocess.run([MMDC,"-i",f"{w}/in.md","-o",f"{w}/out.md","-e","svg","-p",S+"/mmd/puppeteer.json","-c",f"{w}/cfg.json","-b",BG],check=True,capture_output=True)
L=open(f"{w}/out.md").read().split("\n"); out=[]
isl=lambda s: re.match(r'\s*([-*+]|\d+\.)\s',s)
for l in L:
    if isl(l) and out and out[-1].strip() and not isl(out[-1]) and not out[-1].lstrip().startswith(('|','>')): out.append('')
    out.append(l)
html=markdown.markdown("\n".join(out),extensions=['tables','fenced_code','sane_lists','nl2br'])
font64=__import__("base64").b64encode(open(S+"/fonts/sakal.ttf","rb").read()).decode()
css=f"""@font-face{{font-family:'MarathiLocal';src:local('DVOT-SurekhMR'),local('DVOT-Surekh MR'),local('Surekh MR');size-adjust:80%;unicode-range:U+0900-097F,U+1CD0-1CFF,U+A8E0-A8FF,U+200C-200D,U+25CC}}
@font-face{{font-family:'MarathiFont';src:url(data:font/ttf;base64,{font64}) format('truetype');size-adjust:86%;unicode-range:U+0900-097F,U+1CD0-1CFF,U+A8E0-A8FF,U+200C-200D,U+25CC}}
@page{{size:A4;margin:0}}
html,body{{background:{BG}}}
body{{font-family:'Times New Roman','Liberation Serif',MarathiLocal,MarathiFont,Times,serif;font-size:13pt;line-height:1.45;color:#e6e9ef;margin:0;padding:14mm 14mm;-webkit-box-decoration-break:clone;box-decoration-break:clone}}
h1{{font-size:20pt;color:#7cc4ff;border-bottom:2px solid #3b82c4;padding-bottom:4px}}
h2{{font-size:15pt;color:#0f1115;background:#7cc4ff;padding:6px 10px;border-radius:4px;margin-top:22px;page-break-after:avoid}}
h3{{font-size:14pt;color:#ffb454;margin:12px 0 4px;page-break-after:avoid}}
strong{{color:#f6e7b8;background:rgba(255,214,120,0.10);padding:0 2px;border-radius:2px;font-weight:bold}}
h2 strong,h3 strong,h1 strong,th strong{{background:none;padding:0;color:inherit}}
table{{border-collapse:collapse;width:100%;margin:8px 0;font-size:12pt;page-break-inside:avoid}}
th,td{{border:1px solid #3c4658;padding:4px 6px;vertical-align:top}}th{{background:#1f3a5f;color:#fff}}td{{background:#1a1e28}}
p,li,blockquote{{text-align:justify;text-justify:inter-word}}td,th,.mmbar,figure,em:only-child{{text-align:left}}
blockquote{{background:#2a2414;border-left:4px solid #ffb454;margin:8px 0;padding:6px 10px;color:#f3e7cf}}
blockquote.mr{{background:#142a22;border-left-color:#3ccf8e;color:#d9f5e7}}
p:has(img){{break-inside:avoid;page-break-inside:avoid}}
img{{break-inside:avoid;display:block;margin:8px auto;max-width:100%;max-height:500px;page-break-inside:avoid}}
em{{color:#9fb3c8}}hr{{border:0;border-top:1px dashed #3c4658;margin:16px 0}}
p{{margin:5px 0}}li{{margin:2px 0}}code{{color:#7bd88f}}"""
html=re.sub(r"<blockquote>(\s*<p>\s*<strong>मराठी)", r'<blockquote class="mr">\1', html)

# keep at most 2 highlighted (bold) phrases per paragraph / list item / table cell
def _lim(m):
    n=[0]
    def k(s):
        n[0]+=1
        return s.group(0) if n[0]<=2 else s.group(1)
    return re.sub(r"<strong>(.*?)</strong>", k, m.group(0), flags=re.S)
html=re.sub(r"<(p|li|td)>.*?</\1>", _lim, html, flags=re.S)
open(f"{w}/p.html","w").write(f"<html><head><meta charset='utf-8'><style>{css}</style></head><body>{html}</body></html>")
js=f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{w}/p.html',{{waitUntil:'load'}});
await p.pdf({{path:'{w}/out.pdf',format:'A4',printBackground:true,margin:{{top:'0',bottom:'0',left:'0',right:'0'}}}});await b.close();}})();"""
open(f"{w}/r.js","w").write(js)
subprocess.run(["node",f"{w}/r.js"],check=True,cwd=w)
shutil.copy(f"{w}/out.pdf",dst); shutil.rmtree(w); print("ok",dst)
