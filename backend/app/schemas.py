import json
from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator


class RegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r"^[\w.-]+$")
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8, max_length=72)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    email: str


class GarmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    image: str
    category: str
    brand: str
    color: str
    style: str


class GarmentUpdate(BaseModel):
    category: str | None = Field(default=None, max_length=50)
    brand: str | None = Field(default=None, max_length=100)
    color: str | None = Field(default=None, max_length=50)
    style: str | None = Field(default=None, max_length=100)


class LayoutItem(BaseModel):
    garment_id: int
    x: float
    y: float
    scale: float = Field(default=1, gt=0, le=20)
    rotation: float = 0
    flip_x: bool = False


class Background(BaseModel):
    kind: str = Field(default="color", pattern=r"^(color|preset)$")
    value: str = Field(default="#171511", max_length=60)


class Layout(BaseModel):
    background: Background = Background()
    items: list[LayoutItem] = Field(default_factory=list, max_length=40)  # el orden es el de capas: el ultimo queda encima


class OutfitIn(BaseModel):
    name: str = Field(default="", max_length=100)
    note: str = ""
    tags: list[str] = Field(default_factory=list, max_length=10)
    layout: Layout = Layout()


class OutfitOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    note: str
    tags: list[str]
    layout: Layout
    preview: str
    garments: list[GarmentOut]

    @field_validator("tags", mode="before")
    @classmethod
    def _split_tags(cls, v):
        return [t for t in v.split(",") if t] if isinstance(v, str) else v

    @field_validator("layout", mode="before")
    @classmethod
    def _parse_layout(cls, v):
        return json.loads(v or "{}") if isinstance(v, str) else v


class EventIn(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    day: date
    outfit_id: int | None = None


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    day: date
    outfit_id: int | None


class SuggestIn(BaseModel):
    occasion: str = Field(min_length=2, max_length=200)
    weather: str = Field(default="", max_length=100)


class SuggestOut(BaseModel):
    garment_ids: list[int]
    reasoning: str
