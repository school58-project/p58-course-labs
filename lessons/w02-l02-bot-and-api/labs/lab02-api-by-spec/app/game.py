"""Логика крестиков-ноликов. Без FastAPI: чистые функции, легко тестировать."""

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8)]   # TODO (задача 5): а столбцы и диагонали?


def winner(board: str) -> str | None:
    """Возвращает "X" или "O", если есть три в ряд, иначе None. board — 9 символов из "XO."."""
    for a, b, c in LINES:
        if board[a] == board[b] == board[c]:
            if board[a] != '.':
                return board[a]

    #диагонали
    if board[0] == board[4] == board[8]:
        if board[0] != '.':
            return board[0]
    if board[2] == board[4] == board[6]:
        if board[2] != '.':
            return board[2]
    
    #столбцы
    if board[0] == board[3] == board[6]:
        if board[0] != '.':
            return board[0]
            
    if board[1] == board[4] == board[7]:
        if board[1] != '.':
            return board[1]

    if board[2] == board[5] == board[8]:
        if board[2] != '.':
            return board[2]
    

    return None


def is_draw(board: str) -> bool:
    """Ничья: свободных клеток нет и победителя нет."""
    if winner(board) == None:
        f = True
        for i in board:
            if i == '.':
                f = False
                return False
        if f:
            return True



def place(board: str, cell: int, mark: str) -> str:
    """Новая доска с меткой mark в клетке cell. Клетка должна быть свободна, иначе ValueError."""
    if not (0 <= cell < 9):
        raise ValueError("Номер клетки должен быть от 0 до 8")
    if board[cell] != '.':
        raise ValueError(f"Клетка {cell} уже занята")
    
    return board[:cell] + mark + board[cell + 1:]
