from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import Field

from app.schemas.records import Schema, Surface, text

Password = Annotated[str, Field(min_length=8, max_length=200)]


class SetupIn(Schema):
    name: text(100)
    password: Password


class PasswordIn(Schema):
    password: Annotated[str, Field(min_length=1, max_length=200)]


class AuthStatus(Schema):
    configured: bool
    authenticated: bool


class PlayerIn(Schema):
    name: text(100)
    date_of_birth: date | None = None
    dominant_hand: Literal["right", "left"] | None = None
    backhand: Literal["one_handed", "two_handed"] | None = None
    level: text(100) | None = None
    preferred_surface: Surface | None = None


class PlayerOut(PlayerIn):
    id: int
    created_at: datetime
