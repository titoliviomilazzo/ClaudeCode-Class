"""오목(Gomoku) AI 자동 채점기.

실행 방법:
    python grader.py
    python grader.py --no-visual   # 브라우저 시각화 생략

주의: 실습 규칙상 이 파일(grader.py)은 수정하지 않습니다.
"""

from __future__ import annotations

import random
import sys
import time
from typing import Dict, List

import bots
import play
import player_ai


def play_match(bot_info: Dict) -> Dict:
    board = bots.create_board()
    rng = random.Random(42 + bot_info["id"])
    moves_log: List[Dict] = []
    turn = bots.BLACK  # 학생 AI가 흑(1), 상대 봇이 백(2)

    while not bots.is_full(board):
        if turn == bots.BLACK:
            try:
                r, c = player_ai.choose_move([row[:] for row in board], bots.BLACK)
            except Exception as exc:
                return {
                    "id": bot_info["id"],
                    "name": bot_info["name"],
                    "passed": False,
                    "message": f"예외 발생: {exc}",
                    "moves": moves_log,
                    "win_line": [],
                }
            if not (0 <= r < bots.BOARD_SIZE and 0 <= c < bots.BOARD_SIZE) or board[r][c] != bots.EMPTY:
                return {
                    "id": bot_info["id"],
                    "name": bot_info["name"],
                    "passed": False,
                    "message": f"잘못된 착수 좌표 ({r}, {c})",
                    "moves": moves_log,
                    "win_line": [],
                }
        else:
            r, c = bot_info["fn"](board, bots.WHITE, rng)

        board[r][c] = turn
        moves_log.append({"r": r, "c": c, "stone": turn})

        winner, win_line = bots.check_winner(board)
        if winner != bots.EMPTY:
            won = winner == bots.BLACK
            msg = f"승리 ({len(moves_log)}수)" if won else f"패배 ({len(moves_log)}수)"
            return {
                "id": bot_info["id"],
                "name": bot_info["name"],
                "passed": won,
                "message": msg,
                "moves": moves_log,
                "win_line": win_line,
            }

        turn = bots.WHITE if turn == bots.BLACK else bots.BLACK

    return {
        "id": bot_info["id"],
        "name": bot_info["name"],
        "passed": False,
        "message": f"무승부 ({len(moves_log)}수)",
        "moves": moves_log,
        "win_line": [],
    }


def main() -> None:
    passed = 0
    total = len(bots.BOTS)
    total_moves = 0
    matches = []

    print("=" * 60)
    print("오목(Gomoku) AI 자동 채점 결과 (11x11)")
    print("=" * 60)

    for bot in bots.BOTS:
        start = time.perf_counter()
        res = play_match(bot)
        elapsed = time.perf_counter() - start
        status = "PASS" if res["passed"] else "FAIL"
        if res["passed"]:
            passed += 1
            total_moves += len(res["moves"])
        print(f"[{status}] {bot['name']:<24} | {res['message']:<18} ({elapsed:.3f}s)")
        matches.append(res)

    score = int(round((passed / total) * 100))
    print("-" * 60)
    print(f"총점: {score} / 100점  (승리: {passed}/{total}, 승리 대국 누적 수: {total_moves})")
    print("=" * 60)

    if "--no-visual" not in sys.argv:
        out_path = play.launch_visualizer(matches, score, passed, bots.BOARD_SIZE)
        print(f"시각화 플레이 실행: {out_path}")


if __name__ == "__main__":
    main()
