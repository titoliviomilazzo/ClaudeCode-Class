"""오목(Gomoku) 5단계 상대 AI 봇 정의 (11x11 바둑판).

기호 안내:
  0 : 빈 칸
  1 : 흑돌 (플레이어 / student AI)
  2 : 백돌 (상대 봇)

주의: 실습 규칙상 이 파일(bots.py)은 수정하지 않습니다.
"""

from __future__ import annotations

import random
from typing import List, Optional, Tuple

BOARD_SIZE = 11
EMPTY = 0
BLACK = 1
WHITE = 2

DIRECTIONS = [(0, 1), (1, 0), (1, 1), (1, -1)]


def create_board() -> List[List[int]]:
    return [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]


def check_winner(board: List[List[int]]) -> Tuple[int, List[Tuple[int, int]]]:
    """승자(0, 1, 2)와 승리 5목 좌표 리스트를 반환합니다."""
    n = len(board)
    for r in range(n):
        for c in range(n):
            stone = board[r][c]
            if stone == EMPTY:
                continue
            for dr, dc in DIRECTIONS:
                line = [(r + i * dr, c + i * dc) for i in range(5)]
                if all(0 <= nr < n and 0 <= nc < n and board[nr][nc] == stone for nr, nc in line):
                    # 6목 이상도 승리로 단순 처리(오목 입문용)
                    return stone, line
    return EMPTY, []


def is_full(board: List[List[int]]) -> bool:
    return all(cell != EMPTY for row in board for cell in row)


