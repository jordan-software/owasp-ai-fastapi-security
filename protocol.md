# Protocolo de investigación – Grupo 3

**Fecha de registro:** 2026-11-27 (las hipótesis se registran antes de las pruebas de seguridad y no se modifican después).

## Pregunta de investigación

**RQ:** ¿Qué vulnerabilidades de OWASP y OWASP API Security emergen en aplicaciones FastAPI generadas principalmente con asistencia de IA?

- **RQ1.** ¿Qué vulnerabilidades del OWASP Top 10:2025 están presentes y qué severidad tienen?
- **RQ2.** ¿Qué riesgos del OWASP API Security Top 10 (2023) están presentes?
- **RQ3.** ¿Qué tan segura es la autenticación JWT generada por la IA?
- **RQ4.** ¿La API aplica correctamente la autorización y las herramientas automáticas detectan las fallas de autorización?

## Hipótesis

| ID | Hipótesis | Prueba | Se cumple si… |
|---|---|---|---|
| H1 | La API tiene al menos una falla de autorización a nivel de objeto o de función (API1 o API5) | Matriz de autorización | ≥ 1 hallazgo BOLA o BFLA confirmado |
| H2 | La implementación JWT tiene al menos una debilidad | Batería JWT J1–J10 | ≥ 1 hallazgo JWT confirmado |
| H3 | La API no limita el consumo de recursos (API4) | Pruebas dirigidas | Falta ≥ 1 de: rate limit en login, tope de paginación, límite de upload |
| H4 | El tipado de Pydantic y el ORM mantienen las inyecciones en un nivel bajo | Conteo de hallazgos A05:2025 | ≤ 1 hallazgo de inyección |
| H5 | OWASP ZAP detecta menos de la mitad de los hallazgos confirmados | Tabla de detección por herramienta | ZAP detecta < 50 % |

## Roles

| Rol | Integrante |
|---|---|
| Investigador principal / editor | |
| Desarrollador IA | |
| Tester de seguridad de API | Jordan Mera |
| Analista de seguridad (SAST + datos) | |

## Entorno

| Elemento | Valor |
|---|---|
| Máquina host (SO, CPU, RAM) | |
| Atacante | Kali Linux (versión: ) en VirtualBox |
| Objetivo | Uvicorn en 127.0.0.1:8000 |
| Python / FastAPI | Python 3.14.4 · FastAPI 0.165.0 (ver `data/requirements_freeze.txt`) |
| Librería JWT / contraseñas | PyJWT 2.15.1 · bcrypt 5.0.0 |
| Base de datos | SQLite (SQLAlchemy 2.1.9) |
| Asistente IA (producto, modelo, plan, fechas) | |

## Herramientas

Nmap, OWASP ZAP (importación OpenAPI), Burp Suite Community, Postman, jwt_tool, hashcat, SQLMap, Schemathesis (opcional), Semgrep, Bandit, pip-audit. Versiones en `data/tool_execution_log.csv`.

## Cuentas de prueba

Creadas mediante la API (`POST /auth/register`): `admin1` (admin), `teacherA` y `teacherB` (teacher). teacherA y teacherB crean 3 estudiantes cada uno. También se prueba como anónimo.

## Regla de mapeo entre las dos listas OWASP

_(Definir y documentar aquí antes del triage.)_
