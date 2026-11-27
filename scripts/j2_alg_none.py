import base64, json, urllib.request, urllib.error
API="http://127.0.0.1:8000/users/me"
def b64(d): return base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b"=").decode()
tok = b64({"alg":"none","typ":"JWT"}) + "." + b64({"sub":"1","role":"admin"}) + "."
req=urllib.request.Request(API, headers={"Authorization":"Bearer "+tok})
try:
    r=urllib.request.urlopen(req); print("Status:", r.status, "-> VULNERABLE (acepto alg=none)")
except urllib.error.HTTPError as e:
    print("Status:", e.code, "-> NO vulnerable (rechazo alg=none)")
