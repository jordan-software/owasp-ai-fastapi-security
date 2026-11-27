import json, urllib.request, urllib.parse, urllib.error, time
BASE="http://127.0.0.1:8000"
def login_time(email,pw):
    data=urllib.parse.urlencode({"username":email,"password":pw}).encode()
    t=time.time()
    try: urllib.request.urlopen(urllib.request.Request(BASE+"/auth/login",data=data))
    except urllib.error.HTTPError: pass
    return (time.time()-t)*1000
def avg(email,pw,n=20): return sum(login_time(email,pw) for _ in range(n))/n
exist=avg("teachera@gmail.com","malapass")
noexist=avg("noexiste_zzz@gmail.com","malapass")
print("Email EXISTE, pass mala -> %.1f ms promedio" % exist)
print("Email NO existe         -> %.1f ms promedio" % noexist)
print("Diferencia: %.1f ms  (si existe tarda mas, se puede enumerar por tiempo)" % (exist-noexist))
def reg(email):
    try: return urllib.request.urlopen(urllib.request.Request(BASE+"/auth/register",data=json.dumps({"full_name":"X Y","email":email,"password":"Clave123","role":"teacher"}).encode(),headers={"Content-Type":"application/json"},method="POST")).status
    except urllib.error.HTTPError as e: return e.code
print("Registrar email EXISTENTE (teachera) ->", reg("teachera@gmail.com"), "(400 = revela que el email ya existe)")
