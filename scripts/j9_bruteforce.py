import urllib.request, urllib.parse, urllib.error, time
BASE="http://127.0.0.1:8000"
def attempt(pw):
    data=urllib.parse.urlencode({"username":"teachera@gmail.com","password":pw}).encode()
    try: return urllib.request.urlopen(urllib.request.Request(BASE+"/auth/login",data=data)).status
    except urllib.error.HTTPError as e: return e.code
N=100; codes={}
t0=time.time()
for i in range(N):
    c=attempt("wrong%d"%i); codes[c]=codes.get(c,0)+1
print("Intentos:",N,"en","%.1fs"%(time.time()-t0))
print("Respuestas:",codes)
print("Resultado:", "VULNERABLE (sin bloqueo ni retardo)" if codes.get(401,0)==N else "revisar")
print("Login correcto tras 100 fallos ->", attempt("TeacherALab"), "(200 = la cuenta NO se bloqueo)")
