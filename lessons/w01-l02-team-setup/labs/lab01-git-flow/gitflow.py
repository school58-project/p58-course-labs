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
}


# Задача 1
def slugify(title: str) -> str:
    """Заголовок issue → slug: латиница, цифры и одиночные дефисы."""
    result = ""

    for ch in title.lower():
        if ch == "ё":
            result += "e"
        elif ch == "й":
            result += "y"
        elif ch == "щ":
            result += "sch"
        elif ch in TRANSLIT:
            result += TRANSLIT[ch]
        elif ch.isalnum():
            result += ch
        else:
            if result and result[-1] != "-":
                result += "-"

    return result.strip("-")
# Задача 2
def branch_name(issue: int, title: str, kind: str = "feature") -> str:
    """Имя ветки для issue: feature/12-knopka-igrat."""
    if kind not in ("feature", "fix"):
        raise ValueError("Неизвестный тип ветки")

    return f"{kind}/{issue}-{slugify(title)}"

# Задача 3
def is_valid_branch(name: str) -> bool:
    """Соответствует ли имя ветки правилам проекта."""
    pattern = r"^(feature|fix|docs|chore)/[1-9][0-9]*-[a-z0-9]+(-[a-z0-9]+)*$"
    return re.fullmatch(pattern, name) is not None
# Задача 4
def commit_problems(message: str) -> list[str]:
    """Список нарушений в первой строке сообщения коммита."""
    problems = []

    lines = message.splitlines()
    if not lines or not lines[0].strip():
        return ["пустое сообщение"]

    first = lines[0]
    area, sep, text = first.partition(": ")

    if not sep:
        problems.append("нет области: нужен формат «область: что сделано»")
    elif area not in COMMIT_AREAS:
        problems.append(f"неизвестная область {area!r}")

    if sep and (not text or text[0].isupper()):
        problems.append("описание должно начинаться со строчной буквы")

    if len(first) > 72:
        problems.append("первая строка длиннее 72 символов")

    if first.endswith("."):
        problems.append("точка в конце")

    return problems
# Задача 5
def parse_log(log: str) -> list[dict]:
    """Вывод git log --oneline → список коммитов."""
    result = []

    for line in log.splitlines():
        parts = line.split(" ", 1)

        if len(parts) < 2:
            continue

        commit_hash = parts[0]
        message = parts[1]

        area, sep, text = message.partition(": ")

        if sep and area in COMMIT_AREAS:
            result.append({
                "hash": commit_hash,
                "area": area,
                "text": text
            })
        else:
            result.append({
                "hash": commit_hash,
                "area": None,
                "text": message
            })

    return result


def count_by_area(log: str) -> dict[str, int]:
    """Сколько коммитов в каждой области."""
    result = {}

    for commit in parse_log(log):
        area = commit["area"]

        if area is not None:
            if area not in result:
                result[area] = 0

            result[area] += 1

    return result

# Задача 6
def pr_problems(description: str) -> list[str]:
    """Нарушения в описании pull request."""
    problems = []

    for section in PR_SECTIONS:
        if section not in description:
            problems.append(f"нет раздела {section!r}")

    if not re.search(r"Closes #\d+", description):
        problems.append("нет ссылки на задачу в формате Closes #12")

    return problems

# Задача 7
def agents_md_problems(text: str) -> list[str]:
    """Проверка AGENTS.md на обязательные разделы и секреты."""
    problems = []

    for section in AGENTS_SECTIONS:
        if section not in text:
            problems.append(f"нет раздела {section!r}")

    if re.search(r"\b[A-Z0-9_]*(TOKEN|PASSWORD|SECRET|API_KEY)[A-Z0-9_]*\s*=\s*\S+", text, re.IGNORECASE):
        problems.append("возможный секрет в присваивании")

    if re.search(r"\b\d{6,}:[A-Za-z0-9_-]{20,}\b", text):
        problems.append("возможный токен Telegram")

    if "-----BEGIN OPENSSH PRIVATE KEY-----" in text:
        problems.append("обнаружен приватный SSH-ключ")

    return problems
