import io
import json
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..deps import current_user
from ..models import Event, Garment, Outfit, User
from ..schemas import EventIn, EventOut, OutfitIn, OutfitOut

router = APIRouter(prefix="/api", tags=["outfits"])
MAX_PREVIEW = 6 * 1024 * 1024


def _garments(db: Session, user: User, ids: list[int]) -> list[Garment]:
    found = db.scalars(select(Garment).where(Garment.id.in_(ids), Garment.user_id == user.id)).all() if ids else []
    if len(found) != len(set(ids)):
        raise HTTPException(422, "Some garments do not exist or are not yours")
    return list(found)


def _outfit(db: Session, user: User, outfit_id: int) -> Outfit:
    o = db.get(Outfit, outfit_id)
    if not o or o.user_id != user.id:
        raise HTTPException(404, "Outfit not found")
    return o


def _apply(db: Session, user: User, o: Outfit, data: OutfitIn) -> None:
    o.name, o.note = data.name, data.note
    o.tags = ",".join(t.strip()[:30] for t in data.tags if t.strip())
    o.layout = data.layout.model_dump_json(by_alias=False)
    o.garments = _garments(db, user, [i.garment_id for i in data.layout.items])


@router.get("/outfits", response_model=list[OutfitOut])
def list_outfits(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Outfit).where(Outfit.user_id == user.id).order_by(Outfit.id.desc())).all()


@router.get("/outfits/{outfit_id}", response_model=OutfitOut)
def get_outfit(outfit_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return _outfit(db, user, outfit_id)


@router.post("/outfits", response_model=OutfitOut, status_code=201)
def create_outfit(data: OutfitIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    o = Outfit(user_id=user.id)
    _apply(db, user, o, data)
    db.add(o)
    db.commit()
    return o


@router.put("/outfits/{outfit_id}", response_model=OutfitOut)
def update_outfit(outfit_id: int, data: OutfitIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    o = _outfit(db, user, outfit_id)
    _apply(db, user, o, data)
    db.commit()
    return o


@router.post("/outfits/{outfit_id}/preview", response_model=OutfitOut)
async def upload_preview(outfit_id: int, file: UploadFile = File(...), user: User = Depends(current_user), db: Session = Depends(get_db)):
    """La imagen aplanada del collage (la genera el navegador). Se re-codifica a WebP en el servidor."""
    o = _outfit(db, user, outfit_id)
    raw = await file.read(MAX_PREVIEW + 1)
    if len(raw) > MAX_PREVIEW:
        raise HTTPException(413, "Image too large")
    try:
        img = Image.open(io.BytesIO(raw))
        img.load()
    except (UnidentifiedImageError, OSError):
        raise HTTPException(400, "File is not a valid image")
    img.thumbnail((1200, 1200))
    name = f"outfit-{uuid.uuid4().hex}.webp"
    folder = Path(settings.upload_dir)
    folder.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(folder / name, "WEBP", quality=88)
    if o.preview:
        (folder / o.preview).unlink(missing_ok=True)
    o.preview = name
    db.commit()
    return o


@router.delete("/outfits/{outfit_id}", status_code=204)
def delete_outfit(outfit_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    o = _outfit(db, user, outfit_id)
    if o.preview:
        (Path(settings.upload_dir) / o.preview).unlink(missing_ok=True)
    db.delete(o)
    db.commit()


@router.get("/events", response_model=list[EventOut])
def list_events(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Event).where(Event.user_id == user.id).order_by(Event.day)).all()


@router.post("/events", response_model=EventOut, status_code=201)
def create_event(data: EventIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if data.outfit_id is not None:
        _outfit(db, user, data.outfit_id)
    e = Event(user_id=user.id, title=data.title, day=data.day, outfit_id=data.outfit_id)
    db.add(e)
    db.commit()
    return e


@router.delete("/events/{event_id}", status_code=204)
def delete_event(event_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    e = db.get(Event, event_id)
    if not e or e.user_id != user.id:
        raise HTTPException(404, "Event not found")
    db.delete(e)
    db.commit()
