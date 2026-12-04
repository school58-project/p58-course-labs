
import re  # noqa: F401

BRANCH_TYPES = ("feature", "fix", "docs", "chore")
COMMIT_AREAS = ("bot", "api", "game", "web", "tests", "docs", "infra", "ci")
PR_SECTIONS = ("## Что сделано", "## Как проверить", "## Что сгенерировал агент")
AGENTS_SECTIONS = ("## Стек", "## Правила", "## Как проверить")

TRANSLIT = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ж": "zh",
    "з": "z", "и": "i", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o",
    "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f", "х": "h",
    "ц": "c", "ч": "ch", "ш": "sh", "ъ": "", "ы": "y", "ь": "",
    "э": "e", "ю": "yu", "я": "ya",
}


# Задача 1
def slugify(title: str) -> str:
    """Заголовок issue → slug: латиница, цифры и одиночные дефисы."""
    result = ""
    for ch in title.lower():
        if ch in TRANSLIT:
            result += TRANSLIT[ch]
        elif ch == "ё":
            result += "yo"
        elif ch == "й":
            result += "y"
        elif ch == "щ":
            result += "shchi"
        elif ch.isalnum():
            result += ch
        else:
            result += "-"
    new_res = ""
    for ch in result:
        if ch == "-":
            if new_res != "" and new_res[-1] != "-":
                new_res += "-"
        else:
            new_res = new_res + ch

    return new_res.strip()


# Задача 2
def branch_name(issue: int, title: str, kind: str = "feature") -> str:
    """Имя ветки для issue: feature/12-knopka-igrat."""
    if kind not in BRANCH_TYPES:
        raise ValueError
    else:
        return kind+"/"+str(issue)+"-"+slugify(title)



# Задача 3
def is_valid_branch(name: str) -> bool:
    """Соответствует ли имя ветки правилам проекта."""
    kind, _, rest = name.partition("/") #разбивает нейм на кортеж по частям через /
    num, _2, rest2 = rest.partition("-")
    return kind in BRANCH_TYPES and rest != "" and num.isdigit() and rest2 != ""


# Задача 4
def commit_problems(message: str) -> list[str]:
    problems = []
    if not message.strip():
        return ["пусто"]
    first = message.splitlines()[0]
    area, sep, text = first.partition(": ")
    if not sep:
        problems.append("нет :")
    elif area not in COMMIT_AREAS:
        problems.append("неизвестная область")
    if len(first) > 72:
        problems.append("первая строка длиннее 72 символов")
    if sep and not text.strip():
        problems.append("описания нет")
    if first[-1] == ".":
        problems.append("точка в конце")
    return problems




# Задача 5

def parse_log(log: str) -> list[dict]:
    """Вывод `git log --oneline` → список {"hash", "area", "text"}.

    Для строк без области area = None, text — всё сообщение.
    """ 
    result = []

    for line in log.splitlines():
        hash1, message = line.split(" ", 1)

        area, sep, text = message.partition(": ")

        if sep and area in COMMIT_AREAS:
            result.append({
                "hash": hash1,
                "area": area,
                "text": text
            })
        else:
            result.append({
                "hash": hash1,
                "area": None,
                "text": message
            })

    return result



def count_by_area(log: str) -> dict[str, int]:
    """Сколько коммитов в каждой области (коммиты без области не считаем)."""
    result = {}

    for commit in parse_log(log):
        area = commit["area"]

        if area is not None:
            if area not in result:
                result[area] = 0

            result[area] += 1

    return result




# print(slugify(input()))
# print(branch_name(int(input()), input()))
# print(is_valid_branch("feature/board"))
# print(commit_problems("   ") == ["пусто"])
# print(commit_problems("bot: добавил новую команду") == [])
# log = """a1b2c3d game: добавил игровое поле
# d4e5f6a bot: добавил команду start
# g7h8i9j game: исправил движение
# k1l2m3n bot: добавил команду help"""
# print(parse_log(log))
# print(count_by_area(log))
