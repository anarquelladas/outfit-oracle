from datetime import date

from pydantic import BaseModel, ConfigDict, Field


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


class OutfitIn(BaseModel):
    name: str = Field(default="", max_length=100)
    note: str = ""
    garment_ids: list[int] = Field(default_factory=list, max_length=20)


class OutfitOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    note: str
    garments: list[GarmentOut]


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
