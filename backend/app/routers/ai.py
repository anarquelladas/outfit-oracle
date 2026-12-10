"""IA (Gemini o Claude): etiquetar una prenda desde su foto y sugerir un outfit del armario."""
import base64
import json
import re
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import llm
from ..config import settings
from ..db import get_db
from ..deps import current_user
from ..models import Garment, User
from ..schemas import GarmentOut, SuggestIn, SuggestOut

router = APIRouter(prefix="/api/ai", tags=["ai"])


def _ask(system: str, text: str, image_b64: str | None = None) -> dict:
    raw = llm.complete(system, text, image_b64)
    m = re.search(r"{.*}", raw, re.S)
    try:
        return json.loads(m.group(0)) if m else {}
    except json.JSONDecodeError:
        raise HTTPException(502, "AI returned an unreadable answer")


@router.post("/garments/{garment_id}/tag", response_model=GarmentOut)
def tag_garment(garment_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    g = db.get(Garment, garment_id)
    if not g or g.user_id != user.id:
        raise HTTPException(404, "Garment not found")
    data = base64.standard_b64encode((Path(settings.upload_dir) / g.image).read_bytes()).decode()
    out = _ask(
        'You label clothes. Answer ONLY with JSON: {"category": one of top|bottom|dress|outerwear|shoes|accessory, '
        '"color": main colour in one word, "style": two or three words}.',
        'Describe this garment.',
        data,
    )
    g.category = str(out.get("category", g.category))[:50]
    g.color = str(out.get("color", g.color))[:50]
    g.style = str(out.get("style", g.style))[:100]
    db.commit()
    return g


@router.post("/suggest", response_model=SuggestOut)
def suggest(data: SuggestIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    items = db.scalars(select(Garment).where(Garment.user_id == user.id)).all()
    if len(items) < 2:
        raise HTTPException(422, "Add at least two garments first")
    closet = [{"id": g.id, "category": g.category, "color": g.color, "style": g.style, "brand": g.brand} for g in items]
    out = _ask(
        'You are a stylist. Pick a coherent outfit using ONLY ids from the closet. Answer ONLY with JSON: '
        '{"garment_ids": [ids], "reasoning": "one or two sentences"}.',
        f"Occasion: {data.occasion}\nWeather: {data.weather or 'unknown'}\nCloset: {json.dumps(closet)}",
    )
    valid = {g.id for g in items}
    ids = [i for i in out.get("garment_ids", []) if isinstance(i, int) and i in valid]
    if not ids:
        raise HTTPException(502, "AI did not pick any valid garment")
    return SuggestOut(garment_ids=ids, reasoning=str(out.get("reasoning", ""))[:500])
