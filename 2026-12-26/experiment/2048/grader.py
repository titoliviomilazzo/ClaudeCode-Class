"""2048 AI 채점기. 이 파일은 고치지 않습니다."""

import json
import random
import time
from pathlib import Path

import ai_2048

GAMES, GOAL, SECONDS = 10, 2048, 8


def slide_left(row):
    tiles = [n for n in row if n]
    new = []
    while tiles:
        first = tiles.pop(0)
        if tiles and tiles[0] == first:
            first += tiles.pop(0)
        new.append(first)
    return new + [0] * (4 - len(new))


def move(board, direction):
    rows = [list(r) for r in (zip(*board) if direction in "UD" else board)]
    if direction in "RD":
        rows = [slide_left(r[::-1])[::-1] for r in rows]
    else:
        rows = [slide_left(r) for r in rows]
    return [list(r) for r in zip(*rows)] if direction in "UD" else rows


def play(seed):
    rng = random.Random(seed)
    board = [[0] * 4 for _ in range(4)]

    def add_tile():
        r, c = rng.choice([(r, c) for r in range(4) for c in range(4) if board[r][c] == 0])
        board[r][c] = 4 if rng.random() < 0.1 else 2

    add_tile()
    add_tile()
    frames, spent = [[n for row in board for n in row]], 0.0
    while True:
        total = sum(map(sum, board))
        if total >= GOAL:
            return total, "목표 달성", frames
        if all(move(board, d) == board for d in "UDLR"):
            return total, "더 움직일 수 없음", frames
        start = time.perf_counter()
        try:
            direction = ai_2048.choose_move([row[:] for row in board])
        except Exception as exc:
            return total, f"오류: {type(exc).__name__} {exc}", frames
        spent += time.perf_counter() - start
        if spent > SECONDS:
            return total, "계산 시간 초과", frames
        if direction not in ("U", "D", "L", "R"):
            return total, f"없는 방향 {direction!r}", frames
        new = move(board, direction)
        if new == board:
            return total, "판이 그대로인 방향을 고름", frames
        board = new
        add_tile()
        frames.append([n for row in board for n in row])


PAGE = """<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>2048 다시 보기</title><style>body{font:18px system-ui,sans-serif;text-align:center;background:#f3f5f8;color:#1b2533}
#b{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;width:min(88vw,400px);margin:auto;background:#1b2533;padding:8px}
#b div{aspect-ratio:1;display:grid;place-items:center;font-size:30px;font-weight:700}input{width:min(88vw,400px)}</style>
<h1>가장 잘한 판</h1><div id="b"></div><p id="t"></p><input id="s" type="range" min="0" value="0" aria-label="장면"><script>
const F=DATA,b=document.getElementById("b"),s=document.getElementById("s"),t=document.getElementById("t");s.max=F.length-1;let i=0,hold=false;
function draw(){b.innerHTML="";let sum=0;for(const n of F[i]){const d=document.createElement("div"),k=n?Math.log2(n):0;sum+=n;
d.textContent=n||"";d.style.background=n?`hsl(212 65% ${Math.max(25,96-k*7)}%)`:"#3a475a";d.style.color=k>5?"#fff":"#1b2533";b.append(d)}
t.textContent="합 "+sum+"   움직임 "+i;s.value=i}
s.oninput=()=>{hold=true;i=+s.value;draw()};setInterval(()=>{if(!hold&&i<F.length-1){i++;draw()}},60);draw()</script></html>"""


def main():
    print("2048 AI 채점")
    points, best = 0.0, (0, [])
    for game in range(GAMES):
        total, reason, frames = play(200 + game)
        points += min(100.0, 100 * total / GOAL)
        if total > best[0]:
            best = (total, frames)
        print(f"  {game + 1}판: 합 {total}, 가장 큰 숫자 {max(frames[-1])}  ({reason})")
    page = PAGE.replace("DATA", json.dumps(best[1], separators=(",", ":")))
    Path(__file__).with_name("replay.html").write_text(page, encoding="utf-8")
    print(f"총점: {int(points / GAMES + 1e-9)} / 100점")


if __name__ == "__main__":
    main()
