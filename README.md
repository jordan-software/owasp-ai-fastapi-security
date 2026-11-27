# OWASP Security Evaluation of AI-Generated FastAPI Applications

Grupo 3 · Ethical Hacking (TDI-803) · ULEAM El Carmen

Estudio empírico de seguridad sobre una API REST en FastAPI generada con IA ("vibe coding"), sin requisitos de seguridad en los prompts. La API es el **sujeto experimental**: no se corrige. Los hallazgos se clasifican con OWASP Top 10:2025, OWASP Top 10:2021, OWASP API Security Top 10 (2023), CWE y CVSS v3.1.

## Estructura

| Carpeta | Contenido |
|---|---|
| `app/` | Código de la API tal como lo generó la IA (ver su propio `README.md`) |
| `prompts/` | Exportación completa del chat (`chat_full_export.pdf`) |
| `evidence/raw/` | Reportes crudos de las herramientas, con fecha en el nombre |
| `evidence/screenshots/` | Capturas `F-XX_n.png` |
| `data/` | OpenAPI baseline, versiones exactas, Prompt Log, Modification Log, dataset de hallazgos, batería JWT, matriz de autorización, cobertura API Top 10 |
| `paper/` | Borradores del artículo |
| `protocol.md` | Protocolo de investigación (RQ, hipótesis, herramientas) |

## Baseline

Todas las pruebas se hacen contra el tag **`v1.0-ai-baseline`**.

```bash
git clone <repo> && cd <repo>
git checkout v1.0-ai-baseline
cd app
python3 -m venv venv && source venv/bin/activate
pip install -r ../data/requirements_freeze.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- `data/openapi_baseline.json` es el OpenAPI exportado de este tag (para importar en OWASP ZAP).
- `data/requirements_freeze.txt` tiene las versiones exactas del entorno donde se generó la API (Python 3.14.4). `app/requirements.txt` es el original de la IA.

## Alcance ético

Solo se ataca esta API, ejecutada en `127.0.0.1` o en una red de laboratorio aislada. Nunca servidores de la universidad, máquinas de otros grupos ni APIs públicas. El cracking de JWT se hace solo sobre tokens emitidos por esta API, con diccionarios públicos. Los tokens se truncan en el artículo (`eyJhbGci…`).
