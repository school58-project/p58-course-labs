
"""Модели запросов."""
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


PlayerName = Annotated[
    str,
    StringConstraints(
        min_length=1,
        max_length=20,
        pattern=r"^\S(.*\S)?$"
    )
]


class RoomCreate(BaseModel):
    player: PlayerName


class JoinIn(BaseModel):
    player: PlayerName


class MoveIn(BaseModel):
    player: PlayerName
    cell: int = Field(ge=0, le=8)
