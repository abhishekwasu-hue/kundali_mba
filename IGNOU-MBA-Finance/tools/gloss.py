#!/usr/bin/env python3
"""gloss.py list <md> > rows.tsv        : id, kind, count, term-before-bracket, current Marathi bracket
gloss.py apply <md> <changes.tsv>       : each line  id<TAB>new Marathi   ('-' = remove the bracket). Edits in place.
gloss.py check <md>                     : mechanical checks of the finished file
kinds: C cell of a 'मराठी अर्थ' table column (whole cell is the meaning), H heading, M markmap, D mermaid, T table, P paragraph/list, B blockquote.
Take ids from ONE list run and apply them ONCE (ids change after applying)."""
import re,sys,hashlib,collections
R=re.compile(r"(\*{0,2})[ ]?\(([^()\n]*[\u0900-\u097f][^()\n]*)\)")
def walk(t):
    fence=None
    for l in t.split("\n"):
        s=l.strip()
        if s.startswith("```"): fence=None if fence else s[3:]; yield "X",l; continue
        k=("M" if fence=="markmap" else "D" if fence=="mermaid" else "X") if fence is not None else \
          "H" if s.startswith("#") else "T" if s.startswith("|") else "B" if s.startswith(">") else "P"
        yield k,l
def term(l,i):
    a=re.split(r"[|()\[\]:;.,\"]|<br/?>|—",l[:i])[-1]
    return " ".join(re.sub(r"[*#>`_-]"," ",a).split()[-5:])
def key(k,l,m): 
    tm=term(l,m.start()); g=m.group(2)
    return hashlib.md5(f"{k}|{tm}|{g}".encode()).hexdigest()[:6],tm,g
def ok(k,l,m): return k!="X" and not (k=="B" and "मराठीत समजून" in l)
def cells(t):
    """yield (line index, [cell indexes to edit], cells) for rows of tables having a Marathi-meaning column"""
    L=t.split("\n"); cols=None
    for i,l in enumerate(L):
        if not l.strip().startswith("|"): cols=None; continue
        c=l.strip().strip("|").split("|")
        if cols is None:
            cols=[j for j,x in enumerate(c) if "मराठी" in x]; continue
        if cols and not re.match(r"^[\s|:-]+$",l): yield i,[j for j in cols if j<len(c) and j>0],c
def ck(c,j): return hashlib.md5(f"C|{c[0].strip()}|{c[j].strip()}".encode()).hexdigest()[:6]
def main():
    c,f=sys.argv[1:3]; t=open(f,encoding="utf-8").read()
    if c=="list":
        d=collections.OrderedDict()
        for k,l in walk(t):
            for m in R.finditer(l):
                if ok(k,l,m):
                    i,tm,g=key(k,l,m); d.setdefault(i,[k,0,tm,g])[1]+=1
        for _,js,c in cells(t):
            for j in js: d.setdefault(ck(c,j),["C",0,c[0].strip(),c[j].strip()])[1]+=1
        for i,(k,n,tm,g) in d.items(): print(i,k,n,tm,g,sep="\t")
    elif c=="apply":
        ch={}
        for l in open(sys.argv[3],encoding="utf-8"):
            p=l.rstrip("\n").split("\t")
            if len(p)>=2 and p[0]: ch[p[0].strip()]=p[-1].strip()
        used=set(); out=[]; n=0; L=t.split("\n")
        for i,js,c in list(cells(t)):
            hit=False
            for j in js:
                x=ck(c,j)
                if x in ch and ch[x]!="-": c[j]=" "+ch[x].replace("|","/")+" "; used.add(x); n+=1; hit=True
            if hit: L[i]="|"+"|".join(c)+"|"
        t="\n".join(L)
        for k,l in walk(t):
            def rep(m):
                nonlocal n
                if not ok(k,l,m): return m.group(0)
                i,_,g=key(k,l,m)
                if i not in ch: return m.group(0)
                used.add(i); n+=1; v=ch[i].strip("()")
                if k=="T": v=v.replace("|","/")
                return m.group(1) if v=="-" else m.group(0).replace("("+g+")","("+v+")")
            out.append(R.sub(rep,l))
        open(f,"w",encoding="utf-8").write("\n".join(out)); print("replaced",n,"occurrences;",len(used),"ids used; unknown ids:",sorted(set(ch)-used)[:20])
    else:
        L=list(walk(t)); unit="front"; short=0
        for n,(k,l) in enumerate(L,1):
            if l.startswith("## "): unit=l[3:15]
            if k=="P" and l.strip()[:2] not in("- ","* ") and len(l.split())>78: print(f"{n} {unit} long paragraph {len(l.split())}w: {l[:60]}")
            if k in"PT" and l.count("**")%2: print(f"{n} {unit} odd ** : {l[:60]}")
            if k=="M":
                for m in R.finditer(l):
                    if len(m.group(2).split())>5: print(f"{n} {unit} mindmap bracket too long: {l.strip()[:70]}")
        secs=re.split(r"^### ",t,flags=re.M)[1:]
        for s in secs:
            h=s.split("\n")[0]
            if re.match(r"\d+\. ",h) and not re.match(r"\d+\. (Key idea|Key terms|Definitions)",h):
                if "**In short:**" not in s: print("no In short:",h[:70])
                if "मराठीत समजून घ्या" not in s: print("no green box:",h[:70])
        if t.count("```")%2: print("ODD FENCES")
        print("check done; units",len(re.findall(r"^## Unit \d",t,re.M)))
main()
