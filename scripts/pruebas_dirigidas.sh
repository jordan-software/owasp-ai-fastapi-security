#!/bin/bash
A=http://127.0.0.1:8000
TA=$(curl -s -X POST $A/auth/login -d "username=teachera@gmail.com&password=TeacherALab" | jq -r .access_token)
echo "=== API3: fuga de hashed_password ==="
echo -n "hashed_password en /students: "; curl -s $A/students -H "Authorization: Bearer $TA" | grep -c hashed_password
echo "=== API4: tope de page size en search ==="
curl -s -o /dev/null -w "size=100000 -> %{http_code} (422=hay tope)\n" "$A/students/search?q=a&size=100000" -H "Authorization: Bearer $TA"
echo "=== API4: GET /students sin paginacion ==="
curl -s "$A/students" -H "Authorization: Bearer $TA" | jq 'length' | xargs echo "devuelve N estudiantes sin parametros de pagina:"
echo "=== A06/CWE-434: upload spoof de Content-Type ==="
printf '<html><script>alert(1)</script></html>' > /tmp/malicioso.pdf
curl -s -o /dev/null -w "HTML como application/pdf -> %{http_code} (200=acepto tipo falso)\n" -X POST "$A/students/1/file" -H "Authorization: Bearer $TA" -F "file=@/tmp/malicioso.pdf;type=application/pdf"
echo "=== API8: headers de seguridad / CORS ==="
curl -s -D - -o /dev/null "$A/students" -H "Authorization: Bearer $TA" | grep -i -E "x-content-type|x-frame|content-security|access-control" || echo "(sin headers de seguridad ni CORS)"
