import math
def series(start,n=40):
    s=[start]
    for _ in range(n): s.append(int(round(s[-1]*1.03/100.0)*100) if False else int(math.floor(s[-1]*1.03/100+0.5)*100))
    return s
S16,S20,S23=series(44900),series(56100),series(67700)
assert 56900 in S16
nxt=lambda lv,b: lv[lv.index(b)+1]
up=lambda lv,x: min(c for c in lv if c>=x)
# 7th-pay-equivalent basic by year (value in force in Dec of that year; also Jan value)
b=56900; lv=S16; path={}
for y in range(2027,2044):
    if y==2031: b=up(S20,int(math.floor(b*1.03/100+0.5)*100)); lv=S20
    if y==2035: b=up(S23,int(math.floor(b*1.03/100+0.5)*100)); lv=S23
    jan=b
    b=nxt(lv,b)   # July increment
    path[y]=(jan,b)
for y,v in path.items(): print(y,v)
print()
for F in (1.92,2.57):
    print('F',F)
    for y in (2027,2030,2031,2034,2035,2036,2039,2040,2042):
        b7=path[y][1]
        if y<2036: B=round(b7*F/100)*100; da=0.06*(y-2026)
        else: B=round(b7*F*F/100)*100; da=0.06*(y-2036)
        net=1.098*B*(1+da); inst=35484 if y<2040 else 81583
        print(y,b7,B,f'{da:.0%}',round(net,-2),inst,f'{inst/net:.0%}')
