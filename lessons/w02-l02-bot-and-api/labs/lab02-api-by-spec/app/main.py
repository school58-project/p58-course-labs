"""API крестиков-ноликов. Каркас сгенерировал агент — сверьте его со SPEC.md и доделайте."""
from fastapi import FastAPI, HTTPException

from . import game
from .schemas import JoinIn, MoveIn, RoomCreate
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
app = FastAPI(title="Крестики-нолики P58")
rooms: dict[int, dict] = {}
MARKS = ("X", "O")


def error(status: int, code: str, message: str) -> HTTPException:
    """Ошибка в формате спеки: {"detail": {"code": ..., "message": ...}}."""
    return HTTPException(status, detail={"code": code, "message": message})

@app.exception_handler(RequestValidationError)
def bad_request(request, exc):
    body = {"detail": {"code": "validation_error", "message": "Неверные данные запроса"}}
    return JSONResponse(status_code=422, content=body)

# TODO (задача 7*): ошибки валидации FastAPI (422) тоже должны быть в формате спеки.


def public(room_id: int) -> dict:
    r = rooms[room_id]
    return {"room_id": room_id, "players": r["players"], "board": r["board"], "turn": r["turn"],
            "status": r["status"], "winner": r["winner"]}


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/rooms",status_code=201)
def create_room(body: RoomCreate) -> dict:
    room_id = len(rooms)+1
    rooms[room_id] = {"players": [body.player], "board": "." * 9, "turn": None, "status": "waiting", "winner": None}
    return public(room_id)


@app.get("/rooms")
def list_rooms(status=None) -> list[dict]:
    if status not in (None, "waiting", "playing", "finished"):
        raise error(422, "validation_error", "Неверный статус")
    r = []
    for i in sorted(rooms):
        if status is None or rooms[i]["status"] == status:
            r.append(public(i))
    return r
      # TODO (задача 6)


@app.get("/rooms/{room_id}")
def get_room(room_id: int) -> dict:
    if room_id not in rooms:
        raise error(404, "room_not_found", "Комната не найдена")
    return public(room_id)


@app.post("/rooms/{room_id}/join")
def join(room_id: int, body: JoinIn) -> dict:
    if room_id not in rooms:
        raise error(404, "room_not_found", "Комната не найдена")
    r = rooms[room_id]
    if len(r["players"]) >= 2:
        raise error(409, "room_full", "Комната заполнена")
    if body.player in r["players"]:
        raise error(409, "name_taken", "Имя уже занято")
    r["players"].append(body.player)
    r["status"] = "playing"
    r["turn"] = r["players"][0]
    return public(room_id)


@app.post("/rooms/{room_id}/moves")
def move(room_id: int, body: MoveIn) -> dict:
    if room_id not in rooms:
        raise error(404, "room_not_found", "Комната не найдена")
    r = rooms[room_id]
    if body.player not in r["players"]:
        raise error(403, "not_a_player", "Вы не игрок этой комнаты")
    if r["status"] != "playing":
        raise error(409, "not_playing", "Партия не идёт")
    if body.player != r["turn"]:
        raise error(409, "not_your_turn", "Не ваш ход ")
    if r["board"][body.cell] != ".":
        raise error(409, "cell_taken", "Клетка занята")
    if body.player == r["players"][0]:
        mark = "X"
    else:
        mark = "O"
    r["board"] = game.place(r["board"], body.cell, mark)
    w = game.winner(r["board"])
    if w != None:
        r["status"] = "finished"
        r["winner"] = body.player
        r["turn"] = None
        return public(room_id)
    if game.is_draw(r["board"]):
        r["status"] = "finished"
        r["winner"] = None
        r["turn"] = None
        return public(room_id)
    if body.player == r["players"][0]:
        r["turn"] = r["players"][1]
    else:
        r["turn"] = r["players"][0]
    return public(room_id)
