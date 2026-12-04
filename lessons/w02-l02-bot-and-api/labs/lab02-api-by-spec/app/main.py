"""API крестиков-ноликов. Каркас сгенерировал агент — сверьте его со SPEC.md и доделайте."""
from fastapi import FastAPI, HTTPException

from . import game
from .schemas import JoinIn, MoveIn, RoomCreate

app = FastAPI(title="Крестики-нолики P58")
rooms: dict[int, dict] = {}
MARKS = ("X", "O")


def error(status: int, code: str, message: str) -> HTTPException:
    """Ошибка в формате спеки: {"detail": {"code": ..., "message": ...}}."""
    return HTTPException(status, detail={"code": code, "message": message})



# TODO (задача 7*): ошибки валидации FastAPI (422) тоже должны быть в формате спеки.


def public(room_id: int) -> dict:
    if room_id in rooms:
    	r = rooms[room_id]
    else:
        raise error(status=404,code='room_not_found',message='нету')
    for name in r["players"]:
        if len(name) != 0:
            #print(name[0])
            if name[0] == ' ' or name[len(name)-1] == ' ':
                a=True
            else:
                a=False
        if len(name) > 20 or name=='' or a:
            r["players"].remove(name)
            raise error(status=422,code='invalid_name',message='недопустимое имя')
    return {"room_id": room_id, "players": r["players"], "board": r["board"], "turn": r["turn"],
            "status": r["status"], "winner": r["winner"]}


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/rooms",status_code=201)
def create_room(body: RoomCreate) -> dict:
    room_id = len(rooms) + 1
    rooms[room_id] = {"players": [body.player], "board": "." * 9, "turn": None, "status": "waiting", "winner": None}
    return public(room_id)


@app.get("/rooms")
def list_rooms() -> list[dict]:
    return []   # TODO (задача 6)


@app.get("/rooms/{room_id}")
def get_room(room_id: int) -> dict:
    a = public(room_id)
    print(a)
    return public(room_id)


@app.post("/rooms/{room_id}/join")
def join(room_id: int, body: JoinIn) -> dict:
    public(room_id)
    r = rooms[room_id]
    if len(r["players"]) == 2:
         raise error(status=409,code='room_full',message='Комната заполнена')
    if body.player not in r["players"]:
        r["players"].append(body.player)
    else:
        raise error(status=409,code='name_taken',message='Такое имя уже есть')
    r["status"] = "playing"
#    print(rooms[room_id]["players"])
    r["turn"] = r["players"][0]
    result = public(room_id)
    result["status_code"] = 200
    return result


@app.post("/rooms/{room_id}/moves")
def move(room_id: int, body: MoveIn) -> dict:
    r = rooms[room_id]
    mark = MARKS[r["players"].index(body.player)]
    r["board"] = game.place(r["board"], body.cell, mark)
    # TODO (задачи 4 и 5): проверки из спеки, смена хода, победа и ничья
    return public(room_id)
