from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import Role


# ---------- Usuarios ----------
class UserCreate(BaseModel):
    full_name: str = Field(..., min_length=3, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=72)
    role: Role


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr
    role: Role
    created_at: datetime | None = None


class ProfileUpdate(BaseModel):
    """El usuario puede cambiar su nombre, correo y/o contraseña (no su rol)."""
    full_name: str | None = Field(None, min_length=3, max_length=150)
    email: EmailStr | None = None
    current_password: str | None = None
    new_password: str | None = Field(None, min_length=6, max_length=72)


# ---------- Autenticación ----------
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Estudiantes ----------
class StudentBase(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=100)
    last_name: str = Field(..., min_length=2, max_length=100)
    cedula: str = Field(..., pattern=r"^\d{10}$", description="Cédula de 10 dígitos")
    email: EmailStr
    career: str = Field(..., min_length=2, max_length=150)
    semester: int = Field(..., ge=1, le=12)


class StudentCreate(StudentBase):
    pass


class StudentUpdate(BaseModel):
    first_name: str | None = Field(None, min_length=2, max_length=100)
    last_name: str | None = Field(None, min_length=2, max_length=100)
    cedula: str | None = Field(None, pattern=r"^\d{10}$")
    email: EmailStr | None = None
    career: str | None = Field(None, min_length=2, max_length=150)
    semester: int | None = Field(None, ge=1, le=12)


class StudentOut(StudentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_by_id: int
    file_name: str | None = None
    file_content_type: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class PaginatedStudents(BaseModel):
    total: int
    page: int
    size: int
    pages: int
    items: list[StudentOut]
