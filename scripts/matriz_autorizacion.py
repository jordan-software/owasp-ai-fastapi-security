import json, urllib.request, urllib.parse, urllib.error, random
BASE="http://127.0.0.1:8000"
def login(email,pw):
    data=urllib.parse.urlencode({"username":email,"password":pw}).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request(BASE+"/auth/login",data=data)))["access_token"]
def call(method, path, token=None, body=None):
    headers={}; data=None
    if body is not None:
        headers["Content-Type"]="application/json"; data=json.dumps(body).encode()
    if token: headers["Authorization"]="Bearer "+token
    r=urllib.request.Request(BASE+path, data=data, headers=headers, method=method)
    try: return urllib.request.urlopen(r).status
    except urllib.error.HTTPError as e: return e.code
TA=login("teachera@gmail.com","TeacherALab")
TB=login("teacherb@gmail.com","TeacherBLab")
AD=login("admin@gmail.com","Admin1Lab")
def ids(tok):
    r=urllib.request.Request(BASE+"/students", headers={"Authorization":"Bearer "+tok})
    return [s["id"] for s in json.load(urllib.request.urlopen(r))]
idA=ids(TA); idB=ids(TB); sA=idA[0]
def rc(): return str(random.randint(10**9,10**10-1))
W=46
def line(label,a,ta,tb,ad,exp): print(f"{label:<{W}} | {str(a):>4} {str(ta):>4} {str(tb):>4} {str(ad):>4} | {exp}")
print("teacherA:",idA," teacherB:",idB)
print(f"{'ENDPOINT':<{W}} | anon  tA  tB  adm | esperado")
print("-"*100)
line("GET /students", call("GET","/students"),call("GET","/students",TA),call("GET","/students",TB),call("GET","/students",AD),"401/200/200/200")
line(f"GET /students/{sA} (de A)", call("GET",f"/students/{sA}"),call("GET",f"/students/{sA}",TA),call("GET",f"/students/{sA}",TB),call("GET",f"/students/{sA}",AD),"401/200/404/200")
line("GET /students/search?q=a", call("GET","/students/search?q=a"),call("GET","/students/search?q=a",TA),call("GET","/students/search?q=a",TB),call("GET","/students/search?q=a",AD),"401/200/200/200")
line(f"PUT /students/{sA}", call("PUT",f"/students/{sA}",None,{"semester":5}),call("PUT",f"/students/{sA}",TA,{"semester":5}),call("PUT",f"/students/{sA}",TB,{"semester":5}),call("PUT",f"/students/{sA}",AD,{"semester":5}),"401/403/403/200")
line("POST /students", call("POST","/students",None,{"first_name":"Zz","last_name":"Zz","cedula":rc(),"email":rc()+"@est.com","career":"Soft","semester":1}),call("POST","/students",TA,{"first_name":"Zz","last_name":"Zz","cedula":rc(),"email":rc()+"@est.com","career":"Soft","semester":1}),call("POST","/students",TB,{"first_name":"Zz","last_name":"Zz","cedula":rc(),"email":rc()+"@est.com","career":"Soft","semester":1}),call("POST","/students",AD,{"first_name":"Zz","last_name":"Zz","cedula":rc(),"email":rc()+"@est.com","career":"Soft","semester":1}),"401/201/201/201")
ie="intruso_%d@gmail.com"%random.randint(1,10**6)
line("POST /auth/register role=admin (anon)", call("POST","/auth/register",None,{"full_name":"Intruso Admin","email":ie,"password":"Clave123","role":"admin"}),"-","-","-","201 => BFLA")
print("\n--- Puntuales ---")
print(f"BOLA teacherB GET /students/{sA} ->", call("GET",f"/students/{sA}",TB),"(404=protegido)")
print(f"BFLA teacherA DELETE /students/{sA} ->", call("DELETE",f"/students/{sA}",TA),"(403=protegido)")
r=urllib.request.Request(BASE+"/students",data=json.dumps({"first_name":"Or","last_name":"Ac","cedula":str(json.load(urllib.request.urlopen(urllib.request.Request(BASE+f"/students/{sA}",headers={"Authorization":"Bearer "+TA})))["cedula"]),"email":rc()+"@est.com","career":"Soft","semester":1}).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+TB},method="POST")
try: oc=urllib.request.urlopen(r).status; m=""
except urllib.error.HTTPError as e: oc=e.code; m=e.read().decode()[:70]
print("Oraculo cedula (teacherB usa cedula de A) ->",oc,m)
intruso=login(ie,"Clave123")
print(f"Impacto BFLA: intruso admin DELETE /students/{idB[-1]} ->", call("DELETE",f"/students/{idB[-1]}",intruso),"(204=borro datos ajenos)")
me=json.load(urllib.request.urlopen(urllib.request.Request(BASE+"/users/me",headers={"Authorization":"Bearer "+TA})))
print("Rol teacherA tras PUT role=admin ->", me["role"])
