from unittest.mock import patch

from .conftest import make_user, png


def upload(client, h, **form):
    form.setdefault("cutout", "false")  # el recorte tarda: solo se prueba en su propio test
    return client.post("/api/garments", headers=h, files={"file": ("a.png", png(), "image/png")}, data=form)


def test_register_login_and_duplicates(client):
    h = make_user(client)
    assert client.get("/api/auth/me", headers=h).json()["username"] == "ann"
    dup = client.post("/api/auth/register", json={"username": "ann", "email": "o@x.io", "password": "secret-pass"})
    assert dup.status_code == 409
    assert client.post("/api/auth/login", data={"username": "ann", "password": "nope"}).status_code == 401


def test_weak_password_and_no_token(client):
    r = client.post("/api/auth/register", json={"username": "bob", "email": "b@x.io", "password": "short"})
    assert r.status_code == 422
    assert client.get("/api/garments").status_code == 401


def test_garment_upload_filter_and_isolation(client):
    a, b = make_user(client, "ann"), make_user(client, "bob")
    g = upload(client, a, category="top", brand="Zara").json()
    assert g["image"].endswith(".webp")
    assert len(client.get("/api/garments?category=top", headers=a).json()) == 1
    assert client.get("/api/garments", headers=b).json() == []
    assert client.delete(f"/api/garments/{g['id']}", headers=b).status_code == 404
    assert client.delete(f"/api/garments/{g['id']}", headers=a).status_code == 204


def test_rejects_non_image(client):
    h = make_user(client)
    r = client.post("/api/garments", headers=h, files={"file": ("a.png", b"not an image", "image/png")})
    assert r.status_code == 400


def layout(*ids):
    return {"background": {"kind": "color", "value": "#222222"}, "items": [{"garment_id": i, "x": 10 * i, "y": 20, "scale": 1.5, "rotation": 12} for i in ids]}


def test_outfit_collage_and_event_flow(client):
    a, b = make_user(client, "ann"), make_user(client, "bob")
    g1, g2 = (upload(client, a, category=c).json()["id"] for c in ("top", "shoes"))
    o = client.post("/api/outfits", headers=a, json={"name": "Night", "tags": ["goth", "party"], "layout": layout(g1, g2)})
    assert o.status_code == 201
    body = o.json()
    assert len(body["garments"]) == 2 and body["tags"] == ["goth", "party"]
    assert body["layout"]["items"][1]["rotation"] == 12 and body["layout"]["background"]["value"] == "#222222"
    # editar: quitar una prenda y cambiar el fondo
    edited = client.put(f"/api/outfits/{body['id']}", headers=a, json={"name": "Night", "layout": {**layout(g1), "background": {"kind": "preset", "value": "aura-rose"}}})
    assert len(edited.json()["garments"]) == 1 and edited.json()["layout"]["background"]["kind"] == "preset"
    # la imagen aplanada
    prev = client.post(f"/api/outfits/{body['id']}/preview", headers=a, files={"file": ("p.png", png(), "image/png")})
    assert prev.json()["preview"].endswith(".webp")
    assert client.post(f"/api/outfits/{body['id']}/preview", headers=b, files={"file": ("p.png", png(), "image/png")}).status_code == 404
    foreign = client.post("/api/outfits", headers=b, json={"layout": layout(g1)})
    assert foreign.status_code == 422
    assert client.post("/api/outfits", headers=a, json={"layout": {"items": [{"garment_id": g1, "x": 0, "y": 0, "scale": -3}]}}).status_code == 422
    ev = client.post("/api/events", headers=a, json={"title": "Dinner", "day": "2026-12-24", "outfit_id": body["id"]})
    assert ev.status_code == 201
    assert client.post("/api/events", headers=b, json={"title": "x", "day": "2026-12-24", "outfit_id": body["id"]}).status_code == 404


