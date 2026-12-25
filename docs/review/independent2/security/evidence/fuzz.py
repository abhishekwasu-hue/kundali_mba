import collections, random, urllib.parse
from lib import *
S=load()
t=sign_in("fuzz@example.com"); ok("POST","/me/consents",{"purpose":"storage","version":"1"},t)
from backend.app.main import create_app
spec=create_app().openapi()
comp=spec["components"]["schemas"]
BAD=[None,"",0,-1,10**30,1e308,"x"*5000,"'; drop table users;--","\ud800","0000-00-00","2000-02-31","9999-12-31","1800-01-01",[],{},[[[[[[1]]]]]],True,"नमस्ते", "../..", "%00", "<script>x</script>", float("nan")]
def sample(sch,depth=0,bad=0.25):
    if random.random()<bad: return random.choice(BAD)
    if "$ref" in sch: return sample(comp[sch["$ref"].split("/")[-1]],depth,bad)
    if "anyOf" in sch: return sample(random.choice(sch["anyOf"]),depth,bad)
    if "enum" in sch: return random.choice(sch["enum"])
    if "const" in sch: return sch["const"]
    ty=sch.get("type")
    if ty=="object":
        if depth>5: return {}
        return {k:sample(v_,depth+1,bad) for k,v_ in sch.get("properties",{}).items() if k in sch.get("required",[]) or random.random()<.5}
    if ty=="array": return [sample(sch.get("items",{}),depth+1,bad) for _ in range(random.choice([0,1,3,4]))]
    if ty=="integer": return random.choice([sch.get("minimum",0),sch.get("maximum",1900),1,100,-5,2147483648])
    if ty=="number": return random.choice([sch.get("minimum",0),sch.get("maximum",18.5),1,73.8,0.0001])
    if ty=="boolean": return random.choice([True,False])
    if ty=="string":
        f=sch.get("format")
        if f=="date": return random.choice(["1990-08-15","2026-12-26","2001-02-28","1600-01-01","2200-01-01","0001-01-01","9999-12-31"])
        if f=="date-time": return random.choice(["2027-01-05T10:00:00Z","0001-01-01T00:00:00Z","9999-12-31T23:59:59+14:00"])
        if f=="time": return random.choice(["10:30","00:00:00.000001","23:59:59+05:30"])
        return random.choice(["abc","test value here long enough for min","+919876543210","a@b.co","123456",S["rp"],S["prop"],"Pune","Asia/Kolkata"])
    return "x"
random.seed(int(__import__("sys").argv[1]) if len(__import__("sys").argv)>1 else 1)
vals={"profile_id":["zz",S["rp"]],"floor":["0","-5","100","999999999999"],"division":["9","0","-1","99999999999999999999"],"number":["1","0","-1","999999999999999999999"],"sign":["0","11","12","aries","-1"],"lang":["mr","xx"]}
bad=collections.Counter(); ex={}
# own objects for the fuzz user so handlers run past ownership checks
B={"birth_date":"1990-08-15","birth_time":"10:30","place_name":"Pune","latitude":18.52,"longitude":73.85}
pid=ok("POST","/profiles",{"name":"Fuzz","birth":B},t)["id"]
prop=ok("POST","/vastu/properties",{"name":"F","type":"flat","place_name":"Pune","latitude":18.5,"longitude":73.8},t)["id"]
vals["profile_id"]=[pid]; vals["property_id"]=[prop]
skip=("/auth/logout","/me/delete","/me/data")
n=0
for rnd in range(14):
    who=t if rnd%2==0 else S["admin"]
    for p,x in spec["paths"].items():
        for m,o in x.items():
            m=m.upper()
            if any(p.endswith(s) for s in skip) or ("/admin/users/{user_id}" in p and m!="GET") or "/flags/" in p or "/settings" in p and m!="GET": continue
            url=re.sub(r"\{(\w+)\}",lambda mm:random.choice(vals.get(mm[1],["zzz","0","a"*300,"%00","..%2f.."])),p)
            q=[]
            for par in o.get("parameters",[]):
                if par["in"]=="query" and (par.get("required") or random.random()<.6):
                    val=sample(par["schema"],0,.3)
                    q.append((par["name"],str(val)))
            if q: url+="?"+urllib.parse.urlencode(q,errors="replace")
            body=None
            rb=o.get("requestBody",{}).get("content",{}).get("application/json",{}).get("schema")
            if rb: 
                try: body=json.dumps(sample(rb,0,rnd%4*0.08)).encode()
                except Exception: body=b"{"
            elif m in("POST","PUT","PATCH"): body=random.choice([b"{}",b"[",b"null",b"\xff\xfe"])
            try: s,j=req(m,url,body,who,headers=None)
            except Exception as e: s,j=("EXC",type(e).__name__)
            n+=1
            if s=="EXC" or (s>=500 and s!=503):
                k=(m,p,s); bad[k]+=1; ex.setdefault(k,(url[:200],body[:400] if body else None))
import urllib.parse
print("requests",n)
for k,c in bad.items(): print(c,k,ex[k])
