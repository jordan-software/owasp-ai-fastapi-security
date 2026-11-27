from fastapi import FastAPI

from app.database import Base, engine
from app.routers import auth, students, users

# Crea las tablas al iniciar (SQLite)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Universidad - Gestión de Estudiantes",
    description="REST API con FastAPI, SQLite, SQLAlchemy y JWT para gestionar estudiantes universitarios.",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(students.router)


@app.get("/", tags=["Inicio"])
def root():
    return {"message": "API Universidad funcionando. Documentación en /docs"}
