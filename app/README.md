# API Universidad – Gestión de Estudiantes

API REST hecha con **FastAPI + SQLite + SQLAlchemy + JWT**.

## Estructura del proyecto

```
university_api/
├── app/
│   ├── __init__.py
│   ├── main.py            # Crea la app, las tablas y registra los routers
│   ├── config.py          # Configuración (BD, JWT, archivos)
│   ├── database.py        # Motor SQLAlchemy, sesión y Base
│   ├── models.py          # Modelos User y Student
│   ├── schemas.py         # Esquemas Pydantic (entrada/salida)
│   ├── security.py        # Hash de contraseñas y JWT
│   ├── deps.py            # Dependencias: usuario actual, admin, permisos
│   └── routers/
│       ├── __init__.py
│       ├── auth.py        # /auth/register, /auth/login
│       ├── users.py       # /users/me (ver y actualizar perfil)
│       └── students.py    # CRUD, búsqueda y archivos de estudiantes
├── uploads/               # Aquí se guardan las fotos/PDF subidos
├── requirements.txt
└── README.md
```

## Endpoints

| Método | Ruta | Descripción | Acceso |
|---|---|---|---|
| POST | `/auth/register` | Registrar usuario (admin / teacher) | Público |
| POST | `/auth/login` | Login, devuelve token JWT | Público |
| GET | `/users/me` | Ver mi perfil | Con token |
| PUT | `/users/me` | Actualizar mi perfil | Con token |
| POST | `/students` | Crear estudiante | Teacher y admin |
| GET | `/students` | Listar estudiantes | Teacher: los suyos · Admin: todos |
| GET | `/students/search?q=&page=&size=` | Buscar por nombre, cédula o email (paginado) | Teacher: los suyos · Admin: todos |
| GET | `/students/{id}` | Ver un estudiante | Teacher: los suyos · Admin: todos |
| PUT | `/students/{id}` | Actualizar estudiante | Solo admin |
| DELETE | `/students/{id}` | Eliminar estudiante | Solo admin |
| POST | `/students/{id}/file` | Subir foto (JPG/PNG) o PDF, máx. 5 MB | Teacher: los suyos · Admin: todos |
| GET | `/students/{id}/file` | Descargar el archivo | Teacher: los suyos · Admin: todos |

---

## Instalación y ejecución (paso a paso)

### 1. Requisitos
- Python 3.10 o superior (`python --version`)

### 2. Entrar a la carpeta del proyecto
```bash
cd university_api
```

### 3. Crear y activar un entorno virtual
**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```
> Si PowerShell bloquea el script: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 5. Ejecutar el servidor
```bash
uvicorn app.main:app --reload
```
Verás algo como `Uvicorn running on http://127.0.0.1:8000`.
La base de datos `university.db` se crea sola la primera vez.

### 6. Abrir la documentación Swagger
- Swagger UI: **http://127.0.0.1:8000/docs**
- ReDoc: http://127.0.0.1:8000/redoc

---

## Probar los endpoints en Swagger

### Paso 1 – Registrar usuarios
Abre `POST /auth/register` → **Try it out** → pega y ejecuta (**Execute**):
```json
{
  "full_name": "Administrador General",
  "email": "admin@uni.edu",
  "password": "admin123",
  "role": "admin"
}
```
Repite con un docente:
```json
{
  "full_name": "Juan Docente",
  "email": "docente@uni.edu",
  "password": "docente123",
  "role": "teacher"
}
```

### Paso 2 – Iniciar sesión (Authorize)
1. Clic en el botón verde **Authorize** 🔒 (arriba a la derecha).
2. En **username** escribe el email (`docente@uni.edu`) y en **password** la contraseña.
3. Clic en **Authorize** y luego **Close**.

Desde ahora Swagger envía el token automáticamente en todos los endpoints.
(También puedes probar `POST /auth/login` directamente para ver el `access_token`.)

### Paso 3 – Crear estudiantes
`POST /students`:
```json
{
  "first_name": "María",
  "last_name": "Zambrano",
  "cedula": "1312345678",
  "email": "maria.zambrano@est.uni.edu",
  "career": "Ingeniería de Software",
  "semester": 5
}
```
> La cédula debe tener 10 dígitos y el semestre debe estar entre 1 y 12.

### Paso 4 – Listar y ver
- `GET /students` → el docente solo ve los que él creó.
- `GET /students/{student_id}` → pon el `id` devuelto en el paso anterior.

### Paso 5 – Subir y descargar archivo
- `POST /students/{student_id}/file` → **Choose File** → selecciona un JPG, PNG o PDF → Execute.
- `GET /students/{student_id}/file` → Execute → aparece el enlace **Download file**.

### Paso 6 – Buscar con paginación
`GET /students/search` con, por ejemplo:
- `q` = `maría` (o una cédula, o parte de un email)
- `page` = `1`
- `size` = `10`

Responde con `total`, `page`, `size`, `pages` e `items`.

### Paso 7 – Mi perfil
- `GET /users/me` → muestra tus datos.
- `PUT /users/me` → por ejemplo:
```json
{
  "full_name": "Juan Docente Pérez",
  "current_password": "docente123",
  "new_password": "nueva456"
}
```
> Para cambiar la contraseña son obligatorios `current_password` y `new_password`.

### Paso 8 – Probar permisos de admin
1. **Authorize** → **Logout** → inicia sesión con `admin@uni.edu` / `admin123`.
2. `GET /students` → ahora ves **todos** los estudiantes.
3. `PUT /students/{student_id}` → actualizar, por ejemplo `{"semester": 6}`.
4. `DELETE /students/{student_id}` → eliminar (responde 204).

Si un docente intenta `PUT` o `DELETE` recibe **403 Forbidden**; sin token cualquier endpoint protegido devuelve **401 Unauthorized**.

---

## Configuración opcional
Variables de entorno (tienen valores por defecto):

| Variable | Default |
|---|---|
| `SECRET_KEY` | `cambia-esta-clave-secreta-en-produccion` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` |
| `DATABASE_URL` | `sqlite:///university.db` |

Para reiniciar la base de datos, detén el servidor y borra `university.db`.
