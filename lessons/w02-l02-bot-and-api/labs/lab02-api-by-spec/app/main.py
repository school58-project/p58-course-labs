

"""API крестиков-ноликов."""
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from . import game
from .schemas import JoinIn, MoveIn, RoomCreate

app = FastAPI(title="Крестики-нолики P58")
rooms: dict[int, dict] = {}
MARKS = ("X", "O")


def error(status: int, code: str, message: str) -> HTTPException:
    return HTTPException(status, detail={"code": code, "message": message})


# ЗАДАНИЕ 7: единый формат ошибок валидации
@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "detail": {
                "code": "validation_error",
                "message": "Некорректные данные запроса"
            }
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
    room_id = max(rooms.keys(), default=0) + 1
    rooms[room_id] = {
        "players": [body.player],
        "board": "." * 9,
        "turn": None,
        "status": "waiting",
        "winner": None
    }
    return public(room_id)


# ЗАДАНИЕ 6: список комнат и фильтр по статусу
@app.get("/rooms")
def list_rooms(status: str | None = None) -> list[dict]:
    if status is not None and status not in ("waiting", "playing", "finished"):
        raise error(422, "validation_error", "Некорректный статус комнаты")

    result = []

    for room_id in sorted(rooms):
        if status is None or rooms[room_id]["status"] == status:
            result.append(public(room_id))

    return result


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

    if len(r["players"]) == 2:
        raise error(409, "room_full", "Комната уже заполнена")

    if body.player in r["players"]:
        raise error(409, "name_taken", "Это имя уже занято")

    r["players"].append(body.player)
    r["status"] = "playing"
    r["turn"] = r["players"][0]

    return public(room_id)


@app.post("/rooms/{room_id}/moves")
def move(room_id: int, body: MoveIn) -> dict:
    if body.cell < 0 or body.cell > 8:
        raise error(422, "validation_error", "Номер клетки должен быть от 0 до 8")
    if room_id not in rooms:
        raise error(404, "room_not_found", "Комната не найдена")

    r = rooms[room_id]

    if body.player not in r["players"]:
        raise error(403, "not_a_player", "Игрок не состоит в комнате")

    if r["status"] != "playing":
        raise error(409, "not_playing", "Игра сейчас не идёт")

    if r["turn"] != body.player:
        raise error(409, "not_your_turn", f"Сейчас ходит {r['turn']}")

    if r["board"][body.cell] != ".":
        raise error(409, "cell_taken", "Эта клетка уже занята")

    player_index = r["players"].index(body.player)
    mark = MARKS[player_index]

    r["board"] = game.place(r["board"], body.cell, mark)

    winning_mark = game.winner(r["board"])

    if winning_mark is not None:
        r["status"] = "finished"
        r["winner"] = r["players"][player_index]
        r["turn"] = None

    elif game.is_draw(r["board"]):
        r["status"] = "finished"
        r["winner"] = None
        r["turn"] = None

    else:
        r["turn"] = r["players"][1 - player_index]

    return public(room_id)
