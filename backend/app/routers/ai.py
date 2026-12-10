"""IA con Claude: etiquetar una prenda desde su foto y sugerir un outfit del armario."""
import base64
import json
import re
from pathlib import Path

from anthropic import Anthropic, AnthropicError
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..deps import current_user
from ..models import Garment, User
from ..schemas import GarmentOut, SuggestIn, SuggestOut

router = APIRouter(prefix="/api/ai", tags=["ai"])


def _client() -> Anthropic:
    if not settings.anthropic_api_key:
        raise HTTPException(503, "AI is not configured (missing ANTHROPIC_API_KEY)")
    return Anthropic(api_key=settings.anthropic_api_key)


def _ask(content: list[dict], system: str) -> dict:
    try:
        msg = _client().messages.create(
            model=settings.ai_model, max_tokens=600, system=system,
            messages=[{"role": "user", "content": content}],
        )
    except AnthropicError as e:
        raise HTTPException(502, f"AI request failed: {e.__class__.__name__}")
    text = "".join(b.text for b in msg.content if b.type == "text")
    m = re.search(r"\{.*\}", text, re.S)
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
        [
            {"type": "image", "source": {"type": "base64", "media_type": "image/webp", "data": data}},
            {"type": "text", "text": "Describe this garment."},
        ],
        'You label clothes. Answer ONLY with JSON: {"category": one of top|bottom|dress|outerwear|shoes|accessory, '
        '"color": main colour in one word, "style": two or three words}.',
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
        [{"type": "text", "text": f"Occasion: {data.occasion}\nWeather: {data.weather or 'unknown'}\nCloset: {json.dumps(closet)}"}],
        'You are a stylist. Pick a coherent outfit using ONLY ids from the closet. Answer ONLY with JSON: '
        '{"garment_ids": [ids], "reasoning": "one or two sentences"}.',
    )
    valid = {g.id for g in items}
    ids = [i for i in out.get("garment_ids", []) if isinstance(i, int) and i in valid]
    if not ids:
        raise HTTPException(502, "AI did not pick any valid garment")
    return SuggestOut(garment_ids=ids, reasoning=str(out.get("reasoning", ""))[:500])