def get_candidates(board: List[List[int]], radius: int = 2) -> List[Tuple[int, int]]:
    """돌이 놓인 주변 빈 칸 후보를 반환합니다."""
    n = len(board)
    has_stone = False
    cand = set()
    for r in range(n):
        for c in range(n):
            if board[r][c] != EMPTY:
                has_stone = True
                for dr in range(-radius, radius + 1):
                    for dc in range(-radius, radius + 1):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < n and 0 <= nc < n and board[nr][nc] == EMPTY:
                            cand.add((nr, nc))
    if not has_stone:
        return [(n // 2, n // 2)]
    return sorted(cand)


def _line_score_at(board: List[List[int]], r: int, c: int, stone: int) -> int:
    """(r, c)에 stone을 두었을 때의 패턴 점수."""
    n = len(board)
    board[r][c] = stone
    total = 0
    for dr, dc in DIRECTIONS:
        count = 1
        open_ends = 0

        for sign in (1, -1):
            step = 1
            while True:
                nr, nc = r + sign * step * dr, c + sign * step * dc
                if 0 <= nr < n and 0 <= nc < n:
                    if board[nr][nc] == stone:
                        count += 1
                        step += 1
                        continue
                    if board[nr][nc] == EMPTY:
                        open_ends += 1
                break

        if count >= 5:
            total += 100_000
        elif count == 4:
            total += 12_000 if open_ends == 2 else (2_500 if open_ends == 1 else 0)
        elif count == 3:
            total += 1_800 if open_ends == 2 else (220 if open_ends == 1 else 0)
        elif count == 2:
            total += 120 if open_ends == 2 else (25 if open_ends == 1 else 0)
        elif count == 1 and open_ends == 2:
            total += 8

    board[r][c] = EMPTY
    return total


def evaluate_board(board: List[List[int]], my_stone: int) -> int:
    """현재 보드 전체의 유불리를 평가합니다."""
    opp = BLACK if my_stone == WHITE else WHITE
    n = len(board)
    score = 0

    for r in range(n):
        for c in range(n):
            s = board[r][c]
            if s == EMPTY:
                continue
            sign = 1 if s == my_stone else -1
            for dr, dc in DIRECTIONS:
                pr, pc = r - dr, c - dc
                if 0 <= pr < n and 0 <= pc < n and board[pr][pc] == s:
                    continue  # 이미 앞 칸에서 센 연속 돌
                count = 1
                nr, nc = r + dr, c + dc
                while 0 <= nr < n and 0 <= nc < n and board[nr][nc] == s:
                    count += 1
                    nr += dr
                    nc += dc

                open_ends = 0
                if 0 <= pr < n and 0 <= pc < n and board[pr][pc] == EMPTY:
                    open_ends += 1
                if 0 <= nr < n and 0 <= nc < n and board[nr][nc] == EMPTY:
                    open_ends += 1

                if count >= 5:
                    score += sign * 200_000
                elif count == 4:
                    score += sign * (20_000 if open_ends == 2 else (3_000 if open_ends == 1 else 0))
                elif count == 3:
                    score += sign * (2_200 if open_ends == 2 else (250 if open_ends == 1 else 0))
                elif count == 2:
                    score += sign * (120 if open_ends == 2 else (20 if open_ends == 1 else 0))
    return score


def _find_winning_move(board: List[List[int]], stone: int, candidates: List[Tuple[int, int]]) -> Optional[Tuple[int, int]]:
    for r, c in candidates:
        board[r][c] = stone
        winner, _ = check_winner(board)
        board[r][c] = EMPTY
        if winner == stone:
            return (r, c)
    return None


def _bot_lv1(board: List[List[int]], stone: int, rng: random.Random) -> Tuple[int, int]:
    cands = get_candidates(board, radius=1)
    return rng.choice(cands)


def _bot_lv2(board: List[List[int]], stone: int, rng: random.Random) -> Tuple[int, int]:
    opp = BLACK if stone == WHITE else WHITE
    cands = get_candidates(board, radius=1)
    win = _find_winning_move(board, stone, cands)
    if win:
        return win
    block = _find_winning_move(board, opp, cands)
    if block:
        return block
    return rng.choice(cands)


def _bot_lv3(board: List[List[int]], stone: int, rng: random.Random) -> Tuple[int, int]:
    opp = BLACK if stone == WHITE else WHITE
    cands = get_candidates(board, radius=2)
    win = _find_winning_move(board, stone, cands)
    if win:
        return win
    block = _find_winning_move(board, opp, cands)
    if block:
        return block

    best_score = -1
    best_move = cands[0]
    for r, c in cands:
        atk = _line_score_at(board, r, c, stone)
        dfn = _line_score_at(board, r, c, opp)
        score = atk + int(dfn * 0.9)
        if score > best_score:
            best_score = score
            best_move = (r, c)
    return best_move


def _top_moves(board: List[List[int]], stone: int, limit: int) -> List[Tuple[int, int]]:
    opp = BLACK if stone == WHITE else WHITE
    cands = get_candidates(board, radius=2)
    scored = []
    for r, c in cands:
        s = _line_score_at(board, r, c, stone) + _line_score_at(board, r, c, opp)
        scored.append((s, r, c))
    scored.sort(reverse=True)
    return [(r, c) for _, r, c in scored[:limit]]


def _alphabeta(
    board: List[List[int]],
    depth: int,
    alpha: int,
    beta: int,
    maximizing: bool,
    root_stone: int,
    width: int,
) -> Tuple[int, Optional[Tuple[int, int]]]:
    winner, _ = check_winner(board)
    opp = BLACK if root_stone == WHITE else WHITE
    if winner == root_stone:
        return 1_000_000 + depth * 1000, None
    if winner == opp:
        return -1_000_000 - depth * 1000, None
    if depth == 0 or is_full(board):
        return evaluate_board(board, root_stone), None

    cur_stone = root_stone if maximizing else opp
    moves = _top_moves(board, cur_stone, width)
    if not moves:
        return 0, None

    best_move = moves[0]
    if maximizing:
        val = -10_000_000
        for r, c in moves:
            board[r][c] = cur_stone
            child_val, _ = _alphabeta(board, depth - 1, alpha, beta, False, root_stone, width)
            board[r][c] = EMPTY
            if child_val > val:
                val = child_val
                best_move = (r, c)
            alpha = max(alpha, val)
            if alpha >= beta:
                break
        return val, best_move
    else:
        val = 10_000_000
        for r, c in moves:
            board[r][c] = cur_stone
            child_val, _ = _alphabeta(board, depth - 1, alpha, beta, True, root_stone, width)
            board[r][c] = EMPTY
            if child_val < val:
                val = child_val
                best_move = (r, c)
            beta = min(beta, val)
            if alpha >= beta:
                break
        return val, best_move


def _bot_lv4(board: List[List[int]], stone: int, rng: random.Random) -> Tuple[int, int]:
    opp = BLACK if stone == WHITE else WHITE
    cands = get_candidates(board, radius=2)
    win = _find_winning_move(board, stone, cands)
    if win:
        return win
    block = _find_winning_move(board, opp, cands)
    if block:
        return block
    _, move = _alphabeta(board, 2, -10_000_000, 10_000_000, True, stone, width=7)
    return move or cands[0]


def _bot_lv5(board: List[List[int]], stone: int, rng: random.Random) -> Tuple[int, int]:
    opp = BLACK if stone == WHITE else WHITE
    cands = get_candidates(board, radius=2)
    win = _find_winning_move(board, stone, cands)
    if win:
        return win
    block = _find_winning_move(board, opp, cands)
    if block:
        return block
    _, move = _alphabeta(board, 3, -10_000_000, 10_000_000, True, stone, width=9)
    return move or cands[0]


BOTS = [
    {"id": 1, "name": "Level 1 - 랜덤 초보 봇", "fn": _bot_lv1},
    {"id": 2, "name": "Level 2 - 4목 방어 봇", "fn": _bot_lv2},
    {"id": 3, "name": "Level 3 - 3·4목 패턴 봇", "fn": _bot_lv3},
    {"id": 4, "name": "Level 4 - 수읽기 2수 봇", "fn": _bot_lv4},
    {"id": 5, "name": "Level 5 - 알파베타 고수 봇", "fn": _bot_lv5},
]
