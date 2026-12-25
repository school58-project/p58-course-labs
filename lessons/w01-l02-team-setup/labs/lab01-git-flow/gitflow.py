"""Проверки командного Git-процесса «Проекта 58».

Модуль используют в CI: он проверяет имена веток, сообщения коммитов, описание PR и AGENTS.md.
"""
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
    "ё": "e", "й": "y", "щ": "sch",
}


# Задача 1
def slugify(title: str) -> str:
    """Заголовок issue → slug: латиница, цифры и одиночные дефисы."""
    result = ""
    for ch in title.lower():
        if ch in TRANSLIT:
            result += TRANSLIT[ch]
        elif ch.isascii() and ch.isalnum():
            result += ch
        else:
            result += "-"
    return re.sub(r"-+", "-", result).strip("-")


# Задача 2
def branch_name(issue: int, title: str, kind: str = "feature") -> str:
    """Имя ветки для issue: feature/12-knopka-igrat."""
    if kind not in BRANCH_TYPES:
        raise ValueError(f"неизвестный тип ветки: {kind!r}")
    return f"{kind}/{issue}-{slugify(title)}"


# Задача 3
def is_valid_branch(name: str) -> bool:
    """Соответствует ли имя ветки правилам проекта."""
    types_pattern = "|".join(BRANCH_TYPES)
    return bool(re.fullmatch(rf"({types_pattern})/[1-9][0-9]*-[a-z0-9]+(?:-[a-z0-9]+)*", name))


# Задача 4
def commit_problems(message: str) -> list[str]:
    """Список нарушений в первой строке сообщения коммита. Пустой список — всё хорошо."""
    if not message or not message.strip():
        return ["пустое сообщение коммита"]
    problems = []
    first = message.splitlines()[0]
    area, sep, text = first.partition(": ")
    if not sep:
        problems.append("нет области: нужен формат «область: что сделано»")
    else:
        if area not in COMMIT_AREAS:
            problems.append(f"неизвестная область {area!r}")
        if not text.strip():
            problems.append("пустое описание после области")
        elif text[0].isupper():
            problems.append("описание должно начинаться со строчной буквы")
    if len(first) > 72:
        problems.append("первая строка длиннее 72 символов")
    if first.endswith("."):
        problems.append("точка в конце")
    return problems


# Задача 5
def parse_log(log: str) -> list[dict]:
    entries = []
    for line in log.splitlines():
        line = line.strip()
        if not line:
            continue

        parts = line.split(maxsplit=1)
        commit_hash = parts[0]
        msg = parts[1] if len(parts) > 1 else ""

        area, sep, text = msg.partition(": ")
        if sep and area in COMMIT_AREAS:
            entries.append({"hash": commit_hash, "area": area, "text": text})
        else:
            entries.append({"hash": commit_hash, "area": None, "text": msg})

    return entries

def count_by_area(log: str) -> dict[str, int]:
    counts = {}
    for item in parse_log(log):
        area = item["area"]
        if area is not None:
            counts[area] = counts.get(area, 0) + 1
    return counts

# Задача 6
def pr_problems(description: str) -> list[str]:
    problems = []
    for section in PR_SECTIONS:
        if section not in description:
            problems.append(f"нет раздела {section!r}")

    has_closes = False
    for word in description.split():
        if word.startswith("#") and word[1:].isdigit():
            if f"Closes {word}" in description:
                has_closes = True
                break

    if not has_closes:
        problems.append("нет ссылки Closes #<номер>")

    return problems

# Задача 7*
def agents_md_problems(text: str) -> list[str]:
    """Нарушения в AGENTS.md: нет обязательных разделов или есть похожие на секреты строки."""
    # TODO
    return []
