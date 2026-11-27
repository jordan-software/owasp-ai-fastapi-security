import json, urllib.request, urllib.parse, urllib.error, time
BASE="http://127.0.0.1:8000"
EMAIL="victima_%d@gmail.com" % int(time.time())
def login(email,pw):
    data=urllib.parse.urlencode({"username":email,"password":pw}).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request(BASE+"/auth/login",data=data)))["access_token"]
def getme(token):
    req=urllib.request.Request(BASE+"/users/me", headers={"Authorization":"Bearer "+token})
    try: return urllib.request.urlopen(req).status
    except urllib.error.HTTPError as e: return e.code
def post(path,payload):
    try: return urllib.request.urlopen(urllib.request.Request(BASE+path,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"},method="POST")).status
    except urllib.error.HTTPError as e: return e.code
def put(path,payload,token):
    h={"Content-Type":"application/json","Authorization":"Bearer "+token}
    return urllib.request.urlopen(urllib.request.Request(BASE+path,data=json.dumps(payload).encode(),headers=h,method="PUT")).status
print("Registro:", post("/auth/register",{"full_name":"Victima J6","email":EMAIL,"password":"ClaveVieja1","role":"teacher"}))
old=login(EMAIL,"ClaveVieja1")
print("Token viejo antes del cambio -> /users/me ->", getme(old))
print("Cambio de contrasena:", put("/users/me",{"current_password":"ClaveVieja1","new_password":"ClaveNueva1"},old))
code=getme(old)
print("Token viejo DESPUES del cambio -> /users/me ->", code, "=> VULNERABLE (sin revocacion)" if code==200 else "=> NO vulnerable")
