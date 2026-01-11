from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from typing import Annotated
from sqlmodel import select
from app.schemas.user import Token, UserResponse, UserCreate 
from app.database.database import SessionDep
from app.models.user import User
from app.services import auth_service

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="Token")

@router.post("/token", response_model=Token, tags=["token"])
def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: SessionDep
):
    # Busca por email
    statement = select(User).where(User.email == form_data.username)
    user = db.exec(statement).first()
    if not user or not auth_service.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Correo o contraseña incorrectos")
    access_token = auth_service.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/users/{username}", response_model=UserResponse , tags=["Usuarios"])
def get_profile(
    username: str,
    token: Annotated[str, Depends(oauth2_scheme)],
    db: SessionDep
):
    payload = auth_service.decode_token(token)
    username_token = payload.get("sub")
    if username != username_token:
        raise HTTPException(status_code=403, detail="No autorizado")
    statement = select(User).where(User.username == username)
    user = db.exec(statement).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return user

@router.post("/register", response_model=UserResponse, tags=["Usuarios"])
def register_user(
    user_in: UserCreate,
    db: SessionDep
):
    # Validar que el username no exista
    statement = select(User).where(User.username == user_in.username)
    user_username = db.exec(statement).first()
    if user_username:
        raise HTTPException(status_code=400, detail="El usuario ya existe")
    
    # Validar que el email no exista
    statement = select(User).where(User.email == user_in.email)
    user_email = db.exec(statement).first()
    if user_email:
        raise HTTPException(status_code=400, detail="El correo ya está registrado")
    
    admin = False
    CLAVES_ADMIN = ["CLAVEADMIN123", "OTRACLAVE"]  # Puedes cambiar estas claves
    # Si se ingresó una clave de admin pero es incorrecta, rechaza el registro
    if user_in.admin_key:
        if user_in.admin_key in CLAVES_ADMIN:
            admin = True
        else:
            raise HTTPException(status_code=400, detail="Clave de administrador incorrecta")

    hashed_password = auth_service.get_password_hash(user_in.password)
    new_user = User(
        username=user_in.username,
        hashed_password=hashed_password,
        email=user_in.email,
        full_name=user_in.full_name,
        admin=admin
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user
