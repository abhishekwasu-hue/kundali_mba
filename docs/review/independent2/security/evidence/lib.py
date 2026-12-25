import json, re, time, itertools, urllib.request, urllib.error, os, hashlib, hmac
API="http://127.0.0.1:8631"; LOG="/dev/shm/review2_security/stack/api.log"
c=itertools.count()
def req(method,path,body=None,token="",headers=None,full=False):
    data = body if isinstance(body,bytes) else None if body is None else json.dumps(body).encode()
    h={"content-type":"application/json","Idempotency-Key":f"probe-{time.time_ns()}-{next(c)}"}
    if token: h["authorization"]=f"Bearer {token}"
    h.update(headers or {})
    r=urllib.request.Request(API+path,data=data,method=method,headers=h)
    try:
        with urllib.request.urlopen(r,timeout=90) as x: s,b,hh=x.status,x.read(),dict(x.headers)
    except urllib.error.HTTPError as e: s,b,hh=e.code,e.read(),dict(e.headers)
    try: j=json.loads(b)
    except Exception: j=b
    return (s,j,hh) if full else (s,j)
def v(method,path,body=None,token="",**k): return req(method,"/api/v1"+path,body,token,**k)
def ok(method,path,body=None,token="",**k):
    s,j=v(method,path,body,token,**k)
    assert s<300,(method,path,s,j if not isinstance(j,bytes) else j[:200]); return j
def codes(): return re.findall(r"development sign-in code: (\d+)",open(LOG,errors="replace").read())
def sign_in(a,guest_token=""):
    n=len(codes()); ok("POST","/auth/otp/request",{"email":a})
    for _ in range(50):
        if len(codes())>n: break
        time.sleep(.1)
    t=ok("POST","/auth/otp/verify",{"email":a,"code":codes()[-1]},guest_token)["token"]
    ok("PATCH","/me",{"age_confirmed":True},t); return t
def save(d): json.dump(d,open("/dev/shm/review2_security/probe/state.json","w"))
def load(): return json.load(open("/dev/shm/review2_security/probe/state.json"))
