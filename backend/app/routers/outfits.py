from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import current_user
from ..models import Event, Garment, Outfit, User
from ..schemas import EventIn, EventOut, OutfitIn, OutfitOut

router = APIRouter(prefix="/api", tags=["outfits"])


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


@router.get("/outfits", response_model=list[OutfitOut])
def list_outfits(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Outfit).where(Outfit.user_id == user.id).order_by(Outfit.id.desc())).all()


@router.post("/outfits", response_model=OutfitOut, status_code=201)
def create_outfit(data: OutfitIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    o = Outfit(user_id=user.id, name=data.name, note=data.note, garments=_garments(db, user, data.garment_ids))
    db.add(o)
    db.commit()
    return o


@router.put("/outfits/{outfit_id}", response_model=OutfitOut)
def update_outfit(outfit_id: int, data: OutfitIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    o = _outfit(db, user, outfit_id)
    o.name, o.note, o.garments = data.name, data.note, _garments(db, user, data.garment_ids)
    db.commit()
    return o


@router.delete("/outfits/{outfit_id}", status_code=204)
def delete_outfit(outfit_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.delete(_outfit(db, user, outfit_id))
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
