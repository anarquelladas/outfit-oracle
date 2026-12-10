from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from .db import get_db
from datetime import date

from .config import settings
from .models import AiUsage, User
from .security import decode_token

oauth2 = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def current_user(token: str = Depends(oauth2), db: Session = Depends(get_db)) -> User:
    user_id = decode_token(token)
    user = db.get(User, user_id) if user_id else None
    if not user:
        raise HTTPException(401, "Invalid or expired token", headers={"WWW-Authenticate": "Bearer"})
    return user


def ai_quota(user: User = Depends(current_user), db: Session = Depends(get_db)) -> User:
    """Cuenta una llamada de IA al dia por usuario (las cuentas demo tienen menos) para proteger la cuota gratuita."""
    limit = settings.demo_ai_daily_limit if user.is_demo else settings.ai_daily_limit
    row = db.get(AiUsage, (user.id, date.today())) or AiUsage(user_id=user.id, day=date.today(), count=0)
    if row.count >= limit:
        raise HTTPException(429, f"Daily AI limit reached ({limit}). Try again tomorrow.")
    row.count += 1
    db.add(row)
    db.commit()
    return user
