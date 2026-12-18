"""Проверка initData Telegram Mini App.

Когда Telegram открывает Mini App, странице доступна строка Telegram.WebApp.initData, например:
    query_id=AAH...&user=%7B%22id%22%3A42%2C%22first_name%22%3A%22%D0%90%D0%BD%D1%8F%22%7D&auth_date=1760000000&hash=ab12...
Клиент пересылает её серверу, а сервер ОБЯЗАН проверить подпись: иначе кто угодно подставит чужой id.

Алгоритм (core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app):
1. data_check_string — все поля, кроме hash, в виде key=value, отсортированные по ключу, через "\\n";
2. secret_key = HMAC_SHA256(key="WebAppData", msg=bot_token);
3. hash должен совпасть с hex(HMAC_SHA256(key=secret_key, msg=data_check_string)).

Каркас написал агент; в нём ошибки. Задачи — в README.md.
"""
import hashlib
import hmac
import json  # noqa: F401
from dataclasses import dataclass
from urllib.parse import unquote
from fastapi import Depends, FastAPI, Header, HTTPException  # noqa: F401
from urllib.parse import unquote_plus

class InitDataError(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class WebAppUser:
    id: int
    first_name: str
    username: str | None = None
    language_code: str | None = None


def parse_init_data(raw: str) -> dict[str, str]:
    """Строка запроса → словарь. Значения декодированы. Повтор ключа или мусор — InitDataError("malformed")."""
    fields = {}
    for pair in raw.split("&"):
        if "=" not in pair:
            raise InitDataError("malformed")
        k, v = pair.split("=", 1)
        k = unquote_plus(k)
        v = unquote_plus(v)
        if k in fields:
            raise InitDataError("malformed")
        fields[k] = v
    return fields


def data_check_string(fields: dict[str, str]) -> str:
    l = []
    for k in sorted(fields):
        if k == "hash":
            continue
        l.append(f"{k}={fields[k]}")
    return "\n".join(l)


def secret_key(bot_token: str) -> bytes:
    return hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()


def compute_hash(fields: dict[str, str], bot_token: str) -> str:
    return hmac.new(secret_key(bot_token), data_check_string(fields).encode(), hashlib.sha256).hexdigest()


def sign(fields: dict[str, str], bot_token: str) -> str:
    """Подписать поля (так делает Telegram) — нужно для тестов и локальной отладки. Вернуть строку запроса с hash."""
    d = {}
    for k in fields:
        if k != "hash":
            d[k] = fields[k]
    h = compute_hash(d, bot_token)
    d["hash"] = h
    p = []
    for k in d:
        p.append(k + "=" + d[k])
    return "&".join(p)


def verify(raw: str, bot_token: str) -> bool:
    try:
        fields = parse_init_data(raw)
    except InitDataError:
        return False
    if "hash" not in fields:
        return False
    return hmac.compare_digest(fields["hash"], compute_hash(fields, bot_token))


def validate(raw: str, bot_token: str, now: int, max_age: int = 86400) -> WebAppUser:
    """Проверить подпись и свежесть, вернуть пользователя. Ошибки: bad_hash, expired, no_user."""
    if not verify(raw, bot_token):
        raise InitDataError("bad_hash")
    f = parse_init_data(raw)
    if "auth_date" not in f:
        raise InitDataError("expired")
    a = int(f["auth_date"])
    if now - a > max_age:
        raise InitDataError("expired")
    if a > now:
        raise InitDataError("expired")
    if "user" not in f:
        raise InitDataError("no_user")
    try:
        d = json.loads(f["user"])
    except ValueError:
        raise InitDataError("no_user")
    if "id" not in d or "first_name" not in d:
        raise InitDataError("no_user")
    return WebAppUser(
        id=d["id"],
        first_name=d["first_name"],
        username=d.get("username"),
        language_code=d.get("language_code"),
    )
 


# ---- задача 7*: FastAPI ----
BOT_TOKEN = "123456:TEST-TOKEN-for-lab03"
CLOCK = {"now": 1_760_000_000}       # в тестах время подменяется; в проде — int(time.time())
app = FastAPI()


def current_user(authorization: str | None = Header(default=None)) -> WebAppUser:
    if authorization is None or not authorization.startswith("tma "):
        raise HTTPException(401, detail={"code": "no_init_data", "message": "Нет initData"})
    try:
        return validate(authorization[4:], BOT_TOKEN, CLOCK["now"])
    except InitDataError as e:
        raise HTTPException(401, detail={"code": e.code, "message": "Ошибка initData"})


@app.get("/me")
def me(user: WebAppUser = Depends(current_user)) -> dict:
    return {"id": user.id, "first_name": user.first_name, "username": user.username}
