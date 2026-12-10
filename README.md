# Outfit Oracle

A digital closet, an outfit composer, an event planner and an AI stylist, in the whimsigoth look of [arcanasacra.net](https://arcanasacra.net).

Rebuild of my final-year project (PHP + MySQL) with a modern stack: **FastAPI · SQLAlchemy · React · TypeScript · LLM (Gemini free tier or Claude)**.

## What it does
- **Closet:** upload photos of your clothes (several at once). The server **cuts out the background** automatically, and a vision model fills in category, colour and style.
- **Studio:** a collage canvas, like a moodboard. Drag pieces in from your closet, **move, resize, rotate and flip** them, reorder layers, and change the **background** (generated auras, starry night, old paper, velvet, or any colour). Export as PNG or save the look.
- **Oracle:** tell it the occasion and weather and it composes a look from *your* closet and lays it out on the canvas.
- **Looks:** your saved collages, editable at any time (layout, background and layers are stored, not just a flat image).
- **Planner:** a month calendar; drag a look onto a day.

## Decisions worth a look
- Background removal runs on the server with **U²-Net (small, Apache-2.0) via onnxruntime**: no paid API, no keys, ~1 s per photo on CPU. It falls back to the untouched photo if the model cannot run.
- The collage is stored as **structured JSON** (background + pieces with position, scale, rotation, flip, layer order), validated with Pydantic, plus a flattened WebP preview generated in the browser (react-konva / Konva).
- Backgrounds are generated in code (gradients and noise), so there are no third-party images to license.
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

Studio images: the current wardrobe (`tools/make_wardrobe_ai.py`), drawer (`tools/make_drawer_ai3.py`) and the twelve wooden-plaque icons (`tools/cut_icons.py`) are AI-generated images (Google Gemini, made by the project owner); earlier versions, kept in git history: the wardrobe is an AI-generated image (Google Gemini, made by the project owner, inspired by antique Italian pediment cabinets), cut out from its background with the door opening made transparent (`tools/make_wardrobe_ai.py`); the earlier version used *Armari de les 5 claus* (1686), photograph by Generalitat de Catalunya (via Wikimedia Commons, `tools/make_wardrobe.py ... catalan`); the drawer is an AI-generated image (Google Gemini, made by the project owner; top-down antique drawer on a wooden table), cut out from the table and lined with a wallpaper sample, *Papierbehangsel met ruitpatroon met Franse lelies en bloemetjes* (BK-2001-21, Rijksmuseum, CC0), toned to sepia. Scripts: `tools/make_wardrobe.py` and `tools/make_drawer_ai.py` (`tools/make_drawer.py` and `tools/flatten_drawer.py` build earlier versions from *Drawer (AM 648112)*, Australian Museum, CC BY 4.0).

Scattered trinkets (`frontend/public/trinkets/`, `tools/cut_trinkets_green.py`): a sheet of 18 photorealistic objects (crucifix, rosary, bones, horseshoe, keys, ...) generated with Google Gemini by the project owner on a chroma-key background, then cut out. Wooden drawer frame in Closet: the Studio drawer image cropped (`drawer-box.webp`), same Gemini origin.
Background removal model: U²-Net (Qin et al., Apache-2.0), small variant (`u2netp`) distributed by the rembg project.

Sample garments in the demo closet (`backend/demo_garments/`, southern gothic) are of two kinds. Five are museum photographs from The Metropolitan Museum of Art Open Access collection and the J. Paul Getty Museum (both CC0), via Wikimedia Commons: a gown, a corset, a mantle, a buckled boot and a pair of gloves. The other twelve were generated by the project owner with Gemini (a single sheet on chroma green, cut by `tools/cut_demo_garments.py`; see Gemini's terms for commercial use). Backgrounds are removed by the app itself. The exact files are listed in `backend/demo_garments/manifest.json`.
