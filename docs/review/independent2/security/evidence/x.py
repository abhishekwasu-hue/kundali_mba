from lib import *
S=load(); R=S["rohan"]
spec=None
from backend.app.main import create_app
spec=create_app().openapi()
routes=[(m.upper(),p,o) for p,x in spec["paths"].items() for m,o in x.items()]
print("routes",len(routes))
inv=ok("GET","/me/invoices",token=R)["items"]; S["invoice"]=inv[0]["id"] if inv else "x"
nots=ok("GET","/notifications",token=R)["items"]; S["note"]=nots[0]["id"] if nots else "x"
save(S)
vals={"profile_id":S["rp"],"kundli_id":S["kundli"],"property_id":S["prop"],"session_id":S["session"],"matching_id":S["matching"],"search_id":S["muhurta"],
 "ticket_id":S["ticket"],"order_id":S["vorder"],"invoice_id":S["invoice"],"export_id":S["export"],"notification_id":S["note"],"astrologer_id":S["aid"],"floor":"0","number":"1",
 "user_id":S["ids"]["rohan"]}
def url(p): return re.sub(r"\{(\w+)\}",lambda m:vals.get(m[1],"zzz"),p)
# 1: anonymous
anon=[]; 
for m,p,o in routes:
    s,j=req(m,url(p),{} if m in("POST","PUT","PATCH") else None)
    if s<400 or s>=500: anon.append((m,p,s,str(j)[:100]))
print("ANON non-4xx:"); [print(" ",a) for a in anon]
# 2: admin routes with non-admin
print("ADMIN probes")
adm=[(m,p) for m,p,o in routes if "/admin" in p]
print(len(adm))
for who in ("rohan","guest","astro","support","finance","mod"):
    got=[]
    for m,p in adm:
        s,j=req(m,url(p),{} if m in("POST","PUT","PATCH") else None,S[who])
        if s not in(403,404,401): got.append((m,p,s))
    print(who,len(got)); [print("   ",g) for g in got]
# 3: other account on victim ids
print("CROSS")
idr=[(m,p,o) for m,p,o in routes if "{" in p and "/admin" not in p]
print(len(idr))
for who in ("evil","guest","astro"):
    got=[]
    for m,p,o in idr:
        if m=="DELETE": continue
        body={} if m in("POST","PUT","PATCH") else None
        s,j=req(m,url(p),body,S[who])
        if s not in(403,404,401,422): got.append((m,p,s,str(j)[:120]))
    print(who); [print("   ",g) for g in got]
json.dump([(m,p) for m,p,o in routes],open("/dev/shm/review2_security/probe/routes.json","w"))
