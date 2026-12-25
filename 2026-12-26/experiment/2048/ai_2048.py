"""2048 AI (시작 코드). choose_move()를 고쳐 점수를 올리세요."""


def slide_left(row):
    """한 줄을 왼쪽으로 밀고 (새 줄, 합쳐서 얻은 점수)를 돌려줍니다."""
    tiles = [n for n in row if n]
    new, gained, i = [], 0, 0
    while i < len(tiles):
        if i + 1 < len(tiles) and tiles[i] == tiles[i + 1]:
            new.append(tiles[i] * 2)
            gained += tiles[i] * 2
            i += 2
        else:
            new.append(tiles[i])
            i += 1
    return new + [0] * (4 - len(new)), gained


def move(board, direction):
    """board를 "U", "D", "L", "R"로 민 (새 판, 얻은 점수)를 돌려줍니다."""
    rows = [list(r) for r in (zip(*board) if direction in "UD" else board)]
    if direction in "RD":
        rows = [r[::-1] for r in rows]
    moved = [slide_left(r) for r in rows]
    new, gained = [r for r, _ in moved], sum(g for _, g in moved)
    if direction in "RD":
        new = [r[::-1] for r in new]
    if direction in "UD":
        new = [list(r) for r in zip(*new)]
    return new, gained


def choose_move(board):
    """다음 방향 "U", "D", "L", "R" 중 하나를 돌려줍니다. board는 4×4 숫자판이고 빈칸은 0입니다."""
    best, best_gained = "U", -1
    for direction in "UDLR":
        new, gained = move(board, direction)
        if new != board and gained > best_gained:
            best, best_gained = direction, gained
    return best
