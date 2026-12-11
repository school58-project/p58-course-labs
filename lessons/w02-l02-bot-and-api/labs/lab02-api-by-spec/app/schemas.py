"""Модели запросов. TODO (задачи 2 и 4): добавьте ограничения из SPEC.md через Field(...)."""
from pydantic import BaseModel, Field


class RoomCreate(BaseModel):
    player: str = Field(min_length=1, max_length=20, pattern=r"^\S(.*\S)?$")


class JoinIn(BaseModel):
    player: str = Field(min_length=1, max_length=20, pattern=r"^\S(.*\S)?$")


class MoveIn(BaseModel):
    player: str = Field(min_length=1, max_length=20, pattern=r"^\S(.*\S)?$")
    cell: int = Field(ge=0, le=8, strict=True)
