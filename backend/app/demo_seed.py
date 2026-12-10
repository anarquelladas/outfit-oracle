"""Armario de ejemplo para las cuentas demo: piezas del Met (CC0), listadas en demo_garments/manifest.json."""
import json
import shutil
import uuid
from pathlib import Path

from sqlalchemy.orm import Session

from .config import settings
from .models import Garment

SEED_DIR = Path(__file__).resolve().parent.parent / "demo_garments"


def seed_closet(db: Session, user_id: int) -> None:
    manifest = SEED_DIR / "manifest.json"
    if not manifest.exists():
        return
    folder = Path(settings.upload_dir)
    folder.mkdir(parents=True, exist_ok=True)
    for item in json.loads(manifest.read_text(encoding="utf8")):
        name = f"{uuid.uuid4().hex}.webp"
        shutil.copy(SEED_DIR / item["file"], folder / name)
        db.add(Garment(user_id=user_id, image=name, category=item["category"], color=item["color"], style=item["style"]))
    db.commit()
