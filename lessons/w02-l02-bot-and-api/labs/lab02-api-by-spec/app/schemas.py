"""Модели запросов."""
from pydantic import BaseModel, Field

class RoomCreate(BaseModel):
    player: str = Field(
        min_length=1,
        max_length=20,
        pattern=r"^\S(?:.*\S)?$")

class JoinIn(BaseModel):
    player: str = Field(
        min_length=1,
        max_length=20,
        pattern=r"^\S(?:.*\S)?$")

class MoveIn(BaseModel):
    player: str
    cell: int
