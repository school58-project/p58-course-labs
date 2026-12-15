# Проект 58 · 9 класс · материалы для учеников

> Рабочая версия 1 (29.10.2026): план перерабатывается по итогам встреч менторов, часть решений на согласовании и может измениться.

Здесь лежат материалы курса «Проект 58»: презентации уроков, практические задания и лабораторные
со стартовым кодом и автопроверкой. Материалы добавляются по неделям — перед уроком появляется
следующая неделя. Сейчас выложено: вводный урок 00, недели 1–2 и лекция 05 с лабораторной 03 (выгрузка 3).

**Этап 0 (до конца декабря): весь код пишем руками.** Агента можно спрашивать, что значит код
или ошибка, но его код не вставляем.

## Как начать

Работаем на **учебном сервере курса** (логин и адрес выдаёт преподаватель). Начните с
[лабораторной 01](lessons/w01-l02-team-setup/labs/lab01-git-flow/README.md): там по шагам — вход на сервер
и SSH-ключ (шаг 0), клон, своя ветка, решение, `check.py`, коммиты и pull request.
Подробная инструкция для Windows — [`docs/server-windows.md`](docs/server-windows.md):
[первый вход](docs/server-windows.md#1-первый-вход-и-смена-пароля),
[SSH-ключ](docs/server-windows.md#2-создать-ssh-ключ-на-своём-компьютере),
[GitHub на сервере](docs/server-windows.md#5-подключить-github-на-сервере),
[сдача через PR](docs/server-windows.md#6-сдача-домашки-своя-ветка-и-pull-request),
[частые проблемы](docs/server-windows.md#7-частые-проблемы).

Можно и на своём компьютере: нужны Git и Python 3.12 или новее (macOS/Linux; на Windows — WSL или Git Bash).

```bash
# 1. Склонируйте общую репу курса (push — после приглашения от преподавателя)
git clone git@github.com:school58-project/p58-course-labs.git
cd p58-course-labs

# 2. Окружение Python
python3 -m venv .venv
source .venv/bin/activate          # Windows (Git Bash): source .venv/Scripts/activate
python -m pip install -r requirements.txt
```

## Как работать с лабораторной

```bash
cd lessons/w01-l02-team-setup/labs/lab01-git-flow
python check.py          # таблица: какие задачи уже проходят
python check.py -v 3     # подробности по задаче 3
```

Тесты в папке `tests/` не меняйте: при проверке используются тесты из этой репы.

## Как сдавать

Подробно, с примерами экрана — [раздел 6 инструкции](docs/server-windows.md#6-сдача-домашки-своя-ветка-и-pull-request).

Все работают в этой репе, каждый — в своей ветке. В `main` не пушим (она защищена), чужие ветки не трогаем.

1. Возьмите свежие материалы: `git switch main && git pull origin main`.
2. Создайте свою ветку `<ваш-ник>/<лаба>` (ник на GitHub), например `git switch -c <ваш-ник>/lab01`.
3. Делайте небольшие коммиты в формате `область: что сделано`.
4. Запушьте ветку (`git push -u origin <ваш-ник>/lab01`) и откройте pull request в `main`.
   В описании PR — разделы `## Что сделано`, `## Как проверить`, `## Что сгенерировал агент`.
   Новые материалы вышли, пока работали, — `git pull origin main` в своей ветке.
5. Преподаватель запускает тесты по вашему PR и ставит отметку. PR не сливается в основную ветку —
   это просто способ сдать работу.

Не добавляйте в репу пароли, токены, файлы `.env` и личные данные.

## Расписание

<!-- schedule -->
Уроки по вторникам и пятницам, 20:00–22:00 МСК. ДЗ урока сдаётся до начала следующего урока.

| Нед. | Дата | Урок | Тема | ДЗ до | Лабораторная | Контест |
|---|---|---|---|---|---|---|
| 0 | до курса | [00 · Вводный](lessons/w00-l00-networks/README.md) · [слайды](https://school58-project.github.io/p58-course-labs/lessons/w00-l00-networks/lecture.html) | Как работает сеть (повторение) | | | |
| 1 | вт 03.11 | [01 · Лекция](lessons/w01-l01-kickoff/README.md) · [слайды](https://school58-project.github.io/p58-course-labs/lessons/w01-l01-kickoff/lecture.html) · [скачать](https://school58-project.github.io/p58-course-labs/lessons/w01-l01-kickoff/lecture.html#download) | Кикофф: игры из Telegram, роли, Git-процесс | пт 06.11 |  |  |
| 1 | пт 06.11 | [02 · Семинар](lessons/w01-l02-team-setup/README.md) · [слайды](https://school58-project.github.io/p58-course-labs/lessons/w01-l02-team-setup/seminar.html) · [скачать](https://school58-project.github.io/p58-course-labs/lessons/w01-l02-team-setup/seminar.html#download) | Семинар: Консоль и Git руками | вт 10.11 | [lab01](lessons/w01-l02-team-setup/labs/lab01-git-flow/README.md) |  |
| 2 | вт 10.11 | [03 · Лекция](lessons/w02-l01-spec-first/README.md) · [слайды](https://school58-project.github.io/p58-course-labs/lessons/w02-l01-spec-first/lecture.html) · [скачать](https://school58-project.github.io/p58-course-labs/lessons/w02-l01-spec-first/lecture.html#download) | Spec-first: user story, критерии приёмки, протокол API; архитектура проекта | пт 13.11 |  |  |
| 2 | пт 13.11 | [04 · Семинар](lessons/w02-l02-bot-and-api/README.md) · [слайды](https://school58-project.github.io/p58-course-labs/lessons/w02-l02-bot-and-api/seminar.html) · [скачать](https://school58-project.github.io/p58-course-labs/lessons/w02-l02-bot-and-api/seminar.html#download) | Семинар: спека игры 1, контракт API между ролями, каркас FastAPI руками | вт 17.11 | [lab02](lessons/w02-l02-bot-and-api/labs/lab02-api-by-spec/README.md) | [c01](contests/c01-python-git-specs/sheet.pdf) · [открыть](https://school58-project.github.io/p58-course-labs/contests/c01-python-git-specs/sheet.html) · [скачать](https://school58-project.github.io/p58-course-labs/contests/c01-python-git-specs/sheet.html#download) |
| 3 | вт 17.11 | [05 · Лекция](lessons/w03-l01-mini-apps/README.md) · [слайды](https://school58-project.github.io/p58-course-labs/lessons/w03-l01-mini-apps/lecture.html) · [скачать](https://school58-project.github.io/p58-course-labs/lessons/w03-l01-mini-apps/lecture.html#download) | Сервер учётных записей v0: регистрация, хэш паролей, сессии; подпись данных HMAC; canvas | пт 20.11 | [lab03](lessons/w03-l01-mini-apps/labs/lab03-init-data/README.md) |  |
<!-- /schedule -->

Правила контестов — [`docs/contest-rules.md`](docs/contest-rules.md).
