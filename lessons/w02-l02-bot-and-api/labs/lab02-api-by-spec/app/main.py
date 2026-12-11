
"""API крестиков-ноликов. Каркас сгенерировал агент — сверьте его со SPEC.md и доделайте."""

from fastapi import FastAPI, HTTPException

from . import game
from .schemas import JoinIn, MoveIn, RoomCreate

app = FastAPI(title="Крестики-нолики P58")

rooms: dict[int, dict] = {}
MARKS = ("X", "O")


def error(status: int, code: str, message: str) -> HTTPException:
    """Ошибка в формате спеки."""
    return HTTPException(
        status,
        detail={
            "code": code,
            "message": message
        }
    )


def public(room_id: int) -> dict:
    r = rooms[room_id]
    return {
        "room_id": room_id,
        "players": r["players"],
        "board": r["board"],
        "turn": r["turn"],
        "status": r["status"],
        "winner": r["winner"]
    }


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/rooms", status_code=201)
def create_room(body: RoomCreate) -> dict:
    room_id = len(rooms) + 1

    rooms[room_id] = {
        "players": [body.player],
        "board": "." * 9,
        "turn": None,
        "status": "waiting",
        "winner": None
    }

    return public(room_id)


@app.get("/rooms")
def list_rooms() -> list[dict]:
    return []  # TODO: задача 6


@app.get("/rooms/{room_id}")
def get_room(room_id: int) -> dict:
    if room_id not in rooms:
        raise error(404, "room_not_found", "комната не найдена")

    return public(room_id)


@app.post("/rooms/{room_id}/join")
def join(room_id: int, body: JoinIn) -> dict:
    if room_id not in rooms:
        raise error(404, "room_not_found", "комната не найдена")

    r = rooms[room_id]
    if len(r["players"]) >= 2:
        raise error(409, "room_full", "комната заполнена")
    if body.player in r["players"]:
        raise error(409, "name_taken", "имя занято")
    r["players"].append(body.player)
    r["status"] = "playing"
    r["turn"] = r["players"][0]

    return public(room_id)


@app.post("/rooms/{room_id}/moves")
def move(room_id: int, body: MoveIn) -> dict:
    if room_id not in rooms:
        raise error(404, "room_not_found", "комната не найденв")
    
    r = rooms[room_id]
    if body.player not in r["players"]:
        raise error(403, "not_a_player", "игрок не в комнате")
    if r["status"] != "playing":
        raise error(409, "not_playing", "игрок не играет")
    if r["board"][body.cell] != ".":
        raise error(409, "cell_taken", "клетка занята")
    mark = MARKS[r["players"].index(body.player)] #
    r["board"] = game.place(r["board"], body.cell, mark) #
    next_player = r["players"][1 - r["players"].index(body.player)]
    r["turn"] = next_player
    return public(room_id)



