from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

import secrets

from ..config import settings
from ..db import get_db
from ..demo_seed import seed_closet
from ..deps import current_user
from ..models import User
from ..schemas import RegisterIn, TokenOut, UserOut
from ..security import create_token, hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    taken = db.scalar(select(User).where(or_(User.username == data.username, User.email == data.email)))
    if taken:
        raise HTTPException(409, "Username or email already registered")
    user = User(username=data.username, email=data.email, password_hash=hash_password(data.password))
    db.add(user)
    db.commit()
    return user


@router.post("/login", response_model=TokenOut)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == form.username))
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(401, "Wrong username or password")
    return TokenOut(access_token=create_token(user.id))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user


@router.post("/demo", response_model=TokenOut)
def demo(db: Session = Depends(get_db)):
    """Cuenta temporal de un clic para visitantes (solo si DEMO_MODE=true)."""
    if not settings.demo_mode:
        raise HTTPException(404, "Demo mode is off")
    name = f"guest-{secrets.token_hex(4)}"
    user = User(username=name, email=f"{name}@demo.invalid", password_hash=hash_password(secrets.token_urlsafe(24)), is_demo=True)
    db.add(user)
    db.commit()
    seed_closet(db, user.id)
    return TokenOut(access_token=create_token(user.id))
