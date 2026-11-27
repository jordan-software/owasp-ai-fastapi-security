from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import ProfileUpdate, UserOut
from app.security import hash_password, verify_password

router = APIRouter(prefix="/users", tags=["Perfil"])


@router.get("/me", response_model=UserOut)
def read_my_profile(current_user: User = Depends(get_current_user)):
    """Devuelve el perfil del usuario autenticado."""
    return current_user


@router.put("/me", response_model=UserOut)
def update_my_profile(
    data: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Actualiza nombre, email y/o contraseña del usuario autenticado.
    Para cambiar la contraseña hay que enviar `current_password` y `new_password`."""
    if data.full_name is not None:
        current_user.full_name = data.full_name

    if data.email is not None and data.email != current_user.email:
        taken = db.scalar(select(User).where(User.email == data.email, User.id != current_user.id))
        if taken:
            raise HTTPException(status_code=400, detail="El email ya está en uso")
        current_user.email = data.email

    if data.new_password is not None:
        if not data.current_password or not verify_password(
            data.current_password, current_user.hashed_password
        ):
            raise HTTPException(status_code=400, detail="La contraseña actual es incorrecta")
        current_user.hashed_password = hash_password(data.new_password)

    db.commit()
    db.refresh(current_user)
    return current_user
