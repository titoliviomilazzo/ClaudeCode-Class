"""스네이크 AI (시작 코드). choose_move()를 고쳐 점수를 올리세요."""

MOVES = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


def choose_move(snake, apple, size):
    """다음 방향 "U", "D", "L", "R" 중 하나를 돌려줍니다.

    snake: 뱀이 있는 칸 (줄, 칸)의 목록. snake[0]이 머리, 마지막이 꼬리입니다.
    apple: 사과가 있는 칸 (줄, 칸)
    size: 판의 한 변 길이. 줄과 칸은 0부터 size-1까지입니다.
    """
    best, best_distance = "U", 10**9
    for name, (dr, dc) in MOVES.items():
        r, c = snake[0][0] + dr, snake[0][1] + dc
        if not (0 <= r < size and 0 <= c < size) or (r, c) in snake:
            continue
        distance = abs(r - apple[0]) + abs(c - apple[1])
        if distance < best_distance:
            best, best_distance = name, distance
    return best
