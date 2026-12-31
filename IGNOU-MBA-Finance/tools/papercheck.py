#!/usr/bin/env python3
# papercheck.py <paper.md> : form check of a solved paper (see PAPER-BRIEF.md)
import re,sys,os
f=sys.argv[1]; t=open(f,encoding='utf8').read(); bad=[]
DV='[\u0900-\u097f]'
say=lambda q,m: bad.append(f'{q}: {m}')
if not re.match(r'# MMPC-\d+: .+ — Solved Paper, \w+ \d{4}\n',t): say('top','h1 form')
if '\n## Paper at a glance (' not in t: say('top','no "Paper at a glance"')
if re.search(r'^---\s*$',t,re.M): say('top','--- line')
if t.count('```')%2: say('top','odd number of ``` fences')
o=f.replace('.md','.orig.md')
qn=lambda x:[int(n) for n in re.findall(r'^## Q\.?\s*(\d+)',x,re.M)]
if os.path.exists(o):
    a=qn(open(o,encoding='utf8').read()); b=qn(t)
    if a and a!=b: say('top',f'question numbers changed {a} -> {b}')
tot=0
for q in re.split(r'(?=^## Q)',t,flags=re.M)[1:]:
    h=q.split('\n')[0]; n=re.match(r'## (Q\.?\s*\d+)',h); n=n.group(1) if n else h[:20]
    m=re.search(r'\[(\d+) marks\]\s*$',h)
    if not m: say(n,'heading must end with [NN marks]')
    if not re.search(r'\([^()]*'+DV,h): say(n,'no Marathi sense of the question in heading')
    if len(h)>420: say(n,'very long heading: move data/case below it')
    for s in ('> **In short:**','> **मराठीत समजून घ्या:**','> **परीक्षेत लिहिताना:**','*📘 Source:'):
        if s not in q: say(n,'missing '+s)
    if '```mermaid' not in q and '\n|' not in q: say(n,'no diagram/table')
    if not re.search(r'example|case',q,re.I): say(n,'no example')
    if not re.search(r'^#{3,4} Conclusion|\*\*(Conclusion|Takeaway|Answer|Final answer)',q,re.M|re.I): say(n,'no conclusion')
    e=re.sub(r'```.*?```','',q,flags=re.S); e=re.sub(r'^>.*(मराठीत|परीक्षेत)[\s\S]*?(?=\n\n)','',e,flags=re.M)
    w=len(re.findall(r'[A-Za-z][A-Za-z\'-]+',e)); mk=int(m.group(1)) if m else 20; tot+=w
    if w<mk*24 : say(n,f'short: {w} English words for {mk} marks')
    if w>mk*55+150: say(n,f'long: {w} English words for {mk} marks')
    g=len(re.findall(r'\([^()]*'+DV+r'[^()]*\)',e))
    if g<4: say(n,f'only {g} Marathi brackets')
    for p in re.split(r'\n\s*\n',e):
        if p.startswith(('|','#')): continue
        for l in re.split(r'\n(?=\s*(?:[-*]|\d+\.)\s)',p):
            k=len(re.findall(r"[A-Za-z][\w'-]*",l))
            if k>85: say(n,f'long paragraph {k}w: {l[:50]!r}')
    for b in re.findall(r'^> \*\*मराठीत समजून घ्या:\*\*[\s\S]*?(?=\n\n)',q,re.M):
        k=len(b.split())
        if k>125: say(n,f'green box {k} words')
c=re.findall(r'(?:करणं|माणसं|असणं|यंत्रं|सगळं|होतं|असतं|मॅनेजर|ऑर्डर|मीटिंग|ऑफिस|कस्टमर|एम्प्लॉई|मटेरियल)',t)
if c: say('all','colloquial / English in Devanagari: '+', '.join(sorted(set(c))))
if re.search(r'\bRs\.? ?\d',t): say('all','use ₹ not Rs')
if re.search(r'(full|sure|guaranteed) marks|पूर्ण गुण',t): say('all','promise of marks')
print(os.path.basename(f),'questions',len(qn(t)),'English words',tot,'| problems',len(bad)); print('\n'.join(bad))
