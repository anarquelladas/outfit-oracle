import io
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..deps import current_user
from ..models import Garment, User
from ..schemas import GarmentOut, GarmentUpdate

router = APIRouter(prefix="/api/garments", tags=["garments"])
MAX_BYTES = 8 * 1024 * 1024


def _own(db: Session, user: User, garment_id: int) -> Garment:
    g = db.get(Garment, garment_id)
    if not g or g.user_id != user.id:
        raise HTTPException(404, "Garment not found")
    return g


@router.get("", response_model=list[GarmentOut])
def list_garments(category: str | None = None, user: User = Depends(current_user), db: Session = Depends(get_db)):
    q = select(Garment).where(Garment.user_id == user.id)
    if category:
        q = q.where(Garment.category == category)
    return db.scalars(q.order_by(Garment.id.desc())).all()


@router.post("", response_model=GarmentOut, status_code=201)
async def upload_garment(
    file: UploadFile = File(...),
    category: str = Form(""),
    brand: str = Form(""),
    color: str = Form(""),
    style: str = Form(""),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    raw = await file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise HTTPException(413, "Image too large (max 8 MB)")
    try:
        img = Image.open(io.BytesIO(raw))
        img.load()
    except (UnidentifiedImageError, OSError):
        raise HTTPException(400, "File is not a valid image")
    # re-encode: strips metadata and guarantees a safe extension chosen by us, not the client
    name = f"{uuid.uuid4().hex}.webp"
    folder = Path(settings.upload_dir)
    folder.mkdir(parents=True, exist_ok=True)
    img.convert("RGBA").save(folder / name, "WEBP", quality=88)
    g = Garment(user_id=user.id, image=name, category=category, brand=brand, color=color, style=style)
    db.add(g)
    db.commit()
    return g


@router.patch("/{garment_id}", response_model=GarmentOut)
def update_garment(garment_id: int, data: GarmentUpdate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    g = _own(db, user, garment_id)
    for k, v in data.model_dump(exclude_unset=True).items():
        if v is not None:
            setattr(g, k, v)
    db.commit()
    return g


@router.delete("/{garment_id}", status_code=204)
def delete_garment(garment_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    g = _own(db, user, garment_id)
    (Path(settings.upload_dir) / g.image).unlink(missing_ok=True)
    db.delete(g)
    db.commit()
