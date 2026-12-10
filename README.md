# Outfit Oracle

A digital closet, an outfit composer, an event planner and an AI stylist, in the whimsigoth look of [arcanasacra.net](https://arcanasacra.net).

Rebuild of my final-year project (PHP + MySQL) with a modern stack: **FastAPI · SQLAlchemy · React · TypeScript · LLM (Gemini free tier or Claude)**.

## What it does
- **Closet:** upload a photo of a garment; a vision model looks at it and fills in category, colour and style.
- **Outfits:** compose looks by picking pieces, or tell the oracle the occasion and weather and it suggests one from *your* closet.
- **Planner:** attach outfits to events on a calendar.

## Decisions worth a look
- Passwords hashed with bcrypt, JWT auth, every query scoped to the owner (users can't touch each other's data; covered by tests).
- Uploaded images are decoded and re-encoded to WebP on the server: no client-chosen filenames or extensions, metadata stripped, 8 MB cap.
- The AI only gets ids from the user's own closet and its answer is validated: invented ids are discarded.
- The AI layer is a swappable provider (`app/llm.py`): Gemini (free tier, the default if `GEMINI_API_KEY` is set) or Claude (`ANTHROPIC_API_KEY`, pay-per-use). With neither key the app still works and AI endpoints answer `503`.
- Privacy note: garment photos are sent to the chosen AI provider; free tiers may use inputs to improve their models, so do not upload private photos to a demo.
- No API keys in the repo; secrets live in `.env`, which is git-ignored.
- Abuse protection for a public demo: `DEMO_MODE=true` enables one-click guest accounts, and every user has a daily AI call limit (guests get fewer), so a shared free-tier key can't be drained.

## Run it
```bash
# backend
cd backend
python -m venv .venv && .venv/Scripts/activate   # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env        # add SECRET_KEY and, optionally, a free GEMINI_API_KEY
uvicorn app.main:app --reload     # http://localhost:8000/docs
pytest -q

# frontend
cd frontend && npm install && npm run dev    # http://localhost:5173
```

## Roadmap
Alembic migrations · Postgres · demo deployment with sample data · social features (follow, likes) from the original.

Font: Billa Mount. Part of my portfolio.

## Deploy (free tier)
- **API → Render:** use the blueprint in `render.yaml` (New → Blueprint → this repo). Set `GEMINI_API_KEY` and `CORS_ORIGINS` (the frontend URL) when asked. The free tier sleeps when idle and has no persistent disk, which is fine for a guest demo.
- **Frontend → Cloudflare Pages:** root `frontend`, build `npm run build`, output `dist`, `NODE_VERSION=22`, and the variable `VITE_API_URL` = the Render URL (no trailing slash).

## Credits
Sample garments in the demo closet (`backend/demo_garments/`) are photographs from The Metropolitan Museum of Art's Open Access collection (CC0), via Wikimedia Commons; the exact files are listed in `backend/demo_garments/manifest.json`.
