# expands {{fig N|caption}} into HTML figures
import re,sys
p=sys.argv[1];s=open(p,encoding='utf-8').read()
def f(m):
    n=int(m.group(1));c=m.group(2)
    return '\n\n'+f'<figure><img src="../../images/ill{n:02d}.jpg"><figcaption>चित्र {n} – {c}</figcaption></figure>'+'\n\n'
s=re.sub(r'\{\{fig (\d+)\|([^}]*)\}\}',f,s)
open(sys.argv[2],'w',encoding='utf-8').write(s)
s=open(sys.argv[2],encoding='utf-8').read()
def g(m):
    return '\n\n'+f'<figure class="color"><img src="../../images_color/{m.group(1)}.jpg"><figcaption>🎨 रंगीत फोटो – {m.group(2)} <span class="cr">(फोटो: PAKUTASO)</span></figcaption></figure>'+'\n\n'
s=re.sub(r'\{\{cfig ([a-z0-9_]+)\|([^}]*)\}\}',g,s)
open(sys.argv[2],'w',encoding='utf-8').write(s)