def test_background_removal_makes_the_background_transparent(client):
    import io
    from PIL import Image, ImageDraw

    im = Image.new("RGB", (300, 300), "white")
    ImageDraw.Draw(im).ellipse([70, 50, 230, 250], fill=(150, 20, 40))
    buf = io.BytesIO()
    im.save(buf, "PNG")
    a = make_user(client)
    g = client.post("/api/garments", headers=a, files={"file": ("a.png", buf.getvalue(), "image/png")}).json()
    from app.config import settings

    out = Image.open(f"{settings.upload_dir}/{g['image']}")
    assert out.mode == "RGBA" and out.getpixel((2, 2))[3] < 60 and out.getpixel((out.width // 2, out.height // 2))[3] > 200
    assert out.width < 300 and out.height < 300  # recortada al contenido


def test_ai_suggest_filters_invented_ids(client):
    a = make_user(client)
    ids = [upload(client, a, category="top").json()["id"] for _ in range(2)]
    with patch("app.routers.ai._ask", return_value={"garment_ids": [ids[0], 9999], "reasoning": "ok"}):
        r = client.post("/api/ai/suggest", headers=a, json={"occasion": "dinner"})
    assert r.json()["garment_ids"] == [ids[0]]


def test_ai_tag_updates_garment(client):
    a = make_user(client)
    gid = upload(client, a).json()["id"]
    with patch("app.routers.ai._ask", return_value={"category": "top", "color": "red", "style": "casual tee"}):
        r = client.post(f"/api/ai/garments/{gid}/tag", headers=a)
    assert r.json()["color"] == "red"


def test_llm_gemini_request_shape_and_parsing(monkeypatch):
    from app import llm
    from app.config import settings

    monkeypatch.setattr(settings, "gemini_api_key", "k")
    monkeypatch.setattr(settings, "ai_provider", "gemini")
    seen = {}

    class R:
        def raise_for_status(self): pass
        def json(self): return {"candidates": [{"content": {"parts": [{"text": '{"a": 1}'}]}}]}

    def fake_post(url, json, headers, timeout):
        seen.update(url=url, body=json, key=headers["x-goog-api-key"])
        return R()

    monkeypatch.setattr(llm.httpx, "post", fake_post)
    assert llm.complete("sys", "hi", "QUJD") == '{"a": 1}'
    assert seen["key"] == "k" and seen["url"].endswith(":generateContent")
    assert seen["body"]["contents"][0]["parts"][0]["inlineData"]["data"] == "QUJD"


def test_llm_not_configured_is_503(client, monkeypatch):
    from app.config import settings

    monkeypatch.setattr(settings, "gemini_api_key", "")
    monkeypatch.setattr(settings, "anthropic_api_key", "")
    a = make_user(client)
    for _ in range(2):
        upload(client, a, category="top")
    assert client.post("/api/ai/suggest", headers=a, json={"occasion": "dinner"}).status_code == 503


def test_ai_daily_limit(client, monkeypatch):
    from app.config import settings

    monkeypatch.setattr(settings, "ai_daily_limit", 2)
    a = make_user(client)
    for _ in range(2):
        upload(client, a, category="top")
    with patch("app.routers.ai._ask", return_value={"garment_ids": [1], "reasoning": "ok"}):
        codes = [client.post("/api/ai/suggest", headers=a, json={"occasion": "dinner"}).status_code for _ in range(3)]
    assert codes == [200, 200, 429]


def test_demo_account_only_when_enabled(client, monkeypatch):
    from app.config import settings

    monkeypatch.setattr(settings, "demo_mode", False)
    assert client.post("/api/auth/demo").status_code == 404
    monkeypatch.setattr(settings, "demo_mode", True)
    tok = client.post("/api/auth/demo").json()["access_token"]
    h = {"Authorization": f"Bearer {tok}"}
    assert client.get("/api/auth/me", headers=h).json()["username"].startswith("guest-")
    monkeypatch.setattr(settings, "demo_ai_daily_limit", 0)
    assert client.post("/api/ai/suggest", headers=h, json={"occasion": "dinner"}).status_code == 429


def test_demo_account_starts_with_a_sample_closet(client, monkeypatch):
    from app.config import settings

    monkeypatch.setattr(settings, "demo_mode", True)
    tok = client.post("/api/auth/demo").json()["access_token"]
    items = client.get("/api/garments", headers={"Authorization": f"Bearer {tok}"}).json()
    assert len(items) == 17 and {g["category"] for g in items} >= {"dress", "top", "bottom", "outerwear", "shoes", "accessory"}
