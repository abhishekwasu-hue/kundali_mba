from lib import *
S=load()
t=sign_in("noconsent@example.com")
B={"birth_date":"1995-01-26","birth_time":"05:45","place_name":"Nagpur","latitude":21.1458,"longitude":79.0882}
print("profile",v("POST","/profiles",{"name":"Meera","birth":B},t)[0:2])
P={"name":"Meera Kulkarni","birth":B,"permission_confirmed":True}
s,j=v("POST","/matching",{"a":P,"b":{**P,"name":"Rohan Deshpande"}},t); print("matching no consent",s)
s,j=v("POST","/muhurta",{"kind":"griha_pravesh","from":"2026-12-26","to":"2027-01-20","place":{"name":"Pune","latitude":18.52,"longitude":73.85}},t); print("muhurta no consent",s)
print("saved matchings",len(v("GET","/matching",token=t)[1]["items"]))
# guest, no consent
g=ok("POST","/auth/guest")["token"]
print("guest matching",v("POST","/matching",{"a":P,"b":P},g)[0])
# withdraw then create
ok("POST","/me/consents",{"purpose":"storage","version":"1"},t)
ok("DELETE","/me/consents/storage?erase=true",token=t)
print("after erase matchings",len(v("GET","/matching",token=t)[1]["items"]))
print("after withdrawal matching",v("POST","/matching",{"a":P,"b":P},t)[0])
print("after withdrawal kundli list",v("GET","/kundli",token=t)[0])
