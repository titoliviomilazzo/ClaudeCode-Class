"""오목(Gomoku) 플레이어 AI (스타터 버전).

이 파일의 choose_move()를 개선해서 5단계 상대 AI를 모두 이기는 것(100점)이 목표입니다.
초기 버전은 인접 돌 개수만 세는 단순 휴리스틱만 있어 Level 1~2만 이깁니다(40점).
"""

from __future__ import annotations

from typing import List, Tuple

EMPTY = 0
DIRECTIONS = [(0, 1), (1, 0), (1, 1), (1, -1)]


def choose_move(board: List[List[int]], my_stone: int) -> Tuple[int, int]:
    """현재 바둑판(board)에서 my_stone(1 또는 2)을 둘 좌표 (r, c)를 반환합니다."""
    n = len(board)
    center = n // 2
    if board[center][center] == EMPTY:
        return (center, center)

    opp = 2 if my_stone == 1 else 1
    best_score = -1
    best_move = (0, 0)

    for r in range(n):
        for c in range(n):
            if board[r][c] != EMPTY:
                continue

            # 바로 5목이 되는 수만 우선 체크
            board[r][c] = my_stone
            if _has_five(board, r, c, my_stone):
                board[r][c] = EMPTY
                return (r, c)
            board[r][c] = EMPTY

            # 상대가 바로 5목이 되는 수는 차단
            board[r][c] = opp
            if _has_five(board, r, c, opp):
                board[r][c] = EMPTY
                return (r, c)
            board[r][c] = EMPTY

            # 그 외에는 주변에 내 돌/상대 돌이 얼마나 붙어있는지만 단순 합산
            neighbors = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < n and 0 <= nc < n and board[nr][nc] != EMPTY:
                        neighbors += 2 if board[nr][nc] == my_stone else 1

            # 동점이면 중앙에 가까운 칸 선호
            dist_center = abs(r - center) + abs(c - center)
            score = neighbors * 10 - dist_center
            if score > best_score:
                best_score = score
                best_move = (r, c)

    return best_move


def _has_five(board: List[List[int]], r: int, c: int, stone: int) -> bool:
    n = len(board)
    for dr, dc in DIRECTIONS:
        cnt = 1
        for sign in (1, -1):
            step = 1
            while True:
                nr, nc = r + sign * step * dr, c + sign * step * dc
                if 0 <= nr < n and 0 <= nc < n and board[nr][nc] == stone:
                    cnt += 1
                    step += 1
                else:
                    break
        if cnt >= 5:
            return True
    return False
