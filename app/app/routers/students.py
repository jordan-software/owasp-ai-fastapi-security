import math
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.config import ALLOWED_CONTENT_TYPES, MAX_FILE_SIZE, UPLOAD_DIR
from app.database import get_db
from app.deps import get_current_user, get_student_for_user, require_admin
from app.models import Role, Student, User
from app.schemas import PaginatedStudents, StudentCreate, StudentOut, StudentUpdate

router = APIRouter(prefix="/students", tags=["Estudiantes"])


def _check_unique(db: Session, cedula: str | None, email: str | None, exclude_id: int | None = None):
    if cedula:
        q = select(Student).where(Student.cedula == cedula)
        if exclude_id:
            q = q.where(Student.id != exclude_id)
        if db.scalar(q):
            raise HTTPException(status_code=400, detail="Ya existe un estudiante con esa cédula")
    if email:
        q = select(Student).where(Student.email == email)
        if exclude_id:
            q = q.where(Student.id != exclude_id)
        if db.scalar(q):
            raise HTTPException(status_code=400, detail="Ya existe un estudiante con ese email")


def _visible_students(user: User):
    """Consulta base: admin ve todos, teacher solo los suyos."""
    query = select(Student)
    if user.role != Role.admin:
        query = query.where(Student.created_by_id == user.id)
    return query


# ---------- CRUD ----------
@router.post("", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
def create_student(
    data: StudentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Crea un estudiante (teachers y admins). Queda asociado al usuario que lo crea."""
    _check_unique(db, data.cedula, data.email)
    student = Student(**data.model_dump(), created_by_id=current_user.id)
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@router.get("", response_model=list[StudentOut])
def list_students(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Lista estudiantes. Admin: todos. Teacher: solo los que creó."""
    query = _visible_students(current_user).order_by(Student.id)
    return db.scalars(query).all()


# IMPORTANTE: /search va antes de /{student_id} para que no se confunda con un id
@router.get("/search", response_model=PaginatedStudents)
def search_students(
    q: str = Query(..., min_length=1, description="Texto a buscar en nombre, apellido, cédula o email"),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Busca estudiantes por nombre, cédula o email, con paginación."""
    term = f"%{q.strip()}%"
    full_name = Student.first_name + " " + Student.last_name
    filters = or_(
        Student.first_name.ilike(term),
        Student.last_name.ilike(term),
        full_name.ilike(term),
        Student.cedula.ilike(term),
        Student.email.ilike(term),
    )
    base = _visible_students(current_user).where(filters)

    total = db.scalar(select(func.count()).select_from(base.subquery()))
    items = db.scalars(base.order_by(Student.id).offset((page - 1) * size).limit(size)).all()

    return PaginatedStudents(
        total=total,
        page=page,
        size=size,
        pages=math.ceil(total / size) if total else 0,
        items=items,
    )


@router.get("/{student_id}", response_model=StudentOut)
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Ver un estudiante. Teacher solo puede ver los que creó."""
    return get_student_for_user(student_id, db, current_user)


@router.put("/{student_id}", response_model=StudentOut)
def update_student(
    student_id: int,
    data: StudentUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Actualiza un estudiante (solo admin)."""
    student = db.get(Student, student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado")

    changes = data.model_dump(exclude_unset=True)
    _check_unique(db, changes.get("cedula"), changes.get("email"), exclude_id=student_id)
    for field, value in changes.items():
        setattr(student, field, value)
    db.commit()
    db.refresh(student)
    return student


@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Elimina un estudiante y su archivo adjunto (solo admin)."""
    student = db.get(Student, student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado")
    if student.file_path:
        Path(student.file_path).unlink(missing_ok=True)
    db.delete(student)
    db.commit()


# ---------- Archivos ----------
@router.post("/{student_id}/file", response_model=StudentOut)
async def upload_student_file(
    student_id: int,
    file: UploadFile = File(..., description="Foto (JPG/PNG) o PDF, máximo 5 MB"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Sube una foto o PDF para un estudiante. Si ya tenía uno, se reemplaza."""
    student = get_student_for_user(student_id, db, current_user)

    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=400, detail="Solo se permiten archivos JPG, PNG o PDF")

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="El archivo supera los 5 MB")
    if not content:
        raise HTTPException(status_code=400, detail="El archivo está vacío")

    # Nombre único en disco para evitar colisiones y rutas maliciosas
    ext = ALLOWED_CONTENT_TYPES[file.content_type]
    stored_path = UPLOAD_DIR / f"student_{student.id}_{uuid.uuid4().hex}{ext}"
    stored_path.write_bytes(content)

    # Borrar el archivo anterior si existía
    if student.file_path:
        Path(student.file_path).unlink(missing_ok=True)

    student.file_path = str(stored_path)
    student.file_name = Path(file.filename or f"archivo{ext}").name
    student.file_content_type = file.content_type
    db.commit()
    db.refresh(student)
    return student


@router.get("/{student_id}/file")
def download_student_file(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Descarga el archivo del estudiante."""
    student = get_student_for_user(student_id, db, current_user)
    if not student.file_path or not Path(student.file_path).exists():
        raise HTTPException(status_code=404, detail="El estudiante no tiene archivo")
    return FileResponse(
        student.file_path,
        media_type=student.file_content_type,
        filename=student.file_name,
    )
