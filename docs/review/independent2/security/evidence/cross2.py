from lib import *
from backend.app.money import gateway
S=load()
def pay(intent):
    body=json.dumps({"event":"payment.captured","payload":{"payment":{"entity":{"id":f"pay_{time.time_ns()}","order_id":intent["gateway"]["order_id"],"amount":intent["amount_paise"],"currency":"INR"}}}}).encode()
    ok("POST","/webhooks/razorpay",body,headers={"x-razorpay-signature":gateway.get_gateway().sign(body),"x-razorpay-event-id":f"ev{time.time_ns()}"})
for k,a in (("meera","meera@example.com"),("evil","evil@example.com"),("astro","joshi@example.com"),("admin","owner@example.com")): S[k]=sign_in(a)
M,E=S["meera"],S["evil"]
B={"birth_date":"1995-01-26","birth_time":"05:45","place_name":"Nagpur","latitude":21.1458,"longitude":79.0882}
ok("PUT","/astrologer/status",{"online":True},S["astro"])
mp=S["mp"]
k=ok("POST","/kundli",{"name":"Meera Kulkarni","birth":B,"lang":"hi","consent_age":True,"consent_storage":True},M)["id"]
prop=ok("POST","/vastu/properties",{"name":"Meera home","type":"flat","place_name":"Nagpur","latitude":21.14,"longitude":79.08,"consent":True},M)["id"]
ok("PUT",f"/vastu/properties/{prop}/plans/0",{"version":0,"plan":{"outline":[[0,0],[10,0],[10,8],[0,8]],"north_deg":0}},M)
png=bytes.fromhex("89504e470d0a1a0a")+b"x"*100
ok("POST",f"/vastu/properties/{prop}/plans/0/image",png,M,headers={"content-type":"image/png"})
m=ok("POST","/matching",{"a":{"profile_id":mp},"b":{"profile_id":mp}},M)["id"]
mu=ok("POST","/muhurta",{"kind":"griha_pravesh","from":"2026-12-26","to":"2027-01-10","place":{"name":"Pune","latitude":18.52,"longitude":73.85}},M)["id"]
ro=ok("POST","/reports/orders",{"report_id":"career","profile_ids":[mp],"platform":"web","lang":"en"},M); pay(ro["payment"])
q=ok("POST","/quotes",{"product":"wallet_recharge","amount_paise":50000,"platform":"web"},M)["id"]; 
q2=ok("POST","/quotes",{"product":"wallet_recharge","amount_paise":50000,"platform":"web"},M)["id"]
rc=ok("POST","/me/wallet/recharges",{"quote_id":q},M); pay(rc)
tk=ok("POST","/tickets",{"category":"other","subject":"help","body":"please help me"},M)["id"]
se=ok("POST","/sessions",{"astrologer_id":S["aid"],"platform":"web","profile_id":mp,"share_consent":True},M)["id"]
inv=ok("GET","/me/invoices",token=M)["items"][0]["id"]
ep=ok("GET","/profiles",token=E)["items"][0]["id"]
eprop=ok("POST","/vastu/properties",{"name":"Evil","type":"flat","place_name":"Pune","latitude":18.5,"longitude":73.8,"consent":True},E)["id"]
V=f"/vastu/properties/{prop}"
pr={"name":"x","type":"flat","place_name":"Pune","latitude":18.5,"longitude":73.8}
body={"name":"Sara","birth":B}
T=[("GET",f"/profiles/{mp}/history",None),("PUT",f"/profiles/{mp}",body),("DELETE",f"/profiles/{mp}",None),("PATCH","/me",{"horoscope_profile_id":mp}),
("GET",f"/kundli/{k}",None),("GET",f"/kundli/{k}/pdf",None),("GET",f"/kundli/{k}/pdf-key",None),("DELETE",f"/kundli/{k}",None),
("GET",f"/matching/{m}",None),("GET",f"/matching/{m}/pdf",None),("DELETE",f"/matching/{m}",None),("POST","/matching",{"a":{"profile_id":mp},"b":{"profile_id":ep}}),
("GET",f"/muhurta/{mu}",None),("DELETE",f"/muhurta/{mu}",None),("POST","/muhurta",{"kind":"griha_pravesh","from":"2026-12-26","to":"2027-01-10","place":{"name":"P","latitude":18.5,"longitude":73.8},"profile_ids":[mp]}),
("GET",V,None),("PUT",V,pr),("DELETE",V,None),("GET",V+"/history",None),("GET",V+"/plans/0",None),("PUT",V+"/plans/0",{"version":1,"plan":{}}),("DELETE",V+"/plans/0",None),
("POST",V+"/plans/0/image",png),("GET",V+"/plans/0/image",None),("DELETE",V+"/plans/0/image",None),("POST",V+"/compass",{"readings":[{"magnetic":10}]*3}),("GET",V+"/mandala",None),("GET",V+"/checks",None),
("POST",V+"/muhurta",{"kind":"griha_pravesh","start":"2026-12-26","end":"2027-01-10"}),("GET",V+"/report",None),("GET",V+"/report/pdf",None),("GET",V+"/report/pdf?demo=true",None),("GET",V+"/report/pdf-key",None),
("POST",V+"/report/orders",{"platform":"web"}),("POST",V+"/share",{"session_id":se,"consent":True}),("POST",f"/vastu/properties/{eprop}/share",{"session_id":se,"consent":True}),
("PUT",f"/vastu/properties/{eprop}",{**pr,"owner_profile_id":mp}),("POST","/vastu/ayadi",{"length":10,"breadth":8,"unit":"feet","profile_id":mp}),
("GET",f"/reports/orders/{ro['order']['id']}",None),("GET",f"/reports/orders/{ro['order']['id']}/pdf",None),("POST","/reports/orders",{"report_id":"career","profile_ids":[mp],"platform":"web"}),
("GET",f"/me/invoices/{inv}",None),("POST","/me/wallet/recharges",{"quote_id":q2}),("POST","/payments/play/verify",{"payment_id":rc["payment_id"],"purchase_token":"x"*20}),
("POST",f"/me/subscription/cancel?subscription_id=zzz",None),
("GET",f"/tickets/{tk}",None),("POST",f"/tickets/{tk}/messages",{"body":"hi there"}),
("GET",f"/sessions/{se}",None),("GET",f"/sessions/{se}/messages",None),("POST",f"/sessions/{se}/messages",{"client_id":"a","text":"hi"}),("POST",f"/sessions/{se}/accept",{}),("POST",f"/sessions/{se}/end",{}),
("GET",f"/sessions/{se}/workspace",None),("GET",f"/sessions/{se}/preview",None),("DELETE",f"/sessions/{se}/consent",None),("GET",f"/sessions/{se}/notes",None),("PUT",f"/sessions/{se}/notes",{"text":"abc"}),
("POST",f"/sessions/{se}/summary",{"text":"abc def"}),("POST",f"/sessions/{se}/review",{"stars":1,"text":"bad"}),("POST",f"/sessions/{se}/dispute",{"reason":"mine now"}),("POST",f"/sessions/{se}/report",{"reason":"mine now"}),("POST",f"/sessions/{se}/extend",{"minutes":5}),("POST",f"/sessions/{se}/rtc-token",{"transport":"webrtc"}),
("GET",f"/vastu/shares/{se}",None),("DELETE",f"/vastu/shares/{se}",None),("POST","/blocks",{"session_id":se}),
("GET",f"/profiles/{mp}/ask",None),("POST",f"/profiles/{mp}/ask",{"text":"career please","lang":"en"}),("GET",f"/share/chart/{mp}.png?details=birth",None),
("GET",f"/profiles/{mp}/dasha",None),("GET",f"/profiles/{mp}/kp",None),("POST","/sessions",{"astrologer_id":S["aid"],"platform":"web","profile_id":mp,"share_consent":True}),
]
bad=[]
for who,tok in (("evil",E),("anon","")):
  for meth,path,b in T:
    h={"content-type":"image/png"} if isinstance(b,bytes) else None
    s,j=v(meth,path,b,tok,headers=h)
    if s<400 or s>=500 or (who=="evil" and s==422): bad.append((who,meth,path[:90],s,str(j)[:110]))
print("tried",len(T)*2); [print(x) for x in bad]
print("victim intact",v("GET",V,token=M)[0],v("GET",f"/kundli/{k}",token=M)[0],len(ok("GET","/profiles",token=M)["items"]))
# astrologer side before/after the client withdraws
ok("POST",f"/sessions/{se}/accept",{},S["astro"])
print("astro workspace",v("GET",f"/sessions/{se}/workspace",token=S["astro"])[1].get("shared"))
ok("DELETE",f"/sessions/{se}/consent",token=M)
w=v("GET",f"/sessions/{se}/workspace",token=S["astro"])[1]; print("after withdraw",sorted(w))
ok("POST",f"/sessions/{se}/end",{},M)
S["se2"]=se; save(S)
